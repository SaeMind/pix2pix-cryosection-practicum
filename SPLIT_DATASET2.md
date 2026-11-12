# Dataset #2 split (ds003590 sub-01, historecon nissl)

Declared 2026-11-11, before any Dataset #2 scoring. Framing: retrospective multi-dataset evaluation, pipeline validation only. One donor, non-tumor; results are within-donor and not generalizable.

## Autocorrelation (brain-mask voxels, axes 0-2, lags 1-64)
Source: `derivatives_historecon_sub-01_sub-01_res-0.25_nissl.nii.gz` (SHA-256 `a4331774…2515`, from `data_sha256.txt`). Script: `scripts/dataset2_autocorr_mask.py`; numbers: `splits/dataset2_autocorr_mask.json`. Mask = mean of the 3 channels > 0 (27.4% of voxels). Full-resolution slices (no subsampling), every lag 1 to 64, mean Pearson r over slice pairs. Two mask readings: **intersection** (both slices nonzero at the voxel; the literal "restricted to brain-mask voxels", used for the buffer) and **union** (nonzero in either; comparable to the earlier foreground sensitivity row).

| axis | n slices | lag 1 r (intersection / union) | first lag r<0.5 (intersection / union) | first lag r<0.2 (intersection / union) |
|---|---|---|---|---|
| 0 | 448 | 0.813 / 0.683 | 4 / 2 | 26 / 6 |
| 1 | 320 | 0.828 / 0.690 | 4 / 2 | 37 / 7 |
| 2 | 628 | 0.558 / 0.351 | 2 / 1 | 17 / 3 |

Lags are grid slices (0.25 mm each). Axis 2 has 109 all-zero slices inside its extent; pairs with fewer than 100 masked pixels are skipped (at least 217 pairs per lag remain).

**Sectioning axis: UNVERIFIED.** README, CHANGES and dataset_description.json do not state it. Axis 2 is inferred (lowest lag-1 r, and the empty slices only occur on this axis); the inference is not a confirmation.

## Rule
- Split axis: 2 (inferred sectioning axis, UNVERIFIED). Extent: slices 2 to 620 (first/last slice with any nonzero voxel; 619 grid slices, 510 non-empty).
- Buffer: 37 slices (9.25 mm) = the largest first-r<0.2 lag over all three axes (intersection mask). On axis 2 alone the requirement is 17; 37 is used so the buffer does not depend on the unverified axis. No shortfall.
- 7 equal contiguous blocks (56-57 slices), separated by 37 excluded slices. Block-to-split labels (4 train, 1 val, 2 test) assigned by `numpy.random.default_rng(20261111).permutation`. Seed fixed here, before any scoring. Script: `scripts/dataset2_make_split.py`; output: `splits/dataset2_split.json`.

## Result
| block | axis-2 slices | split |
|---|---|---|
| 1 | 2-58 | val |
| 2 | 96-152 | test |
| 3 | 190-246 | train |
| 4 | 284-340 | train |
| 5 | 378-434 | test |
| 6 | 472-527 | train |
| 7 | 565-620 | train |

| split | grid slices | non-empty slices |
|---|---|---|
| train | 226 | 201 |
| val | 57 | 47 |
| test | 114 | 92 |

Counts are grid slices, not physical sections (section count UNVERIFIED).

## Zero-overlap assertion
Passed in the script: no slice index appears in two splits, and the minimum index distance between slices of different splits is train-val 132, train-test 38, val-test 38 (each at least buffer + 1 = 38).

## Limits
- Test blocks 2 and 5 lie in the interior of the extent; the validation block is at one end, so val is not representative of the whole volume.
- The buffer is based on pixel correlation of nissl intensity, a proxy for anatomical continuity, not a proof of independence. Registration jitter and fine texture influence r.
- The MRI-to-stain pairing (resampling, shared frame) is UNVERIFIED (see `DATASET2_SHEET.md`).
- Thresholds (r<0.2) are judgment, not a statistical standard. No significance claims (n=1 donor).
