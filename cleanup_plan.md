# cleanup_plan: dry run, nothing deleted or moved

Date 2026-11-19. Repo at `705365d`, branch `nextbrain-fold3-oct30` (working tree has 4 locally modified tracked files and untracked files; none touched). Retrospective multi-dataset evaluation; this plan makes no scientific claim. **No file was deleted, moved, renamed or modified by this task** except writing this file. Every action below is a proposal and needs your explicit OK.

## 1. Summary

**Total reclaimable if every proposed deletion is approved: 11.60 GB (10.80 GiB)**, in 19 rows. Sizes are apparent bytes (sum of file sizes), not disk blocks. Free space now: 35 GiB of 460 GiB (92% used), so the 20 GB free-space floor in `CLAUDE.md` is currently met; after the cleanup it would be about 46 GiB.

| class | units | total size of the class | proposed deletion |
|---|---:|---:|---:|
| regenerable | 7 | 0.5 MB | 0.5 MB |
| duplicate | 13 | 2.68 GB | 2.68 GB |
| superseded earlier stage | 5 | 9.15 GB | 8.92 GB |
| protected | 80 | 29.07 GB | 0 |
| **all** | 105 | 40.90 GB | **11.60 GB** |

A "unit" is an untracked or ignored path (a file, a directory, or a group of files such as the epoch checkpoints of one run). Git-tracked files (540 files, 41.9 MB) are protected and are not listed as units; tracked files are only counted in section 5.

What makes up the reclaimable total:

| item | size | why it is safe to propose |
|---|---:|---|
| `checkpoints/facades_pix2pix_full` intermediate epochs 5-195 (78 files) | 8.92 GB | 96% of the total. Upstream-facades demo run (Oct 1-2); no script, doc or lock names these files. Only `latest_net_*` is kept. Largest single item, **needs your yes** because the epochs cannot be regenerated except by retraining |
| 6 + 1 + 4 byte-for-weight duplicate checkpoint pairs | 2.68 GB total with the zips | `100_net_*` = `latest_net_*` or the reverse, all tensors `torch.equal` for G and D (11 of 11 pairs checked) |
| `results.zip`, `datasets/D2_ablation.zip` | 0.16 GB | every member identical (size + CRC32) to the unzipped files on disk |
| `__pycache__`, `.pytest_cache`, `.DS_Store`, `.Rhistory` | 0.5 MB | regenerable caches/metadata |

**Conditional, not in the total:** `_digimouse_extracted/` (0.35 GB) is a byte-identical copy of `Digimouse_Cryosection/` (222 of 222 members, size + CRC32), but `digimouse_pix2pix_pipeline_test.py` uses it as default `--extract-dir` and 3 protected run configs (`runs/{smoke,ct_gan,ct_l1only}/config.json`) name it, so by your rule it is protected. Listed so you can decide.

**Not proposed although large:** `datasets/D1_virtual_mouse_brain` (18.8 GB) and `datasets/D2_digimouse` (1.9 GB) (raw datasets), `.venv` (0.89 GB; `run_dataset2_seeds.sh` runs `.venv/bin/python`), `pix2pix_env` (0.80 GB), `runs/` (1.65 GB), `outputs/nextbrain_fold*_he` (1.3 GB, mostly checkpoints), `out/r4m/data` and `out/r4m/R*M` (referenced by the R*M scripts), `Digimouse_Cryosection` and its zip (raw, 0.7 GB), `MRI- histology correlation in brain slice 2025.pdf` (35 MB, unreferenced but not regenerable).

## 2. Proposed deletions (only these rows have a DELETE action)

