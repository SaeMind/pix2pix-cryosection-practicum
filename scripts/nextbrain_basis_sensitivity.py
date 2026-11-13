"""NextBrain basis sensitivity (post hoc, unlocked, read-only): per-fold and 5-donor-mean L1 / SSIM / PSNR for Pix2Pix (best-validation), gray_level_LUT and mean_train_target, and the donor-level
paired L1 difference (Pix2Pix minus lookup) with the paired_diff.py two-stage bootstrap (donors, then blocks within donors; 10,000 resamples, seed 12345), on three bases:
  protocol  : each fold follows its governing document: folds 1-3 whole (no flagged test records), fold 4 excluding the 38 flagged records of P85-18/28 (956), fold 5 whole (1,077; PROTOCOL_FOLD5.md);
  whole     : every fold whole (the basis of paired_diff.md's [-0.0350, +0.0049] and of average_row.md);
  excluding : every fold excluding flagged records (fold 4: 956; fold 5 excluding block EX9-19/48: 1,043 slices, 47 blocks).
Reads paired_diff_tables/long_all.csv (stored per-slice values) only; imports paired_diff.py and schema_adapter.py without modifying them. Scores nothing, trains nothing.
usage: nice -n 19 pix2pix_env/bin/python -W ignore scripts/nextbrain_basis_sensitivity.py"""
import json, sys
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT))
import paired_diff as pdm
import schema_adapter as sa

ARMS = (("pix2pix", "Pix2Pix (best-val)"), ("gray_level_LUT", "Lookup"), ("mean_train_target", "Mean image")); METS = ("L1", "SSIM", "PSNR"); FOLDS = (1, 2, 3, 4, 5)
BASES = {"protocol": {1: "whole", 2: "whole", 3: "whole", 4: "excl", 5: "whole"}, "whole": {f: "whole" for f in FOLDS}, "excluding": {f: "excl" for f in FOLDS}}
BASIS_TEXT = {"protocol": "each fold follows its governing document (folds 1-3 whole; fold 4 excluding the 38 flagged records of P85-18/28; fold 5 whole)", "whole": "all folds whole test set", "excluding": "all folds excluding flagged records (fold 5 excluding block EX9-19/48)"}
rows = [r for r in sa.read_csv(ROOT / "paired_diff_tables/long_all.csv") if r["checkpoint"] == "best"]
cell = {}   # (fold, arm, metric) -> {slice_id: (value, block, flagged, donor)}
for r in rows: cell.setdefault((r["fold"], r["arm"], r["metric"]), {})[r["slice_id"]] = (float(r["value"]), r["block"], bool(r["flagged"]), r["donor"])
donors = {f: next(iter(cell[(f, "pix2pix", "L1")].values()))[3] for f in FOLDS}


def sel(f, arm, met, pop):
    d = cell[(f, arm, met)]; ids = sorted(d)
    keep = [i for i in ids if pop == "whole" or not d[i][2]]
    return ids, keep, d


out = {"script": "scripts/nextbrain_basis_sensitivity.py", "source": "paired_diff_tables/long_all.csv (best-validation checkpoint)", "bases": {}}
for bname, pops in BASES.items():
    per_fold = {}; per_donor = {}
    for f in FOLDS:
        pop = pops[f]; res = {"population": pop, "donor": donors[f]}
        for arm, _ in ARMS:
            for met in METS:
                ids, keep, d = sel(f, arm, met, pop); res[f"{arm}|{met}"] = float(np.mean([d[i][0] for i in keep])); res["n_slices"] = len(keep); res["n_blocks"] = len({d[i][1] for i in keep})
        p, why = pdm.pair(rows, f, "L1", "gray_level_LUT", "best"); assert p is not None, why
        keepm = np.ones(len(p["d"]), bool) if pop == "whole" else ~p["flagged"]; blocks = [b for b, k in zip(p["blocks"], keepm) if k]
        st = pdm.summarize(p["d"][keepm], blocks, "L1"); res.update(paired_L1_diff=st["mean_diff"], paired_ci95=st["ci95_block_bootstrap"], n_slices_paired=st["n_slices"])
        assert st["n_slices"] == res["n_slices"]; per_donor[donors[f]] = (p["d"][keepm], blocks); per_fold[f] = res
    means = np.array([per_fold[f]["paired_L1_diff"] for f in FOLDS]); ci = pdm.pooled_two_stage(per_donor, 10000, 12345)
    avg = {f"{arm}|{met}": float(np.mean([per_fold[f][f"{arm}|{met}"] for f in FOLDS])) for arm, _ in ARMS for met in METS}
    out["bases"][bname] = {"text": BASIS_TEXT[bname], "per_fold": {str(f): per_fold[f] for f in FOLDS}, "mean_5_donors": avg, "paired_L1_mean_of_donor_means": float(means.mean()), "paired_L1_ci95": ci["ci95_mean_of_donor_means"],
                           "paired_L1_slice_weighted_ci95": ci["ci95_slice_weighted"], "resamples": 10000, "seed": 12345}
