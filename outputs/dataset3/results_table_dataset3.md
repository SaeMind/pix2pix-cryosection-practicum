# Dataset #3 results (R2* to thionin), test donors scored once; descriptive only

Retrospective multi-dataset evaluation; two donors, leave-one-donor-out, 3 seeds per fold; no interval, no seed selection, no significance claim, no clinical validation. Source: `outputs/dataset3/test_scores/SUMMARY.json`. Mask = thionin > 0 (256 x 256 grid). Lookup = non-ML gray-level pixel-value matching from the training donor. Registration, sectioning axis and R2* units are UNVERIFIED.

| fold | train -> test | n | arm | seed | checkpoint | L1 | SSIM | PSNR (dB) | L1_full | n below lookup |
|---|---|---|---|---|---|---|---|---|---|---|
| A | 122017 -> 152017 | 359 | mean_train_target | - | - | 0.3306 | 0.1747 | 8.57 | 0.1432 | - |
| A | 122017 -> 152017 | 359 | gray_level_LUT | - | - | 0.3375 | 0.0872 | 8.46 | 0.1737 | - |
| A | 122017 -> 152017 | 359 | Pix2Pix | 20261115 | final (primary) | 0.2644 | 0.1900 | 10.80 | 0.0858 | 339 / 359 |
| A | 122017 -> 152017 | 359 | Pix2Pix | 20261115 | best (secondary) | 0.2555 | 0.2018 | 11.10 | 0.0901 | 345 / 359 |
| A | 122017 -> 152017 | 359 | Pix2Pix | 20261116 | final (primary) | 0.2647 | 0.1825 | 10.77 | 0.0858 | 339 / 359 |
| A | 122017 -> 152017 | 359 | Pix2Pix | 20261116 | best (secondary) | 0.2976 | 0.1647 | 9.59 | 0.1337 | 340 / 359 |
| A | 122017 -> 152017 | 359 | Pix2Pix | 20261117 | final (primary) | 0.2635 | 0.1800 | 10.81 | 0.0853 | 336 / 359 |
| A | 122017 -> 152017 | 359 | Pix2Pix | 20261117 | best (secondary) | 0.2683 | 0.2009 | 10.46 | 0.1360 | 356 / 359 |
| B | 152017 -> 122017 | 384 | mean_train_target | - | - | 0.1879 | 0.2272 | 13.25 | 0.0969 | - |
| B | 152017 -> 122017 | 384 | gray_level_LUT | - | - | 0.1635 | 0.0825 | 13.85 | 0.1539 | - |
| B | 152017 -> 122017 | 384 | Pix2Pix | 20261115 | final (primary) | 0.1665 | 0.1410 | 13.88 | 0.0520 | 138 / 384 |
| B | 152017 -> 122017 | 384 | Pix2Pix | 20261115 | best (secondary) | 0.1595 | 0.1559 | 14.29 | 0.0498 | 176 / 384 |
| B | 152017 -> 122017 | 384 | Pix2Pix | 20261116 | final (primary) | 0.1617 | 0.1493 | 14.15 | 0.0508 | 169 / 384 |
| B | 152017 -> 122017 | 384 | Pix2Pix | 20261116 | best (secondary) | 0.1572 | 0.1576 | 14.43 | 0.0478 | 215 / 384 |
| B | 152017 -> 122017 | 384 | Pix2Pix | 20261117 | final (primary) | 0.1372 | 0.1816 | 15.71 | 0.0428 | 370 / 384 |
| B | 152017 -> 122017 | 384 | Pix2Pix | 20261117 | best (secondary) | 0.1534 | 0.1826 | 14.71 | 0.0483 | 216 / 384 |
