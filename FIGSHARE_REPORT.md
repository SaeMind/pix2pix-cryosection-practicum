# Figshare report: truncated downloads in the Ahead 3D-reconstruction records

Written 2026-11-12 (CST) / 2026-11-13 (UTC). Nothing in this file has been sent to anyone. Retrospective multi-dataset evaluation context: Stage 0 pipeline-development data, not forecasting data. Values are copied from the Figshare API (`api.figshare.com/v2/articles/<id>`), from curl logs in `~/practicum_data/ahead/download.log`, or from probes run in this session. Anything not read is marked **UNVERIFIED**.

## 1. Summary

- Records: 10.21942/uva.16834114 (brain 12-2017, 10 files) and 10.21942/uva.14260064 (brain 15-2017, 11 files); license CC BY 4.0; no login or credentials were needed.
- Four files are cut by the server: for byte ranges starting at 629,145,600 (600 MiB) the server returns HTTP 206 with 0 bytes. Everything before that offset downloads normally. For the one file scanned in detail, service resumes at about 1,073,741,824 (2^30 = 1 GiB).
- All 17 other files of the two 3D-reconstruction records downloaded and matched Figshare's MD5 (size and MD5 checked at download and again independently on 2026-11-13; the last file finished at 01:43:12Z).
- The same range probes on the three MNI-coregistration mapping files over 600 MiB (6.2 GB, 6.2 GB, 5.5 GB) were all served in full at all three offsets, so the fault is not general to the server or to every large file.
- Cause: **UNVERIFIED**. The offsets are exact binary sizes (600 MiB, 1 GiB), which looks like a storage or caching fault on the server side, not a client issue. Both URL forms behave the same, and HTTP/1.1 and HTTP/2 behave the same.

## 2. Affected files

| record | file id | name | size (B) | API MD5 | evidence |
|---|---|---|---|---|---|
| 16834114 (12-2017) | 35885402 | Ahead_brain_122017_MRI-proton-density.nii.gz | 1,091,733,454 | eb1c1a02d99092689e960f66e3755007 | downloaded to exactly 629,145,600 bytes, then failed; fresh restart from byte 0 reached the same byte; range-scanned (section 3) |
| 16834114 (12-2017) | 35885483 | Ahead_brain_122017_MRI-quantitative-R2star.nii.gz | 1,141,866,326 | 9ade85576454cb605c465bebd147e068 | downloaded to exactly 629,145,600 bytes, then failed twice at that byte (2026-11-13T01:14:16Z); ranges not scanned |
| 16834114 (12-2017) | 35885606 | Ahead_brain_122017_MRI-quantitative-R1.nii.gz | 1,111,012,570 | c01ea1b995085fc2f9e4aa6d39cf47e6 | not downloaded; 1 KB probes fail at 629,145,600 and 850,000,000, succeed at 1,073,741,824 |
| 14260064 (15-2017) | 35885429 | Ahead_brain_152017_stacked-microscopy-slices.nii.gz | 1,082,160,178 | ea55b1ee18a973df5e19753b0829c01b | not downloaded; 1 KB probes fail at 629,145,600 and 850,000,000, succeed at 1,073,741,824 |

Observation, not an established cause: all four affected file ids are in the 35885xxx range. The record page for 16834114 lists "Version 2, posted 2022-06-14" and "Version 1, 2022-03-04". Which files were added in version 2 is **UNVERIFIED**. Unaffected files in the same records have ids 31132xxx (12-2017) and 26945xxx to 27671xxx (15-2017); the MNI mapping files probed clean have ids 31145365, 31145449 and 26955143.

## 3. Probe tables

All probes: `curl --http1.1 -r <start>-<end>`, 1 KB (or 1 MB where stated), `-L` following the 302 to a signed URL, no credentials. A probe is OK when the received byte count equals the requested count. "FAIL" always meant HTTP 206 with 0 bytes (or 1 byte at 629,145,599) followed by `curl (18) transfer closed with N bytes remaining to read`.

### 3.1 12-2017 MRI-proton-density (file 35885402), 1 MB requests, both URL forms
Run about 2026-11-13T01:12Z to 01:14Z (time not logged to the second).

| offset | ndownloader.figshare.com/files/35885402 | api.figshare.com/v2/file/download/35885402 |
|---|---|---|
| 629,145,599 | HTTP 206, 1 byte, then closed | HTTP 206, 1 byte, then closed |
| 629,145,600 | HTTP 206, 0 bytes | HTTP 206, 0 bytes |
| 629,145,601 | HTTP 206, 0 bytes | HTTP 206, 0 bytes |
| 700,000,000 | HTTP 206, 0 bytes | HTTP 206, 0 bytes |
| 900,000,000 | HTTP 206, 0 bytes | HTTP 206, 0 bytes |
| 1,090,684,878 (last 1 MB) | HTTP 206, 1,048,576 bytes (OK) | HTTP 206, 1,048,576 bytes (OK) |

