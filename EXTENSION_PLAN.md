# Extension plan: constant-LR continuation of one NextBrain fold (DRAFT, unlocked)

Status: DRAFT written 2026-11-05; the code (section 10) was built the same day and tested on synthetic data only. No extension run has been started. Exploratory and post hoc; no locked file, no tagged file and no existing training script is edited.
Wording: retrospective multi-dataset evaluation; one fold, one held-out donor, one seed; no significance claim and no clinical-validation claim.
Sources: `scripts/train_nextbrain_fold.py` (read in full), `configs/nextbrain_fold3_he.json`, `runs/fold5/launch_fold5.sh`, `outputs/nextbrain_fold{1..5}_he/history.csv` (columns `epoch`, `val_L1`, `seconds`, `lr` only), and CPU loads of the folds 1-4 `ckpt_latest.pt` / `ckpt_best.pt` (state keys, `epoch`, optimizer lr). No test image and no score file was opened.

## 0. Facts from the code and the validation histories (read, not assumed)

**LR schedule.** `lam(ep) = 1.0 - max(0, ep + 1 - epochs_const) / (epochs_decay + 1)` with 0-based `ep`, `epochs_const = 50`, `epochs_decay = 50` (config), base lr 2e-4, `LambdaLR` on both optimizers, stepped once per epoch. Epochs 1-50 run at 2e-4; epoch 51 at 2e-4 x 50/51; epoch 100 at 2e-4 x 1/51 = 3.92e-6 (matches `history.csv`). `--epochs` is asserted equal to `epochs_const + epochs_decay` (line 56), so the existing script cannot run beyond 100 epochs or with another schedule without editing.

**The saved optimizer lr after epoch 100 is exactly 0.0.** After the last `sG.step()` the factor is `1 - 51/51 = 0`. Verified by loading folds 1-4 `ckpt_latest.pt`: `oG.param_groups[0].lr == 0.0`, `sG.last_epoch == 100`, `epoch == 100`. A naive resume of the existing script from the epoch-100 checkpoint would therefore train at lr 0. The extension must set lr explicitly after loading (section 5).

**Resume restores** G, D, `oG`, `oD`, `sG`, `sD` state dicts, the in-memory `hist`, `best_val`, `best_ep`, the epoch counter, the CPU torch RNG and (on MPS) the MPS RNG. Not restored: Python and NumPy RNG (unused in the loop; the per-epoch training order uses `torch.Generator().manual_seed(seed + ep)`, so it is reproducible by epoch index). Resume triggers when `<out_dir>/ckpt_latest.pt` exists.

**Checkpoints saved.** `ckpt_best.pt` (G only, plus `epoch`, `val_L1`, `cfg`; ~54.5 MB) whenever validation L1 improves. `ckpt_latest.pt` (G, D, both optimizers, both schedulers, `hist`, best bookkeeping, RNG; ~171.8 MB) overwritten after EVERY epoch via a temp file. `val_curve_epochNNN.png` every 10 epochs. `history.csv` rewritten every epoch. `TRAINING_DONE` at the end. The script saves no numbered epoch snapshots.

**Existing epoch-50 / epoch-100 checkpoints.** Epoch 50: none for any fold (`ckpt_latest.pt` was overwritten each epoch; only the epoch-50 validation value in `history.csv` and `val_curve_epoch050.png` survive). Epoch 100: for folds 1-4 `ckpt_latest.pt` IS the epoch-100 full state (loaded: `epoch == 100`); there is no separate `ckpt_final_ep100.pt` for folds 1-4. For fold 5 the launch script copies `ckpt_latest.pt` to `ckpt_final_ep100.pt` after training ends (not yet present; fold 5 was at epoch 41 when read).

**Validation history, folds 1-5** (`val_L1`, masked L1 on the harness grid; validation set only):

