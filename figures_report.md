# Figures report (F2-F6)

Retrospective multi-dataset evaluation. Read-only on stored scores: no training, no inference, no test re-scoring.
Nothing committed. No NextBrain (or other) image was read, drawn, copied or embedded; every figure is a plot of stored numbers.

## What was produced
- Script: `paper/make_figures.py` (run from repo root: `python3 paper/make_figures.py`; deterministic, no randomness).
- `paper/figures/`: F2..F6 each as vector `.pdf` and 300-dpi `.png`, `figure_data.csv` (1553 rows: every plotted number with source file), `CAPTIONS.md` (stub per figure: dataset, checkpoint, "post hoc" where it applies, no significance claim).
- Palette: Okabe-Ito (colour-blind safe). PDF fonts embedded as TrueType (type 42). Axes carry units (L1 in intensity units on [0,1]; difference in the same units; epochs).

| Figure | File | Content | Stored inputs |
|---|---|---|---|
| F2 | `F2_nextbrain_per_fold` | (A) per-fold L1, Pix2Pix (best-val, seed 1234) vs lookup + pooled; (B) paired difference with stored 95% interval per fold, folds 4/5 also excl. flagged, pooled row | eval_table.csv, best_LUT.json |
| F3 | `F3_nextbrain_block_paired_diff` | block-mean paired difference, folds 3 and 5, sorted, flagged block marked | long_all.csv |
| F4 | `F4_ds003590_checkpoints` | ds003590 pooled-test L1: best-val and final per seed, extension ep 200/500/1000, lookup and mean-image lines | eval_table.csv |
| F5 | `F5_ahead_final_calibration` | Ahead folds A, B: final-epoch L1 per seed, as scored and oracle-calibrated, lookup/mean-image with and without calibration | diagnostics_fold{A,B}.json |
| F6 | `F6_validation_curves` | val L1 vs epoch, all 14 runs, best-val epoch starred | 14 history.csv |

## Checks run
- F3: slice-level mean of (Pix2Pix - lookup) rebuilt from `long_all.csv` equals the stored `mean_diff` to <1e-6 (fold 3 +0.014395; fold 5 -0.054307); the script asserts this.
- F6: argmin of `val_L1` in each history.csv equals the epoch and value in `results/epoch_table.csv` for all 14 runs (53, 3, 3, 4, 17; 1, 52, 2; 1, 2, 1; 36, 44, 44).
- F5: `L1_uncalibrated_recomputed` equals the stored first-pass value in the diagnostics JSON (abs diff 0.0) and matches `eval_table.csv` final rows.
- I viewed every PNG after the last render.

## Deviations and things you should know
1. **F2 intervals come from `paired_diff_tables/best_LUT.json`, not `long_all.csv`.** The brief lists long_all.csv only, but the stored block-bootstrap and two-stage donor-level intervals live in the JSON. Re-deriving them would need a new bootstrap (new numbers). I used the stored ones; the means are cross-checked against long_all (above).
2. **Fold 3 has no flagged block.** The only flagged blocks in `long_all.csv` are fold 4 (`P85-18/28`) and fold 5 (`EX9-19/48`). F3 therefore marks one block (fold 5) and says "no flagged block" for fold 3. In fold 5 the flagged block is the single block where Pix2Pix is higher than the lookup. Fold 4 is not in F3 (not requested); its flagged block appears in F2B as the "excl. flagged" interval.
3. **F2 population/checkpoint:** panel A and the filled markers in B are the whole population, best-val checkpoint, seed 1234 (fold 4 whole is `primary_per_protocol = no` in eval_table; the protocol basis excludes the flagged block, shown as the open squares). Pooled left-panel bars are the unweighted mean of the 5 donor means (matches the stored `all whole` rows 0.144917 / 0.157486).
4. **F4 extension points are one seed (20261111), exploratory/post hoc.** There is no extension for the other seeds. The best-val checkpoint for seed 20261111 is epoch 1.
5. **F5 oracle calibration is fitted on the test slices**, so it is a post hoc diagnostic, not a result; captions and legend say so.
6. **F6 y-axes are not comparable across panels** (different validation populations). The seed-1234 NextBrain curves are noisy and several best epochs are 3-4, so the best-val checkpoint is early in several runs.
7. `*.png` is in `.gitignore`: the PNGs will not be picked up by `git add paper/figures` unless forced (the PDFs and CSV/MD will). Say if you want that changed; I did not touch `.gitignore`.
8. The `deliverables/`, `.scored_*`, `results/R*` etc. in `git status` were already untracked before this task and are untouched.

