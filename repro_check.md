# repro_check: clean-clone reproduction of the 2D tables

Date Nov 19 2026. Retrospective multi-dataset evaluation; descriptive only. Nothing committed. The repo working tree was not written to by the runs
(the only files written in the repo are this file and `REPRODUCE.md`, see "Files I wrote").

## 1. Result

**All 6 regenerated files are byte-identical to the committed copies** (compared with `cmp` against `git show HEAD:<path>`; files were rewritten by the scripts, mtime 19:55 on the day of the run).

| file | result | SHA-256 (first 16) |
|---|---|---|
| results/eval_table.csv | IDENTICAL | 19b75dfd3ce9b6fb |
| results/epoch_table.csv | IDENTICAL | 3812bfa37cd420c2 |
| results/generalization_matrix.csv | IDENTICAL | 65910d9f7bc5d92f |
| results/README_eval.md | IDENTICAL | 9a0dd0e6e52bc4aa |
| outlier_report.md | IDENTICAL | d7ada60b1988d543 |
| paper/2d_sections.md | IDENTICAL | 4fc8024f543c18a5 |

Script output: `eval_all.py`: "rows 82, epoch rows 27; cross-checks 191/191 pass" (includes the SHA-256 re-hash of every checkpoint against its score file). `outlier_report.py`: "flagged rows 19 R6 hits 20". `paper/build_2d_sections.py`: wrote 22849 chars. `git status` in the clone after the runs: clean.

Limits: one run on one machine (macOS arm64, CPU, Python 3.11.16, numpy 2.4.6, torch 2.4.0, scikit-image 0.26.0 as in the tracked `outputs/closeout/pip_freeze.txt`). I did not run it twice, on another OS, or with other library versions, so determinism across platforms is UNVERIFIED. The scripts re-aggregate stored scores; this check does not verify that the stored per-slice scores themselves are correct, nor re-run any inference.

## 2. Method