| path | size | class | evidence |
|---|---:|---|---|
| .Rhistory | 0.0 kB | regenerable | DELETE (0 bytes) |
| .pytest_cache | 8.9 kB | regenerable | DELETE |
| checkpoints/R1 [100_net_G/D = copy of latest_net_*] | 228.8 MB | duplicate | DELETE (weights equal `latest_net_G/D` of the same run, torch.equal true for G and D; `test.py` default and `test_opt.txt` use `epoch: latest`) |
| checkpoints/R2 [100_net_G/D = copy of latest_net_*] | 228.8 MB | duplicate | DELETE (weights equal `latest_net_G/D` of the same run, torch.equal true for G and D; `test.py` default and `test_opt.txt` use `epoch: latest`) |
| checkpoints/R2b [100_net_G/D = copy of latest_net_*] | 228.8 MB | duplicate | DELETE (weights equal `latest_net_G/D` of the same run, torch.equal true for G and D; `test.py` default and `test_opt.txt` use `epoch: latest`) |
| checkpoints/R4 [100_net_G/D = copy of latest_net_*] | 228.8 MB | duplicate | DELETE (weights equal `latest_net_G/D` of the same run, torch.equal true for G and D; `test.py` default and `test_opt.txt` use `epoch: latest`) |
| checkpoints/R4b [100_net_G/D = copy of latest_net_*] | 228.8 MB | duplicate | DELETE (weights equal `latest_net_G/D` of the same run, torch.equal true for G and D; `test.py` default and `test_opt.txt` use `epoch: latest`) |
| checkpoints/R5 [100_net_G/D = copy of latest_net_*] | 228.8 MB | duplicate | DELETE (weights equal `latest_net_G/D` of the same run, torch.equal true for G and D; `test.py` default and `test_opt.txt` use `epoch: latest`) |
| checkpoints/facades_pix2pix_full [epochs 5-195, net_G/net_D] | 8.92 GB | superseded earlier stage | DELETE (not referenced by any script, doc or lock; intermediate epochs of the Oct 1-2 upstream-facades run; `latest_net_*` kept) |
| checkpoints/facades_pix2pix_full [200_net_G/D = copy of latest_net_*] | 228.8 MB | duplicate | DELETE (weights equal `latest_net_G/D`: torch.equal true for all tensors; file bytes differ) |
| datasets/D2_ablation.zip | 60.1 MB | duplicate | DELETE (all 433 members byte-identical to `datasets/D2_ablation/`: size + CRC32; the directory is the one the scripts read). Re-verify with SHA-256 first |
| out/r4m/checkpoints/R2M/latest_net_G.pth, latest_net_D.pth | 228.8 MB | duplicate | DELETE (weights equal `100_net_G/D`: torch.equal true for G and D). Doc `addendum4_pet_only.md` item 7 states both copies exist and would need a one-line update |
| out/r4m/checkpoints/R4M/latest_net_G.pth, latest_net_D.pth | 228.8 MB | duplicate | DELETE (weights equal `100_net_G/D`: torch.equal true for G and D). Doc `addendum4_pet_only.md` item 7 states both copies exist and would need a one-line update |
| out/r4m/checkpoints/R5M/latest_net_G.pth, latest_net_D.pth | 228.8 MB | duplicate | DELETE (weights equal `100_net_G/D`: torch.equal true for G and D). Doc `addendum4_pet_only.md` item 7 states both copies exist and would need a one-line update |
| out/r4m/checkpoints/R6M/latest_net_G.pth, latest_net_D.pth | 228.8 MB | duplicate | DELETE (weights equal `100_net_G/D`: torch.equal true for G and D). Doc `addendum4_pet_only.md` item 7 states both copies exist and would need a one-line update |
| results.zip | 99.9 MB | duplicate | DELETE (all {ev['results.zip']['members']} members byte-identical to files now under `results/`: size + CRC32; 0 differ, 0 missing). Re-verify with SHA-256 before deleting |
| `__pycache__` directories (10: __pycache__, data, models, mpbench, mpbench/adapters, mpbench3d, options, scripts, tests, util) | 0.3 MB | regenerable | DELETE (interpreter caches; recreated on the next run). References to the string `__pycache__` in scripts are generic, not dependencies |
| .DS_Store files (8 outside results/; plus 12 inside results/, see section 4) | 0.1 MB | regenerable | DELETE (Finder metadata) |
| .DS_Store files inside results/ (12; counted in the 1,196) | 0.1 MB | regenerable | DELETE (Finder metadata) |

Checks already done (read-only): `torch.load(weights_only=True)` of both files of each pair and `torch.equal` on every tensor (G and D, all 11 pairs: R1, R2, R2b, R4, R4b, R5, facades epoch 200, out/r4m R2M/R4M/R5M/R6M); zip members compared with the files on disk by size and CRC32. CRC32 is not a cryptographic hash, so before any real deletion of the two zips, compare SHA-256 of members vs files (not done here). The checkpoint files differ in bytes (different pickle) while the weights are equal, so `LOCK_HASHES.txt` does not list any of the deletion targets (grep of both lock files: no `checkpoints/`, `100_net` or `latest_net` entry).

## 3. Every untracked or ignored unit (path | size | tracked? | last modified | referenced by | class | action)

"tracked?" is *tracked files / all files* in the unit. "referenced by" is a grep result (section 6 explains the method and its limits); `none` means no script, doc or lock file in the grep corpus names it.

