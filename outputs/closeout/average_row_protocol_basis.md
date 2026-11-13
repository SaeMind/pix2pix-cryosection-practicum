# NextBrain average row on the protocol basis and two sensitivity bases (Pix2Pix best-validation, lookup, mean image)

Retrospective multi-dataset evaluation. One held-out donor per fold, one seed; descriptive only, no significance claim, no clinical validation. Post hoc, unlocked analysis; computed from the stored per-slice values in `paired_diff_tables/long_all.csv` (no re-scoring, no training) by `scripts/nextbrain_basis_sensitivity.py`. `average_row.md` is not changed.

Cells are L1 / SSIM / PSNR (dB), mean over the slices of the population shown; the last row is the unweighted mean across the 5 donors (each donor counts once). The lookup is non-ML gray-level pixel-value matching from the training set (no trained model).

## 1. Protocol basis (each fold follows its governing document)

Basis: each fold follows its governing document (folds 1-3 whole; fold 4 excluding the 38 flagged records of P85-18/28; fold 5 whole).

| fold | donor | population | n slices | n blocks | Pix2Pix (L1 / SSIM / PSNR) | Lookup (L1 / SSIM / PSNR) | Mean image (L1 / SSIM / PSNR) | paired L1 d (Pix2Pix - lookup) [95% block CI] |
|---|---|---|---|---|---|---|---|---|
| 1 | P57-16 | whole | 1018 | 44 | 0.1493 / 0.4102 / 12.96 | 0.1501 / 0.4489 / 13.60 | 0.2619 / 0.2370 / 10.06 | -0.0008 [-0.0069, +0.0050] |
| 2 | P41-16 | whole | 938 | 40 | 0.1239 / 0.4935 / 14.12 | 0.1352 / 0.5218 / 15.23 | 0.3007 / 0.2836 / 9.17 | -0.0112 [-0.0178, -0.0048] |
| 3 | P58-16 | whole | 1045 | 40 | 0.1380 / 0.4766 / 13.64 | 0.1237 / 0.5195 / 14.81 | 0.2475 / 0.2951 / 10.35 | +0.0144 [+0.0085, +0.0197] |
| 4 | P85-18 | excl | 956 | 40 | 0.1487 / 0.4249 / 12.68 | 0.1560 / 0.4432 / 13.03 | 0.2632 / 0.2594 / 10.01 | -0.0073 [-0.0143, +0.0005] |
| 5 | EX9-19 | whole | 1077 | 48 | 0.1541 / 0.4953 / 13.24 | 0.2084 / 0.4584 / 12.33 | 0.2930 / 0.3252 / 9.66 | -0.0543 [-0.0615, -0.0452] |
| **mean, n = 5 donors** | - | - | - | - | **0.1428 / 0.4601 / 13.33** | **0.1547 / 0.4784 / 13.80** | **0.2733 / 0.2800 / 9.85** | **-0.0118** [-0.0347, +0.0055] |

## 2. All-whole basis (the basis of `average_row.md` and of the interval [-0.0350, +0.0049] in `paired_diff.md`)

Basis: all folds whole test set.