1. `git clone --no-hardlinks <repo> /tmp/repro_check`; HEAD = `705365dcb477aa44a00fb73387d32dadb36d6088` (branch nextbrain-fold3-oct30). The committed state, not the working tree: the original has 4 locally modified tracked files (README.md, out/r4m_audit/LOCK_HASHES.txt, outputs/queue.log, outputs/queue_state.json); none is read by the scripts (checked against the read log).
2. Ran each script with the original's `pix2pix_env/bin/python -I` (the interpreter is not part of the clone) under a Python audit hook that logs every file opened. On each `FileNotFoundError`, the missing file was symlinked from the original working tree and logged (path, size, SHA-256), then the script re-run (43 + 3 + 5 runs). Only files absent from HEAD were linked; no tracked file was replaced.
3. Order: eval_all.py, outlier_report.py, paper/build_2d_sections.py (each reads the previous one's output).
4. The audit log shows no file read outside the clone except the interpreter and its libraries, and no file written except the 6 outputs.

## 3. Gitignored inputs that were symlinked (48; path, size, SHA-256)

| path | bytes | SHA-256 | read by |
|---|---:|---|---|
| `outputs/closeout/diagnostics/table2_W1_MRI_shift.csv` | 633 | `874638137a4695a36427522199a7f1c810fe50413bd3f41457272d489b058053` | outlier_report,build_2d_sections |
| `outputs/closeout/diagnostics/table3_HE_Lab_shift.csv` | 483 | `0ed018ef5a35e3437b4d99536e4aaebd090ffd1210ed61c2f149592392b52899` | build_2d_sections |
| `outputs/closeout/diagnostics/table4_lookup_in_vs_cross.csv` | 870 | `fbd545b723aa6096f882585e1fa9d59b7cbd2c5e3861b4b3bb235ee3d1f81a80` | outlier_report,build_2d_sections |
| `outputs/nextbrain_fold1_he/ckpt_best.pt` | 54481230 | `0ec5a9468d191bd05203fb24954cc293f30f09c4b34a387d878910adcd35352a` | eval_all |
| `outputs/nextbrain_fold1_he/results.json` | 85498 | `6c54e335e4ccfe89f1e83b0174c79a08f8a04b7884bea62347e9d6799a74e1d2` | eval_all |
| `outputs/nextbrain_fold2_he/ckpt_best.pt` | 54481230 | `b6e3fe80bec8404c2f53353d23a10cc0dd60ce212ebb3fd13b77e359ee510371` | eval_all |
| `outputs/nextbrain_fold2_he/history.csv` | 5280 | `5f9337da075f2c44396dd4216c90907d4e236749938120408b750021f6b5a881` | eval_all,build_2d_sections |
| `outputs/nextbrain_fold2_he/results.json` | 78825 | `2dc6ad5cc351f3de3cab9f114768d706f97c51f09b019ae6424ead268a1119f2` | eval_all |
| `outputs/nextbrain_fold2_he/train.log` | 9351 | `b699a7d88dbd65ad8f2307b69fb79219007312d1c1b6928a55e0ed2a440b3f24` | build_2d_sections |
| `outputs/nextbrain_fold3_he/ckpt_best.pt` | 54481230 | `fa9107b3e1fcb00866cb55232837f74006e49aff86eebf9262d89846aa3f49fa` | eval_all |
| `outputs/nextbrain_fold4_he/ckpt_best.pt` | 54481230 | `c78d471f003ec231c3edb15a2441628f9120bf9b36926053fc506a031b962139` | eval_all |
| `outputs/nextbrain_fold4_he/history.csv` | 5280 | `7e56d9174456cc640721ab57b474f96d224e4b44aaadf72e335596762aa4f2c8` | eval_all,build_2d_sections |
| `outputs/nextbrain_fold4_he/results.json` | 83558 | `23abef5db6a7e51f9dc9ae986114b2848a3bdd240aaf14ad4eefdd53157a6105` | eval_all |
| `outputs/nextbrain_fold4_he/train.log` | 9351 | `e9e5e2780991b9761d84fa1f58527f8a54ffe0e9b0650280563f2613fe9ec9f9` | build_2d_sections |
| `outputs/nextbrain_fold5_he/ckpt_best.pt` | 54481230 | `9c2346a2ae79423e906a48cf7abb88dc1ef80cc5ce7c4f73b026f5d34da85e20` | eval_all |
| `outputs/nextbrain_fold5_he/ckpt_final_ep100.pt` | 171755048 | `c7216e327e002e601369d7021676703c4b9c6b2661024674238aff5a8ba5dc85` | eval_all |
| `outputs/nextbrain_fold5_he/history.csv` | 5280 | `c215ffe6b8f45a7dab20ddb428a6ead31a395206482a07c3fb1d1750c7fea000` | eval_all,build_2d_sections |
| `outputs/nextbrain_fold5_he/train.log` | 2684 | `3975e63a44e8b77aaf275fe5b388f4871f7f7394c259dab4b0aac7052de236e1` | build_2d_sections |
| `outputs/recompute_baselines/fold1_baseline_per_slice.json` | 153339 | `50fe91b6178323a4719ca31b25c201f7ef40730eda37e2687b17f010061ce574` | eval_all |
| `outputs/recompute_baselines/fold2_baseline_per_slice.json` | 141111 | `b55bc4031d364555d4a257f2449f692b4c858ba9ec30c2a4faa66cb764806dbe` | eval_all |
| `outputs/recompute_baselines/fold4_baseline_per_slice.json` | 149782 | `9f98191b6544cbc878933845f888bc7b5dc29d7bff24207e1baaf765a6f145b4` | eval_all |
| `runs/dataset2_seed20261111/ckpt_best.pt` | 54480605 | `e3c8528b2a2a26bbed88cf5d9fb372298218e6abcaf56e41213ab7fc506cc035` | eval_all |
| `runs/dataset2_seed20261111/ckpt_final.pt` | 54480757 | `8e0d4ca8eba359103782d82a58af8e755396845a53589e47c7a0aaa3fb540bca` | eval_all |
| `runs/dataset2_seed20261111_ext/ckpt_ep1000.pt` | 54481165 | `4760e9450acca7d2e2a41f4008e5d267ee26423c3cb4d5c0366024402a84e378` | eval_all |
| `runs/dataset2_seed20261111_ext/ckpt_ep200.pt` | 54481077 | `db7db2b9a05dcd139f641b8292003e22c1a7c7f6b34272896a7badeb0b6507ab` | eval_all |
| `runs/dataset2_seed20261111_ext/ckpt_ep500.pt` | 54481077 | `44a56f475c6aa986e4ca8baa97d68c45eb86627297c9b7e1155d083b847d9cc1` | eval_all |
| `runs/dataset2_seed20261112/ckpt_best.pt` | 54480605 | `f3fdc069c444fc30db766d8d16ddddaedc2b33f117a41d73bdff515c07b75c50` | eval_all |
| `runs/dataset2_seed20261112/ckpt_final.pt` | 54480757 | `9fd0e89cc97a7e6ea130cf67acacace8ba8f7d1aabb3933bef615b5706c24c8e` | eval_all |
| `runs/dataset2_seed20261113/ckpt_best.pt` | 54480605 | `352b69639467d66b6742696e998dde7941a49767c19b769d2b03450013cbb26d` | eval_all |
| `runs/dataset2_seed20261113/ckpt_final.pt` | 54480757 | `b5a2a16a3c341561f2b63c91288d5ddd6665e2f2d33f3cf9e1d20d9a2bc275fe` | eval_all |
| `runs/dataset3_foldA_seed20261115/ckpt_best.pt` | 54472204 | `c2c71b70ee1ac03cfea2293e544151c60909ef329cb8fdc941280b4da073be32` | eval_all |
| `runs/dataset3_foldA_seed20261115/ckpt_final.pt` | 54472290 | `7cec764819d002fc49eeaece46b7f2a51122d8899370edf8a18948cbdb14d1b3` | eval_all |
| `runs/dataset3_foldA_seed20261115/history.csv` | 6684 | `2952b3d01e27ad55bece65daf9ef048d5b40b5f75b1078370b9bce68849763b6` | eval_all |
| `runs/dataset3_foldA_seed20261116/ckpt_best.pt` | 54472204 | `90e70f7a93b37fed7e5c3e44ec86f9545cde7b70d57333e4ced3f811bfb8accc` | eval_all |
| `runs/dataset3_foldA_seed20261116/ckpt_final.pt` | 54472290 | `4afa13a3c40057e177e2107f647a41ab24eb37528db9dd2eae457247d8de3b0b` | eval_all |
| `runs/dataset3_foldA_seed20261116/history.csv` | 6684 | `1403c1670bf8cb8dd0505b4a9722b8be6561cdbf7460bcf960c9b40eb5301622` | eval_all |
| `runs/dataset3_foldA_seed20261117/ckpt_best.pt` | 54472204 | `65f4a455d5e3fc2db0b41db7da98d84c8eed77e9ee3c040fbedc621fe0810cbb` | eval_all |
| `runs/dataset3_foldA_seed20261117/ckpt_final.pt` | 54472290 | `bc16e1bd790ba1c028395eedf75c64c643ea540468a6be54b9f291c3e038bf43` | eval_all |
| `runs/dataset3_foldA_seed20261117/history.csv` | 6684 | `a0a586608fc290c64bd6530ad8445ff02e0a23b599dd0b92f678ddb559c1a5e4` | eval_all |
| `runs/dataset3_foldB_seed20261115/ckpt_best.pt` | 54472204 | `4a42a24c26961b9d12de3a44fa2ee2769b9c579b71945d56950bff94a6bb2d29` | eval_all |
| `runs/dataset3_foldB_seed20261115/ckpt_final.pt` | 54472290 | `7e9f5c78c61a79f9ea6fcd72c361726ce24e7b0aa4513cc8c8629c16e99a5d4f` | eval_all |
| `runs/dataset3_foldB_seed20261115/history.csv` | 6684 | `c5f3d9573ec590e5a4d10963a9c4cee9caef7c442b3fcadae80d52f28e99d814` | eval_all |
| `runs/dataset3_foldB_seed20261116/ckpt_best.pt` | 54472204 | `368b725043a61fd8cac2d9e8660fff2c10ccf442ab2b3987a554668357d0b793` | eval_all |
| `runs/dataset3_foldB_seed20261116/ckpt_final.pt` | 54472290 | `07510059f1dddf565bf436b699dcbad49bb04e974f7f1e43dd860b1e00e4a3a0` | eval_all |
| `runs/dataset3_foldB_seed20261116/history.csv` | 6684 | `ca09e4dc5385786f301623542cb5b3684d30e798b12346cf22cc723f7503b6c7` | eval_all |
| `runs/dataset3_foldB_seed20261117/ckpt_best.pt` | 54472204 | `692b0fbba94908500b2529ea66766583e30685bdb9858f619cf5820ea60d0062` | eval_all |
| `runs/dataset3_foldB_seed20261117/ckpt_final.pt` | 54472290 | `55b0938a8248733b59d28e7e0f7647f502e983dac1dde4a52c1adb44316f0a60` | eval_all |
| `runs/dataset3_foldB_seed20261117/history.csv` | 6684 | `1c7379de345754e3f9630471855f0f37658590137f2e8a283084bf94f95330eb` | eval_all |

Total: 27 checkpoints, 1,588.2 MB; 21 other files, 0.77 MB. Hashes computed on the original working-tree files at the time of the run. A `shasum -a 256 -c`-ready list is in `REPRODUCE.md`.

## 4. Files a reader needs that are not tracked, with a proposal (not done)

All 48 are matched by `.gitignore` (`outputs/`, `runs/` and related rules); none of them is tracked at HEAD. Nothing else untracked was needed: the 53 tracked files read are listed at the end.

| group | files | tracked hash? | proposal |
|---|---|---|---|
| A. Post hoc diagnostics, `outputs/closeout/diagnostics/table{2,3,4}_*.csv` (3 files, 0.6 to 0.9 kB) | read by outlier_report.py and build_2d_sections.py | **No tracked file lists their hashes** | **Hash, do not track.** `outputs/closeout/diagnostics/README.txt` says "do not commit", so respect that. Add their SHA-256 to a tracked manifest (e.g. `MANIFEST_SHA256.txt`) and describe them (what they are, that they come from `diagnose_lookup.py`, post hoc, no significance claims) in REPRODUCE.md. Caveat: the generator `diagnose_lookup.py` is in the same untracked directory, so the tables cannot be regenerated from a clone; say so explicitly. If you decide the "do not commit" note is out of date given that two tracked outputs (outlier_report.md, paper/2d_sections.md) depend on them, tracking these 3 tiny files would be the more reproducible choice; that is your call. |
| B. 27 checkpoints (`outputs/nextbrain_fold{1..5}_he/ckpt_*.pt`, `runs/dataset2_*`, `runs/dataset3_*`; 1.59 GB total, fold 5 final 172 MB) | eval_all.py (hash all 27; load 3 to read channel counts) | Yes: in `LOCK_HASHES.txt`, score JSONs or `MANIFEST_SHA256.txt`; eval_all.py re-checks them | **Hash (already done), do not track in git** (size). Describe in REPRODUCE.md where a reader can get them; there is currently no stated source (UNVERIFIED whether any archive exists). Optionally deposit them in a release or data archive and cite the DOI. |
| C. NextBrain per-fold logs: `outputs/nextbrain_fold{1,2,4}_he/results.json`, `outputs/nextbrain_fold{2,4,5}_he/history.csv`, `train.log` for folds 2, 4, 5, and `outputs/recompute_baselines/fold{1,2,4}_baseline_per_slice.json` (12 files, 5 kB to 153 kB) | eval_all.py, build_2d_sections.py | Yes: `MANIFEST_SHA256.txt`, `folds1-4_sha256.txt`, `recompute_sha256.txt` | **Track** (force-add; small). Folds 3 and 5 equivalents are already tracked under the same ignored directory, so this is an inconsistency rather than a policy. Hashes already exist. |
| D. Ahead run histories `runs/dataset3_fold{A,B}_seed{20261115,16,17}/history.csv` (6 files, 6.7 kB each) | eval_all.py | **No tracked file lists their hashes** | **Track** (tiny, force-add), or at minimum add the hashes to a tracked manifest. |

Not needed, so not proposed: raw archives (Blockface_Imaging.zip, Digimouse_Cryosection*, datasets/), the other `outputs/closeout/diagnostics/*` files (table1, table5, diagnose_lookup.py, README.txt), `pix2pix_env/`.

Other observations:
- `eval_all.py` calls `torch.load(..., weights_only=False)` on checkpoints, which unpickles arbitrary objects; safe only because the hashes are verified first. REPRODUCE.md says so.
- `eval_all.py` docstring says "project env has no pandas", consistent with the scripts importing only numpy (and torch for 3 checkpoint reads).
- Part of the old REPRODUCE.md (synthetic smoke run; tracked) is kept as Part B of the new one, unchanged apart from its heading.

## 5. Files I wrote

- `REPRODUCE.md` (tracked file, now modified and uncommitted; previous content preserved as Part B; `git diff REPRODUCE.md` shows it).
- `repro_check.md` (this file, untracked).
- Outside the repo: `/tmp/repro_check` (clone with 48 symlinks into the original) and helper scripts and logs in the session scratchpad. `/tmp/repro_check` can be deleted with no effect on the repo.

## 6. Tracked files the scripts read (53)

- `LOCK_HASHES.txt`
- `configs/nextbrain_fold1_he.json`
- `configs/nextbrain_fold2_he.json`
- `configs/nextbrain_fold3_he.json`
- `configs/nextbrain_fold4_he.json`
- `configs/nextbrain_fold5_he.json`
- `eval_all.py`
- `outlier_report.md`
- `outlier_report.py`
- `outputs/closeout/average_row_protocol_basis.json`
- `outputs/closeout/results_consolidated.csv`
- `outputs/dataset3/diagnostics/diagnostics_foldA.json`
- `outputs/dataset3/diagnostics/diagnostics_foldB.json`
- `outputs/dataset3/test_scores/SUMMARY.json`
- `outputs/dataset3/test_scores/foldA_baselines.json`
- `outputs/dataset3/test_scores/foldA_seed20261115_best.json`
- `outputs/dataset3/test_scores/foldA_seed20261115_final.json`
- `outputs/dataset3/test_scores/foldA_seed20261116_best.json`
- `outputs/dataset3/test_scores/foldA_seed20261116_final.json`
- `outputs/dataset3/test_scores/foldA_seed20261117_best.json`
- `outputs/dataset3/test_scores/foldA_seed20261117_final.json`
- `outputs/dataset3/test_scores/foldB_baselines.json`
- `outputs/dataset3/test_scores/foldB_seed20261115_best.json`
- `outputs/dataset3/test_scores/foldB_seed20261115_final.json`
- `outputs/dataset3/test_scores/foldB_seed20261116_best.json`
- `outputs/dataset3/test_scores/foldB_seed20261116_final.json`
- `outputs/dataset3/test_scores/foldB_seed20261117_best.json`
- `outputs/dataset3/test_scores/foldB_seed20261117_final.json`
- `outputs/nextbrain_analysis_addendum2.md`
- `outputs/nextbrain_fold1_he/history.csv`
- `outputs/nextbrain_fold1_he/train.log`
- `outputs/nextbrain_fold3_he/baseline_per_slice.json`
- `outputs/nextbrain_fold3_he/history.csv`
- `outputs/nextbrain_fold3_he/results.json`
- `outputs/nextbrain_fold3_he/train.log`
- `outputs/nextbrain_fold5_he/score_best.json`
- `outputs/nextbrain_fold5_he/score_final.json`
- `paired_diff_tables/long_all.csv`
- `paper/build_2d_sections.py`
- `qc/dataset2_test_scores/baselines_test.json`
- `qc/dataset2_test_scores/seed20261111_best.json`
- `qc/dataset2_test_scores/seed20261111_final.json`
- `qc/dataset2_test_scores/seed20261112_best.json`
- `qc/dataset2_test_scores/seed20261112_final.json`
- `qc/dataset2_test_scores/seed20261113_best.json`
- `qc/dataset2_test_scores/seed20261113_final.json`
- `qc/dataset2_test_scores_ext/seed20261111_ep1000.json`
- `qc/dataset2_test_scores_ext/seed20261111_ep200.json`
- `qc/dataset2_test_scores_ext/seed20261111_ep500.json`
- `results/epoch_table.csv`
- `results/eval_table.csv`
- `splits/dataset2_split.json`
- `splits/dataset3_split.json`