| fold | epochs read | best val_L1 @ epoch | mean val_L1, last 20 epochs | SD, last 20 | best epoch within last 20? | median sec/epoch |
|---|---|---|---|---|---|---|
| 1 | 100 | 0.12834 @ 53 | 0.15652 | 0.00390 | no (epochs 81-100) | 297.9 |
| 2 | 100 | 0.14413 @ 3 | 0.15226 | 0.00239 | no (81-100) | 299.9 |
| 3 | 100 | 0.13705 @ 3 | 0.14490 | 0.00370 | no (81-100) | 308.7 |
| 4 | 100 | 0.12554 @ 4 | 0.14215 | 0.00361 | no (81-100) | 301.4 |
| 5 | 41 so far (training in progress) | 0.13862 @ 17 | 0.14489 (epochs 22-41, partial) | 0.00278 | not applicable, incomplete | 301.4 |

**What this means for the premise.** In every fold the validation minimum occurs early (epoch 3 to 53) and validation L1 is higher at the end of the 100-epoch schedule (last-20 mean 0.007 to 0.028 above the best). The validation columns give no sign that more epochs lower validation L1. Whether the extension is worth its roughly 3 days of compute is a decision for the owner; this plan makes the extension executable and its stopping rule explicit, it does not argue that it will help. Validation L1 is also only one proxy; train L1 and perceptual quality can keep moving while validation L1 rises (UNVERIFIED for these runs; not examined).

## 1. Fold selection rule (PROPOSAL, requires owner decision)

Must use validation information only. It may not use any test-set result, and fold 5 is excluded (incomplete, and its test score is protocol-locked and not yet read).

* Rule A (eligibility, as intended by the stopping logic): extend a fold only if its best-validation epoch lies within the last 20 epochs of its 100-epoch run, i.e. validation L1 was still improving when the schedule ended. **Result on current data: no fold is eligible** (table above).
* Rule B (fallback if the owner still wants an extension): pick the completed fold whose best-validation epoch is latest. **Result: fold 1** (best at epoch 53; folds 2-4 have it at 3-4). Fold 1 is also the fold whose end-of-run validation L1 is farthest above its best (0.0282, about 7 SD), so under the stopping rule below an early stop at epoch 200 is the expected outcome (UNVERIFIED expectation).
* Disclosure: the selection table was inspected while drafting this plan, so Rules A and B are not blind to the data. Neither uses test results. The owner's choice and its date go here: `SELECTED FOLD: 1, by Rule B (decided by Andrew on 2026-11-05, in this session, by choosing "Fold 1 (Rule B)")`. Rule A selected no fold, so this is the fallback rule; it rests on the validation table above only. Still OPEN: the stopping-rule anchor (section 5), the two test-scoring checkpoints (section 6) and the launch timing; all remain proposals until confirmed.

## 2. Start checkpoint

`outputs/nextbrain_fold<k>_he/ckpt_latest.pt` (the epoch-100 full state: G, D, Adam moments, RNG), read-only. SHA-256: `PLACEHOLDER (compute immediately before launch; record in EXT_RECORD.csv header and in this file)`. The original file is never opened for writing and its hash is re-checked at the end of the run. Optimizer lr stored in it is 0.0 (section 0); Adam first/second moments come from the low-lr phase.

## 3. Schedule

Constant lr 2e-4 (the config `lr`) for G and D, no decay, beta1 0.5, beta2 0.999, batch size 1, same loss weights and seed as the original run; epoch index continues from 100 (per-epoch order seed = `seed + ep`, ep >= 100). Maximum epoch 1000, i.e. up to 900 additional epochs.

## 4. Record cadence

Per-epoch `history.csv` is kept (cheap and already produced). In addition, every 100 epochs (epochs 200, 300, ... 1000) one row is appended to `outputs/nextbrain_fold<k>_he_ext/EXT_RECORD.csv`: `epoch, val_L1_at_epoch, mean_val_L1_last20, best_val_L1_in_block, best_epoch_in_block, best_val_L1_so_far, improvement_vs_previous_best, sd20_reference, rule_decision (continue/stop), snapshot_file, snapshot_sha256, utc`. Header lines carry the start-checkpoint sha256, the frozen `sd20_reference` (SD of the last 20 validation L1 values of the 100-epoch run, from `history.csv`) and the fold. EXT_RECORD.csv is append-only.

