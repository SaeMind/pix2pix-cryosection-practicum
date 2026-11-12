#!/usr/bin/env python3
"""Leave-one-donor-out (LOPO) fold runner for NextBrain MRI -> H&E Pix2Pix.

usage: python run_lopo.py --fold 3 --epochs 100 [--resume] [--root ~/Data/NextBrain] [--results_dir results]

Fold k trains on the four other donors (Cases != k, with whole validation blocks held out of training) and tests on donor k.
Model, optimizer, loss weights, schedule constants, seed and preprocessing come unchanged from configs/nextbrain_fold{k}_he.json and the
same load()/training step as scripts/train_nextbrain_fold.py. The pre-registered exclusions in cfg["exclude_blocks"] (Case 4 block 28,
Case 5 block 48) are dropped from train and validation; the test set is scored whole (primary = flagged records excluded, secondary = included).

Outputs in <results_dir>/fold{k}/:
  metrics.csv        validation masked L1 / SSIM / PSNR every --eval_every epochs and at the last epoch
  ckpt_latest.pt     full training state, rewritten every epoch (used by --resume)
  ckpt_epoch{N}.pt   generator only, every --eval_every epochs and at the last epoch
  test_metrics.json, test_metrics.md, test_per_slice.csv   one-time test evaluation of the FINAL-epoch generator
Differences from scripts/train_nextbrain_fold.py (by request): validation is scored every 100 epochs, not every epoch, so there is no
best-validation checkpoint selection; the test model is the final-epoch generator. Bootstrap uses 1,000 resamples (not 10,000).
If --epochs differs from epochs_const + epochs_decay, the learning-rate schedule is truncated, not rescaled."""
import argparse, csv, hashlib, json, os, random, sys, time
from pathlib import Path
import numpy as np
import torch, torch.nn as nn
from PIL import Image
from skimage.metrics import structural_similarity as ssim
from torch.optim.lr_scheduler import LambdaLR
sys.path.insert(0, str(Path(__file__).resolve().parent))
from models import networks

N_BOOT, BOOT_SEED = 1000, 12345
METS = ("L1", "SSIM", "PSNR")


def parse():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--fold", type=int, required=True, choices=range(1, 6)); ap.add_argument("--epochs", type=int, default=100)
    ap.add_argument("--resume", action="store_true", help="continue from <results_dir>/fold{k}/ckpt_latest.pt if it exists")
    ap.add_argument("--root", default="~/Data/NextBrain", help="directory holding Case1..Case5"); ap.add_argument("--results_dir", default="results")
    ap.add_argument("--eval_every", type=int, default=100); ap.add_argument("--config", default=None, help="default configs/nextbrain_fold{k}_he.json")
    return ap.parse_args()


def assert_patient_level(S, k, train, val, meta):
    """Donor-level leakage guard, run before any image is opened. Raises AssertionError on any violation."""
    held = {r["subject"] for r in S["test"]}
    assert len(held) == 1, f"fold {k}: test set must be exactly one donor, got {sorted(held)}"
    assert {meta[r["id"]]["case_number"] for r in S["test"]} == {str(k)}, f"fold {k}: test donor is not Case{k}"
    tr_s, va_s = {r["subject"] for r in train}, {r["subject"] for r in val}
    assert not held & tr_s, f"held-out donor {held & tr_s} appears in training"
    assert not held & va_s, f"held-out donor {held & va_s} appears in validation"
    assert len(tr_s) == 4 and va_s <= tr_s, f"expected 4 training donors with validation drawn from them; train {sorted(tr_s)}, val {sorted(va_s)}"
    ids = [{r["id"] for r in x} for x in (train, val, S["test"])]
    assert not (ids[0] & ids[1]) and not (ids[0] | ids[1]) & ids[2], "slice id shared between train/val/test"
    hs = [{r["hash"] for r in x} for x in (train, val, S["test"])]
    assert not (hs[0] | hs[1]) & hs[2], "MRI content hash shared between held-out donor and train/val (duplicate slice)"
    return sorted(held)[0], sorted(tr_s)


def boot_ci(vals, blocks):
    """Percentile 95% CI of the pooled slice mean, resampling whole blocks (the held-out donor's blocks) with replacement.
    One donor per fold, so a patient-level resample is impossible here; blocks are the independent unit that exists."""
    ub = sorted(set(blocks)); idx = {b: i for i, b in enumerate(ub)}; bi = np.array([idx[b] for b in blocks])
    sums = np.bincount(bi, weights=vals, minlength=len(ub)); cnt = np.bincount(bi, minlength=len(ub))
    draw = np.random.RandomState(BOOT_SEED).randint(0, len(ub), size=(N_BOOT, len(ub)))
    m = sums[draw].sum(1) / cnt[draw].sum(1)
    return [float(np.percentile(m, 2.5)), float(np.percentile(m, 97.5))]


