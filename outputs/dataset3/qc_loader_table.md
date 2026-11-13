# Dataset #3 loader QC: preprocessing rule table

Written by scripts/dataset3_qc_loader.py (training donor only; the test donor's thionin is never opened).

| item | rule |
|---|---|
| source files | `mni_<donor>/Ahead_brain_<donor>_{MRI-quantitative-R2star,thionin}-mni2009b.nii.gz`, 394 x 466 x 378, 0.5 mm, RAS, float32; SHA-256 checked against SHA256SUMS.txt |
| slice axis | voxel axis 1 (coronal; sectioning axis UNVERIFIED); slice = vol[:, k, :], 394 x 378 native |
| non-finite voxels | set to 0 (background); tissue mask = finite and > 0 |
| normalization (before resizing) | clip((x - low) / (high - low), 0, 1) inside the volume's own tissue mask, 0 outside; R2*: per donor, 1st / 99.5th percentile of the donor's own positive values; thionin: low 0, high = 99.5th percentile over the training donor's train slices |
| resize | longer side 394 -> 256 (factor 0.6497), other side round(378 x 0.6497) = 246, BILINEAR on float32 (PIL mode F), centred, zero padded to 256 x 256; same function for input, target and mask source |
| quantization | uint8 = round(255 x); 256 lookup levels |
| evaluation mask | thionin > 0 on the resized uint8 grid (derived from the resized target, as Dataset #2) |

| fold | train donor | test donor | listed train / val / test | usable train / val / test | 5-slice sample processed / failed | excluded (empty) | R2* low, high (train donor) | R2* low, high (test donor) | thionin high |
|---|---|---|---|---|---|---|---|---|---|
| A | 122017 | 152017 | 196 / 48 / 359 | 196 / 48 / 359 | 5 / 0 | 0 | 1.502, 204 | 0.003038, 0.09874 | 78.98 |
| B | 152017 | 122017 | 176 / 43 / 384 | 176 / 43 / 384 | 5 / 0 | 0 | 0.003016, 0.1007 | 1.48, 206.6 | 102.7 |
