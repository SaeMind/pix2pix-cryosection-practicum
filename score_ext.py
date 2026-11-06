#!/usr/bin/env python3
"""score_ext.py: one-time TEST scoring of an extension checkpoint (EXTENSION_PLAN.md section 6). Unlocked, EXPLORATORY (post hoc). Not score_fold.py (fixed to fold 5) and not
scripts/eval_nextbrain_test_fold.py (locked); the load()/metrics()/boot() code below is copied from the latter unchanged.
usage: nice -n 5 pix2pix_env/bin/python score_ext.py --config configs/nextbrain_fold1_he.json --root ~/Data/NextBrain --checkpoint {best,final} [--ext_dir outputs/nextbrain_fold1_he_ext]

Two checkpoints are pre-specified, each scored at most once: `best` = <ext_dir>/ckpt_best.pt (best validation L1 within the extension epochs) and `final` = <ext_dir>/ckpt_ep<N>.pt with N = final_epoch in EXT_DONE.txt.
Guards, in order, all before any test image is read: (1) EXT_DONE.txt and EXT_START.json exist; (2) this file's SHA-256 equals `score_ext_sha256` frozen in EXT_START.json at launch; (3) the original start checkpoint was unchanged
(EXT_DONE start_ckpt_unchanged: True); (4) the checkpoint file exists; (5) the sentinel <ext_dir>/.scored_ext_<checkpoint> is created atomically (O_EXCL): if it exists the script refuses, and if a run crashes after the sentinel exists it is NOT
deleted or recreated except by a logged deviation. Output: <ext_dir>/score_ext_<checkpoint>.json (+ .md) in the folds 1-4 results.json schema (schema_adapter.py reads it) with checkpoint = "ext_best" / "ext_final".
Debug-only flag --synthetic_npz (arrays TeA, TeB, ids) is used by tests/test_train_ext.py; it marks the output synthetic."""
import argparse, csv, hashlib, json, os, sys, time
from pathlib import Path
import numpy as np

REPO = Path(__file__).resolve().parent


def refuse(msg):
    sys.stderr.write("REFUSED: " + msg + "\n"); sys.exit(2)


def sha256_file(p, chunk=1 << 22):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(chunk), b""): h.update(b)
    return h.hexdigest()


