#!/usr/bin/env python3
"""Per-slice registration-proxy and intensity statistics for every block of the donors that contain a flagged outlier block.
READ-ONLY on ~/Data/NextBrain (raw archives are never written).  Uses the harness grid exactly as scripts/nextbrain_baselines_harness_grid.py get():
MRI resampled (bilinear) onto the H&E grid, pair scaled so the longer side is 256, zero-padded and centred to 256x256.  No model, no split, no score is used.

Registration is NOT measured directly (no landmarks/transforms exist in the repo; source README gives no registration error).  Proxies, all UNVERIFIED as registration measures:
  size_mismatch_px   max(|dH|,|dW|) between raw MRI and H&E canvases (header sizes)
  mri_upscale        max(H&E side)/max(MRI side): how far the MRI is stretched onto the H&E grid
  iou_mask           IoU of the MRI>0 mask and an H&E tissue mask (H&E non-white: channel spread > 20 or luminance < 200)
  he_only_frac       fraction of H&E tissue pixels outside the MRI mask;  mri_only_frac: MRI-mask pixels that are H&E background
  centroid_off_px    distance (256-grid px) between the two mask centroids
  bbox_ratio         H&E tissue bbox area / MRI mask bbox area
  r_lum              Pearson r between MRI gray level and H&E luminance inside (MRI mask AND H&E tissue)
Intensity: mri_mean, mri_sd (inside MRI mask), he_lum_mean (inside MRI mask), mask_frac (MRI>0 share of the 256 grid).
Output: one row per (donor, block): mean over the block's slices."""
import argparse, csv, sys
from collections import defaultdict
from multiprocessing import Pool
from pathlib import Path
import numpy as np
from PIL import Image

N = 256
FIELDS = ["size_mismatch_px", "mri_upscale", "iou_mask", "he_only_frac", "mri_only_frac", "centroid_off_px", "bbox_ratio", "r_lum", "mri_mean", "mri_sd", "he_lum_mean", "mask_frac"]


def bbox_area(m):
    ys, xs = np.where(m)
    return 0.0 if len(ys) == 0 else float((ys.max() - ys.min() + 1) * (xs.max() - xs.min() + 1))


def centroid(m):
    ys, xs = np.where(m)
    return np.array([ys.mean(), xs.mean()]) if len(ys) else np.array([np.nan, np.nan])


def slice_stats(job):
    root, m = job
    cd = Path(root) / f"Case{m['case_number']}"
    he = Image.open(cd / m["path_HE"]).convert("RGB"); mri0 = Image.open(cd / m["path_MRI"]).convert("L")
    raw_mri, raw_he = mri0.size, he.size
    mri = mri0.resize(he.size, Image.BILINEAR)
    s = N / max(he.size); nw, nh = round(he.size[0] * s), round(he.size[1] * s); y0, x0 = (N - nh) // 2, (N - nw) // 2
    A = np.zeros((N, N), np.uint8); B = np.zeros((N, N, 3), np.uint8)
    A[y0:y0 + nh, x0:x0 + nw] = np.asarray(mri.resize((nw, nh), Image.BILINEAR)); B[y0:y0 + nh, x0:x0 + nw] = np.asarray(he.resize((nw, nh), Image.BILINEAR))
    Bf = B.astype(np.float32); lum = 0.299 * Bf[..., 0] + 0.587 * Bf[..., 1] + 0.114 * Bf[..., 2]
    padded = B.max(axis=2) == 0
    he_t = (~padded) & (((B.max(2).astype(int) - B.min(2).astype(int)) > 20) | (lum < 200))
    mm = A > 0
    inter = (mm & he_t).sum(); union = (mm | he_t).sum()
    both = mm & he_t
    r = float(np.corrcoef(A[both].astype(np.float64), lum[both].astype(np.float64))[0, 1]) if both.sum() > 50 and A[both].std() > 0 and lum[both].std() > 0 else np.nan
    cm, ch = centroid(mm), centroid(he_t)
    out = dict(size_mismatch_px=float(max(abs(raw_mri[0] - raw_he[0]), abs(raw_mri[1] - raw_he[1]))),
               mri_upscale=float(max(raw_he) / max(raw_mri)),
               iou_mask=float(inter / union) if union else np.nan,
               he_only_frac=float((he_t & ~mm).sum() / max(he_t.sum(), 1)), mri_only_frac=float((mm & ~he_t).sum() / max(mm.sum(), 1)),
               centroid_off_px=float(np.linalg.norm(cm - ch)), bbox_ratio=bbox_area(he_t) / bbox_area(mm) if bbox_area(mm) else np.nan, r_lum=r,
               mri_mean=float(A[mm].mean()) if mm.any() else np.nan, mri_sd=float(A[mm].std()) if mm.any() else np.nan,
               he_lum_mean=float(lum[mm].mean()) if mm.any() else np.nan, mask_frac=float(mm.mean()))
    return (m["case_id"], m["block"]), out


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default="~/Data/NextBrain"); ap.add_argument("--meta", default="outputs/nextbrain_metadata/nextbrain_all_cases.csv")
    ap.add_argument("--donors", nargs="+", required=True); ap.add_argument("--out", required=True); ap.add_argument("--procs", type=int, default=4)
    a = ap.parse_args()
    root = str(Path(a.root).expanduser())
    meta = [r for r in csv.DictReader(open(a.meta)) if r["case_id"] in set(a.donors) and r["complete_nonempty_triplet"] == "True"]
    print(f"{len(meta)} slices from {a.donors}", file=sys.stderr)
    acc = defaultdict(lambda: defaultdict(list)); n = defaultdict(int)
    with Pool(a.procs) as p:
        for i, (key, st) in enumerate(p.imap_unordered(slice_stats, [(root, m) for m in meta], chunksize=8)):
            n[key] += 1
            for k, v in st.items(): acc[key][k].append(v)
            if i % 500 == 0: print(i, file=sys.stderr)
    with open(a.out, "w", newline="") as f:
        w = csv.writer(f); w.writerow(["donor", "block", "n_slices"] + FIELDS)
        for key in sorted(acc):
            w.writerow([key[0], key[1], n[key]] + [f"{np.nanmean(acc[key][k]):.6g}" for k in FIELDS])
