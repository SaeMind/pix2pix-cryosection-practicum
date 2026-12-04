# audit_status.md

Read-only audit, 2026-11-23. Branch `nextbrain-fold3-oct30`, HEAD `74f9c13` (2026-11-19). Newest file touched in the repo: 2026-11-20 08:53.
Method: file listings, `git log`, `grep`, and reading logs and docs. Nothing was run, retrained, re-scored or modified. Only this file was written. Tests were not executed.
Retrospective multi-dataset evaluation; descriptive only; no clinical validation.

## H1 / H2 / H3: DEFINITION NOT FOUND

Searched all text files in the repo (md, txt, json, log, py, sh, yaml; excluding `.git`, `.venv`, `pix2pix_env`, `datasets`, checkpoints, raw image folders), plus commit subjects on all branches. The only match is `closeout_figure.py:3`, where `H1 H2 H3 H4` are placeholder names for history-file arguments (fold histories), not milestones. `CLAUDE.md`, `STATUS.md`, `HANDOFF_LOG.md`, `README.md` and `EXTENSION_PLAN.md` do not define them. Not searched: Granola notes, Notion, Gmail, Drive. If H1/H2/H3 are defined there, they are not visible from the repo.
Consequence: items 1, 5 and 10 cannot be judged against a definition. They are UNKNOWN, and candidate evidence is listed so you can map it.

## Summary

| # | Item | Status |
|---|---|---|
| 1 | H1 close-out | DONE (tag and evidence exist; see caveat) |
| 2 | Queue monitoring | PARTIAL |
| 3 | Dataset #3 download | PARTIAL |
| 4 | Cloud account and one-epoch test | PARTIAL (plan only; test NOT STARTED; account UNKNOWN) |
| 5 | H2 close-out | DONE (tag and evidence exist) |
| 6 | 3D smoke test and architecture diagram | PARTIAL (smoke test DONE; diagram NOT STARTED) |
| 7 | HARMONIZATION.md | NOT STARTED |
| 8 | 3D throughput test | DONE (local MPS only; CUDA not run) |
| 9 | 3D config / README / run_3d.sh / tests | PARTIAL (config and tests DONE; README and run_3d.sh missing) |
| 10 | H3 close-out | PARTIAL (not done: tag `pix2pix3d-setup-v1` MISSING; evidence short of the definition) |
| 11 | Combined manifest | PARTIAL (per-scope manifests only; no combined one) |
| 12 | Eval and generalization scripts | DONE (2D scope) |

## Details

### 1. H1 close-out: DONE (with a caveat)
Definition (given 2026-11-23): folds 1-5 at 100 epochs, fold 5 scored once, 5-fold paired table, sha256 archive, tag `nextbrain-2d-v1`. Rule: DONE only if the tag and the evidence files exist.
- Tag: `nextbrain-2d-v1` EXISTS (annotated tag object `ac8508a`, commit `7016795`; an ancestor of HEAD).
- Folds 1-5: `outputs/nextbrain_fold{1..5}_he/history.csv` each has 100 epoch rows and a `TRAINING_DONE` file.
- Fold 5 scored once: `outputs/nextbrain_fold5_he/score_best.json`, `score_final.json`, once-only sentinels `.scored_best` and `.scored_final`; hashes recorded in `LOCK_HASHES.txt` at 2026-11-12T02:13Z. "Once" rests on the sentinels; I did not audit the scoring log.
- 5-fold paired table: `paired_diff.md` and `paired_diff_tables/` (`best_*`, `fold5_final_*`, `long_all.csv`); `outputs/closeout/results_consolidated.{csv,md}`.
- sha256 archive: `MANIFEST_SHA256.txt` (124 lines, includes fold 5 entries; 3 MISSING lines), `LOCK_HASHES.txt`.
- Caveat: tag commit `7016795` predates `eaea0d4` (the close-out commit whose message says "tag at 7016795"). At the tagged commit, `MANIFEST_SHA256.txt` and `outputs/closeout/results_consolidated.md` do NOT exist; they were committed afterwards (`74f9c13`, `eaea0d4`). `paired_diff.md` is at the tag. So the tag does not contain the full archive; the files exist at HEAD. This meets your rule as written (tag exists, files exist) but is not a tag at the final state.
Other close-out artefacts (unmapped to the definition) (commit hashes):
- NextBrain 2D close-out: `eaea0d4` (consolidated table, figure, manifest, checklist, tag `nextbrain-2d-v1`), `closeout_checklist.py`, `outputs/closeout/checklist.md`.
- NextBrain 5-donor close-out: `f40c0e0`. Dataset #2 close-out: `825765a`, `aa1463f`.
- 2D evaluation freeze: `1c1b12e`; final documents `c457cf5`, `74f9c13`.
Whether any of these is "H1" is UNVERIFIED.

