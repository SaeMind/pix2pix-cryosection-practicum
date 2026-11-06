# P6: 5-fold paired statistics (Pix2Pix minus comparator, L1)

Retrospective multi-dataset evaluation. Post hoc, unlocked analysis (schema_adapter.py, paired_diff.py; K = 5 held-out donors, one per fold). No significance claim and no clinical-validation claim is made.

## Labels

- **Confirmatory:** fold 5, whole test set, L1 vs gray_level_LUT, best-validation checkpoint (PROTOCOL_FOLD5.md primary). Only this row.
- **Exploratory / post hoc:** folds 1-4 and every pooled row.
- **Pre-registered secondary/supplement:** other fold 5 rows (excluding-flagged population, final-epoch checkpoint, mean-target comparator).
- **n donors = 5.** The donor-level Wilcoxon cannot go below p = 2/2^5 = 0.0625, so it cannot reach 0.05. Per-slice Wilcoxon p values are a sensitivity check only (adjacent slices are correlated; anti-conservative).
- Reading wording is comparator-specific: "than the gray-level lookup" in lookup tables, "than the mean-target baseline" in mean-target tables.

## Provenance and checks

- Folds 1-4 results files: `shasum -a 256 -c folds1-4_sha256.txt` all OK.
- Recomputed baselines (sha256 in `recompute_sha256.txt`) match the expected hashes for folds 1, 2, 4. Fold 3 uses `outputs/nextbrain_fold3_he/baseline_per_slice.json`; fold 5 baselines come from score_best.json / score_final.json.
- Alignment: per_slice_ids identical and in the same order for folds 1-4 (baseline vs Pix2Pix); flagged counts equal stored n_test_flagged (0, 0, 0, 38; fold 5: 34); flagged_mask agrees where present (fold 3 file has none; flagged derived from block names).
- Long-form tables and JSON are in `paired_diff_tables/`.

# 1. PRIMARY: best-validation checkpoint, comparator gray_level_LUT

Retrospective multi-dataset evaluation. d = Pix2Pix minus comparator on the same slice (negative favours Pix2Pix).
Wilcoxon p is a sensitivity check only (correlated slices; anti-conservative). Folds 1-4 and all pooled rows are exploratory / post hoc; no result is extended beyond the folds analysed.

### Per fold, population: whole

| fold | donor | n slices | n blocks | mean d | 95% CI (block bootstrap) | Wilcoxon p | dz | label | reading |
|---|---|---|---|---|---|---|---|---|---|
| 1 | P57-16 | 1018 | 44 | -0.0008 | [-0.0069, +0.0050] | 0.137 | -0.03 | exploratory / post hoc | no difference detected in fold 1 (P57-16) |
| 2 | P41-16 | 938 | 40 | -0.0112 | [-0.0178, -0.0048] | 7.72e-46 | -0.30 | exploratory / post hoc | lower L1 than the gray-level lookup in fold 2 (P41-16) |
| 3 | P58-16 | 1045 | 40 | +0.0144 | [+0.0085, +0.0197] | 1.35e-38 | 0.37 | exploratory / post hoc | higher L1 than the gray-level lookup in fold 3 (P58-16) |
| 4 | P85-18 | 994 | 41 | -0.0109 | [-0.0208, -0.0015] | 1.24e-20 | -0.19 | exploratory / post hoc | lower L1 than the gray-level lookup in fold 4 (P85-18) |
| 5 | EX9-19 | 1077 | 48 | -0.0543 | [-0.0615, -0.0452] | 2.87e-151 | -1.48 | confirmatory (PROTOCOL_FOLD5.md primary) | lower L1 than the gray-level lookup in fold 5 (EX9-19) |

### Per fold, population: excluding flagged