| path | size | tracked? | last modified | referenced by (grep) | class | recommended action |
|---|---:|---|---|---|---|---|
| checkpoints/facades_pix2pix_full [epochs 5-195, net_G/net_D] | 8.92 GB | 0/78 | 2026-10-02 | none | superseded earlier stage | DELETE (not referenced by any script, doc or lock; intermediate epochs of the Oct 1-2 upstream-facades run; `latest_net_*` kept) |
| out/r4m/checkpoints/R2M/latest_net_G.pth, latest_net_D.pth | 228.8 MB | 0/2 | 2026-10-16 | none by name (only `docs`: `out/r4m_audit/addendum4_pet_only.md` item 7 describes that both exist) | duplicate | DELETE (weights equal `100_net_G/D`: torch.equal true for G and D). Doc `addendum4_pet_only.md` item 7 states both copies exist and would need a one-line update |
| out/r4m/checkpoints/R4M/latest_net_G.pth, latest_net_D.pth | 228.8 MB | 0/2 | 2026-10-16 | none by name (only `docs`: `out/r4m_audit/addendum4_pet_only.md` item 7 describes that both exist) | duplicate | DELETE (weights equal `100_net_G/D`: torch.equal true for G and D). Doc `addendum4_pet_only.md` item 7 states both copies exist and would need a one-line update |
| out/r4m/checkpoints/R5M/latest_net_G.pth, latest_net_D.pth | 228.8 MB | 0/2 | 2026-10-16 | none by name (only `docs`: `out/r4m_audit/addendum4_pet_only.md` item 7 describes that both exist) | duplicate | DELETE (weights equal `100_net_G/D`: torch.equal true for G and D). Doc `addendum4_pet_only.md` item 7 states both copies exist and would need a one-line update |
| out/r4m/checkpoints/R6M/latest_net_G.pth, latest_net_D.pth | 228.8 MB | 0/2 | 2026-10-23 | none by name (only `docs`: `out/r4m_audit/addendum4_pet_only.md` item 7 describes that both exist) | duplicate | DELETE (weights equal `100_net_G/D`: torch.equal true for G and D). Doc `addendum4_pet_only.md` item 7 states both copies exist and would need a one-line update |
| checkpoints/R2 [100_net_G/D = copy of latest_net_*] | 228.8 MB | 0/2 | 2026-10-09 | none (file level) | duplicate | DELETE (weights equal `latest_net_G/D` of the same run, torch.equal true for G and D; `test.py` default and `test_opt.txt` use `epoch: latest`) |
| checkpoints/R2b [100_net_G/D = copy of latest_net_*] | 228.8 MB | 0/2 | 2026-10-09 | none (file level) | duplicate | DELETE (weights equal `latest_net_G/D` of the same run, torch.equal true for G and D; `test.py` default and `test_opt.txt` use `epoch: latest`) |
| checkpoints/R4 [100_net_G/D = copy of latest_net_*] | 228.8 MB | 0/2 | 2026-10-09 | `out/r4m/config.json`, `out/r4m/train_r4m.py`, `out/r4m/train_r4m_seed.py` (+4 more) | duplicate | DELETE (weights equal `latest_net_G/D` of the same run, torch.equal true for G and D; `test.py` default and `test_opt.txt` use `epoch: latest`) |
| checkpoints/R4b [100_net_G/D = copy of latest_net_*] | 228.8 MB | 0/2 | 2026-10-09 | none (file level) | duplicate | DELETE (weights equal `latest_net_G/D` of the same run, torch.equal true for G and D; `test.py` default and `test_opt.txt` use `epoch: latest`) |
| checkpoints/R5 [100_net_G/D = copy of latest_net_*] | 228.8 MB | 0/2 | 2026-10-09 | none (file level) | duplicate | DELETE (weights equal `latest_net_G/D` of the same run, torch.equal true for G and D; `test.py` default and `test_opt.txt` use `epoch: latest`) |
| checkpoints/facades_pix2pix_full [200_net_G/D = copy of latest_net_*] | 228.8 MB | 0/2 | 2026-10-02 | none | duplicate | DELETE (weights equal `latest_net_G/D`: torch.equal true for all tensors; file bytes differ) |
| checkpoints/R1 [100_net_G/D = copy of latest_net_*] | 228.8 MB | 0/2 | 2026-10-09 | `checks_nov19.md` | duplicate | DELETE (weights equal `latest_net_G/D` of the same run, torch.equal true for G and D; `test.py` default and `test_opt.txt` use `epoch: latest`) |
| results.zip | 99.9 MB | 0/1 | 2026-10-09 | none | duplicate | DELETE (all {ev['results.zip']['members']} members byte-identical to files now under `results/`: size + CRC32; 0 differ, 0 missing). Re-verify with SHA-256 before deleting |
| datasets/D2_ablation.zip | 60.1 MB | 0/1 | 2026-10-09 | none (also not in `datasets/manifests/*`) | duplicate | DELETE (all 433 members byte-identical to `datasets/D2_ablation/`: size + CRC32; the directory is the one the scripts read). Re-verify with SHA-256 first |
| `__pycache__` directories (10: __pycache__, data, models, mpbench, mpbench/adapters, mpbench3d, options, scripts, tests, util) | 0.3 MB | 0/29 | 2026-11-13 | generic string matches only | regenerable | DELETE (interpreter caches; recreated on the next run). References to the string `__pycache__` in scripts are generic, not dependencies |
| .DS_Store files inside results/ (12; counted in the 1,196) | 0.1 MB | 0/12 | 2026-10-09 | none | regenerable | DELETE (Finder metadata) |
| .DS_Store files (8 outside results/; plus 12 inside results/, see section 4) | 0.1 MB | 0/8 | 2026-11-19 | none | regenerable | DELETE (Finder metadata) |
| .pytest_cache | 8.9 kB | 0/5 | 2026-11-13 | none | regenerable | DELETE |
| .Rhistory | 0.0 kB | 0/1 | 2026-11-19 | none | regenerable | DELETE (0 bytes) |
| datasets/D1_virtual_mouse_brain | 18.77 GB | 0/8 | 2026-10-08 | `qc/check_histology_duplicates.py` | protected (protected path rule) | keep |
| datasets/D2_digimouse | 1.88 GB | 0/241 | 2026-10-15 | `out/r4m_audit/mask_validity.py`, `outputs/report_facts.md`, `outputs/write_report_facts_md.py` (+3 more) | protected (protected path rule) | keep |
| runs | 1.65 GB | 0/107 | 2026-11-13 | `checks_nov19.md`, `PROTOCOL_DATASET2_ADDENDUM2.md`, `score_fold.py` (+49 more); lock: `runs/dataset3_foldB_seed20261116/ckpt_final.pt`, `runs/dataset2_seed20261111_ext/ckpt_ep200.pt` | protected (protected path rule) | keep |
| .venv | 892.4 MB | 0/26808 | 2026-10-02 | `README.md`, `run_dataset2_seeds.sh`, `out/prostate_inventory/REPORT.md` (+8 more) | protected (referenced) | keep: `run_dataset2_seeds.sh` sets `PY=.venv/bin/python`; it is a different environment from `pix2pix_env` (19 vs 59 packages; torch 2.14.1 vs 2.4.0 per site-packages dist-info) |
| pix2pix_env | 799.2 MB | 0/30068 | 2026-10-08 | `train_nextbrain_ext.py`, `repro_check.md`, `score_ext.py` (+48 more) | protected (protected path rule) | keep |
| outputs/nextbrain_fold5_he | 399.0 MB | 2/20 | 2026-11-06 | `checks_nov19.md`, `score_fold.py`, `repro_check.md` (+27 more); lock: `outputs/nextbrain_fold5_he/score_final.json`, `outputs/nextbrain_fold5_he/ckpt_final_ep100.pt` | protected (protected path rule) | keep |
| Digimouse_Cryosection.zip | 350.0 MB | 0/1 | 2026-10-02 | `digimouse_pix2pix_pipeline_test.py`, `runs/smoke/config.json`, `runs/ct_gan/config.json` (+3 more) | protected (raw archive) | keep |
| _digimouse_extracted | 350.0 MB | 0/226 | 2026-11-05 | `digimouse_pix2pix_pipeline_test.py` (default `--extract-dir`), `runs/{smoke,ct_gan,ct_l1only}/config.json` (`extract_dir`) | protected (referenced); also duplicate | keep unless you decide otherwise: it is a byte-identical copy of `Digimouse_Cryosection/` and of the zip (222/222 members, size + CRC32), but a script default and 3 protected run configs name it. CONDITIONAL reclaim 0.35 GB if those references are first redirected (needs your decision; not counted in the total) |
| Digimouse_Cryosection | 349.9 MB | 0/222 | 2026-10-02 | `qc/compare_digimouse_bundle.py` | protected (protected path rule) | keep |
| checkpoints/facades_pix2pix_full [latest_net_*, loss_log, opts] | 228.9 MB | 0/5 | 2026-10-02 | none (dir not named by any script/doc) | superseded earlier stage | keep (the one checkpoint worth keeping from this run; delete too only if you drop the facades demo) |
| checkpoints/R5 [latest_net_*, loss_log, opts] | 228.8 MB | 0/5 | 2026-10-09 | dynamic: `run_queue.sh` creates `checkpoints/$1`; `test.py --name` loads `latest` | protected (dynamic reference) | keep |
| checkpoints/R2 [latest_net_*, loss_log, opts] | 228.8 MB | 0/5 | 2026-10-09 | dynamic: `run_queue.sh` creates `checkpoints/$1`; `test.py --name` loads `latest` | protected (dynamic reference) | keep |
| checkpoints/R2b [latest_net_*, loss_log, opts] | 228.8 MB | 0/5 | 2026-10-09 | dynamic: `run_queue.sh` creates `checkpoints/$1`; `test.py --name` loads `latest` | protected (dynamic reference) | keep |
| checkpoints/R4 [latest_net_*, loss_log, opts] | 228.8 MB | 0/5 | 2026-10-09 | `out/r4m/config.json`, `out/r4m/train_r4m.py`, `out/r4m/train_r4m_seed.py` (+4 more); dynamic: `run_queue.sh` creates `checkpoints/$1`; `test.py --name` loads `latest` | protected (dynamic reference) | keep |
| checkpoints/R4b [latest_net_*, loss_log, opts] | 228.8 MB | 0/5 | 2026-10-09 | dynamic: `run_queue.sh` creates `checkpoints/$1`; `test.py --name` loads `latest` | protected (dynamic reference) | keep |
| out/r4m/checkpoints/R2M/100_net_G.pth, 100_net_D.pth | 228.8 MB | 0/2 | 2026-10-16 | `out/r4m/infer_score.py`, `out/r4m/run_pet_queue.sh`, `out/r4m_audit/inference_noise_check.py` (path built from run name) | protected (referenced) | keep |
| out/r4m/checkpoints/R4M/100_net_G.pth, 100_net_D.pth | 228.8 MB | 0/2 | 2026-10-16 | `out/r4m/infer_score.py`, `out/r4m/run_pet_queue.sh`, `out/r4m_audit/inference_noise_check.py` (path built from run name) | protected (referenced) | keep |
| out/r4m/checkpoints/R5M/100_net_G.pth, 100_net_D.pth | 228.8 MB | 0/2 | 2026-10-16 | `out/r4m/infer_score.py`, `out/r4m/run_pet_queue.sh`, `out/r4m_audit/inference_noise_check.py` (path built from run name) | protected (referenced) | keep |
| out/r4m/checkpoints/R6M/100_net_G.pth, 100_net_D.pth | 228.8 MB | 0/2 | 2026-10-23 | `out/r4m/infer_score.py`, `out/r4m/run_pet_queue.sh`, `out/r4m_audit/inference_noise_check.py` (path built from run name) | protected (referenced) | keep |
| checkpoints/R1 [latest_net_*, loss_log, opts] | 228.8 MB | 0/5 | 2026-10-09 | `checks_nov19.md`; dynamic: `run_queue.sh` creates `checkpoints/$1`; `test.py --name` loads `latest` | protected (dynamic reference) | keep |
| outputs/nextbrain_fold3_he | 227.0 MB | 6/19 | 2026-10-30 | `checks_nov19.md`, `repro_check.md`, `paired_diff.md` (+32 more); lock: `outputs/nextbrain_fold3_he/history.csv`, `outputs/nextbrain_fold3_he/results.md` | protected (protected path rule) | keep |
| outputs/nextbrain_fold1_he | 226.8 MB | 2/19 | 2026-10-30 | `train_nextbrain_ext.py`, `checks_nov19.md`, `repro_check.md` (+13 more); lock: `outputs/nextbrain_fold1_he/results.json`, `outputs/nextbrain_fold1_he/ckpt_best.pt` | protected (protected path rule) | keep |
| outputs/nextbrain_fold4_he | 226.8 MB | 0/19 | 2026-10-31 | `checks_nov19.md`, `repro_check.md`, `folds1-4_sha256.txt` (+12 more); lock: `outputs/nextbrain_fold4_he/results.json`, `outputs/nextbrain_fold4_he/results.md` | protected (protected path rule) | keep |
| outputs/nextbrain_fold2_he | 226.8 MB | 0/19 | 2026-10-30 | `checks_nov19.md`, `repro_check.md`, `folds1-4_sha256.txt` (+9 more); lock: `outputs/nextbrain_fold2_he/ckpt_best.pt`, `outputs/nextbrain_fold2_he/results.md` | protected (protected path rule) | keep |
| out/r4m/data | 60.7 MB | 0/655 | 2026-10-23 | `out/mps_check/R4M_train_opt.txt`, `out/mps_check/run_mps.py`, `out/mps_check/ckpt/R4M_mps2/train_opt.txt` (+25 more) | protected (referenced) | keep (inputs of the R*M runs) |
| datasets/D2_ablation | 59.8 MB | 0/438 | 2026-10-11 | `run_queue.sh`, `qc/metrics.py`, `qc/prep_d2_ablation.py` | protected (referenced) | keep |
| out/r4m_audit | 59.1 MB | 43/1271 | 2026-10-31 | `checks_nov19.md`, `requirements.txt`, `BASIS_NOTE.md` (+42 more); lock: `out/r4m_audit/slide9_10_values.md`, `out/r4m_audit/slide9_10_update.py` | protected (protected path rule) | keep |
| results/facades_pix2pix_full | 58.3 MB | 0/641 | 2026-10-02 | `make_slide_assets.py`, `pix2pix_summary.py` | protected (referenced) | keep (read by `pix2pix_summary.py` and `make_slide_assets.py`) |
| MRI- histology correlation in brain slice 2025.pdf | 35.5 MB | 0/1 | 2026-10-16 | none (no script or doc names it) | protected (judgement: not regenerable) | keep. External literature PDF, gitignored (`*.pdf`), no copy in the repo; if it lives elsewhere you could move it out, but that is not a clean-up of regenerable data |
| datasets/facades | 31.2 MB | 0/606 | 2016-11-21 | `pix2pix.ipynb`, `test.py`, `train.py` (+7 more) | protected (referenced) | keep |
| out/r4m run outputs: R2M/R4M/R5M/R6M `pred/`, `panels.png`, `curves.png`, `*_train.log`, `*_score.log`, `run_all.log`, `ALLDONE`, … (26 units) | 25.3 MB | 0/202 | 2026-10-23 | `out/r4m/run_all.sh`, `out/r4m_audit/METRIC_LOCK.md`, `out/r4m_audit/inference_noise_check.py`, ... | protected (referenced / dynamic) | keep (`out/r4m/infer_score.py`, `run_all.sh`, `run_pet_queue*.sh`, `out/r4m_audit/*` build these paths from the run name; R5M/R6M have no literal-path mention, same scripts) |
| qc | 15.1 MB | 28/41 | 2026-11-12 | `checks_nov19.md`, `PROTOCOL_DATASET2_ADDENDUM2.md`, `requirements.txt` (+33 more); lock: `qc/dataset3_smoke_foldA.json`, `qc/dataset2_test_scores/seed20261112_best.json` | protected (protected path rule) | keep |
| paired_diff_tables | 10.6 MB | 15/15 | 2026-11-06 | `checks_nov19.md`, `BASIS_NOTE.md`, `repro_check.md` (+6 more) | protected (protected path rule) | keep |
| results/R4b | 7.2 MB | 0/93 | 2026-10-09 | `qc/metrics.py` (reads `results/<run>/test_latest/images`), `run_queue.sh` | protected (dynamic reference) | keep (regenerable only from `checkpoints/<run>` via `run_queue.sh`; see section 4) |
| results/R4 | 7.2 MB | 0/93 | 2026-10-09 | `qc/metrics.py` (reads `results/<run>/test_latest/images`), `run_queue.sh` | protected (dynamic reference) | keep (regenerable only from `checkpoints/<run>` via `run_queue.sh`; see section 4) |
| results/R5 | 7.1 MB | 0/91 | 2026-10-09 | `qc/metrics.py` (reads `results/<run>/test_latest/images`), `run_queue.sh` | protected (dynamic reference) | keep (regenerable only from `checkpoints/<run>` via `run_queue.sh`; see section 4) |
| results/R1 | 6.6 MB | 0/93 | 2026-10-09 | `qc/metrics.py` (reads `results/<run>/test_latest/images`), `run_queue.sh` | protected (dynamic reference) | keep (regenerable only from `checkpoints/<run>` via `run_queue.sh`; see section 4) |
| results/R2 | 6.6 MB | 0/93 | 2026-10-09 | `qc/metrics.py` (reads `results/<run>/test_latest/images`), `run_queue.sh` | protected (dynamic reference) | keep (regenerable only from `checkpoints/<run>` via `run_queue.sh`; see section 4) |
| results/R2b | 6.5 MB | 0/91 | 2026-10-09 | `qc/metrics.py` (reads `results/<run>/test_latest/images`), `run_queue.sh` | protected (dynamic reference) | keep (regenerable only from `checkpoints/<run>` via `run_queue.sh`; see section 4) |
| outputs/nextbrain_manifest.csv | 6.3 MB | 0/1 | 2026-10-29 | `outputs/nextbrain_integrity.md` | protected (referenced) | keep |
| deliverables | 5.3 MB | 0/10 | 2026-11-13 | `audit_2d.md` | protected (referenced) | keep (script output directory; regenerable by that script, but referenced, so protected) |
| outputs/dataset3 | 4.8 MB | 77/77 | 2026-11-13 | `checks_nov19.md`, `SPLIT_DATASET3.md`, `repro_check.md` (+26 more); lock: `outputs/dataset3/test_scores/foldA_seed20261115_best.json`, `outputs/dataset3/diagnostics/foldB_seed20261117_best.STARTED` | protected (protected path rule) | keep |
| outputs/closeout | 4.4 MB | 16/30 | 2026-11-19 | `checks_nov19.md`, `closeout_figure.py`, `BASIS_NOTE.md` (+17 more) | protected (protected path rule) | keep |
| splits | 4.4 MB | 5/9 | 2026-11-13 | `train_nextbrain_ext.py`, `SPLIT_DATASET2.md`, `PROTOCOL_DATASET3.md` (+79 more); lock: `splits/nextbrain_fold5.json`, `splits/nextbrain_fold3.json` | protected (protected path rule) | keep |
| slide_assets | 2.9 MB | 0/4 | 2026-10-02 | `make_slide_assets.py` | protected (referenced) | keep (script output directory; regenerable by that script, but referenced, so protected) |
| outputs/nextbrain_qc_flagged | 2.5 MB | 0/16 | 2026-10-29 | `audit_2d.md`, `outputs/nextbrain_analysis_addendum2.md` | protected (referenced) | keep |
| checkpoints/facades_pix2pix | 0.6 MB | 0/9 | 2026-09-24 | upstream docs/`train.py`/`test.py` mention `checkpoints/facades_pix2pix` as an example name only (generic) | superseded earlier stage | keep (0.6 MB: loss_log, opts, web/; Sep 24 sanity run; not worth deleting) |
| out/prostate_inventory | 0.5 MB | 0/26 | 2026-10-16 | none outside itself (and `.gitignore`) | superseded earlier stage | keep for now: Oct 16 prostate (D3) inventory; reclaim would be <1 MB, not worth a deletion |
| outputs/recompute_baselines | 0.4 MB | 0/3 | 2026-11-06 | `repro_check.md`, `eval_all.py`, `closeout_manifest.sh` (+11 more) | protected (referenced) | keep |
| mask_diagnosis | 0.4 MB | 0/15 | 2026-09-24 | `diagnose_mask_extraction.py` | protected (referenced) | keep (script output directory; regenerable by that script, but referenced, so protected) |
| roi_inspection | 0.3 MB | 0/17 | 2026-09-24 | `inspect_roimask.py` | protected (referenced) | keep (script output directory; regenerable by that script, but referenced, so protected) |
| datasets/D3_prostate | 0.3 MB | 0/3 | 2026-10-16 | `out/prostate_inventory/stage3_integrity.py`, `out/prostate_inventory/REPORT.md`, `out/prostate_inventory/stage3_probe.py` (+2 more) | protected (referenced) | keep |
| outputs/resolution_audit.png | 0.2 MB | 0/1 | 2026-10-29 | `outputs/report_facts.md`, `outputs/write_report_facts_md.py` | protected (referenced) | keep |
| outputs/val_curves_all_folds.png | 0.2 MB | 0/1 | 2026-11-01 | `AUDIT2.md` | protected (referenced) | keep |
| out/mps_check | 0.2 MB | 0/33 | 2026-10-16 | none outside itself (and `.gitignore`) | superseded earlier stage | keep for now: Oct 16 MPS check; reclaim would be <1 MB, not worth a deletion |
| logs | 0.2 MB | 0/14 | 2026-11-19 | `closeout_manifest.sh`, `run_queue.sh` | protected (referenced) | keep (script output directory; regenerable by that script, but referenced, so protected) |
| train_full.log | 0.1 MB | 0/1 | 2026-10-02 | `make_slide_assets.py`, `pix2pix_summary.py` | protected (referenced) | keep |
| track2_output | 68.9 kB | 0/1 | 2026-09-25 | `train_v1.py` | protected (referenced) | keep (script output directory; regenerable by that script, but referenced, so protected) |
| outputs/mpbench_review.diff | 29.1 kB | 0/1 | 2026-10-29 | none | protected (judgement: unreferenced hand artifact) | keep (29 kB) |
| repro_check.md | 16.1 kB | 0/1 | 2026-11-19 | `REPRODUCE.md` | protected (judgement: authored document, untracked) | keep |
| AUDIT2.md | 15.6 kB | 0/1 | 2026-11-01 | `audit_2d.md` | protected (referenced) | keep |
| out/r4m/checkpoints/R2M/loss_log.txt, train_opt.txt | 11.9 kB | 0/2 | 2026-10-16 | `out/r4m/infer_score.py` reads `loss_log.txt` | protected (referenced) | keep |
| out/r4m/checkpoints/R4M/loss_log.txt, train_opt.txt | 11.9 kB | 0/2 | 2026-10-16 | `out/r4m/infer_score.py` reads `loss_log.txt` | protected (referenced) | keep |
| out/r4m/checkpoints/R5M/loss_log.txt, train_opt.txt | 11.9 kB | 0/2 | 2026-10-16 | `out/r4m/infer_score.py` reads `loss_log.txt` | protected (referenced) | keep |
| out/r4m/checkpoints/R6M/loss_log.txt, train_opt.txt | 11.9 kB | 0/2 | 2026-10-23 | `out/r4m/infer_score.py` reads `loss_log.txt` | protected (referenced) | keep |
| outputs/build_report_facts.py | 9.5 kB | 0/1 | 2026-10-29 | `outputs/report_facts.md`, `outputs/write_report_facts_md.py` | protected (referenced) | keep |
| checks_nov19.md | 8.2 kB | 0/1 | 2026-11-19 | none | protected (judgement: authored document, untracked) | keep |
| HANDOFF_LOG.md | 6.0 kB | 0/1 | 2026-10-30 | `number_audit.md`, `paper/2d_sections.md`, `paper/build_2d_sections.py` | protected (referenced) | keep |
| configs | 5.5 kB | 7/7 | 2026-11-13 | `train_nextbrain_ext.py`, `PROTOCOL_DATASET3.md`, `checks_nov19.md` (+56 more); lock: `configs/nextbrain_fold4_he.json`, `configs/nextbrain_fold2_he.json` | protected (protected path rule) | keep |
| duplication_audit_v2 | 5.4 kB | 0/1 | 2026-09-25 | `audit_duplication_v2.py` | protected (referenced) | keep (script output directory; regenerable by that script, but referenced, so protected) |
| outputs/write_report_facts_md.py | 4.8 kB | 0/1 | 2026-10-29 | `outputs/report_facts.md` | protected (referenced) | keep |
| duplication_audit | 1.7 kB | 0/1 | 2026-09-24 | `audit_duplication.py` | protected (referenced) | keep (script output directory; regenerable by that script, but referenced, so protected) |
| Blockface_Imaging.zip | 0.6 kB | 0/1 | 2026-10-16 | `repro_check.md` | protected (raw archive) | keep |
| Blockface_Imaging | 0.3 kB | 0/2 | 2026-10-16 | none | protected (protected path rule) | keep |
| scoring_final.log | 0.2 kB | 0/1 | 2026-11-06 | none | regenerable | keep (0 bytes; no space at stake; the names suggest scoring evidence, so not proposed for deletion) |
| scoring_bestval.log | 0.2 kB | 0/1 | 2026-11-06 | none | regenerable | keep (0 bytes; no space at stake; the names suggest scoring evidence, so not proposed for deletion) |
| .scored_ext_1000 | 0.1 kB | 0/1 | 2026-11-12 | `scripts/dataset2_closeout.py`, `scripts/dataset2_score_test.py` (`.scored_{seed}_{kind}`, `.scored_ext_*`) | protected (referenced: once-only scoring sentinel) | keep |
| .scored_ext_200 | 0.1 kB | 0/1 | 2026-11-12 | `scripts/dataset2_closeout.py`, `scripts/dataset2_score_test.py` (`.scored_{seed}_{kind}`, `.scored_ext_*`) | protected (referenced: once-only scoring sentinel) | keep |
| .scored_ext_500 | 0.1 kB | 0/1 | 2026-11-12 | `scripts/dataset2_closeout.py`, `scripts/dataset2_score_test.py` (`.scored_{seed}_{kind}`, `.scored_ext_*`) | protected (referenced: once-only scoring sentinel) | keep |
| .scored_20261111_final | 0.1 kB | 0/1 | 2026-11-11 | `scripts/dataset2_closeout.py`, `scripts/dataset2_score_test.py` (`.scored_{seed}_{kind}`, `.scored_ext_*`) | protected (referenced: once-only scoring sentinel) | keep |
| .scored_20261112_final | 0.1 kB | 0/1 | 2026-11-11 | `scripts/dataset2_closeout.py`, `scripts/dataset2_score_test.py` (`.scored_{seed}_{kind}`, `.scored_ext_*`) | protected (referenced: once-only scoring sentinel) | keep |
| .scored_20261113_final | 0.1 kB | 0/1 | 2026-11-11 | `scripts/dataset2_closeout.py`, `scripts/dataset2_score_test.py` (`.scored_{seed}_{kind}`, `.scored_ext_*`) | protected (referenced: once-only scoring sentinel) | keep |
| .scored_20261111_best | 0.1 kB | 0/1 | 2026-11-11 | `scripts/dataset2_closeout.py`, `scripts/dataset2_score_test.py` (`.scored_{seed}_{kind}`, `.scored_ext_*`) | protected (referenced: once-only scoring sentinel) | keep |
| .scored_20261112_best | 0.1 kB | 0/1 | 2026-11-11 | `scripts/dataset2_closeout.py`, `scripts/dataset2_score_test.py` (`.scored_{seed}_{kind}`, `.scored_ext_*`) | protected (referenced: once-only scoring sentinel) | keep |
| .scored_20261113_best | 0.1 kB | 0/1 | 2026-11-11 | `scripts/dataset2_closeout.py`, `scripts/dataset2_score_test.py` (`.scored_{seed}_{kind}`, `.scored_ext_*`) | protected (referenced: once-only scoring sentinel) | keep |
| .scored_baselines | 0.1 kB | 0/1 | 2026-11-11 | `scripts/dataset2_closeout.py`, `scripts/dataset2_score_test.py` (`.scored_{seed}_{kind}`, `.scored_ext_*`) | protected (referenced: once-only scoring sentinel) | keep |

