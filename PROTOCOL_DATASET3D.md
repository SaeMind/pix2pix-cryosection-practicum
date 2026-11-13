# Protocol for the 3D Pix2Pix models (Dataset #3, Ahead brains, R2* to thionin), declared 2026-11-13 before 3D training

Retrospective multi-dataset evaluation; two donors, leave-one-donor-out, three seeds per fold; descriptive only: no bootstrap, no interval, no significance claim, no seed selection, no clinical validation. Split: `SPLIT_DATASET3D.md` / `splits/dataset3d_split.json`. Hyper-parameters: `configs/dataset3d_pix2pix.json`.

## Status of the test donors (read this first)
**The test donors were already scored once by the 2D models** (`outputs/dataset3/test_scores/`) and looked at a second time in the exploratory diagnostics (`PROTOCOL_DATASET3_ADDENDUM2_EXPLORATORY.md`). Scoring the 3D models on the same 359 (15-2017) and 384 (12-2017) test slices is therefore **a second look and a different modality (patch-based 3D, resize-convolution generator), not an independent test**. The 2D results were seen before this protocol was written. Nothing here is pre-registered against unseen data.

## Data and preprocessing
- Training donor of fold A: 12-2017; of fold B: 15-2017. Inputs R2*, targets thionin, MNI 2009b space, 0.5 mm, volumes 394 x 466 x 378, single channel each. Tissue mask = finite and > 0.
- Normalization: the constants of the locked 2D split (R2* per donor; thionin target low 0, high = 99.5th percentile of the training donor's 2D train slices), applied voxelwise at native resolution (`mpbench.dataset3_io.normalize`), no resize and no 8-bit quantization inside the 3D pipeline; network range [-1, 1] = 2x - 1. The test donor's R2* uses its own locked constants (input only).
- The trainer opens only the training donor's R2* and thionin. **It never opens the test donor's thionin and never scores a test slice.** The test donor's R2* is not opened by the trainer either.

## Model
- Generator: 3D U-Net (`mpbench3d.models3d.UNet3DGenerator`), depth 4 (stride-2 stages), **base channels 16**, channels 16-32-64-128, instance normalization, tanh output, 1 input and 1 output channel. **Upsampling is nearest x2 followed by a 3x3x3 convolution (`up='resize'`) instead of the transposed convolution used by the 2D pix2pix U-Net, because torch 2.4.0 on MPS has no `ConvTranspose3d` (RuntimeError).** 1,049,857 parameters (transposed variant: 1,543,585); the two are not claimed to be equivalent (UNVERIFIED).
- Discriminator: 3D PatchGAN (`PatchGAN3D`), ndf 32, 3 stride-2 layers, input = condition + image (2 channels), instance norm; 2,773,921 parameters.
- Loss: vanilla GAN (BCE with logits on the patch map) plus L1 with lambda 100 (L1 over all voxels of the patch, unmasked, as in 2D). Adam 2e-4, betas (0.5, 0.999), batch size 1.
- Schedule as in 2D: 100 epochs, learning rate constant for 50 epochs then linearly decayed (the 2D LambdaLR rule `1 - max(0, epoch + 1 - 50) / 51`).

## Training patches and the definition of one epoch
- Patch 64 x 48 x 64 voxels (axes 0, 1, 2; axis 1 = coronal). Patches are drawn by `mpbench3d.patch_sampler.PatchSampler` **only inside the fold's training region** (the sampler is given a fold dictionary whose train slices are the training region, so a patch can never touch the buffer or the validation block), with at least 50% tissue (thionin tissue mask of the training donor), uniformly random positions.
- **One epoch = N = 500 patches** (500 optimizer steps of generator and discriminator), freshly drawn each epoch from `default_rng(seed + epoch)`; 100 epochs = 50,000 steps. N is a design choice, not tuned; the estimated cost is about 2 minutes per epoch (`3D_FEASIBILITY.md`, estimate).
- Seeds 20261121, 20261122, 20261123 (both folds), run sequentially.

## Validation, checkpoints
- After every epoch the model is run over the fold's validation block (48 slices, one y window) with overlapping-patch inference (below) and scored on the 256 x 256 harness grid exactly as in 2D (slice resized with the 2D `to_grid` geometry, bilinear, no quantization of the prediction; target uint8 grid; mask = thionin > 0): masked L1, SSIM, PSNR, and L1 over the whole grid.
- `ckpt_final.pt` = epoch 100 (**primary**); `ckpt_best.pt` = lowest validation L1 (**secondary**). `history.csv`, `RUN_STARTED` and `TRAINING_DONE` sentinels; a non-empty output directory is refused.

## Inference (validation now, test later)
Overlapping-patch inference with averaging: patches of 64 x 48 x 64 at stride 32 in x and z (the last start aligned to the volume edge) and stride 24 along y (the last start aligned to the end of the range to cover); every voxel's prediction is the **uniform average** of all patches covering it; outputs are mapped back with (y + 1) / 2 and clipped to [0, 1]. For the test donor the input is the donor's R2* volume; windows along y may read input slices outside the list of scored slices (input only).

## Scoring (a later step; no scorer exists yet)
- Test donors: fold A tests 15-2017 (359 slices), fold B tests 12-2017 (384 slices), the same slices as the 2D models. **Once-only scoring per checkpoint** (final primary, best-validation secondary; 3 seeds x 2 folds x 2 checkpoints = 12 evaluations) with sentinels written before each evaluation; a crash is logged in a deviations file and not re-run. The scorer will be a new script, hashed before the first test evaluation, and is the only code that may open a test donor's thionin.
- Metrics: L1, SSIM and PSNR over the thionin mask on the 256 x 256 grid per slice, then the mean over slices; the number of test slices where the 3D L1 is below the lookup L1. The 2D models and the lookup / mean-image baselines are reported from the stored 2D scores for the same slices.
- Descriptive only. A comparison with the 2D models is a comparison of two models on the same already-seen test slices.

## Differences from the 2D protocol (declared)
Patch-based 3D instead of single slices; resize-convolution generator; instance instead of batch normalization; one contiguous training region and a 48-slice validation block at the back of the extent instead of interleaved blocks (`SPLIT_DATASET3D.md`); native-resolution voxelwise normalization (no 256 x 256 resize or 8-bit quantization during training); N = 500 patches per epoch.

## Limits and UNVERIFIED items
Sectioning axis, registration accuracy (both donors), R2* units and the cause of the opposite sign of the thionin-R2* correlation between the donors; equivalence of the resize and transposed generators; whether the validation block at the back of the extent represents the training region; speed on the training run (the 1-epoch check is the only measurement). Two donors only.
