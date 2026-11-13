# Dataset #3 split (Ahead brains 12-2017 and 15-2017, MNI 2009b 0.5 mm files)

Declared 2026-11-12, before any Dataset #3 model was trained or scored. Amended once the same day, before any training (see "Normalization amendment"); the first draft was never locked or committed. Framing: retrospective multi-dataset evaluation, pipeline validation only. Two non-demented donors, non-tumor, not longitudinal; results are descriptive and not generalizable.

Task: input R2* only (one channel), target thionin (Nissl; one channel). Atlas labels and the other MRI contrasts are not used. Data: `~/practicum_data/ahead/mni_122017/` and `mni_152017/` (records 10.21942/uva.16834186 and 10.21942/uva.14260088; size and MD5 verified). Script: `scripts/dataset3_make_split.py`; output: `splits/dataset3_split.json`.

## Alignment QC (read-only; `scripts/dataset3_qc.py`, outputs in `outputs/dataset3/`)
Tissue mask rule (both contrasts): finite and > 0 (exact zeros are background; every volume is about 75% exact zeros). Coronal = axis 1 of the RAS-oriented volumes (UNVERIFIED anatomically).

| donor | coronal slices with any mask | median Dice thionin mask vs R2* mask (all) | median within the thionin extent | slices with Dice < 0.7 within the extent |
|---|---|---|---|---|
| 12-2017 | 466 | 0.955 | 0.958 (387 slices) | 23 |
| 15-2017 | 466 | 0.936 | 0.946 (360 slices) | 17 |

Both medians are above the 0.7 stop threshold. Slices with Dice 0 are slices where the thionin mask is empty but the R2* mask is not (thionin covers 387 / 360 of the 466 coronal slices; R2* covers all). Per-slice Dice: `outputs/dataset3/dice_coronal_<donor>.csv`. Figures at 25 / 50 / 75% of the thionin extent: `outputs/dataset3/qc_<donor>_z<k>.png`. A high mask Dice says the tissue outlines agree; it does not measure registration accuracy inside the tissue, which stays UNVERIFIED.

## Buffer (autocorrelation of intensities inside the tissue mask; `scripts/dataset3_autocorr.py`)
Mean Pearson r over slice pairs, lags 1 to 64 slices (0.5 mm each), intersection mask, pairs with fewer than 100 masked pixels skipped. First lag with r < 0.2 (slices; mm = x 0.5):

| donor | contrast | axis 0 | axis 1 | axis 2 |
|---|---|---|---|---|
| 12-2017 | thionin | 35 | 27 | 25 |
| 12-2017 | R2* | 21 | 12 | 8 |
| 15-2017 | thionin | 24 | 29 | 26 |
| 15-2017 | R2* | 15 | 34 | 24 |

**Buffer = 35 slices (17.5 mm)** = the maximum over donors, contrasts and axes of the first lag with r < 0.2 (the Dataset #2 reading of "largest lag", since r keeps falling and the literal largest lag below 0.2 would be 64). It does not depend on which axis is the sectioning axis, which is UNVERIFIED. The 0.2 threshold is judgment, not a statistical standard.

## Section-sampling check (thionin; informational, no conclusion about acquired slices)
Residual r_k = mean |S_k - (S_{k-1} + S_{k+1})/2| inside the mask of the three slices, per axis; detrended with a 15-slice running median; autocorrelation lags 1 to 40. A clear pattern would need a peak above 0.3 with a harmonic above 0.2; none met it for either donor on any axis, so the acquired-section pattern is **UNVERIFIED**. One weaker oscillation appeared (12-2017, axis 1: peak 0.53 at lag 11 after a trough near lags 5 to 6), not reproduced in 15-2017; it is not interpreted here. The volumes are resampled twice (blockface to MNI), which would smear any section pattern.

## Rule
- Split axis: 1 (coronal; UNVERIFIED). Usable slice = thionin tissue mask >= 100 px and R2* tissue mask >= 100 px. Extent = first to last usable slice.
- Each training donor: 5 equal contiguous blocks over its extent, separated by 35 excluded slices. One block is validation, chosen by `numpy.random.default_rng(20261114).integers(0, 5)` (draw 1 for 12-2017, draw 2 for 15-2017); the other four are train. Both draws gave block index 4, the last block of the extent, so validation is at one end in both donors and is not representative of the whole volume.
- Test = every usable slice of the other donor (leave-one-donor-out).
- Normalization (stored in the split JSON): `x_norm = clip((x - low) / (high - low), 0, 1)` inside the tissue mask. R2* input: per donor, from that donor's own positive R2* values (low / high = 1st / 99.5th percentile); training donor on its train slices, test donor on all its usable slices (input statistics only, no thionin values). Thionin target: low = 0, high = 99.5th percentile of positive thionin in the training donor's train slices only, also used for the test donor.

## Result (coronal grid slices of the 0.5 mm volumes, not physical sections)
| fold | train donor | train slices (blocks) | val slices | test donor | test slices |
|---|---|---|---|---|---|
| A | 12-2017 | 196 (42-90, 126-174, 210-258, 294-342) | 48 (378-425) | 15-2017 | 359 (55-413) |
| B | 15-2017 | 176 (55-98, 134-177, 213-256, 292-335) | 43 (371-413) | 12-2017 | 384 (42-425) |

No empty slices fall inside either extent after the usable-slice rule.

## Assertions (passed in the script)
No slice index in both train and val; the minimum index distance between train and val is 36 in both folds (at least buffer + 1 = 36); the test donor differs from the training donor; every train, val and test slice is usable and, for train and val, lies inside the training donor's extent.

## Normalization amendment (made before any training or scoring)
- The first draft fitted the R2* constants on the training donor only, as first requested. Before any training, an input check showed this makes the test donor's input constant: median positive R2* is 35.1 in 12-2017 and 0.041 in 15-2017 (about 850 times apart; units not stated in the sources read, **UNVERIFIED**), so 100% of 15-2017 inputs fell below the 12-2017 1st percentile (fold A) and 99.94% of 12-2017 inputs exceeded the 15-2017 99.5th percentile (fold B). Those numbers are kept in the JSON as `pre_amendment_diagnostic`.
- Amended rule: R2* is normalized per donor from its own values (above). This uses the test donor's input distribution (not its thionin target), which is a deliberate departure from a strictly training-donor-only fit and is declared here.
- Not resolved by the amendment: the voxelwise correlation of thionin with R2* inside the mask has opposite sign (-0.157 in 12-2017, +0.279 in 15-2017); per-donor scaling cannot change that, and its cause (units, definition, donor differences) is **UNVERIFIED**. A model trained on one donor may therefore not transfer to the other; the results will be reported as observed.
- The split indices, buffer and blocks are identical to the first draft (checked).

## Limits
- The buffer is based on pixel correlation, a proxy for anatomical continuity, not proof of independence.
- Registration accuracy between R2* and thionin is UNVERIFIED; the MNI volumes are resampled versions of the 0.15 x 0.15 x 0.2 mm blockface-space volumes.
- Two donors: no intervals, no significance claims.
