#!/usr/bin/env python3
"""Assemble results/outlier_diagnosis/outliers.csv: the 4 highest-z Pix2Pix blocks of the 5-donor NextBrain run, with scores and block-vs-donor-median image statistics.
Inputs (written by scripts/outlier_block_scores.py and scripts/outlier_block_image_stats.py): block_scores_all.csv, block_image_stats.csv.  No training, inference or scoring is run here.
Selection rule (stated because the request did not name the 4 entries): rank all blocks of all 5 folds by the leave-one-out z of the Pix2Pix block-mean L1 (rule R6 of outlier_report.md) and take the top 4.
Also writes outlier_context_spearman.csv: for each affected donor, Spearman rho between each image statistic and Pix2Pix block L1 over that donor's blocks."""
import csv, sys
from pathlib import Path
import numpy as np

D = Path(__file__).resolve().parents[1] / "results/outlier_diagnosis"
STATS = ["size_mismatch_px", "mri_upscale", "iou_mask", "he_only_frac", "mri_only_frac", "centroid_off_px", "bbox_ratio", "r_lum", "mri_mean", "mri_sd", "he_lum_mean", "mask_frac"]
EXCL = {"P85-18/28": "Case 4 block 28", "EX9-19/48": "Case 5 block 48"}


def rd(p): return list(csv.DictReader(open(p)))


def rank(x):
    x = np.asarray(x, float); o = np.argsort(x, kind="mergesort"); r = np.empty(len(x)); r[o] = np.arange(len(x))
    for v in np.unique(x):
        m = x == v; r[m] = r[m].mean()
    return r


def spearman(a, b):
    a, b = np.asarray(a, float), np.asarray(b, float); k = ~(np.isnan(a) | np.isnan(b))
    if k.sum() < 4 or np.ptp(a[k]) == 0: return float("nan")
    return float(np.corrcoef(rank(a[k]), rank(b[k]))[0, 1])


def main():
    sc = rd(D / "block_scores_all.csv"); im = {(r["donor"], r["block"]): r for r in rd(D / "block_image_stats.csv")}
    p2p = {(r["donor"], r["block"]): r for r in sc if r["arm"] == "pix2pix"}; lut = {(r["donor"], r["block"]): r for r in sc if r["arm"] == "gray_level_LUT"}
    top = sorted(p2p.values(), key=lambda r: -float(r["z_loo"]))[:4]
    rows, spear = [], []
    for rank_i, r in enumerate(top, 1):
        d, b = r["donor"], r["block"]; key = (d, b); l = lut[key]
        donor_blocks = [k for k in p2p if k[0] == d]
        row = dict(rank=rank_i, donor=d, case=f"Case {int(r['fold'])}", fold=r["fold"], block=b, block_id=f"{d}/{b}", n_slices=r["n_slices"],
                   in_excluded_set=("yes: " + EXCL[f"{d}/{b}"]) if f"{d}/{b}" in EXCL else "no",
                   p2p_L1=float(r["L1"]), p2p_SSIM=float(r["SSIM"]), p2p_PSNR=float(r["PSNR"]), p2p_L1_z_loo=float(r["z_loo"]),
                   lut_L1=float(l["L1"]), lut_SSIM=float(l["SSIM"]), lut_PSNR=float(l["PSNR"]), lut_L1_z_loo=float(l["z_loo"]),
                   donor_median_p2p_L1=float(np.median([float(p2p[k]["L1"]) for k in donor_blocks])), donor_median_lut_L1=float(np.median([float(lut[k]["L1"]) for k in donor_blocks])),
                   arms_both_fail=("yes" if float(l["z_loo"]) > 2 else "no"))
        row["p2p_L1_over_donor_median"] = row["p2p_L1"] / row["donor_median_p2p_L1"]
        row["lut_L1_over_donor_median"] = row["lut_L1"] / row["donor_median_lut_L1"]
        row["p2p_over_lut_L1"] = row["p2p_L1"] / row["lut_L1"]
        row["donor_median_p2p_over_lut_L1"] = float(np.median([float(p2p[k]["L1"]) / float(lut[k]["L1"]) for k in donor_blocks]))
        for s in STATS:
            vals = np.array([float(im[k][s]) for k in donor_blocks if k in im]); med = float(np.nanmedian(vals)); v = float(im[key][s])
            mad = float(np.nanmedian(np.abs(vals - med))) * 1.4826
            row[f"{s}"] = v; row[f"{s}_donor_median"] = med; row[f"{s}_robust_z"] = (v - med) / mad if mad > 0 else float("nan")
        rows.append(row)
        if d not in [s_["donor"] for s_ in spear]:
            ks = [k for k in donor_blocks if k in im]; y = [float(p2p[k]["L1"]) for k in ks]
            sp = dict(donor=d, n_blocks=len(ks)); sp.update({s: spearman([float(im[k][s]) for k in ks], y) for s in STATS}); spear.append(sp)
    with open(D / "outliers.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    with open(D / "outlier_context_spearman.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(spear[0])); w.writeheader(); w.writerows(spear)
    for r in rows:
        print(r["block_id"], r["in_excluded_set"], f"p2p {r['p2p_L1']:.3f} (med {r['donor_median_p2p_L1']:.3f}) lut {r['lut_L1']:.3f} (med {r['donor_median_lut_L1']:.3f}) both_fail={r['arms_both_fail']}")
        for s in STATS: print(f"   {s:18s} {r[s]:9.3f}  donor median {r[s+'_donor_median']:9.3f}  robust z {r[s+'_robust_z']:7.1f}")
    for sp in spear: print(sp)


if __name__ == "__main__":
    main()
