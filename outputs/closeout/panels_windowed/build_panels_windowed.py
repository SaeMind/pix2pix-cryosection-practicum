#!/usr/bin/env python3
"""NextBrain windowed test panels, folds 5,1,2,3,4. Run from repo root: nice -n 19 pix2pix_env/bin/python outputs/closeout/panels_windowed/build_panels_windowed.py
Same slices as the existing panels' POSITIONAL rows (25%, 50%, 75% of the fold's test list). The two outcome-selected 'extreme' rows of the existing panels are NOT used (the brief: not chosen by score).
Inference only, ckpt_best.pt (checkpoint sha256 checked where stored). Window = 1st-99th percentile of the target inside the tissue mask (MRI > 0), shared across the Pix2Pix, Lookup and Target columns of each row; MRI windowed separately.
Display window only: the stored-vs-recomputed L1 check below is on UNWINDOWED images, and a mismatch means no figure is written for that fold. Loading, LUT fit and inference mirror outputs/closeout/panels/build_panels.py."""
import csv, hashlib, json, sys
from pathlib import Path
import numpy as np, torch
from PIL import Image
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
sys.path.insert(0, "."); from models import networks
torch.set_num_threads(2)
OUT = Path("outputs/closeout/panels_windowed"); root = Path("~/Data/NextBrain").expanduser(); N = 256
LEGEND = "Lookup = non-ML gray-level pixel-value matching from the training set (no trained model)"
CAPTION = "Display window only; metrics are computed on unwindowed images."
meta = None; rows_csv = []; bad = {}


def stored(k):
    if k == 5:
        d = json.load(open("outputs/nextbrain_fold5_he/score_best.json")); return d["per_slice_ids"], d["per_slice"]["pix2pix"]["L1"], d["per_slice"]["gray_level_LUT"]["L1"], d.get("checkpoint_sha256")
    R = json.load(open(f"outputs/nextbrain_fold{k}_he/results.json"))
    p = "outputs/nextbrain_fold3_he/baseline_per_slice.json" if k == 3 else f"outputs/recompute_baselines/fold{k}_baseline_per_slice.json"
    B = json.load(open(p)); assert B["per_slice_ids"] == R["per_slice_ids"]
    return R["per_slice_ids"], R["per_slice"]["L1"], B["per_slice"]["gray_level_LUT"]["L1"], R.get("checkpoint_sha256")


