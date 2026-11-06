# Dataset #2 candidate sheet: OpenNeuro ds003590 (DRAFT)

Status: DRAFT, awaiting the mentor ruling. No split, no lock (SPLIT_DATASET2.md and LOCK_DATASET2.txt are deliberately not written).
Framing: retrospective multi-dataset evaluation; pipeline validation only. Non-tumor, one donor.
Sources of the values below: `dataset_description.json`, `README`, `CHANGES`, the S3 XML listing (fetched 2026-11-05), and the first 8192 bytes of each .nii.gz (NIfTI-1 headers, parsed 2026-11-05). Anything not read from one of these is marked UNVERIFIED.

| field | value | source / flag |
|---|---|---|
| Name | Robust joint registration of multiple stains and MRI for multimodal 3D histology reconstruction: Application to the Allen human brain atlas | dataset_description.json |
| Source URL | https://openneuro.org/datasets/ds003590 | given |
| DOI | 10.18112/openneuro.ds003590.v1.0.2 | dataset_description.json (DatasetDOI) |
| Version | 1.0.2 (CHANGES 2021-08-03; DOI suffix) | read from files |
| License | `CC0` (verbatim, `"License": "CC0"`) | dataset_description.json. Permits publication of derived results in my reading (not legal advice); any additional Allen Institute terms UNVERIFIED |
| Citation requested | Casamitjana et al., arXiv:2104.14873 (2021) | HowToAcknowledge (a request, not a license condition) |
| Donors | 1 (sub-01); no participants.tsv (HTTP 404) | listing |
| Pathology | Non-tumor (no tumor claim anywhere in the files read) | UNVERIFIED beyond absence of a statement; donor age/sex/diagnosis not in the files read |
| Files / size | 14 files, 761,729,071 bytes | listing |
| Size excluding tmpn9k_ybjn | 535,925,731 bytes | listing |
| Size of the 5 volumes planned for download | 180,750,325 bytes (4 histology + T2w; sum of the five listing sizes) | listing |
| Histology | 4 registered volumes: `historecon/` nissl, pvalb; `historecon-revision-1/` nissl, ihc | listing, README |
| Histology header | 448 x 320 x 628 x 3, uint8, 0.25 mm isotropic, sform_code 2, qform_code 0, orientation from sform ILP | NIfTI header |
| Histology channel meaning | 3 channels, plausibly RGB | UNVERIFIED |
| MRI | `sub-01/ses-7T/anat/sub-01_ses-7T_T2w.nii.gz` | listing |
| MRI header | 316 x 220 x 538, 0.5 mm isotropic, float32, sform_code 1, qform_code 1, orientation ILP (0.6 to 1.4 deg tilt vs histology axes); descrip "FreeSurfer Jan 18 2017" | NIfTI header |
| MRI contrast, field strength, sequence | T2w by file name only; 7T by folder name (`ses-7T`) only; field strength and sequence UNVERIFIED | UNVERIFIED |
| Interval between modalities | N/A (ex vivo; not longitudinal) | by design |
| Section count | not in any file read; the voxel counts (448/320/628) are grid sizes, NOT physical sections | UNVERIFIED |
| Grid relation | Histology and MRI are on different grids and affines (0.25 vs 0.5 mm; different translations; sform codes 2 vs 1). Pairing requires resampling one onto the other. The histology world box lies inside the MRI world box on all three axes (computed from headers), which is consistent with, but does not prove, a shared frame | header; frame sharing and registration quality UNVERIFIED |
| README path mismatch | README names `derivatives/mni-coordinates/.../mni.coords.ijk.nii.gz`; the listing has `derivatives/mni-mapping/sub-01/mni.coords.ras.nii.gz` | listing vs README |
| mni.coords.ras header | 316 x 220 x 538 x 1 x 3 float32 on the MRI grid ("Deformation field from NiftyReg"); the README says it lies on the histology space, the header says MRI grid | NIfTI header |
| Temp key | `derivatives/mni-mapping/sub-01/tmpn9k_ybjn`, 225,803,340 bytes; first 64 bytes are gzip with embedded name `mni.coords.ijk.nii`, gzip mtime 2021-03-26 15:38 UTC. Probably the README's ijk file under a temp key; content beyond 64 bytes UNVERIFIED. Not downloaded | 64-byte range read |
| Access route | Anonymous HTTPS to the OpenNeuro S3 bucket (`https://s3.amazonaws.com/openneuro.org/ds003590/...`); no account, no request | listing and fetches worked 2026-11-05 |
| Lead time | 0 days | observed |
| Local copy | `~/practicum_data/ds003590/data/` (outside the repo and iCloud); only the 4 histology volumes and the T2w; mni-mapping and tmpn9k_ybjn skipped. Not committed. Downloaded 2026-11-05 (curl, 2 MB/s, one file at a time); all 5 byte counts equal the listing, `gzip -t` OK, full headers equal the 8 KB parse, decompressed length equals vox_offset + prod(dim) x bitpix/8 for each. SHA-256 per file in `~/practicum_data/ds003590/data_sha256.txt` (not in the repo) | this task |

