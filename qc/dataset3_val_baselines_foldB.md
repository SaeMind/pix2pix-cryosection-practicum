# Dataset #3 baselines, fold B (fit on 152017 train, evaluated on 152017 validation only)

Retrospective multi-dataset evaluation; pipeline validation, two donors, descriptive only. No test-donor slice was scored; the test donor's thionin was not loaded. Registration accuracy and the sectioning axis are UNVERIFIED.
Fit: 152017 train slices only, 176 coronal slices. Evaluated: 152017 validation block only, 43 coronal slices y371..y413. Mask: thionin > 0 on the harness grid. Lookup bins: 256.

| baseline | L1 mean (SD) | SSIM mean (SD) | PSNR mean (SD) | L1_full mean (SD) |
|---|---|---|---|---|
| mean_train_target | 0.2179 (0.0568) | 0.1952 (0.0296) | 12.0799 (1.5316) | 0.1242 (0.0186) |
| gray_level_LUT | 0.1091 (0.0231) | 0.3949 (0.0790) | 15.8766 (1.4706) | 0.1456 (0.0058) |