## Descriptive readings (no significance claim)
- NextBrain: Pix2Pix lower than lookup in folds 2, 4, 5; higher in fold 3; no difference detected in fold 1. The pooled K=5 interval [-0.0350, +0.0049] includes 0 (exploratory / post hoc; donor-level test cannot go below p=0.0625 with K=5).
- ds003590: every Pix2Pix checkpoint plotted (0.087-0.121) is above the gray-level lookup (0.0755) and below the mean image (0.164). Single subject, within-subject only.
- Ahead: as-scored Pix2Pix L1 is below both baselines in fold A (0.263-0.265 vs 0.3375 lookup, 0.3306 mean) and in fold B for seeds 20261116/17 but not 20261115 vs lookup (0.1665 vs 0.1635). Oracle calibration lowers every arm, including both baselines.

## Inventory: existing PNG/PDF in `outputs/` and `qc/`
128 files (127 PNG, 1 PDF). Classification is by directory, filename and a spot-check of 6 images (viewed: resolution_audit, perslice_L1_fold3, qc/overlays/overlay_z040, closeout/panels/fold1_panels, nextbrain_qc_flagged/montage_case4_block28, figures_fold3/tile_r1_c1); the rest are classified from path and name, **not** each opened.
- "NextBrain imagery = YES" means the file shows tissue images (MRI, H&E, LFB or predictions of them): **42 files** (outputs/closeout/panels 5, closeout/panels_windowed 5, figures_fold3 panels + 15 tiles 16, nextbrain_qc_flagged 16). 
- **21 of those 42 are tracked in git** (closeout/panels_windowed 5, figures_fold3 panels_fold3 + 15 tiles). If the paper repo is made public, these are the NextBrain-image files to review first. (The other 21 are ignored by `*.png` or untracked.)
- Plot-only NextBrain files (val curves, per-slice L1) contain no tissue image: marked "no".
- `qc/overlays*` and `outputs/resolution_audit.png` are D2 DigiMouse mouse CT/PET/cryosection; the dataset2/dataset3 panels are ds003590 and Ahead respectively.

