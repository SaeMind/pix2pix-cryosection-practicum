# Dataset #2 baselines (fit on train, evaluated on val only)

Retrospective multi-dataset evaluation; pipeline validation, one donor, within-donor description, no significance claims. No test slice was opened.
Fit: train, 201 non-empty slices. Evaluated: val only, 47 non-empty slices (1 block, [[2, 58]]). Mask: nissl>0 on the harness grid. Split axis 2 is UNVERIFIED.

| baseline | L1 mean (SD) | SSIM mean (SD) | PSNR mean (SD) | L1_full mean (SD) |
|---|---|---|---|---|
| mean_train_target | 0.1194 (0.0134) | 0.3521 (0.0605) | 15.3480 (0.8666) | 0.1299 (0.0158) |
| gray_level_LUT | 0.0986 (0.0181) | 0.4450 (0.0519) | 16.7825 (1.2193) | 0.2861 (0.0075) |
