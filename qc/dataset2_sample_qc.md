# Dataset #2 preprocessing QC

Frozen split `splits/dataset2_split.json` (hash-checked). Split axis 2 is UNVERIFIED (inferred). T2w scale hi = 0.7003 (99.5th percentile of positive resampled T2w over training slices only).
Geometry (asserted): histology (448, 320, 628, 3) at 0.25 mm, T2w (316, 220, 538) at 0.5 mm, axis codes ILP for both, histology world box inside the T2w world box, relative rotation 1.47 deg.
Exclusion rules: empty nissl slice; fewer than 500 positive resampled T2w pixels; less than 99% of the slice inside the T2w grid. A failure is any exception.

| split | processed | failed | excluded (reason: n) |
|---|---|---|---|
| train | 5 | 0 | empty_nissl_slice: 25 |

Per processed slice (descriptive; IoU = overlap of T2w>0 with nissl>0 on the histology grid under four orientation hypotheses, ncc = Pearson r of T2w with gray nissl inside both masks). Registration quality is UNVERIFIED.

| split | slice | fov | iou identity | flip ud | flip lr | rot180 | ncc |
|---|---|---|---|---|---|---|---|
| train | 190 | 1.000 | 0.880 | 0.733 | 0.503 | 0.488 | -0.159 |
| train | 287 | 1.000 | 0.929 | 0.848 | 0.785 | 0.788 | -0.207 |
| train | 477 | 1.000 | 0.905 | 0.815 | 0.523 | 0.508 | -0.192 |
| train | 567 | 1.000 | 0.927 | 0.821 | 0.315 | 0.316 | -0.072 |
| train | 620 | 1.000 | 0.515 | 0.212 | 0.000 | 0.000 | -0.062 |
