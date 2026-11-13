"""Dataset #3 3D Pix2Pix training for one fold and one seed (PROTOCOL_DATASET3D.md; R2* -> thionin, patch 64 x 48 x 64, resize-convolution U-Net generator, 3D PatchGAN). Mirrors scripts/dataset3_train.py.
Opens ONLY the training donor's R2* and thionin volumes (never the test donor's thionin, never the test donor's R2*) and scores no test slice: there is no test or scoring call in this file.
Patches come from mpbench3d.patch_sampler.PatchSampler restricted to the fold's training region of splits/dataset3d_split.json (buffer and validation block are refused by the sampler). One epoch = N patches (config
patches_per_epoch, 500), 100 epochs (50 constant + 50 linear decay). After every epoch the validation block is run through overlapping-patch inference (uniform averaging) and scored on the 256 x 256 grid exactly as in 2D
(prediction resized with the 2D to_grid geometry, no quantization; target uint8 grid; mask thionin > 0). Saves ckpt_best.pt (lowest validation L1), ckpt_final.pt (epoch 100, PRIMARY), history.csv, a RUN_STARTED sentinel first
and a TRAINING_DONE sentinel last; refuses a non-empty output directory (a partial run is never overwritten or resumed); verifies the split JSON and config hashes against LOCK_HASHES.txt.
usage (protocol run): nice -n 19 pix2pix_env/bin/python -I scripts/dataset3d_train.py --fold A --seed 20261121 --out runs/dataset3d_foldA_seed20261121
check (no checkpoint, not a protocol seed): ... --fold A --seed 1 --epochs 1 --no-checkpoint --out <scratch dir>"""
import argparse, hashlib, json, random, sys, time
from pathlib import Path
import numpy as np
import torch, torch.nn as nn
from PIL import Image
from torch.optim.lr_scheduler import LambdaLR

ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT / "scripts")); sys.path.insert(0, str(ROOT))
from dataset3_common import slice_metrics
from mpbench import dataset3_io as io
from mpbench3d.models3d import PatchGAN3D, UNet3DGenerator, count_params
from mpbench3d.patch_sampler import PatchSampler

now = lambda: time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()


def locked(path):
    """SHA-256 of a repo file must equal its LOCK_HASHES.txt line."""
    want = {ln.split(None, 1)[1].strip(): ln.split()[0] for ln in (ROOT / "LOCK_HASHES.txt").read_text().splitlines() if ln and not ln.startswith("#") and len(ln.split()) == 2}.get(str(path))
    if want is None or sha(ROOT / path) != want: sys.exit(f"{path}: not in LOCK_HASHES.txt or hash differs; refusing to train")


def to_grid_float(x, n=io.GRID):
    """2D to_grid geometry (longer side to n, bilinear PIL mode F, centred, zero padded) without the uint8 rounding: float32 n x n in [0, 1]."""
    h, w = x.shape; s = n / max(h, w); nw, nh = round(w * s), round(h * s); y0, x0 = (n - nh) // 2, (n - nw) // 2
    r = np.asarray(Image.fromarray(np.ascontiguousarray(x, dtype=np.float32), mode="F").resize((nw, nh), Image.BILINEAR)); out = np.zeros((n, n), np.float32); out[y0:y0 + nh, x0:x0 + nw] = np.clip(r, 0.0, 1.0); return out


def starts(lo, length, p, s):
    hi = lo + length; pos = list(range(lo, hi - p + 1, s))
    if pos[-1] != hi - p: pos.append(hi - p)
    return pos