## 4. The 1,196 untracked `results/` files and the runs they belong to

`git ls-files -o results` lists 1,196 files: **1,188 are ignored** (`*.png` and `.DS_Store` rules in `.gitignore`) and **8 are untracked, not ignored** (`index.html`). The 4 tracked files in `results/` (`eval_table.csv`, `epoch_table.csv`, `generalization_matrix.csv`, `README_eval.md`) are not part of the 1,196 and are protected.

| run directory | belongs to | PNG | index.html | .DS_Store | size | last modified | in `results.zip`? | status |
|---|---|---:|---:|---:|---:|---|---|---|
| `results/R1` | CT+PET ablation, R1: CT only, 1 input channel (`run_queue.sh`: `run R1 ct 1`) | 90 | 1 | 2 | 6.6 MB | 2026-10-09 | yes | protected (dynamic reference) |
| `results/R2` | CT+PET ablation, R2: CT, 3 input channels (`ct 3`) | 90 | 1 | 2 | 6.6 MB | 2026-10-09 | yes | protected (dynamic reference) |
| `results/R2b` | replicate of R2 (`ct 3`) | 90 | 1 | 0 | 6.5 MB | 2026-10-09 | yes | protected (dynamic reference) |
| `results/R4` | CT+PET ablation, R4: PET/CT (`petct 3`) | 90 | 1 | 2 | 7.2 MB | 2026-10-09 | yes | protected (dynamic reference) |
| `results/R4b` | replicate of R4 (`petct 3`) | 90 | 1 | 2 | 7.2 MB | 2026-10-09 | yes | protected (dynamic reference) |
| `results/R5` | CT+PET ablation, R5: `petct_shuf` input, 3 channels (a shuffled-PET control by its folder name; not verified in the data) | 90 | 1 | 0 | 7.1 MB | 2026-10-09 | yes | protected (dynamic reference) |
| `results/facades_pix2pix_full` | upstream facades pix2pix demo, 200-epoch run of Oct 1-2 (`train_full.log`), test/train outputs at epoch 200; not part of the Practicum datasets | 636 | 2 | 3 | 58.3 MB | 2026-10-02 | yes | protected (referenced by `pix2pix_summary.py`, `make_slide_assets.py`) |
| `results/.DS_Store` (top level) | none | 0 | 0 | 1 | 14 kB | 2026-10-09 | n/a | DELETE (regenerable) |
| **sum** | | **1176** | **8** | **12** | | | | **1,196** |