| fold | donor | n slices | n blocks | mean d | 95% CI (block bootstrap) | Wilcoxon p | dz | label | reading |
|---|---|---|---|---|---|---|---|---|---|
| 1 | P57-16 | 1018 | 44 | -0.0008 | [-0.0069, +0.0050] | 0.137 | -0.03 | exploratory / post hoc (same as whole: no flagged records) | no difference detected in fold 1 (P57-16) |
| 2 | P41-16 | 938 | 40 | -0.0112 | [-0.0178, -0.0048] | 7.72e-46 | -0.30 | exploratory / post hoc (same as whole: no flagged records) | lower L1 than the gray-level lookup in fold 2 (P41-16) |
| 3 | P58-16 | 1045 | 40 | +0.0144 | [+0.0085, +0.0197] | 1.35e-38 | 0.37 | exploratory / post hoc (same as whole: no flagged records) | higher L1 than the gray-level lookup in fold 3 (P58-16) |
| 4 | P85-18 | 956 | 40 | -0.0073 | [-0.0143, +0.0005] | 5.71e-17 | -0.15 | exploratory / post hoc | no difference detected in fold 4 (P85-18) |
| 5 | EX9-19 | 1043 | 47 | -0.0576 | [-0.0627, -0.0524] | 9.55e-160 | -1.80 | pre-registered secondary/supplement | lower L1 than the gray-level lookup in fold 5 (EX9-19) |


### Pooled (cluster = donor), population: whole  [exploratory / post hoc]

K = 5 donors (folds [1, 2, 3, 4, 5]); mean of donor means -0.0126, 95% CI [-0.0350, +0.0049] (two-stage bootstrap, 10000 resamples, seed 12345); slice-weighted mean -0.0129, CI [-0.0362, +0.0054]. Donor-level Wilcoxon p 0.438 (sensitivity only). Reading: no difference detected in the 5 folds analysed (1, 2, 3, 4, 5). K=5: at most 3125 distinct donor resamples and the donor-level Wilcoxon cannot go below p=0.0625; it cannot reach 0.05.

| fold | donor | n slices | n blocks | mean d |
|---|---|---|---|---|
| 1 | P57-16 | 1018 | 44 | -0.0008 |
| 2 | P41-16 | 938 | 40 | -0.0112 |
| 3 | P58-16 | 1045 | 40 | +0.0144 |
| 4 | P85-18 | 994 | 41 | -0.0109 |
| 5 | EX9-19 | 1077 | 48 | -0.0543 |

### Pooled (cluster = donor), population: excluding flagged  [exploratory / post hoc]

K = 5 donors (folds [1, 2, 3, 4, 5]); mean of donor means -0.0125, 95% CI [-0.0366, +0.0055] (two-stage bootstrap, 10000 resamples, seed 12345); slice-weighted mean -0.0127, CI [-0.0373, +0.0060]. Donor-level Wilcoxon p 0.438 (sensitivity only). Reading: no difference detected in the 5 folds analysed (1, 2, 3, 4, 5). K=5: at most 3125 distinct donor resamples and the donor-level Wilcoxon cannot go below p=0.0625; it cannot reach 0.05.

| fold | donor | n slices | n blocks | mean d |
|---|---|---|---|---|
| 1 | P57-16 | 1018 | 44 | -0.0008 |
| 2 | P41-16 | 938 | 40 | -0.0112 |
| 3 | P58-16 | 1045 | 40 | +0.0144 |
| 4 | P85-18 | 956 | 40 | -0.0073 |
| 5 | EX9-19 | 1043 | 47 | -0.0576 |


# 2. SECONDARY: best-validation checkpoint, comparator mean training target

Retrospective multi-dataset evaluation. d = Pix2Pix minus comparator on the same slice (negative favours Pix2Pix).
Wilcoxon p is a sensitivity check only (correlated slices; anti-conservative). Folds 1-4 and all pooled rows are exploratory / post hoc; no result is extended beyond the folds analysed.

### Per fold, population: whole

| fold | donor | n slices | n blocks | mean d | 95% CI (block bootstrap) | Wilcoxon p | dz | label | reading |
|---|---|---|---|---|---|---|---|---|---|
| 1 | P57-16 | 1018 | 44 | -0.1126 | [-0.1326, -0.0903] | 6.43e-141 | -1.30 | exploratory / post hoc | lower L1 than the mean-target baseline in fold 1 (P57-16) |
| 2 | P41-16 | 938 | 40 | -0.1768 | [-0.1990, -0.1541] | 2.21e-149 | -1.97 | exploratory / post hoc | lower L1 than the mean-target baseline in fold 2 (P41-16) |
| 3 | P58-16 | 1045 | 40 | -0.1095 | [-0.1269, -0.0909] | 2.22e-144 | -1.31 | exploratory / post hoc | lower L1 than the mean-target baseline in fold 3 (P58-16) |
| 4 | P85-18 | 994 | 41 | -0.0988 | [-0.1317, -0.0562] | 7e-93 | -0.78 | exploratory / post hoc | lower L1 than the mean-target baseline in fold 4 (P85-18) |
| 5 | EX9-19 | 1077 | 48 | -0.1389 | [-0.1632, -0.1068] | 6.82e-139 | -1.47 | pre-registered secondary/supplement | lower L1 than the mean-target baseline in fold 5 (EX9-19) |

