#!/usr/bin/env python3
"""Block-level outlier screen for the 5-donor NextBrain run (100-epoch schedule, best-validation checkpoint, seed 1234).
Reads ONLY stored per-slice scores; no model, no image, no split is touched.  Rule R6 of outlier_report.md: leave-one-out z of a
block's mean L1 against the other blocks of the same fold (ddof 1), per arm.  Writes a block table to --out (csv) and prints the top blocks."""
import argparse, csv, json
from collections import defaultdict
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
EXCLUDED = {"P85-18/28": "Case 4 block 28", "EX9-19/48": "Case 5 block 48"}


def fold_scores(k):
    """-> ids, {arm: {L1,SSIM,PSNR}} for fold k (arms: pix2pix, gray_level_LUT)."""
    if k == 5:
        d = json.load(open(ROOT / "outputs/nextbrain_fold5_he/score_best.json"))
        return d["per_slice_ids"], {a: d["per_slice"][a] for a in ("pix2pix", "gray_level_LUT")}
    R = json.load(open(ROOT / f"outputs/nextbrain_fold{k}_he/results.json"))
    bp = "outputs/nextbrain_fold3_he/baseline_per_slice.json" if k == 3 else f"outputs/recompute_baselines/fold{k}_baseline_per_slice.json"
    B = json.load(open(ROOT / bp)); assert B["per_slice_ids"] == R["per_slice_ids"]
    return R["per_slice_ids"], {"pix2pix": R["per_slice"], "gray_level_LUT": B["per_slice"]["gray_level_LUT"]}


def block_table():
    rows = []
    for k in range(1, 6):
        ids, arms = fold_scores(k)
        blocks = defaultdict(list)
        for i, rid in enumerate(ids):
            donor, blk, _ = rid.split("/"); blocks[(donor, blk)].append(i)
        for arm, m in arms.items():
            keys = sorted(blocks); L1 = {b: float(np.mean([m["L1"][i] for i in blocks[b]])) for b in keys}
            for b in keys:
                oth = np.array([L1[c] for c in keys if c != b]); z = (L1[b] - oth.mean()) / oth.std(ddof=1)
                ix = blocks[b]
                rows.append(dict(fold=k, donor=b[0], block=b[1], block_id=f"{b[0]}/{b[1]}", arm=arm, n_slices=len(ix), L1=L1[b],
                                 SSIM=float(np.mean([m["SSIM"][i] for i in ix])), PSNR=float(np.mean([m["PSNR"][i] for i in ix])),
                                 fold_block_median_L1=float(np.median(list(L1.values()))), z_loo=float(z), in_excluded_set=f"{b[0]}/{b[1]}" in EXCLUDED))
    return rows


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--out", default=str(ROOT / "results/outlier_diagnosis/block_scores_all.csv")); a = ap.parse_args()
    rows = block_table()
    with open(a.out, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    p = sorted([r for r in rows if r["arm"] == "pix2pix"], key=lambda r: -r["z_loo"])
    for r in p[:8]: print(r["block_id"], f"z={r['z_loo']:.2f} L1={r['L1']:.4f} n={r['n_slices']} excl={r['in_excluded_set']}")
