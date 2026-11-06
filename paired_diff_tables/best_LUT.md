# Paired difference, Pix2Pix minus gray_level_LUT (L1, best-validation checkpoint)

Retrospective multi-dataset evaluation. d = Pix2Pix minus comparator on the same slice (negative favours Pix2Pix).
Wilcoxon p is a sensitivity check only (correlated slices; anti-conservative). Folds 1-4 and all pooled rows are exploratory / post hoc; no result is extended beyond the folds analysed.

## Per fold, population: whole

| fold | donor | n slices | n blocks | mean d | 95% CI (block bootstrap) | Wilcoxon p | dz | label | reading |
|---|---|---|---|---|---|---|---|---|---|
| 1 | P57-16 | 1018 | 44 | -0.0008 | [-0.0069, +0.0050] | 0.137 | -0.03 | exploratory / post hoc | no difference detected in fold 1 (P57-16) |
| 2 | P41-16 | 938 | 40 | -0.0112 | [-0.0178, -0.0048] | 7.72e-46 | -0.30 | exploratory / post hoc | lower L1 than the gray-level lookup in fold 2 (P41-16) |
| 3 | P58-16 | 1045 | 40 | +0.0144 | [+0.0085, +0.0197] | 1.35e-38 | 0.37 | exploratory / post hoc | higher L1 than the gray-level lookup in fold 3 (P58-16) |
| 4 | P85-18 | 994 | 41 | -0.0109 | [-0.0208, -0.0015] | 1.24e-20 | -0.19 | exploratory / post hoc | lower L1 than the gray-level lookup in fold 4 (P85-18) |
| 5 | EX9-19 | 1077 | 48 | -0.0543 | [-0.0615, -0.0452] | 2.87e-151 | -1.48 | confirmatory (PROTOCOL_FOLD5.md primary) | lower L1 than the gray-level lookup in fold 5 (EX9-19) |

## Per fold, population: excluding flagged

| fold | donor | n slices | n blocks | mean d | 95% CI (block bootstrap) | Wilcoxon p | dz | label | reading |
|---|---|---|---|---|---|---|---|---|---|
| 1 | P57-16 | 1018 | 44 | -0.0008 | [-0.0069, +0.0050] | 0.137 | -0.03 | exploratory / post hoc (same as whole: no flagged records) | no difference detected in fold 1 (P57-16) |
| 2 | P41-16 | 938 | 40 | -0.0112 | [-0.0178, -0.0048] | 7.72e-46 | -0.30 | exploratory / post hoc (same as whole: no flagged records) | lower L1 than the gray-level lookup in fold 2 (P41-16) |
| 3 | P58-16 | 1045 | 40 | +0.0144 | [+0.0085, +0.0197] | 1.35e-38 | 0.37 | exploratory / post hoc (same as whole: no flagged records) | higher L1 than the gray-level lookup in fold 3 (P58-16) |
| 4 | P85-18 | 956 | 40 | -0.0073 | [-0.0143, +0.0005] | 5.71e-17 | -0.15 | exploratory / post hoc | no difference detected in fold 4 (P85-18) |
| 5 | EX9-19 | 1043 | 47 | -0.0576 | [-0.0627, -0.0524] | 9.55e-160 | -1.80 | pre-registered secondary/supplement | lower L1 than the gray-level lookup in fold 5 (EX9-19) |


## Pooled (cluster = donor), population: whole  [exploratory / post hoc]

K = 5 donors (folds [1, 2, 3, 4, 5]); mean of donor means -0.0126, 95% CI [-0.0350, +0.0049] (two-stage bootstrap, 10000 resamples, seed 12345); slice-weighted mean -0.0129, CI [-0.0362, +0.0054]. Donor-level Wilcoxon p 0.438 (sensitivity only). Reading: no difference detected in the 5 folds analysed (1, 2, 3, 4, 5). K=5: at most 3125 distinct donor resamples and the donor-level Wilcoxon cannot go below p=0.0625; it cannot reach 0.05.

| fold | donor | n slices | n blocks | mean d |
|---|---|---|---|---|
| 1 | P57-16 | 1018 | 44 | -0.0008 |
| 2 | P41-16 | 938 | 40 | -0.0112 |
| 3 | P58-16 | 1045 | 40 | +0.0144 |
| 4 | P85-18 | 994 | 41 | -0.0109 |
| 5 | EX9-19 | 1077 | 48 | -0.0543 |

## Pooled (cluster = donor), population: excluding flagged  [exploratory / post hoc]

K = 5 donors (folds [1, 2, 3, 4, 5]); mean of donor means -0.0125, 95% CI [-0.0366, +0.0055] (two-stage bootstrap, 10000 resamples, seed 12345); slice-weighted mean -0.0127, CI [-0.0373, +0.0060]. Donor-level Wilcoxon p 0.438 (sensitivity only). Reading: no difference detected in the 5 folds analysed (1, 2, 3, 4, 5). K=5: at most 3125 distinct donor resamples and the donor-level Wilcoxon cannot go below p=0.0625; it cannot reach 0.05.

| fold | donor | n slices | n blocks | mean d |
|---|---|---|---|---|
| 1 | P57-16 | 1018 | 44 | -0.0008 |
| 2 | P41-16 | 938 | 40 | -0.0112 |
| 3 | P58-16 | 1045 | 40 | +0.0144 |
| 4 | P85-18 | 956 | 40 | -0.0073 |
| 5 | EX9-19 | 1043 | 47 | -0.0576 |

