# Dataset #3 baselines, fold A (fit on 122017 train, evaluated on 122017 validation only)

Retrospective multi-dataset evaluation; pipeline validation, two donors, descriptive only. No test-donor slice was scored; the test donor's thionin was not loaded. Registration accuracy and the sectioning axis are UNVERIFIED.
Fit: 122017 train slices only, 196 coronal slices. Evaluated: 122017 validation block only, 48 coronal slices y378..y425. Mask: thionin > 0 on the harness grid. Lookup bins: 256.

| baseline | L1 mean (SD) | SSIM mean (SD) | PSNR mean (SD) | L1_full mean (SD) |
|---|---|---|---|---|
| mean_train_target | 0.2226 (0.0618) | 0.1481 (0.0355) | 12.2443 (1.9964) | 0.1073 (0.0147) |
| gray_level_LUT | 0.1041 (0.0284) | 0.2706 (0.0457) | 17.2571 (3.0020) | 0.0922 (0.0017) |