## Autocorrelation

Source: `~/practicum_data/ds003590/autocorr_report.md` (outside the repo; generated 2026-11-06 by a read-only script, CPU). Volume: `historecon` nissl (not revision-1), 448 x 320 x 628 x 3 at 0.25 mm; grayscale = mean of the 3 channels; 72.6% of grayscale voxels are exactly zero (background). Mean Pearson r between slice k and k+lag over all available k, per axis (0, 1, 2 = array axes; affine codes I, L, P), lags 1, 2, 4, 8, 16, 32, 64 only. "Lag where r < T" is the first tested lag whose mean r is below T (no interpolation; mm = slices x 0.25).

All-pixel version (as specified; all 128 x 128 pixels, includes the zero background):

| axis | lag-1 r | lag where r < 0.5 | lag where r < 0.2 |
|---|---|---|---|
| 0 | 0.967 | not reached by lag 64 (> 64 slices, > 16 mm) | not reached by lag 64 |
| 1 | 0.959 | not reached by lag 64 (> 64 slices, > 16 mm) | not reached by lag 64 |
| 2 | 0.939 | not reached by lag 64 (> 64 slices, > 16 mm) | not reached by lag 64 |

Lowest all-pixel value at lag 64 is 0.551 (axis 1).

Foreground-only version (pixels non-zero in at least one of the two slices; sensitivity):

| axis | lag-1 r | lag where r < 0.5 | lag where r < 0.2 |
|---|---|---|---|
| 0 | 0.685 | 2 slices, 0.5 mm | 8 slices, 2 mm |
| 1 | 0.696 | 2 slices, 0.5 mm | 8 slices, 2 mm |
| 2 | 0.352 | 1 slice, 0.25 mm | 4 slices, 1 mm |

The two versions disagree widely, so neither alone fixes a buffer width.

Section axis: axis 2 (affine code P) has the lowest lag-1 r in both versions (all pixels 0.939; foreground 0.352 vs about 0.69 for axes 0 and 1), while axes 0 and 1 show isolated bad slice pairs (lag-1 minimum r 0.385 and 0.464 vs 0.724 for axis 2). Inference: axis 2 is the likely physical sectioning axis. **UNVERIFIED**: README, CHANGES and dataset_description.json do not state the sectioning axis or plane; the P code is derived from the affine.

Limits of this measurement: one subject; one stain volume (historecon nissl; revision-1 nissl and the other stains not analysed); pixelwise correlation on nearest-neighbour 128 x 128 subsamples (about 2.5 to 5 voxels apart in-plane), so it is sensitive to fine texture and registration jitter, not only to anatomical continuity; coarse 7-point lag grid (the first-lag-below-threshold reading can overstate the true crossing by up to the gap to the previous tested lag). T2w reference rows are in the report, not used here. No buffer width is chosen in this section.

## Limits

| limit | detail |
|---|---|
| Single donor | No leave-one-donor-out; results are within-donor only, not generalizable |
| Correlated slices | Adjacent slices are highly correlated; a random slice split would leak. Any split must be blocked with a buffer chosen in mm after an autocorrelation check (a 5-slice gap is only 1.25 mm at 0.25 mm) |
| Role | Pipeline validation only; no significance claims; not tumor data; not forecasting training data |
| Pairing | MRI-to-stain pairing needs resampling; two nissl versions (original, revision 1) differ by registration (from CHANGES; header-level effect UNVERIFIED) |
| Atlas labels | Never an input channel |
| Open questions for the mentor | Whether a non-tumor single-donor set qualifies as Dataset #2; section axis and count; MRI acquisition details |