@torch.no_grad()
def infer(G, A, ya, yb, dev, patch=(64, 48, 64), stride_xz=32, stride_y=24, bs=8):
    """Overlapping-patch inference over y in [ya, yb] of the raw-layout volume A (x, y, z); uniform average of all patches covering a voxel; returns float32 in [0, 1], shape (X, yb - ya + 1, Z)."""
    px, py, pz = patch; X, _, Z = A.shape; L = yb - ya + 1; acc = np.zeros((X, L, Z), np.float32); cnt = np.zeros((X, L, Z), np.float32); G.eval()
    pos = [(x, y, z) for y in starts(ya, L, py, stride_y) for x in starts(0, X, px, stride_xz) for z in starts(0, Z, pz, stride_xz)]
    for i in range(0, len(pos), bs):
        chunk = pos[i:i + bs]; t = torch.from_numpy(np.stack([A[x:x + px, y:y + py, z:z + pz] for x, y, z in chunk]))[:, None].float().mul(2).sub(1).to(dev); o = ((G(t)[:, 0] + 1) / 2).clamp(0, 1).cpu().numpy()
        for (x, y, z), p in zip(chunk, o): acc[x:x + px, y - ya:y - ya + py, z:z + pz] += p; cnt[x:x + px, y - ya:y - ya + py, z:z + pz] += 1
    G.train(); return acc / np.maximum(cnt, 1)


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--data-dir", default="~/practicum_data/ahead"); ap.add_argument("--config", default="configs/dataset3d_pix2pix.json"); ap.add_argument("--split", default="splits/dataset3d_split.json")
    ap.add_argument("--fold", required=True, choices=["A", "B"]); ap.add_argument("--seed", type=int, required=True); ap.add_argument("--epochs", type=int, default=100); ap.add_argument("--out", required=True); ap.add_argument("--device", default=None)
    ap.add_argument("--no-checkpoint", action="store_true", help="check only: save nothing but history.csv; protocol seeds are refused")
    a = ap.parse_args(); cfg = json.load(open(ROOT / a.config)); E_cfg = cfg["epochs_const"] + cfg["epochs_decay"]; locked(a.split); locked(a.config)
    if a.no_checkpoint and a.seed in cfg["protocol_seeds"]: sys.exit("protocol seeds are not allowed with --no-checkpoint")
    if not a.no_checkpoint and (a.seed not in cfg["protocol_seeds"] or a.epochs != E_cfg): sys.exit(f"a protocol run needs a seed in {cfg['protocol_seeds']} and --epochs {E_cfg}")
    out = Path(a.out)
    if out.exists() and any(out.iterdir()): sys.exit(f"{out} already holds files (partial or finished run); refusing to overwrite")
    out.mkdir(parents=True, exist_ok=True)
    if not a.no_checkpoint: (out / "RUN_STARTED").write_text(f"{now()} fold {a.fold} seed {a.seed}\n")
    doc = json.load(open(ROOT / a.split)); f = doc["folds"][a.fold]; donor, test_donor = f["train_donor"], f["test_donor"]; assert donor != test_donor and f["normalization"]["r2star_input_train_donor"]["donor"] == donor
    tr0, tr1 = f["train_region"]; v0, v1 = f["val_block"]; lo, hi = f["extent"]; assert (lo, hi) == (min(tr0, v0), max(tr1, v1)); patch = tuple(cfg["patch"]); n = f["normalization"]
    r2lo, r2hi = n["r2star_input_train_donor"]["low_p1"], n["r2star_input_train_donor"]["high_p99.5"]; th_hi = n["thionin_target"]["high_p99.5"]
    # volumes: training donor only; raw layout (x, y, z) with absolute y (the extent is filled, everything else is 0)
    vr, vt = io.Dataset3Volume(a.data_dir, donor, "r2star"), io.Dataset3Volume(a.data_dir, donor, "thionin"); shape = (vr._by_k.shape[1], vr._by_k.shape[0], vr._by_k.shape[2]); A = np.zeros(shape, np.float32); B = np.zeros(shape, np.float32); mask = np.zeros(shape, bool)
    for k in range(lo, hi + 1):
        A[:, k, :] = io.normalize(vr.slice(k), r2lo, r2hi); B[:, k, :] = io.normalize(vt.slice(k), 0.0, th_hi); mask[:, k, :] = io.tissue_mask(vt._by_k[k])
    del vr
    val_t = {k: io.to_grid(B[:, k, :]) for k in range(v0, v1 + 1)}; del vt
    random.seed(a.seed); np.random.seed(a.seed); torch.manual_seed(a.seed)
    dev = torch.device(a.device) if a.device else torch.device("cuda" if torch.cuda.is_available() else "mps" if torch.backends.mps.is_available() else "cpu")
    G = UNet3DGenerator(1, 1, cfg["base"], cfg["depth"], norm=cfg["norm"], up=cfg["up"]).to(dev); D = PatchGAN3D(2, cfg["ndf"], cfg["n_layers_D"], norm=cfg["norm"]).to(dev)
    gan = nn.BCEWithLogitsLoss(); l1 = nn.L1Loss(); oG = torch.optim.Adam(G.parameters(), lr=cfg["lr"], betas=(cfg["beta1"], cfg["beta2"])); oD = torch.optim.Adam(D.parameters(), lr=cfg["lr"], betas=(cfg["beta1"], cfg["beta2"]))
    lam = lambda ep: 1.0 - max(0, ep + 1 - cfg["epochs_const"]) / float(cfg["epochs_decay"] + 1); sG, sD = LambdaLR(oG, lam), LambdaLR(oD, lam)
    if a.epochs != E_cfg: print(f"note: --epochs {a.epochs} != {E_cfg}; lr schedule truncated, not rescaled", flush=True)
    N = cfg["patches_per_epoch"]; ones = lambda t: torch.ones_like(t); zeros = lambda t: torch.zeros_like(t)
    meta = dict(fold=a.fold, seed=a.seed, cfg=a.config, cfg_sha256=sha(ROOT / a.config), split_sha256=sha(ROOT / a.split), train_donor=donor, patch=list(patch), r2star=[r2lo, r2hi], thionin_high=th_hi, params_G=count_params(G), params_D=count_params(D))
    print(f"{now()} fold {a.fold}; train donor {donor}; seed {a.seed}; device {dev}; train region {tr0}-{tr1} ({tr1 - tr0 + 1}); val block {v0}-{v1}; patch {patch}; N {N}; epochs {a.epochs}; params G {meta['params_G']:,} D {meta['params_D']:,}; cfg sha {meta['cfg_sha256'][:12]}; split sha {meta['split_sha256'][:12]}", flush=True)
    hist = open(out / "history.csv", "w"); hist.write("epoch,train_L1_patch,val_L1,val_SSIM,val_PSNR,val_L1_full,lr,train_seconds,val_seconds\n"); hist.flush(); best, best_ep = float("inf"), 0; G.train(); D.train()
    for ep in range(a.epochs):
        t0 = time.time(); sampler = PatchSampler(mask, {"train_donor": donor, "test_donor": test_donor, "train_slices": f["train_slices"], "val_slices": f["val_slices"], "test_slices": f["test_slices"], "buffer_slices": f["buffer_slices"]}, shape=patch, seed=a.seed + ep,
                                                  min_tissue_fraction=cfg["min_tissue_fraction"], donor=donor); sl_sum = torch.zeros((), device=dev)
        for _ in range(N):
            _, sl = sampler.sample(); At = torch.from_numpy(sampler.extract(A, sl).copy())[None, None].float().mul(2).sub(1).to(dev); Bt = torch.from_numpy(sampler.extract(B, sl).copy())[None, None].float().mul(2).sub(1).to(dev); fake = G(At)
            for p in D.parameters(): p.requires_grad = True
            oD.zero_grad(); pf, pr = D(torch.cat([At, fake.detach()], 1)), D(torch.cat([At, Bt], 1)); lD = 0.5 * (gan(pf, zeros(pf)) + gan(pr, ones(pr))); lD.backward(); oD.step()
            for p in D.parameters(): p.requires_grad = False
            oG.zero_grad(); pg = D(torch.cat([At, fake], 1)); l1v = l1(fake, Bt); lG = gan(pg, ones(pg)) + l1v * cfg["lambda_L1"]; lG.backward(); oG.step(); sl_sum = sl_sum + l1v.detach()
        lr = oG.param_groups[0]["lr"]; sG.step(); sD.step()
        if dev.type == "mps": torch.mps.synchronize()
        tsec = time.time() - t0; t1 = time.time(); pred = infer(G, A, v0, v1, dev, patch, cfg["val_stride_xz"], patch[1] // 2); per = {m: [] for m in ("L1", "SSIM", "PSNR", "L1_full")}
        for k in range(v0, v1 + 1):
            tg = val_t[k]; m = tg > 0
            if not m.any(): continue
            for mn, x in zip(("L1", "SSIM", "PSNR", "L1_full"), slice_metrics(to_grid_float(pred[:, k - v0, :]), tg.astype(np.float32) / 255.0, m)): per[mn].append(x)
        vsec = time.time() - t1; v = {m: float(np.mean(x)) for m, x in per.items()}; done = ep + 1
        if not a.no_checkpoint:
            if v["L1"] < best: best, best_ep = v["L1"], done; torch.save({"G": G.state_dict(), "epoch": done, "val_L1": best, **meta}, out / "ckpt_best.pt")
            if done == a.epochs: torch.save({"G": G.state_dict(), "epoch": done, "val_L1": v["L1"], **meta}, out / "ckpt_final.pt")
        hist.write(f"{done},{float(sl_sum) / N:.6f},{v['L1']:.6f},{v['SSIM']:.6f},{v['PSNR']:.4f},{v['L1_full']:.6f},{lr:.3e},{tsec:.1f},{vsec:.1f}\n"); hist.flush()
        print(f"{now()} epoch {done:3d}/{a.epochs} train_sec {tsec:.1f} val_sec {vsec:.1f} lr {lr:.2e} train_L1 {float(sl_sum) / N:.4f} val_L1 {v['L1']:.4f}" + (f" (best {best:.4f}@{best_ep})" if not a.no_checkpoint else ""), flush=True)
    hist.close()
    if not a.no_checkpoint: (out / "TRAINING_DONE").write_text(f"{now()} epochs {a.epochs}; best validation L1 {best:.6f} at epoch {best_ep}\n"); print(f"{now()} DONE: best val {best:.4f} at epoch {best_ep}", flush=True)


if __name__ == "__main__":
    main()
