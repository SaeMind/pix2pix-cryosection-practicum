# 2D Pix2Pix: Methods, Results and Limitations (draft from result files)

Status: DRAFT. Retrospective multi-dataset evaluation of 2D Pix2Pix translation from MRI-type input to histology-type output, with non-learned baselines. Descriptive only; no significance claims; this is not a clinical validation.

How numbers get here: `paper/build_2d_sections.py` reads them from `results/eval_table.csv`, `results/epoch_table.csv`, `results/generalization_matrix.csv` (made by `eval_all.py` from the stored per-slice test scores of the existing checkpoints) and from the project files named in the text. Statements that are not a number from a file and that I could not check against a file are marked **[VERIFY]**. No outlier report exists as a document (`audit_2d.md`, item 7); the outlier findings below are assembled from the post hoc diagnostic files and are post hoc.

## Methods

### Data

| dataset | donors | input | target | licence (as recorded in project files) |
|---|---|---|---|---|
| NextBrain | 5 donors (cases 1-5: P57-16, P41-16, P58-16, P85-18, EX9-19), human brain hemispheres (ex vivo [VERIFY]) | MRI slice, 8-bit gray (contrast and scanner [VERIFY]) | H&E, RGB, histology in-plane 0.1 mm (`outputs/nextbrain_prereg.md`) | CC BY-NC-ND 4.0 per `README.md`; whether the field belongs to the data record is UNVERIFIED |
| ds003590 (OpenNeuro; project "Dataset #2") | 1 donor (`sub-01`; per the cited paper one left hemisphere of the Allen donor, not stated in the dataset files) | T2w, 316 x 220 x 538 at 0.5 mm | Nissl, RGB, 448 x 320 x 628 at 0.25 mm (`PROTOCOL_DATASET2.md`) | CC0 (`DATASET2_SHEET.md`) |
| Ahead brains (project "Dataset #3") | 2 donors (12-2017, 15-2017) | quantitative R2*, MNI 2009b space, 394 x 466 x 378 at 0.5 mm | thionin (Nissl), 1 channel, same grid (`PROTOCOL_DATASET3.md`) | CC BY 4.0 (`DATASET3_SHEET.md`) |

### Preprocessing

All pairs are placed on a 256 x 256 grid: scale = 256 / max(height, width), bilinear resize, centred zero padding (`outputs/nextbrain_prereg.md`; the same convention is used for the other two datasets, `PROTOCOL_DATASET2.md`, `PROTOCOL_DATASET3.md`). The generator input is 1 channel scaled to [-1, 1]; metrics are computed on [0, 1] images. The evaluation mask is the tissue mask: MRI > 0 for NextBrain (derived from the input), Nissl > 0 for ds003590 and thionin > 0 for Ahead (derived from the target; the predictor never sees the mask).

