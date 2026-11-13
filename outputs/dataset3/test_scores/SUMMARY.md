# Dataset #3 test scoring (R2* to thionin), descriptive only

Retrospective multi-dataset evaluation; two donors, leave-one-donor-out, 3 seeds per fold. No bootstrap, no interval, no seed selection, no significance claim, no clinical validation. Final epoch (100) is the primary checkpoint, best-validation is secondary. Mask = thionin > 0 on the 256 x 256 grid. Registration, the sectioning axis and R2* units are UNVERIFIED. `n below lookup` = test slices where Pix2Pix L1 < lookup L1.

## Fold A: trained on 122017, tested on 152017 (359 slices; excluded for empty mask: none)

| arm | seed | checkpoint | L1 | SSIM | PSNR (dB) | n below lookup |
|---|---|---|---|---|---|---|
| mean_train_target | - | - | 0.3306 | 0.1747 | 8.57 | - |
| gray_level_LUT | - | - | 0.3375 | 0.0872 | 8.46 | - |
| Pix2Pix | 20261115 | final (primary) | 0.2644 | 0.1900 | 10.80 | 339 / 359 |
| Pix2Pix | 20261115 | best (secondary) | 0.2555 | 0.2018 | 11.10 | 345 / 359 |
| Pix2Pix | 20261116 | final (primary) | 0.2647 | 0.1825 | 10.77 | 339 / 359 |
| Pix2Pix | 20261116 | best (secondary) | 0.2976 | 0.1647 | 9.59 | 340 / 359 |
| Pix2Pix | 20261117 | final (primary) | 0.2635 | 0.1800 | 10.81 | 336 / 359 |
| Pix2Pix | 20261117 | best (secondary) | 0.2683 | 0.2009 | 10.46 | 356 / 359 |

Input-distribution shift (R2* normalized per donor to [0,1]; median): training donor 122017 train slices 0.1647 (nonzero pixels) / 0.1608 (thionin mask); test donor 152017 test slices 0.3961 / 0.3608. Median normalized thionin in mask: train 0.4431, test 0.7333.

## Fold B: trained on 152017, tested on 122017 (384 slices; excluded for empty mask: none)

| arm | seed | checkpoint | L1 | SSIM | PSNR (dB) | n below lookup |
|---|---|---|---|---|---|---|
| mean_train_target | - | - | 0.1879 | 0.2272 | 13.25 | - |
| gray_level_LUT | - | - | 0.1635 | 0.0825 | 13.85 | - |
| Pix2Pix | 20261115 | final (primary) | 0.1665 | 0.1410 | 13.88 | 138 / 384 |
| Pix2Pix | 20261115 | best (secondary) | 0.1595 | 0.1559 | 14.29 | 176 / 384 |
| Pix2Pix | 20261116 | final (primary) | 0.1617 | 0.1493 | 14.15 | 169 / 384 |
| Pix2Pix | 20261116 | best (secondary) | 0.1572 | 0.1576 | 14.43 | 215 / 384 |
| Pix2Pix | 20261117 | final (primary) | 0.1372 | 0.1816 | 15.71 | 370 / 384 |
| Pix2Pix | 20261117 | best (secondary) | 0.1534 | 0.1826 | 14.71 | 216 / 384 |

Input-distribution shift (R2* normalized per donor to [0,1]; median): training donor 152017 train slices 0.3961 (nonzero pixels) / 0.3608 (thionin mask); test donor 122017 test slices 0.1647 / 0.1569. Median normalized thionin in mask: train 0.5686, test 0.3412.