### Per fold, population: excluding flagged

| fold | donor | n slices | n blocks | mean d | 95% CI (block bootstrap) | Wilcoxon p | dz | label | reading |
|---|---|---|---|---|---|---|---|---|---|
| 1 | P57-16 | 1018 | 44 | -0.1126 | [-0.1326, -0.0903] | 6.43e-141 | -1.30 | exploratory / post hoc (same as whole: no flagged records) | lower L1 than the mean-target baseline in fold 1 (P57-16) |
| 2 | P41-16 | 938 | 40 | -0.1768 | [-0.1990, -0.1541] | 2.21e-149 | -1.97 | exploratory / post hoc (same as whole: no flagged records) | lower L1 than the mean-target baseline in fold 2 (P41-16) |
| 3 | P58-16 | 1045 | 40 | -0.1095 | [-0.1269, -0.0909] | 2.22e-144 | -1.31 | exploratory / post hoc (same as whole: no flagged records) | lower L1 than the mean-target baseline in fold 3 (P58-16) |
| 4 | P85-18 | 956 | 40 | -0.1145 | [-0.1373, -0.0906] | 9.71e-121 | -1.14 | exploratory / post hoc | lower L1 than the mean-target baseline in fold 4 (P85-18) |
| 5 | EX9-19 | 1043 | 47 | -0.1511 | [-0.1671, -0.1354] | 3.05e-169 | -2.25 | pre-registered secondary/supplement | lower L1 than the mean-target baseline in fold 5 (EX9-19) |


### Pooled (cluster = donor), population: whole  [exploratory / post hoc]

K = 5 donors (folds [1, 2, 3, 4, 5]); mean of donor means -0.1273, 95% CI [-0.1559, -0.1023] (two-stage bootstrap, 10000 resamples, seed 12345); slice-weighted mean -0.1267, CI [-0.1546, -0.1025]. Donor-level Wilcoxon p 0.0625 (sensitivity only). Reading: lower L1 than the mean-target baseline in the 5 folds analysed (1, 2, 3, 4, 5). K=5: at most 3125 distinct donor resamples and the donor-level Wilcoxon cannot go below p=0.0625; it cannot reach 0.05.

| fold | donor | n slices | n blocks | mean d |
|---|---|---|---|---|
| 1 | P57-16 | 1018 | 44 | -0.1126 |
| 2 | P41-16 | 938 | 40 | -0.1768 |
| 3 | P58-16 | 1045 | 40 | -0.1095 |
| 4 | P85-18 | 994 | 41 | -0.0988 |
| 5 | EX9-19 | 1077 | 48 | -0.1389 |

### Pooled (cluster = donor), population: excluding flagged  [exploratory / post hoc]

K = 5 donors (folds [1, 2, 3, 4, 5]); mean of donor means -0.1329, 95% CI [-0.1588, -0.1095] (two-stage bootstrap, 10000 resamples, seed 12345); slice-weighted mean -0.1324, CI [-0.1581, -0.1095]. Donor-level Wilcoxon p 0.0625 (sensitivity only). Reading: lower L1 than the mean-target baseline in the 5 folds analysed (1, 2, 3, 4, 5). K=5: at most 3125 distinct donor resamples and the donor-level Wilcoxon cannot go below p=0.0625; it cannot reach 0.05.

| fold | donor | n slices | n blocks | mean d |
|---|---|---|---|---|
| 1 | P57-16 | 1018 | 44 | -0.1126 |
| 2 | P41-16 | 938 | 40 | -0.1768 |
| 3 | P58-16 | 1045 | 40 | -0.1095 |
| 4 | P85-18 | 956 | 40 | -0.1145 |
| 5 | EX9-19 | 1043 | 47 | -0.1511 |


