#!/usr/bin/env python3
"""Per-slice MRI-mask / tissue overlap for every stored test slice (NextBrain 5 donors, ds003590, Ahead).  READ-ONLY on the datasets; no model, no score, no split touched.
Definitions (on the 256x256 scoring grid; input mask = input > 0, the same mask NextBrain uses for scoring):
  tissue mask   NextBrain: H&E non-background (channel spread > 20 or luminance < 200; a fixed threshold, NOT validated).  ds003590 and Ahead: target > 0 (their scoring mask).
  iou           |input mask AND tissue| / |input mask OR tissue|            (primary overlap measure)
  mri_on_tissue |input mask AND tissue| / |input mask|                      (second variant: share of the input mask that lies on tissue)
Output: results/final/sensitivity_masked/slice_overlap.csv (dataset, unit, slice_id, iou, mri_on_tissue, input_mask_frac, tissue_frac).
Run (repo root):  nice -n 19 pix2pix_env/bin/python scripts/sensitivity_overlap.py"""
import csv, json, sys
from pathlib import Path
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "scripts"))
OUT = ROOT / "results/final/sensitivity_masked"; N = 256


def overlap(inp_mask, tissue):
    i = (inp_mask & tissue).sum(); u = (inp_mask | tissue).sum()
    return (float(i / u) if u else np.nan, float(i / inp_mask.sum()) if inp_mask.any() else np.nan, float(inp_mask.mean()), float(tissue.mean()))


def he_tissue(B):
    Bf = B.astype(np.float32); lum = 0.299 * Bf[..., 0] + 0.587 * Bf[..., 1] + 0.114 * Bf[..., 2]
    return (B.max(2) > 0) & (((B.max(2).astype(int) - B.min(2).astype(int)) > 20) | (lum < 200))


def nextbrain(rows):
    import final_eval_lib as L
    root = Path("~/Data/NextBrain").expanduser()
    meta = {f"{r['case_id']}/{r['block']}/{r['slice']}": r for r in csv.DictReader(open(ROOT / "outputs/nextbrain_metadata/nextbrain_all_cases.csv"))}
    for k, (ids, _arms) in L.load_nextbrain().items():
        for rid in ids:
            m = meta[rid]; cd = root / f"Case{m['case_number']}"
            he = Image.open(cd / m["path_HE"]).convert("RGB"); mri = Image.open(cd / m["path_MRI"]).convert("L").resize(he.size, Image.BILINEAR)
            s = N / max(he.size); nw, nh = round(he.size[0] * s), round(he.size[1] * s); y0, x0 = (N - nh) // 2, (N - nw) // 2
            A = np.zeros((N, N), np.uint8); B = np.zeros((N, N, 3), np.uint8)
            A[y0:y0 + nh, x0:x0 + nw] = np.asarray(mri.resize((nw, nh), Image.BILINEAR)); B[y0:y0 + nh, x0:x0 + nw] = np.asarray(he.resize((nw, nh), Image.BILINEAR))
            rows.append(("NextBrain (MRI to H&E)", f"fold {k}", rid) + overlap(A > 0, he_tissue(B)))
        print("nextbrain fold", k, flush=True)


def ds003590(rows):
    from dataset2_common import d2, open_volumes
    ids = json.load(open(ROOT / "qc/dataset2_test_scores/seed20261111_final.json"))["per_slice"]["ids"]
    doc = d2.load_frozen_split(repo_root=str(ROOT)); vols = open_volumes("~/practicum_data/ds003590/data", doc)
    for z in ids:
        A, Bm = vols.pair(int(z)); rows.append(("ds003590 (T2w to Nissl)", "single subject", str(z)) + overlap(A > 0, Bm.max(axis=2) > 0))
    print("ds003590", flush=True)


def ahead(rows):
    from dataset3_common import Dataset3Fold
    from mpbench import dataset3_io as io
    for fold in ("A", "B"):
        F = Dataset3Fold(fold, data_dir="~/practicum_data/ahead", repo_root=str(ROOT))
        ids = json.load(open(ROOT / f"outputs/dataset3/test_scores/fold{fold}_baselines.json"))["ids"]
        vol = io.Dataset3Volume("~/practicum_data/ahead", F.test_donor, "thionin"); lo, hi = F.r2_test
        for rid in ids:
            k = int(rid.split("/y")[1]); A = io.to_grid(io.normalize(F._r_te.slice(k), lo, hi)); Bm = io.to_grid(io.normalize(vol.slice(k), 0.0, F.t_high))
            rows.append(("Ahead (R2* to thionin)", f"fold {fold}", rid) + overlap(A > 0, Bm > 0))
        print("ahead fold", fold, flush=True)


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True); rows = []
    nextbrain(rows); ds003590(rows); ahead(rows)
    with open(OUT / "slice_overlap.csv", "w", newline="") as f:
        w = csv.writer(f); w.writerow(["dataset", "unit", "slice_id", "iou", "mri_on_tissue", "input_mask_frac", "tissue_frac"]); w.writerows(rows)
    print(len(rows), "slices")
