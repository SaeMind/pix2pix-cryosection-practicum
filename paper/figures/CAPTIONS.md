# Figure caption stubs

All figures: retrospective multi-dataset evaluation, 2D pipeline. No significance claim is made anywhere; intervals are
descriptive. "post hoc" marks anything decided or computed after seeing test results. No NextBrain image (or any image)
appears in any figure; they plot stored scores only. Every plotted number is in `figure_data.csv`.

## F2 (F2_nextbrain_per_fold)
NextBrain (MRI to H&E), five held-out donors (leave-one-donor-out folds 1-5). Checkpoint: Pix2Pix best-validation
checkpoint, seed 1234, whole test population (solid bars). (A) Test L1 for Pix2Pix and the gray-level lookup per fold and
pooled (mean of the five donor means). Hatched overlays (folds 4 and 5): the protocol basis, i.e. the same quantity
excluding the flagged block. Open diamond: Pix2Pix final-epoch-100 checkpoint, whole population; it exists in the stored
table for fold 5 only (folds 1-4 and the pooled value: NOT AVAILABLE, nothing computed). (B) Paired L1 difference,
Pix2Pix minus lookup, best-validation checkpoint, with the stored 95% block-bootstrap interval per fold and the two-stage
(cluster = donor) interval for the pooled row; open squares are folds 4 and 5 excluding the flagged block. Folds 1-4 and
the pooled row are exploratory / post hoc; K = 5 donors. Fold 5 contributes 0.864 of the pooled mean difference
((-0.054307/5)/-0.012569). No significance claim.

## F3 (F3_nextbrain_block_paired_diff)
NextBrain, folds 3 (P58-16) and 5 (EX9-19), best-validation checkpoint, seed 1234. Block-mean paired L1 difference
(Pix2Pix minus lookup), blocks sorted within each fold. Equal weight per block; blocks have 9-42 slices. Vermilion marks
the flagged block (fold 5: EX9-19/48); fold 3 has no flagged block. Block-level view is descriptive and post hoc; no
significance claim.

## F4 (F4_ds003590_checkpoints)
ds003590 (T2w to Nissl RGB), a single subject, pooled 92 test slices from two held-out blocks (within-subject, not
generalisable). Pix2Pix test L1 per seed at the best-validation and final (epoch 100) checkpoints, and at the
extension epochs 200, 500 and 1000 (seed 20261111 only; exploratory, post hoc). Dashed/dotted lines: gray-level
lookup and mean image. No significance claim.

## F5 (F5_ahead_final_calibration)
Ahead (R2* to thionin, one channel), folds A (train 122017, test 152017) and B (train 152017, test 122017), final
checkpoint (epoch 100), three seeds. Filled circles: L1 as scored; hollow triangles: L1 after a per-fold affine
calibration fitted on the test slices (oracle; post hoc diagnostic only, not a reportable result). Lines: lookup (orange)
and mean image (grey), as scored (heavy) and with the same calibration (light). The two panels use independent y-axes
(fold A and fold B ranges differ); compare within a panel only. No significance claim.

## F6 (F6_validation_curves)
Validation L1 versus epoch for every training run: NextBrain folds 1-5 (seed 1234), ds003590 seeds, Ahead folds A and B
seeds. Star: best-validation epoch (argmin of validation L1; asserted equal to results/epoch_table.csv for all 14 runs).
Validation populations differ between datasets; y-axes are not comparable across panels. No significance claim.

## Qualitative panels Q1-Q3 (Q1_nextbrain, Q2_ds003590, Q3_ahead)
Selection rule (fixed in code, not hand-picked): per dataset/fold, the stored test slices are ranked by per-slice L1 difference (Pix2Pix minus gray-level lookup; ascending; ties by slice id) and the slices at the
25th / 50th / 75th percentile positions, index floor(q(n-1)+0.5), are shown. Selection reads stored scores only. No prediction arrays were stored, so the nine/three selected slices per panel were run once through the stored
checkpoint (inference only, no training or re-scoring; recomputed Pix2Pix and lookup L1 were checked against the stored per-slice L1, tolerance 2e-4). Reading those test targets is an extra look at the selected test slices.
Illustrative, not evidence of generalisation; descriptive only. No significance claim. See `qualitative_selection.csv` for stored vs recomputed L1.

### Q1 (Q1_nextbrain)
- NextBrain fold 3 (test donor P58-16), n_test = 1045: p25 = P58-16/37/slice_12 (diff -0.0082); p50 = P58-16/03/slice_36 (diff +0.0129); p75 = P58-16/05/slice_04 (diff +0.0327)
- NextBrain fold 5 (test donor EX9-19), n_test = 1077: p25 = EX9-19/01/slice_03 (diff -0.0769); p50 = EX9-19/16/slice_02 (diff -0.0594); p75 = EX9-19/06/slice_04 (diff -0.0414)
- Key: Input = ex vivo MRI. Pix2Pix = fold 3: best-validation epoch 3, seed 1234; fold 5: best-validation epoch 17, seed 1234. Lookup = gray-level lookup (fit on training only). Target = histology section (H&E). Error = |prediction - target| x 4, clipped to [0, 1]. Rows = test slices at the 25th / 50th / 75th percentile of per-slice L1 difference (Pix2Pix minus lookup). 

### Q2 (Q2_ds003590)
- ds003590 (single subject, 2 held-out blocks), n_test = 92: p25 = z409 (diff +0.0148); p50 = z118 (diff +0.0197); p75 = z100 (diff +0.0239)
- Key: Input = T2w MRI. Pix2Pix = ds003590: final epoch 100, seed 20261111. Lookup = gray-level lookup (fit on training only). Target = histology section (Nissl). Error = |prediction - target| x 4, clipped to [0, 1]. Rows = test slices at the 25th / 50th / 75th percentile of per-slice L1 difference (Pix2Pix minus lookup). Single subject; the two held-out blocks are within-subject, not generalisable.

### Q3 (Q3_ahead)
- Ahead fold A (train 122017, test 152017), n_test = 359: p25 = 152017/y156 (diff -0.0951); p50 = 152017/y193 (diff -0.0866); p75 = 152017/y103 (diff -0.0665)
- Ahead fold B (train 152017, test 122017), n_test = 384: p25 = 122017/y321 (diff -0.0062); p50 = 122017/y272 (diff +0.0092); p75 = 122017/y166 (diff +0.0174)
- Key: Input = R2*. Pix2Pix = fold A: final epoch 100, seed 20261115; fold B: final epoch 100, seed 20261115. Lookup = gray-level lookup (fit on training only). Target = histology section (thionin). Error = |prediction - target| x 4, clipped to [0, 1]. Rows = test slices at the 25th / 50th / 75th percentile of per-slice L1 difference (Pix2Pix minus lookup). 
