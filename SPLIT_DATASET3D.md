# Split for the 3D models (Dataset #3, Ahead brains, R2* to thionin), declared 2026-11-13 before 3D training

Retrospective multi-dataset evaluation; two donors (12-2017, 15-2017), leave-one-donor-out; descriptive only. Written by `scripts/dataset3d_make_split.py` (seed 20261120) into `splits/dataset3d_split.json`; no volume was opened to make it (extents, test slices and normalization constants are copied from the locked 2D split `splits/dataset3_split.json`, whose SHA-256 is stored in the JSON). Split axis = coronal = voxel axis 1 of the raw MNI volumes (sectioning axis UNVERIFIED, as in 2D).

## Rule
Per training donor: **one contiguous training region**, **one validation block of 48 coronal slices** at an end of the donor's usable extent, and the **35-slice buffer** between them; the three tile the extent exactly. The end for the validation block is drawn with `numpy.random.default_rng(20261120)` (fold A first, then fold B). The test donor is used **whole**: the same test slices as the 2D models (15-2017: 359 slices, fold A; 12-2017: 384 slices, fold B). The 48-slice validation block (>= 40) is chosen so that a 48-slice patch fits in it. Training regions are not shortened (no shortfall): both are far above 64 slices.

| fold | train donor -> test donor | extent (slices) | validation block | buffer | training region | min train-to-validation index distance | test slices |
|---|---|---|---|---|---|---|---|
| A | 12-2017 -> 15-2017 | 42-425 (384) | 378-425 (48, at the back) | 343-377 (35) | 42-342 (**301**) | 36 | 359 |
| B | 15-2017 -> 12-2017 | 55-413 (359) | 366-413 (48, at the back) | 331-365 (35) | 55-330 (**276**) | 36 | 384 |

Assertions made by the script (all passed): train, validation and buffer slices are disjoint and tile the extent; minimum train-to-validation distance >= 36 (35 slices between); training region >= 64 and validation block >= 40; test donor differs from the training donor and the test slices equal the 2D split (359 / 384).

## Read-only extent check that preceded it (`scripts/dataset3d_extent_counts.py`, `outputs/dataset3/extent_counts_3d.json`)
Tissue mask for counts = R2* (finite and > 0) of the training donor only; no thionin volume was opened (the 15-2017 thionin is the fold A test target). "Positions" = patch positions with >= 50% tissue; half-overlap = stride half the patch edge.
| fold | validation block | region (slices) | 64x48x64 non-overlapping / half-overlap | 64x32x64 non-overlapping / half-overlap |
|---|---|---|---|---|
| A | 48 at the back (as used) | 42-342 (301) | 69 / 530 | 106 / 811 |
| A | 40 at the back (largest possible region) | 42-350 (309) | 69 / 530 | 106 / 847 |
| B | 48 at the back (as used) | 55-330 (276) | 60 / 506 | 95 / 790 |
| B | 40 at the back (largest possible region) | 55-338 (284) | 60 / 506 | 95 / 790 |
Putting the validation block at the front instead gives 64-71 / 489-537 and 101-108 / 762-834 (rows with the block at the front are in the JSON). The R2* alone has tissue-labelled voxels outside the 2D extent (R2* extent 42-465 for 12-2017 and 0-465 for 15-2017 at >= 100 px per slice), so the usable extent is the 2D one (thionin and R2*, both >= 100 px).

## Normalization
No new constant is fitted: R2* per donor and the thionin high value are copied from the 2D locked split (stored per fold in the JSON) and applied voxelwise at native resolution. They were fitted on the training donor's 2D train slices (R2*, thionin) and on the test donor's R2* only; they therefore include some slices that are in the 3D validation block or buffer of the training donor (percentile constants only; no test-donor target is involved).

## Limits
Validation block and training region are at fixed ends, not interleaved: the validation block (slices 378-425 / 366-413) covers one end of the brain and may not represent the training region. UNVERIFIED: sectioning axis, registration accuracy, R2* units. Not a clinical validation; no significance claim.
