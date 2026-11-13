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

| donor | Nissl verified | MRI contrasts verified | pairs buildable now |
|---|---|---|---|
| 15-2017 (75 y, female) | yes | R1, R2*, proton density | 3 |
| 12-2017 (59 y, female) | yes | none | 0 |

With the files in hand only one donor has MRI-to-Nissl pairs, so a two-donor leave-one-donor-out check is **not** possible yet.

## Possible routes for 12-2017 (not downloaded, not inspected: UNVERIFIED)

- The MNI-coregistration record 10.21942/uva.16834186 lists `thionin-mni2009b`, `MRI-quantitative-R1-mni2009b`, `MRI-quantitative-R2star-mni2009b` and `MRI-proton-density-mni2009b` (file ids 31132462, 31132474, 31132471, 31132477; 58 to 62 MB each). The record description says the data are coregistered to MNI 2009b space at 500 um. These files are under 600 MiB, so the truncation seen so far should not apply, but they have not been fetched. Grid, orientation and registration quality are UNVERIFIED. The 15-2017 counterparts (record 10.21942/uva.14260088) would give both donors on a common 500 um grid; this too is UNVERIFIED.
- Waiting for Figshare or the authors to repair the three affected 12-2017 files (see `FIGSHARE_REPORT.md`; nothing has been sent).

## Caveats

- The "interpolated" stains fill the slices between acquired sections. The acquired-section indices are not stated in the Figshare descriptions (none exist for any file) or in the paper text read. For 12-2017 they might be inferable from the verified `stacked-microscopy-slices` volume (for example by finding empty slices); this is a hypothesis, not tested, and needs voxel reads. For 15-2017 the stacked file is not available, so the acquired indices cannot be derived from it.
- Blocked splits must respect this sampling (non-uniform 1:3 to 1:6 section intervals per the paper's Table 2, as recorded in DATASET3_SHEET.md); not yet designed.
- Identical shape, spacing, orientation and affine across modalities within a donor says the volumes share a grid; it does not say how accurate the MRI-to-microscopy registration is. Registration accuracy is UNVERIFIED.
- Header spacing is 0.15 x 0.15 x 0.2 mm for both donors; the Figshare text says "200 um". The stacking axis (third axis, P, 0.2 mm) matches the coronal sectioning stated in the paper.
- Donor 15-2017 and 12-2017 grids differ in shape (868x840x810 vs 933x874x860), as expected for different brains.