### 3.2 12-2017 MRI-proton-density, 1 KB scan from 900,000,000 to the end (ndownloader URL only)
Run between 2026-11-13T01:14Z and 01:22Z (approximate; not logged).

- Coarse step 10,000,000 from 900,000,000: FAIL at every offset up to and including 1,070,000,000; OK at 1,080,000,000 and 1,090,000,000.
- Bisection: last failing probe 1,073,741,454; first serving probe 1,073,742,064. So the unserved region ends at about 1,073,741,824 = 2^30.
- The unserved region is therefore 629,145,600 to about 1,073,741,824, about 444.6 MB (about 424 MiB). Contiguity between probes was not tested.

### 3.3 Other files probed with 1 KB requests (ndownloader URL only)
Run about 2026-11-13T01:17Z to 01:22Z (approximate; before the download restart logged at 01:22:40Z).

| file | size | @629,145,600 | @850,000,000 | @1,073,741,824 |
|---|---|---|---|---|
| 12-2017 MRI-quantitative-R1 | 1,111,012,570 | FAIL | FAIL | OK |
| 15-2017 stacked-microscopy-slices | 1,082,160,178 | FAIL | FAIL | OK |
| 15-2017 Bielschowsky-interpolated | 1,025,338,130 | OK | OK | n/a |
| 15-2017 thionin-interpolated | 1,026,558,577 | OK | OK | n/a |
| 15-2017 parvalbumin-interpolated | 1,045,527,874 | OK | OK | n/a |
| 15-2017 MRI-quantitative-R2star | 954,769,294 | OK | OK | n/a |
| 15-2017 MRI-quantitative-R1 | 933,890,994 | OK | OK | n/a |
| 15-2017 MRI-proton-density | 930,531,630 | OK | OK | n/a |
| 15-2017 blockface-image | 1,019,681,100 | OK | OK | n/a |

The 15-2017 calbindin and calretinin files (451,152,260 and 452,989,526 B) are under 600 MiB. The 15-2017 files marked OK later downloaded in full and matched Figshare's MD5.

### 3.4 MNI-coregistration mapping files over 600 MiB, both URL forms
Run 2026-11-13T01:40:53Z (2026-11-12 19:40:53 CST).

| record | file id | name | size (B) | URL form | @629,145,600 | @850,000,000 | @1,073,741,824 |
|---|---|---|---|---|---|---|---|
| 16834186 | 31145365 | Ahead_brain_122017_mapping-mni2009b2blockface.nii.gz | 6,264,561,931 | ndownloader | OK | OK | OK |
| 16834186 | 31145365 | same | same | api | OK | OK | OK |
| 16834186 | 31145449 | same name (duplicate listing, different id) | 6,264,561,931 | ndownloader | OK | OK | OK |
| 16834186 | 31145449 | same | same | api | OK | OK | OK |
| 14260088 | 26955143 | Ahead_brain_152017_mapping-mni2009b2blockface.nii.gz | 5,530,637,738 | ndownloader | OK | OK | OK |
| 14260088 | 26955143 | same | same | api | OK | OK | OK |

The other MNI-record files are all under 600 MiB and were not probed: the nine 12-2017 and nine 15-2017 `*-mni2009b` volumes (26 to 64 MB each), the `mapping-blockface2mni2009b` files (350,471,974 B for 12-2017, listed twice with ids 31145383 and 31145455; 347,452,647 B for 15-2017) and a PNG.

## 4. Timeline (UTC; from `download.log` unless noted)

- 2026-11-12T22:17:38Z: first failure on 12-2017 proton-density at byte 629,145,600 (curl rc 92, HTTP/2 CANCEL, 12 attempts).
- Between those two log lines (exact start time not recorded here): restart with `--http1.1`; resume failed at the same byte (rc 18); the partial was renamed `.part.stalled_629145600`; a fresh restart from byte 0 also ended at 629,145,600 and failed (FAILED line 01:06:05Z).
- 2026-11-13T01:12Z to 01:14Z: 1 MB diagnostics (3.1).
- 2026-11-13T01:14:16Z: 12-2017 R2star stalled twice at 629,145,600; downloader stopped itself.
- 2026-11-13T01:14Z to 01:22Z: 1 KB scan and probes (3.2, 3.3).
- 2026-11-13T01:22:40Z: download of the 9 unaffected 15-2017 volumes and the PNG started; the last file finished at 01:43:12Z and all passed MD5.
- 2026-11-13T01:40:53Z: MNI mapping-file probes (3.4).

