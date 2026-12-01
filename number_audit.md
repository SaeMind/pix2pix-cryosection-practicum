# Number audit (read-only)

Audited 2026-11-19: `~/Downloads/Manuscript_Draft_v0_corrected.docx` (not edited) and `paper/2d_sections.md`, against `results/eval_table.csv`, `results/epoch_table.csv` and `outputs/closeout/average_row_protocol_basis.md`. Nothing in the repo was modified except this file; no inference or training; the audit script lives in the session scratchpad.

## Rule and method

- **One rounding rule:** round half up (`Decimal.quantize(ROUND_HALF_UP)`) of the stored value to the number of decimals written in the text. Stored values are the 6-decimal values in the two CSV files; `average_row_protocol_basis.md` stores 4 decimals, so its values are compared as written (it is the only one of the three that holds the paired differences and their confidence intervals).
- **Which numbers:** every decimal with 2 or more places (metrics, differences, intervals), every 8-digit seed, and every integer used as a count of slices, blocks, epochs or donors. Not audited as results: physical sizes (0.5 mm), volume dimensions, dates, donor and block IDs, citation identifiers, commit hashes (checked separately), and integers up to 10 used as plain counts (listed as n/a).
- **Verdicts:** match = value reproduced from one of the three named files with matching context; match (other file) = reproduced only from another stored file named in the row (config, split, diagnostics); match (derived) = reproduced by arithmetic on stored values; MISMATCH = conflicts with the stored value under the rule; NO SOURCE = not found in any checked file; n/a = not a result value. Context was matched by keywords (dataset, fold, method, checkpoint, seed) and then reviewed by hand for every number whose automatic context score was weak.
- **Limits:** the matching is automatic plus manual review, not a proof for every sentence; a number could match the right value in the wrong row if the context keywords were ambiguous. Statements about numbers that are not themselves numeric (for example "the lookup is better on all slices") are checked in the claim section below.

## Summary

- 447 numbers audited: 216 in the docx, 231 in `paper/2d_sections.md`.
- Verdict counts: match: 341; match (other file): 49; match (derived): 25; n/a: 25; match (derived, other file): 2; NO SOURCE: 2; MISMATCH (rounding): 2; match (outside the three files): 1.
- **Numeric mismatches: 2, both in `paper/2d_sections.md`, both rounding-rule ties** (the generator formatted a float; the stored 6-decimal value ends in 5 at the next digit): line 69 (Epoch analysis) col 5 `0.1417` should read 0.1418; line 73 (Epoch analysis) `0.0936` should read 0.0937. The docx has no numeric mismatch.
- **Claim-level problems** (the numbers are right but the sentence is stronger than the data): 2 in the docx (section C1); on pre-registration and hash-locking wording (section A) 2 sentences are OVERSTATED (docx Introduction contribution (1); `paper/2d_sections.md` line 38) and 1 is qualified (docx 4.5); the rest are supported.
- Lock files: all 180 hash entries in `LOCK_HASHES.txt` and all 93 in `out/r4m_audit/LOCK_HASHES.txt` still match the files on disk (re-hashed read-only; `out/r4m_audit/LOCK_HASHES.txt` itself has uncommitted edits in git).

## A. Sentences claiming "pre-registered" or "hash-locked"

Evidence: `LOCK_HASHES.txt` (fold 5, ds003590, Ahead, 3D), `out/r4m_audit/LOCK_HASHES.txt` (NextBrain), `DEVIATIONS_FOLD5.md`, `DEVIATIONS_DATASET2.md`, `DEVIATIONS_DATASET3.md`, `ERRATA_DATASET3.md`, `BASIS_NOTE.md`. Lock-file comments quoted are the ones written at hashing time.

| file / location | sentence | verdict | evidence |
|---|---|---|---|
| docx Abstract | "...a retrospective multi-dataset design with pre-registered, hash-locked protocols." | **SUPPORTED for protocols, with a scope caveat** | Protocol documents were hashed before the relevant scoring: NextBrain preregistration (`out/r4m_audit/LOCK_HASHES.txt` line 48, before metadata build, splits or baselines) and addenda (lines 50-98, before any test evaluation); fold 5 (`LOCK_HASHES.txt` line 1, before any fold 5 checkpoint was scored); ds003590 (lines 10-33, 2026-11-12, before scoring); Ahead (lines 70-97, before scoring). The NextBrain protocol changed before training (training addendum 1 line 54 included the flagged blocks; analysis addendum 2 line 56 excluded them) and the fold 5 population conflicts with addendum 2 (`BASIS_NOTE.md`). Fold results and scorers are another matter, see the next rows. |
| docx Intro, contributions (1) | "a pre-registered, hash-locked evaluation across 3 datasets" | **OVERSTATED** | Hash-locking is complete only for fold 5 and Ahead's scorer. NextBrain folds 1-4: training logs, histories, best checkpoints and test results were hashed AFTER the one-time test evaluation, labelled "not a pre-registration" (`out/r4m_audit/LOCK_HASHES.txt` lines 100, 105, 110, 115); the fold 3 evaluation was launched by an unverified process (`HANDOFF_LOG.md`). ds003590: the test scorer was written after the protocol (`DEVIATIONS_DATASET2.md` D1) and its hash and the score files were recorded after scoring (`LOCK_HASHES.txt` line 40). Ahead: smoke test and 1-epoch check ran before their scripts were hashed (`LOCK_HASHES.txt` lines 79, 93; `DEVIATIONS_DATASET3.md` item 2); diagnostics were a second test look (item 3). Suggested wording: protocols hash-declared before scoring for fold 5, ds003590 and Ahead; NextBrain folds 1-4 results hashed after evaluation. |
| docx Abstract | "Only fold 5 was pre-registered as confirmatory." | **SUPPORTED** | `LOCK_HASHES.txt` lines 1-8 (fold 5 scoring lock 2026-11-05T22:53:26Z, before any fold 5 checkpoint was scored; includes `PROTOCOL_FOLD5.md`, `score_fold.py`); `outputs/closeout/results_consolidated.md` marks only fold 5 whole-test best-validation rows CONFIRMATORY. Caveat already disclosed: `PROTOCOL_FOLD5.md` and analysis addendum 2 disagree on the fold 5 population (`BASIS_NOTE.md`). |
| docx 3 Data table | "split and protocol locked" (Ahead) | **SUPPORTED** | `LOCK_HASHES.txt` line 70 (2026-11-13T02:01:46Z, "declared before Dataset #3 scoring; normalization amended before any training"). |
| docx 4.1 | "Dataset #3 (Addendum 1, locked before training)" | **SUPPORTED** | `LOCK_HASHES.txt` line 77: "hashed before any Dataset #3 training" (2026-11-13T04:15:31Z). |
| docx 4.5 | "Protocols are hashed in LOCK_HASHES.txt before scoring; the test split is scored once per checkpoint with sentinels; crashes require a logged deviation; annotated git tags; nothing merged to master." | **MOSTLY SUPPORTED; three qualifications** | Protocols: true for fold 5, ds003590, Ahead in the root file; the NextBrain protocols are in `out/r4m_audit/LOCK_HASHES.txt`, not the root file (the docx names both in section 9). Sentinels exist (`.scored_*`, `test_eval_STARTED*`, `*.STARTED`). The Ahead checkpoints were run a second time in the exploratory diagnostics (`DEVIATIONS_DATASET3.md` item 3), so "scored once" holds for the first-pass scoring only. Tags: `nextbrain-2d-v1`, `dataset2-2d-v1`, `dataset2-ext-v1`, `dataset3-v1` are annotated tag objects (`git for-each-ref`); the later `2d-eval-v1` is lightweight. Master: HEAD is not an ancestor of master and `git log master..HEAD` lists 55 commits, so nothing here was merged. |
| docx 9, Appendix A | "folds 1, 2, 4 hashes recorded after evaluation"; "Fold 3 evaluation was launched by an unverified process; its hashes were recorded after the fact"; "Dataset #2 ... hash recorded after scoring"; "smoke-test script ran before its hash was appended" | **SUPPORTED (section 9 sentence omits fold 3, Appendix A covers it)** | `out/r4m_audit/LOCK_HASHES.txt` lines 100-115 (folds 3, 1, 2, 4 all "AFTER the one-time test evaluation"); `HANDOFF_LOG.md` gate d; `LOCK_HASHES.txt` line 40; `DEVIATIONS_DATASET3.md` item 2. |
| docx Appendix A | "Dataset #3 R2* normalization was amended before locking ... the first draft was never locked." | **SUPPORTED** | `LOCK_HASHES.txt` line 70 ("normalization amended before any training"); `PROTOCOL_DATASET3.md` "Normalization (amended before any training)". |
| md line 38 | "Protocols, splits and scripts for ds003590 and Ahead were hashed in LOCK_HASHES.txt before scoring; each checkpoint was scored on test once (sentinel files)." | **OVERSTATED (two points)** | (1) ds003590: protocol, split, loader, baselines and checkpoints were hashed before scoring (lines 10-33), but the test scorer `scripts/dataset2_score_test.py` was hashed after scoring (line 40; `DEVIATIONS_DATASET2.md` D1). (2) Ahead checkpoints were evaluated a second time in the exploratory diagnostics (`DEVIATIONS_DATASET3.md` item 3), which the sentence and its list of exceptions do not mention. Ahead's smoke test also ran before its script was hashed (item 2). |
| md line 38 | "Each protocol declares that its split was never revised after test results were seen [VERIFY against git history]." | **SUPPORTED as a statement about the documents (still [VERIFY] for history)** | `CLAUDE.md`, `PROTOCOL_DATASET2.md`, `PROTOCOL_DATASET3.md` state it. All 273 lock entries re-hash to the current files, which is consistent with unchanged splits (`splits/dataset2_split.json`, `splits/dataset3_split.json`, `splits/nextbrain_fold5.json` are locked entries), but this does not show what was run before locking. |
| md line 38 | "for NextBrain folds 1-4 the checkpoint and result hashes were recorded after the one-time test evaluation and the fold 3 evaluation was launched by an unverified process; NextBrain fold 5 training was interrupted at epoch 26 and resumed" | **SUPPORTED** | `out/r4m_audit/LOCK_HASHES.txt` lines 100-115; `HANDOFF_LOG.md`; `DEVIATIONS_FOLD5.md`, `runs/fold5/TRAINING_DONE` ("resumed from epoch 26"). |
| md line 59 | "...was fixed as the confirmatory endpoint before scoring (`PROTOCOL_FOLD5.md`)" | **SUPPORTED** | `LOCK_HASHES.txt` lines 1-8 (lock written 2026-11-05T22:53:26Z, scores recorded later: line 17 "fold 5 score files: recorded after scoring; not a pre-registration"). |
| md line 106 | "only the fold 5 comparison against the lookup was a pre-specified confirmatory endpoint" | **SUPPORTED** | same as above. |

## C1. Claim-level findings on numbers that individually match

| location | statement | finding | evidence |
|---|---|---|---|
| docx Abstract | "Pix2Pix did not beat the lookup on any of 92 test slices, for three seeds or for exploratory snapshots up to 1,000 epochs" | QUALIFIED: true for the 3 final-epoch checkpoints and the extension epochs 200/500/1000 (0 of 92 slices below the lookup each); not true for the best-validation checkpoint of seed 20261112 (2 of 92 slices below) | `results/eval_table.csv` column `n_slices_pix2pix_L1_below_lookup`, ds003590 seed 20261112 best. The corrected 6.2 says this; the abstract does not. |
| docx 6.4 | "SSIM 0.08 to 0.20 throughout" | PARTLY WRONG: Pix2Pix and lookup SSIM range 0.0825 to 0.2018; the Ahead mean-image SSIM in fold B is 0.2272 | `results/eval_table.csv` Ahead rows |

Not found wrong: all other numeric claims in section 6.4 (Pearson r ranges, oracle-calibrated L1 ranges, 336 to 356 of 359, 138 / 169 / 370 and 176 / 215 / 216 of 384) reproduce from `eval_table.csv` and `outputs/dataset3/diagnostics/diagnostics_fold{A,B}.json`.

## B. Number-by-number table

location = docx: section / paragraph or table row and column; md: line number and section. `n/a` rows are not result values.

### B1. Manuscript_Draft_v0_corrected.docx

