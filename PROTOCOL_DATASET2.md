# Protocol: Dataset #2 (ds003590 sub-01, MRI T2w to nissl), declared before any Dataset #2 test scoring

Declared 2026-11-12. Framing: retrospective multi-dataset evaluation; pipeline validation only. One donor, non-tumor, not longitudinal. Results are within-donor and not generalizable. No significance claims. No clinical validation claim.

Status of this file: written after the split lock (`LOCK_DATASET2.txt`, commit 572e714) and after the train-only / val-only work listed below. No test-split slice has been scored, and no model has been trained beyond a 3-epoch smoke test on train/val. Anything not stated here is not pre-declared.

## Data and split (frozen, not revisited)
- Histology: `derivatives_historecon_sub-01_sub-01_res-0.25_nissl.nii.gz` (SHA-256 `a4331774…2515`), 448 x 320 x 628 x 3, 0.25 mm. Input: `sub-01_ses-7T_anat_sub-01_ses-7T_T2w.nii.gz`, 316 x 220 x 538, 0.5 mm. Both are ILP in the sform; the histology world box lies inside the T2w box; relative rotation about 1.5 degrees (asserted in `mpbench/dataset2_io.py`).
- Pairing: each axis-2 histology slice is paired with the T2w trilinearly resampled onto that slice through both affines, then placed on the 256 x 256 harness grid (longer side scaled to 256, centred, zero padded; the NextBrain convention). T2w to uint8: `clip(t2w / hi, 0, 1) * 255`, hi = 99.5th percentile of positive resampled T2w over training slices only (0.7003).
- Split: `splits/dataset2_split.json`, rule and numbers in `SPLIT_DATASET2.md`. Split axis 2 is the inferred sectioning axis and is UNVERIFIED. Train 201, val 47, test 92 non-empty slices (blocks: val 2-58; test 96-152 and 378-434). Never revised after seeing any test result. The loader refuses a split file whose hash differs from `LOCK_DATASET2.txt`.
- Exclusions: empty nissl slices (no brain voxel; 118 of 628, of which 25 / 10 / 22 fall in train / val / test blocks, as listed in the split file); a slice with fewer than 500 positive resampled T2w pixels or less than 99% of its area inside the T2w grid. Every excluded slice is logged with its reason; excluded test slices are reported by index.
- No atlas labels or other labels are used as an input channel. Registration quality between T2w and nissl is UNVERIFIED (descriptive overlap checks only, `qc/dataset2_sample_qc.md`).

## Model and training (fixed now)
- Pix2Pix, hyper-parameters read unchanged from `configs/nextbrain_fold5_he.json` (unet_256, ngf/ndf 32, PatchGAN, vanilla GAN, lambda_L1 100, Adam 2e-4, beta1 0.5, batch size 1, seed 1234), 100 epochs (50 constant, 50 linear decay), no flip augmentation, no other augmentation. Training uses train slices only.
- Validation (val slices) is used to monitor and to produce the best-validation checkpoint; it is not used for tuning anything else. If the run is changed after seeing validation curves, the change is logged in a deviations file before test scoring.

## Checkpoints
- **Primary: the final-epoch (epoch 100) generator.** Chosen because the validation set is a single 47-slice block, too small to select a checkpoint on reliably.
- Secondary: the best-validation checkpoint (lowest masked val L1, scored every epoch). Reported alongside, never substituted for the primary.
- Each checkpoint is scored on the test split exactly once. A `test_eval_STARTED` marker is written before scoring; a second scoring of the same checkpoint is refused. A failed or interrupted run is reported as such, not silently repeated.

## Metrics (per slice, then descriptive summaries)
- Evaluation mask: nissl > 0 on the harness grid (derived from the target; identical for every method; predictions never see it).
- Primary metric: **L1** over masked pixels x 3 channels on [0, 1] images. Secondary: **SSIM** (skimage defaults, data_range 1, RGB, map averaged over channels then masked pixels) and **PSNR** (10 log10(1 / MSE_masked)). L1_full (all 65,536 pixels) is also recorded; it is not comparable between a masked and an unmasked predictor and is not used for conclusions.

## Baselines (fit on train only, no test information)
- `mean_train_target`: pixelwise mean of the training target images.
- `gray_level_LUT`: mean training RGB per T2w uint8 level inside the mask, linearly interpolated over unseen levels; applied as `lut[A]`.
- Validation values (computed before this file was locked, val only): `qc/dataset2_val_baselines.{json,md}`. Test values are computed once with the same code after the model checkpoints are fixed.

## Reporting
- Test set = 2 blocks (slices 96-152, 378-434). Report per-slice L1 / SSIM / PSNR (all 92 slices), per-block means and the pooled mean for the model, the secondary checkpoint and both baselines. No confidence intervals (two blocks are too few to bootstrap) and no p-values.
- Statements are descriptive: whether the model's per-block L1 is lower than the LUT's, in each block separately. No threshold is declared and no claim of generalization or significance is made.
- A statement about the T2w-to-nissl mapping being learned is limited to this donor and these blocks, with the split-axis and registration caveats attached.

## Not verified (carried into any report)
Sectioning axis; physical section count; T2w acquisition details; registration quality between the T2w and the reconstructed histology; whether a single non-tumor donor qualifies as Dataset #2 (open question for the mentor).

## Integrity
SHA-256 of this file, the loader, the scripts and the val baselines are appended to `LOCK_HASHES.txt`, labeled "declared before Dataset #2 scoring". Raw archives are read-only; nothing under the data folder was modified.
