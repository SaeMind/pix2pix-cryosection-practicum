# Dataset #2 test results (consolidated)

Retrospective multi-dataset evaluation. One donor, two test blocks, descriptive only; within-donor, not generalizable. Split axis and registration quality UNVERIFIED.

Lookup = non-ML pixel-value matching from the training set. Mask: nissl > 0 on the 256x256 harness grid. L1 lower is better; SSIM and PSNR higher is better. No intervals, no p-values.

| method | block | n | L1 | SSIM | PSNR (dB) |
|---|---|---|---|---|---|
| Pix2Pix seed 20261111 final (primary) | block1_96-152 | 51 | 0.0893 | 0.4523 | 16.74 |
| Pix2Pix seed 20261111 final (primary) | block4_378-434 | 41 | 0.1023 | 0.3971 | 15.64 |
| Pix2Pix seed 20261111 final (primary) | pooled (slice-weighted) | 92 | 0.0951 | 0.4277 | 16.25 |
| Pix2Pix seed 20261111 best (secondary) | block1_96-152 | 51 | 0.1172 | 0.4896 | 16.33 |
| Pix2Pix seed 20261111 best (secondary) | block4_378-434 | 41 | 0.1259 | 0.4045 | 15.15 |
| Pix2Pix seed 20261111 best (secondary) | pooled (slice-weighted) | 92 | 0.1211 | 0.4516 | 15.80 |
| Pix2Pix seed 20261112 final (primary) | block1_96-152 | 51 | 0.0884 | 0.4642 | 16.70 |
| Pix2Pix seed 20261112 final (primary) | block4_378-434 | 41 | 0.1024 | 0.3873 | 15.67 |
| Pix2Pix seed 20261112 final (primary) | pooled (slice-weighted) | 92 | 0.0946 | 0.4300 | 16.24 |
| Pix2Pix seed 20261112 best (secondary) | block1_96-152 | 51 | 0.0794 | 0.5448 | 17.58 |
| Pix2Pix seed 20261112 best (secondary) | block4_378-434 | 41 | 0.0959 | 0.4391 | 16.02 |
| Pix2Pix seed 20261112 best (secondary) | pooled (slice-weighted) | 92 | 0.0868 | 0.4977 | 16.89 |
| Pix2Pix seed 20261113 final (primary) | block1_96-152 | 51 | 0.0892 | 0.4566 | 16.69 |
| Pix2Pix seed 20261113 final (primary) | block4_378-434 | 41 | 0.1034 | 0.3868 | 15.58 |
| Pix2Pix seed 20261113 final (primary) | pooled (slice-weighted) | 92 | 0.0955 | 0.4255 | 16.20 |
| Pix2Pix seed 20261113 best (secondary) | block1_96-152 | 51 | 0.0834 | 0.4817 | 17.26 |
| Pix2Pix seed 20261113 best (secondary) | block4_378-434 | 41 | 0.0964 | 0.4094 | 15.89 |
| Pix2Pix seed 20261113 best (secondary) | pooled (slice-weighted) | 92 | 0.0892 | 0.4495 | 16.65 |
| Lookup (gray_level_LUT) | block1_96-152 | 51 | 0.0664 | 0.6071 | 19.55 |
| Lookup (gray_level_LUT) | block4_378-434 | 41 | 0.0869 | 0.5161 | 16.96 |
| Lookup (gray_level_LUT) | pooled (slice-weighted) | 92 | 0.0755 | 0.5665 | 18.40 |
| Mean image (mean_train_target) | block1_96-152 | 51 | 0.1169 | 0.4650 | 16.26 |
| Mean image (mean_train_target) | block4_378-434 | 41 | 0.2220 | 0.3263 | 11.06 |
| Mean image (mean_train_target) | pooled (slice-weighted) | 92 | 0.1637 | 0.4032 | 13.94 |