| location | number in text | source file value | match / mismatch |
|---|---|---|---|
| Abstract [DRAFT] / para 3 | 0.1428 | eval_table.csv line 72: NextBrain fold 1-5 / protocol basis (fold 4 excl. flagged; others whole) / Pix2Pix / best / seed 1234 [L1]; stored 0.142812 -> half-up 0.1428 | match |
| Abstract [DRAFT] / para 3 | 0.1547 | eval_table.csv line 73: NextBrain fold 1-5 / protocol basis (fold 4 excl. flagged; others whole) / Lookup (gray-level LUT) / n/a / seed - [L1]; stored 0.154660 -> half-up 0.1547 | match |
| Abstract [DRAFT] / para 3 | -0.0118 | DERIVED Pix2Pix minus lookup L1, eval_table NextBrain fold 1-5 protocol basis (fold 4 excl. flagged; others whole) best seed 1234; stored -0.011848 -> half-up -0.0118 | match (derived) |
| Abstract [DRAFT] / para 3 | -0.0347 | average_row_protocol_basis.md line 18: / **mean, n = 5 donors** / - / - / - / - / **0.1428 / 0.4601; stored -0.0347 -> half-up -0.0347 | match |
| Abstract [DRAFT] / para 3 | +0.0055 | average_row_protocol_basis.md line 18: / **mean, n = 5 donors** / - / - / - / - / **0.1428 / 0.4601; stored 0.0055 -> half-up 0.0055 | match |
| Abstract [DRAFT] / para 3 | -0.0543 | average_row_protocol_basis.md line 17: / 5 / EX9-19 / whole / 1077 / 48 / 0.1541 / 0.4953 / 13.24 /; stored -0.0543 -> half-up -0.0543 | match |
| Abstract [DRAFT] / para 3 | -0.0615 | average_row_protocol_basis.md line 17: / 5 / EX9-19 / whole / 1077 / 48 / 0.1541 / 0.4953 / 13.24 /; stored -0.0615 -> half-up -0.0615 | match |
| Abstract [DRAFT] / para 3 | -0.0452 | average_row_protocol_basis.md line 17: / 5 / EX9-19 / whole / 1077 / 48 / 0.1541 / 0.4953 / 13.24 /; stored -0.0452 -> half-up -0.0452 | match |
| Abstract [DRAFT] / para 3 | 1,000 | eval_table.csv line 55: ds003590 fold - / pooled (both test blocks) / Pix2Pix / extension ep1000 (exploratory) / seed 20261111 [epoch]; stored 1000 | match |
| Abstract [DRAFT] / para 3 | 0.2635 | eval_table.csv line 60: Ahead fold A / whole / Pix2Pix / final / seed 20261117 [L1]; stored 0.263497 -> half-up 0.2635 | match |
| Abstract [DRAFT] / para 3 | 0.2647 | eval_table.csv line 59: Ahead fold A / whole / Pix2Pix / final / seed 20261116 [L1]; stored 0.264701 -> half-up 0.2647 | match |
| Abstract [DRAFT] / para 3 | 0.3375 | epoch_table.csv line 17: Ahead / donor 152017 (trained on 122017) / fold A seed 20261115 / final checkpoint [test_L1_lookup_whole]; stored 0.337503 -> half-up 0.3375 | match |
| Abstract [DRAFT] / para 3 | 0.1372 | eval_table.csv line 68: Ahead fold B / whole / Pix2Pix / final / seed 20261117 [L1]; stored 0.137213 -> half-up 0.1372 | match |
| Abstract [DRAFT] / para 3 | 0.1665 | eval_table.csv line 66: Ahead fold B / whole / Pix2Pix / final / seed 20261115 [L1]; stored 0.166493 -> half-up 0.1665 | match |
| Abstract [DRAFT] / para 3 | 0.1635 | eval_table.csv line 64: Ahead fold B / whole / Lookup (gray-level LUT) / n/a (fit on training donor) / seed - [L1]; stored 0.163516 -> half-up 0.1635 | match |
| Abstract [DRAFT] / para 3 | 0.0293 | eval_table.csv Ahead fold B final L1: 0.166493 - 0.137213 = 0.029280 -> 0.0293 | match (derived) |
| Abstract [DRAFT] / para 3 | 0.0043 | max-min of oracle-calibrated final-epoch L1, fold B (diagnostics_foldB.json): 0.004295 -> 0.0043 | match (derived, other file) |
| 2 Related Work [PLANNED] / para 9 | 2104.14873 | identifier or year, not a result value | n/a |
| 3 Data [DRAFT] / table 1 row 2 col 6 | 5 | small count (seeds, folds, donors, layers); checked by reading, not by value match | n/a |
| 3 Data [DRAFT] / para 10 | 4 | small count (seeds, folds, donors, layers); checked by reading, not by value match | n/a |
| 3 Data [DRAFT] / para 10 | 2017 | identifier or year, not a result value | n/a |
| 4 Methods / para 12 | 0.999 | configs/nextbrain_fold5_he.json beta2 = 0.999 | match (other file) |
| 4 Methods / para 12 | 0.02 | initialization gain 0.02 is not in any checked file (PyTorch default; not read) | NO SOURCE |
| 4 Methods / para 12 | 100 | eval_table.csv line 23: NextBrain fold 5 / whole / Pix2Pix / final / seed 1234 [epoch]; stored 100 | match |
| 4 Methods / para 12 | 100 | eval_table.csv line 23: NextBrain fold 5 / whole / Pix2Pix / final / seed 1234 [epoch]; stored 100 | match |
| 4 Methods / para 12 | 20261111 | eval_table.csv line 29: ds003590 fold - / pooled (both test blocks) / Pix2Pix / final / seed 20261111 [seed]; stored 20261111 | match |
| 4 Methods / para 12 | 20261112 | eval_table.csv line 35: ds003590 fold - / pooled (both test blocks) / Pix2Pix / final / seed 20261112 [seed]; stored 20261112 | match |
| 4 Methods / para 12 | 20261113 | eval_table.csv line 41: ds003590 fold - / pooled (both test blocks) / Pix2Pix / final / seed 20261113 [seed]; stored 20261113 | match |
| 4 Methods / para 14 | 20261111 | eval_table.csv line 29: ds003590 fold - / pooled (both test blocks) / Pix2Pix / final / seed 20261111 [seed]; stored 20261111 | match |
| 4 Methods / para 14 | 7 | splits/dataset2_split.json n_blocks = 7 | match (other file) |
| 4 Methods / para 14 | 226 | splits/dataset2_split.json grid_slices.train = 226 | match (other file) |
| 4 Methods / para 14 | 20261114 | splits/dataset3_split.json seed = 20261114 | match (other file) |
| 4 Methods / para 16 | 20261111 | eval_table.csv line 53: ds003590 fold - / pooled (both test blocks) / Pix2Pix / extension ep200 (exploratory) / seed 20261111 [seed]; stored 20261111 | match |
| 5 Evaluation Protocol [DRAFT] / para 19 | 2 | small count (seeds, folds, donors, layers); checked by reading, not by value match | n/a |
| 5 Evaluation Protocol [DRAFT] / para 21 | 1,077 | eval_table.csv line 17: NextBrain fold 5 / whole / Pix2Pix / best / seed 1234 [n_slices]; stored 1077 | match |
| 5 Evaluation Protocol [DRAFT] / para 21 | 48 | eval_table.csv line 17: NextBrain fold 5 / whole / Pix2Pix / best / seed 1234 [n_blocks]; stored 48 | match |
| 5 Evaluation Protocol [DRAFT] / para 21 | 1,043 | eval_table.csv line 20: NextBrain fold 5 / excl_flagged / Pix2Pix / best / seed 1234 [n_slices]; stored 1043 | match |
| 5 Evaluation Protocol [DRAFT] / para 21 | 47 | eval_table.csv line 20: NextBrain fold 5 / excl_flagged / Pix2Pix / best / seed 1234 [n_blocks]; stored 47 | match |
| 6.1 NextBrain [DRAFT] / table 2 row 2 col 3 | 0.1493 | eval_table.csv line 2: NextBrain fold 1 / whole / Pix2Pix / best / seed 1234 [L1]; stored 0.149281 -> half-up 0.1493 | match |
| 6.1 NextBrain [DRAFT] / table 2 row 2 col 3 | 0.4102 | eval_table.csv line 2: NextBrain fold 1 / whole / Pix2Pix / best / seed 1234 [SSIM]; stored 0.410243 -> half-up 0.4102 | match |
| 6.1 NextBrain [DRAFT] / table 2 row 2 col 3 | 12.96 | eval_table.csv line 2: NextBrain fold 1 / whole / Pix2Pix / best / seed 1234 [PSNR_dB]; stored 12.960214 -> half-up 12.96 | match |
| 6.1 NextBrain [DRAFT] / table 2 row 2 col 4 | 0.1501 | eval_table.csv line 3: NextBrain fold 1 / whole / Lookup (gray-level LUT) / n/a (fit on training donors) / seed - [L1]; stored 0.150117 -> half-up 0.1501 | match |
| 6.1 NextBrain [DRAFT] / table 2 row 2 col 4 | 0.4489 | eval_table.csv line 3: NextBrain fold 1 / whole / Lookup (gray-level LUT) / n/a (fit on training donors) / seed - [SSIM]; stored 0.448934 -> half-up 0.4489 | match |
| 6.1 NextBrain [DRAFT] / table 2 row 2 col 4 | 13.60 | eval_table.csv line 3: NextBrain fold 1 / whole / Lookup (gray-level LUT) / n/a (fit on training donors) / seed - [PSNR_dB]; stored 13.598401 -> half-up 13.60 | match |
| 6.1 NextBrain [DRAFT] / table 2 row 2 col 5 | 0.2619 | eval_table.csv line 4: NextBrain fold 1 / whole / Mean image / n/a (fit on training donors) / seed - [L1]; stored 0.261884 -> half-up 0.2619 | match |
| 6.1 NextBrain [DRAFT] / table 2 row 2 col 5 | 0.2370 | eval_table.csv line 4: NextBrain fold 1 / whole / Mean image / n/a (fit on training donors) / seed - [SSIM]; stored 0.236980 -> half-up 0.2370 | match |
| 6.1 NextBrain [DRAFT] / table 2 row 2 col 5 | 10.06 | eval_table.csv line 4: NextBrain fold 1 / whole / Mean image / n/a (fit on training donors) / seed - [PSNR_dB]; stored 10.059660 -> half-up 10.06 | match |
| 6.1 NextBrain [DRAFT] / table 2 row 3 col 3 | 0.1239 | eval_table.csv line 5: NextBrain fold 2 / whole / Pix2Pix / best / seed 1234 [L1]; stored 0.123945 -> half-up 0.1239 | match |
| 6.1 NextBrain [DRAFT] / table 2 row 3 col 3 | 0.4935 | eval_table.csv line 5: NextBrain fold 2 / whole / Pix2Pix / best / seed 1234 [SSIM]; stored 0.493528 -> half-up 0.4935 | match |
| 6.1 NextBrain [DRAFT] / table 2 row 3 col 3 | 14.12 | eval_table.csv line 5: NextBrain fold 2 / whole / Pix2Pix / best / seed 1234 [PSNR_dB]; stored 14.123243 -> half-up 14.12 | match |
| 6.1 NextBrain [DRAFT] / table 2 row 3 col 4 | 0.1352 | eval_table.csv line 6: NextBrain fold 2 / whole / Lookup (gray-level LUT) / n/a (fit on training donors) / seed - [L1]; stored 0.135151 -> half-up 0.1352 | match |
| 6.1 NextBrain [DRAFT] / table 2 row 3 col 4 | 0.5218 | eval_table.csv line 6: NextBrain fold 2 / whole / Lookup (gray-level LUT) / n/a (fit on training donors) / seed - [SSIM]; stored 0.521755 -> half-up 0.5218 | match |
| 6.1 NextBrain [DRAFT] / table 2 row 3 col 4 | 15.23 | eval_table.csv line 6: NextBrain fold 2 / whole / Lookup (gray-level LUT) / n/a (fit on training donors) / seed - [PSNR_dB]; stored 15.226530 -> half-up 15.23 | match |
| 6.1 NextBrain [DRAFT] / table 2 row 3 col 5 | 0.3007 | eval_table.csv line 7: NextBrain fold 2 / whole / Mean image / n/a (fit on training donors) / seed - [L1]; stored 0.300735 -> half-up 0.3007 | match |
| 6.1 NextBrain [DRAFT] / table 2 row 3 col 5 | 0.2836 | eval_table.csv line 7: NextBrain fold 2 / whole / Mean image / n/a (fit on training donors) / seed - [SSIM]; stored 0.283563 -> half-up 0.2836 | match |
| 6.1 NextBrain [DRAFT] / table 2 row 3 col 5 | 9.17 | eval_table.csv line 7: NextBrain fold 2 / whole / Mean image / n/a (fit on training donors) / seed - [PSNR_dB]; stored 9.173860 -> half-up 9.17 | match |
| 6.1 NextBrain [DRAFT] / table 2 row 4 col 3 | 0.1380 | eval_table.csv line 8: NextBrain fold 3 / whole / Pix2Pix / best / seed 1234 [L1]; stored 0.138047 -> half-up 0.1380 | match |
| 6.1 NextBrain [DRAFT] / table 2 row 4 col 3 | 0.4766 | eval_table.csv line 8: NextBrain fold 3 / whole / Pix2Pix / best / seed 1234 [SSIM]; stored 0.476624 -> half-up 0.4766 | match |
| 6.1 NextBrain [DRAFT] / table 2 row 4 col 3 | 13.64 | eval_table.csv line 8: NextBrain fold 3 / whole / Pix2Pix / best / seed 1234 [PSNR_dB]; stored 13.639421 -> half-up 13.64 | match |
| 6.1 NextBrain [DRAFT] / table 2 row 4 col 4 | 0.1237 | eval_table.csv line 9: NextBrain fold 3 / whole / Lookup (gray-level LUT) / n/a (fit on training donors) / seed - [L1]; stored 0.123652 -> half-up 0.1237 | match |
| 6.1 NextBrain [DRAFT] / table 2 row 4 col 4 | 0.5195 | eval_table.csv line 9: NextBrain fold 3 / whole / Lookup (gray-level LUT) / n/a (fit on training donors) / seed - [SSIM]; stored 0.519536 -> half-up 0.5195 | match |
| 6.1 NextBrain [DRAFT] / table 2 row 4 col 4 | 14.81 | eval_table.csv line 9: NextBrain fold 3 / whole / Lookup (gray-level LUT) / n/a (fit on training donors) / seed - [PSNR_dB]; stored 14.809763 -> half-up 14.81 | match |
| 6.1 NextBrain [DRAFT] / table 2 row 4 col 5 | 0.2475 | eval_table.csv line 10: NextBrain fold 3 / whole / Mean image / n/a (fit on training donors) / seed - [L1]; stored 0.247499 -> half-up 0.2475 | match |
| 6.1 NextBrain [DRAFT] / table 2 row 4 col 5 | 0.2951 | eval_table.csv line 10: NextBrain fold 3 / whole / Mean image / n/a (fit on training donors) / seed - [SSIM]; stored 0.295097 -> half-up 0.2951 | match |
| 6.1 NextBrain [DRAFT] / table 2 row 4 col 5 | 10.35 | eval_table.csv line 10: NextBrain fold 3 / whole / Mean image / n/a (fit on training donors) / seed - [PSNR_dB]; stored 10.354831 -> half-up 10.35 | match |
| 6.1 NextBrain [DRAFT] / table 2 row 5 col 3 | 0.1487 | eval_table.csv line 14: NextBrain fold 4 / excl_flagged / Pix2Pix / best / seed 1234 [L1]; stored 0.148730 -> half-up 0.1487 | match |
| 6.1 NextBrain [DRAFT] / table 2 row 5 col 3 | 0.4249 | eval_table.csv line 14: NextBrain fold 4 / excl_flagged / Pix2Pix / best / seed 1234 [SSIM]; stored 0.424922 -> half-up 0.4249 | match |
| 6.1 NextBrain [DRAFT] / table 2 row 5 col 3 | 12.68 | eval_table.csv line 14: NextBrain fold 4 / excl_flagged / Pix2Pix / best / seed 1234 [PSNR_dB]; stored 12.682338 -> half-up 12.68 | match |
| 6.1 NextBrain [DRAFT] / table 2 row 5 col 4 | 0.1560 | eval_table.csv line 15: NextBrain fold 4 / excl_flagged / Lookup (gray-level LUT) / n/a (fit on training donors) / seed - [L1]; stored 0.156017 -> half-up 0.1560 | match |
| 6.1 NextBrain [DRAFT] / table 2 row 5 col 4 | 0.4432 | eval_table.csv line 15: NextBrain fold 4 / excl_flagged / Lookup (gray-level LUT) / n/a (fit on training donors) / seed - [SSIM]; stored 0.443196 -> half-up 0.4432 | match |
| 6.1 NextBrain [DRAFT] / table 2 row 5 col 4 | 13.03 | eval_table.csv line 15: NextBrain fold 4 / excl_flagged / Lookup (gray-level LUT) / n/a (fit on training donors) / seed - [PSNR_dB]; stored 13.034009 -> half-up 13.03 | match |
| 6.1 NextBrain [DRAFT] / table 2 row 5 col 5 | 0.2632 | eval_table.csv line 16: NextBrain fold 4 / excl_flagged / Mean image / n/a (fit on training donors) / seed - [L1]; stored 0.263200 -> half-up 0.2632 | match |
| 6.1 NextBrain [DRAFT] / table 2 row 5 col 5 | 0.2594 | eval_table.csv line 16: NextBrain fold 4 / excl_flagged / Mean image / n/a (fit on training donors) / seed - [SSIM]; stored 0.259397 -> half-up 0.2594 | match |
| 6.1 NextBrain [DRAFT] / table 2 row 5 col 5 | 10.01 | eval_table.csv line 16: NextBrain fold 4 / excl_flagged / Mean image / n/a (fit on training donors) / seed - [PSNR_dB]; stored 10.013836 -> half-up 10.01 | match |
| 6.1 NextBrain [DRAFT] / table 2 row 6 col 1 | 1,077 | eval_table.csv line 17: NextBrain fold 5 / whole / Pix2Pix / best / seed 1234 [n_slices]; stored 1077 | match |
| 6.1 NextBrain [DRAFT] / table 2 row 6 col 3 | 0.1541 | eval_table.csv line 17: NextBrain fold 5 / whole / Pix2Pix / best / seed 1234 [L1]; stored 0.154056 -> half-up 0.1541 | match |
| 6.1 NextBrain [DRAFT] / table 2 row 6 col 3 | 0.4953 | eval_table.csv line 17: NextBrain fold 5 / whole / Pix2Pix / best / seed 1234 [SSIM]; stored 0.495306 -> half-up 0.4953 | match |
| 6.1 NextBrain [DRAFT] / table 2 row 6 col 3 | 13.24 | eval_table.csv line 17: NextBrain fold 5 / whole / Pix2Pix / best / seed 1234 [PSNR_dB]; stored 13.244029 -> half-up 13.24 | match |
| 6.1 NextBrain [DRAFT] / table 2 row 6 col 4 | 0.2084 | eval_table.csv line 18: NextBrain fold 5 / whole / Lookup (gray-level LUT) / n/a (fit on training donors) / seed - [L1]; stored 0.208364 -> half-up 0.2084 | match |
| 6.1 NextBrain [DRAFT] / table 2 row 6 col 4 | 0.4584 | eval_table.csv line 18: NextBrain fold 5 / whole / Lookup (gray-level LUT) / n/a (fit on training donors) / seed - [SSIM]; stored 0.458397 -> half-up 0.4584 | match |
| 6.1 NextBrain [DRAFT] / table 2 row 6 col 4 | 12.33 | eval_table.csv line 18: NextBrain fold 5 / whole / Lookup (gray-level LUT) / n/a (fit on training donors) / seed - [PSNR_dB]; stored 12.328666 -> half-up 12.33 | match |
| 6.1 NextBrain [DRAFT] / table 2 row 6 col 5 | 0.2930 | eval_table.csv line 19: NextBrain fold 5 / whole / Mean image / n/a (fit on training donors) / seed - [L1]; stored 0.292990 -> half-up 0.2930 | match |
| 6.1 NextBrain [DRAFT] / table 2 row 6 col 5 | 0.3252 | eval_table.csv line 19: NextBrain fold 5 / whole / Mean image / n/a (fit on training donors) / seed - [SSIM]; stored 0.325202 -> half-up 0.3252 | match |
| 6.1 NextBrain [DRAFT] / table 2 row 6 col 5 | 9.66 | eval_table.csv line 19: NextBrain fold 5 / whole / Mean image / n/a (fit on training donors) / seed - [PSNR_dB]; stored 9.655477 -> half-up 9.66 | match |
| 6.1 NextBrain [DRAFT] / table 2 row 7 col 3 | 0.1428 | eval_table.csv line 72: NextBrain fold 1-5 / protocol basis (fold 4 excl. flagged; others whole) / Pix2Pix / best / seed 1234 [L1]; stored 0.142812 -> half-up 0.1428 | match |
| 6.1 NextBrain [DRAFT] / table 2 row 7 col 3 | 0.4601 | eval_table.csv line 72: NextBrain fold 1-5 / protocol basis (fold 4 excl. flagged; others whole) / Pix2Pix / best / seed 1234 [SSIM]; stored 0.460125 -> half-up 0.4601 | match |
| 6.1 NextBrain [DRAFT] / table 2 row 7 col 3 | 13.33 | eval_table.csv line 72: NextBrain fold 1-5 / protocol basis (fold 4 excl. flagged; others whole) / Pix2Pix / best / seed 1234 [PSNR_dB]; stored 13.329849 -> half-up 13.33 | match |
| 6.1 NextBrain [DRAFT] / table 2 row 7 col 4 | 0.1547 | eval_table.csv line 73: NextBrain fold 1-5 / protocol basis (fold 4 excl. flagged; others whole) / Lookup (gray-level LUT) / n/a / seed - [L1]; stored 0.154660 -> half-up 0.1547 | match |
| 6.1 NextBrain [DRAFT] / table 2 row 7 col 4 | 0.4784 | eval_table.csv line 73: NextBrain fold 1-5 / protocol basis (fold 4 excl. flagged; others whole) / Lookup (gray-level LUT) / n/a / seed - [SSIM]; stored 0.478363 -> half-up 0.4784 | match |
| 6.1 NextBrain [DRAFT] / table 2 row 7 col 4 | 13.80 | eval_table.csv line 73: NextBrain fold 1-5 / protocol basis (fold 4 excl. flagged; others whole) / Lookup (gray-level LUT) / n/a / seed - [PSNR_dB]; stored 13.799474 -> half-up 13.80 | match |
| 6.1 NextBrain [DRAFT] / table 2 row 7 col 5 | 0.2733 | eval_table.csv line 74: NextBrain fold 1-5 / protocol basis (fold 4 excl. flagged; others whole) / Mean image / n/a / seed - [L1]; stored 0.273262 -> half-up 0.2733 | match |
| 6.1 NextBrain [DRAFT] / table 2 row 7 col 5 | 0.2800 | eval_table.csv line 74: NextBrain fold 1-5 / protocol basis (fold 4 excl. flagged; others whole) / Mean image / n/a / seed - [SSIM]; stored 0.280048 -> half-up 0.2800 | match |
| 6.1 NextBrain [DRAFT] / table 2 row 7 col 5 | 9.85 | eval_table.csv line 74: NextBrain fold 1-5 / protocol basis (fold 4 excl. flagged; others whole) / Mean image / n/a / seed - [PSNR_dB]; stored 9.851533 -> half-up 9.85 | match |
| 6.1 NextBrain [DRAFT] / para 23 | 956 | eval_table.csv line 14: NextBrain fold 4 / excl_flagged / Pix2Pix / best / seed 1234 [n_slices]; stored 956 | match |
| 6.1 NextBrain [DRAFT] / para 23 | 1,077 | eval_table.csv line 17: NextBrain fold 5 / whole / Pix2Pix / best / seed 1234 [n_slices]; stored 1077 | match |
| 6.1 NextBrain [DRAFT] / para 23 | 48 | eval_table.csv line 17: NextBrain fold 5 / whole / Pix2Pix / best / seed 1234 [n_blocks]; stored 48 | match |
| 6.1 NextBrain [DRAFT] / para 23 | 1,043 | eval_table.csv line 20: NextBrain fold 5 / excl_flagged / Pix2Pix / best / seed 1234 [n_slices]; stored 1043 | match |
| 6.1 NextBrain [DRAFT] / para 23 | 47 | eval_table.csv line 20: NextBrain fold 5 / excl_flagged / Pix2Pix / best / seed 1234 [n_blocks]; stored 47 | match |
| 6.1 NextBrain [DRAFT] / para 23 | 0.1593 | eval_table.csv line 11: NextBrain fold 4 / whole / Pix2Pix / best / seed 1234 [L1]; stored 0.159257 -> half-up 0.1593 | match |
| 6.1 NextBrain [DRAFT] / para 23 | 0.4104 | eval_table.csv line 11: NextBrain fold 4 / whole / Pix2Pix / best / seed 1234 [SSIM]; stored 0.410417 -> half-up 0.4104 | match |
| 6.1 NextBrain [DRAFT] / para 23 | 12.44 | eval_table.csv line 11: NextBrain fold 4 / whole / Pix2Pix / best / seed 1234 [PSNR_dB]; stored 12.438910 -> half-up 12.44 | match |
| 6.1 NextBrain [DRAFT] / para 23 | 0.1701 | eval_table.csv line 12: NextBrain fold 4 / whole / Lookup (gray-level LUT) / n/a (fit on training donors) / seed - [L1]; stored 0.170147 -> half-up 0.1701 | match |
| 6.1 NextBrain [DRAFT] / para 23 | 0.4258 | eval_table.csv line 12: NextBrain fold 4 / whole / Lookup (gray-level LUT) / n/a (fit on training donors) / seed - [SSIM]; stored 0.425802 -> half-up 0.4258 | match |
| 6.1 NextBrain [DRAFT] / para 23 | 12.73 | eval_table.csv line 12: NextBrain fold 4 / whole / Lookup (gray-level LUT) / n/a (fit on training donors) / seed - [PSNR_dB]; stored 12.725440 -> half-up 12.73 | match |
| 6.1 NextBrain [DRAFT] / para 23 | 0.2581 | eval_table.csv line 13: NextBrain fold 4 / whole / Mean image / n/a (fit on training donors) / seed - [L1]; stored 0.258099 -> half-up 0.2581 | match |
| 6.1 NextBrain [DRAFT] / para 23 | 0.2539 | eval_table.csv line 13: NextBrain fold 4 / whole / Mean image / n/a (fit on training donors) / seed - [SSIM]; stored 0.253874 -> half-up 0.2539 | match |
| 6.1 NextBrain [DRAFT] / para 23 | 10.24 | eval_table.csv line 13: NextBrain fold 4 / whole / Mean image / n/a (fit on training donors) / seed - [PSNR_dB]; stored 10.244851 -> half-up 10.24 | match |
| 6.1 NextBrain [DRAFT] / para 23 | -0.0008 | DERIVED Pix2Pix minus lookup L1, eval_table NextBrain fold 1 whole best seed 1234; stored -0.000836 -> half-up -0.0008 | match (derived) |
| 6.1 NextBrain [DRAFT] / para 23 | -0.0112 | DERIVED Pix2Pix minus lookup L1, eval_table NextBrain fold 2 whole best seed 1234; stored -0.011206 -> half-up -0.0112 | match (derived) |
| 6.1 NextBrain [DRAFT] / para 23 | +0.0144 | DERIVED Pix2Pix minus lookup L1, eval_table NextBrain fold 3 whole best seed 1234; stored 0.014395 -> half-up 0.0144 | match (derived) |
| 6.1 NextBrain [DRAFT] / para 23 | -0.0073 | DERIVED Pix2Pix minus lookup L1, eval_table NextBrain fold 4 excl_flagged best seed 1234; stored -0.007287 -> half-up -0.0073 | match (derived) |
| 6.1 NextBrain [DRAFT] / para 23 | -0.0109 | DERIVED Pix2Pix minus lookup L1, eval_table NextBrain fold 4 whole best seed 1234; stored -0.010890 -> half-up -0.0109 | match (derived) |
| 6.1 NextBrain [DRAFT] / para 23 | -0.0543 | DERIVED Pix2Pix minus lookup L1, eval_table NextBrain fold 5 whole best seed 1234; stored -0.054308 -> half-up -0.0543 | match (derived) |
| 6.1 NextBrain [DRAFT] / para 23 | -0.0615 | average_row_protocol_basis.md line 17: / 5 / EX9-19 / whole / 1077 / 48 / 0.1541 / 0.4953 / 13.24 /; stored -0.0615 -> half-up -0.0615 | match |
| 6.1 NextBrain [DRAFT] / para 23 | -0.0452 | average_row_protocol_basis.md line 17: / 5 / EX9-19 / whole / 1077 / 48 / 0.1541 / 0.4953 / 13.24 /; stored -0.0452 -> half-up -0.0452 | match |
| 6.1 NextBrain [DRAFT] / para 23 | -0.0118 | DERIVED Pix2Pix minus lookup L1, eval_table NextBrain fold 1-5 protocol basis (fold 4 excl. flagged; others whole) best seed 1234; stored -0.011848 -> half-up -0.0118 | match (derived) |
| 6.1 NextBrain [DRAFT] / para 23 | -0.0347 | average_row_protocol_basis.md line 18: / **mean, n = 5 donors** / - / - / - / - / **0.1428 / 0.4601; stored -0.0347 -> half-up -0.0347 | match |
| 6.1 NextBrain [DRAFT] / para 23 | +0.0055 | average_row_protocol_basis.md line 18: / **mean, n = 5 donors** / - / - / - / - / **0.1428 / 0.4601; stored 0.0055 -> half-up 0.0055 | match |
| 6.1 NextBrain [DRAFT] / para 23 | -0.0126 | DERIVED Pix2Pix minus lookup L1, eval_table NextBrain fold 1-5 all whole best seed 1234; stored -0.012569 -> half-up -0.0126 | match (derived) |
| 6.1 NextBrain [DRAFT] / para 23 | -0.0350 | average_row_protocol_basis.md line 53: / whole / -0.0126 / [-0.0350, +0.0049] /; stored -0.0350 -> half-up -0.0350 | match |
| 6.1 NextBrain [DRAFT] / para 23 | +0.0049 | average_row_protocol_basis.md line 53: / whole / -0.0126 / [-0.0350, +0.0049] /; stored 0.0049 -> half-up 0.0049 | match |
| 6.1 NextBrain [DRAFT] / para 23 | -0.0125 | average_row_protocol_basis.md line 54: / excluding / -0.0125 / [-0.0366, +0.0055] /; stored -0.0125 -> half-up -0.0125 | match |
| 6.1 NextBrain [DRAFT] / para 23 | -0.0366 | average_row_protocol_basis.md line 54: / excluding / -0.0125 / [-0.0366, +0.0055] /; stored -0.0366 -> half-up -0.0366 | match |
| 6.1 NextBrain [DRAFT] / para 23 | +0.0055 | average_row_protocol_basis.md line 54: / excluding / -0.0125 / [-0.0366, +0.0055] /; stored 0.0055 -> half-up 0.0055 | match |
| 6.2 Dataset #2 [DRAFT] / para 24 | 92 | eval_table.csv line 29: ds003590 fold - / pooled (both test blocks) / Pix2Pix / final / seed 20261111 [n_slices]; stored 92 | match |
| 6.2 Dataset #2 [DRAFT] / table 3 row 2 col 2 | 0.0664 | eval_table.csv line 48: ds003590 fold - / axis-2 slices 96-152 / Lookup (gray-level LUT) / n/a (fit on training slices) / seed - [L1]; stored 0.066386 -> half-up 0.0664 | match |
| 6.2 Dataset #2 [DRAFT] / table 3 row 2 col 3 | 0.0869 | eval_table.csv line 49: ds003590 fold - / axis-2 slices 378-434 / Lookup (gray-level LUT) / n/a (fit on training slices) / seed - [L1]; stored 0.086912 -> half-up 0.0869 | match |
| 6.2 Dataset #2 [DRAFT] / table 3 row 2 col 4 | 0.0755 | eval_table.csv line 47: ds003590 fold - / pooled (both test blocks) / Lookup (gray-level LUT) / n/a (fit on training slices) / seed - [L1]; stored 0.075534 -> half-up 0.0755 | match |
| 6.2 Dataset #2 [DRAFT] / table 3 row 3 col 2 | 0.1169 | eval_table.csv line 51: ds003590 fold - / axis-2 slices 96-152 / Mean image / n/a (fit on training slices) / seed - [L1]; stored 0.116887 -> half-up 0.1169 | match |
| 6.2 Dataset #2 [DRAFT] / table 3 row 3 col 3 | 0.2220 | eval_table.csv line 52: ds003590 fold - / axis-2 slices 378-434 / Mean image / n/a (fit on training slices) / seed - [L1]; stored 0.221984 -> half-up 0.2220 | match |
| 6.2 Dataset #2 [DRAFT] / table 3 row 3 col 4 | 0.1637 | eval_table.csv line 50: ds003590 fold - / pooled (both test blocks) / Mean image / n/a (fit on training slices) / seed - [L1]; stored 0.163724 -> half-up 0.1637 | match |
| 6.2 Dataset #2 [DRAFT] / table 3 row 4 col 1 | 20261111 | eval_table.csv line 29: ds003590 fold - / pooled (both test blocks) / Pix2Pix / final / seed 20261111 [seed]; stored 20261111 | match |
| 6.2 Dataset #2 [DRAFT] / table 3 row 4 col 2 | 0.0893 | eval_table.csv line 30: ds003590 fold - / axis-2 slices 96-152 / Pix2Pix / final / seed 20261111 [L1]; stored 0.089259 -> half-up 0.0893 | match |
| 6.2 Dataset #2 [DRAFT] / table 3 row 4 col 2 | 0.0884 | eval_table.csv line 36: ds003590 fold - / axis-2 slices 96-152 / Pix2Pix / final / seed 20261112 [L1]; stored 0.088369 -> half-up 0.0884 | match |
| 6.2 Dataset #2 [DRAFT] / table 3 row 4 col 2 | 0.0892 | eval_table.csv line 42: ds003590 fold - / axis-2 slices 96-152 / Pix2Pix / final / seed 20261113 [L1]; stored 0.089171 -> half-up 0.0892 | match |
| 6.2 Dataset #2 [DRAFT] / table 3 row 4 col 3 | 0.1023 | eval_table.csv line 31: ds003590 fold - / axis-2 slices 378-434 / Pix2Pix / final / seed 20261111 [L1]; stored 0.102335 -> half-up 0.1023 | match |
| 6.2 Dataset #2 [DRAFT] / table 3 row 4 col 3 | 0.1024 | eval_table.csv line 37: ds003590 fold - / axis-2 slices 378-434 / Pix2Pix / final / seed 20261112 [L1]; stored 0.102446 -> half-up 0.1024 | match |
| 6.2 Dataset #2 [DRAFT] / table 3 row 4 col 3 | 0.1034 | eval_table.csv line 43: ds003590 fold - / axis-2 slices 378-434 / Pix2Pix / final / seed 20261113 [L1]; stored 0.103388 -> half-up 0.1034 | match |
| 6.2 Dataset #2 [DRAFT] / table 3 row 4 col 4 | 0.0951 | eval_table.csv line 29: ds003590 fold - / pooled (both test blocks) / Pix2Pix / final / seed 20261111 [L1]; stored 0.095086 -> half-up 0.0951 | match |
| 6.2 Dataset #2 [DRAFT] / table 3 row 4 col 4 | 0.0946 | eval_table.csv line 35: ds003590 fold - / pooled (both test blocks) / Pix2Pix / final / seed 20261112 [L1]; stored 0.094642 -> half-up 0.0946 | match |
| 6.2 Dataset #2 [DRAFT] / table 3 row 4 col 4 | 0.0955 | eval_table.csv line 41: ds003590 fold - / pooled (both test blocks) / Pix2Pix / final / seed 20261113 [L1]; stored 0.095507 -> half-up 0.0955 | match |
| 6.2 Dataset #2 [DRAFT] / table 3 row 5 col 2 | 0.1172 | eval_table.csv line 33: ds003590 fold - / axis-2 slices 96-152 / Pix2Pix / best / seed 20261111 [L1]; stored 0.117205 -> half-up 0.1172 | match |
| 6.2 Dataset #2 [DRAFT] / table 3 row 5 col 2 | 0.0794 | eval_table.csv line 39: ds003590 fold - / axis-2 slices 96-152 / Pix2Pix / best / seed 20261112 [L1]; stored 0.079376 -> half-up 0.0794 | match |
| 6.2 Dataset #2 [DRAFT] / table 3 row 5 col 2 | 0.0834 | eval_table.csv line 45: ds003590 fold - / axis-2 slices 96-152 / Pix2Pix / best / seed 20261113 [L1]; stored 0.083422 -> half-up 0.0834 | match |
| 6.2 Dataset #2 [DRAFT] / table 3 row 5 col 3 | 0.1259 | eval_table.csv line 34: ds003590 fold - / axis-2 slices 378-434 / Pix2Pix / best / seed 20261111 [L1]; stored 0.125853 -> half-up 0.1259 | match |
| 6.2 Dataset #2 [DRAFT] / table 3 row 5 col 3 | 0.0959 | eval_table.csv line 40: ds003590 fold - / axis-2 slices 378-434 / Pix2Pix / best / seed 20261112 [L1]; stored 0.095939 -> half-up 0.0959 | match |
| 6.2 Dataset #2 [DRAFT] / table 3 row 5 col 3 | 0.0964 | eval_table.csv line 46: ds003590 fold - / axis-2 slices 378-434 / Pix2Pix / best / seed 20261113 [L1]; stored 0.096389 -> half-up 0.0964 | match |
| 6.2 Dataset #2 [DRAFT] / table 3 row 5 col 4 | 0.1211 | eval_table.csv line 32: ds003590 fold - / pooled (both test blocks) / Pix2Pix / best / seed 20261111 [L1]; stored 0.121059 -> half-up 0.1211 | match |
| 6.2 Dataset #2 [DRAFT] / table 3 row 5 col 4 | 0.0868 | eval_table.csv line 38: ds003590 fold - / pooled (both test blocks) / Pix2Pix / best / seed 20261112 [L1]; stored 0.086757 -> half-up 0.0868 | match |
| 6.2 Dataset #2 [DRAFT] / table 3 row 5 col 4 | 0.0892 | eval_table.csv line 44: ds003590 fold - / pooled (both test blocks) / Pix2Pix / best / seed 20261113 [L1]; stored 0.089201 -> half-up 0.0892 | match |
| 6.2 Dataset #2 [DRAFT] / para 25 | 92 | eval_table.csv line 29: ds003590 fold - / pooled (both test blocks) / Pix2Pix / final / seed 20261111 [n_slices]; stored 92 | match |
| 6.2 Dataset #2 [DRAFT] / para 25 | 20261112 | eval_table.csv line 35: ds003590 fold - / pooled (both test blocks) / Pix2Pix / final / seed 20261112 [seed]; stored 20261112 | match |
| 6.2 Dataset #2 [DRAFT] / para 25 | 2 | small count (seeds, folds, donors, layers); checked by reading, not by value match | n/a |
| 6.2 Dataset #2 [DRAFT] / para 25 | 92 | eval_table.csv line 47: ds003590 fold - / pooled (both test blocks) / Lookup (gray-level LUT) / n/a (fit on training slices) / seed - [n_slices]; stored 92 | match |
| 6.2 Dataset #2 [DRAFT] / para 25 | 0.567 | eval_table.csv line 47: ds003590 fold - / pooled (both test blocks) / Lookup (gray-level LUT) / n/a (fit on training slices) / seed - [SSIM]; stored 0.566525 -> half-up 0.567 | match |
| 6.2 Dataset #2 [DRAFT] / para 25 | 0.426 | eval_table.csv line 12: NextBrain fold 4 / whole / Lookup (gray-level LUT) / n/a (fit on training donors) / seed - [SSIM]; stored 0.425802 -> half-up 0.426 | match |
| 6.2 Dataset #2 [DRAFT] / para 25 | 0.430 | eval_table.csv line 35: ds003590 fold - / pooled (both test blocks) / Pix2Pix / final / seed 20261112 [SSIM]; stored 0.429961 -> half-up 0.430 | match |
| 6.2 Dataset #2 [DRAFT] / para 25 | 18.40 | eval_table.csv line 47: ds003590 fold - / pooled (both test blocks) / Lookup (gray-level LUT) / n/a (fit on training slices) / seed - [PSNR_dB]; stored 18.396250 -> half-up 18.40 | match |
| 6.2 Dataset #2 [DRAFT] / para 25 | 16.20 | eval_table.csv line 41: ds003590 fold - / pooled (both test blocks) / Pix2Pix / final / seed 20261113 [PSNR_dB]; stored 16.196795 -> half-up 16.20 | match |
| 6.2 Dataset #2 [DRAFT] / para 25 | 16.25 | eval_table.csv line 29: ds003590 fold - / pooled (both test blocks) / Pix2Pix / final / seed 20261111 [PSNR_dB]; stored 16.250273 -> half-up 16.25 | match |
| 6.3 Extension, exploratory [DRAFT] / para 26 | 0.0897 | eval_table.csv line 53: ds003590 fold - / pooled (both test blocks) / Pix2Pix / extension ep200 (exploratory) / seed 20261111 [L1]; stored 0.089733 -> half-up 0.0897 | match |
| 6.3 Extension, exploratory [DRAFT] / para 26 | 0.0966 | eval_table.csv line 54: ds003590 fold - / pooled (both test blocks) / Pix2Pix / extension ep500 (exploratory) / seed 20261111 [L1]; stored 0.096646 -> half-up 0.0966 | match |
| 6.3 Extension, exploratory [DRAFT] / para 26 | 0.0937 | eval_table.csv line 55: ds003590 fold - / pooled (both test blocks) / Pix2Pix / extension ep1000 (exploratory) / seed 20261111 [L1]; stored 0.093650 -> half-up 0.0937 | match |
| 6.3 Extension, exploratory [DRAFT] / para 26 | 20261111 | eval_table.csv line 29: ds003590 fold - / pooled (both test blocks) / Pix2Pix / final / seed 20261111 [seed]; stored 20261111 | match |
| 6.3 Extension, exploratory [DRAFT] / para 26 | 0.0951 | eval_table.csv line 29: ds003590 fold - / pooled (both test blocks) / Pix2Pix / final / seed 20261111 [L1]; stored 0.095086 -> half-up 0.0951 | match |
| 6.3 Extension, exploratory [DRAFT] / para 26 | 0 | small count (seeds, folds, donors, layers); checked by reading, not by value match | n/a |
| 6.3 Extension, exploratory [DRAFT] / para 26 | 92 | eval_table.csv line 47: ds003590 fold - / pooled (both test blocks) / Lookup (gray-level LUT) / n/a (fit on training slices) / seed - [n_slices]; stored 92 | match |
| 6.4 Dataset #3 [DRAFT] / para 27 | 359 | eval_table.csv line 58: Ahead fold A / whole / Pix2Pix / final / seed 20261115 [n_slices]; stored 359 | match |
| 6.4 Dataset #3 [DRAFT] / para 27 | 0.3306 | eval_table.csv line 57: Ahead fold A / whole / Mean image / n/a (fit on training donor) / seed - [L1]; stored 0.330610 -> half-up 0.3306 | match |
| 6.4 Dataset #3 [DRAFT] / para 27 | 0.3375 | epoch_table.csv line 17: Ahead / donor 152017 (trained on 122017) / fold A seed 20261115 / final checkpoint [test_L1_lookup_whole]; stored 0.337503 -> half-up 0.3375 | match |
| 6.4 Dataset #3 [DRAFT] / para 27 | 20261115 | eval_table.csv line 58: Ahead fold A / whole / Pix2Pix / final / seed 20261115 [seed]; stored 20261115 | match |
| 6.4 Dataset #3 [DRAFT] / para 27 | 0.2644 | eval_table.csv line 58: Ahead fold A / whole / Pix2Pix / final / seed 20261115 [L1]; stored 0.264365 -> half-up 0.2644 | match |
| 6.4 Dataset #3 [DRAFT] / para 27 | 0.2647 | eval_table.csv line 59: Ahead fold A / whole / Pix2Pix / final / seed 20261116 [L1]; stored 0.264701 -> half-up 0.2647 | match |
| 6.4 Dataset #3 [DRAFT] / para 27 | 0.2635 | eval_table.csv line 60: Ahead fold A / whole / Pix2Pix / final / seed 20261117 [L1]; stored 0.263497 -> half-up 0.2635 | match |
| 6.4 Dataset #3 [DRAFT] / para 27 | 0.2555 | eval_table.csv line 61: Ahead fold A / whole / Pix2Pix / best / seed 20261115 [L1]; stored 0.255521 -> half-up 0.2555 | match |
| 6.4 Dataset #3 [DRAFT] / para 27 | 0.2976 | eval_table.csv line 62: Ahead fold A / whole / Pix2Pix / best / seed 20261116 [L1]; stored 0.297604 -> half-up 0.2976 | match |
| 6.4 Dataset #3 [DRAFT] / para 27 | 0.2683 | eval_table.csv line 63: Ahead fold A / whole / Pix2Pix / best / seed 20261117 [L1]; stored 0.268257 -> half-up 0.2683 | match |
| 6.4 Dataset #3 [DRAFT] / para 27 | 356 | eval_table.csv line 63: Ahead fold A / whole / Pix2Pix / best / seed 20261117 [n_slices_pix2pix_L1_below_lookup]; stored 356 | match |
| 6.4 Dataset #3 [DRAFT] / para 27 | 359 | eval_table.csv line 61: Ahead fold A / whole / Pix2Pix / best / seed 20261115 [n_slices]; stored 359 | match |
| 6.4 Dataset #3 [DRAFT] / para 27 | 384 | eval_table.csv line 66: Ahead fold B / whole / Pix2Pix / final / seed 20261115 [n_slices]; stored 384 | match |
| 6.4 Dataset #3 [DRAFT] / para 27 | 0.1879 | eval_table.csv line 65: Ahead fold B / whole / Mean image / n/a (fit on training donor) / seed - [L1]; stored 0.187926 -> half-up 0.1879 | match |
| 6.4 Dataset #3 [DRAFT] / para 27 | 0.1635 | epoch_table.csv line 23: Ahead / donor 122017 (trained on 152017) / fold B seed 20261115 / final checkpoint [test_L1_lookup_whole]; stored 0.163516 -> half-up 0.1635 | match |
| 6.4 Dataset #3 [DRAFT] / para 27 | 0.1665 | eval_table.csv line 66: Ahead fold B / whole / Pix2Pix / final / seed 20261115 [L1]; stored 0.166493 -> half-up 0.1665 | match |
| 6.4 Dataset #3 [DRAFT] / para 27 | 0.1617 | eval_table.csv line 67: Ahead fold B / whole / Pix2Pix / final / seed 20261116 [L1]; stored 0.161737 -> half-up 0.1617 | match |
| 6.4 Dataset #3 [DRAFT] / para 27 | 0.1372 | eval_table.csv line 68: Ahead fold B / whole / Pix2Pix / final / seed 20261117 [L1]; stored 0.137213 -> half-up 0.1372 | match |
| 6.4 Dataset #3 [DRAFT] / para 27 | 0.1595 | eval_table.csv line 69: Ahead fold B / whole / Pix2Pix / best / seed 20261115 [L1]; stored 0.159450 -> half-up 0.1595 | match |
| 6.4 Dataset #3 [DRAFT] / para 27 | 0.1572 | eval_table.csv line 70: Ahead fold B / whole / Pix2Pix / best / seed 20261116 [L1]; stored 0.157185 -> half-up 0.1572 | match |
| 6.4 Dataset #3 [DRAFT] / para 27 | 0.1534 | eval_table.csv line 71: Ahead fold B / whole / Pix2Pix / best / seed 20261117 [L1]; stored 0.153366 -> half-up 0.1534 | match |
| 6.4 Dataset #3 [DRAFT] / para 27 | 384 | eval_table.csv line 64: Ahead fold B / whole / Lookup (gray-level LUT) / n/a (fit on training donor) / seed - [n_slices]; stored 384 | match |
| 6.4 Dataset #3 [DRAFT] / para 27 | 0.08 | epoch_table.csv line 8: ds003590 / 2 held-out blocks (92 slices) / seed 20261111 / final checkpoint [test_L1_lookup_whole]; stored 0.075534 -> half-up 0.08 | match |
| 6.4 Dataset #3 [DRAFT] / para 27 | 0.20 | eval_table.csv line 21: NextBrain fold 5 / excl_flagged / Lookup (gray-level LUT) / n/a (fit on training donors) / seed - [L1]; stored 0.200710 -> half-up 0.20 | match |
| 6.4 Dataset #3 [DRAFT] / para 27 | 0.649 | outputs/dataset3/diagnostics/diagnostics_fold{A,B}.json mean_pearson_r (range/min/max checked) | match (other file) |
| 6.4 Dataset #3 [DRAFT] / para 27 | 0.733 | outputs/dataset3/diagnostics/diagnostics_fold{A,B}.json mean_pearson_r (range/min/max checked) | match (other file) |
| 6.4 Dataset #3 [DRAFT] / para 27 | 0.477 | outputs/dataset3/diagnostics/diagnostics_fold{A,B}.json mean_pearson_r (range/min/max checked) | match (other file) |
| 6.4 Dataset #3 [DRAFT] / para 27 | 0.555 | outputs/dataset3/diagnostics/diagnostics_fold{A,B}.json mean_pearson_r (range/min/max checked) | match (other file) |
| 6.4 Dataset #3 [DRAFT] / para 27 | 0.353 | outputs/dataset3/diagnostics/diagnostics_fold{A,B}.json mean_pearson_r (range/min/max checked) | match (other file) |
| 6.4 Dataset #3 [DRAFT] / para 27 | 0.164 | outputs/dataset3/diagnostics/diagnostics_fold{A,B}.json mean_pearson_r (range/min/max checked) | match (other file) |
| 6.4 Dataset #3 [DRAFT] / para 27 | 0.408 | outputs/dataset3/diagnostics/diagnostics_fold{A,B}.json mean_pearson_r (range/min/max checked) | match (other file) |
| 6.4 Dataset #3 [DRAFT] / para 27 | 0.311 | outputs/dataset3/diagnostics/diagnostics_fold{A,B}.json mean_pearson_r (range/min/max checked) | match (other file) |
| 6.4 Dataset #3 [DRAFT] / para 27 | 0.147 | outputs/dataset3/diagnostics/diagnostics_fold{A,B}.json L1_calibrated_oracle (min/max checked) | match (other file) |
| 6.4 Dataset #3 [DRAFT] / para 27 | 0.167 | outputs/dataset3/diagnostics/diagnostics_fold{A,B}.json L1_calibrated_oracle (min/max checked) | match (other file) |
| 6.4 Dataset #3 [DRAFT] / para 27 | 0.115 | outputs/dataset3/diagnostics/diagnostics_fold{A,B}.json L1_calibrated_oracle (min/max checked) | match (other file) |
| 6.4 Dataset #3 [DRAFT] / para 27 | 0.121 | outputs/dataset3/diagnostics/diagnostics_fold{A,B}.json L1_calibrated_oracle (min/max checked) | match (other file) |
| 6.4 Dataset #3 [DRAFT] / para 27 | 0.2207 | outputs/dataset3/diagnostics/diagnostics_fold{A,B}.json L1_calibrated_oracle (min/max checked) | match (other file) |
| 6.4 Dataset #3 [DRAFT] / para 27 | 0.1293 | outputs/dataset3/diagnostics/diagnostics_fold{A,B}.json L1_calibrated_oracle (min/max checked) | match (other file) |
| 6.4 Dataset #3 [DRAFT] / para 27 | 0.2318 | outputs/dataset3/diagnostics/diagnostics_fold{A,B}.json L1_calibrated_oracle (min/max checked) | match (other file) |
| 6.4 Dataset #3 [DRAFT] / para 27 | 0.1261 | outputs/dataset3/diagnostics/diagnostics_fold{A,B}.json L1_calibrated_oracle (min/max checked) | match (other file) |
| 6.4 Dataset #3 [DRAFT] / para 27 | 0.0293 | eval_table.csv Ahead fold B final L1: 0.166493 - 0.137213 = 0.029280 -> 0.0293 | match (derived) |
| 6.4 Dataset #3 [DRAFT] / para 27 | 0.0043 | max-min of oracle-calibrated final-epoch L1, fold B (diagnostics_foldB.json): 0.004295 -> 0.0043 | match (derived, other file) |
| 6.4 Dataset #3 [DRAFT] / para 27 | 1 | small count (seeds, folds, donors, layers); checked by reading, not by value match | n/a |
| 6.4 Dataset #3 [DRAFT] / para 27 | 3 | small count (seeds, folds, donors, layers); checked by reading, not by value match | n/a |
| 6.4 Dataset #3 [DRAFT] / para 27 | -0.157 | PROTOCOL_DATASET3.md (voxel correlation -0.157 vs +0.279) | match (other file) |
| 6.4 Dataset #3 [DRAFT] / para 27 | +0.279 | PROTOCOL_DATASET3.md (voxel correlation -0.157 vs +0.279) | match (other file) |
| 7 Discussion [PLANNED; hypotheses labeled] / para 31 | 1,000 | eval_table.csv line 55: ds003590 fold - / pooled (both test blocks) / Pix2Pix / extension ep1000 (exploratory) / seed 20261111 [epoch]; stored 1000 | match |
| 8 Limitations [DRAFT] / para 37 | 0.52 | not reproduced: outputs/dataset3/dice_coronal_*.csv and qc_summary.json give no 0.52 (Dice median 0.955 / 0.936 per SPLIT_DATASET3.md; minimum within the usable range not 0.52) | NO SOURCE |
| 9 Reproducibility and Integrity [DRAFT] / para 45 | 0ed72219 | git: tag nextbrain-2d-v1 -> commit 0ed72219 (checked with git for-each-ref) | match (outside the three files) |