# cross-checks against paired_diff.md
w, e = out["bases"]["whole"], out["bases"]["excluding"]
assert abs(w["paired_L1_mean_of_donor_means"] - (-0.0126)) < 6e-5 and abs(w["paired_L1_ci95"][0] - (-0.0350)) < 6e-5 and abs(w["paired_L1_ci95"][1] - 0.0049) < 6e-5, w
assert abs(e["paired_L1_mean_of_donor_means"] - (-0.0125)) < 6e-5 and abs(e["paired_L1_ci95"][0] - (-0.0366)) < 6e-5 and abs(e["paired_L1_ci95"][1] - 0.0055) < 6e-5, e
(ROOT / "outputs/closeout/average_row_protocol_basis.json").write_text(json.dumps(out, indent=1))
fm = lambda v, m: f"{v:.2f}" if m == "PSNR" else f"{v:.4f}"
cellf = lambda r, arm: " / ".join(fm(r[f"{arm}|{m}"], m) for m in METS)
L = ["# NextBrain average row on the protocol basis and two sensitivity bases (Pix2Pix best-validation, lookup, mean image)", "",
     "Retrospective multi-dataset evaluation. One held-out donor per fold, one seed; descriptive only, no significance claim, no clinical validation. Post hoc, unlocked analysis; computed from the stored per-slice values in `paired_diff_tables/long_all.csv` (no re-scoring, no training) by `scripts/nextbrain_basis_sensitivity.py`. `average_row.md` is not changed.", "",
     "Cells are L1 / SSIM / PSNR (dB), mean over the slices of the population shown; the last row is the unweighted mean across the 5 donors (each donor counts once). The lookup is non-ML gray-level pixel-value matching from the training set (no trained model).", ""]
for bname, title in (("protocol", "1. Protocol basis (each fold follows its governing document)"), ("whole", "2. All-whole basis (the basis of `average_row.md` and of the interval [-0.0350, +0.0049] in `paired_diff.md`)"), ("excluding", "3. All-excluding-flagged basis (fold 4: 956; fold 5 excluding block EX9-19/48: 1,043 slices, 47 blocks)")):
    b = out["bases"][bname]; L += [f"## {title}", "", f"Basis: {b['text']}.", "", "| fold | donor | population | n slices | n blocks | Pix2Pix (L1 / SSIM / PSNR) | Lookup (L1 / SSIM / PSNR) | Mean image (L1 / SSIM / PSNR) | paired L1 d (Pix2Pix - lookup) [95% block CI] |", "|---|---|---|---|---|---|---|---|---|"]
    for f in FOLDS:
        r = b["per_fold"][str(f)]; L.append(f"| {f} | {r['donor']} | {r['population']} | {r['n_slices']} | {r['n_blocks']} | {cellf(r, 'pix2pix')} | {cellf(r, 'gray_level_LUT')} | {cellf(r, 'mean_train_target')} | {r['paired_L1_diff']:+.4f} [{r['paired_ci95'][0]:+.4f}, {r['paired_ci95'][1]:+.4f}] |")
    a = b["mean_5_donors"]; L += [f"| **mean, n = 5 donors** | - | - | - | - | **{cellf(a, 'pix2pix')}** | **{cellf(a, 'gray_level_LUT')}** | **{cellf(a, 'mean_train_target')}** | **{b['paired_L1_mean_of_donor_means']:+.4f}** [{b['paired_L1_ci95'][0]:+.4f}, {b['paired_L1_ci95'][1]:+.4f}] |", ""]
L += ["## Donor-level paired L1 difference (Pix2Pix minus lookup), the three bases", "", "Method as `paired_diff.md`: mean of donor means, 95% CI from the two-stage bootstrap (donors with replacement, then blocks within each drawn donor; 10,000 resamples, seed 12345).", "",
      "| basis | donor mean | 95% CI |", "|---|---|---|"]
for bname in ("protocol", "whole", "excluding"): b = out["bases"][bname]; L.append(f"| {bname} | {b['paired_L1_mean_of_donor_means']:+.4f} | [{b['paired_L1_ci95'][0]:+.4f}, {b['paired_L1_ci95'][1]:+.4f}] |")
L += ["| earlier interval (`paired_diff.md`, `average_row.md`) | -0.0126 | [-0.0350, +0.0049] (basis: **whole**, all five folds whole) |", "", "Cross-checks passed in the script: the whole and excluding rows reproduce `paired_diff.md` (-0.0126 [-0.0350, +0.0049] and -0.0125 [-0.0366, +0.0055]) to 4 decimals.", ""]
(ROOT / "outputs/closeout/average_row_protocol_basis.md").write_text("\n".join(L)); print("\n".join(L))
