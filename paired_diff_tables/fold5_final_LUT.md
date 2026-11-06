# Paired difference, Pix2Pix minus gray_level_LUT (L1, final-validation checkpoint)

Retrospective multi-dataset evaluation. d = Pix2Pix minus comparator on the same slice (negative favours Pix2Pix).
Wilcoxon p is a sensitivity check only (correlated slices; anti-conservative). Folds 1-4 and all pooled rows are exploratory / post hoc; no result is extended beyond the folds analysed.

## Per fold, population: whole

| fold | donor | n slices | n blocks | mean d | 95% CI (block bootstrap) | Wilcoxon p | dz | label | reading |
|---|---|---|---|---|---|---|---|---|---|
| 5 | EX9-19 | 1077 | 48 | -0.0411 | [-0.0478, -0.0335] | 2.08e-133 | -1.14 | pre-registered secondary/supplement | lower L1 than the gray-level lookup in fold 5 (EX9-19) |

## Per fold, population: excluding flagged

| fold | donor | n slices | n blocks | mean d | 95% CI (block bootstrap) | Wilcoxon p | dz | label | reading |
|---|---|---|---|---|---|---|---|---|---|
| 5 | EX9-19 | 1043 | 47 | -0.0432 | [-0.0490, -0.0372] | 1.38e-138 | -1.26 | pre-registered secondary/supplement | lower L1 than the gray-level lookup in fold 5 (EX9-19) |


## Pooled (cluster = donor), population: whole  [exploratory / post hoc]

pooling needs K>=2 donors with the comparator arm; have 1

## Pooled (cluster = donor), population: excluding flagged  [exploratory / post hoc]

pooling needs K>=2 donors with the comparator arm; have 1