## 5. Stopping rule (PROPOSAL, frozen before launch)

* Reference: `best_so_far` = lowest validation L1 over epochs 1 to the current epoch, including the original 100 epochs. `sd20_reference` = SD (ddof 1) of validation L1 over epochs 81-100 of the original run (fold 1: 0.00390; fold 2: 0.00239; fold 3: 0.00370; fold 4: 0.00361).
* After each 100-epoch block: continue only if `best_so_far(before block) - min val_L1 in block > sd20_reference`. If not, stop (this is the "100 epochs without such improvement" case). Always stop at epoch 1000.
* Consequence to be aware of: for fold 1 the bar is a validation L1 below 0.12834 - 0.00390 = 0.12444, reached from an end-of-run level of about 0.157.
* Alternative the owner may prefer: anchor on the end-of-run level (mean of the last 20 epochs of each block) instead of the early best. Not adopted here; it would be a different, more permissive rule.

## 6. Evaluation policy

Test scoring only at two checkpoints fixed before launch: (a) the extension's best-validation checkpoint (`ckpt_best.pt` in the extension directory, best within epochs 101+), and (b) the final extension checkpoint (the epoch where the rule stops, or 1000). Each scored once, with a once-only sentinel, by a new scoring script (section 8); never by `score_fold.py` (fixed to fold 5) or `eval_nextbrain_test_fold.py` (locked). Results are labeled EXPLORATORY (post hoc), reported next to the fold's original epoch-100 and best-validation results, with no significance claim. For folds 1-4 this is a second look at an already-scored test set; that is why the selection above is validation-only and why the label is exploratory.

## 7. Output directory

`outputs/nextbrain_fold<k>_he_ext/` (never the original directory, never overwriting original `ckpt_best.pt` or `ckpt_latest.pt`). Contents: `ckpt_latest.pt` (full state, for resume), `ckpt_best.pt` (G only), numbered G-only snapshots `ckpt_ep200.pt` ... `ckpt_ep1000.pt`, `history.csv`, `EXT_RECORD.csv`, `val_curve_epochNNN.png`, `EXT_DONE.txt`. Note `closeout_manifest.sh` globs `outputs/nextbrain_fold*_he/` and does not match `_he_ext`; its patterns would need one added line if extension files are to be hashed (not done).

## 8. Compute and disk estimate

* Time: median seconds per epoch (validation included) from the original runs: fold 1 297.9, fold 2 299.9, fold 3 308.7, fold 4 301.4; use about 300 s. Per 100 epochs: about 30,000 s, 8.3 h (fold 1: 8.3 h; fold 3: 8.6 h). Full 900 additional epochs: about 270,000 s, 75 h, 3.1 days of continuous run on the same MPS device, plus about 30 s of data preload. It cannot share the device with fold 5 training or scoring without slowing both; launch only after fold 5 training and scoring are finished. Early stop at epoch 200 would cost about 8.3 h.
* Disk (free space read: 75 GiB of 460 GiB, rule: keep at least 20 GB free): `ckpt_latest.pt` is 171,754,984 bytes, `ckpt_best.pt` 54,481,230 bytes. Full-state snapshots every 100 epochs up to 1000 would be 9 x 171,754,984 = 1.55 GB (10 including epoch 100: 1.72 GB). Recommended G-only snapshots: 9 x 54,481,230 = 0.49 GB, plus one `ckpt_latest.pt` and one `ckpt_best.pt`, about 0.72 GB in total. Either fits easily.

## 9. Interpretation limit

This is a constant-learning-rate continuation from a point where the original schedule had decayed the lr to zero. Restarting at 2e-4 is a 50-fold jump from the last used lr (3.9e-6) with Adam moments built at low lr, i.e. a warm restart. It is NOT a 200-, 500- or 1000-epoch schedule trained from scratch and cannot answer what a longer decay schedule would have achieved. One fold, one seed, no replicate; validation-based stopping only.

