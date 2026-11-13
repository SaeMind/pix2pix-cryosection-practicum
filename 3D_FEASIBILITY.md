# 3D feasibility (Dataset #3, Ahead MNI-space volumes)

Written 2026-11-13. Retrospective multi-dataset evaluation, descriptive; nothing here is a result. No training and no test scoring were done; the benchmark used random tensors and no data was read for it. The tissue counts below read the training-donor volumes only (12-2017 thionin and R2*, 15-2017 R2*); the 15-2017 thionin (the fold A test target) was not opened.

## 1. Machine
Apple M3, 17,179,869,184 bytes (16 GiB) unified memory, macOS 27.2.1, torch 2.4.0 (`pix2pix_env`), MPS built and available, 65 GB free disk (`df`, 85% used). Raw timings are from this machine only.

## 2. Are registered volumetric MRI-histology pairs available? (headers and metadata only)
| dataset | volumes | registered 3D MRI-histology pair? | evidence read | status |
|---|---|---|---|---|
| Ahead MNI space, donors 12-2017 and 15-2017 | thionin, R1, R2*, PD per donor; 394 x 466 x 378, 0.5 mm, RAS, float32 (loader asserts shape, zoom, axcodes) | **Yes, by the authors' co-registration to MNI 2009b at 0.5 mm; 3 MRI-to-thionin pairs per donor (6 total).** Same grid for MRI and histology. | headers, SHA-256 verified files, `PAIR_AVAILABILITY.md`, `DATASET3_SHEET.md` | pair existence verified; **registration accuracy UNVERIFIED**; sectioning axis UNVERIFIED; the 12-2017 blockface-space MRI files are truncated on Figshare |
| ds003590 (Allen, subject 01) | historecon nissl/pvalb/ihc 448 x 320 x 628 x 3, uint8, 0.25 mm, ILP; T2w 316 x 220 x 538, 0.5 mm, ILP | **Registered reconstruction exists (the dataset's purpose), but histology and T2w are on different grids and affines (0.25 vs 0.5 mm, different translations, sform codes 2 vs 1); a pair needs resampling.** Histology box lies inside the MRI box (from headers). | `headers_partial/headers.json`, `README`, `DATASET2_SHEET.md` | grids verified from headers; registration accuracy, field strength, sequence and section count UNVERIFIED; one subject (n=1); mni-mapping files not downloaded |
| NextBrain (Cases 1-5) | per-block histology stacks (e.g. Case 1 block 1: 689 x 896 x 17; 0.1 mm in-plane; 250 um or coarser slice spacing per the README), HE and LFB NIfTIs per block, whole-hemisphere MRI (`mri_rotated/mri.nii.gz`, key 450 x 362 x 226), label volumes, block-to-slab mapping | **Authors supply the MRI-to-histology registration (block stacks, `indices.nii.gz`, mapping files), but I read only the file names, the Case 1 README and the dimension keys.** | Case 1 README head, `mriDimensionsKey.json`, `histologyDimensionsKey.json`, file listing | per-block 3D MRI correspondence and registration accuracy **UNVERIFIED**; blocks are 17-18 slices thick and anisotropic; licence CC BY-NC-ND 4.0 |

## 3. Tissue voxels and non-overlapping patches (Ahead MNI, `outputs/dataset3/count3d_patches.json`)
Tissue mask = finite and > 0. Non-overlapping grid from voxel 0. "frac >= 0.5" = patch with at least half its voxels in the tissue mask.
| donor, contrast | tissue voxels | % of grid | 64^3 grid cells / >=50% tissue / >=1% / fully inside | 96^3 grid cells / >=50% / >=1% / fully inside |
|---|---|---|---|---|
| 12-2017 thionin (fold A training donor) | 17,027,850 | 24.5 | 210 / 61 / 126 / 10 | 48 / 16 / 42 / 0 |
| 12-2017 R2* | 16,165,185 | 23.3 | 210 / 58 / 123 / 0 | 48 / 15 / 42 / 0 |
| 15-2017 R2* (fold B training donor; thionin not opened) | 15,995,011 | 23.0 | 210 / 61 / 119 / 2 | 48 / 14 / 42 / 0 |

**The locked split limits the coronal extent of a patch.** Patches may only be drawn inside one train block (buffer enforced, validation and test refused). The train blocks of the locked split are 49 coronal slices long in fold A (12-2017: slices 42-90, 126-174, 210-258, 294-342) and 44 in fold B (15-2017: 55-98, 134-177, 213-256, 292-335), i.e. 24.5 mm and 22 mm at 0.5 mm. Cubic 64^3 and 96^3 patches therefore **do not fit**: non-overlapping 64^3 or 96^3 patches inside train blocks = 0 (fold A and B). With the coronal edge set to 48 (fold A only; 48 is a multiple of 16 for depth 4), non-overlapping 64x48x64 patches inside the train blocks of 12-2017: 120 grid cells, 45 with >= 50% tissue (thionin mask), 9 fully inside; 96x48x96: 48 / 17 / 0. Fold B has no run of 48 (44 slices): a coronal edge of 32 (depth 4) or 40 (depth 3) is the largest. Random overlapping sampling gives many more distinct patches than the non-overlapping counts, but they are strongly correlated.

## 4. Benchmark on MPS (random tensors, one generator-plus-discriminator step, batch 1)
Script `scripts/dataset3d_benchmark.py`, raw output `outputs/3d/benchmark.json`; generator depth 4, discriminator ndf 32 (2,773,921 parameters), 1 warm-up and 3 timed steps, each configuration in its own process; total wall time 54 s. All 10 configurations completed; **no out-of-memory and no timeout occurred**.
| patch | gen. base | status | peak driver-allocated (GB) | s/step (measured) | params G / D |
|---|---|---|---|---|---|
| 32^3 | 16 | ok | 0.15 | 0.103 | 1,049,857 / 2,773,921 |
| 48^3 | 16 | ok | 0.208 | 0.166 | 1,049,857 / 2,773,921 |
| 64^3 | 16 | ok | 1.213 | 0.311 | 1,049,857 / 2,773,921 |
| 96^3 | 16 | ok | 1.3 | 1.021 | 1,049,857 / 2,773,921 |
| 128^3 | 16 | ok | 2.499 | 2.357 | 1,049,857 / 2,773,921 |
| 32^3 | 32 | ok | 0.226 | 0.134 | 4,194,817 / 2,773,921 |
| 48^3 | 32 | ok | 1.208 | 0.224 | 4,194,817 / 2,773,921 |
| 64^3 | 32 | ok | 1.278 | 0.424 | 4,194,817 / 2,773,921 |
| 96^3 | 32 | ok | 1.392 | 1.432 | 4,194,817 / 2,773,921 |
| 128^3 | 32 | ok | 3.074 | 3.259 | 4,194,817 / 2,773,921 |

Caveats: (a) torch 2.4.0 has **no ConvTranspose3d on MPS** (RuntimeError), so the generator uses `up='resize'` (nearest x2 + 3x3x3 conv) instead of the pix2pix transposed convolution; it is an architecture change versus the 2D model and its parameter count differs (1,049,857 vs 1,543,585 at base 16, depth 4). (b) The memory column is `torch.mps.driver_allocated_memory()` sampled after the generator forward, the D backward and the G backward; it is not a true peak (the allocator grows lazily, hence the non-monotonic 48^3 vs 64^3 values) and should be read as a rough lower bound. (c) Step times exclude data loading, augmentation, validation and checkpointing; they are on random tensors only.

## 5. Estimated seconds per epoch (ESTIMATES, = N patches x measured or voxel-scaled seconds per step; no data pipeline)
| patch (voxels) | base | s/step | N = 100 | N = 500 | N = 1000 |
|---|---|---|---|---|---|
| 64x32x64 (131,072) (scaled from 64^3 by voxel count) | 16 | 0.155 | 16 s | 1.3 min | 2.6 min |
| 64x48x64 (196,608) (scaled from 64^3 by voxel count) | 16 | 0.233 | 23 s | 1.9 min | 3.9 min |
| 64^3 (262,144) (measured step) | 16 | 0.311 | 31 s | 2.6 min | 5.2 min |
| 96^3 (884,736) (measured step) | 16 | 1.021 | 102 s | 8.5 min | 17.0 min |
| 128^3 (2,097,152) (measured step) | 16 | 2.357 | 236 s | 19.6 min | 39.3 min |
| 64x32x64 (131,072) (scaled from 64^3 by voxel count) | 32 | 0.212 | 21 s | 1.8 min | 3.5 min |
| 64x48x64 (196,608) (scaled from 64^3 by voxel count) | 32 | 0.318 | 32 s | 2.6 min | 5.3 min |
| 64^3 (262,144) (measured step) | 32 | 0.424 | 42 s | 3.5 min | 7.1 min |
| 96^3 (884,736) (measured step) | 32 | 1.432 | 143 s | 11.9 min | 23.9 min |
| 128^3 (2,097,152) (measured step) | 32 | 3.259 | 326 s | 27.2 min | 54.3 min |

## 6. Largest configuration that fits, and decision
- **Memory:** every configuration tested fits; the largest, 128^3 with base 32, sampled 3.07 GB of 16 GiB (about 18%), so memory leaves headroom up to at least that size. Memory is not the binding constraint.
- **The locked split is:** the largest patch the split allows is 64 x 48 x 64 (fold A) and 64 x 32 x 64 (both folds; fold B with depth 4), base channels 16 or 32 (0.31 / 0.42 s per 64^3 step measured; about 0.23 / 0.32 s for 64x48x64 by voxel scaling, estimate).
- **Go / no-go (local vs cloud):** **GO for a local pilot on this machine** at 64x32x64 or 64x48x64, base 16 or 32, `up='resize'`, instance norm, batch 1: an epoch of 500 patches is an estimated 1-3 minutes, so a 100-epoch run of 500 patches/epoch is an estimated 2-5 hours per fold and seed. A cloud GPU is **not needed for compute or memory at these sizes**; it is only worth it for speed (several seeds in parallel) or for patch edges the locked split forbids (96^3 and 128^3 do not fit the train blocks). Open items before any 3D training: confirm the sectioning axis and registration accuracy (UNVERIFIED), decide the anisotropic patch shape, validate the resize generator against the transposed one on a CUDA machine, and write and hash the 3D trainer and scorer (none exist yet).
