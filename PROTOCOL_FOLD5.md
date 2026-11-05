# Protocol: NextBrain fold 5 scoring (MRI to H&E, Pix2Pix)

Written 2026-11-05 (local), before any fold 5 checkpoint has been scored and before any fold 5 model output exists. This is a retrospective multi-dataset evaluation. One held-out donor, one seed: the result describes Case 5 (EX9-19) only and supports no claim about other donors, no significance claim, and no clinical-validation claim. Reports use the wording "retrospective multi-dataset evaluation".

Hashes that pin this protocol (protocol file, fold 5 test manifest, scoring script, folds 1-4 hash list, protocol commit) are in `LOCK_HASHES.txt`. `score_fold.py` refuses to run unless they verify.

## 1. Fold definition

- Fold 5: Case 5 (subject EX9-19) is held out. The test set is whole: every record of `splits/nextbrain_fold5.json["test"]`, including block EX9-19/48.
- Blocks P85-18/28 (Case 4 block 28) and EX9-19/48 (Case 5 block 48) are excluded from training and validation only (`exclude_blocks` in `configs/nextbrain_fold5_he.json`). They are not excluded from the test set.
- Test manifest `splits/nextbrain_fold5.json` SHA-256: `1b2e0760527e3eaf57fb090dca61391060bde71ac4581ca8861ab576c015ba75`. The file is git-ignored, so this hash (repeated in `LOCK_HASHES.txt`) is its only version control. This protocol's author did not open the test records.
- Config `configs/nextbrain_fold5_he.json` SHA-256: `8a9ec7d71d0b624a75f782f54a998f84825df9e6bbca2a3e2c5ae2df749bd9bb`. It differs from the fold 1-4 configs only in `fold`, `name` and `splits`.
- Training: 100 epochs (50 constant, 50 linear decay), Adam 2e-4, batch size 1, seed 1234, image size 256, lambda_L1 100, no augmentation, MRI to H&E on the harness grid.

## 2. Resume disclosure

Fold 5 training was interrupted after epoch 26 (2026-10-31, cause unknown, UNVERIFIED) and resumed on 2026-11-05 from `ckpt_latest.pt` (generator, discriminator, both optimizers, both schedulers, epoch counter, CPU and MPS RNG state, history). The config embedded in the checkpoint equals the current config. Epoch order is seeded per epoch (`seed + epoch`), so the data order is unchanged by the resume, but the dropout RNG stream may differ from an uninterrupted run and from folds 1-4. Folds 1-4 were not resumed. Authoritative done marker: `runs/fold5/TRAINING_DONE`.

## 3. Checkpoints

- Primary: best-validation checkpoint `outputs/nextbrain_fold5_he/ckpt_best.pt` (generator only). Selection rule, unchanged from folds 1-4 (`scripts/train_nextbrain_fold.py`): lowest validation masked L1 (L1 on RGB in [0,1] inside the tissue mask, mean over validation slices), evaluated once per epoch, updated only on strict improvement. Validation records only; flagged blocks removed.
- Secondary: final-epoch checkpoint `outputs/nextbrain_fold5_he/ckpt_final_ep100.pt` (epoch 100 of 100; the earlier "epoch 74" wording referred to the number of epochs remaining after the resume, not an epoch index).
- Each checkpoint is scored exactly once (section 7).

## 4. Metrics and comparators (copied from the folds 1-4 scoring code)

Source: `scripts/eval_nextbrain_test_fold.py` (SHA-256 `003211cb975d1917bfc7381e1cf47321dbb0bd06de49bce6068f8a03827e3e50`, last changed in commit `bd93c4e75f277fe8c722b0c0ee0a5b2fa662586d`) and `scripts/nextbrain_baselines_harness_grid_folds.py` (SHA-256 `eaccd29bfa1f8d52e5919628dd5eb771d32d04128a4105962daccdf5b14d9783`, same commit). The functions `load`, `metrics`, `boot` and the baseline fit are copied unchanged into `score_fold.py`.

- Grid: harness grid. MRI is resampled (bilinear) onto the H&E grid, the pair is scaled so the longer side is 256 (bilinear) and centered zero-padded to 256x256. Mask = MRI > 0 on that grid; pixels where the MRI is zero inside tissue are not scored.
- Per-slice metrics inside the mask: L1 on RGB in [0,1] (mean absolute error), SSIM (`skimage.metrics.structural_similarity`, `channel_axis=2`, `data_range=1.0`, map averaged over channels then over masked pixels), PSNR (10 log10(1/MSE), MSE floored at 1e-12). Generator in eval mode, output clamped to [0,1].
- Comparators, both fit on training records minus the flagged blocks and scored on the harness grid:
  - `mean_train_target`: the mean training H&E image.
  - `gray_level_LUT`: a global MRI-gray-level to RGB lookup (per-level mean of training H&E; linear interpolation across absent levels).
