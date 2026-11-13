# Dataset #3 addendum 2: exploratory diagnostics (declared 2026-11-13, before anything below is computed)

Retrospective multi-dataset evaluation; two donors (Ahead 12-2017 and 15-2017), leave-one-donor-out, 3 seeds per fold. Descriptive only.

## Status of this addendum
- The test donors were already scored once (`outputs/dataset3/test_scores/`, scorer `scripts/dataset3_score_test.py`). This addendum is an **exploratory diagnostic**. It changes no reported result, selects no seed and no checkpoint, and is not an endpoint. Final epoch (100) remains the primary checkpoint; best-validation remains secondary.
- The first-pass scorer did not save predictions (it stored per-slice metrics only). The diagnostics therefore need **a second inference pass over the same 12 checkpoints** with the same frozen preprocessing (same split, same normalization constants, same grid, same mask rule: thionin > 0 on the 256 x 256 grid, same SHA-256 check of each checkpoint against `LOCK_HASHES.txt`). This is **a second test look, declared as such**: the test donor's thionin is read a second time, once per fold, by `scripts/dataset3_diagnostics.py` only. Once-only sentinels apply; a crash is logged in `DEVIATIONS_DATASET3.md` and the run is not repeated.
- Consistency check (not a selection): the uncalibrated per-slice L1 recomputed in this pass must agree with the stored first-pass values (tolerance 1e-4 on the mean); a disagreement is reported, not fixed.

## Metrics (per test slice, over the mask; then the mean over the donor's test slices)
(a) **Pearson r** between prediction and target over the masked pixels of one slice (predictions and targets as float in [0,1]). A slice whose prediction or target is constant over the mask gets no r (NaN, excluded from the mean, and counted in the output).
(b) **Calibrated L1 (oracle diagnostic, not attainable at deployment).** For each arm and checkpoint, one global affine map `y ~ a * p + b` per test donor, fitted by least squares over all masked pixels of all of that donor's test slices pooled, using that donor's test target. It is applied to the predictions of every slice of that donor, with no clipping, and the per-slice L1 over the mask is averaged. It uses the test target and therefore says how much of the L1 is a global intensity-scale/offset mismatch; it is not a result a deployed model could reach.
Arms: 12 Pix2Pix checkpoints (folds A, B; seeds 20261115, 20261116, 20261117; final and best), the gray-level lookup and the mean image (each fitted on the training donor only, as in the first pass). The lookup is non-ML gray-level pixel-value matching from the training donor.
Reported next to the uncalibrated L1 from `SUMMARY.md`. No bootstrap, no interval, no ranking of seeds.

## Panels (display only)
- Per fold, rows at fixed positions of the test slice list: index `round(q * (n - 1))` for q = 0.25, 0.50, 0.75 (not chosen by score).
- Columns: Input R2* | Pix2Pix final seed 20261115 | seed 20261116 | seed 20261117 | Lookup | Target | Error of seed 20261115 (absolute error).
- Window: the 1st to 99th percentile of the target over the mask of that slice, shared by the prediction and target columns; the input column is windowed separately (1st to 99th percentile of the input over the mask); the error column uses 0 to the width of the prediction/target window.
- Legend: "Lookup = non-ML gray-level pixel-value matching from the training donor". Caption: "Display window only; exploratory; fixed-position slices."
- The panels use the final-epoch (primary) checkpoints only and come from the same second pass.

## Limits
Two donors, one test look already taken; the sectioning axis, registration accuracy and R2* units are UNVERIFIED; the sign of the thionin-R2* correlation differs between donors in the QC (not explained). Nothing here is clinically validated.