### 2. Queue monitoring: PARTIAL
- Worker 2 (`logs/workers/w2_queue.sh`) started 2026-11-20T00:37Z and logged "poll ok; failures seen so far: 0" every 10 min through 2026-11-20T04:07Z (`logs/overnight_20261120.log`). No log line after that.
- No `w2_queue`, `w1_download`, `w3_cloud`, `run_queue` or `train_*` process is running now (`pgrep` returned nothing). Whether it exited cleanly or was killed is UNVERIFIED.
- `outputs/queue_state.json` is stale: it says status "waiting for fold 3", fold 5 "training", last updated 2026-10-31T12:58Z, queue pid 47697. Fold 5 has `TRAINING_DONE`, `ckpt_final_ep100.pt`, `score_best.json` and `score_final.json`, and `LOCK_HASHES.txt` records the score files at 2026-11-12T02:13Z. The working tree has uncommitted edits to `outputs/queue.log` and `outputs/queue_state.json`.
- `logs/workers/w2_queue.out` holds two Python one-liner errors (SyntaxError, NameError) from the state-reading snippet. The worker still polled OK afterwards.

### 3. Dataset #3 download: PARTIAL
- 17 of 21 files of the two Ahead 3D-reconstruction records downloaded and matched Figshare MD5 (`FIGSHARE_REPORT.md`, commit `b86199d`). MNI-space files fetched and verified (`aa97225`; `PAIR_AVAILABILITY.md`: 6 MRI-to-thionin pairs at 0.5 mm).
- 4 files are cut by the server at byte 629,145,600 (`FIGSHARE_REPORT.md` section 2). A retry on 2026-11-20 stopped after two errors at 629,145,600 of 1,111,012,570 bytes for `Ahead_brain_122017_MRI-quantitative-R1.nii.gz` (`logs/workers/w1.failed`, `logs/overnight_20261120.log`). Cause UNVERIFIED. The remaining files were not attempted.
- The 3D feasibility note counts the "12-2017 blockface-space MRI files truncated" as the open gap. Registration accuracy and sectioning axis are UNVERIFIED (`3D_FEASIBILITY.md`).

### 4. Cloud account and one-epoch test (`logs/cloud_test.md`): PARTIAL
- `logs/cloud_test.md` says: "NOT RUN: worker 1 failed ... item 4 did not finish"; seconds/epoch, GPU type and dollars/epoch "not measured" (updated 2026-11-20T00:39Z).
- Plan and scripts exist: `cloud/ONE_EPOCH_TEST.md` (3D plan, "nothing was run in the cloud"), `cloud/run_one_epoch.sh`, `cloud/requirements_pinned.txt` (all `4317062`, 2026-11-13), and `logs/workers/w3_cloud.sh` (2D fold-5 timing, $5 cap).
- No `logs/workers/cloud_host.env` exists, so w3 never had a host. No provider, instance or account is named anywhere in the repo. The plan says account creation and payment are the user's step. Account status: UNKNOWN.
- The two cloud plans target different things (3D Ahead vs 2D NextBrain fold 5). `w3_cloud.sh` also waits on `w1.done`, which can never appear after the w1 failure; the log shows it stopped for that reason.
- Spending: none evidenced.