def kv(path):
    return dict(l.split(": ", 1) for l in Path(path).read_text().splitlines() if ": " in l)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0]); ap.add_argument("--config", required=True); ap.add_argument("--root"); ap.add_argument("--ext_dir"); ap.add_argument("--checkpoint", required=True, choices=["best", "final"])
    ap.add_argument("--device", default="auto", choices=["auto", "cpu"]); ap.add_argument("--synthetic_npz"); a = ap.parse_args(argv)
    os.chdir(REPO); sys.path.insert(0, str(REPO))
    cfg = json.load(open(a.config)); fold = cfg["fold"]; od = Path(a.ext_dir or f"outputs/nextbrain_fold{fold}_he_ext")
    if not (od / "EXT_DONE.txt").is_file() or not (od / "EXT_START.json").is_file(): refuse("EXT_DONE.txt / EXT_START.json missing: the extension has not finished")
    ms = json.load(open(od / "EXT_START.json")); done = kv(od / "EXT_DONE.txt"); me = sha256_file(__file__)
    if ms.get("score_ext_sha256") != me: refuse(f"score_ext.py hash {me} differs from the hash frozen at launch ({ms.get('score_ext_sha256')}); a change after launch needs a logged deviation")
    if done.get("start_ckpt_unchanged") != "True": refuse("the original start checkpoint changed during the extension (EXT_DONE.txt)")
    ckf = od / ("ckpt_best.pt" if a.checkpoint == "best" else done["final_checkpoint"])
    if not ckf.is_file(): refuse(f"checkpoint not found: {ckf}")
    sent = od / f".scored_ext_{a.checkpoint}"
    try: fd = os.open(sent, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
    except FileExistsError: refuse(f"{sent} exists: this extension checkpoint has already been scored (or a scoring run started); it is allowed exactly once")
    ck_sha = sha256_file(ckf); os.write(fd, f"{time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())} checkpoint={a.checkpoint} file={ckf.name} sha256={ck_sha} score_ext_sha256={me}\n".encode()); os.close(fd)
    import torch
    from models import networks
    dev = torch.device("cpu") if a.device == "cpu" else torch.device("cuda" if torch.cuda.is_available() else "mps" if torch.backends.mps.is_available() else "cpu")
    excl = set(cfg["exclude_blocks"]); N = cfg["image_size"]; TARGET = cfg["target"]
    G = networks.define_G(1, 3, cfg["ngf"], cfg["netG"], cfg["norm"], cfg["use_dropout"]).to(dev)
    ck = torch.load(ckf, map_location="cpu", weights_only=False); G.load_state_dict(ck["G"]); G.eval()
    from skimage.metrics import structural_similarity as ssim
    if a.synthetic_npz:
        z = np.load(a.synthetic_npz); TeA, TeB = z["TeA"], z["TeB"]; ids = [str(i) for i in z["ids"]]; te = [dict(id=i, subject=i.split("/")[0], block=i.split("/")[1]) for i in ids]
        get = lambda k, r: (TeA[k], TeB[k])
    else:
        from PIL import Image
        S = json.load(open(cfg["splits"])); te = S["test"]; root = Path(a.root or cfg["data_root"]).expanduser()
        meta = {f"{r['case_id']}/{r['block']}/{r['slice']}": r for r in csv.DictReader(open(cfg["metadata"]))}

        def get(k, r):   # copy of load() in scripts/eval_nextbrain_test_fold.py
            m = meta[r["id"]]; cd = root / f"Case{m['case_number']}"
            he = Image.open(cd / m[f"path_{TARGET}"]).convert("RGB"); mri = Image.open(cd / m["path_MRI"]).convert("L").resize(he.size, Image.BILINEAR)
            s = N / max(he.size); nw, nh = round(he.size[0] * s), round(he.size[1] * s); y0, x0 = (N - nh) // 2, (N - nw) // 2
            A = np.zeros((N, N), np.uint8); B = np.zeros((N, N, 3), np.uint8)
            A[y0:y0 + nh, x0:x0 + nw] = np.asarray(mri.resize((nw, nh), Image.BILINEAR)); B[y0:y0 + nh, x0:x0 + nw] = np.asarray(he.resize((nw, nh), Image.BILINEAR))
            return A, B
    flagged = lambda r: f"{r['subject']}/{r['block']}" in excl

    def metrics(pred, tgt, mask):   # copy
        d = np.abs(pred - tgt)[mask]; l1 = float(d.mean()); mse = float(((pred - tgt)[mask] ** 2).mean())
        _, smap = ssim(tgt, pred, channel_axis=2, data_range=1.0, full=True)
        return l1, float(smap.mean(axis=2)[mask].mean()), float(10 * np.log10(1.0 / max(mse, 1e-12)))

    def boot(vals, blocks, B=10000):   # copy
        ub = sorted(set(blocks)); idx = {b: i for i, b in enumerate(ub)}; bi = np.array([idx[b] for b in blocks])
        sums = np.bincount(bi, weights=vals, minlength=len(ub)); cnt = np.bincount(bi, minlength=len(ub)); draw = np.random.RandomState(12345).randint(0, len(ub), size=(B, len(ub)))
        m = sums[draw].sum(1) / cnt[draw].sum(1); return [float(np.percentile(m, 2.5)), float(np.percentile(m, 97.5))]

    METS = ("L1", "SSIM", "PSNR"); per = {m: [] for m in METS}
    with torch.no_grad():
        for k, r in enumerate(te):
            A, B = get(k, r); m = A > 0
            pr = ((G(torch.from_numpy(A)[None, None].float().div(127.5).sub(1).to(dev))[0] + 1) / 2).clamp(0, 1).permute(1, 2, 0).cpu().numpy().astype(np.float32)
            for mn, x in zip(METS, metrics(pr, B.astype(np.float32) / 255.0, m)): per[mn].append(x)
    keep = np.array([not flagged(r) for r in te])

    def summ(sel):
        recs = [r for r, k in zip(te, sel) if k]; blocks = [f"{r['subject']}/{r['block']}" for r in recs]
        return {mn: dict(mean=float(np.mean(np.array(v)[sel])), sd=float(np.std(np.array(v)[sel], ddof=1)), ci95_block_bootstrap=boot(np.array(v)[sel], blocks), n_slices=int(sel.sum()), n_blocks=len(set(blocks))) for mn, v in per.items()}

    res = dict(label="EXPLORATORY (post hoc)", synthetic=bool(a.synthetic_npz), fold=fold, target=TARGET, test_case=te[0]["subject"], checkpoint=f"ext_{a.checkpoint}", checkpoint_file=ckf.name, checkpoint_sha256=ck_sha,
               best_epoch=int(ck["epoch"]), best_val_L1=float(ck["val_L1"]), n_test=len(te), n_test_flagged=int((~keep).sum()), primary_excl_flagged=summ(keep), secondary_incl_flagged=summ(np.ones(len(te), bool)),
               extension=dict(start_ckpt_sha256=ms["start_ckpt_sha256"], start_epoch=ms["start_epoch"], lr=ms["lr_set_to"], sd20_reference=ms["sd20_reference"], orig_best_val=ms["orig_best_val"], stop_reason=done.get("reason"), final_epoch=int(done["final_epoch"])),
               per_slice={mn: v for mn, v in per.items()}, per_slice_ids=[r["id"] for r in te])
    out = od / f"score_ext_{a.checkpoint}.json"; json.dump(res, open(out, "w"))
    f = lambda d, m: f"{d[m]['mean']:.4f} ({d[m]['sd']:.4f}) [{d[m]['ci95_block_bootstrap'][0]:.4f}, {d[m]['ci95_block_bootstrap'][1]:.4f}]"
    L = [f"# Fold {fold} constant-LR extension, test result: {a.checkpoint} checkpoint ({ckf.name}, epoch {res['best_epoch']}) -- EXPLORATORY (post hoc)", "",
         "Retrospective multi-dataset evaluation. One held-out donor, one seed, one fold: within-donor description only, no significance claims, no clinical validation. Scored once. Compare with the original run's results.json (not done here).", "",
         "| set | L1 mean (SD) [95% CI] | SSIM | PSNR | n |", "|---|---|---|---|---|"] + [f"| {nm} | {f(d, 'L1')} | {f(d, 'SSIM')} | {f(d, 'PSNR')} | {d['L1']['n_slices']} |" for nm, d in (("primary (excl. flagged)", res["primary_excl_flagged"]), ("secondary (incl. flagged)", res["secondary_incl_flagged"]))]
    out.with_suffix(".md").write_text("\n".join(L) + "\n"); print(f"wrote {out} sha256 {sha256_file(out)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
