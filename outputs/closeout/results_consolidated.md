# NextBrain consolidated results (MRI to H&E, Pix2Pix vs baselines)

Retrospective multi-dataset evaluation. One held-out donor per fold, one seed: within-donor description only, no significance claims, no clinical validation. Test images are scored only in the fold-specific results files read here.

Status: **CONFIRMATORY** = fold 5 whole-test set, best-validation checkpoint (the pre-registered primary population). **EXPLORATORY (post hoc)** = folds 1-4, fold 5 final checkpoint, fold 5 excluding block EX9-19/48, and every pooled row. Cells are mean (SD across slices); pooled rows have no SD. L1 and SSIM/PSNR on the harness grid, mask = MRI nonzero.

| scope | fold | checkpoint | aggregate | population | arm | L1 | SSIM | PSNR | n_slices | n_blocks | status |
|---|---|---|---|---|---|---|---|---|---|---|---|
| fold | 1 | best | - | whole | gray_level_LUT | 0.1501 (0.0736) | 0.4489 (0.1455) | 13.60 (2.61) | 1018 | 44 | EXPLORATORY (post hoc) |
| fold | 1 | best | - | whole | mean_train_target | 0.2619 (0.0621) | 0.2370 (0.0902) | 10.06 (1.77) | 1018 | 44 | EXPLORATORY (post hoc) |
| fold | 1 | best | - | whole | pix2pix | 0.1493 (0.0760) | 0.4102 (0.1296) | 12.96 (2.72) | 1018 | 44 | EXPLORATORY (post hoc) |
| fold | 2 | best | - | whole | gray_level_LUT | 0.1352 (0.0446) | 0.5218 (0.1333) | 15.23 (2.20) | 938 | 40 | EXPLORATORY (post hoc) |
| fold | 2 | best | - | whole | mean_train_target | 0.3007 (0.0707) | 0.2836 (0.0863) | 9.17 (1.93) | 938 | 40 | EXPLORATORY (post hoc) |
| fold | 2 | best | - | whole | pix2pix | 0.1239 (0.0583) | 0.4935 (0.1327) | 14.12 (2.39) | 938 | 40 | EXPLORATORY (post hoc) |
| fold | 3 | best | - | whole | gray_level_LUT | 0.1237 (0.0606) | 0.5195 (0.1452) | 14.81 (2.77) | 1045 | 40 | EXPLORATORY (post hoc) |
| fold | 3 | best | - | whole | mean_train_target | 0.2475 (0.0571) | 0.2951 (0.0868) | 10.35 (1.83) | 1045 | 40 | EXPLORATORY (post hoc) |
| fold | 3 | best | - | whole | pix2pix | 0.1380 (0.0709) | 0.4766 (0.1412) | 13.64 (2.74) | 1045 | 40 | EXPLORATORY (post hoc) |
| fold | 4 | best | - | excl_flagged | gray_level_LUT | 0.1560 (0.0629) | 0.4432 (0.1556) | 13.03 (2.31) | 956 | 40 | EXPLORATORY (post hoc) |
| fold | 4 | best | - | excl_flagged | mean_train_target | 0.2632 (0.0580) | 0.2594 (0.0936) | 10.01 (1.67) | 956 | 40 | EXPLORATORY (post hoc) |
| fold | 4 | best | - | excl_flagged | pix2pix | 0.1487 (0.0724) | 0.4249 (0.1458) | 12.68 (2.73) | 956 | 40 | EXPLORATORY (post hoc) |
| fold | 4 | best | - | whole | gray_level_LUT | 0.1701 (0.0941) | 0.4258 (0.1758) | 12.73 (2.75) | 994 | 41 | EXPLORATORY (post hoc) |
| fold | 4 | best | - | whole | mean_train_target | 0.2581 (0.0633) | 0.2539 (0.0963) | 10.24 (2.23) | 994 | 41 | EXPLORATORY (post hoc) |
| fold | 4 | best | - | whole | pix2pix | 0.1593 (0.0929) | 0.4104 (0.1613) | 12.44 (3.01) | 994 | 41 | EXPLORATORY (post hoc) |
| fold | 5 | best | - | excl_flagged | gray_level_LUT | 0.2007 (0.0496) | 0.4725 (0.1375) | 12.53 (1.87) | 1043 | 47 | EXPLORATORY (post hoc) |
| fold | 5 | best | - | excl_flagged | mean_train_target | 0.2942 (0.0588) | 0.3337 (0.0957) | 9.64 (1.55) | 1043 | 47 | EXPLORATORY (post hoc) |
| fold | 5 | best | - | excl_flagged | pix2pix | 0.1431 (0.0588) | 0.5096 (0.1385) | 13.52 (2.59) | 1043 | 47 | EXPLORATORY (post hoc) |
| fold | 5 | best | - | whole | gray_level_LUT | 0.2084 (0.0649) | 0.4584 (0.1562) | 12.33 (2.16) | 1077 | 48 | CONFIRMATORY |
| fold | 5 | best | - | whole | mean_train_target | 0.2930 (0.0585) | 0.3252 (0.1054) | 9.66 (1.54) | 1077 | 48 | CONFIRMATORY |
| fold | 5 | best | - | whole | pix2pix | 0.1541 (0.0840) | 0.4953 (0.1577) | 13.24 (2.97) | 1077 | 48 | CONFIRMATORY |
| fold | 5 | final | - | excl_flagged | gray_level_LUT | 0.2007 (0.0496) | 0.4725 (0.1375) | 12.53 (1.87) | 1043 | 47 | EXPLORATORY (post hoc) |
| fold | 5 | final | - | excl_flagged | mean_train_target | 0.2942 (0.0588) | 0.3337 (0.0957) | 9.64 (1.55) | 1043 | 47 | EXPLORATORY (post hoc) |
| fold | 5 | final | - | excl_flagged | pix2pix | 0.1575 (0.0593) | 0.3957 (0.1062) | 12.42 (2.23) | 1043 | 47 | EXPLORATORY (post hoc) |
| fold | 5 | final | - | whole | gray_level_LUT | 0.2084 (0.0649) | 0.4584 (0.1562) | 12.33 (2.16) | 1077 | 48 | EXPLORATORY (post hoc) |
| fold | 5 | final | - | whole | mean_train_target | 0.2930 (0.0585) | 0.3252 (0.1054) | 9.66 (1.54) | 1077 | 48 | EXPLORATORY (post hoc) |
| fold | 5 | final | - | whole | pix2pix | 0.1673 (0.0801) | 0.3854 (0.1195) | 12.18 (2.55) | 1077 | 48 | EXPLORATORY (post hoc) |
| pooled_1-4 | 1+2+3+4 | best | mean_of_donor_means | whole | gray_level_LUT | 0.1448 | 0.4790 | 14.09 | 3995 | 165 | EXPLORATORY (post hoc) |
| pooled_1-4 | 1+2+3+4 | best | slice_weighted | whole | gray_level_LUT | 0.1447 | 0.4787 | 14.08 | 3995 | 165 | EXPLORATORY (post hoc) |
| pooled_1-4 | 1+2+3+4 | best | mean_of_donor_means | whole | mean_train_target | 0.2671 | 0.2674 | 9.96 | 3995 | 165 | EXPLORATORY (post hoc) |
| pooled_1-4 | 1+2+3+4 | best | slice_weighted | whole | mean_train_target | 0.2663 | 0.2673 | 9.97 | 3995 | 165 | EXPLORATORY (post hoc) |
| pooled_1-4 | 1+2+3+4 | best | mean_of_donor_means | whole | pix2pix | 0.1426 | 0.4477 | 13.29 | 3995 | 165 | EXPLORATORY (post hoc) |
| pooled_1-4 | 1+2+3+4 | best | slice_weighted | whole | pix2pix | 0.1429 | 0.4472 | 13.28 | 3995 | 165 | EXPLORATORY (post hoc) |
| pooled_1-5 | 1+2+3+4+5 | best | mean_of_donor_means | whole | gray_level_LUT | 0.1575 | 0.4749 | 13.74 | 5072 | 213 | EXPLORATORY (post hoc) |
| pooled_1-5 | 1+2+3+4+5 | best | slice_weighted | whole | gray_level_LUT | 0.1582 | 0.4744 | 13.71 | 5072 | 213 | EXPLORATORY (post hoc) |
| pooled_1-5 | 1+2+3+4+5 | best | mean_of_donor_means | whole | mean_train_target | 0.2722 | 0.2789 | 9.90 | 5072 | 213 | EXPLORATORY (post hoc) |
| pooled_1-5 | 1+2+3+4+5 | best | slice_weighted | whole | mean_train_target | 0.2720 | 0.2796 | 9.91 | 5072 | 213 | EXPLORATORY (post hoc) |
| pooled_1-5 | 1+2+3+4+5 | best | mean_of_donor_means | whole | pix2pix | 0.1449 | 0.4572 | 13.28 | 5072 | 213 | EXPLORATORY (post hoc) |
| pooled_1-5 | 1+2+3+4+5 | best | slice_weighted | whole | pix2pix | 0.1452 | 0.4574 | 13.27 | 5072 | 213 | EXPLORATORY (post hoc) |

## PENDING

none

## Notes

- Baseline arms (gray_level_LUT, mean_train_target) are per-slice for the folds listed with those arms only. Folds without per-slice baselines in this table: none. For those folds only summary-level baselines exist (`outputs/nextbrain_baselines_harness_grid_fold{k}.json`); the per-slice recompute is post hoc job P4b.
- `excl_flagged` rows appear only where the test set contains flagged records (fold 4: P85-18/28; fold 5: EX9-19/48).
- Fold 5 was resumed at epoch 26; the checkpoint hash and epoch are in the fold 5 score file (UNVERIFIED until it exists).