def slice_metrics(pred, tgt, mask):
    """pred, tgt: float32 HxWx3 in [0,1]; mask: HxW bool (MRI > 0). Same definitions as scripts/eval_nextbrain_test_fold.py:
    L1 and MSE over masked pixels x 3 channels; SSIM = skimage defaults (win_size 7, uniform window, K1 .01, K2 .03) with data_range=1.0 on the
    full RGB image, SSIM map averaged over channels then over masked pixels; PSNR = 10 log10(1/MSE_masked)."""
    d = (pred - tgt)[mask]; l1 = float(np.abs(d).mean()); mse = float((d ** 2).mean())
    _, smap = ssim(tgt, pred, channel_axis=2, data_range=1.0, full=True)
    return l1, float(smap.mean(axis=2)[mask].mean()), float(10 * np.log10(1.0 / max(mse, 1e-12)))


def main():
    a = parse(); k = a.fold
    cfg_path = a.config or f"configs/nextbrain_fold{k}_he.json"; cfg = json.load(open(cfg_path)); assert cfg["fold"] == k
    root = Path(a.root).expanduser(); rd = Path(a.results_dir) / f"fold{k}"; rd.mkdir(parents=True, exist_ok=True)
    LATEST, METRICS = rd / "ckpt_latest.pt", rd / "metrics.csv"
    S = json.load(open(cfg["splits"])); excl = set(cfg["exclude_blocks"]); keep = lambda recs: [r for r in recs if f"{r['subject']}/{r['block']}" not in excl]
    train, val, test = keep(S["train"]), keep(S["val"]), S["test"]
    meta = {f"{r['case_id']}/{r['block']}/{r['slice']}": r for r in csv.DictReader(open(cfg["metadata"]))}
    held, tr_donors = assert_patient_level(S, k, train, val, meta)
    assert not any(f"{r['subject']}/{r['block']}" in excl for r in train + val), "flagged block left in train/val"
    E, N = a.epochs, cfg["image_size"]
    print(f"fold {k}: held-out donor {held}; train donors {tr_donors}; train {len(train)} val {len(val)} test {len(test)} slices; excluded blocks {sorted(excl)}", flush=True)
    if LATEST.exists() and not a.resume: sys.exit(f"{LATEST} exists; pass --resume to continue or remove the folder (refusing to overwrite)")

    def load(rec):   # same as load() in scripts/train_nextbrain_fold.py
        m = meta[rec["id"]]; cd = root / f"Case{m['case_number']}"
        he = Image.open(cd / m[f"path_{cfg['target']}"]).convert("RGB"); mri = Image.open(cd / m["path_MRI"]).convert("L").resize(he.size, Image.BILINEAR)
        s = N / max(he.size); nw, nh = round(he.size[0] * s), round(he.size[1] * s); y0, x0 = (N - nh) // 2, (N - nw) // 2
        A = np.zeros((N, N), np.uint8); B = np.zeros((N, N, 3), np.uint8)
        A[y0:y0 + nh, x0:x0 + nw] = np.asarray(mri.resize((nw, nh), Image.BILINEAR)); B[y0:y0 + nh, x0:x0 + nw] = np.asarray(he.resize((nw, nh), Image.BILINEAR))
        return A, B

    random.seed(cfg["seed"]); np.random.seed(cfg["seed"]); torch.manual_seed(cfg["seed"])
    dev = torch.device("cuda" if torch.cuda.is_available() else "mps" if torch.backends.mps.is_available() else "cpu")
    G = networks.init_net(networks.define_G(1, 3, cfg["ngf"], cfg["netG"], cfg["norm"], cfg["use_dropout"]), "normal", 0.02).to(dev)
    D = networks.init_net(networks.define_D(4, cfg["ndf"], cfg["netD"], cfg["n_layers_D"], cfg["norm"]), "normal", 0.02).to(dev)
    gan = networks.GANLoss(cfg["gan_mode"]).to(dev); l1 = nn.L1Loss()
    oG = torch.optim.Adam(G.parameters(), lr=cfg["lr"], betas=(cfg["beta1"], cfg["beta2"])); oD = torch.optim.Adam(D.parameters(), lr=cfg["lr"], betas=(cfg["beta1"], cfg["beta2"]))
    lam = lambda ep: 1.0 - max(0, ep + 1 - cfg["epochs_const"]) / float(cfg["epochs_decay"] + 1)   # upstream pix2pix 'linear' policy
    sG, sD = LambdaLR(oG, lam), LambdaLR(oD, lam)
    if E != cfg["epochs_const"] + cfg["epochs_decay"]: print(f"note: --epochs {E} != {cfg['epochs_const'] + cfg['epochs_decay']}; lr schedule truncated, not rescaled", flush=True)
    to_t = lambda A, B: (torch.from_numpy(A)[None, None].float().div(127.5).sub(1).to(dev), torch.from_numpy(B).permute(2, 0, 1)[None].float().div(127.5).sub(1).to(dev))

    rows, start = [], 0
    if a.resume and LATEST.exists():
        ck = torch.load(LATEST, map_location="cpu", weights_only=False)
        assert ck["fold"] == k and ck["cfg_sha256"] == hashlib.sha256(open(cfg_path, "rb").read()).hexdigest(), "checkpoint belongs to a different fold/config"
        G.load_state_dict(ck["G"]); D.load_state_dict(ck["D"]); oG.load_state_dict(ck["oG"]); oD.load_state_dict(ck["oD"]); sG.load_state_dict(ck["sG"]); sD.load_state_dict(ck["sD"])
        rows, start = ck["rows"], ck["epoch"]; torch.set_rng_state(ck["rng_cpu"])
        try:
            if dev.type == "mps" and ck.get("rng_mps") is not None: torch.mps.set_rng_state(ck["rng_mps"])
        except Exception as e: print("warning: MPS RNG state not restored:", e, flush=True)
        print(f"RESUMED from {LATEST} after epoch {start}", flush=True)
    elif a.resume: print("--resume given but no checkpoint found; starting from epoch 0", flush=True)

    def write_metrics():
        with open(METRICS, "w") as f:
            f.write("epoch,split,L1,SSIM,PSNR,n_slices,train_L1_last_epoch,seconds\n")
            for r in rows: f.write(f"{r['epoch']},{r['split']},{r['L1']:.6f},{r['SSIM']:.6f},{r['PSNR']:.4f},{r['n']},{r['train_L1']:.6f},{r['seconds']:.1f}\n")

    @torch.no_grad()
    def score(recs, cache=None):
        G.eval(); per = {m: [] for m in METS}
        for r in recs:
            A, B = cache[r["id"]] if cache else load(r); m = A > 0
            pr = ((G(torch.from_numpy(A)[None, None].float().div(127.5).sub(1).to(dev))[0] + 1) / 2).clamp(0, 1).permute(1, 2, 0).cpu().numpy().astype(np.float32)
            for mn, x in zip(METS, slice_metrics(pr, B.astype(np.float32) / 255.0, m)): per[mn].append(x)
        G.train(); return per

    if start < E:
        t0 = time.time(); TA, TB = zip(*[load(r) for r in train]); TA, TB = np.stack(TA), np.stack(TB); vcache = {r["id"]: load(r) for r in val}
        print(f"preloaded train {len(train)} val {len(val)} in {time.time() - t0:.0f}s; device {dev}", flush=True)
        G.train(); D.train(); last_l1 = float("nan")
        for ep in range(start, E):
            te0 = time.time(); order = torch.randperm(len(train), generator=torch.Generator().manual_seed(cfg["seed"] + ep)).tolist(); sl = torch.zeros((), device=dev)
            for i in order:
                A, B = to_t(TA[i], TB[i]); fake = G(A)
                for p in D.parameters(): p.requires_grad = True
                oD.zero_grad(); lD = 0.5 * (gan(D(torch.cat([A, fake.detach()], 1)), False) + gan(D(torch.cat([A, B], 1)), True)); lD.backward(); oD.step()
                for p in D.parameters(): p.requires_grad = False
                oG.zero_grad(); l1v = l1(fake, B); lG = gan(D(torch.cat([A, fake], 1)), True) + l1v * cfg["lambda_L1"]; lG.backward(); oG.step()
                sl = sl + l1v.detach()
            sG.step(); sD.step(); last_l1 = float(sl) / len(order); done = ep + 1
            if done % a.eval_every == 0 or done == E:
                per = score(val, vcache)
                rows.append(dict(epoch=done, split="val", n=len(val), train_L1=last_l1, seconds=time.time() - te0, **{m: float(np.mean(v)) for m, v in per.items()}))
                write_metrics(); torch.save({"G": G.state_dict(), "epoch": done, "cfg": cfg}, rd / f"ckpt_epoch{done:04d}.pt")
                print(f"VAL epoch {done}: L1 {rows[-1]['L1']:.4f} SSIM {rows[-1]['SSIM']:.4f} PSNR {rows[-1]['PSNR']:.2f}", flush=True)
            ck = dict(G=G.state_dict(), D=D.state_dict(), oG=oG.state_dict(), oD=oD.state_dict(), sG=sG.state_dict(), sD=sD.state_dict(), rows=rows, epoch=done, fold=k,
                      cfg_sha256=hashlib.sha256(open(cfg_path, "rb").read()).hexdigest(), rng_cpu=torch.get_rng_state(), rng_mps=(torch.mps.get_rng_state() if dev.type == "mps" else None))
            torch.save(ck, str(LATEST) + ".tmp"); os.replace(str(LATEST) + ".tmp", LATEST)
            print(f"epoch {done:3d}/{E} lr {oG.param_groups[0]['lr']:.2e} train_L1 {last_l1:.4f} sec {time.time() - te0:.0f}", flush=True)
        del TA, TB

    # one-time test evaluation of the final-epoch generator
    out_json = rd / "test_metrics.json"
    if out_json.exists() or (rd / "test_eval_STARTED.txt").exists():
        print(f"test evaluation already started/done for fold {k} ({out_json}); not repeating (allowed once)"); return
    (rd / "test_eval_STARTED.txt").write_text(time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()) + "\n")
    per = score(test); flag = np.array([f"{r['subject']}/{r['block']}" in excl for r in test])

    def summ(sel):
        recs = [r for r, f in zip(test, sel) if f]; blocks = [f"{r['subject']}/{r['block']}" for r in recs]
        return {m: dict(mean=float(np.mean(np.array(v)[sel])), sd=float(np.std(np.array(v)[sel], ddof=1)), ci95_block_bootstrap=boot_ci(np.array(v)[sel], blocks),
                        n_slices=int(sel.sum()), n_blocks=len(set(blocks))) for m, v in per.items()}

    res = dict(fold=k, held_out_donor=held, train_donors=tr_donors, epochs_trained=E, model="final-epoch generator (no best-validation selection)", n_test=len(test), n_test_flagged=int(flag.sum()),
               bootstrap=dict(resamples=N_BOOT, seed=BOOT_SEED, unit="block within the single held-out donor; patient-level resampling not possible with one donor per fold"),
               primary_excl_flagged=summ(~flag), secondary_incl_flagged=summ(np.ones(len(test), bool)), validation=rows)
    json.dump(res, open(out_json, "w"), indent=1)
    with open(rd / "test_per_slice.csv", "w") as f:
        f.write("id,flagged,L1,SSIM,PSNR\n"); [f.write(f"{r['id']},{int(fl)},{per['L1'][i]:.6f},{per['SSIM'][i]:.6f},{per['PSNR'][i]:.4f}\n") for i, (r, fl) in enumerate(zip(test, flag))]
    fmt = lambda d: " | ".join(f"{d[m]['mean']:.4f} [{d[m]['ci95_block_bootstrap'][0]:.4f}, {d[m]['ci95_block_bootstrap'][1]:.4f}]" for m in METS)
    L = [f"# Fold {k} (held-out donor {held}) test metrics, final-epoch generator, {E} epochs", "",
         "Retrospective multi-dataset evaluation; one held-out donor, one seed: within-donor description, no significance claims, no clinical validation.",
         f"95% CI = percentile bootstrap over blocks of the held-out donor ({N_BOOT} resamples, seed {BOOT_SEED}).", "",
         "| set | n slices | blocks | L1 [95% CI] | SSIM [95% CI] | PSNR [95% CI] |", "|---|---|---|---|---|---|"]
    for nm, key in (("primary (flagged excluded)", "primary_excl_flagged"), ("secondary (flagged included)", "secondary_incl_flagged")):
        d = res[key]; L.append(f"| {nm} | {d['L1']['n_slices']} | {d['L1']['n_blocks']} | {fmt(d)} |")
    (rd / "test_metrics.md").write_text("\n".join(L) + "\n"); print("\n".join(L))


if __name__ == "__main__":
    main()
