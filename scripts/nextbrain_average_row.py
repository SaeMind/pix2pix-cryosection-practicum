"""NextBrain average row: per-fold rows and the unweighted mean across the 5 donors (folds), primary checkpoint, population 'whole'.
Reads outputs/closeout/results_consolidated.csv and paired_diff.md; computes nothing from images and scores nothing. Descriptive only; no significance claim.
usage: nice -n 19 python3 scripts/nextbrain_average_row.py  -> outputs/closeout/average_row.md"""
import csv, re
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[1]; ARMS = (("pix2pix", "Pix2Pix"), ("gray_level_LUT", "Lookup"), ("mean_train_target", "Mean image")); METS = ("L1", "SSIM", "PSNR")
LEGEND = "Lookup = non-ML gray-level pixel-value matching from the training set (no trained model)"
rows = [r for r in csv.DictReader(open(ROOT / "outputs/closeout/results_consolidated.csv")) if r["scope"] == "fold" and r["population"] == "whole"]
ck = {}
for r in rows: ck.setdefault(r["fold"], set()).add(r["checkpoint"])
# primary = best-validation checkpoint (PROTOCOL_FOLD5.md primary; folds 1-4 were scored with the best-validation checkpoint only); fold 5 additionally has an exploratory 'final' score that is not used here
prim = [r for r in rows if r["checkpoint"] == "best"]; folds = sorted({r["fold"] for r in prim}); assert folds == ["1", "2", "3", "4", "5"], folds
cell = {(r["fold"], r["arm"], r["metric"]): float(r["mean"]) for r in prim}; meta = {r["fold"]: (r["donor"], int(r["n_slices"]), r["status"]) for r in prim}
avg = {(a, m): float(np.mean([cell[(f, a, m)] for f in folds])) for a, _ in ARMS for m in METS}
# cross-check against the consolidated table's own pooled_1-5 mean_of_donor_means rows
pooled = {(r["arm"], r["metric"]): float(r["mean"]) for r in csv.DictReader(open(ROOT / "outputs/closeout/results_consolidated.csv")) if r["scope"] == "pooled_1-5" and r["aggregate"] == "mean_of_donor_means"}
assert all(abs(avg[k] - pooled[k]) < 5e-4 for k in avg), "average differs from consolidated pooled_1-5 mean_of_donor_means"
pd = (ROOT / "paired_diff.md").read_text()
sec = pd.split("# 1. PRIMARY")[1].split("### Pooled (cluster = donor), population: whole")[0]; d_fold = {m[0]: (float(m[1]), m[2]) for m in re.findall(r"^\| (\d) \| \S+ \| \d+ \| \d+ \| ([+-]\d\.\d+) \| (\[[^\]]+\])", sec.split("population: whole")[1].split("population: excluding flagged")[0], re.M)}
pl = pd.split("### Pooled (cluster = donor), population: whole")[1].split("\n")[2]; mm = re.search(r"mean of donor means ([+-]\d\.\d+), 95% CI (\[[^\]]+\])", pl); dmean, dci = float(mm.group(1)), mm.group(2)
assert sorted(d_fold) == folds and abs(np.mean([v[0] for v in d_fold.values()]) - dmean) < 6e-4, "paired_diff per-fold mean differs from its pooled mean of donor means (beyond rounding)"
fmt = lambda f, a: " / ".join(f"{cell[(f, a, m)]:.4f}" if m != "PSNR" else f"{cell[(f, a, m)]:.2f}" for m in METS)
favg = lambda a: " / ".join(f"{avg[(a, m)]:.4f}" if m != "PSNR" else f"{avg[(a, m)]:.2f}" for m in METS)
L = ["# NextBrain: average row across 5 held-out donors (MRI to H&E)", "",
     "Retrospective multi-dataset evaluation. One held-out donor per fold, one seed; descriptive only, no significance claim, no clinical validation.", "",
     "Table: per-fold rows above, then the unweighted mean across the 5 donors (mean of donor means; each donor counts once regardless of slice count). Cells are L1 / SSIM / PSNR (dB) on the whole test set of each fold. **n = 5 folds.**", "",
     f"{LEGEND}.", "",
     "| fold | donor | n slices | checkpoint | status | Pix2Pix (L1 / SSIM / PSNR) | Lookup (L1 / SSIM / PSNR) | Mean image (L1 / SSIM / PSNR) | paired d (Pix2Pix - Lookup, L1) |", "|---|---|---|---|---|---|---|---|---|"]
for f in folds: L.append(f"| {f} | {meta[f][0]} | {meta[f][1]} | best-validation | {meta[f][2]} | " + " | ".join(fmt(f, a) for a, _ in ARMS) + f" | {d_fold[f][0]:+.4f} {d_fold[f][1]} |")
L.append(f"| **mean, n = 5 folds** | - | - | - | - | " + " | ".join(f"**{favg(a)}**" for a, _ in ARMS) + f" | **{dmean:+.4f}** {dci} |")
L += ["", "## Primary checkpoint per fold", "",
      "Every fold uses the **best-validation checkpoint** (`ckpt_best.pt`) as primary. Folds 1-4 were scored with that checkpoint only. Fold 5 (EX9-19) has the pre-registered primary on the best-validation checkpoint (the only CONFIRMATORY row, PROTOCOL_FOLD5.md); its final-epoch score exists but is secondary and is not used in this table.", "",
      "## Paired L1 difference", "",
      f"Mean paired L1 difference (Pix2Pix minus lookup, negative favours Pix2Pix), copied from `paired_diff.md` section 1, population whole: mean of donor means **{dmean:+.4f}**, 95% CI {dci} (two-stage bootstrap over donors, 10000 resamples). Per-fold values are in the last column. The interval includes zero and the fold signs differ (fold 3 is positive), so with 5 donors this is a description of what was observed, not a detected difference.", "",
      "## Caveats", "",
      "- Only the fold 5 whole-test best-validation L1 comparison against the lookup is confirmatory; folds 1-4 and every pooled or averaged row are exploratory / post hoc.",
      "- With 5 donors the donor-level Wilcoxon cannot go below p = 0.0625; no p-value is relied on here.",
      "- Averages are unweighted across donors, so they differ slightly from the slice-weighted pooled rows in `results_consolidated.csv` (which are also reported there).",
      f"- Cross-check: this mean equals the `mean_of_donor_means` pooled_1-5 rows of `results_consolidated.csv` to within rounding.", ""]
(ROOT / "outputs/closeout/average_row.md").write_text("\n".join(L)); print("\n".join(L))
