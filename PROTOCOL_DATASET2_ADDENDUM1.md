# Addendum 1 to PROTOCOL_DATASET2.md: three training seeds

Declared 2026-11-12, before any Dataset #2 training run started and before any test-split scoring. `PROTOCOL_DATASET2.md` is unchanged (it is hashed in `LOCK_HASHES.txt`); this addendum replaces only its single seed (1234) with three seeds. Framing: retrospective multi-dataset evaluation; pipeline validation; one donor; within-donor; no significance claims.

## Seeds
- Three independent training runs with seeds **20261111, 20261112, 20261113**.
- Identical configuration (`configs/nextbrain_fold5_he.json`, read unchanged; its `seed` field is overridden by the command line), identical frozen split (`splits/dataset2_split.json`), identical preprocessing (T2w scale hi 0.7003 from training slices only).
- A seed changes weight initialisation, training-slice order (`seed + epoch`) and dropout masks only. It does not change the split, the data, the baselines or the metrics.
- 100 epochs per seed (50 constant, 50 linear decay), run sequentially by `run_dataset2_seeds.sh`. The script contains no scoring call. The trainer scores the val block each epoch (needed for the best-validation checkpoint) and never loads the held-out split.

## Checkpoints and scoring
- Per seed two generators are saved: final epoch (`ckpt_final.pt`, primary) and best validation (`ckpt_best.pt`, secondary), as in `PROTOCOL_DATASET2.md`.
- Each of the six checkpoints is scored on the test split exactly once, with the metrics, mask and `test_eval_STARTED` guard of `PROTOCOL_DATASET2.md`. The two baselines are scored once (they do not depend on the seed).
- A seed whose run fails or stops early is reported as failed with its log; it is not replaced by another seed and not re-run with a different seed.

## Reporting
- Report every seed separately (per-slice, per-block and pooled L1 / SSIM / PSNR, final-epoch and best-validation), next to both baselines. The per-seed spread is shown as the min-max range across the three seeds; it describes training variability only and is not an interval estimate.
- **No selection of the best seed**, no dropping of a seed, and no statement based on one seed alone. Any summary across seeds names all three.
- Seed-to-seed variability does not make a donor-level or significance claim possible: all seeds share one donor and one split.

## Not verified
Same list as `PROTOCOL_DATASET2.md`: sectioning axis, physical section count, T2w acquisition details, registration quality.