- **NextBrain.** Each modality is resized independently; only complete non-empty triplets are used. Two histology blocks with mismatched MRI and H&E canvases (P85-18 block 28: MRI 754x1036 vs H&E 333x428; EX9-19 block 48: MRI 289x436 vs H&E 1049x992; 72 records, `outputs/nextbrain_analysis_addendum2.md`) are excluded from training and validation in every fold; test sets keep all complete triplets and both populations are reported. Training / validation slices after exclusion: fold 1: 3578 / 404; fold 2: 3626 / 436; fold 3: 3588 / 367; fold 4: 3603 / 441; fold 5: 3573 / 384 (`outputs/nextbrain_fold{k}_he/train.log`).
- **ds003590.** Each histology slice along axis 2 (the inferred sectioning axis, UNVERIFIED) is paired with the T2w trilinearly resampled onto that slice through both affines. T2w is converted to uint8 as `clip(t2w / hi, 0, 1) * 255` with hi = 0.7003, the 99.5th percentile of positive resampled T2w over training slices (`PROTOCOL_DATASET2.md`). Empty histology slices are excluded; slices per split (non-empty): train 201, validation 47, test 92.
- **Ahead.** Coronal slices (axis 1, UNVERIFIED as the sectioning axis) of the MNI 2009b R2* and thionin volumes. R2* is normalised per donor (1st and 99.5th percentile of that donor's positive R2* values) because the two donors' R2* scales differ: median positive R2* 35.04 (12-2017) vs 0.0411 (15-2017), ratio 852 (units UNVERIFIED). The thionin target is divided by the 99.5th percentile of the training donor's training slices (78.98 for fold A, 102.71 for fold B) and applied unchanged to the test donor. Per-donor scaling of the input uses the test donor's own input values (not its target), a declared departure from a training-donor-only fit.

### Pix2Pix configuration

Pix2Pix with a `unet_256` generator (ngf 32, batch norm, dropout during training) and a PatchGAN discriminator (`basic`, 3 layers, ndf 32), vanilla GAN loss, lambda_L1 100, Adam (lr 0.0002, beta1 0.5, beta2 0.999), batch size 1, 50 epochs at constant learning rate then 50 epochs of linear decay (100 epochs), no flip augmentation, no other augmentation. The hyper-parameters were fixed in the fold 5 config and reused unchanged for ds003590 and Ahead (`PROTOCOL_DATASET2.md`, `configs/dataset3_pix2pix_1ch.json`). Generator channels, read from the checkpoints: 1 -> 3 for NextBrain and ds003590, 1 -> 1 for Ahead (`results/README_eval.md`). NextBrain: one run per fold (seed 1234); ds003590: 3 seeds (20261111-20261113); Ahead: 3 seeds per fold (20261115-20261117). Training ran on an Apple GPU (MPS), median 303 s per epoch on NextBrain (`history.csv`). A model is evaluated in eval mode, so it returns one deterministic output per input slice.

### Baselines

The **lookup baseline** is non-ML pixel-value matching: for each of the 256 integer input gray levels, the mean training target value (per colour channel) over mask pixels with that level; levels absent from the training set are filled by linear interpolation and held flat beyond the ends; the prediction is `lut[input]`, zero outside the mask. It is fit on the training split only, never on validation or test slices, and uses no learned parameters (`scripts/dataset2_common.py`, `scripts/dataset3_common.py`, `scripts/nextbrain_baselines_harness_grid.py`). The **mean-image baseline** is the pixelwise mean of the training targets over the whole grid (unmasked, so weak by construction).

### Splits (donor-level where donors allow it)

- **NextBrain:** leave-one-donor-out, 5 folds; validation = whole blocks taken from the 4 training donors (never single slices); the held-out donor supplies the whole test set.
- **ds003590:** one donor, so a patient-level split is impossible; the split is 7 contiguous blocks along axis 2 separated by 37-slice (9.25 mm) buffers (the largest first lag with mean Pearson r < 0.2 in brain-mask voxels, `SPLIT_DATASET2.md`; threshold is a judgment), block labels assigned with seed 20261111: test blocks = axis-2 slices 96-152 and 378-434. All results are **within-donor and not generalizable**.
- **Ahead:** leave-one-donor-out with 2 donors: fold A trains on 12-2017 (196 train / 48 validation slices) and tests on 15-2017 (359 slices); fold B trains on 15-2017 (176 / 43) and tests on 12-2017 (384). The validation block is separated from the training blocks by a 35-slice (17.5 mm) buffer; seed 20261114.
- Each protocol declares that its split was never revised after test results were seen [VERIFY against git history]. Locking and its exceptions: the ds003590 and Ahead protocols and splits were hashed in `LOCK_HASHES.txt` before scoring, but the ds003590 test scorer (`scripts/dataset2_score_test.py`) was written after the protocol and its hash was recorded after scoring (`LOCK_HASHES.txt` line 40; `DEVIATIONS_DATASET2.md` D1); the Ahead smoke test and 1-epoch check ran before their scripts were hashed (`LOCK_HASHES.txt` lines 79 and 93; `DEVIATIONS_DATASET3.md` item 2); and the Ahead checkpoints were evaluated a second time in the exploratory diagnostics (`DEVIATIONS_DATASET3.md` item 3, `ERRATA_DATASET3.md`), so "scored once" holds for the first-pass scoring only. For NextBrain folds 1-4 the checkpoint and result hashes were recorded after the one-time test evaluation and the fold 3 evaluation was launched by an unverified process (`STATUS.md`, `HANDOFF_LOG.md`); NextBrain fold 5 training was interrupted at epoch 26 and resumed; further deviations are in `DEVIATIONS_*.md`.
### Metrics and aggregation

L1 (mean absolute error over masked pixels and channels, [0, 1] images), SSIM (`skimage` defaults: 7 x 7 uniform window, `data_range` 1; map computed on the whole image, averaged over channels and then over mask pixels) and PSNR (10 log10(1 / MSE) over masked pixels), per slice, then averaged over slices (`results/README_eval.md`). NextBrain aggregates are unweighted means over donors. Primary checkpoint: best-validation for NextBrain; final epoch (100) for ds003590 and Ahead; the other checkpoint is reported as secondary. Absolute values are not comparable across datasets (different masks, stains and channels).

## Results

### NextBrain: five held-out donors

Each fold follows the document that governed it: folds 1-3 and 5 on the whole test set, fold 4 excluding its 38 flagged records (`BASIS_NOTE.md`). Best-validation checkpoint, one seed per fold.

| fold | held-out donor | population | n slices | best-val epoch | Pix2Pix L1 / SSIM / PSNR (dB) | Lookup L1 / SSIM / PSNR | Mean image L1 / SSIM / PSNR | paired L1 d (Pix2Pix - lookup) [95% block bootstrap CI] |
|---|---|---|---|---|---|---|---|---|
| 1 | P57-16 | whole | 1018 | 53 | 0.1493 / 0.4102 / 12.96 | 0.1501 / 0.4489 / 13.60 | 0.2619 / 0.2370 / 10.06 | -0.0008 [-0.0069, +0.0050] |
| 2 | P41-16 | whole | 938 | 3 | 0.1239 / 0.4935 / 14.12 | 0.1352 / 0.5218 / 15.23 | 0.3007 / 0.2836 / 9.17 | -0.0112 [-0.0178, -0.0048] |
| 3 | P58-16 | whole | 1045 | 3 | 0.1380 / 0.4766 / 13.64 | 0.1237 / 0.5195 / 14.81 | 0.2475 / 0.2951 / 10.35 | +0.0144 [+0.0085, +0.0197] |
| 4 | P85-18 | excluding flagged | 956 | 4 | 0.1487 / 0.4249 / 12.68 | 0.1560 / 0.4432 / 13.03 | 0.2632 / 0.2594 / 10.01 | -0.0073 [-0.0143, +0.0005] |
| 5 | EX9-19 | whole | 1077 | 17 | 0.1541 / 0.4953 / 13.24 | 0.2084 / 0.4584 / 12.33 | 0.2930 / 0.3252 / 9.66 | -0.0543 [-0.0615, -0.0452] |
| **5-donor mean** | - | - | 5034 | - | **0.1428 / 0.4601 / 13.33** | **0.1547 / 0.4784 / 13.80** | **0.2733 / 0.2800 / 9.85** | **-0.0118 [-0.0347, +0.0055]** |

Pix2Pix has the lower L1 in folds 1, 2, 4, 5 and the higher L1 in fold 3. The donor-level mean paired difference is -0.0118 with a 95% interval (10,000 two-stage bootstrap resamples, donors then blocks, seed 12345) of [-0.0347, +0.0055], which includes zero. On SSIM and PSNR the lookup's 5-donor mean is higher than Pix2Pix's (0.4784 vs 0.4601; 13.80 vs 13.33 dB). Only the fold 5 whole-test best-validation comparison against the lookup was fixed as the confirmatory endpoint before scoring (`PROTOCOL_FOLD5.md`): mean per-slice L1 difference -0.0543 (95% block bootstrap interval [-0.0615, -0.0452]), Pix2Pix lower on 94.1% of the 1077 slices (48 blocks). Every other row, including the 5-donor mean, is post hoc. With the all-whole basis (fold 4 including its flagged records) the 5-donor mean L1 is 0.1449 for Pix2Pix and 0.1575 for the lookup. With five donors and one seed each these are observations, not detected differences.

### Epoch analysis

| fold | donor | best-val epoch | val L1 at best | val L1 at epoch 100 |
|---|---|---|---|---|
| 1 | P57-16 | 53 | 0.1283 | 0.1520 |
| 2 | P41-16 | 3 | 0.1441 | 0.1524 |
| 3 | P58-16 | 3 | 0.1371 | 0.1464 |
| 4 | P85-18 | 4 | 0.1255 | 0.1431 |
| 5 | EX9-19 | 17 | 0.1386 | 0.1418 |

The best-validation epoch is 53, 3, 3, 4, 17 for folds 1-5; folds 2, 3, 4 therefore use a checkpoint from epoch 3-4. Validation L1 at epoch 100 is higher than at the best epoch in every fold. For fold 5, where both checkpoints were scored on test, whole-test L1 is 0.1541 for the epoch-17 checkpoint and 0.1673 for the epoch-100 checkpoint (post hoc; the lookup is 0.2084). No checkpoint was chosen using test scores.

**ds003590.** Final-epoch (epoch 100) pooled test L1 over the 3 seeds is 0.0951, 0.0946, 0.0955; best-validation checkpoints (epochs 1, 52, 2) give 0.1211, 0.0868, 0.0892. Exploratory extension (seed 20261111, constant learning rate from epoch 100 to 1,000, discriminator and Adam restarted, so not an exact continuation; test scored only at the epochs shown): pooled L1 0.0951 at epoch 100, 0.0897 at epoch 200, 0.0966 at epoch 500, 0.0937 at epoch 1000; the lookup is 0.0755. The extension shows no consistent trend; Pix2Pix L1 is below the lookup on 0, 0, 0 of 92 slices at epochs 200, 500, 1,000.

**Ahead.** Final-epoch checkpoints: pooled test L1 fold A 0.2644, 0.2647, 0.2635 and fold B 0.1665, 0.1617, 0.1372 (seeds 20261115 / 16 / 17); best-validation checkpoints (epochs 1, 2, 1 in fold A; 36, 44, 44 in fold B): fold A 0.2555, 0.2976, 0.2683; fold B 0.1595, 0.1572, 0.1534.

### External datasets

| dataset | held-out unit | method | L1 | SSIM | PSNR (dB) | n slices | Pix2Pix L1 below lookup on |
|---|---|---|---|---|---|---|---|
| ds003590 | 2 held-out blocks of the one donor (within-donor) | Pix2Pix, final epoch, mean of 3 seeds | 0.0951 | 0.4277 | 16.23 | 92 | 0 / 0 / 0 slices (per seed) |
| ds003590 | same | Lookup | 0.0755 | 0.5665 | 18.40 | 92 | - |
| ds003590 | same | Mean image | 0.1637 | 0.4032 | 13.94 | 92 | - |
| Ahead fold A | donor 152017 (trained on 122017) | Pix2Pix, final epoch, mean of 3 seeds | 0.2642 | 0.1842 | 10.79 | 359 | 339 / 339 / 336 slices (per seed) |
| Ahead fold A | donor 152017 (trained on 122017) | Lookup | 0.3375 | 0.0872 | 8.46 | 359 | - |
| Ahead fold A | donor 152017 (trained on 122017) | Mean image | 0.3306 | 0.1747 | 8.57 | 359 | - |
| Ahead fold B | donor 122017 (trained on 152017) | Pix2Pix, final epoch, mean of 3 seeds | 0.1551 | 0.1573 | 14.58 | 384 | 138 / 169 / 370 slices (per seed) |
| Ahead fold B | donor 122017 (trained on 152017) | Lookup | 0.1635 | 0.0825 | 13.85 | 384 | - |
| Ahead fold B | donor 122017 (trained on 152017) | Mean image | 0.1879 | 0.2272 | 13.25 | 384 | - |

On ds003590 the lookup has lower L1 and higher SSIM and PSNR than every Pix2Pix checkpoint pooled over the two test blocks, and each final-epoch checkpoint has Pix2Pix L1 above the lookup's on all 92 slices; for the best-validation checkpoints the counts of slices below the lookup are 0, 2, 0 (seeds 20261111 / 12 / 13). This is within-donor and not generalizable. On Ahead, Pix2Pix L1 is below the lookup's in both folds on the final-epoch seed means; the seeds disagree in fold B (L1 0.1372 to 0.1665; slices below the lookup 138 to 370 of 384). SSIM is higher for the lookup than for Pix2Pix on ds003590 and lower than Pix2Pix's on Ahead (table).

**Cross-dataset generalization.** No train-on-one-dataset, test-on-another number is reported. A pair needs the same input modality, target stain, generator channels, effective resolution and mask; none of the three datasets pair up (`results/generalization_matrix.csv`, `results/README_eval.md`). The matrix therefore has numbers on the diagonal only; every other cell reads "not comparable" with its reason.

### Outlier findings (post hoc)

**Post hoc and exploratory.** The table is taken from `outlier_report.md` (rules R1-R7 defined there; assembled after all test scores existed, from stored per-slice scores and the post hoc diagnostics, with no new inference). The report reads gitignored `outputs/` files, so it reproduces locally only. Confidence is the author's confidence in the stated conclusion given the stored evidence, not a statistical quantity. Interpretive statements carry [VERIFY].

| id | unit (rules) | conclusion | confidence | dataset or pipeline cause |
|---|---|---|---|---|
| O1 | NextBrain fold 3, P58-16 (R1, R4) | Pix2Pix L1 above the lookup (+0.0144) because the lookup is unusually good on this donor (lookup L1 0.1237, the lowest of the five folds), not because Pix2Pix is unusually bad (Pix2Pix z -0.44). The excess is broad, not block-driven: 26 of 40 blocks are positive and removing the 10 largest positive blocks still leaves +0.0044. Cross-donor lookup L1 is close to the in-donor lookup L1 (gap -0.0040), i.e. a global LUT transfers well to this donor. Caveat: across blocks, d tracks the block's Pix2Pix L1 more than the lookup's (Spearman +0.67 vs -0.19), so within the fold the block-to-block variation is not lookup-driven. [VERIFY: shift magnitude does not line up with the direction of the Pix2Pix-lookup difference; five donors, post hoc] | high for "broad, not a few blocks"; medium for "lookup-driven" | dataset-leaning (lookup-favourable donor); pipeline co-factor unresolved (epoch-3 checkpoint) |
| O2 | NextBrain fold 5 lookup (R2, z +4.58) | The lookup, not Pix2Pix, is the outlier: lookup L1 0.2084 vs Pix2Pix 0.1541 (z +1.18). The donor has the largest MRI gray-level shift against the other four (W1 55.2; others 24.4-38.3) and the largest cross-donor minus in-donor lookup gap (+0.0435); an in-donor LUT gives 0.1649, comparable to the in-donor values of the other four donors (0.1054-0.1668; the in-donor variant fits the LUT on alternate blocks (sorted block IDs, i % 2) of the donor's own test slices and scores it on the other blocks, then swaps and averages, so it is optimistic). So a global gray-level LUT is miscalibrated for this donor's MRI intensities. The flagged block is not the cause (excluding it moves lookup L1 from 0.2084 to 0.2007). 47 of 48 blocks favour Pix2Pix. [VERIFY: how the in-donor lookup halves were drawn] | high | dataset (MRI intensity shift) |
| O3 | NextBrain fold 2 Pix2Pix (R2, z -3.49) | Pix2Pix L1 0.1239 is the lowest of the five folds, while the lookup (z -0.69) is not. The in-donor lookup is also low (0.1054; gap +0.0298), which points to an easier donor, but I cannot separate donor ease from the epoch-3 checkpoint. With four reference folds the z is fragile. | unresolved (medium that it is donor-related) | unresolved |
| O4 | NextBrain flagged blocks, e.g. fold 5 block EX9-19/48 (R6) | Block 48 is the only fold 5 block where Pix2Pix is worse than the lookup (d +0.047), and both arms fail on it (Pix2Pix 0.491, lookup 0.443, vs fold block means of about 0.1-0.2). It is one of the two blocks flagged from image sizes and visual QC (mismatched MRI/H&E canvases; a 1.60x stretch under the resize rule), not from scores; fold 4 block 28 behaves the same way in 1c. Both arms failing on the same block fits an input-pairing problem. Exact mechanism (misalignment or not) is UNVERIFIED. Other R6 hits (blocks of unflagged records) are in 1c and are not explained here. | medium that it is a pairing artefact; unresolved on mechanism | pipeline (pairing / resize geometry of the flagged blocks), on a dataset feature |
| O5 | ds003590, all checkpoints (R1, R4) | The lookup beats every Pix2Pix checkpoint on L1 (lookup 0.0755; Pix2Pix final 0.0946-0.0955) and on all 92 slices for the final checkpoints. More epochs did not change it: test L1 at epochs 200 / 500 / 1000 is 0.0897 / 0.0966 / 0.0937 (one seed). So the gap is not an epoch-count effect within the tested range. Why the lookup is so strong here (single donor, lookup fit on neighbouring blocks of the same donor, near-monotone T2w-Nissl mapping, or registration quality) is not separable from the stored scores. | high for "not fixed by longer training"; unresolved for cause | unresolved (dataset/design: single donor, lookup fit within donor; registration UNVERIFIED) |
| O6 | Ahead fold A vs fold B level (R7, lookup ratio 2.06) | All arms are much worse in fold A. The oracle diagnostic shows most of the fold A error is a global intensity offset: an affine map fitted on the test target lowers Pix2Pix L1 from 0.2644 to 0.1502 (fold B: 0.1665 to 0.1207) while per-slice Pearson r is 0.724. The donors' thionin and R2* intensity scales differ (R2* median ratio about 850, units UNVERIFIED). Whether that is a donor property or a consequence of the normalization design (target scale from the training donor, per-donor R2* scaling) cannot be separated. [VERIFY: interpretation of the oracle calibration result] | high that it is mainly calibration; unresolved dataset vs normalization | mixed: donor intensity difference (dataset) and normalization design (pipeline); split unresolved |
| O7 | Ahead fold B seeds (R3, R1 for seed 20261115) | Final-epoch L1 0.1372 to 0.1665 across seeds (19% spread); seed 20261115 is above the lookup, the other two below. Same data and split, so this is training variability across seeds; the mechanism (GAN instability, init) is not tested. | high that it is seed variability; mechanism unresolved | pipeline (seed variability) |
| O8 | Best-validation checkpoints (R5) | Best-validation selection picks very early epochs (NextBrain folds 2-4 at epoch 3-4; ds003590 seed 20261111 at epoch 1; Ahead fold A at epochs 1-2) and gives test L1 that differs from the final checkpoint by more than 0.01 in the runs listed in 1b. A noisy or small validation set is the likely driver (ds003590 validation is a single 47-slice block per protocol) but I did not test it. | medium | pipeline (checkpoint selection on noisy validation) |

## Limitations

The evidence base is small: NextBrain has 5 held-out donors with one seed each, Ahead has 2 donors, and ds003590 has one donor with two test blocks (92 slices), so every ds003590 result is within-donor; slices within a block are highly correlated, so the slice counts overstate the independent information and no significance claim is made (only the fold 5 comparison against the lookup was a pre-specified confirmatory endpoint; everything else is post hoc). The model is deterministic at inference: it returns a single output per input slice with no sampling and no uncertainty estimate, so it cannot represent the variability of staining, and the L1 term favours a conditional-mean prediction [VERIFY: interpretation]; seed-to-seed spread on Ahead fold B (L1 0.1372 to 0.1665 for final-epoch checkpoints) shows that a single run is not representative. There is no cross-scanner or cross-site harmonization: each dataset has its own scanner, contrast and stain, intensities are normalised within dataset (NextBrain 8-bit MRI as provided [VERIFY], ds003590 by a training-set percentile, Ahead per donor using the test donor's input statistics), models were trained and tested within a dataset, and absolute L1, SSIM and PSNR are not comparable across datasets; the registration accuracy between MRI and histology is UNVERIFIED for ds003590 and Ahead, and the sectioning axis of both is inferred. Ahead is resampled to 0.5 mm. The input-derived and target-derived masks differ by dataset, and the mean-image baseline is unmasked. The work is 2D, uses no tumor tissue, and is a retrospective multi-dataset evaluation, not a clinical validation.

## Sources of numbers

`results/eval_table.csv`, `results/epoch_table.csv`, `results/generalization_matrix.csv`, `results/README_eval.md`; `outputs/closeout/average_row_protocol_basis.json`; `outputs/nextbrain_fold5_he/score_best.json`; `outputs/closeout/diagnostics/table{2,3,4}*.csv`; `outputs/dataset3/diagnostics/diagnostics_fold{A,B}.json`; `outputs/dataset3/test_scores/fold{A,B}_baselines.json`; `outputs/nextbrain_fold{1..5}_he/train.log`; `outputs/nextbrain_analysis_addendum2.md`; `configs/nextbrain_fold5_he.json`; `splits/dataset{2,3}_split.json`; `outlier_report.md` (outlier table).
