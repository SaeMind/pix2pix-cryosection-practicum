#!/usr/bin/env python3
"""Sensitivity analysis: L1/SSIM/PSNR for Pix2Pix and the gray-level lookup restricted to slices whose MRI-mask/tissue overlap exceeds 0.5.
STORED per-slice scores only (scripts/final_eval_lib.py loaders, same populations and checkpoints as results/final/final_table_*.csv) plus the per-slice overlap
written by scripts/sensitivity_overlap.py.  No training, no inference, no re-scoring.  Post hoc and exploratory; the 0.5 threshold is a judgment, not a standard.
Variants: iou (primary: IoU of input mask and tissue mask > 0.5) and mri_on_tissue (share of the input mask lying on tissue > 0.5).
Outputs in results/final/sensitivity_masked/: sensitivity_per_dataset.csv, sensitivity_per_unit.csv."""
import csv, sys
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE))
import final_eval_lib as L

OUT = L.ROOT / "results/final/sensitivity_masked"; THR = 0.5
BETTER = {"L1": lambda p, l: p < l, "SSIM": lambda p, l: p > l, "PSNR": lambda p, l: p > l}


def load_overlap():
    d = {}
    for r in csv.DictReader(open(OUT / "slice_overlap.csv")):
        d[(r["dataset"], r["slice_id"])] = (float(r["iou"]), float(r["mri_on_tissue"]))
    return d


def stats(units, keepmask):
    """units: list of Unit; keepmask: list of boolean arrays.  Returns dict with n, n_kept and per-arm per-metric means."""
    out = {"n_all": sum(len(u.ids) for u in units), "n_kept": int(sum(k.sum() for k in keepmask))}
    for tag, sel in (("all", [np.ones(len(u.ids), bool) for u in units]), ("kept", keepmask)):
        for arm in ("pix2pix", "lookup"):
            for m in L.METRICS:
                v = np.concatenate([u.scores[arm][m][s] for u, s in zip(units, sel)]) if sum(s.sum() for s in sel) else np.array([np.nan])
                out[f"{m}_{arm}_{tag}"] = float(v.mean())
    for m in L.METRICS:
        a = BETTER[m](out[f"{m}_pix2pix_all"], out[f"{m}_lookup_all"]); k = BETTER[m](out[f"{m}_pix2pix_kept"], out[f"{m}_lookup_kept"]) if out["n_kept"] else None
        out[f"{m}_p2p_better_all"], out[f"{m}_p2p_better_kept"] = a, k
        out[f"{m}_ordering_changed"] = (a != k) if k is not None else None
    return out


def main():
    ov = load_overlap(); units = L.all_units(); rows_u, rows_d = [], []
    for vi, variant in enumerate(("iou", "mri_on_tissue")):
        keep = {}
        for u in units:
            ids = [str(i) if not u.dataset.startswith("ds003590") else str(i) for i in u.ids]
            miss = [i for i in ids if (u.dataset, i) not in ov]
            if miss: raise SystemExit(f"overlap missing for {u.dataset} {u.unit}: {miss[:3]} ({len(miss)})")
            keep[id(u)] = np.array([ov[(u.dataset, i)][vi] > THR for i in ids])
        for u in units:
            r = {"variant": variant, "dataset": u.dataset, "unit": u.unit, "population": u.population}; r.update(stats([u], [keep[id(u)]])); rows_u.append(r)
        for ds in dict.fromkeys(u.dataset for u in units):
            us = [u for u in units if u.dataset == ds]; r = {"variant": variant, "dataset": ds, "n_units": len(us)}; r.update(stats(us, [keep[id(u)] for u in us])); rows_d.append(r)
    for name, rows in (("sensitivity_per_unit.csv", rows_u), ("sensitivity_per_dataset.csv", rows_d)):
        with open(OUT / name, "w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(dict.fromkeys(k for r in rows for k in r))); w.writeheader(); w.writerows(rows)
    for r in rows_d:
        ch = [m for m in L.METRICS if r[f"{m}_ordering_changed"]]
        print(f"{r['variant']:14s} {r['dataset'][:12]:12s} excluded {r['n_all']-r['n_kept']:4d}/{r['n_all']:4d}  L1 p2p {r['L1_pix2pix_all']:.4f}->{r['L1_pix2pix_kept']:.4f}  lut {r['L1_lookup_all']:.4f}->{r['L1_lookup_kept']:.4f}  ordering changed: {ch or 'none'}")
    print("per-unit ordering changes:")
    for r in rows_u:
        ch = [m for m in L.METRICS if r[f"{m}_ordering_changed"]]
        if ch: print("  ", r["variant"], r["dataset"][:12], r["unit"], ch)


if __name__ == "__main__":
    main()
