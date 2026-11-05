# Schema and population notes: folds 1-4 versus fold 5 (unlocked, written 2026-11-05)

Status: analysis aid, post hoc, NOT part of the locked fold 5 protocol (`PROTOCOL_FOLD5.md`, `LOCK_HASHES.txt`, `score_fold.py` are untouched by this file). Retrospective multi-dataset evaluation. Folds 1-4 and every pooled result are exploratory / post hoc; fold 5 is the only confirmatory analysis, and only for the protocol's primary endpoint. Nothing here is extended beyond the folds analysed.

## 1. What per-slice data exist for folds 1-4

| fold | test donor | Pix2Pix per-slice L1/SSIM/PSNR (`results.json`) | gray_level_LUT and mean_train_target per-slice | both arms for pairing |
|---|---|---|---|---|
| 1 | P57-16 | yes, 1018 rows | no (summary statistics only) | **no** |
| 2 | P41-16 | yes, 938 rows | no (summary statistics only) | **no** |
| 3 | P58-16 | yes, 1045 rows | yes: `outputs/nextbrain_fold3_he/baseline_per_slice.json` (post hoc, unlocked; ids identical to `results.json`) | **yes** |
| 4 | P85-18 | yes, 994 rows | no (summary statistics only) | **no** |

The baseline JSON files `outputs/nextbrain_baselines_harness_grid_fold{k}.json` hold means, SDs and CIs only. A paired analysis of folds 1, 2 and 4 needs the baselines recomputed per slice (the fit and scoring code exists in `scripts/nextbrain_baselines_harness_grid_folds.py`). That has NOT been done; `paired_diff.py` skips a fold whose comparator arm is absent and says so.

SHA-256 of the folds 1-4 result, history and log files: `folds1-4_sha256.txt` (locked). Reference scorer: `scripts/eval_nextbrain_test_fold.py`, SHA-256 `003211cb975d1917bfc7381e1cf47321dbb0bd06de49bce6068f8a03827e3e50`, equal to its line in `LOCK_HASHES.txt`.

## 2. Population difference

| fold | flagged blocks in the TEST set | stored primary in `results.json` |
|---|---|---|
| 1, 2, 3 | none | whole test set (primary = secondary) |
| 4 | P85-18/28 (38 slices of 994) | **excluded** flagged blocks (956 slices, 40 blocks); the whole test set (994, 41 blocks) is the stored secondary |
| 5 | EX9-19/48 (expected; not read) | protocol: **whole** test set is the primary; excluding block 48 is a descriptive supplement |

So fold 4's stored "primary" and fold 5's primary use different populations. `paired_diff.py` reports both populations for every fold (whole = the fold 5 primary population; excluding flagged blocks); for folds 1-3 the two are identical.

## 3. Schema drift (folds 1-4 `results.json` versus fold 5 `score_{best,final}.json`)

| item | folds 1-4 | fold 5 |
|---|---|---|
| `target` | present ("HE") | absent (adapter fills "HE" and marks it inferred) |
| `best_epoch` | present | absent; `checkpoint_epoch` instead |
| `primary_excl_flagged`, `secondary_incl_flagged` | present | absent; replaced by `descriptive_whole`, `descriptive_excluding_block_EX9_19_48` |
| `checkpoint` | `"ckpt_best.pt"` | `"best"` or `"final"`; file name in `checkpoint_file` |
| `per_slice` | `{metric: [..]}` (Pix2Pix only) | `{arm: {metric: [..]}}` for pix2pix, mean_train_target, gray_level_LUT (one level deeper) |
| added keys | none | `checkpoint_file`, `checkpoint_epoch`, `protocol_commit`, `head_commit`, `lock_hashes_sha256`, `scored_utc`, `primary_endpoint`, `secondary_paired`, `descriptive_whole`, `descriptive_excluding_block_EX9_19_48`, `paired_excluding_block_EX9_19_48` |
| per-method summary (`mean`, `sd`, `ci95_block_bootstrap`, `n_slices`, `n_blocks`) | same | same |
| `per_slice_ids` | same | same |

`schema_adapter.py` maps both into one long-form table (`fold, donor, block, slice_id, flagged, checkpoint, schema, arm, metric, value`) and one normalised header. The drift is pinned by tests (`tests/test_score_guards.py`, `tests/test_paired_diff.py`); the fold 5 test fixture comes only from the synthetic output of the locked script on random data (`tests/fixtures/synthetic_fold5_score_best.json`), never from a real fold 5 file.

## 4. Statistics in `paired_diff.py`

d = metric(Pix2Pix) minus metric(comparator) on the same slice; for L1 a negative d favours Pix2Pix. Per fold: block-clustered bootstrap CI (10,000 resamples, `RandomState(12345)`, same algorithm as the folds 1-4 scorer, verified by a test), two-sided Wilcoxon (sensitivity only; correlated slices make it anti-conservative), Cohen's dz. Pooled: cluster = donor, donors resampled then blocks within each drawn donor; statistic = mean of donor means, plus the slice-weighted mean. With K = 5 donors there are at most 3,125 distinct donor resamples and the donor-level Wilcoxon cannot go below p = 0.0625. Reading convention: CI wholly below zero, "lower L1 than the lookup in that fold"; CI including zero, "no difference detected"; the symmetric "higher L1" (CI wholly above zero) and "not estimable" (single block) are additions made here, not in the protocol.

## 5. Scoring-time estimate for the fold 5 scoring step (CPU, nice 19; UNVERIFIED for the real run)

Measured on the 20-slice synthetic fixture with the real architecture (ngf 32, random weights), device forced to CPU, 4 torch threads: generator forward 40 ms/slice; masked metrics 23 ms per method-call, 3 method-calls per slice (69 ms); `load()` on real Case 1 images 13 ms per record (the synthetic images are tiny and not representative), baseline-fit accumulation 1 ms per record. Fold 5 manifest counts: 1,077 TEST entries; 3,573 train entries after flagged-block exclusion (the baselines are refit inside each scoring run).

| part | per checkpoint |
|---|---|
| baseline fit, 3,573 x (13 + 1) ms | about 50 s |
| test slices, 1,077 x (13 + 40 + 69) ms | about 131 s |
| bootstrap, Wilcoxon, start-up, checkpoint load | about 5 s (bootstrap cost scales with block count; not measured at the real block count) |
| **total** | **about 3 min per checkpoint; about 6 min for best + final** |

Folds 1-4 reference scoring (Pix2Pix only, MPS) took 33-41 s per fold. The estimate excludes contention with other jobs and assumes Case 5 images are the size of Case 1 images.
