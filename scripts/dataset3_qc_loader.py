"""Dataset #3 loader QC (training donor only) and optional full preprocessing. Never loads the test donor's thionin (the fold loader cannot).
QC: for each fold, 5 positional slices (10, 30, 50, 70, 90 % of the training donor's train slice list; not chosen by any score) are loaded and plotted (R2* | thionin | mask);
processed / failed / excluded counts are printed; the preprocessing rule table is written to outputs/dataset3/qc_loader_table.md.
usage: nice -n 19 pix2pix_env/bin/python scripts/dataset3_qc_loader.py                      -> outputs/dataset3/qc_loader_fold{A,B}.png, qc_loader_table.md
       nice -n 19 pix2pix_env/bin/python scripts/dataset3_qc_loader.py --full --fold A       -> outputs/dataset3/preproc/fold{A}_{train,val}.npz (ids, A, B) and fold{A}_test_inputs.npz (ids, A only)"""
import argparse, sys, time
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dataset3_common import Dataset3Fold
from mpbench import dataset3_io as io

ROOT = Path(__file__).resolve().parents[1]; OUT = ROOT / "outputs/dataset3"
ap = argparse.ArgumentParser(); ap.add_argument("--data-dir", default="~/practicum_data/ahead"); ap.add_argument("--fold", choices=["A", "B"]); ap.add_argument("--full", action="store_true"); a = ap.parse_args()
OUT.mkdir(parents=True, exist_ok=True); rows = []
for fold in ([a.fold] if a.fold else ["A", "B"]):
    t0 = time.time(); F = Dataset3Fold(fold, data_dir=a.data_dir, repo_root=str(ROOT)); listed = {s: len(F.f[k]) for s, k in (("train", "train_slices"), ("val", "val_slices"), ("test", "test_slices"))}
    if a.full:
        (OUT / "preproc").mkdir(exist_ok=True)
        for split in ("train", "val"):
            ids, A, B = F.arrays(split); np.savez_compressed(OUT / f"preproc/fold{fold}_{split}.npz", ids=np.array(ids), A=A, B=B); print(f"fold {fold} {split}: {A.shape} -> outputs/dataset3/preproc/fold{fold}_{split}.npz")
        ids, A = F.test_inputs(); np.savez_compressed(OUT / f"preproc/fold{fold}_test_inputs.npz", ids=np.array(ids), A=A); print(f"fold {fold} test inputs only: {A.shape}"); continue
    ks = F.train_slices; pick = [ks[int(round(q * (len(ks) - 1)))] for q in (0.1, 0.3, 0.5, 0.7, 0.9)]; processed, failed, tiles = 0, 0, []
    lo, hi = F.r2_train
    for k in pick:
        try:
            A = io.to_grid(io.normalize(F._r_tr.slice(k), lo, hi)); B = io.to_grid(io.normalize(F._t_tr.slice(k), 0.0, F.t_high)); processed += 1; tiles.append((k, A, B, B > 0))
        except Exception as e: failed += 1; print(f"fold {fold} slice {k} FAILED: {e}")
    excluded = len(F.skipped)
    print(f"fold {fold} (train donor {F.train_donor}, test donor {F.test_donor}): 5-slice sample processed {processed}, failed {failed}, excluded (empty, whole fold) {excluded}; listed train/val/test {listed}; usable {len(F.train_slices)}/{len(F.val_slices)}/{len(F.test_slices)}; seconds {time.time() - t0:.1f}")
    fig, axs = plt.subplots(len(tiles), 3, figsize=(7.5, 2.4 * len(tiles)))
    for r, (k, A, B, M) in enumerate(tiles):
        for c, (im, tt) in enumerate(((A, "R2* (input, uint8 grid)"), (B, "thionin (target, uint8 grid)"), (M.astype(np.uint8), "mask (thionin > 0 on grid)"))):
            axs[r, c].imshow(im, cmap="gray", vmin=0, vmax=255 if c < 2 else 1); axs[r, c].set_xticks([]); axs[r, c].set_yticks([])
            if r == 0: axs[r, c].set_title(tt, fontsize=7)
        axs[r, 0].set_ylabel(f"{F.train_donor}/y{k:03d}", fontsize=7)
    fig.suptitle(f"Dataset #3 loader QC, fold {fold}: training donor {F.train_donor}, positional train slices (coronal axis UNVERIFIED)", fontsize=8)
    fig.text(0.01, 0.005, "Normalized (R2* per donor; thionin from the training donor), bilinear resize to 256x256, uint8. Registration accuracy UNVERIFIED.", fontsize=5.5); fig.tight_layout(rect=(0, 0.02, 1, 0.96)); fig.savefig(OUT / f"qc_loader_fold{fold}.png", dpi=130); plt.close(fig)
    rows.append((fold, F, listed, processed, failed, excluded))
if rows:
    L = ["# Dataset #3 loader QC: preprocessing rule table", "", "Written by scripts/dataset3_qc_loader.py (training donor only; the test donor's thionin is never opened).", "",
         "| item | rule |", "|---|---|",
         "| source files | `mni_<donor>/Ahead_brain_<donor>_{MRI-quantitative-R2star,thionin}-mni2009b.nii.gz`, 394 x 466 x 378, 0.5 mm, RAS, float32; SHA-256 checked against SHA256SUMS.txt |",
         "| slice axis | voxel axis 1 (coronal; sectioning axis UNVERIFIED); slice = vol[:, k, :], 394 x 378 native |",
         "| non-finite voxels | set to 0 (background); tissue mask = finite and > 0 |",
         "| normalization (before resizing) | clip((x - low) / (high - low), 0, 1) inside the volume's own tissue mask, 0 outside; R2*: per donor, 1st / 99.5th percentile of the donor's own positive values; thionin: low 0, high = 99.5th percentile over the training donor's train slices |",
         "| resize | longer side 394 -> 256 (factor 0.6497), other side round(378 x 0.6497) = 246, BILINEAR on float32 (PIL mode F), centred, zero padded to 256 x 256; same function for input, target and mask source |",
         "| quantization | uint8 = round(255 x); 256 lookup levels |",
         "| evaluation mask | thionin > 0 on the resized uint8 grid (derived from the resized target, as Dataset #2) |", "",
         "| fold | train donor | test donor | listed train / val / test | usable train / val / test | 5-slice sample processed / failed | excluded (empty) | R2* low, high (train donor) | R2* low, high (test donor) | thionin high |", "|---|---|---|---|---|---|---|---|---|---|"]
    for fold, F, listed, p, f_, ex in rows:
        L.append(f"| {fold} | {F.train_donor} | {F.test_donor} | {listed['train']} / {listed['val']} / {listed['test']} | {len(F.train_slices)} / {len(F.val_slices)} / {len(F.test_slices)} | {p} / {f_} | {ex} | {F.r2_train[0]:.4g}, {F.r2_train[1]:.4g} | {F.r2_test[0]:.4g}, {F.r2_test[1]:.4g} | {F.t_high:.4g} |")
    (OUT / "qc_loader_table.md").write_text("\n".join(L) + "\n"); print("\n".join(L[-(len(rows) + 2):]))