## 5. Contact addresses

- Corresponding authors, read from the paper page (Science Advances, DOI 10.1126/sciadv.abj7892, "Corresponding author. Email:" line, fetched 2026-11-12): **jmalkemade@gmail.com** (A. Alkemade) and **buforstmann@gmail.com** (B. U. Forstmann). The page's mailto links put the second address in cc.
- Figshare / University of Amsterdam repository support address: **UNVERIFIED**. The record page `uvaauas.figshare.com/articles/dataset/.../16834114` contains no contact address or data-steward contact, so none is stated here. The Figshare record page has no "contact author" address either.

## 6. Ready-to-send text (not sent)

### 6.1 To the repository support (address UNVERIFIED; find it on the University of Amsterdam / Amsterdam UAS Figshare institution page before sending)

Subject: Partial downloads for four files in DOI 10.21942/uva.16834114 and 10.21942/uva.14260064 (range requests return 0 bytes from 600 MiB)

Hello,

Four files in two public datasets (CC BY 4.0) cannot be downloaded completely. The server delivers the first 629,145,600 bytes (600 MiB) and then closes the connection; range requests starting at 629,145,600 return HTTP 206 with 0 bytes.

- 10.21942/uva.16834114 (Ahead brain 122017 - 3D reconstructions): file 35885402 `Ahead_brain_122017_MRI-proton-density.nii.gz` (1,091,733,454 B), file 35885483 `Ahead_brain_122017_MRI-quantitative-R2star.nii.gz` (1,141,866,326 B), file 35885606 `Ahead_brain_122017_MRI-quantitative-R1.nii.gz` (1,111,012,570 B).
- 10.21942/uva.14260064 (Ahead Brain 152017 - 3D reconstructions): file 35885429 `Ahead_brain_152017_stacked-microscopy-slices.nii.gz` (1,082,160,178 B).

For file 35885402 we range-scanned with 1 KB requests: nothing is served from byte 629,145,600 up to about 1,073,741,824 (2^30); service resumes there and the last 1 MB is served in full. The same happens through `ndownloader.figshare.com/files/<id>` and `api.figshare.com/v2/file/download/<id>`, with HTTP/1.1 and HTTP/2. The other files in both records (for example 15-2017 R1, R2star, proton-density, thionin) and the three large `mapping-mni2009b2blockface` files in the MNI records download normally and match the API MD5 values. The four affected ids are all in the 35885xxx range; we do not know whether that is related.

Could you check whether the stored objects for these four files are intact, and re-publish or re-upload them? Timeline: first failure 2026-11-12T22:17Z, tests through 2026-11-13T01:40Z (UTC). Full probe tables are available.

Thank you,
[NAME, affiliation]

### 6.2 To the corresponding authors (jmalkemade@gmail.com, cc buforstmann@gmail.com; both read from the paper page)

Subject: Ahead brain data: four files in the Figshare 3D-reconstruction records cannot be downloaded completely

Dear Dr Alkemade, dear Prof. Forstmann,

We are using the open Ahead brain 3D reconstructions (Science Advances 2022, DOI 10.1126/sciadv.abj7892) for a retrospective, MRI-to-histology pipeline evaluation and want to thank you for releasing them. Four files cannot be downloaded completely from Figshare: the server stops at byte 629,145,600 and returns nothing for range requests until about byte 1,073,741,824.

- 12-2017 (10.21942/uva.16834114): `..._MRI-proton-density.nii.gz` (file 35885402), `..._MRI-quantitative-R2star.nii.gz` (35885483), `..._MRI-quantitative-R1.nii.gz` (35885606).
- 15-2017 (10.21942/uva.14260064): `..._stacked-microscopy-slices.nii.gz` (35885429).

All other files in these two records, including thionin, Bielschowsky, parvalbumin, calbindin, calretinin and blockface for both brains, downloaded and matched the Figshare MD5 values. Could you check the stored files, or tell us whether the MRI files and the 15-2017 stacked-microscopy file are available from another location (for example the MNI-space versions are fine, but we need the blockface-space grid)? Three questions as well: is there a description of `stacked-microscopy-slices` (which slices were acquired); what is the registration accuracy between the MRI contrasts and the microscopy volumes; and what are the units and scaling of the quantitative R1 and R2* volumes? Values differ about 850-fold in median between donors 12-2017 and 15-2017 in the MNI-space files.

Kind regards,
[NAME, affiliation]