The six ablation runs (R1, R2, R2b, R4, R4b, R5; no `results/R3` exists) each hold 30 test slices x 3 images (`real_A`, `fake_B`, `real_B`) = 90 PNGs, the 3 test blocks of the blocked split. `qc/metrics.py` reads `results/<run>/test_latest/images`, and `run_queue.sh` writes them, so they are protected by reference. They are regenerable only by re-running `test.py` on `checkpoints/<run>`, which would be new inference on the test slices; I would not call that free. `results.zip` (Oct 9) holds byte-identical copies of all 1,184 PNG/HTML/metadata members, which is why the zip, not these directories, is the proposed deletion. The `facades_pix2pix_full` rows are 318 + 318 PNGs (106 images x 3 for `test_200` and `train_200`).

Only 12 `.DS_Store` files inside `results/` are proposed for deletion (about 0.1 MB). Nothing else in `results/` is proposed.

## 5. Protected sets and what I verified

- **Tracked:** 540 files, 41.9 MB, protected whatever their location. `git status` at start: 4 modified tracked files, not touched.
- **Lock files:** both `LOCK_HASHES.txt` (top level, 210 lines; `out/r4m_audit/LOCK_HASHES.txt`, 119 lines in the working tree, 15 of them uncommitted additions) were parsed; every path in them (and every directory containing one) is protected. No deletion target appears in either file.
- **`results/eval_table.csv` `checkpoint_path` column:** the 27 checkpoints (`outputs/nextbrain_fold*_he/ckpt_*.pt`, `runs/dataset{2,3}_*`) are protected; none is a deletion target.
- **Path rules you gave:** `runs/`, `outputs/nextbrain_fold*_he`, `outputs/dataset3`, `outputs/closeout`, `splits/`, `configs/`, `qc/`, `paired_diff_tables/`, `out/r4m_audit`, `pix2pix_env`, raw dataset directories (`datasets/D1_virtual_mouse_brain`, `datasets/D2_digimouse`, `Digimouse_Cryosection`, `Blockface_Imaging`) and the two raw zips (`Digimouse_Cryosection.zip`, `Blockface_Imaging.zip`, treated as raw archives per `CLAUDE.md`). `datasets/D2_ablation/` is derived data, not raw, but protected because `run_queue.sh`, `qc/metrics.py` and `qc/prep_d2_ablation.py` read it.
- **`.scored_*` sentinels (12 zero-byte files):** the once-only scoring sentinels; protected, never delete.