- Folds 1-4 report each method separately; they compute no paired difference. Per-slice baseline values are not stored in the folds 1-4 or fold 5 baseline JSON files, so `score_fold.py` recomputes the two baselines with the identical fit and scoring code.

## 5. Primary endpoint and statistics

- Pairing unit: the test slice. For each of the test slices, d = L1(Pix2Pix) minus L1(gray_level_LUT), both on the same slice, same mask, same grid. Negative d favours Pix2Pix.
- Primary endpoint: mean of d over all test slices (whole test set including EX9-19/48), best-validation checkpoint.
- Cluster for the bootstrap: the block. Case 5 is a single donor, so a donor-clustered bootstrap has one cluster and cannot be resampled; the clustering unit is therefore the block within Case 5 (the same unit as the folds 1-4 CIs). 10,000 resamples of blocks with replacement, `np.random.RandomState(12345)`, slices of the drawn blocks pooled, mean of d taken, 2.5th and 97.5th percentiles reported (the `boot` function of the folds 1-4 scoring code). Slices are never resampled individually.
- Sensitivity: two-sided Wilcoxon signed-rank test (`scipy.stats.wilcoxon`) on the per-slice d. Slices within a block are correlated, so this p-value is anti-conservative and is reported as a sensitivity check only, not as an inferential test.
- Reading convention (stated before scoring): the endpoint is reported as the point estimate and CI. A CI lying wholly below zero is described as "Pix2Pix had lower L1 than the gray-level lookup in Case 5"; a CI including zero is described as "no difference detected in Case 5". Neither statement is extended beyond Case 5.
- Secondary (same procedure, same checkpoint): paired differences of SSIM and PSNR vs gray_level_LUT, and L1, SSIM and PSNR vs mean_train_target; all with the same block bootstrap and Wilcoxon sensitivity. The same endpoints for the final-epoch checkpoint. Descriptive means, SDs and block-bootstrap CIs per method, as in folds 1-4.
- Descriptive supplement, not an endpoint: the same quantities excluding block EX9-19/48 (folds 1-4 primary tables excluded flagged records).
- No multiplicity correction is applied; only the primary endpoint is confirmatory in form, and even that supports no significance claim (one donor).

## 6. Differences from folds 1-4 (declared before scoring)

1. The whole test set (including EX9-19/48) is the primary population; in fold 4 the primary table excluded 38 flagged test slices. Folds 1-3 had no flagged test records.
2. Paired per-slice differences and a Wilcoxon sensitivity test are new; folds 1-4 report separate means and CIs only.
3. The final-epoch checkpoint is also scored; folds 1-4 scored only the best-validation checkpoint.
4. Fold 5 training was resumed (section 2).

## 7. Rules

- Each checkpoint is scored exactly once. `score_fold.py` creates `outputs/nextbrain_fold5_he/.scored_best` or `.scored_final` atomically before reading any test image and refuses if it exists. A crash after that point consumes the checkpoint; any rerun requires a dated entry in Deviations first.
- No tuning, thresholding, checkpoint choice, comparator choice or exclusion is made after scoring. The metric set, comparators, endpoint and bootstrap settings above are fixed.
- `score_fold.py` also refuses unless `LOCK_HASHES.txt` verifies, the tracked source/config/protocol files are clean (`outputs/` and `runs/` are excluded from that check; ignored files are covered by hashes), the protocol commit is an ancestor of HEAD, and `runs/fold5/TRAINING_DONE` exists.
- Fold 5 baseline summaries (`outputs/nextbrain_baselines_harness_grid_fold5.json`, written 2026-10-29 before training) already exist. They were produced from fixed training-fit baselines, as for folds 1-4, and their contents were not read when this protocol was written.
- Anything not in this document is exploratory and is labelled UNVERIFIED or exploratory in any report. Alignment between MRI and histology, convergence, and sensitivity to seed are UNVERIFIED.

## 8. Deviations

None as of 2026-11-05. Format for later entries: `YYYY-MM-DD HH:MM UTC: what changed, why, which results it could affect`.
