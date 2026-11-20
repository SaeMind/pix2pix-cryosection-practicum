# Reproducing the 2D evaluation tables and paper sections

Retrospective multi-dataset evaluation. Descriptive only; no significance claims, no clinical validation.
Checked at commit `705365dcb477aa44a00fb73387d32dadb36d6088` (see `repro_check.md` for the run and its result).

## Part A. Regenerate results/*.csv, results/README_eval.md, outlier_report.md, paper/2d_sections.md

These three scripts **re-aggregate stored per-slice scores; they run no training and no new inference** (the test set was scored once under
a sentinel; re-running inference would be a further test look). They read 53 tracked files (including the 3 scripts and the intermediate results they read back) plus the 48 gitignored files listed below.

### Environment (what was actually used; other versions UNVERIFIED)
- Python 3.11.16, macOS arm64, CPU. Package versions as in the tracked `outputs/closeout/pip_freeze.txt`; the scripts import only `numpy` (2.4.6) and,
  for reading generator channel counts from checkpoints, `torch` (2.4.0). No pandas.
- `torch.load(..., weights_only=False)` unpickles the checkpoints: only use checkpoints whose SHA-256 you have verified (step 2).

### Steps
1. Check out the commit (tracked files only: scripts, configs, splits, score JSONs, LOCK_HASHES.txt, ...):
```bash
git clone <this repository> repro && cd repro && git checkout 705365dcb477aa44a00fb73387d32dadb36d6088
```
2. Place the 48 gitignored input files (below) at the same relative paths, then verify them. They are NOT in the repository (checkpoints total about
   1.59 GB; the other 21 files about 0.77 MB). Run from the repo root; every line must print OK.