| fold | donor | population | n slices | n blocks | Pix2Pix (L1 / SSIM / PSNR) | Lookup (L1 / SSIM / PSNR) | Mean image (L1 / SSIM / PSNR) | paired L1 d (Pix2Pix - lookup) [95% block CI] |
|---|---|---|---|---|---|---|---|---|
| 1 | P57-16 | whole | 1018 | 44 | 0.1493 / 0.4102 / 12.96 | 0.1501 / 0.4489 / 13.60 | 0.2619 / 0.2370 / 10.06 | -0.0008 [-0.0069, +0.0050] |
| 2 | P41-16 | whole | 938 | 40 | 0.1239 / 0.4935 / 14.12 | 0.1352 / 0.5218 / 15.23 | 0.3007 / 0.2836 / 9.17 | -0.0112 [-0.0178, -0.0048] |
| 3 | P58-16 | whole | 1045 | 40 | 0.1380 / 0.4766 / 13.64 | 0.1237 / 0.5195 / 14.81 | 0.2475 / 0.2951 / 10.35 | +0.0144 [+0.0085, +0.0197] |
| 4 | P85-18 | whole | 994 | 41 | 0.1593 / 0.4104 / 12.44 | 0.1701 / 0.4258 / 12.73 | 0.2581 / 0.2539 / 10.24 | -0.0109 [-0.0208, -0.0015] |
| 5 | EX9-19 | whole | 1077 | 48 | 0.1541 / 0.4953 / 13.24 | 0.2084 / 0.4584 / 12.33 | 0.2930 / 0.3252 / 9.66 | -0.0543 [-0.0615, -0.0452] |
| **mean, n = 5 donors** | - | - | - | - | **0.1449 / 0.4572 / 13.28** | **0.1575 / 0.4749 / 13.74** | **0.2722 / 0.2789 / 9.90** | **-0.0126** [-0.0350, +0.0049] |

## 3. All-excluding-flagged basis (fold 4: 956; fold 5 excluding block EX9-19/48: 1,043 slices, 47 blocks)

Basis: all folds excluding flagged records (fold 5 excluding block EX9-19/48).

| fold | donor | population | n slices | n blocks | Pix2Pix (L1 / SSIM / PSNR) | Lookup (L1 / SSIM / PSNR) | Mean image (L1 / SSIM / PSNR) | paired L1 d (Pix2Pix - lookup) [95% block CI] |
|---|---|---|---|---|---|---|---|---|
| 1 | P57-16 | excl | 1018 | 44 | 0.1493 / 0.4102 / 12.96 | 0.1501 / 0.4489 / 13.60 | 0.2619 / 0.2370 / 10.06 | -0.0008 [-0.0069, +0.0050] |
| 2 | P41-16 | excl | 938 | 40 | 0.1239 / 0.4935 / 14.12 | 0.1352 / 0.5218 / 15.23 | 0.3007 / 0.2836 / 9.17 | -0.0112 [-0.0178, -0.0048] |
| 3 | P58-16 | excl | 1045 | 40 | 0.1380 / 0.4766 / 13.64 | 0.1237 / 0.5195 / 14.81 | 0.2475 / 0.2951 / 10.35 | +0.0144 [+0.0085, +0.0197] |
| 4 | P85-18 | excl | 956 | 40 | 0.1487 / 0.4249 / 12.68 | 0.1560 / 0.4432 / 13.03 | 0.2632 / 0.2594 / 10.01 | -0.0073 [-0.0143, +0.0005] |
| 5 | EX9-19 | excl | 1043 | 47 | 0.1431 / 0.5096 / 13.52 | 0.2007 / 0.4725 / 12.53 | 0.2942 / 0.3337 / 9.64 | -0.0576 [-0.0627, -0.0524] |
| **mean, n = 5 donors** | - | - | - | - | **0.1406 / 0.4630 / 13.38** | **0.1531 / 0.4812 / 13.84** | **0.2735 / 0.2817 / 9.85** | **-0.0125** [-0.0366, +0.0055] |

## Donor-level paired L1 difference (Pix2Pix minus lookup), the three bases

Method as `paired_diff.md`: mean of donor means, 95% CI from the two-stage bootstrap (donors with replacement, then blocks within each drawn donor; 10,000 resamples, seed 12345).

| basis | donor mean | 95% CI |
|---|---|---|
| protocol | -0.0118 | [-0.0347, +0.0055] |
| whole | -0.0126 | [-0.0350, +0.0049] |
| excluding | -0.0125 | [-0.0366, +0.0055] |
| earlier interval (`paired_diff.md`, `average_row.md`) | -0.0126 | [-0.0350, +0.0049] (basis: **whole**, all five folds whole) |

Cross-checks passed in the script: the whole and excluding rows reproduce `paired_diff.md` (-0.0126 [-0.0350, +0.0049] and -0.0125 [-0.0366, +0.0055]) to 4 decimals.