### 5. H2 close-out: DONE
Definition (given 2026-11-23): the same protocol on Dataset #2, tag `dataset2-2d-v1`.
- Tag: `dataset2-2d-v1` EXISTS (annotated tag object `8b8deba`, commit `825765a`; ancestor of HEAD).
- Evidence at the tagged commit: `outputs/dataset2/results_table.md`, `paired_diff_dataset2.md`, `outputs/dataset2/MANIFEST_SHA256.txt`, `scripts/dataset2_score_test.py`. In the working tree: three seed runs `runs/dataset2_seed{20261111,20261112,20261113}` each with 100 epoch rows, `TRAINING_DONE`, `ckpt_final.pt`, `ckpt_best.pt`, and `.scored_*` sentinels.
- "Same protocol" is interpreted loosely: Dataset #2 is one donor (ds003590 sub-01), blocked split, 3 seeds x (final, best-val) scored once, so there are no 5 folds. Whether this satisfies "the same protocol" is your call. Results are within-donor, not generalizable.
- The exploratory extension (tag `dataset2-ext-v1`, epochs to 1000) is separate and not part of this tag.

### 6. 3D smoke test and architecture diagram: PARTIAL
- Smoke test DONE: 1-epoch check, fold A, seed 1, MPS, no checkpoint. `outputs/3d/check_foldA_seed1.log` and `check_foldA_seed1_history.csv` (2026-11-13): 500 patches of 64x48x64, train L1 0.2862, val L1 0.1311, 128 s train. Committed in `2a0a6a1`. Unit tests for models and sampler are in `tests/test_models3d.py`.
- Architecture diagram NOT STARTED: no `.drawio`, `.svg`, `.mmd` or diagram image for the 3D model anywhere in the repo or `paper/figures/` (F2-F6, Q1-Q3 are results figures). The architecture is described in text only (`PROTOCOL_DATASET3D.md` "Model" section).

### 7. HARMONIZATION.md: NOT STARTED
No `HARMONIZATION.md` or similarly named file (`find`, `git ls-files`). The nearest material is `results/README_eval.md`, which has a table of input, target, channels, mm/px and mask per dataset, and the "not comparable" matrix. It is not a harmonization document.

### 8. 3D throughput test: DONE (local MPS only)
- `scripts/dataset3d_benchmark.py`, `outputs/3d/benchmark.json` and `benchmark.log`: 10 configurations (patch 32-128, base 16/32), random tensors, one G+D step, batch 1, all completed, no OOM. Results and epoch-time estimates are in `3D_FEASIBILITY.md` sections 4-5 (commit `4317062`).
- Not done: any CUDA throughput (the CUDA benchmark in `cloud/run_one_epoch.sh` was never run), and any measurement with the real data pipeline. The MPS timings exclude data loading. If "throughput test" meant the cloud GPU, it is NOT STARTED.

### 9. 3D config / README / run_3d.sh / tests: PARTIAL
- Config DONE: `configs/dataset3d_pix2pix.json`.
- Tests DONE (written, not run in this audit): `tests/test_models3d.py`, 13 test functions.
- Related and present: `scripts/dataset3d_train.py`, `scripts/dataset3d_make_split.py`, `mpbench3d/`, `PROTOCOL_DATASET3D.md`, `SPLIT_DATASET3D.md`, `splits/dataset3d_split.json`.
- `run_3d.sh` NOT FOUND (only `cloud/run_one_epoch.sh` and `run_dataset3_runs.sh`, the latter for 2D).
- 3D README NOT FOUND: `README.md` has no mention of 3D. The 3D protocol and feasibility docs are not a README.
- No 3D training run exists (protocol runs not launched; only the 1-epoch check).
- `_to_delete/` holds copies of `mpbench3d/` and `tests/test_models3d.py` (see `cleanup_plan.md`), while the tracked originals are still in place.

