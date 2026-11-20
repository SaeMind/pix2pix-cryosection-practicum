> **Superseded by `outputs/closeout/average_row_protocol_basis.md`** (protocol basis: fold 4 excluding flagged records). This file keeps the earlier all-whole basis for reference; see `BASIS_NOTE.md`.

# NextBrain: average row across 5 held-out donors (MRI to H&E)

Retrospective multi-dataset evaluation. One held-out donor per fold, one seed; descriptive only, no significance claim, no clinical validation.

Table: per-fold rows above, then the unweighted mean across the 5 donors (mean of donor means; each donor counts once regardless of slice count). Cells are L1 / SSIM / PSNR (dB) on the whole test set of each fold. **n = 5 folds.**

Lookup = non-ML gray-level pixel-value matching from the training set (no trained model).

| fold | donor | n slices | checkpoint | status | Pix2Pix (L1 / SSIM / PSNR) | Lookup (L1 / SSIM / PSNR) | Mean image (L1 / SSIM / PSNR) | paired d (Pix2Pix - Lookup, L1) |
|---|---|---|---|---|---|---|---|---|
| 1 | P57-16 | 1018 | best-validation | EXPLORATORY (post hoc) | 0.1493 / 0.4102 / 12.96 | 0.1501 / 0.4489 / 13.60 | 0.2619 / 0.2370 / 10.06 | -0.0008 [-0.0069, +0.0050] |
| 2 | P41-16 | 938 | best-validation | EXPLORATORY (post hoc) | 0.1239 / 0.4935 / 14.12 | 0.1352 / 0.5218 / 15.23 | 0.3007 / 0.2836 / 9.17 | -0.0112 [-0.0178, -0.0048] |
| 3 | P58-16 | 1045 | best-validation | EXPLORATORY (post hoc) | 0.1380 / 0.4766 / 13.64 | 0.1237 / 0.5195 / 14.81 | 0.2475 / 0.2951 / 10.35 | +0.0144 [+0.0085, +0.0197] |
| 4 | P85-18 | 994 | best-validation | EXPLORATORY (post hoc) | 0.1593 / 0.4104 / 12.44 | 0.1701 / 0.4258 / 12.73 | 0.2581 / 0.2539 / 10.24 | -0.0109 [-0.0208, -0.0015] |
| 5 | EX9-19 | 1077 | best-validation | CONFIRMATORY | 0.1541 / 0.4953 / 13.24 | 0.2084 / 0.4584 / 12.33 | 0.2930 / 0.3252 / 9.66 | -0.0543 [-0.0615, -0.0452] |
| **mean, n = 5 folds** | - | - | - | - | **0.1449 / 0.4572 / 13.28** | **0.1575 / 0.4749 / 13.74** | **0.2722 / 0.2789 / 9.90** | **-0.0126** [-0.0350, +0.0049] |

## Primary checkpoint per fold

Every fold uses the **best-validation checkpoint** (`ckpt_best.pt`) as primary. Folds 1-4 were scored with that checkpoint only. Fold 5 (EX9-19) has the pre-registered primary on the best-validation checkpoint (the only CONFIRMATORY row, PROTOCOL_FOLD5.md); its final-epoch score exists but is secondary and is not used in this table.

## Paired L1 difference

Mean paired L1 difference (Pix2Pix minus lookup, negative favours Pix2Pix), copied from `paired_diff.md` section 1, population whole: mean of donor means **-0.0126**, 95% CI [-0.0350, +0.0049] (two-stage bootstrap over donors, 10000 resamples). Per-fold values are in the last column. The interval includes zero and the fold signs differ (fold 3 is positive), so with 5 donors this is a description of what was observed, not a detected difference.

## Caveats

- Only the fold 5 whole-test best-validation L1 comparison against the lookup is confirmatory; folds 1-4 and every pooled or averaged row are exploratory / post hoc.
- With 5 donors the donor-level Wilcoxon cannot go below p = 0.0625; no p-value is relied on here.
- Averages are unweighted across donors, so they differ slightly from the slice-weighted pooled rows in `results_consolidated.csv` (which are also reported there).
- Cross-check: this mean equals the `mean_of_donor_means` pooled_1-5 rows of `results_consolidated.csv` to within rounding.
