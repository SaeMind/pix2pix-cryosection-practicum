# Paired difference, Pix2Pix minus mean_train_target (L1, best-validation checkpoint)

Retrospective multi-dataset evaluation. d = Pix2Pix minus comparator on the same slice (negative favours Pix2Pix).
Wilcoxon p is a sensitivity check only (correlated slices; anti-conservative). Folds 1-4 and all pooled rows are exploratory / post hoc; no result is extended beyond the folds analysed.

## Per fold, population: whole

| fold | donor | n slices | n blocks | mean d | 95% CI (block bootstrap) | Wilcoxon p | dz | label | reading |
|---|---|---|---|---|---|---|---|---|---|
| 1 | P57-16 | 1018 | 44 | -0.1126 | [-0.1326, -0.0903] | 6.43e-141 | -1.30 | exploratory / post hoc | lower L1 than the mean-target baseline in fold 1 (P57-16) |
| 2 | P41-16 | 938 | 40 | -0.1768 | [-0.1990, -0.1541] | 2.21e-149 | -1.97 | exploratory / post hoc | lower L1 than the mean-target baseline in fold 2 (P41-16) |
| 3 | P58-16 | 1045 | 40 | -0.1095 | [-0.1269, -0.0909] | 2.22e-144 | -1.31 | exploratory / post hoc | lower L1 than the mean-target baseline in fold 3 (P58-16) |
| 4 | P85-18 | 994 | 41 | -0.0988 | [-0.1317, -0.0562] | 7e-93 | -0.78 | exploratory / post hoc | lower L1 than the mean-target baseline in fold 4 (P85-18) |
| 5 | EX9-19 | 1077 | 48 | -0.1389 | [-0.1632, -0.1068] | 6.82e-139 | -1.47 | pre-registered secondary/supplement | lower L1 than the mean-target baseline in fold 5 (EX9-19) |

## Per fold, population: excluding flagged

| fold | donor | n slices | n blocks | mean d | 95% CI (block bootstrap) | Wilcoxon p | dz | label | reading |
|---|---|---|---|---|---|---|---|---|---|
| 1 | P57-16 | 1018 | 44 | -0.1126 | [-0.1326, -0.0903] | 6.43e-141 | -1.30 | exploratory / post hoc (same as whole: no flagged records) | lower L1 than the mean-target baseline in fold 1 (P57-16) |
| 2 | P41-16 | 938 | 40 | -0.1768 | [-0.1990, -0.1541] | 2.21e-149 | -1.97 | exploratory / post hoc (same as whole: no flagged records) | lower L1 than the mean-target baseline in fold 2 (P41-16) |
| 3 | P58-16 | 1045 | 40 | -0.1095 | [-0.1269, -0.0909] | 2.22e-144 | -1.31 | exploratory / post hoc (same as whole: no flagged records) | lower L1 than the mean-target baseline in fold 3 (P58-16) |
| 4 | P85-18 | 956 | 40 | -0.1145 | [-0.1373, -0.0906] | 9.71e-121 | -1.14 | exploratory / post hoc | lower L1 than the mean-target baseline in fold 4 (P85-18) |
| 5 | EX9-19 | 1043 | 47 | -0.1511 | [-0.1671, -0.1354] | 3.05e-169 | -2.25 | pre-registered secondary/supplement | lower L1 than the mean-target baseline in fold 5 (EX9-19) |


## Pooled (cluster = donor), population: whole  [exploratory / post hoc]

K = 5 donors (folds [1, 2, 3, 4, 5]); mean of donor means -0.1273, 95% CI [-0.1559, -0.1023] (two-stage bootstrap, 10000 resamples, seed 12345); slice-weighted mean -0.1267, CI [-0.1546, -0.1025]. Donor-level Wilcoxon p 0.0625 (sensitivity only). Reading: lower L1 than the mean-target baseline in the 5 folds analysed (1, 2, 3, 4, 5). K=5: at most 3125 distinct donor resamples and the donor-level Wilcoxon cannot go below p=0.0625; it cannot reach 0.05.

| fold | donor | n slices | n blocks | mean d |
|---|---|---|---|---|
| 1 | P57-16 | 1018 | 44 | -0.1126 |
| 2 | P41-16 | 938 | 40 | -0.1768 |
| 3 | P58-16 | 1045 | 40 | -0.1095 |
| 4 | P85-18 | 994 | 41 | -0.0988 |
| 5 | EX9-19 | 1077 | 48 | -0.1389 |

## Pooled (cluster = donor), population: excluding flagged  [exploratory / post hoc]

K = 5 donors (folds [1, 2, 3, 4, 5]); mean of donor means -0.1329, 95% CI [-0.1588, -0.1095] (two-stage bootstrap, 10000 resamples, seed 12345); slice-weighted mean -0.1324, CI [-0.1581, -0.1095]. Donor-level Wilcoxon p 0.0625 (sensitivity only). Reading: lower L1 than the mean-target baseline in the 5 folds analysed (1, 2, 3, 4, 5). K=5: at most 3125 distinct donor resamples and the donor-level Wilcoxon cannot go below p=0.0625; it cannot reach 0.05.

| fold | donor | n slices | n blocks | mean d |
|---|---|---|---|---|
| 1 | P57-16 | 1018 | 44 | -0.1126 |
| 2 | P41-16 | 938 | 40 | -0.1768 |
| 3 | P58-16 | 1045 | 40 | -0.1095 |
| 4 | P85-18 | 956 | 40 | -0.1145 |
| 5 | EX9-19 | 1043 | 47 | -0.1511 |

