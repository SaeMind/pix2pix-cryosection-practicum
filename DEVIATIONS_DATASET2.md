# Deviations: Dataset #2 (ds003590 sub-01), retrospective multi-dataset evaluation

Written 2026-11-12, after test scoring (commit 98b9a6a). Recorded after scoring; not a pre-registration.

## D1. The test scorer was written after the protocol was locked
`scripts/dataset2_score_test.py` did not exist when `PROTOCOL_DATASET2.md` and `PROTOCOL_DATASET2_ADDENDUM1.md` were declared. It was written after training finished and before any test slice was scored. The protocol fixes what is computed (mask, L1/SSIM/PSNR, baselines, per-block and pooled reporting, each checkpoint scored once); the scorer implements those definitions through `scripts/dataset2_common.slice_metrics`, which uses the same L1, SSIM and PSNR definitions as `run_lopo.slice_metrics`.

## D2. Validation before test use
Before the test run the scorer was run in `--split val` mode (no output files, no sentinel). According to the commit message of 98b9a6a it reproduced the stored validation L1 of all six checkpoints and the validation baselines. That statement is taken from the commit record; it was not re-run for this file. No test slice was opened before that check.

## D3. Crashes and re-runs
None recorded. The scorer appends here on a crash and never re-runs; there is no such entry. Each of the six checkpoints and the baselines were scored once (sentinels `.scored_*` and `runs/dataset2_seed*/test_eval_STARTED_*`).

## Unverified (carried forward)
Sectioning axis; registration quality between T2w and nissl; whether a single non-tumor donor qualifies as Dataset #2.