# 3. Fold 5 final-epoch checkpoint (score_final.json), pre-registered secondary, fold 5 only (no pooling)

## 3a. comparator gray_level_LUT

Retrospective multi-dataset evaluation. d = Pix2Pix minus comparator on the same slice (negative favours Pix2Pix).
Wilcoxon p is a sensitivity check only (correlated slices; anti-conservative). Folds 1-4 and all pooled rows are exploratory / post hoc; no result is extended beyond the folds analysed.

### Per fold, population: whole

| fold | donor | n slices | n blocks | mean d | 95% CI (block bootstrap) | Wilcoxon p | dz | label | reading |
|---|---|---|---|---|---|---|---|---|---|
| 5 | EX9-19 | 1077 | 48 | -0.0411 | [-0.0478, -0.0335] | 2.08e-133 | -1.14 | pre-registered secondary/supplement | lower L1 than the gray-level lookup in fold 5 (EX9-19) |

### Per fold, population: excluding flagged

| fold | donor | n slices | n blocks | mean d | 95% CI (block bootstrap) | Wilcoxon p | dz | label | reading |
|---|---|---|---|---|---|---|---|---|---|
| 5 | EX9-19 | 1043 | 47 | -0.0432 | [-0.0490, -0.0372] | 1.38e-138 | -1.26 | pre-registered secondary/supplement | lower L1 than the gray-level lookup in fold 5 (EX9-19) |


### Pooled (cluster = donor), population: whole  [exploratory / post hoc]

pooling needs K>=2 donors with the comparator arm; have 1

### Pooled (cluster = donor), population: excluding flagged  [exploratory / post hoc]

pooling needs K>=2 donors with the comparator arm; have 1


## 3b. comparator mean training target

Retrospective multi-dataset evaluation. d = Pix2Pix minus comparator on the same slice (negative favours Pix2Pix).
Wilcoxon p is a sensitivity check only (correlated slices; anti-conservative). Folds 1-4 and all pooled rows are exploratory / post hoc; no result is extended beyond the folds analysed.

### Per fold, population: whole

| fold | donor | n slices | n blocks | mean d | 95% CI (block bootstrap) | Wilcoxon p | dz | label | reading |
|---|---|---|---|---|---|---|---|---|---|
| 5 | EX9-19 | 1077 | 48 | -0.1257 | [-0.1478, -0.0966] | 1.91e-137 | -1.40 | pre-registered secondary/supplement | lower L1 than the mean-target baseline in fold 5 (EX9-19) |

### Per fold, population: excluding flagged

| fold | donor | n slices | n blocks | mean d | 95% CI (block bootstrap) | Wilcoxon p | dz | label | reading |
|---|---|---|---|---|---|---|---|---|---|
| 5 | EX9-19 | 1043 | 47 | -0.1367 | [-0.1515, -0.1217] | 1.2e-166 | -2.04 | pre-registered secondary/supplement | lower L1 than the mean-target baseline in fold 5 (EX9-19) |


### Pooled (cluster = donor), population: whole  [exploratory / post hoc]

pooling needs K>=2 donors with the comparator arm; have 1

### Pooled (cluster = donor), population: excluding flagged  [exploratory / post hoc]

pooling needs K>=2 donors with the comparator arm; have 1


# Limitations

Each fold holds out one donor, so the five folds are five donors, not five independent samples of a population; K = 5 limits every pooled interval and the donor-level Wilcoxon (minimum p = 0.0625). Adjacent slices within a block are correlated, so slice-level Wilcoxon p values are anti-conservative and the block bootstrap is the primary interval. Fold 5 resumed training from epoch 26 (best-validation epoch 17 predates the resume point). The fold 4 and fold 5 primaries differ in population: fold 4's stored primary excludes flagged blocks, while the fold 5 primary is the whole test set (both populations are shown here for every fold). Best-validation epochs are early (53, 3, 3, 4, 17 for folds 1-5), so the best-validation checkpoints are lightly trained models selected on validation L1. Per-fold directions are heterogeneous (fold 3 is above the lookup, folds 2, 4 and 5 below, fold 1 no difference detected). Fold 3 flagged-block status was derived from block names because its baseline file has no flagged_mask. No significance claim and no clinical-validation claim is made.
