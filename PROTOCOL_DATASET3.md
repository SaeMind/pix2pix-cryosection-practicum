# Protocol: Dataset #3 (Ahead brains, MNI 2009b 0.5 mm, R2* to thionin), declared before any Dataset #3 scoring

Declared 2026-11-12. Framing: retrospective multi-dataset evaluation; pipeline validation only. Two non-demented donors, non-tumor, not longitudinal. Results are descriptive per donor and not generalizable. No significance claims. No clinical validation claim.

Status: written after the split (`SPLIT_DATASET3.md`, `splits/dataset3_split.json`) and after QC on the input and target volumes (tissue masks, mask Dice, autocorrelation). No model has been trained and no Dataset #3 test slice has been scored. One amendment (normalization) was made the same day before any training; see "Normalization". Mirrors `PROTOCOL_DATASET2.md`.

## Data and split (see `SPLIT_DATASET3.md`; `splits/dataset3_split.json`)
- Files: `mni_122017/` and `mni_152017/` under `~/practicum_data/ahead/`: `*-thionin-mni2009b.nii.gz` (target) and `*-MRI-quantitative-R2star-mni2009b.nii.gz` (input); 394 x 466 x 378 voxels, 0.5 mm isotropic, RAS, float32, one shared affine; SHA-256 values in `~/practicum_data/ahead/SHA256SUMS.txt`. Source records 10.21942/uva.16834186 and 10.21942/uva.14260088 (CC BY 4.0).
- **One-channel target**: thionin is a single-channel intensity image, so the model maps 1 channel (R2*) to 1 channel (thionin). Input is R2* only; the other contrasts, atlas labels and parcellations are never an input channel.
- **Stain mismatch**: the target here is a Nissl (thionin) stain, whereas the NextBrain evaluation used H&E and Dataset #2 used a 3-channel nissl image. Results across datasets are not directly comparable.
- **0.5 mm resampling**: these are the MNI 2009b resampled volumes (about 0.5 mm), not the 0.15 x 0.15 x 0.2 mm blockface-space volumes, which are incomplete for 12-2017 (three MRI files unreachable on Figshare).
- **Registration accuracy is UNVERIFIED** (microscopy to MRI, and each donor to the template). A mask Dice (median 0.955 and 0.936, `SPLIT_DATASET3.md`) checks outline overlap only.
- Slices: coronal = axis 1 (UNVERIFIED as the sectioning axis). Pairing: each coronal slice of R2* and thionin placed on a 256 x 256 harness grid (longer side scaled to 256, bilinear, centred, zero padded; the NextBrain convention); no loader has been written yet. Usable slice = thionin and R2* tissue masks each >= 100 px.
- Folds: A trains on 12-2017 (196 train, 48 val slices) and tests on 15-2017 (359 slices); B trains on 15-2017 (176 train, 43 val) and tests on 12-2017 (384). Validation block separated from the training blocks by a 35-slice (17.5 mm) buffer. Seed 20261114. The split is never revised after seeing any result.
- Normalization: see "Normalization" below.

## Normalization (amended before any training)
`x_norm = clip((x - low) / (high - low), 0, 1)` inside the tissue mask, outside = 0. **R2* input: per donor**, from that donor's own positive R2* values (1st / 99.5th percentile; training donor on its train slices, test donor on all its usable slices; input statistics only, no thionin used). **Thionin target**: low = 0, high = 99.5th percentile of positive thionin in the training donor's train slices only, also applied to the test donor. Reason: the first draft fitted R2* on the training donor only, but the donors' R2* differ about 850-fold in scale (units UNVERIFIED), which made the test input constant (100% below the training 1st percentile in fold A, 99.94% above the 99.5th in fold B). Per-donor scaling uses the test donor's input distribution, a declared departure from a strict training-donor-only fit. It does not address the opposite sign of the thionin-R2* voxel correlation between the donors (-0.157 vs +0.279; cause UNVERIFIED), so cross-donor transfer may fail and will be reported as observed.

## Model and training
- Pix2Pix, hyper-parameters read unchanged from `configs/nextbrain_fold5_he.json` (unet_256, ngf/ndf 32, PatchGAN, vanilla GAN, lambda_L1 100, Adam 2e-4, beta1 0.5, batch size 1), except input_nc = 1 and output_nc = 1. 100 epochs (50 constant, 50 linear decay), no flip, no other augmentation. Training uses train slices of the training donor only.
- Seeds: 20261115, 20261116, 20261117 (one run per seed per fold). Validation slices monitor training and select the secondary checkpoint; they are not used for any other tuning. Any change after seeing validation curves is logged in a deviations file before test scoring.

## Checkpoints
- **Primary: the final-epoch (epoch 100) generator.** Secondary: the best-validation checkpoint (lowest masked val L1, scored every epoch), reported alongside and never substituted for the primary.
- The test donor is scored once per checkpoint. A `test_eval_STARTED` marker is written before scoring; a second scoring of the same checkpoint is refused. A failed or interrupted run is reported as such, not silently repeated.

## Metrics
- Evaluation mask: thionin tissue mask (thionin > 0, finite) on the harness grid; derived from the target, identical for every method; predictions never see it.
- Primary: **L1** over masked pixels on the normalized [0, 1] thionin image. Secondary: **SSIM** (skimage defaults, data_range 1, map averaged over masked pixels) and **PSNR** (10 log10(1 / MSE_masked)).

## Baselines (fit on the training donor only)
- `mean_train_target`: pixelwise mean of the training thionin slices.
- `gray_level_LUT`: mean training thionin per normalized R2* level (256 levels, using the donor-specific R2* normalization above) inside the mask, linearly interpolated over unseen levels, applied as `lut[A]`.
- Validation values are computed before the first test scoring. Test values are computed once with the same code after the checkpoints are fixed.

## Reporting
- Per fold (= per test donor): per-slice L1 / SSIM / PSNR, the donor mean for each of the three seeds, the model (primary and secondary checkpoint) and both baselines. Descriptive only: whether the model's donor-mean L1 is lower than the lookup's, in each donor separately. No confidence intervals, no p-values, no pooling across the two donors into a significance statement.

## Not verified (carried into any report)
Sectioning axis; physical section counts and acquired-section indices (not derivable from the Figshare descriptions or from the section-sampling check); units and definition of the R2* files (and the opposite sign of the thionin-R2* correlation between donors); microscopy-to-MRI and template registration accuracy; whether the 0.5 mm resampling changes the R2*-thionin relation relative to the native grid.

## Integrity
SHA-256 of this file, `SPLIT_DATASET3.md`, `splits/dataset3_split.json` and the three scripts that produced them are appended to `LOCK_HASHES.txt`, labeled "declared before Dataset #3 scoring". Raw downloads are read-only; nothing under `~/practicum_data/ahead/` was modified by these scripts.
