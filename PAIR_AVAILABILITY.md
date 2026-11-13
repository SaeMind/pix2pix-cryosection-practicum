# Ahead brains: which Nissl / MRI pairs can be built now

Written 2026-11-12 19:45 CST (2026-11-13 01:45 UTC). Based on `~/practicum_data/ahead/download.log` and independent MD5 re-checks against the Figshare API values, plus header-only nibabel reads. No voxel data were read. Retrospective multi-dataset evaluation context: Stage 0 pipeline-development data; two donors, non-tumor, not longitudinal. No splits or loader have been started.

"Verified" = file size and MD5 both equal the Figshare API values (checked at download and again independently).

## Per donor

### Brain 15-2017 (record 10.21942/uva.14260064)
Grid of all 9 verified volumes: 868 x 840 x 810, spacing 0.15 x 0.15 x 0.2 mm, orientation LIP, float32; affines identical across the 9 volumes (max difference 0.0).

| role | file | status |
|---|---|---|
| Nissl (thionin) | thionin-interpolated | verified |
| MRI R1 | MRI-quantitative-R1 | verified |
| MRI R2* | MRI-quantitative-R2star | verified |
| MRI proton density | MRI-proton-density | verified |
| other stains | Bielschowsky, parvalbumin, calbindin, calretinin (interpolated) | verified |
| blockface photograph | blockface-image | verified |
| non-interpolated microscopy | stacked-microscopy-slices | **affected** (server returns 0 bytes from 629,145,600; not downloaded) |

Pairs that can be built now, on one shared grid: thionin to R1, thionin to R2*, thionin to proton density (3 pairs).

### Brain 12-2017 (record 10.21942/uva.16834114)
Grid of all 7 verified volumes: 933 x 874 x 860, spacing 0.15 x 0.15 x 0.2 mm, orientation LIP, float32; affines identical across the 7 volumes.

| role | file | status |
|---|---|---|
| Nissl (thionin) | thionin-interpolated | verified |
| MRI R1 | MRI-quantitative-R1 | **affected** (probe fails at 629,145,600 and 850,000,000; not downloaded) |
| MRI R2* | MRI-quantitative-R2star | **affected** (stalled twice at 629,145,600; partial kept) |
| MRI proton density | MRI-proton-density | **affected** (stalled at 629,145,600; unserved to about 2^30; partial kept) |
| other stains | Bielschowsky, parvalbumin, calbindin, calretinin (interpolated) | verified |
| blockface photograph | blockface-image | verified |
| non-interpolated microscopy | stacked-microscopy-slices | verified |

Pairs that can be built now in blockface space: **none**. All three MRI contrasts of this donor are among the affected files.

## Summary

| donor | Nissl verified | MRI contrasts verified (blockface space, 0.15 x 0.15 x 0.2 mm) | pairs there | MNI 0.5 mm (thionin + R1, R2*, PD verified) | pairs there |
|---|---|---|---|---|---|
| 15-2017 (75 y, female) | yes | R1, R2*, proton density | 3 | yes | 3 |
| 12-2017 (59 y, female) | yes | none | 0 | yes | 3 |

In blockface space only one donor has MRI-to-Nissl pairs, so a two-donor leave-one-donor-out check is not possible there. In MNI space both donors have 3 pairs each (see the next section).

## MNI-space route (fetched 2026-11-13 01:46 to 01:47 UTC, records 10.21942/uva.16834186 and 10.21942/uva.14260088)

All 8 files (thionin, R1, R2*, proton density for each donor; 56 to 63 MB each) downloaded and matched Figshare's size and MD5; SHA-256 values are in `download.log` and `SHA256SUMS.txt`, files in `~/practicum_data/ahead/mni_122017/` and `mni_152017/`. Headers only were read:

| donor | volumes | shape | spacing (mm) | orientation | dtype |
|---|---|---|---|---|---|
| 12-2017 | thionin, R1, R2*, proton density | 394 x 466 x 378 | 0.5 x 0.5 x 0.5 | RAS | float32 |
| 15-2017 | thionin, R1, R2*, proton density | 394 x 466 x 378 | 0.5 x 0.5 x 0.5 | RAS | float32 |

- Within each donor the 4 volumes share one affine (max difference 0.0). Across donors the shape and affine are identical (origin -98, -134, -72 mm), as expected for a common template space.
- Pairs buildable now in MNI 2009b space at 0.5 mm: **3 per donor (thionin with R1, R2*, proton density), 6 in total**, so a two-donor leave-one-donor-out check is possible on this route.
- Registration accuracy (microscopy to MRI, and each donor to the template) is **UNVERIFIED**. The MNI volumes are resampled versions (the record text says "coregistration of the data to MNI 2009 B space at 500 um"), so they are coarser than the 0.15 x 0.15 x 0.2 mm blockface-space volumes. Image content, orientation labels versus anatomy, and intensity ranges were not inspected.
- Waiting for Figshare or the authors to repair the three affected 12-2017 blockface-space MRI files remains an option (see `FIGSHARE_REPORT.md`; nothing has been sent).

## Caveats

- The "interpolated" stains fill the slices between acquired sections. The acquired-section indices are not stated in the Figshare descriptions (none exist for any file) or in the paper text read. For 12-2017 they might be inferable from the verified `stacked-microscopy-slices` volume (for example by finding empty slices); this is a hypothesis, not tested, and needs voxel reads. For 15-2017 the stacked file is not available, so the acquired indices cannot be derived from it.
- Blocked splits must respect this sampling (non-uniform 1:3 to 1:6 section intervals per the paper's Table 2, as recorded in DATASET3_SHEET.md); not yet designed.
- Identical shape, spacing, orientation and affine across modalities within a donor says the volumes share a grid; it does not say how accurate the MRI-to-microscopy registration is. Registration accuracy is UNVERIFIED.
- Header spacing is 0.15 x 0.15 x 0.2 mm for both donors; the Figshare text says "200 um". The stacking axis (third axis, P, 0.2 mm) matches the coronal sectioning stated in the paper.
- Donor 15-2017 and 12-2017 grids differ in shape (868x840x810 vs 933x874x860), as expected for different brains.