for k in (5, 1, 2, 3, 4):
    cfg = json.load(open(f"configs/nextbrain_fold{k}_he.json")); TARGET = cfg["target"]; excl = set(cfg["exclude_blocks"])
    if meta is None: meta = {f"{r['case_id']}/{r['block']}/{r['slice']}": r for r in csv.DictReader(open(cfg["metadata"]))}
    flagged = lambda r: f"{r['subject']}/{r['block']}" in excl

    def load(rid):
        m = meta[rid]; cd = root / f"Case{m['case_number']}"
        he = Image.open(cd / m[f"path_{TARGET}"]).convert("RGB"); mri = Image.open(cd / m["path_MRI"]).convert("L").resize(he.size, Image.BILINEAR)
        s = N / max(he.size); nw, nh = round(he.size[0] * s), round(he.size[1] * s); y0, x0 = (N - nh) // 2, (N - nw) // 2
        A = np.zeros((N, N), np.uint8); B = np.zeros((N, N, 3), np.uint8)
        A[y0:y0 + nh, x0:x0 + nw] = np.asarray(mri.resize((nw, nh), Image.BILINEAR)); B[y0:y0 + nh, x0:x0 + nw] = np.asarray(he.resize((nw, nh), Image.BILINEAR))
        return A, B

    sp = json.load(open(cfg["splits"])); te = sp["test"]; ids, sp_p, sp_l, ck_sha = stored(k); assert [r["id"] for r in te] == ids; n = len(ids)
    picks = [round(q * (n - 1)) for q in (0.25, 0.5, 0.75)]
    ckf = Path(f"outputs/nextbrain_fold{k}_he/ckpt_best.pt"); sha = hashlib.sha256(open(ckf, "rb").read()).hexdigest()
    if ck_sha and sha != ck_sha: print(f"fold {k}: ckpt sha256 {sha} != stored {ck_sha}; skipping", flush=True); bad[k] = "ckpt sha"; continue
    tr = [r["id"] for r in sp["train"] if not flagged(r)]; lsum = np.zeros((256, 3)); lcnt = np.zeros(256)
    for rid in tr:
        A, B = load(rid); m = A > 0
        for c in range(3): lsum[:, c] += np.bincount(A[m], weights=B[..., c][m].astype(np.float64), minlength=256)
        lcnt += np.bincount(A[m], minlength=256)
    have = np.where(lcnt > 0)[0]; lut = np.zeros((256, 3), np.float32)
    for c in range(3): lut[:, c] = np.interp(np.arange(256), have, lsum[have, c] / lcnt[have] / 255.0)
    print(f"fold {k}: LUT fit on {len(tr)} training records", flush=True)
    G = networks.define_G(1, 3, cfg["ngf"], cfg["netG"], cfg["norm"], cfg["use_dropout"]); ck = torch.load(ckf, map_location="cpu", weights_only=False); G.load_state_dict(ck["G"]); G.eval()
    tiles, ok_all = [], True
    with torch.no_grad():
        for r, i in enumerate(picks, 1):
            A, B = load(ids[i]); m = A > 0; tgt = B.astype(np.float32) / 255.0
            pr = ((G(torch.from_numpy(A)[None, None].float().div(127.5).sub(1))[0] + 1) / 2).clamp(0, 1).permute(1, 2, 0).numpy().astype(np.float32); lp = lut[A] * m[..., None]
            l1 = float(np.abs(pr - tgt)[m].mean()); l1l = float(np.abs(lp - tgt)[m].mean()); mp, ml = round(l1, 4) == round(sp_p[i], 4), round(l1l, 4) == round(sp_l[i], 4); ok_all &= (mp and ml)
            lo, hi = np.percentile(tgt[m], (1, 99)); win = lambda im: np.clip((im - lo) / max(hi - lo, 1e-6), 0, 1) * m[..., None]   # shared window (display only)
            mlo, mhi = np.percentile(A[m], (1, 99)); mri = np.clip((A.astype(np.float32) - mlo) / max(mhi - mlo, 1e-6), 0, 1)
            err = np.abs(pr - tgt).mean(axis=2) * m
            rows_csv.append(dict(fold=k, row=r, slice_id=ids[i], test_index=i, position=f"{int([25, 50, 75][r - 1])}%", window_lo=round(float(lo), 4), window_hi=round(float(hi), 4), mri_lo=round(float(mlo), 1), mri_hi=round(float(mhi), 1),
                                 pix2pix_L1_recomputed=round(l1, 6), lookup_L1_recomputed=round(l1l, 6), pix2pix_L1_stored=round(sp_p[i], 6), lookup_L1_stored=round(sp_l[i], 6), match=mp and ml))
            tiles.append((ids[i], [(mri, dict(cmap="gray", vmin=0, vmax=1)), (win(pr), {}), (win(lp), {}), (win(tgt), {}), (err, dict(cmap="magma", vmin=0, vmax=0.4))]))
    if not ok_all: bad[k] = "L1 mismatch"; print(f"fold {k}: unwindowed L1 MISMATCH vs stored; no figure written", flush=True); continue
    fig, axs = plt.subplots(3, 5, figsize=(11, 6.9))
    for r, (rid, row) in enumerate(tiles):
        for c, (im, kw) in enumerate(row):
            ax = axs[r, c]; ax.imshow(im, **kw); ax.set_xticks([]); ax.set_yticks([])
            if r == 0: ax.set_title(("MRI (1-99% window)", "Pix2Pix", "Lookup", "Target (H&E)", "Error |Pix2Pix - Target|")[c], fontsize=8)
        axs[r, 0].set_ylabel(rid.split("/", 1)[1] if False else rid, fontsize=6)
    fig.suptitle(f"NextBrain fold {k} ({ids[0].split('/')[0]}) test slices, Pix2Pix best-validation checkpoint. Positional slices (25/50/75%), not chosen by score.", fontsize=8)
    fig.text(0.01, 0.052, LEGEND, fontsize=7); fig.text(0.01, 0.03, CAPTION + " Window = 1st-99th percentile of the target inside the tissue mask, shared by Pix2Pix, Lookup and Target in each row; MRI windowed separately; error scale fixed 0-0.4.", fontsize=6)
    fig.text(0.01, 0.01, "Retrospective multi-dataset evaluation. One held-out donor, one seed; descriptive only.", fontsize=6); fig.tight_layout(rect=(0, 0.075, 1, 0.96))
    fig.savefig(OUT / f"fold{k}_panels_windowed.png", dpi=150); plt.close(fig); print(f"fold {k}: wrote panel", flush=True)
with open(OUT / "panels_windowed_index.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows_csv[0].keys())); w.writeheader(); w.writerows(rows_csv)
print("BAD:", bad); sys.exit(1 if bad else 0)
