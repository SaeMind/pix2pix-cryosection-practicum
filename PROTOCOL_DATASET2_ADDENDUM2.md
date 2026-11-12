# Addendum 2: Dataset #2 constant-lr extension to 1000 epochs. EXPLORATORY.

Declared 2026-11-12, before any extension epoch was trained and before any extension scoring. Framing: retrospective multi-dataset evaluation; one donor, non-tumor, not longitudinal; within-donor, not generalizable; no significance claim; no clinical validation claim.

**Status: EXPLORATORY, post hoc.** The test split (z96-152, z378-434) was already scored for the 100-epoch checkpoints (commit 98b9a6a, tag `dataset2-2d-v1`). The idea of training longer was formed after seeing those results, so nothing here is confirmatory and no threshold is declared. The 100-epoch results and the frozen split are not revised.

## What is run
- Start: `runs/dataset2_seed20261111/ckpt_final.pt` (epoch 100; SHA-256 `8e0d4ca8eba359103782d82a58af8e755396845a53589e47c7a0aaa3fb540bca`, recorded in `LOCK_HASHES.txt`). Read-only; the script checks the hash against the lock before use and again after the run.
- Script: `scripts/dataset2_train_ext.py` (new file; the existing `train_nextbrain_ext.py` supports NextBrain only, and `dataset2_train.py` is hashed and keeps its logic inside `main()`, so the extension mirrors its training step and validation and reuses `dataset2_common`).
- Epochs 101 to 1000 (900 epochs), batch size 1, same data (train slices only), same config file `configs/nextbrain_fold5_he.json`, no flip or other augmentation.
- **Constant lr = config lr, 2e-4**, no scheduler. This is an interpretation of "constant lr": it follows the convention of the NextBrain extension (`train_nextbrain_ext.py`, which resets lr to the config lr because the schedule ends near zero). The original schedule ended at 3.92e-6; a constant 3.92e-6 is not run.
- Validation (val block z2-58) L1, SSIM, PSNR recorded every epoch (`history_ext.csv`). Generator snapshots `ckpt_ep200.pt` ... `ckpt_ep1000.pt` every 100 epochs (9 files).
- Fixed length: no stopping rule, no early stopping.

## Limitation: not an exact continuation
`ckpt_final.pt` stores only G (keys: G, epoch, val_L1, seed, cfg, cfg_sha256, split_sha256, t2w_hi). The discriminator, both Adam optimiser states and the RNG state were not saved. The extension therefore loads G, **initialises D freshly** (normal, 0.02), **restarts both Adam optimisers**, and reseeds (seed 20261111 + 1000) for D initialisation and dropout; the per-epoch shuffling seed is seed + epoch (epochs 100 onward, so it does not repeat the original orders). A fresh D against a trained G at lr 2e-4 may perturb G early on. Results are an extension of this procedure, not of the original run's exact trajectory.

## Scoring (after training only)
- Nothing is scored until all 900 epochs finish. Stated before training: no test slice is loaded by the training script.
- Score the test split **once each** for the snapshots at epochs **200, 500 and 1000** (same metrics, mask and per-block and pooled reporting as `PROTOCOL_DATASET2.md`). Report **all three**. No epoch is selected by test score; the other six snapshots are not scored under this addendum.
- The extension scorer will be a new file, hashed in `LOCK_HASHES.txt` before it is used, with the same exclusive-create sentinel discipline (`.scored_ext_<epoch>`). The stored baseline test scores (`qc/dataset2_test_scores/baselines_test.json`) are reused; baselines are not re-scored.
- Reporting is descriptive: per block and pooled, alongside the 100-epoch results and the lookup baseline. Validation curves over epochs 1-1000 are shown for context. No bootstrap, no p-values, no claim from a single seed.

## Integrity
SHA-256 of this file and of the extension script are appended to `LOCK_HASHES.txt` labeled "declared before extension scoring". The nine snapshots are hashed after training, before any extension scoring. Raw archives are read-only. Sectioning axis and T2w-to-nissl registration quality remain UNVERIFIED.