| File | Dataset | Kind | Size (px) | File size | NextBrain imagery | Tracked in git |
|---|---|---|---|---|---|---|
| `outputs/closeout/panels/fold1_panels.png` | NextBrain | image panel/tile/montage (MRI, H&E, LFB or prediction) | 1280x1280 | 369 KB | YES | no |
| `outputs/closeout/panels/fold2_panels.png` | NextBrain | image panel/tile/montage (MRI, H&E, LFB or prediction) | 1280x1280 | 436 KB | YES | no |
| `outputs/closeout/panels/fold3_panels.png` | NextBrain | image panel/tile/montage (MRI, H&E, LFB or prediction) | 1280x1280 | 323 KB | YES | no |
| `outputs/closeout/panels/fold4_panels.png` | NextBrain | image panel/tile/montage (MRI, H&E, LFB or prediction) | 1280x1280 | 289 KB | YES | no |
| `outputs/closeout/panels/fold5_panels.png` | NextBrain | image panel/tile/montage (MRI, H&E, LFB or prediction) | 1280x1280 | 421 KB | YES | no |
| `outputs/closeout/panels_windowed/fold1_panels_windowed.png` | NextBrain | image panel/tile/montage (MRI, H&E, LFB or prediction) | 1650x1035 | 387 KB | YES | yes |
| `outputs/closeout/panels_windowed/fold2_panels_windowed.png` | NextBrain | image panel/tile/montage (MRI, H&E, LFB or prediction) | 1650x1035 | 395 KB | YES | yes |
| `outputs/closeout/panels_windowed/fold3_panels_windowed.png` | NextBrain | image panel/tile/montage (MRI, H&E, LFB or prediction) | 1650x1035 | 393 KB | YES | yes |
| `outputs/closeout/panels_windowed/fold4_panels_windowed.png` | NextBrain | image panel/tile/montage (MRI, H&E, LFB or prediction) | 1650x1035 | 340 KB | YES | yes |
| `outputs/closeout/panels_windowed/fold5_panels_windowed.png` | NextBrain | image panel/tile/montage (MRI, H&E, LFB or prediction) | 1650x1035 | 330 KB | YES | yes |
| `outputs/closeout/val_curves_5folds.pdf` | NextBrain | plot | vector PDF | 24 KB | no (plot only, no tissue image) | yes |
| `outputs/closeout/val_curves_5folds.png` | NextBrain | plot | 2400x1440 | 528 KB | no (plot only, no tissue image) | yes |
| `outputs/dataset2/panels_ext_ep100.png` | ds003590 (T2w->Nissl) | image panels | 1430x1716 | 992 KB | no | yes |
| `outputs/dataset2/panels_ext_ep1000.png` | ds003590 (T2w->Nissl) | image panels | 1430x1716 | 998 KB | no | yes |
| `outputs/dataset2/panels_ext_ep200.png` | ds003590 (T2w->Nissl) | image panels | 1430x1716 | 976 KB | no | yes |
| `outputs/dataset2/panels_ext_ep500.png` | ds003590 (T2w->Nissl) | image panels | 1430x1716 | 1005 KB | no | yes |
| `outputs/dataset2/prediction_panels.png` | ds003590 (T2w->Nissl) | image panels | 1540x1848 | 1131 KB | no | yes |
| `outputs/dataset2/val_curves.png` | ds003590 (T2w->Nissl) | plot | 1120x640 | 126 KB | no | yes |
| `outputs/dataset2/val_curves_ext.png` | ds003590 (T2w->Nissl) | plot | 1280x640 | 106 KB | no | yes |
| `outputs/dataset3/diagnostics/panel_dataset3_foldA.png` | Ahead (R2*->thionin) | image panels / QC | 2275x1118 | 750 KB | no | yes |
| `outputs/dataset3/diagnostics/panel_dataset3_foldB.png` | Ahead (R2*->thionin) | image panels / QC | 2275x1118 | 869 KB | no | yes |
| `outputs/dataset3/qc_122017_z136.png` | Ahead (R2*->thionin) | image panels / QC | 1365x546 | 281 KB | no | yes |
| `outputs/dataset3/qc_122017_z233.png` | Ahead (R2*->thionin) | image panels / QC | 1365x546 | 276 KB | no | yes |
| `outputs/dataset3/qc_122017_z330.png` | Ahead (R2*->thionin) | image panels / QC | 1365x546 | 184 KB | no | yes |
| `outputs/dataset3/qc_152017_z144.png` | Ahead (R2*->thionin) | image panels / QC | 1365x546 | 308 KB | no | yes |
| `outputs/dataset3/qc_152017_z234.png` | Ahead (R2*->thionin) | image panels / QC | 1365x546 | 287 KB | no | yes |
| `outputs/dataset3/qc_152017_z323.png` | Ahead (R2*->thionin) | image panels / QC | 1365x546 | 207 KB | no | yes |
| `outputs/dataset3/qc_loader_foldA.png` | Ahead (R2*->thionin) | image panels / QC | 975x1560 | 288 KB | no | yes |
| `outputs/dataset3/qc_loader_foldB.png` | Ahead (R2*->thionin) | image panels / QC | 975x1560 | 297 KB | no | yes |
| `outputs/dataset3/val_curves_dataset3.png` | Ahead (R2*->thionin) | plot | 1430x520 | 138 KB | no | yes |
| `outputs/figures_fold3/panels_fold3.png` | NextBrain | image panel/tile/montage (MRI, H&E, LFB or prediction) | 1280x768 | 297 KB | YES | yes |
| `outputs/figures_fold3/perslice_L1_fold3.png` | NextBrain fold 3 | plot | 1600x940 | 273 KB | no (plot only) | yes |
| `outputs/figures_fold3/tile_r1_c1.png` | NextBrain | image panel/tile/montage (MRI, H&E, LFB or prediction) | 256x256 | 14 KB | YES | yes |
| `outputs/figures_fold3/tile_r1_c2.png` | NextBrain | image panel/tile/montage (MRI, H&E, LFB or prediction) | 256x256 | 20 KB | YES | yes |
| `outputs/figures_fold3/tile_r1_c3.png` | NextBrain | image panel/tile/montage (MRI, H&E, LFB or prediction) | 256x256 | 15 KB | YES | yes |
| `outputs/figures_fold3/tile_r1_c4.png` | NextBrain | image panel/tile/montage (MRI, H&E, LFB or prediction) | 256x256 | 20 KB | YES | yes |
| `outputs/figures_fold3/tile_r1_c5.png` | NextBrain | image panel/tile/montage (MRI, H&E, LFB or prediction) | 256x256 | 26 KB | YES | yes |
| `outputs/figures_fold3/tile_r2_c1.png` | NextBrain | image panel/tile/montage (MRI, H&E, LFB or prediction) | 256x256 | 13 KB | YES | yes |
| `outputs/figures_fold3/tile_r2_c2.png` | NextBrain | image panel/tile/montage (MRI, H&E, LFB or prediction) | 256x256 | 25 KB | YES | yes |
| `outputs/figures_fold3/tile_r2_c3.png` | NextBrain | image panel/tile/montage (MRI, H&E, LFB or prediction) | 256x256 | 14 KB | YES | yes |
| `outputs/figures_fold3/tile_r2_c4.png` | NextBrain | image panel/tile/montage (MRI, H&E, LFB or prediction) | 256x256 | 28 KB | YES | yes |
| `outputs/figures_fold3/tile_r2_c5.png` | NextBrain | image panel/tile/montage (MRI, H&E, LFB or prediction) | 256x256 | 36 KB | YES | yes |
| `outputs/figures_fold3/tile_r3_c1.png` | NextBrain | image panel/tile/montage (MRI, H&E, LFB or prediction) | 256x256 | 11 KB | YES | yes |
| `outputs/figures_fold3/tile_r3_c2.png` | NextBrain | image panel/tile/montage (MRI, H&E, LFB or prediction) | 256x256 | 16 KB | YES | yes |
| `outputs/figures_fold3/tile_r3_c3.png` | NextBrain | image panel/tile/montage (MRI, H&E, LFB or prediction) | 256x256 | 11 KB | YES | yes |
| `outputs/figures_fold3/tile_r3_c4.png` | NextBrain | image panel/tile/montage (MRI, H&E, LFB or prediction) | 256x256 | 16 KB | YES | yes |
| `outputs/figures_fold3/tile_r3_c5.png` | NextBrain | image panel/tile/montage (MRI, H&E, LFB or prediction) | 256x256 | 20 KB | YES | yes |
| `outputs/figures_fold3/val_curve_fold3.png` | NextBrain | plot | 720x480 | 48 KB | no (plot only, no tissue image) | yes |
| `outputs/nextbrain_fold1_he/val_curve_epoch010.png` | NextBrain | plot | 720x480 | 38 KB | no (plot only, no tissue image) | no |
| `outputs/nextbrain_fold1_he/val_curve_epoch020.png` | NextBrain | plot | 720x480 | 45 KB | no (plot only, no tissue image) | no |
| `outputs/nextbrain_fold1_he/val_curve_epoch030.png` | NextBrain | plot | 720x480 | 46 KB | no (plot only, no tissue image) | no |
| `outputs/nextbrain_fold1_he/val_curve_epoch040.png` | NextBrain | plot | 720x480 | 48 KB | no (plot only, no tissue image) | no |
| `outputs/nextbrain_fold1_he/val_curve_epoch050.png` | NextBrain | plot | 720x480 | 48 KB | no (plot only, no tissue image) | no |
| `outputs/nextbrain_fold1_he/val_curve_epoch060.png` | NextBrain | plot | 720x480 | 50 KB | no (plot only, no tissue image) | no |
| `outputs/nextbrain_fold1_he/val_curve_epoch070.png` | NextBrain | plot | 720x480 | 51 KB | no (plot only, no tissue image) | no |
| `outputs/nextbrain_fold1_he/val_curve_epoch080.png` | NextBrain | plot | 720x480 | 51 KB | no (plot only, no tissue image) | no |
| `outputs/nextbrain_fold1_he/val_curve_epoch090.png` | NextBrain | plot | 720x480 | 50 KB | no (plot only, no tissue image) | no |
| `outputs/nextbrain_fold1_he/val_curve_epoch100.png` | NextBrain | plot | 720x480 | 51 KB | no (plot only, no tissue image) | no |
| `outputs/nextbrain_fold2_he/val_curve_epoch010.png` | NextBrain | plot | 720x480 | 37 KB | no (plot only, no tissue image) | no |
| `outputs/nextbrain_fold2_he/val_curve_epoch020.png` | NextBrain | plot | 720x480 | 41 KB | no (plot only, no tissue image) | no |
| `outputs/nextbrain_fold2_he/val_curve_epoch030.png` | NextBrain | plot | 720x480 | 41 KB | no (plot only, no tissue image) | no |
| `outputs/nextbrain_fold2_he/val_curve_epoch040.png` | NextBrain | plot | 720x480 | 43 KB | no (plot only, no tissue image) | no |
| `outputs/nextbrain_fold2_he/val_curve_epoch050.png` | NextBrain | plot | 720x480 | 43 KB | no (plot only, no tissue image) | no |
| `outputs/nextbrain_fold2_he/val_curve_epoch060.png` | NextBrain | plot | 720x480 | 44 KB | no (plot only, no tissue image) | no |
| `outputs/nextbrain_fold2_he/val_curve_epoch070.png` | NextBrain | plot | 720x480 | 45 KB | no (plot only, no tissue image) | no |
| `outputs/nextbrain_fold2_he/val_curve_epoch080.png` | NextBrain | plot | 720x480 | 46 KB | no (plot only, no tissue image) | no |
| `outputs/nextbrain_fold2_he/val_curve_epoch090.png` | NextBrain | plot | 720x480 | 45 KB | no (plot only, no tissue image) | no |
| `outputs/nextbrain_fold2_he/val_curve_epoch100.png` | NextBrain | plot | 720x480 | 45 KB | no (plot only, no tissue image) | no |
| `outputs/nextbrain_fold3_he/val_curve_epoch010.png` | NextBrain | plot | 720x480 | 39 KB | no (plot only, no tissue image) | no |
| `outputs/nextbrain_fold3_he/val_curve_epoch020.png` | NextBrain | plot | 720x480 | 44 KB | no (plot only, no tissue image) | no |
| `outputs/nextbrain_fold3_he/val_curve_epoch030.png` | NextBrain | plot | 720x480 | 44 KB | no (plot only, no tissue image) | no |
| `outputs/nextbrain_fold3_he/val_curve_epoch040.png` | NextBrain | plot | 720x480 | 46 KB | no (plot only, no tissue image) | no |
| `outputs/nextbrain_fold3_he/val_curve_epoch050.png` | NextBrain | plot | 720x480 | 46 KB | no (plot only, no tissue image) | no |
| `outputs/nextbrain_fold3_he/val_curve_epoch060.png` | NextBrain | plot | 720x480 | 47 KB | no (plot only, no tissue image) | no |
| `outputs/nextbrain_fold3_he/val_curve_epoch070.png` | NextBrain | plot | 720x480 | 48 KB | no (plot only, no tissue image) | no |
| `outputs/nextbrain_fold3_he/val_curve_epoch080.png` | NextBrain | plot | 720x480 | 49 KB | no (plot only, no tissue image) | no |
| `outputs/nextbrain_fold3_he/val_curve_epoch090.png` | NextBrain | plot | 720x480 | 48 KB | no (plot only, no tissue image) | no |
| `outputs/nextbrain_fold3_he/val_curve_epoch100.png` | NextBrain | plot | 720x480 | 48 KB | no (plot only, no tissue image) | no |
| `outputs/nextbrain_fold4_he/val_curve_epoch010.png` | NextBrain | plot | 720x480 | 39 KB | no (plot only, no tissue image) | no |
| `outputs/nextbrain_fold4_he/val_curve_epoch020.png` | NextBrain | plot | 720x480 | 43 KB | no (plot only, no tissue image) | no |
| `outputs/nextbrain_fold4_he/val_curve_epoch030.png` | NextBrain | plot | 720x480 | 43 KB | no (plot only, no tissue image) | no |
| `outputs/nextbrain_fold4_he/val_curve_epoch040.png` | NextBrain | plot | 720x480 | 44 KB | no (plot only, no tissue image) | no |
| `outputs/nextbrain_fold4_he/val_curve_epoch050.png` | NextBrain | plot | 720x480 | 45 KB | no (plot only, no tissue image) | no |
| `outputs/nextbrain_fold4_he/val_curve_epoch060.png` | NextBrain | plot | 720x480 | 46 KB | no (plot only, no tissue image) | no |
| `outputs/nextbrain_fold4_he/val_curve_epoch070.png` | NextBrain | plot | 720x480 | 47 KB | no (plot only, no tissue image) | no |
| `outputs/nextbrain_fold4_he/val_curve_epoch080.png` | NextBrain | plot | 720x480 | 48 KB | no (plot only, no tissue image) | no |
| `outputs/nextbrain_fold4_he/val_curve_epoch090.png` | NextBrain | plot | 720x480 | 47 KB | no (plot only, no tissue image) | no |
| `outputs/nextbrain_fold4_he/val_curve_epoch100.png` | NextBrain | plot | 720x480 | 47 KB | no (plot only, no tissue image) | no |
| `outputs/nextbrain_fold5_he/val_curve_epoch010.png` | NextBrain | plot | 720x480 | 36 KB | no (plot only, no tissue image) | no |
| `outputs/nextbrain_fold5_he/val_curve_epoch020.png` | NextBrain | plot | 720x480 | 39 KB | no (plot only, no tissue image) | no |
| `outputs/nextbrain_fold5_he/val_curve_epoch030.png` | NextBrain | plot | 720x480 | 39 KB | no (plot only, no tissue image) | no |
| `outputs/nextbrain_fold5_he/val_curve_epoch040.png` | NextBrain | plot | 720x480 | 40 KB | no (plot only, no tissue image) | no |
| `outputs/nextbrain_fold5_he/val_curve_epoch050.png` | NextBrain | plot | 720x480 | 40 KB | no (plot only, no tissue image) | no |
| `outputs/nextbrain_fold5_he/val_curve_epoch060.png` | NextBrain | plot | 720x480 | 41 KB | no (plot only, no tissue image) | no |
| `outputs/nextbrain_fold5_he/val_curve_epoch070.png` | NextBrain | plot | 720x480 | 42 KB | no (plot only, no tissue image) | no |
| `outputs/nextbrain_fold5_he/val_curve_epoch080.png` | NextBrain | plot | 720x480 | 43 KB | no (plot only, no tissue image) | no |
| `outputs/nextbrain_fold5_he/val_curve_epoch090.png` | NextBrain | plot | 720x480 | 42 KB | no (plot only, no tissue image) | no |
| `outputs/nextbrain_fold5_he/val_curve_epoch100.png` | NextBrain | plot | 720x480 | 42 KB | no (plot only, no tissue image) | no |
| `outputs/nextbrain_qc_flagged/case2_block20_slice_00.png` | NextBrain | image panel/tile/montage (MRI, H&E, LFB or prediction) | 2710x400 | 108 KB | YES | no |
| `outputs/nextbrain_qc_flagged/case2_block20_slice_08.png` | NextBrain | image panel/tile/montage (MRI, H&E, LFB or prediction) | 2710x400 | 114 KB | YES | no |
| `outputs/nextbrain_qc_flagged/case2_block20_slice_16.png` | NextBrain | image panel/tile/montage (MRI, H&E, LFB or prediction) | 2710x400 | 66 KB | YES | no |
| `outputs/nextbrain_qc_flagged/case3_block20_slice_00.png` | NextBrain | image panel/tile/montage (MRI, H&E, LFB or prediction) | 2242x400 | 258 KB | YES | no |
| `outputs/nextbrain_qc_flagged/case3_block20_slice_08.png` | NextBrain | image panel/tile/montage (MRI, H&E, LFB or prediction) | 2242x400 | 278 KB | YES | no |
| `outputs/nextbrain_qc_flagged/case3_block20_slice_16.png` | NextBrain | image panel/tile/montage (MRI, H&E, LFB or prediction) | 2242x400 | 81 KB | YES | no |
| `outputs/nextbrain_qc_flagged/case4_block28_slice_00.png` | NextBrain | image panel/tile/montage (MRI, H&E, LFB or prediction) | 1242x400 | 37 KB | YES | no |
| `outputs/nextbrain_qc_flagged/case4_block28_slice_19.png` | NextBrain | image panel/tile/montage (MRI, H&E, LFB or prediction) | 1242x400 | 93 KB | YES | no |
| `outputs/nextbrain_qc_flagged/case4_block28_slice_37.png` | NextBrain | image panel/tile/montage (MRI, H&E, LFB or prediction) | 1242x400 | 59 KB | YES | no |
| `outputs/nextbrain_qc_flagged/case5_block48_slice_00.png` | NextBrain | image panel/tile/montage (MRI, H&E, LFB or prediction) | 1552x400 | 18 KB | YES | no |
| `outputs/nextbrain_qc_flagged/case5_block48_slice_17.png` | NextBrain | image panel/tile/montage (MRI, H&E, LFB or prediction) | 1552x400 | 52 KB | YES | no |
| `outputs/nextbrain_qc_flagged/case5_block48_slice_33.png` | NextBrain | image panel/tile/montage (MRI, H&E, LFB or prediction) | 1552x400 | 38 KB | YES | no |
| `outputs/nextbrain_qc_flagged/montage_case2_block20_control.png` | NextBrain | image panel/tile/montage (MRI, H&E, LFB or prediction) | 2710x1212 | 284 KB | YES | no |
| `outputs/nextbrain_qc_flagged/montage_case3_block20_control.png` | NextBrain | image panel/tile/montage (MRI, H&E, LFB or prediction) | 2242x1212 | 617 KB | YES | no |
| `outputs/nextbrain_qc_flagged/montage_case4_block28_flagged.png` | NextBrain | image panel/tile/montage (MRI, H&E, LFB or prediction) | 1242x1212 | 188 KB | YES | no |
| `outputs/nextbrain_qc_flagged/montage_case5_block48_flagged.png` | NextBrain | image panel/tile/montage (MRI, H&E, LFB or prediction) | 1552x1212 | 108 KB | YES | no |
| `outputs/resolution_audit.png` | D2 DigiMouse (CT/PET/cryosection) | plot (spectra) | 2250x660 | 216 KB | no | no |
| `outputs/val_curves_all_folds.png` | NextBrain | plot | 1040x650 | 183 KB | no (plot only, no tissue image) | no |
| `qc/overlays/overlay_z040.png` | D2 DigiMouse (CT/PET/cryosection) | CT/PET-cryosection overlay (image) | 1140x992 | 1156 KB | no (mouse) | no |
| `qc/overlays/overlay_z080.png` | D2 DigiMouse (CT/PET/cryosection) | CT/PET-cryosection overlay (image) | 1140x992 | 1206 KB | no (mouse) | no |
| `qc/overlays/overlay_z110.png` | D2 DigiMouse (CT/PET/cryosection) | CT/PET-cryosection overlay (image) | 1140x992 | 1175 KB | no (mouse) | no |
| `qc/overlays/overlay_z140.png` | D2 DigiMouse (CT/PET/cryosection) | CT/PET-cryosection overlay (image) | 1140x992 | 1097 KB | no (mouse) | no |
| `qc/overlays/overlay_z170.png` | D2 DigiMouse (CT/PET/cryosection) | CT/PET-cryosection overlay (image) | 1140x992 | 1000 KB | no (mouse) | no |
| `qc/overlays_pet/pet_overlay_z010.png` | D2 DigiMouse (CT/PET/cryosection) | CT/PET-cryosection overlay (image) | 1520x992 | 1080 KB | no (mouse) | no |
| `qc/overlays_pet/pet_overlay_z040.png` | D2 DigiMouse (CT/PET/cryosection) | CT/PET-cryosection overlay (image) | 1520x992 | 1386 KB | no (mouse) | no |
| `qc/overlays_pet/pet_overlay_z080.png` | D2 DigiMouse (CT/PET/cryosection) | CT/PET-cryosection overlay (image) | 1520x992 | 1452 KB | no (mouse) | no |
| `qc/overlays_pet/pet_overlay_z110.png` | D2 DigiMouse (CT/PET/cryosection) | CT/PET-cryosection overlay (image) | 1520x992 | 1417 KB | no (mouse) | no |
| `qc/overlays_pet/pet_overlay_z140.png` | D2 DigiMouse (CT/PET/cryosection) | CT/PET-cryosection overlay (image) | 1520x992 | 1317 KB | no (mouse) | no |
| `qc/overlays_pet/pet_overlay_z170.png` | D2 DigiMouse (CT/PET/cryosection) | CT/PET-cryosection overlay (image) | 1520x992 | 1182 KB | no (mouse) | no |
| `qc/overlays_pet/pet_overlay_z195.png` | D2 DigiMouse (CT/PET/cryosection) | CT/PET-cryosection overlay (image) | 1520x992 | 1041 KB | no (mouse) | no |
