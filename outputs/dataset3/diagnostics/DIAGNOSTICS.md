# Dataset #3 exploratory diagnostics (second test look; oracle calibration), descriptive only

Retrospective multi-dataset evaluation; exploratory, declared in `PROTOCOL_DATASET3_ADDENDUM2_EXPLORATORY.md`; changes no reported result, selects no seed or checkpoint; no interval, no significance claim. Calibrated L1 uses a single global affine map per test donor fitted on that donor's test target (an oracle diagnostic, not attainable at deployment). Uncalibrated L1 is the first-pass value from `SUMMARY.md`; the recomputed value is in the JSON. Mean r = mean per-slice Pearson r over the mask.

## Fold A: trained on 122017, tested on 152017 (359 slices)

| arm | seed | checkpoint | mean per-slice r | L1 (SUMMARY.md) | calibrated L1 (oracle) | affine a, b | recomputed-vs-stored L1 diff |
|---|---|---|---|---|---|---|---|
| mean_train_target | - | - | 0.4081 | 0.3306 | 0.2318 | 0.780, 0.382 | 0.0e+00 |
| gray_level_LUT | - | - | 0.3534 | 0.3375 | 0.2207 | 0.924, 0.321 | 0.0e+00 |
| Pix2Pix | 20261115 | final | 0.7239 | 0.2644 | 0.1502 | 1.140, 0.167 | 0.0e+00 |
| Pix2Pix | 20261115 | best | 0.7332 | 0.2555 | 0.1471 | 1.128, 0.161 | 0.0e+00 |
| Pix2Pix | 20261116 | final | 0.7091 | 0.2647 | 0.1528 | 1.108, 0.177 | 0.0e+00 |
| Pix2Pix | 20261116 | best | 0.6488 | 0.2976 | 0.1672 | 1.269, 0.174 | 0.0e+00 |
| Pix2Pix | 20261117 | final | 0.7120 | 0.2635 | 0.1519 | 1.111, 0.174 | 0.0e+00 |
| Pix2Pix | 20261117 | best | 0.6944 | 0.2683 | 0.1592 | 1.476, 0.046 | 0.0e+00 |

Panel rows (fixed positions 25/50/75%): 152017/y145, 152017/y234, 152017/y323. Error column = absolute error over the whole grid, scale 0 to the width of the display window.

## Fold B: trained on 152017, tested on 122017 (384 slices)

| arm | seed | checkpoint | mean per-slice r | L1 (SUMMARY.md) | calibrated L1 (oracle) | affine a, b | recomputed-vs-stored L1 diff |
|---|---|---|---|---|---|---|---|
| mean_train_target | - | - | 0.3114 | 0.1879 | 0.1261 | 0.263, 0.205 | 0.0e+00 |
| gray_level_LUT | - | - | 0.1642 | 0.1635 | 0.1293 | 0.094, 0.278 | 0.0e+00 |
| Pix2Pix | 20261115 | final | 0.4773 | 0.1665 | 0.1207 | 0.292, 0.204 | 0.0e+00 |
| Pix2Pix | 20261115 | best | 0.5131 | 0.1595 | 0.1187 | 0.333, 0.189 | 0.0e+00 |
| Pix2Pix | 20261116 | final | 0.5013 | 0.1617 | 0.1191 | 0.325, 0.190 | 0.0e+00 |
| Pix2Pix | 20261116 | best | 0.5060 | 0.1572 | 0.1197 | 0.320, 0.200 | 0.0e+00 |
| Pix2Pix | 20261117 | final | 0.5267 | 0.1372 | 0.1164 | 0.438, 0.161 | 0.0e+00 |
| Pix2Pix | 20261117 | best | 0.5545 | 0.1534 | 0.1147 | 0.402, 0.156 | 0.0e+00 |

Panel rows (fixed positions 25/50/75%): 122017/y138, 122017/y234, 122017/y329. Error column = absolute error over the whole grid, scale 0 to the width of the display window.