### B2. paper/2d_sections.md

| location | number in text | source file value | match / mismatch |
|---|---|---|---|
| line 13 (Data) col 2 | 5 | small count (seeds, folds, donors, layers); checked by reading, not by value match | n/a |
| line 14 (Data) col 2 | 1 | small count (seeds, folds, donors, layers); checked by reading, not by value match | n/a |
| line 15 (Data) col 2 | 2 | small count (seeds, folds, donors, layers); checked by reading, not by value match | n/a |
| line 22 (Preprocessing) | 0.7003 | qc/dataset2_test_scores/baselines_test.json t2w_hi = 0.70027 -> 0.7003 | match (other file) |
| line 23 (Preprocessing) | 35.04 | splits/dataset3_split.json pre_amendment_diagnostic median positive R2* (35.0413 / 0.04114) | match (other file) |
| line 23 (Preprocessing) | 0.0411 | splits/dataset3_split.json pre_amendment_diagnostic median positive R2* (35.0413 / 0.04114) | match (other file) |
| line 23 (Preprocessing) | 78.98 | splits/dataset3_split.json/folds/A/normalization/thionin_target/high_p99.5; stored 78.9830093383789 -> half-up 78.98 | match (other file) |
| line 23 (Preprocessing) | 102.71 | splits/dataset3_split.json/folds/B/normalization/thionin_target/high_p99.5; stored 102.7091293334961 -> half-up 102.71 | match (other file) |
| line 27 (Pix2Pix configuration) | 0.0002 | configs/nextbrain_fold5_he.json lr = 0.0002 | match (other file) |
| line 27 (Pix2Pix configuration) | 0.999 | configs/nextbrain_fold5_he.json beta2 = 0.999 | match (other file) |
| line 27 (Pix2Pix configuration) | 50 | configs/nextbrain_fold5_he.json epochs_const = epochs_decay = 50 | match (other file) |
| line 27 (Pix2Pix configuration) | 50 | configs/nextbrain_fold5_he.json epochs_const = epochs_decay = 50 | match (other file) |
| line 27 (Pix2Pix configuration) | 100 | eval_table.csv line 23: NextBrain fold 5 / whole / Pix2Pix / final / seed 1234 [epoch]; stored 100 | match |
| line 27 (Pix2Pix configuration) | 3 | small count (seeds, folds, donors, layers); checked by reading, not by value match | n/a |
| line 27 (Pix2Pix configuration) | 20261111 | eval_table.csv line 29: ds003590 fold - / pooled (both test blocks) / Pix2Pix / final / seed 20261111 [seed]; stored 20261111 | match |
| line 27 (Pix2Pix configuration) | 20261113 | eval_table.csv line 41: ds003590 fold - / pooled (both test blocks) / Pix2Pix / final / seed 20261113 [seed]; stored 20261113 | match |
| line 27 (Pix2Pix configuration) | 3 | small count (seeds, folds, donors, layers); checked by reading, not by value match | n/a |
| line 27 (Pix2Pix configuration) | 20261115 | eval_table.csv line 58: Ahead fold A / whole / Pix2Pix / final / seed 20261115 [seed]; stored 20261115 | match |
| line 27 (Pix2Pix configuration) | 20261117 | eval_table.csv line 60: Ahead fold A / whole / Pix2Pix / final / seed 20261117 [seed]; stored 20261117 | match |
| line 35 (Splits (donor-level where donors allow it)) | 5 | small count (seeds, folds, donors, layers); checked by reading, not by value match | n/a |
| line 36 (Splits (donor-level where donors allow it)) | 20261111 | eval_table.csv line 29: ds003590 fold - / pooled (both test blocks) / Pix2Pix / final / seed 20261111 [seed]; stored 20261111 | match |
| line 37 (Splits (donor-level where donors allow it)) | 2 | small count (seeds, folds, donors, layers); checked by reading, not by value match | n/a |
| line 37 (Splits (donor-level where donors allow it)) | 359 | eval_table.csv line 56: Ahead fold A / whole / Lookup (gray-level LUT) / n/a (fit on training donor) / seed - [n_slices]; stored 359 | match |
| line 37 (Splits (donor-level where donors allow it)) | 20261114 | splits/dataset3_split.json seed = 20261114 | match (other file) |
| line 52 (NextBrain: five held-out donors) col 6 | 0.1493 | eval_table.csv line 2: NextBrain fold 1 / whole / Pix2Pix / best / seed 1234 [L1]; stored 0.149281 -> half-up 0.1493 | match |
| line 52 (NextBrain: five held-out donors) col 6 | 0.4102 | eval_table.csv line 2: NextBrain fold 1 / whole / Pix2Pix / best / seed 1234 [SSIM]; stored 0.410243 -> half-up 0.4102 | match |
| line 52 (NextBrain: five held-out donors) col 6 | 12.96 | eval_table.csv line 2: NextBrain fold 1 / whole / Pix2Pix / best / seed 1234 [PSNR_dB]; stored 12.960214 -> half-up 12.96 | match |
| line 52 (NextBrain: five held-out donors) col 7 | 0.1501 | eval_table.csv line 3: NextBrain fold 1 / whole / Lookup (gray-level LUT) / n/a (fit on training donors) / seed - [L1]; stored 0.150117 -> half-up 0.1501 | match |
| line 52 (NextBrain: five held-out donors) col 7 | 0.4489 | eval_table.csv line 3: NextBrain fold 1 / whole / Lookup (gray-level LUT) / n/a (fit on training donors) / seed - [SSIM]; stored 0.448934 -> half-up 0.4489 | match |
| line 52 (NextBrain: five held-out donors) col 7 | 13.60 | eval_table.csv line 3: NextBrain fold 1 / whole / Lookup (gray-level LUT) / n/a (fit on training donors) / seed - [PSNR_dB]; stored 13.598401 -> half-up 13.60 | match |
| line 52 (NextBrain: five held-out donors) col 8 | 0.2619 | eval_table.csv line 4: NextBrain fold 1 / whole / Mean image / n/a (fit on training donors) / seed - [L1]; stored 0.261884 -> half-up 0.2619 | match |
| line 52 (NextBrain: five held-out donors) col 8 | 0.2370 | eval_table.csv line 4: NextBrain fold 1 / whole / Mean image / n/a (fit on training donors) / seed - [SSIM]; stored 0.236980 -> half-up 0.2370 | match |
| line 52 (NextBrain: five held-out donors) col 8 | 10.06 | eval_table.csv line 4: NextBrain fold 1 / whole / Mean image / n/a (fit on training donors) / seed - [PSNR_dB]; stored 10.059660 -> half-up 10.06 | match |
| line 52 (NextBrain: five held-out donors) col 9 | -0.0008 | DERIVED Pix2Pix minus lookup L1, eval_table NextBrain fold 1 whole best seed 1234; stored -0.000836 -> half-up -0.0008 | match (derived) |
| line 52 (NextBrain: five held-out donors) col 9 | -0.0069 | average_row_protocol_basis.md line 13: / 1 / P57-16 / whole / 1018 / 44 / 0.1493 / 0.4102 / 12.96 /; stored -0.0069 -> half-up -0.0069 | match |
| line 52 (NextBrain: five held-out donors) col 9 | +0.0050 | average_row_protocol_basis.md line 13: / 1 / P57-16 / whole / 1018 / 44 / 0.1493 / 0.4102 / 12.96 /; stored 0.0050 -> half-up 0.0050 | match |
| line 53 (NextBrain: five held-out donors) col 6 | 0.1239 | eval_table.csv line 5: NextBrain fold 2 / whole / Pix2Pix / best / seed 1234 [L1]; stored 0.123945 -> half-up 0.1239 | match |
| line 53 (NextBrain: five held-out donors) col 6 | 0.4935 | eval_table.csv line 5: NextBrain fold 2 / whole / Pix2Pix / best / seed 1234 [SSIM]; stored 0.493528 -> half-up 0.4935 | match |
| line 53 (NextBrain: five held-out donors) col 6 | 14.12 | eval_table.csv line 5: NextBrain fold 2 / whole / Pix2Pix / best / seed 1234 [PSNR_dB]; stored 14.123243 -> half-up 14.12 | match |
| line 53 (NextBrain: five held-out donors) col 7 | 0.1352 | eval_table.csv line 6: NextBrain fold 2 / whole / Lookup (gray-level LUT) / n/a (fit on training donors) / seed - [L1]; stored 0.135151 -> half-up 0.1352 | match |
| line 53 (NextBrain: five held-out donors) col 7 | 0.5218 | eval_table.csv line 6: NextBrain fold 2 / whole / Lookup (gray-level LUT) / n/a (fit on training donors) / seed - [SSIM]; stored 0.521755 -> half-up 0.5218 | match |
| line 53 (NextBrain: five held-out donors) col 7 | 15.23 | eval_table.csv line 6: NextBrain fold 2 / whole / Lookup (gray-level LUT) / n/a (fit on training donors) / seed - [PSNR_dB]; stored 15.226530 -> half-up 15.23 | match |
| line 53 (NextBrain: five held-out donors) col 8 | 0.3007 | eval_table.csv line 7: NextBrain fold 2 / whole / Mean image / n/a (fit on training donors) / seed - [L1]; stored 0.300735 -> half-up 0.3007 | match |
| line 53 (NextBrain: five held-out donors) col 8 | 0.2836 | eval_table.csv line 7: NextBrain fold 2 / whole / Mean image / n/a (fit on training donors) / seed - [SSIM]; stored 0.283563 -> half-up 0.2836 | match |
| line 53 (NextBrain: five held-out donors) col 8 | 9.17 | eval_table.csv line 7: NextBrain fold 2 / whole / Mean image / n/a (fit on training donors) / seed - [PSNR_dB]; stored 9.173860 -> half-up 9.17 | match |
| line 53 (NextBrain: five held-out donors) col 9 | -0.0112 | DERIVED Pix2Pix minus lookup L1, eval_table NextBrain fold 2 whole best seed 1234; stored -0.011206 -> half-up -0.0112 | match (derived) |
| line 53 (NextBrain: five held-out donors) col 9 | -0.0178 | average_row_protocol_basis.md line 14: / 2 / P41-16 / whole / 938 / 40 / 0.1239 / 0.4935 / 14.12 /; stored -0.0178 -> half-up -0.0178 | match |
| line 53 (NextBrain: five held-out donors) col 9 | -0.0048 | average_row_protocol_basis.md line 14: / 2 / P41-16 / whole / 938 / 40 / 0.1239 / 0.4935 / 14.12 /; stored -0.0048 -> half-up -0.0048 | match |
| line 54 (NextBrain: five held-out donors) col 6 | 0.1380 | eval_table.csv line 8: NextBrain fold 3 / whole / Pix2Pix / best / seed 1234 [L1]; stored 0.138047 -> half-up 0.1380 | match |
| line 54 (NextBrain: five held-out donors) col 6 | 0.4766 | eval_table.csv line 8: NextBrain fold 3 / whole / Pix2Pix / best / seed 1234 [SSIM]; stored 0.476624 -> half-up 0.4766 | match |
| line 54 (NextBrain: five held-out donors) col 6 | 13.64 | eval_table.csv line 8: NextBrain fold 3 / whole / Pix2Pix / best / seed 1234 [PSNR_dB]; stored 13.639421 -> half-up 13.64 | match |
| line 54 (NextBrain: five held-out donors) col 7 | 0.1237 | eval_table.csv line 9: NextBrain fold 3 / whole / Lookup (gray-level LUT) / n/a (fit on training donors) / seed - [L1]; stored 0.123652 -> half-up 0.1237 | match |
| line 54 (NextBrain: five held-out donors) col 7 | 0.5195 | eval_table.csv line 9: NextBrain fold 3 / whole / Lookup (gray-level LUT) / n/a (fit on training donors) / seed - [SSIM]; stored 0.519536 -> half-up 0.5195 | match |
| line 54 (NextBrain: five held-out donors) col 7 | 14.81 | eval_table.csv line 9: NextBrain fold 3 / whole / Lookup (gray-level LUT) / n/a (fit on training donors) / seed - [PSNR_dB]; stored 14.809763 -> half-up 14.81 | match |
| line 54 (NextBrain: five held-out donors) col 8 | 0.2475 | eval_table.csv line 10: NextBrain fold 3 / whole / Mean image / n/a (fit on training donors) / seed - [L1]; stored 0.247499 -> half-up 0.2475 | match |
| line 54 (NextBrain: five held-out donors) col 8 | 0.2951 | eval_table.csv line 10: NextBrain fold 3 / whole / Mean image / n/a (fit on training donors) / seed - [SSIM]; stored 0.295097 -> half-up 0.2951 | match |
| line 54 (NextBrain: five held-out donors) col 8 | 10.35 | eval_table.csv line 10: NextBrain fold 3 / whole / Mean image / n/a (fit on training donors) / seed - [PSNR_dB]; stored 10.354831 -> half-up 10.35 | match |
| line 54 (NextBrain: five held-out donors) col 9 | +0.0144 | DERIVED Pix2Pix minus lookup L1, eval_table NextBrain fold 3 whole best seed 1234; stored 0.014395 -> half-up 0.0144 | match (derived) |
| line 54 (NextBrain: five held-out donors) col 9 | +0.0085 | average_row_protocol_basis.md line 15: / 3 / P58-16 / whole / 1045 / 40 / 0.1380 / 0.4766 / 13.64 /; stored 0.0085 -> half-up 0.0085 | match |
| line 54 (NextBrain: five held-out donors) col 9 | +0.0197 | average_row_protocol_basis.md line 15: / 3 / P58-16 / whole / 1045 / 40 / 0.1380 / 0.4766 / 13.64 /; stored 0.0197 -> half-up 0.0197 | match |
| line 55 (NextBrain: five held-out donors) col 6 | 0.1487 | eval_table.csv line 14: NextBrain fold 4 / excl_flagged / Pix2Pix / best / seed 1234 [L1]; stored 0.148730 -> half-up 0.1487 | match |
| line 55 (NextBrain: five held-out donors) col 6 | 0.4249 | eval_table.csv line 14: NextBrain fold 4 / excl_flagged / Pix2Pix / best / seed 1234 [SSIM]; stored 0.424922 -> half-up 0.4249 | match |
| line 55 (NextBrain: five held-out donors) col 6 | 12.68 | eval_table.csv line 14: NextBrain fold 4 / excl_flagged / Pix2Pix / best / seed 1234 [PSNR_dB]; stored 12.682338 -> half-up 12.68 | match |
| line 55 (NextBrain: five held-out donors) col 7 | 0.1560 | eval_table.csv line 15: NextBrain fold 4 / excl_flagged / Lookup (gray-level LUT) / n/a (fit on training donors) / seed - [L1]; stored 0.156017 -> half-up 0.1560 | match |
| line 55 (NextBrain: five held-out donors) col 7 | 0.4432 | eval_table.csv line 15: NextBrain fold 4 / excl_flagged / Lookup (gray-level LUT) / n/a (fit on training donors) / seed - [SSIM]; stored 0.443196 -> half-up 0.4432 | match |
| line 55 (NextBrain: five held-out donors) col 7 | 13.03 | eval_table.csv line 15: NextBrain fold 4 / excl_flagged / Lookup (gray-level LUT) / n/a (fit on training donors) / seed - [PSNR_dB]; stored 13.034009 -> half-up 13.03 | match |
| line 55 (NextBrain: five held-out donors) col 8 | 0.2632 | eval_table.csv line 16: NextBrain fold 4 / excl_flagged / Mean image / n/a (fit on training donors) / seed - [L1]; stored 0.263200 -> half-up 0.2632 | match |
| line 55 (NextBrain: five held-out donors) col 8 | 0.2594 | eval_table.csv line 16: NextBrain fold 4 / excl_flagged / Mean image / n/a (fit on training donors) / seed - [SSIM]; stored 0.259397 -> half-up 0.2594 | match |
| line 55 (NextBrain: five held-out donors) col 8 | 10.01 | eval_table.csv line 16: NextBrain fold 4 / excl_flagged / Mean image / n/a (fit on training donors) / seed - [PSNR_dB]; stored 10.013836 -> half-up 10.01 | match |
| line 55 (NextBrain: five held-out donors) col 9 | -0.0073 | DERIVED Pix2Pix minus lookup L1, eval_table NextBrain fold 4 excl_flagged best seed 1234; stored -0.007287 -> half-up -0.0073 | match (derived) |
| line 55 (NextBrain: five held-out donors) col 9 | -0.0143 | average_row_protocol_basis.md line 16: / 4 / P85-18 / excl / 956 / 40 / 0.1487 / 0.4249 / 12.68 / 0; stored -0.0143 -> half-up -0.0143 | match |
| line 55 (NextBrain: five held-out donors) col 9 | +0.0005 | average_row_protocol_basis.md line 16: / 4 / P85-18 / excl / 956 / 40 / 0.1487 / 0.4249 / 12.68 / 0; stored 0.0005 -> half-up 0.0005 | match |
| line 56 (NextBrain: five held-out donors) col 6 | 0.1541 | eval_table.csv line 17: NextBrain fold 5 / whole / Pix2Pix / best / seed 1234 [L1]; stored 0.154056 -> half-up 0.1541 | match |
| line 56 (NextBrain: five held-out donors) col 6 | 0.4953 | eval_table.csv line 17: NextBrain fold 5 / whole / Pix2Pix / best / seed 1234 [SSIM]; stored 0.495306 -> half-up 0.4953 | match |
| line 56 (NextBrain: five held-out donors) col 6 | 13.24 | eval_table.csv line 17: NextBrain fold 5 / whole / Pix2Pix / best / seed 1234 [PSNR_dB]; stored 13.244029 -> half-up 13.24 | match |
| line 56 (NextBrain: five held-out donors) col 7 | 0.2084 | eval_table.csv line 18: NextBrain fold 5 / whole / Lookup (gray-level LUT) / n/a (fit on training donors) / seed - [L1]; stored 0.208364 -> half-up 0.2084 | match |
| line 56 (NextBrain: five held-out donors) col 7 | 0.4584 | eval_table.csv line 18: NextBrain fold 5 / whole / Lookup (gray-level LUT) / n/a (fit on training donors) / seed - [SSIM]; stored 0.458397 -> half-up 0.4584 | match |
| line 56 (NextBrain: five held-out donors) col 7 | 12.33 | eval_table.csv line 18: NextBrain fold 5 / whole / Lookup (gray-level LUT) / n/a (fit on training donors) / seed - [PSNR_dB]; stored 12.328666 -> half-up 12.33 | match |
| line 56 (NextBrain: five held-out donors) col 8 | 0.2930 | eval_table.csv line 19: NextBrain fold 5 / whole / Mean image / n/a (fit on training donors) / seed - [L1]; stored 0.292990 -> half-up 0.2930 | match |
| line 56 (NextBrain: five held-out donors) col 8 | 0.3252 | eval_table.csv line 19: NextBrain fold 5 / whole / Mean image / n/a (fit on training donors) / seed - [SSIM]; stored 0.325202 -> half-up 0.3252 | match |
| line 56 (NextBrain: five held-out donors) col 8 | 9.66 | eval_table.csv line 19: NextBrain fold 5 / whole / Mean image / n/a (fit on training donors) / seed - [PSNR_dB]; stored 9.655477 -> half-up 9.66 | match |
| line 56 (NextBrain: five held-out donors) col 9 | -0.0543 | DERIVED Pix2Pix minus lookup L1, eval_table NextBrain fold 5 whole best seed 1234; stored -0.054308 -> half-up -0.0543 | match (derived) |
| line 56 (NextBrain: five held-out donors) col 9 | -0.0615 | average_row_protocol_basis.md line 17: / 5 / EX9-19 / whole / 1077 / 48 / 0.1541 / 0.4953 / 13.24 /; stored -0.0615 -> half-up -0.0615 | match |
| line 56 (NextBrain: five held-out donors) col 9 | -0.0452 | average_row_protocol_basis.md line 17: / 5 / EX9-19 / whole / 1077 / 48 / 0.1541 / 0.4953 / 13.24 /; stored -0.0452 -> half-up -0.0452 | match |
| line 57 (NextBrain: five held-out donors) col 6 | 0.1428 | eval_table.csv line 72: NextBrain fold 1-5 / protocol basis (fold 4 excl. flagged; others whole) / Pix2Pix / best / seed 1234 [L1]; stored 0.142812 -> half-up 0.1428 | match |
| line 57 (NextBrain: five held-out donors) col 6 | 0.4601 | eval_table.csv line 72: NextBrain fold 1-5 / protocol basis (fold 4 excl. flagged; others whole) / Pix2Pix / best / seed 1234 [SSIM]; stored 0.460125 -> half-up 0.4601 | match |
| line 57 (NextBrain: five held-out donors) col 6 | 13.33 | eval_table.csv line 72: NextBrain fold 1-5 / protocol basis (fold 4 excl. flagged; others whole) / Pix2Pix / best / seed 1234 [PSNR_dB]; stored 13.329849 -> half-up 13.33 | match |
| line 57 (NextBrain: five held-out donors) col 7 | 0.1547 | eval_table.csv line 73: NextBrain fold 1-5 / protocol basis (fold 4 excl. flagged; others whole) / Lookup (gray-level LUT) / n/a / seed - [L1]; stored 0.154660 -> half-up 0.1547 | match |
| line 57 (NextBrain: five held-out donors) col 7 | 0.4784 | eval_table.csv line 73: NextBrain fold 1-5 / protocol basis (fold 4 excl. flagged; others whole) / Lookup (gray-level LUT) / n/a / seed - [SSIM]; stored 0.478363 -> half-up 0.4784 | match |
| line 57 (NextBrain: five held-out donors) col 7 | 13.80 | eval_table.csv line 73: NextBrain fold 1-5 / protocol basis (fold 4 excl. flagged; others whole) / Lookup (gray-level LUT) / n/a / seed - [PSNR_dB]; stored 13.799474 -> half-up 13.80 | match |
| line 57 (NextBrain: five held-out donors) col 8 | 0.2733 | eval_table.csv line 74: NextBrain fold 1-5 / protocol basis (fold 4 excl. flagged; others whole) / Mean image / n/a / seed - [L1]; stored 0.273262 -> half-up 0.2733 | match |
| line 57 (NextBrain: five held-out donors) col 8 | 0.2800 | eval_table.csv line 74: NextBrain fold 1-5 / protocol basis (fold 4 excl. flagged; others whole) / Mean image / n/a / seed - [SSIM]; stored 0.280048 -> half-up 0.2800 | match |
| line 57 (NextBrain: five held-out donors) col 8 | 9.85 | eval_table.csv line 74: NextBrain fold 1-5 / protocol basis (fold 4 excl. flagged; others whole) / Mean image / n/a / seed - [PSNR_dB]; stored 9.851533 -> half-up 9.85 | match |
| line 57 (NextBrain: five held-out donors) col 9 | -0.0118 | DERIVED Pix2Pix minus lookup L1, eval_table NextBrain fold 1-5 protocol basis (fold 4 excl. flagged; others whole) best seed 1234; stored -0.011848 -> half-up -0.0118 | match (derived) |
| line 57 (NextBrain: five held-out donors) col 9 | -0.0347 | average_row_protocol_basis.md line 18: / **mean, n = 5 donors** / - / - / - / - / **0.1428 / 0.4601; stored -0.0347 -> half-up -0.0347 | match |
| line 57 (NextBrain: five held-out donors) col 9 | +0.0055 | average_row_protocol_basis.md line 18: / **mean, n = 5 donors** / - / - / - / - / **0.1428 / 0.4601; stored 0.0055 -> half-up 0.0055 | match |
| line 59 (NextBrain: five held-out donors) | -0.0118 | average_row_protocol_basis.md line 18: / **mean, n = 5 donors** / - / - / - / - / **0.1428 / 0.4601; stored -0.0118 -> half-up -0.0118 | match |
| line 59 (NextBrain: five held-out donors) | -0.0347 | average_row_protocol_basis.md line 18: / **mean, n = 5 donors** / - / - / - / - / **0.1428 / 0.4601; stored -0.0347 -> half-up -0.0347 | match |
| line 59 (NextBrain: five held-out donors) | +0.0055 | average_row_protocol_basis.md line 18: / **mean, n = 5 donors** / - / - / - / - / **0.1428 / 0.4601; stored 0.0055 -> half-up 0.0055 | match |
| line 59 (NextBrain: five held-out donors) | 0.4784 | eval_table.csv line 73: NextBrain fold 1-5 / protocol basis (fold 4 excl. flagged; others whole) / Lookup (gray-level LUT) / n/a / seed - [SSIM]; stored 0.478363 -> half-up 0.4784 | match |
| line 59 (NextBrain: five held-out donors) | 0.4601 | eval_table.csv line 72: NextBrain fold 1-5 / protocol basis (fold 4 excl. flagged; others whole) / Pix2Pix / best / seed 1234 [SSIM]; stored 0.460125 -> half-up 0.4601 | match |
| line 59 (NextBrain: five held-out donors) | 13.80 | eval_table.csv line 73: NextBrain fold 1-5 / protocol basis (fold 4 excl. flagged; others whole) / Lookup (gray-level LUT) / n/a / seed - [PSNR_dB]; stored 13.799474 -> half-up 13.80 | match |
| line 59 (NextBrain: five held-out donors) | 13.33 | eval_table.csv line 72: NextBrain fold 1-5 / protocol basis (fold 4 excl. flagged; others whole) / Pix2Pix / best / seed 1234 [PSNR_dB]; stored 13.329849 -> half-up 13.33 | match |
| line 59 (NextBrain: five held-out donors) | -0.0543 | DERIVED Pix2Pix minus lookup L1, eval_table NextBrain fold 5 whole best seed 1234; stored -0.054308 -> half-up -0.0543 | match (derived) |
| line 59 (NextBrain: five held-out donors) | -0.0615 | average_row_protocol_basis.md line 17: / 5 / EX9-19 / whole / 1077 / 48 / 0.1541 / 0.4953 / 13.24 /; stored -0.0615 -> half-up -0.0615 | match |
| line 59 (NextBrain: five held-out donors) | -0.0452 | average_row_protocol_basis.md line 17: / 5 / EX9-19 / whole / 1077 / 48 / 0.1541 / 0.4953 / 13.24 /; stored -0.0452 -> half-up -0.0452 | match |
| line 59 (NextBrain: five held-out donors) | 1077 | eval_table.csv line 17: NextBrain fold 5 / whole / Pix2Pix / best / seed 1234 [n_slices]; stored 1077 | match |
| line 59 (NextBrain: five held-out donors) | 48 | eval_table.csv line 17: NextBrain fold 5 / whole / Pix2Pix / best / seed 1234 [n_blocks]; stored 48 | match |
| line 59 (NextBrain: five held-out donors) | 0.1449 | eval_table.csv line 75: NextBrain fold 1-5 / all whole / Pix2Pix / best / seed 1234 [L1]; stored 0.144917 -> half-up 0.1449 | match |
| line 59 (NextBrain: five held-out donors) | 0.1575 | eval_table.csv line 76: NextBrain fold 1-5 / all whole / Lookup (gray-level LUT) / n/a / seed - [L1]; stored 0.157486 -> half-up 0.1575 | match |
| line 65 (Epoch analysis) col 4 | 0.1283 | epoch_table.csv line 2: NextBrain / fold 1 (P57-16) / seed 1234 / best-validation checkpoint (primary) [val_L1_at_best]; stored 0.128340 -> half-up 0.1283 | match |
| line 65 (Epoch analysis) col 5 | 0.1520 | epoch_table.csv line 2: NextBrain / fold 1 (P57-16) / seed 1234 / best-validation checkpoint (primary) [val_L1_at_epoch100]; stored 0.151960 -> half-up 0.1520 | match |
| line 66 (Epoch analysis) col 4 | 0.1441 | epoch_table.csv line 3: NextBrain / fold 2 (P41-16) / seed 1234 / best-validation checkpoint (primary) [val_L1_at_best]; stored 0.144130 -> half-up 0.1441 | match |
| line 66 (Epoch analysis) col 5 | 0.1524 | epoch_table.csv line 3: NextBrain / fold 2 (P41-16) / seed 1234 / best-validation checkpoint (primary) [val_L1_at_epoch100]; stored 0.152440 -> half-up 0.1524 | match |
| line 67 (Epoch analysis) col 4 | 0.1371 | epoch_table.csv line 4: NextBrain / fold 3 (P58-16) / seed 1234 / best-validation checkpoint (primary) [val_L1_at_best]; stored 0.137050 -> half-up 0.1371 | match |
| line 67 (Epoch analysis) col 5 | 0.1464 | epoch_table.csv line 4: NextBrain / fold 3 (P58-16) / seed 1234 / best-validation checkpoint (primary) [val_L1_at_epoch100]; stored 0.146350 -> half-up 0.1464 | match |
| line 68 (Epoch analysis) col 4 | 0.1255 | epoch_table.csv line 5: NextBrain / fold 4 (P85-18) / seed 1234 / best-validation checkpoint (primary) [val_L1_at_best]; stored 0.125540 -> half-up 0.1255 | match |
| line 68 (Epoch analysis) col 5 | 0.1431 | eval_table.csv line 20: NextBrain fold 5 / excl_flagged / Pix2Pix / best / seed 1234 [L1]; stored 0.143088 -> half-up 0.1431 | match |
| line 69 (Epoch analysis) col 4 | 0.1386 | epoch_table.csv line 6: NextBrain / fold 5 (EX9-19) / seed 1234 / best-validation checkpoint (primary) [val_L1_at_best]; stored 0.138620 -> half-up 0.1386 | match |
| line 69 (Epoch analysis) col 5 | 0.1417 | epoch_table.csv line 6/7 val_L1_at_epoch100 = 0.141750 -> half-up 0.1418; text has 0.1417 | MISMATCH (rounding) |
| line 71 (Epoch analysis) | 0.1541 | eval_table.csv line 17: NextBrain fold 5 / whole / Pix2Pix / best / seed 1234 [L1]; stored 0.154056 -> half-up 0.1541 | match |
| line 71 (Epoch analysis) | 0.1673 | eval_table.csv line 23: NextBrain fold 5 / whole / Pix2Pix / final / seed 1234 [L1]; stored 0.167287 -> half-up 0.1673 | match |
| line 71 (Epoch analysis) | 0.2084 | eval_table.csv line 18: NextBrain fold 5 / whole / Lookup (gray-level LUT) / n/a (fit on training donors) / seed - [L1]; stored 0.208364 -> half-up 0.2084 | match |
| line 73 (Epoch analysis) | 3 | small count (seeds, folds, donors, layers); checked by reading, not by value match | n/a |
| line 73 (Epoch analysis) | 0.0951 | eval_table.csv line 29: ds003590 fold - / pooled (both test blocks) / Pix2Pix / final / seed 20261111 [L1]; stored 0.095086 -> half-up 0.0951 | match |
| line 73 (Epoch analysis) | 0.0946 | eval_table.csv line 35: ds003590 fold - / pooled (both test blocks) / Pix2Pix / final / seed 20261112 [L1]; stored 0.094642 -> half-up 0.0946 | match |
| line 73 (Epoch analysis) | 0.0955 | eval_table.csv line 41: ds003590 fold - / pooled (both test blocks) / Pix2Pix / final / seed 20261113 [L1]; stored 0.095507 -> half-up 0.0955 | match |
| line 73 (Epoch analysis) | 0.1211 | eval_table.csv line 32: ds003590 fold - / pooled (both test blocks) / Pix2Pix / best / seed 20261111 [L1]; stored 0.121059 -> half-up 0.1211 | match |
| line 73 (Epoch analysis) | 0.0868 | eval_table.csv line 38: ds003590 fold - / pooled (both test blocks) / Pix2Pix / best / seed 20261112 [L1]; stored 0.086757 -> half-up 0.0868 | match |
| line 73 (Epoch analysis) | 0.0892 | eval_table.csv line 44: ds003590 fold - / pooled (both test blocks) / Pix2Pix / best / seed 20261113 [L1]; stored 0.089201 -> half-up 0.0892 | match |
| line 73 (Epoch analysis) | 20261111 | eval_table.csv line 32: ds003590 fold - / pooled (both test blocks) / Pix2Pix / best / seed 20261111 [seed]; stored 20261111 | match |
| line 73 (Epoch analysis) | 0.0951 | eval_table.csv line 29: ds003590 fold - / pooled (both test blocks) / Pix2Pix / final / seed 20261111 [L1]; stored 0.095086 -> half-up 0.0951 | match |
| line 73 (Epoch analysis) | 0.0897 | eval_table.csv line 53: ds003590 fold - / pooled (both test blocks) / Pix2Pix / extension ep200 (exploratory) / seed 20261111 [L1]; stored 0.089733 -> half-up 0.0897 | match |
| line 73 (Epoch analysis) | 0.0966 | eval_table.csv line 54: ds003590 fold - / pooled (both test blocks) / Pix2Pix / extension ep500 (exploratory) / seed 20261111 [L1]; stored 0.096646 -> half-up 0.0966 | match |
| line 73 (Epoch analysis) | 0.0936 | eval_table.csv line 55 / epoch_table.csv line 16: stored 0.093650 -> half-up 0.0937; text has 0.0936 | MISMATCH (rounding) |
| line 73 (Epoch analysis) | 0.0755 | eval_table.csv line 47: ds003590 fold - / pooled (both test blocks) / Lookup (gray-level LUT) / n/a (fit on training slices) / seed - [L1]; stored 0.075534 -> half-up 0.0755 | match |
| line 73 (Epoch analysis) | 0 | small count (seeds, folds, donors, layers); checked by reading, not by value match | n/a |
| line 73 (Epoch analysis) | 92 | eval_table.csv line 53: ds003590 fold - / pooled (both test blocks) / Pix2Pix / extension ep200 (exploratory) / seed 20261111 [n_slices]; stored 92 | match |
| line 75 (Epoch analysis) | 0.2644 | eval_table.csv line 58: Ahead fold A / whole / Pix2Pix / final / seed 20261115 [L1]; stored 0.264365 -> half-up 0.2644 | match |
| line 75 (Epoch analysis) | 0.2647 | eval_table.csv line 59: Ahead fold A / whole / Pix2Pix / final / seed 20261116 [L1]; stored 0.264701 -> half-up 0.2647 | match |
| line 75 (Epoch analysis) | 0.2635 | eval_table.csv line 60: Ahead fold A / whole / Pix2Pix / final / seed 20261117 [L1]; stored 0.263497 -> half-up 0.2635 | match |
| line 75 (Epoch analysis) | 0.1665 | eval_table.csv line 66: Ahead fold B / whole / Pix2Pix / final / seed 20261115 [L1]; stored 0.166493 -> half-up 0.1665 | match |
| line 75 (Epoch analysis) | 0.1617 | eval_table.csv line 67: Ahead fold B / whole / Pix2Pix / final / seed 20261116 [L1]; stored 0.161737 -> half-up 0.1617 | match |
| line 75 (Epoch analysis) | 0.1372 | eval_table.csv line 68: Ahead fold B / whole / Pix2Pix / final / seed 20261117 [L1]; stored 0.137213 -> half-up 0.1372 | match |
| line 75 (Epoch analysis) | 20261115 | eval_table.csv line 61: Ahead fold A / whole / Pix2Pix / best / seed 20261115 [seed]; stored 20261115 | match |
| line 75 (Epoch analysis) | 0.2555 | eval_table.csv line 61: Ahead fold A / whole / Pix2Pix / best / seed 20261115 [L1]; stored 0.255521 -> half-up 0.2555 | match |
| line 75 (Epoch analysis) | 0.2976 | eval_table.csv line 62: Ahead fold A / whole / Pix2Pix / best / seed 20261116 [L1]; stored 0.297604 -> half-up 0.2976 | match |
| line 75 (Epoch analysis) | 0.2683 | eval_table.csv line 63: Ahead fold A / whole / Pix2Pix / best / seed 20261117 [L1]; stored 0.268257 -> half-up 0.2683 | match |
| line 75 (Epoch analysis) | 0.1595 | eval_table.csv line 69: Ahead fold B / whole / Pix2Pix / best / seed 20261115 [L1]; stored 0.159450 -> half-up 0.1595 | match |
| line 75 (Epoch analysis) | 0.1572 | eval_table.csv line 70: Ahead fold B / whole / Pix2Pix / best / seed 20261116 [L1]; stored 0.157185 -> half-up 0.1572 | match |
| line 75 (Epoch analysis) | 0.1534 | eval_table.csv line 71: Ahead fold B / whole / Pix2Pix / best / seed 20261117 [L1]; stored 0.153366 -> half-up 0.1534 | match |
| line 81 (External datasets) col 3 | 3 | small count (seeds, folds, donors, layers); checked by reading, not by value match | n/a |
| line 81 (External datasets) col 4 | 0.0951 | eval_table.csv line 29: ds003590 fold - / pooled (both test blocks) / Pix2Pix / final / seed 20261111 [L1]; stored 0.095086 -> half-up 0.0951 | match |
| line 81 (External datasets) col 5 | 0.4277 | eval_table.csv line 29: ds003590 fold - / pooled (both test blocks) / Pix2Pix / final / seed 20261111 [SSIM]; stored 0.427734 -> half-up 0.4277 | match |
| line 81 (External datasets) col 6 | 16.23 | eval_table.csv line 78: ds003590 fold - / pooled (both test blocks), mean over 3 seeds / Pix2Pix / final / seed 20261111/12/13 [PSNR_dB]; stored 16.229264 -> half-up 16.23 | match |
| line 81 (External datasets) col 8 | 0 | small count (seeds, folds, donors, layers); checked by reading, not by value match | n/a |
| line 82 (External datasets) col 4 | 0.0755 | eval_table.csv line 47: ds003590 fold - / pooled (both test blocks) / Lookup (gray-level LUT) / n/a (fit on training slices) / seed - [L1]; stored 0.075534 -> half-up 0.0755 | match |
| line 82 (External datasets) col 5 | 0.5665 | eval_table.csv line 47: ds003590 fold - / pooled (both test blocks) / Lookup (gray-level LUT) / n/a (fit on training slices) / seed - [SSIM]; stored 0.566525 -> half-up 0.5665 | match |
| line 82 (External datasets) col 6 | 18.40 | eval_table.csv line 47: ds003590 fold - / pooled (both test blocks) / Lookup (gray-level LUT) / n/a (fit on training slices) / seed - [PSNR_dB]; stored 18.396250 -> half-up 18.40 | match |
| line 83 (External datasets) col 4 | 0.1637 | eval_table.csv line 50: ds003590 fold - / pooled (both test blocks) / Mean image / n/a (fit on training slices) / seed - [L1]; stored 0.163724 -> half-up 0.1637 | match |
| line 83 (External datasets) col 5 | 0.4032 | eval_table.csv line 50: ds003590 fold - / pooled (both test blocks) / Mean image / n/a (fit on training slices) / seed - [SSIM]; stored 0.403194 -> half-up 0.4032 | match |
| line 83 (External datasets) col 6 | 13.94 | eval_table.csv line 50: ds003590 fold - / pooled (both test blocks) / Mean image / n/a (fit on training slices) / seed - [PSNR_dB]; stored 13.943643 -> half-up 13.94 | match |
| line 84 (External datasets) col 3 | 3 | small count (seeds, folds, donors, layers); checked by reading, not by value match | n/a |
| line 84 (External datasets) col 4 | 0.2642 | DERIVED mean over 3 seeds of eval_table [L1] ('Ahead (R2*->thionin, 1 ch)', 'A', 'whole', 'final'); stored 0.2641876666666666666666666667 -> half-up 0.2642 | match (derived) |
| line 84 (External datasets) col 5 | 0.1842 | DERIVED mean over 3 seeds of eval_table [SSIM] ('Ahead (R2*->thionin, 1 ch)', 'A', 'whole', 'final'); stored 0.1841783333333333333333333333 -> half-up 0.1842 | match (derived) |
| line 84 (External datasets) col 6 | 10.79 | DERIVED mean over 3 seeds of eval_table [PSNR_dB] ('Ahead (R2*->thionin, 1 ch)', 'A', 'whole', 'final'); stored 10.792435 -> half-up 10.79 | match (derived) |
| line 84 (External datasets) col 8 | 336 | eval_table.csv line 60: Ahead fold A / whole / Pix2Pix / final / seed 20261117 [n_slices_pix2pix_L1_below_lookup]; stored 336 | match |
| line 85 (External datasets) col 4 | 0.3375 | eval_table.csv line 56: Ahead fold A / whole / Lookup (gray-level LUT) / n/a (fit on training donor) / seed - [L1]; stored 0.337503 -> half-up 0.3375 | match |
| line 85 (External datasets) col 5 | 0.0872 | eval_table.csv line 56: Ahead fold A / whole / Lookup (gray-level LUT) / n/a (fit on training donor) / seed - [SSIM]; stored 0.087214 -> half-up 0.0872 | match |
| line 85 (External datasets) col 6 | 8.46 | eval_table.csv line 56: Ahead fold A / whole / Lookup (gray-level LUT) / n/a (fit on training donor) / seed - [PSNR_dB]; stored 8.458156 -> half-up 8.46 | match |
| line 86 (External datasets) col 4 | 0.3306 | eval_table.csv line 57: Ahead fold A / whole / Mean image / n/a (fit on training donor) / seed - [L1]; stored 0.330610 -> half-up 0.3306 | match |
| line 86 (External datasets) col 5 | 0.1747 | eval_table.csv line 57: Ahead fold A / whole / Mean image / n/a (fit on training donor) / seed - [SSIM]; stored 0.174668 -> half-up 0.1747 | match |
| line 86 (External datasets) col 6 | 8.57 | eval_table.csv line 57: Ahead fold A / whole / Mean image / n/a (fit on training donor) / seed - [PSNR_dB]; stored 8.569286 -> half-up 8.57 | match |
| line 87 (External datasets) col 3 | 3 | small count (seeds, folds, donors, layers); checked by reading, not by value match | n/a |
| line 87 (External datasets) col 4 | 0.1551 | DERIVED mean over 3 seeds of eval_table [L1] ('Ahead (R2*->thionin, 1 ch)', 'B', 'whole', 'final'); stored 0.1551476666666666666666666667 -> half-up 0.1551 | match (derived) |
| line 87 (External datasets) col 5 | 0.1573 | DERIVED mean over 3 seeds of eval_table [SSIM] ('Ahead (R2*->thionin, 1 ch)', 'B', 'whole', 'final'); stored 0.1572653333333333333333333333 -> half-up 0.1573 | match (derived) |
| line 87 (External datasets) col 6 | 14.58 | DERIVED mean over 3 seeds of eval_table [PSNR_dB] ('Ahead (R2*->thionin, 1 ch)', 'B', 'whole', 'final'); stored 14.578195 -> half-up 14.58 | match (derived) |
| line 87 (External datasets) col 8 | 370 | eval_table.csv line 68: Ahead fold B / whole / Pix2Pix / final / seed 20261117 [n_slices_pix2pix_L1_below_lookup]; stored 370 | match |
| line 88 (External datasets) col 4 | 0.1635 | eval_table.csv line 64: Ahead fold B / whole / Lookup (gray-level LUT) / n/a (fit on training donor) / seed - [L1]; stored 0.163516 -> half-up 0.1635 | match |
| line 88 (External datasets) col 5 | 0.0825 | eval_table.csv line 64: Ahead fold B / whole / Lookup (gray-level LUT) / n/a (fit on training donor) / seed - [SSIM]; stored 0.082525 -> half-up 0.0825 | match |
| line 88 (External datasets) col 6 | 13.85 | eval_table.csv line 64: Ahead fold B / whole / Lookup (gray-level LUT) / n/a (fit on training donor) / seed - [PSNR_dB]; stored 13.849666 -> half-up 13.85 | match |
| line 89 (External datasets) col 4 | 0.1879 | eval_table.csv line 65: Ahead fold B / whole / Mean image / n/a (fit on training donor) / seed - [L1]; stored 0.187926 -> half-up 0.1879 | match |
| line 89 (External datasets) col 5 | 0.2272 | eval_table.csv line 65: Ahead fold B / whole / Mean image / n/a (fit on training donor) / seed - [SSIM]; stored 0.227217 -> half-up 0.2272 | match |
| line 89 (External datasets) col 6 | 13.25 | eval_table.csv line 65: Ahead fold B / whole / Mean image / n/a (fit on training donor) / seed - [PSNR_dB]; stored 13.247393 -> half-up 13.25 | match |
| line 91 (External datasets) | 92 | eval_table.csv line 29: ds003590 fold - / pooled (both test blocks) / Pix2Pix / final / seed 20261111 [n_slices]; stored 92 | match |
| line 91 (External datasets) | 20261111 | eval_table.csv line 32: ds003590 fold - / pooled (both test blocks) / Pix2Pix / best / seed 20261111 [seed]; stored 20261111 | match |
| line 91 (External datasets) | 0.1372 | eval_table.csv line 68: Ahead fold B / whole / Pix2Pix / final / seed 20261117 [L1]; stored 0.137213 -> half-up 0.1372 | match |
| line 91 (External datasets) | 0.1665 | eval_table.csv line 66: Ahead fold B / whole / Pix2Pix / final / seed 20261115 [L1]; stored 0.166493 -> half-up 0.1665 | match |
| line 91 (External datasets) | 370 | eval_table.csv line 68: Ahead fold B / whole / Pix2Pix / final / seed 20261117 [n_slices_pix2pix_L1_below_lookup]; stored 370 | match |
| line 99 (Outlier findings (post hoc)) | 0.1593 | outputs/closeout/diagnostics/table5_pix2pix_vs_lookup_variants.csv; stored 0.15925708619732 -> half-up 0.1593 | match (other file) |
| line 99 (Outlier findings (post hoc)) | 0.1487 | eval_table.csv line 14: NextBrain fold 4 / excl_flagged / Pix2Pix / best / seed 1234 [L1]; stored 0.148730 -> half-up 0.1487 | match |
| line 99 (Outlier findings (post hoc)) | 0.1701 | epoch_table.csv line 5: NextBrain / fold 4 (P85-18) / seed 1234 / best-validation checkpoint (primary) [test_L1_lookup_whole]; stored 0.170147 -> half-up 0.1701 | match |
| line 99 (Outlier findings (post hoc)) | 0.1560 | eval_table.csv line 15: NextBrain fold 4 / excl_flagged / Lookup (gray-level LUT) / n/a (fit on training donors) / seed - [L1]; stored 0.156017 -> half-up 0.1560 | match |
| line 99 (Outlier findings (post hoc)) | 0.1541 | outputs/closeout/diagnostics/table5_pix2pix_vs_lookup_variants.csv; stored 0.15405625260211078 -> half-up 0.1541 | match (other file) |
| line 99 (Outlier findings (post hoc)) | 0.1431 | eval_table.csv line 20: NextBrain fold 5 / excl_flagged / Pix2Pix / best / seed 1234 [L1]; stored 0.143088 -> half-up 0.1431 | match |
| line 99 (Outlier findings (post hoc)) | 0.2084 | outputs/closeout/diagnostics/table5_pix2pix_vs_lookup_variants.csv; stored 0.2084 -> half-up 0.2084 | match (other file) |
| line 99 (Outlier findings (post hoc)) | 0.2007 | eval_table.csv line 21: NextBrain fold 5 / excl_flagged / Lookup (gray-level LUT) / n/a (fit on training donors) / seed - [L1]; stored 0.200710 -> half-up 0.2007 | match |
| line 100 (Outlier findings (post hoc)) | 0.2084 | eval_table.csv line 18: NextBrain fold 5 / whole / Lookup (gray-level LUT) / n/a (fit on training donors) / seed - [L1]; stored 0.208364 -> half-up 0.2084 | match |
| line 100 (Outlier findings (post hoc)) | +0.0435 | outputs/closeout/diagnostics/table4_lookup_in_vs_cross.csv; stored 0.043508139812594854 -> half-up 0.0435 | match (other file) |
| line 100 (Outlier findings (post hoc)) | -0.0047 | outputs/closeout/diagnostics/table4_lookup_in_vs_cross.csv; stored -0.004667372374532686 -> half-up -0.0047 | match (other file) |
| line 100 (Outlier findings (post hoc)) | +0.0298 | outputs/closeout/diagnostics/table4_lookup_in_vs_cross.csv; stored 0.029752595206478744 -> half-up 0.0298 | match (other file) |
| line 100 (Outlier findings (post hoc)) | -0.0040 | outputs/closeout/diagnostics/table4_lookup_in_vs_cross.csv; stored -0.003986055048536025 -> half-up -0.0040 | match (other file) |
| line 100 (Outlier findings (post hoc)) | +0.0033 | outputs/closeout/diagnostics/table4_lookup_in_vs_cross.csv; stored 0.003266656807327989 -> half-up 0.0033 | match (other file) |
| line 100 (Outlier findings (post hoc)) | 1013 | eval_table.csv line 17: NextBrain fold 5 / whole / Pix2Pix / best / seed 1234 [n_slices_pix2pix_L1_below_lookup]; stored 1013 | match |
| line 100 (Outlier findings (post hoc)) | 1077 | eval_table.csv line 18: NextBrain fold 5 / whole / Lookup (gray-level LUT) / n/a (fit on training donors) / seed - [n_slices]; stored 1077 | match |
| line 101 (Outlier findings (post hoc)) | +0.0144 | DERIVED Pix2Pix minus lookup L1, eval_table NextBrain fold 3 whole best seed 1234; stored 0.014395 -> half-up 0.0144 | match (derived) |
| line 101 (Outlier findings (post hoc)) | +0.0085 | average_row_protocol_basis.md line 15: / 3 / P58-16 / whole / 1045 / 40 / 0.1380 / 0.4766 / 13.64 /; stored 0.0085 -> half-up 0.0085 | match |
| line 101 (Outlier findings (post hoc)) | +0.0197 | average_row_protocol_basis.md line 15: / 3 / P58-16 / whole / 1045 / 40 / 0.1380 / 0.4766 / 13.64 /; stored 0.0197 -> half-up 0.0197 | match |
| line 101 (Outlier findings (post hoc)) | 7.24 | outputs/closeout/diagnostics/table3_HE_Lab_shift.csv deltaE P58-16 = 7.2449 | match (other file) |
| line 102 (Outlier findings (post hoc)) | 0.3375 | epoch_table.csv line 17: Ahead / donor 152017 (trained on 122017) / fold A seed 20261115 / final checkpoint [test_L1_lookup_whole]; stored 0.337503 -> half-up 0.3375 | match |
| line 102 (Outlier findings (post hoc)) | 0.2644 | eval_table.csv line 58: Ahead fold A / whole / Pix2Pix / final / seed 20261115 [L1]; stored 0.264365 -> half-up 0.2644 | match |
| line 102 (Outlier findings (post hoc)) | 0.2647 | eval_table.csv line 59: Ahead fold A / whole / Pix2Pix / final / seed 20261116 [L1]; stored 0.264701 -> half-up 0.2647 | match |
| line 102 (Outlier findings (post hoc)) | 0.1635 | epoch_table.csv line 23: Ahead / donor 122017 (trained on 152017) / fold B seed 20261115 / final checkpoint [test_L1_lookup_whole]; stored 0.163516 -> half-up 0.1635 | match |
| line 102 (Outlier findings (post hoc)) | 0.443 | outputs/dataset3/test_scores/fold{A,B}_baselines.json shift median_thionin_in_mask | match (other file) |
| line 102 (Outlier findings (post hoc)) | 0.733 | outputs/dataset3/test_scores/fold{A,B}_baselines.json shift median_thionin_in_mask | match (other file) |
| line 102 (Outlier findings (post hoc)) | 0.569 | outputs/dataset3/test_scores/fold{A,B}_baselines.json shift median_thionin_in_mask | match (other file) |
| line 102 (Outlier findings (post hoc)) | 0.341 | outputs/dataset3/test_scores/fold{A,B}_baselines.json shift median_thionin_in_mask | match (other file) |
| line 102 (Outlier findings (post hoc)) | 0.724 | outputs/dataset3/diagnostics/diagnostics_fold{A,B}.json mean_pearson_r (range/min/max checked) | match (other file) |
| line 102 (Outlier findings (post hoc)) | 20261115 | eval_table.csv line 58: Ahead fold A / whole / Pix2Pix / final / seed 20261115 [seed]; stored 20261115 | match |
| line 102 (Outlier findings (post hoc)) | 0.353 | outputs/dataset3/diagnostics/diagnostics_fold{A,B}.json mean_pearson_r (range/min/max checked) | match (other file) |
| line 102 (Outlier findings (post hoc)) | 0.2644 | eval_table.csv line 58: Ahead fold A / whole / Pix2Pix / final / seed 20261115 [L1]; stored 0.264365 -> half-up 0.2644 | match |
| line 102 (Outlier findings (post hoc)) | 0.1502 | outputs/dataset3/diagnostics/diagnostics_fold{A,B}.json L1_calibrated_oracle (min/max checked) | match (other file) |
| line 102 (Outlier findings (post hoc)) | 20261115 | eval_table.csv line 66: Ahead fold B / whole / Pix2Pix / final / seed 20261115 [seed]; stored 20261115 | match |
| line 102 (Outlier findings (post hoc)) | 0.1665 | eval_table.csv line 66: Ahead fold B / whole / Pix2Pix / final / seed 20261115 [L1]; stored 0.166493 -> half-up 0.1665 | match |
| line 102 (Outlier findings (post hoc)) | 0.1207 | outputs/dataset3/diagnostics/diagnostics_foldB.json seed20261115_final L1_calibrated_oracle; stored 0.12072786314335342 -> half-up 0.1207 | match (other file) |
| line 102 (Outlier findings (post hoc)) | 1 | small count (seeds, folds, donors, layers); checked by reading, not by value match | n/a |
| line 102 (Outlier findings (post hoc)) | 3 | small count (seeds, folds, donors, layers); checked by reading, not by value match | n/a |
| line 106 (Limitations) | 2 | small count (seeds, folds, donors, layers); checked by reading, not by value match | n/a |
| line 106 (Limitations) | 92 | eval_table.csv line 29: ds003590 fold - / pooled (both test blocks) / Pix2Pix / final / seed 20261111 [n_slices]; stored 92 | match |
| line 106 (Limitations) | 0.1372 | eval_table.csv line 68: Ahead fold B / whole / Pix2Pix / final / seed 20261117 [L1]; stored 0.137213 -> half-up 0.1372 | match |
| line 106 (Limitations) | 0.1665 | eval_table.csv line 66: Ahead fold B / whole / Pix2Pix / final / seed 20261115 [L1]; stored 0.166493 -> half-up 0.1665 | match |