## 6. Method, limits and things I could not verify

1. Units come from `git ls-files` (tracked) vs the filesystem; protected directories are kept as single units; `checkpoints/*` and `out/r4m/checkpoints/*` are split into the weight-file groups.
2. "Referenced by" = a regex search (path-boundary aware, case-sensitive) over 590 text files: `.py .sh .md .txt .json .yml .toml .ipynb .csv` (under 3 MB), outside `.git`, `.venv`, `pix2pix_env`, `checkpoints/`, `datasets/` (plus `datasets/manifests` and its scripts) and the vendored `out/r4m_audit/pytest_pkg`. `.log` files and image directories are not searched. A hit counts as a reference even when the script only writes to the path (e.g. the audit scripts' `--out-dir`), as your rule says.
3. **Limit:** paths built at run time (`checkpoints/$1`, `RES / run / "test_latest/images"`, `OUT / name / "pred"`, `.scored_{seed}_{kind}`) are invisible to a literal grep. I checked these by reading the scripts and listed them as "dynamic reference". Any other script that builds a path I did not read could still depend on a path I call unreferenced. The proposed deletions are the ones for which I found no such pattern, but that is not proof.
4. Generic names (`__pycache__`, `.pytest_cache`, `.DS_Store`) are not dependencies even where a script mentions the string; I classed them regenerable.
5. Sizes and mtimes were read from the working tree; "last modified" is the newest file in the unit. The `.git` directory (36 MB) was not examined.
6. Not looked at: the clone `/tmp/repro_check` (77 MB, symlinks to this repo's files; outside the repo), and the contents of tracked directories other than to count them.
7. `.venv` (torch 2.14.1 per dist-info) and `pix2pix_env` (torch 2.4.0) are different environments, and `run_dataset2_seeds.sh` uses `.venv`. The ds003590 runs were therefore probably trained under a different torch than `eval_all.py` uses; I did not check which interpreter actually produced `runs/dataset2_*` (UNVERIFIED). This does not change the plan but may matter for `REPRODUCE.md`.

## 7. If you approve

I would first re-run the equality checks (SHA-256 of zip members vs disk; `torch.equal` on each pair), list each target with `ls -l`, and only then delete one group at a time (zips, duplicate pairs, caches, then the facades epochs), re-listing after each. No command is provided here on purpose. Alternative to deletion for the 8.9 GB facades group: move it to an external disk.

## Executed (footer added 2026-11-19; the text above is the frozen dry-run plan and is unchanged)

The approved moves were carried out: **133 entries, 11.60 GB (11,601,197,853 bytes), moved (renamed, not deleted) into `_to_delete/`**, which is untracked and outside git. Each entry keeps its original relative path under `_to_delete/`, and `_to_delete/MANIFEST.tsv` lists original path, bytes, kind and reason for all 133. Nothing was deleted; disk space is therefore not yet freed. Before the move the equality checks were repeated: all 22 checkpoint files (11 G/D pairs) weight-equal to the copy kept, and every member of `results.zip` (1,184) and `datasets/D2_ablation.zip` (433) SHA-256-identical to the file on disk.

Clarification of the two table rows (section 2 and section 3, `results.zip`): their text contains the unformatted placeholder `{ev['results.zip']['members']}` (a formatting slip in the generator). It means **1,184 members**. The row text itself is left as written.
