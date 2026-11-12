# Dataset #2 test results with the exploratory extension

Retrospective multi-dataset evaluation. One donor, two test blocks, descriptive only; within-donor, not generalizable. Split axis and registration quality UNVERIFIED.

Exploratory; one seed; discriminator and optimizer restarted at epoch 100; display window only.

Lookup = non-ML gray-level pixel-value matching from the training set. Mask: nissl > 0 on the 256x256 harness grid. L1 lower is better; SSIM and PSNR higher is better. No intervals, no p-values, no epoch selected by test score.

| method | block | n | L1 | SSIM | PSNR (dB) |
|---|---|---|---|---|---|
| Pix2Pix seed 20261111 epoch 100 (final) | block1_96-152 | 51 | 0.0893 | 0.4523 | 16.74 |
| Pix2Pix seed 20261111 epoch 100 (final) | block4_378-434 | 41 | 0.1023 | 0.3971 | 15.64 |
| Pix2Pix seed 20261111 epoch 100 (final) | pooled (slice-weighted) | 92 | 0.0951 | 0.4277 | 16.25 |
| Pix2Pix seed 20261112 epoch 100 (final) | block1_96-152 | 51 | 0.0884 | 0.4642 | 16.70 |
| Pix2Pix seed 20261112 epoch 100 (final) | block4_378-434 | 41 | 0.1024 | 0.3873 | 15.67 |
| Pix2Pix seed 20261112 epoch 100 (final) | pooled (slice-weighted) | 92 | 0.0946 | 0.4300 | 16.24 |
| Pix2Pix seed 20261113 epoch 100 (final) | block1_96-152 | 51 | 0.0892 | 0.4566 | 16.69 |
| Pix2Pix seed 20261113 epoch 100 (final) | block4_378-434 | 41 | 0.1034 | 0.3868 | 15.58 |
| Pix2Pix seed 20261113 epoch 100 (final) | pooled (slice-weighted) | 92 | 0.0955 | 0.4255 | 16.20 |
| Pix2Pix seed 20261111 extension epoch 200 | block1_96-152 | 51 | 0.0834 | 0.4881 | 17.10 |
| Pix2Pix seed 20261111 extension epoch 200 | block4_378-434 | 41 | 0.0976 | 0.4136 | 15.91 |
| Pix2Pix seed 20261111 extension epoch 200 | pooled (slice-weighted) | 92 | 0.0897 | 0.4549 | 16.57 |
| Pix2Pix seed 20261111 extension epoch 500 | block1_96-152 | 51 | 0.0910 | 0.4557 | 16.55 |
| Pix2Pix seed 20261111 extension epoch 500 | block4_378-434 | 41 | 0.1036 | 0.3861 | 15.67 |
| Pix2Pix seed 20261111 extension epoch 500 | pooled (slice-weighted) | 92 | 0.0966 | 0.4247 | 16.16 |
| Pix2Pix seed 20261111 extension epoch 1000 | block1_96-152 | 51 | 0.0892 | 0.4620 | 16.68 |
| Pix2Pix seed 20261111 extension epoch 1000 | block4_378-434 | 41 | 0.0991 | 0.4068 | 15.88 |
| Pix2Pix seed 20261111 extension epoch 1000 | pooled (slice-weighted) | 92 | 0.0937 | 0.4374 | 16.32 |
| Lookup (gray_level_LUT) | block1_96-152 | 51 | 0.0664 | 0.6071 | 19.55 |
| Lookup (gray_level_LUT) | block4_378-434 | 41 | 0.0869 | 0.5161 | 16.96 |
| Lookup (gray_level_LUT) | pooled (slice-weighted) | 92 | 0.0755 | 0.5665 | 18.40 |
| Mean image (mean_train_target) | block1_96-152 | 51 | 0.1169 | 0.4650 | 16.26 |
| Mean image (mean_train_target) | block4_378-434 | 41 | 0.2220 | 0.3263 | 11.06 |
| Mean image (mean_train_target) | pooled (slice-weighted) | 92 | 0.1637 | 0.4032 | 13.94 |