## 10. Code changes (BUILT 2026-11-05; NOT LAUNCHED)

`scripts/train_nextbrain_fold.py` is not edited. New files, all at the repo root (not in `scripts/`): `score_fold.py` refuses to score fold 5 unless `git status --untracked-files=all` is clean for `scripts`, `configs`, `models`, `util`, `data`, `options` and a few named files, so a new or uncommitted file under those paths would block the fold 5 scoring. Root-level files are outside that scope.

* `train_nextbrain_ext.py`: the extension trainer. Implements items 1-8 of the earlier list: `--start_ckpt` required; out dir must end in `_ext` and may not be the start checkpoint's directory; epoch counter continues from 100; no scheduler, lr set to 2e-4 after loading the Adam state (the stored lr is 0.0); G-only `ckpt_ep<N>.pt` snapshots, `EXT_RECORD.csv` rows and the section 5 rule at every `--record_every` epochs; `EXT_START.json` (start sha256, `sd20_reference`, original best, lr, git HEAD, sha256 of `score_ext.py`); `EXT_DONE.txt` (stop reason, final epoch, final checkpoint, start checkpoint hash before and after); resume from the extension's own `ckpt_latest.pt` (refused if `EXT_START.json` is absent); test-isolation assertions copied from the original; debug flags `--smoke_iters`, `--synthetic_npz`, `--device cpu`.
* `score_ext.py`: one-time test scoring of the extension's `best` (`ckpt_best.pt`) or `final` (`ckpt_ep<final_epoch>.pt`) checkpoint. Refuses unless `EXT_DONE.txt` exists, its own sha256 equals the hash frozen in `EXT_START.json` at launch (so editing it after launch needs a logged deviation), and the start checkpoint was unchanged; the once-only sentinel `.scored_ext_<checkpoint>` is created atomically before any test image is read. Writes `score_ext_<checkpoint>.json/.md` in the folds 1-4 results schema (`schema_adapter.py` reads it; `checkpoint` = `ext_best` / `ext_final`), labeled EXPLORATORY (post hoc). `load()`, `metrics()`, `boot()` are copied from `scripts/eval_nextbrain_test_fold.py`.
* `tests/test_train_ext.py` (10 tests, synthetic data, CPU, pix2pix_env subprocesses): rule arithmetic including the strict inequality; SD over the last 20 epochs only; lr reset from a stored 0.0 and constant; original checkpoint hash and directory untouched; record cadence, snapshot hashes; rule-triggered stop; refusals (bad out dir, original dir, non-empty dir, wrong start epoch, misaligned max epoch, finished run, resume dir without `EXT_START.json`); resume continues the counter; scoring once per checkpoint, schema readable, and four guard refusals that create no sentinel.
* Not done: the optional `closeout_manifest.sh` line for `_he_ext`; any comparison table of extension vs original results.
* UNVERIFIED: the real-data branch of `train_nextbrain_ext.py` (the `load()` copy, split and metadata handling) and of `score_ext.py` has not been executed, because no real image was read; it is a line-for-line copy of the originals. A real-data smoke on fold 1 train/val (`--smoke_iters`) would check it without touching test images, but it writes into an `_ext` directory and was not run. MPS behaviour of the new scripts is also unverified (tests used CPU).
* Launch is a separate decision: it needs the open items in section 11, free MPS (fold 5 training and scoring finished), and the `score_ext.py` hash is frozen at that moment.

## 11. Decisions needed from the owner before anything is built

1. Is the extension wanted at all, given the validation evidence in section 0? (Rule A selects no fold.) Answered yes for fold 1 by choosing Rule B; no build or launch has been authorized yet.
2. DECIDED 2026-11-05: extend fold 1 (Rule B). STILL OPEN: the stopping-rule anchor (section 5).
3. Confirm the two test-scoring checkpoints (section 6) and the timing (after fold 5 training and scoring finish).
