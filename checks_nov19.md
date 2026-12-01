# Checks, 2026-11-19 (read-only; not committed)

Nothing was changed except this file. No inference, no training. Retrospective multi-dataset evaluation; descriptive only.

## (a) `out/r4m_audit/LOCK_HASHES.txt`: diff, log, modification time

- **Working-tree diff vs HEAD:** `git diff --numstat` = 15 added, 0 removed. The only change is 15 lines appended at lines 105-119 (the committed file has 104 lines; the working file has 119). Zero lines were altered or deleted; every existing hash line is byte-identical to HEAD.
- **What was appended** (3 comment lines + 12 hash lines):
  - line 105 comment: fold 1 training log, history, best checkpoint and one-time test results "hashed 2026-10-30T19:22:10Z UTC, AFTER the one-time test evaluation (recorded as produced; not a pre-registration)"; hashes of `outputs/nextbrain_fold1_he/{results.md,results.json,history.csv,ckpt_best.pt}`.
  - fold 2 block, same wording, "2026-10-31T03:43:40Z", files `outputs/nextbrain_fold2_he/{results.md,results.json,history.csv,ckpt_best.pt}`.
  - fold 4 block, same wording, "2026-10-31T12:08:27Z", files `outputs/nextbrain_fold4_he/{results.md,results.json,history.csv,ckpt_best.pt}`.
  - The fold 3 block (line 100, also "AFTER the one-time test evaluation") is already in the committed part.
- **History of the file:** 8 commits (01b83f4 on 2026-10-16 through d5e1f41 on 2026-10-30 08:50 -0500). `git log -p` over all of them shows no removed or changed line in any commit: the file has only ever grown by appending.
- **Modification time:** 2026-10-31T07:08:27-0500 (ctime 07:08:30-0500), which is 12:08:27Z, the same instant as the fold 4 comment timestamp. So the last write was the fold 4 append and the file has not been touched since, including during this session.
- **Status:** the 15 appended lines are uncommitted (`M` in `git status`). A read-only re-hash earlier today found all 93 entries in this file matching the files on disk.
- **Reading:** this is consistent with the file being an append-only log, and it confirms that folds 1, 2, 4 (and 3) were hashed after their test evaluation.

## (b) Sources of 0.02 and 0.52

### 0.02 (docx section 4.2, "normal initialization (gain 0.02)")

**Reproducible.** It is the `init_gain` of the weight initialisation, hard-coded in each training script, not read from any config or options file:
- `scripts/train_nextbrain_fold.py:45` (NextBrain folds): `networks.init_net(networks.define_G(1, 3, ...), "normal", 0.02)`
- `scripts/dataset2_train.py:25` (ds003590): same call
- `scripts/dataset3_train.py:35` (Ahead): same call with `cfg["input_nc"], cfg["output_nc"]`
- `run_lopo.py:101` (NextBrain, `run_lopo.py` version): same call
- default in `models/networks.py:74`: `def init_weights(net, init_type="normal", init_gain=0.02)`; normal weights `N(0, 0.02)` at line 90 and batch-norm weights `N(1.0, 0.02)` at line 102.
- Logs confirm the type: `outputs/nextbrain_fold5_he/train.log` and `runs/dataset2_seed20261111/train.log` print "initialize network with normal" (the gain is not printed).
- No `train_opt.txt` exists for the NextBrain, ds003590 or Ahead runs (they use custom trainers). The `train_opt.txt` files that do exist are for the upstream-style DigiMouse runs (`checkpoints/R1/train_opt.txt` etc.); `checkpoints/R1/train_opt.txt` lines 15-16 show `init_gain: 0.02`, `init_type: normal`, which is a different set of runs.
- The configs (`configs/nextbrain_fold5_he.json`, `configs/dataset3_pix2pix_1ch.json`) do not contain `init_gain`.
- Earlier "NO SOURCE" in `number_audit.md` is superseded: the value is sourced in the scripts above (which are not among the three files that audit compared against).

### 0.52 (docx limitations: "one slice at 0.52 mask overlap in QC")

**Cannot be reproduced exactly.** The best candidate is Dataset #2 (ds003590) preprocessing QC, `qc/dataset2_full_qc.md`, column "iou identity" (IoU of T2w > 0 with Nissl > 0 on the histology grid under the identity orientation; 248 processed train and validation slices). The statement "one slice at 0.52" does not match it cleanly:
- lowest IoU identity: **0.491** (val slice 2)
- second lowest: **0.515** (train slice 620), which is 0.52 only if rounded half up from three decimals; the underlying value is not stored
- third lowest: 0.540 (train slice 619)