### 10. H3 close-out: PARTIAL (not done)
Definition (given 2026-11-23): 3D setup with a verified run of 5 or more epochs with checkpoint, resume and evaluation on the target GPU, tag `pix2pix3d-setup-v1`.
- Tag: `pix2pix3d-setup-v1` MISSING (`combined3d-v1` also MISSING). Under your rule H3 is not DONE.
- Present: models, sampler, tests, config, trainer, protocol, MPS benchmark, and a 1-epoch check on MPS (`outputs/3d/check_foldA_seed1.log`; no checkpoint saved, per the log).
- Missing against the definition: a run of 5 or more epochs (only 1 epoch exists); a saved checkpoint; resume tested (no evidence); evaluation; any run on the target GPU (the cloud test was NOT RUN; see item 4). Whether the target GPU is the Mac MPS or a rented CUDA GPU is not stated; either way no qualifying run exists.

### Tag check (2026-11-23, `git tag -l -n1`)
Tags present: `2d-eval-v1`, `2d-final-v1`, `2d-final-v2`, `dataset2-2d-v1`, `dataset2-ext-v1`, `dataset3-v1`, `nextbrain-2d-v1`, `r4m-v0.1`.
| tag | status | commit |
|---|---|---|
| nextbrain-2d-v1 | EXISTS | `7016795` |
| dataset2-2d-v1 | EXISTS | `825765a` |
| pix2pix3d-setup-v1 | MISSING | none |
| combined3d-v1 | MISSING | none |

### 11. Combined manifest: PARTIAL
- Exists, per scope: `MANIFEST_SHA256.txt` (124 lines, generated 2026-11-06T07:26Z, NextBrain 2D close-out via `closeout_manifest.sh`, 3 MISSING lines; it predates the Dataset #2 and #3 work); `outputs/dataset2/MANIFEST_SHA256.txt`; `outputs/nextbrain_manifest.csv` (data files, 37,927 rows); `LOCK_HASHES.txt` (hash ledger across datasets); `recompute_sha256.txt`.
- No single manifest covers NextBrain, ds003590, Ahead and the 3D files together. Dataset #3 and 3D have no manifest of their own beyond `LOCK_HASHES.txt` entries.

### 12. Eval and generalization scripts: DONE (2D scope)
- `eval_all.py` writes `results/eval_table.csv`, `epoch_table.csv`, `generalization_matrix.csv` and `README_eval.md` (commit `1c1b12e`). `results/README_eval.md` reports 191 cross-checks, 191 passed (not re-run here; UNVERIFIED by me). Per-dataset scorers also exist: `score_fold.py`, `scripts/eval_nextbrain_test_fold.py`, `scripts/dataset2_score_test.py`, `scripts/dataset3_score_test.py`.
- The generalization matrix has numbers only on the diagonal. All off-diagonal cells are "not comparable" with reasons, and no cross-dataset inference was run. If "generalization script" meant cross-dataset inference, that is NOT STARTED.
- There is no eval script for the 3D models (no 3D scorer exists; the 3D protocol says scoring comes later).

## Other things noticed
- The newest tracked doc timestamps are 2026-11-19/20; nothing in the repo is dated after 2026-11-20, so any work since then is not visible here.
- Uncommitted: `README.md`, `outputs/queue.log`, `outputs/queue_state.json`; many untracked paths (`results/R*`, `paper/`, `deliverables/`, `.scored_*` sentinels, `_to_delete/`).
- Disk was 42 GiB free at the 2026-11-20 worker start and 35 GiB in `cleanup_plan.md` (2026-11-19); the 20 GB floor was met at those times. Current free space not checked.