```bash
shasum -a 256 -c inputs.sha256      # inputs.sha256 = the block below saved to a file
```
3. Run, in this order (each reads the previous one's output), with isolated mode:
```bash
python -I eval_all.py                  # writes results/eval_table.csv, epoch_table.csv, generalization_matrix.csv, README_eval.md; prints "cross-checks 191/191 pass"
python -I outlier_report.py            # writes outlier_report.md (reads results/eval_table.csv, epoch_table.csv)
python -I paper/build_2d_sections.py   # writes paper/2d_sections.md (reads results/*, outlier_report.md)
```
4. Compare with the committed copies (no output and exit code 0 means byte-identical):
```bash
git diff --exit-code -- results/eval_table.csv results/epoch_table.csv results/generalization_matrix.csv results/README_eval.md outlier_report.md paper/2d_sections.md
```
Expected: the 6 files are byte-identical to HEAD (measured once, on one machine, Nov 19 2026; not tested on other platforms or numpy versions).

### Required gitignored inputs (path, SHA-256; `shasum -a 256 -c` format)
Where to get them: they were produced by this project's own training and scoring runs and are held only on the author's machine at the time of writing. They are not
distributed (UNVERIFIED whether any archive exists). The hashes of the 27 checkpoints are also recorded in the tracked `LOCK_HASHES.txt` / score files, and
`eval_all.py` re-checks each against its score file. The three `outputs/closeout/diagnostics/*.csv` hashes are not recorded in any tracked file.

```
874638137a4695a36427522199a7f1c810fe50413bd3f41457272d489b058053  outputs/closeout/diagnostics/table2_W1_MRI_shift.csv
0ed018ef5a35e3437b4d99536e4aaebd090ffd1210ed61c2f149592392b52899  outputs/closeout/diagnostics/table3_HE_Lab_shift.csv
fbd545b723aa6096f882585e1fa9d59b7cbd2c5e3861b4b3bb235ee3d1f81a80  outputs/closeout/diagnostics/table4_lookup_in_vs_cross.csv
0ec5a9468d191bd05203fb24954cc293f30f09c4b34a387d878910adcd35352a  outputs/nextbrain_fold1_he/ckpt_best.pt
6c54e335e4ccfe89f1e83b0174c79a08f8a04b7884bea62347e9d6799a74e1d2  outputs/nextbrain_fold1_he/results.json
b6e3fe80bec8404c2f53353d23a10cc0dd60ce212ebb3fd13b77e359ee510371  outputs/nextbrain_fold2_he/ckpt_best.pt
5f9337da075f2c44396dd4216c90907d4e236749938120408b750021f6b5a881  outputs/nextbrain_fold2_he/history.csv
2dc6ad5cc351f3de3cab9f114768d706f97c51f09b019ae6424ead268a1119f2  outputs/nextbrain_fold2_he/results.json
b699a7d88dbd65ad8f2307b69fb79219007312d1c1b6928a55e0ed2a440b3f24  outputs/nextbrain_fold2_he/train.log
fa9107b3e1fcb00866cb55232837f74006e49aff86eebf9262d89846aa3f49fa  outputs/nextbrain_fold3_he/ckpt_best.pt
c78d471f003ec231c3edb15a2441628f9120bf9b36926053fc506a031b962139  outputs/nextbrain_fold4_he/ckpt_best.pt
7e56d9174456cc640721ab57b474f96d224e4b44aaadf72e335596762aa4f2c8  outputs/nextbrain_fold4_he/history.csv
23abef5db6a7e51f9dc9ae986114b2848a3bdd240aaf14ad4eefdd53157a6105  outputs/nextbrain_fold4_he/results.json
e9e5e2780991b9761d84fa1f58527f8a54ffe0e9b0650280563f2613fe9ec9f9  outputs/nextbrain_fold4_he/train.log
9c2346a2ae79423e906a48cf7abb88dc1ef80cc5ce7c4f73b026f5d34da85e20  outputs/nextbrain_fold5_he/ckpt_best.pt
c7216e327e002e601369d7021676703c4b9c6b2661024674238aff5a8ba5dc85  outputs/nextbrain_fold5_he/ckpt_final_ep100.pt
c215ffe6b8f45a7dab20ddb428a6ead31a395206482a07c3fb1d1750c7fea000  outputs/nextbrain_fold5_he/history.csv
3975e63a44e8b77aaf275fe5b388f4871f7f7394c259dab4b0aac7052de236e1  outputs/nextbrain_fold5_he/train.log
50fe91b6178323a4719ca31b25c201f7ef40730eda37e2687b17f010061ce574  outputs/recompute_baselines/fold1_baseline_per_slice.json
b55bc4031d364555d4a257f2449f692b4c858ba9ec30c2a4faa66cb764806dbe  outputs/recompute_baselines/fold2_baseline_per_slice.json
9f98191b6544cbc878933845f888bc7b5dc29d7bff24207e1baaf765a6f145b4  outputs/recompute_baselines/fold4_baseline_per_slice.json
e3c8528b2a2a26bbed88cf5d9fb372298218e6abcaf56e41213ab7fc506cc035  runs/dataset2_seed20261111/ckpt_best.pt
8e0d4ca8eba359103782d82a58af8e755396845a53589e47c7a0aaa3fb540bca  runs/dataset2_seed20261111/ckpt_final.pt
4760e9450acca7d2e2a41f4008e5d267ee26423c3cb4d5c0366024402a84e378  runs/dataset2_seed20261111_ext/ckpt_ep1000.pt
db7db2b9a05dcd139f641b8292003e22c1a7c7f6b34272896a7badeb0b6507ab  runs/dataset2_seed20261111_ext/ckpt_ep200.pt
44a56f475c6aa986e4ca8baa97d68c45eb86627297c9b7e1155d083b847d9cc1  runs/dataset2_seed20261111_ext/ckpt_ep500.pt
f3fdc069c444fc30db766d8d16ddddaedc2b33f117a41d73bdff515c07b75c50  runs/dataset2_seed20261112/ckpt_best.pt
9fd0e89cc97a7e6ea130cf67acacace8ba8f7d1aabb3933bef615b5706c24c8e  runs/dataset2_seed20261112/ckpt_final.pt
352b69639467d66b6742696e998dde7941a49767c19b769d2b03450013cbb26d  runs/dataset2_seed20261113/ckpt_best.pt
b5a2a16a3c341561f2b63c91288d5ddd6665e2f2d33f3cf9e1d20d9a2bc275fe  runs/dataset2_seed20261113/ckpt_final.pt
c2c71b70ee1ac03cfea2293e544151c60909ef329cb8fdc941280b4da073be32  runs/dataset3_foldA_seed20261115/ckpt_best.pt
7cec764819d002fc49eeaece46b7f2a51122d8899370edf8a18948cbdb14d1b3  runs/dataset3_foldA_seed20261115/ckpt_final.pt
2952b3d01e27ad55bece65daf9ef048d5b40b5f75b1078370b9bce68849763b6  runs/dataset3_foldA_seed20261115/history.csv
90e70f7a93b37fed7e5c3e44ec86f9545cde7b70d57333e4ced3f811bfb8accc  runs/dataset3_foldA_seed20261116/ckpt_best.pt
4afa13a3c40057e177e2107f647a41ab24eb37528db9dd2eae457247d8de3b0b  runs/dataset3_foldA_seed20261116/ckpt_final.pt
1403c1670bf8cb8dd0505b4a9722b8be6561cdbf7460bcf960c9b40eb5301622  runs/dataset3_foldA_seed20261116/history.csv
65f4a455d5e3fc2db0b41db7da98d84c8eed77e9ee3c040fbedc621fe0810cbb  runs/dataset3_foldA_seed20261117/ckpt_best.pt
bc16e1bd790ba1c028395eedf75c64c643ea540468a6be54b9f291c3e038bf43  runs/dataset3_foldA_seed20261117/ckpt_final.pt
a0a586608fc290c64bd6530ad8445ff02e0a23b599dd0b92f678ddb559c1a5e4  runs/dataset3_foldA_seed20261117/history.csv
4a42a24c26961b9d12de3a44fa2ee2769b9c579b71945d56950bff94a6bb2d29  runs/dataset3_foldB_seed20261115/ckpt_best.pt
7e9f5c78c61a79f9ea6fcd72c361726ce24e7b0aa4513cc8c8629c16e99a5d4f  runs/dataset3_foldB_seed20261115/ckpt_final.pt
c5f3d9573ec590e5a4d10963a9c4cee9caef7c442b3fcadae80d52f28e99d814  runs/dataset3_foldB_seed20261115/history.csv
368b725043a61fd8cac2d9e8660fff2c10ccf442ab2b3987a554668357d0b793  runs/dataset3_foldB_seed20261116/ckpt_best.pt
07510059f1dddf565bf436b699dcbad49bb04e974f7f1e43dd860b1e00e4a3a0  runs/dataset3_foldB_seed20261116/ckpt_final.pt
ca09e4dc5385786f301623542cb5b3684d30e798b12346cf22cc723f7503b6c7  runs/dataset3_foldB_seed20261116/history.csv
692b0fbba94908500b2529ea66766583e30685bdb9858f619cf5820ea60d0062  runs/dataset3_foldB_seed20261117/ckpt_best.pt
55b0938a8248733b59d28e7e0f7647f502e983dac1dde4a52c1adb44316f0a60  runs/dataset3_foldB_seed20261117/ckpt_final.pt
1c7379de345754e3f9630471855f0f37658590137f2e8a283084bf94f95330eb  runs/dataset3_foldB_seed20261117/history.csv
```

## Part B. Synthetic smoke run (CPU, no data; unchanged from the previous REPRODUCE.md)

This covers only the synthetic checks that need no data. No NextBrain, DigiMouse or other real dataset is needed or used.

## Data

NextBrain data are not in this repository and cannot be obtained from it. Download them from the source
(DOI 10.5522/04/24243835) and follow the licence that applies to that record. Whether the CC BY-NC-ND 4.0 field
belongs to the dataset record or to the associated article is UNVERIFIED. Running anything beyond the synthetic
smoke checks below requires that data and is out of scope for this document.

## Steps (clean virtual environment, CPU only)

Requirements: Python 3.11, a shell, internet access for pip. Versions below are the ones CI uses
(`.github/workflows/ci.yml`); that they work together on your machine is UNVERIFIED until you run them.

```bash
git clone <this repository> && cd <repository directory>
python3.11 -m venv .venv-repro
source .venv-repro/bin/activate
export OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 CUDA_VISIBLE_DEVICES=""
python -m pip install "torch==2.4.0" --index-url https://download.pytorch.org/whl/cpu
python -m pip install "numpy==1.26.4" "Pillow==10.4.0" "pytest==8.3.3"
python -m pip install --no-deps -e .
```

Synthetic smoke run:

```bash
python -m mpbench.synthetic_smoke
```

Synthetic unit tests (the same allowlist as CI):

```bash
python -m pytest -q -p no:cacheprovider tests/test_schema.py tests/test_loader.py tests/test_leakage_audit.py tests/test_synthetic_smoke.py
```

Expected: the smoke script exits with status 0; the test command reports all collected tests passed (18 at the time
of writing, measured on one machine; your count is whatever pytest reports).

## Not covered

Training, evaluation and any result tables need the source data and are not part of this procedure. Results are TBD
and are not distributed with this repository.