So two slices are at or below 0.52, and the minimum is 0.49, not 0.52. Other values near 0.52 in the same file are not mask overlap at the chosen orientation: they are the flip left-right, rotate-180 or flip up-down hypotheses (e.g. train slices 201-204, 223, 472-479, 486-489 at 0.52x; val slices 27, 28 for flip up-down) and the sample file `qc/dataset2_sample_qc.md` shows 0.523 in the same kind of column.

Checked and ruled out (no value near 0.52): Ahead mask Dice, `outputs/dataset3/dice_coronal_{122017,152017}.csv` (usable slices: median 0.958 and 0.946; minima 0.0 at extent edges and 0.094) and `outputs/dataset3/qc_summary.json` (`dice_median` 0.955, `dice_mean` 0.752; no value in 0.515-0.525; its one 0.529 is an autocorrelation lag value, line 201). Test blocks are not part of the Dataset #2 QC (it covers train and validation only).

Suggested resolution for the author: state "lowest identity-orientation IoU 0.491 (val slice 2); next 0.515 (train slice 620)" or remove the 0.52.

## (c) Maximum epoch per NextBrain fold

All five folds stop at epoch 100; none exceeds it. Planned length is 100 (50 constant + 50 decay); every log declares "/100".

| fold | `history.csv` | `train.log` max epoch | checkpoint files (epoch stored inside each) | `TRAINING_DONE` |
|---|---|---|---|---|
| 1 | 100 rows, epochs 1-100, unique | 100 (100 lines) | `ckpt_best.pt` (53), `ckpt_latest.pt` (100) | epochs 100; best val L1 0.128340 at epoch 53 |
| 2 | 100 rows, 1-100 | 100 (100 lines) | `ckpt_best.pt` (3), `ckpt_latest.pt` (100) | epochs 100; best 0.144129 at epoch 3 |
| 3 | 100 rows, 1-100 | 100 (100 lines) | `ckpt_best.pt` (3), `ckpt_latest.pt` (100) | epochs 100; best 0.137046 at epoch 3 |
| 4 | 100 rows, 1-100 | 100 (100 lines) | `ckpt_best.pt` (4), `ckpt_latest.pt` (100) | epochs 100; best 0.125537 at epoch 4 |
| 5 | 100 rows, 1-100 | `outputs/nextbrain_fold5_he/train.log`: 26 (26 lines, stopped); `runs/fold5/train.log`: 100 (74 lines, epochs 27-100, resumed) | `ckpt_best.pt` (17), `ckpt_final_ep100.pt` (100), `ckpt_latest.pt` (100) | (`runs/fold5/TRAINING_DONE`) epochs 100; best 0.138619 at epoch 17 |

Checkpoint "epoch" values were read from the `.pt` files (`torch.load`, read only). 26 + 74 = 100 for fold 5, matching its `history.csv`.

## (d) Gitignored locations read by `outlier_report.py`

Ignore rules in `.gitignore`: line 5 `results/`, line 115 `/outputs/`. (Line 70 `/results/` was removed in the working tree earlier; that edit is unstaged, and line 5 still ignores `results/`.)

| path read | exists | ignored by | tracked? |
|---|---|---|---|
| `results/eval_table.csv`, `results/epoch_table.csv` | yes | `.gitignore:5` `results/` | **tracked** (force-added in commit 2d46930, tag `2d-eval-v1`); the directory holds 1,200 files on disk, 4 tracked, the rest untracked |
| `paired_diff_tables/long_all.csv` | yes | not ignored | tracked (all 15 files) |
| `outputs/nextbrain_fold3_he/{results.json,baseline_per_slice.json}` | yes | `.gitignore:115` `/outputs/` | **tracked** (force-added earlier, commit d5e1f41; 6 of 19 files tracked) |
| `outputs/nextbrain_fold5_he/score_best.json` | yes | `.gitignore:115` | **tracked** (2 of 20 files: `score_best.json`, `score_final.json`) |
| `outputs/closeout/diagnostics/table{2,3,4}*.csv` | yes (7 files in the directory) | `.gitignore:115` | **untracked** (0 tracked; `README.txt` there says "Untracked; do not commit") |
| `outputs/dataset3/diagnostics/diagnostics_fold{A,B}.json` | yes | `.gitignore:115` | **tracked** (all 23 files in the directory) |

So the premise "gitignored and untracked" holds fully only for `outputs/closeout/diagnostics/` (three CSVs read; they feed the fold 2/3/5 outlier statements). Everything else the script reads is ignored by rule but was force-added and is tracked. `outlier_report.py` and `outlier_report.md` themselves are untracked and uncommitted. All inputs exist locally.
