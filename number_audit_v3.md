# number_audit_v3 (read-only)

Audited 2026-11-19 against HEAD `74f9c13` (tag `2d-final-v2`). Nothing in the repo was changed except writing this file; the docx was not edited and nothing was committed.

## 1. Result

**`~/Downloads/Manuscript_Draft_v1.docx` exists** (20,912 bytes, modified Nov 19 21:14). It is `Manuscript_Draft_v0_corrected.docx` with 7 paragraphs changed (section 4).

**Numeric mismatches: 0. Claim-level mismatches: 0.** The three items of `number_audit_v2.md` are fixed (0.555 -> 0.554, 0.426 -> 0.425, "0.52" -> "0.491 and 0.515"). No new mismatch was introduced by the edits. The double-rounding scan found no remaining case (section 3).

- Numbers extracted: 559; audited: **337**; not audited: 222 (small integers, labels, section numbers, years, units, identifiers; categories in section 8).
- **NO SOURCE: 0** after resolution: 3 integer-looking tokens are git commit ids (`70167959`, `6865544` twice) and all exist (`git cat-file`).

### How each number is tied to its source

| tie | meaning | decimals | integers and ids | all |
|---|---|---:|---:|---:|
| R | source cell re-read now (CSV cell, basis-table cell, QC table cell, config value) and re-rounded half-up | 139 | 38 | 177 |
| H | hand-adjudicated now against a full-precision value read from JSON/CSV/log (ranges, spreads, derived differences) | 33 | 0 | 33 |
| O | value reproduced from another stored file or a stored difference (not a cell re-read for this number) | 0 | 44 | 44 |
| K | value reproduced; row chosen by keyword context | 0 | 40 | 40 |
| V | value only (nothing but the value was matched) | 0 | 43 | 43 |
| **total** | | **172** | **165** | **337** |

**Every decimal (2 or more places) is tied by a source-cell re-read (R) or a full-precision hand check (H): 172 of 172.** The O, K and V ties are all integers: counts of slices/blocks/records/epochs, seeds, and config constants, plus hash ids. Those were matched by value (and the first audit's manual review) but not re-read cell by cell. R and H here are redone on the v1 numbers with the current files, not copied from v2; the v2 row tie was used only to locate the source, then the cell was read again.

## 2. Sources and rule

Half-up rounding (`Decimal`, ROUND_HALF_UP) of the full-precision stored value to the decimals written. Sources: `results/eval_table.csv`, `results/epoch_table.csv`, `outputs/closeout/average_row_protocol_basis.json` (full precision; the `.md` shows the same values at 4 dp), `qc/dataset2_full_qc.md`. Numbers that none of them contain were looked up in the other stored files (diagnostics JSON, `qc_run.log`, configs, splits, score files), 168 files in all. For basis-table numbers the cell in `average_row_protocol_basis.md` was re-read and a JSON value that rounds to it exists.

## 3. Double-rounding and exact-tie scans

- **Double-rounding scan:** every full-precision stored value (CSV cells, basis JSON, diagnostics JSON, split JSON) rounded to d+1 or d+2 decimals and then to d decimals was compared with the single rounding; any docx number equal to a wrong double-rounded value was reviewed. **1 hit, a false alarm:** `0.167` (6.4, calibrated L1 range 0.147 to 0.167): a stored 0.166493 would double-round to 0.167, but the number comes from the max calibrated L1 0.1671508 -> 0.167 (H). The two v0 hits (`0.555`, `0.426`) are gone.
- **Exact ties** (stored 6-dp value exactly half-way at the written precision): 11 cells in the two CSVs. The docx uses the half-up value where it uses the cell at all: 0.0937 (from 0.093650); 0.1595 (from 0.159450); 0.0937 (from 0.093650); 0.1595 (from 0.159450). None uses the round-down value.

## 4. The eight requested edits

| # | edit | landed? | evidence |
|---|---|---|---|
| 1 | Pearson r upper bound 0.554 | **yes** | 6.4 now reads "0.477 to 0.554 (B)"; `0.555` occurs 0 times. `diagnostics_foldB.json` seed 20261117 best `mean_pearson_r` = 0.5544801861 -> 0.554 (H) |
| 2 | SSIM lower bound 0.425 | **yes** | 6.2 reads "0.567 vs 0.425-0.430"; `0.426` occurs 0 times. `eval_table.csv` line 41 [SSIM] = 0.425462 -> 0.425; the other two final-epoch cells are 0.427734 and 0.429961 (lines 29, 35) -> 0.430 as the maximum (R) |
| 3 | IoU wording "0.491 and 0.515", no "0.52" | **yes** | Limitations now reads "the two lowest identity-orientation mask overlaps in QC were 0.491 on validation slice 2 and 0.515 on training slice 620"; the string `0.52` (as a number) occurs 0 times. `qc/dataset2_full_qc.md` line 217: val slice 2 = 0.491; line 216: train slice 620 = 0.515 (R). They are the two lowest of the 248 rows |
| 4 | SSIM range 0.08 to 0.23 | **yes, and correct** | 6.4 reads "SSIM 0.08 to 0.23 throughout" (was 0.20). Over all Dataset #3 rows of `eval_table.csv`: minimum 0.082525 -> 0.08, maximum 0.227217 (mean image, fold B) -> 0.23 (R). The earlier 0.20 omitted the fold B mean image |
| 5 | Abstract 92-slice sentence naming the seed 20261112 best-validation exception (2 of 92) | **yes** | Abstract now says Pix2Pix did not beat the lookup on any of 92 slices "for the three final-epoch checkpoints or for exploratory snapshots at epochs 200, 500 and 1,000; one best-validation checkpoint (seed 20261112) was below the lookup on 2 of 92 slices". `eval_table.csv` column `n_slices_pix2pix_L1_below_lookup`: 0 on lines 29, 35, 41 (final), 53-55 (ext 200/500/1000), 0 on lines 32 and 44 (best seeds 20261111, 20261113), **2 on line 38 (best, seed 20261112, epoch 52)** (R) |
| 6 | Intro contribution (1) states only fold 5 was pre-registered | **yes** | Contribution (1) now reads "... (NextBrain folds 1 to 4 were hashed after evaluation; only fold 5 was pre-registered as confirmatory)". Lock evidence: `LOCK_HASHES.txt` line 1 (fold 5 scoring lock 2026-11-05T22:53:26Z, before any fold 5 checkpoint was scored), line 10 (Dataset #2 split lock, before scoring), line 70 (Dataset #3, before scoring). **Nuance:** `out/r4m_audit/LOCK_HASHES.txt` line 48 shows the NextBrain pre-registration *document* hashed 2026-10-30T00:03:56Z, before any split or baseline; what was hashed after evaluation for folds 1-4 are the results, histories and checkpoints (lines 100, 105, 110, 115). "Folds 1 to 4 were hashed after evaluation" is true of the results only; consider "their results" |
| 7 | init gain 0.02 | **yes** | 4.2 now reads "normal initialization (gain 0.02, hard-coded in the training scripts)". Re-read now: `scripts/train_nextbrain_fold.py:45`, `scripts/dataset2_train.py:25`, `scripts/dataset3_train.py:35`, `run_lopo.py:101` all call `networks.init_net(..., "normal", 0.02)`; default `models/networks.py:74` `init_gain=0.02` (R) |
| 8 | in-donor lookup described as alternating blocks | **NO: not in the docx** | The v1 docx contains no description of the in-donor lookup at all: no occurrence of "in-donor", "alternating", "halves" or "swapped" in any paragraph, table, footnote or comment (the only substring hit of a broad search was "in donor" inside "NextBrain donor-mean" in 5 Evaluation Protocol, paragraph 4). The sentence exists only in `paper/2d_sections.md` (line 101, now fixed there, tag `2d-final-v2`). If the docx should carry it, text is needed, e.g. "the in-donor variant fits the LUT on alternate blocks (sorted block IDs, i % 2) of the donor's own test slices, scores it on the other blocks, then swaps and averages" |

Also changed in v1 (header, not numbers): "Draft v1, Nov 19, 2026 ... (repository tag 2d-final-v2, local, not pushed)". That tag exists (`e5b570f`, commit `74f9c13`) and is not pushed.

## 5. [VERIFY] tags in the docx

**None.** The string `VERIFY` occurs 0 times in `document.xml`, the footnotes or the footer, and there are no comment parts. (The docx uses a different tag, UNVERIFIED, which is not a `[VERIFY]` tag; it occurs 6 times, listed below. `[VERIFY]` tags exist only in `paper/2d_sections.md`.)

| location | UNVERIFIED marker |
|---|---|
| Retrospective Multi-Dataset Ev / 2 | legend ("UNVERIFIED = not confirmed against a source") |
| 3 Data [DRAFT] / T1r1 | ...I \| H&E (RGB) \| CC BY-NC-ND per project notes; question to Prof. Iglesias open (UNVERIFIED), so code-only release \| |
| 4 Methods / 3 | ... identical (declared in the protocol). The exact launch commands were not read (UNVERIFIED). |
| 4 Methods / 5 | ...-out. Dataset #2: contiguous blocks along the sectioning axis (axis 2 inferred, UNVERIFIED), seed 20261111, 7 block |
| 6.4 Dataset #3 [DRAFT] / 2 | ...sign thionin-to-R2* voxel correlation between donors (-0.157 vs +0.279) remains UNVERIFIED. Files: outputs/dataset3 |
| 8 Limitations [DRAFT] / 4 | ...Registration accuracy is UNVERIFIED for Datasets #2 and #3 ( |

## 6. Other observations

- The other changes of v1 relative to `v0_corrected`: none outside the 7 paragraphs above (a paragraph-level diff of all 96 blocks shows exactly 7 replaced blocks: header, abstract, contribution (1), 4.2, 6.2 para 3, 6.4 para 2, limitations para 4).
- `outputs/dataset3` and other sources were unchanged since v2 (HEAD only added docs, 18 small input files and one md sentence).
- 6.4 still says "stored first-pass L1 reproduced for all 16 arms" and the Ahead diagnostics numbers; all re-read from `diagnostics_fold{A,B}.json` (H).

## 7. Differences from the v2 audit of v0_corrected

| location | v0_corrected | v1 | verdict now |
|---|---|---|---|
| 6.4 Pearson r | 0.555 | 0.554 | correct |
| 6.2 SSIM | 0.426 | 0.425 | correct |
| 6.4 SSIM range | 0.20 | 0.23 | correct |
| 8 Limitations | 0.52 | 0.491 / 0.515 | correct |
| Abstract | "any of 92 test slices, for three seeds or for exploratory snapshots up to 1,000 epochs" | final-epoch and 200/500/1,000 snapshots; seed 20261112 best-validation 2 of 92 | correct |
| 4.2 | gain 0.02 | gain 0.02, hard-coded in the training scripts | correct |

## 8. Numbers not audited as results

| category | count |
|---|---:|
| n/a (small integer, not audited) | 80 |
| n/a (label/index) | 76 |
| n/a (section number) | 26 |
| n/a (year) | 20 |
| n/a (unit/size) | 7 |
| n/a (1-decimal, not audited) | 6 |
| n/a (date) | 3 |
| n/a (identifier) | 3 |
| n/a (citation id) | 1 |

## 9. Per-number table (audited numbers)

Tie: R, H, O, K, V as in section 1.

| location | number | tie | source and value |
|---|---|---|---|
| Abstract [DRAFT] / para 2 | 0.1428 | R | eval_table.csv line 72 [L1] = 0.142812 -> half-up 0.1428 |
| Abstract [DRAFT] / para 2 | 0.1547 | R | eval_table.csv line 73 [L1] = 0.154660 -> half-up 0.1547 |
| Abstract [DRAFT] / para 2 | -0.0118 | H | basis.json /protocol/paired_L1_mean_of_donor_means = -0.01184823 -> half-up -0.0118 |
| Abstract [DRAFT] / para 2 | 95% | K | average_row_protocol_basis.md line 11: \| fold \| donor \| population \| n slices \| n blocks \| Pix2Pix (L1 / SSIM / PSNR) \| Lookup (L = 95 |
| Abstract [DRAFT] / para 2 | -0.0347 | R | average_row_protocol_basis.md line 18 cell -0.0347 |
| Abstract [DRAFT] / para 2 | +0.0055 | R | average_row_protocol_basis.md line 18 cell 0.0055 |
| Abstract [DRAFT] / para 2 | -0.0543 | R | average_row_protocol_basis.md line 17 cell -0.0543 |
| Abstract [DRAFT] / para 2 | 95% | V | average_row_protocol_basis.md line 11: \| fold \| donor \| population \| n slices \| n blocks \| Pix2Pix (L1 / SSIM / PSNR) \| Lookup (L = 95 |
| Abstract [DRAFT] / para 2 | -0.0615 | R | average_row_protocol_basis.md line 17 cell -0.0615 |
| Abstract [DRAFT] / para 2 | -0.0452 | R | average_row_protocol_basis.md line 17 cell -0.0452 |
| Abstract [DRAFT] / para 2 | 92 | R | eval_table.csv n_slices = 92 for ds003590 pooled rows (lines 29, 35, 41, 78) |
| Abstract [DRAFT] / para 2 | 200 | R | eval_table.csv epoch column = 200 (ds003590 extension rows, lines 53) |
| Abstract [DRAFT] / para 2 | 500 | R | eval_table.csv epoch column = 500 (ds003590 extension rows, lines 54) |
| Abstract [DRAFT] / para 2 | 1,000 | R | eval_table.csv line 55 [epoch] = 1000 -> half-up 1000 |
| Abstract [DRAFT] / para 2 | 20261112 | R | eval_table.csv line 38: seed 20261112, best checkpoint (epoch 52) |
| Abstract [DRAFT] / para 2 | 92 | R | eval_table.csv n_slices = 92 for ds003590 pooled rows (lines 29, 35, 41, 78) |
| Abstract [DRAFT] / para 2 | 12 | K | eval_table.csv line 23: NextBrain (MRI->H&E) \| donor EX9-19 \| fold 5 \| whole \| Pix2Pix \| final \| seed 1234 \| ep 100 [PSNR_dB] = 12.183682 |
| Abstract [DRAFT] / para 2 | 15 | K | eval_table.csv line 71: Ahead (R2*->thionin, 1 ch) \| donor 122017 (trained on 152017) \| fold B \| whole \| Pix2Pix \| best \| seed 2026111 = 14.706515 |
| Abstract [DRAFT] / para 2 | 0.2635 | R | eval_table.csv line 60 [L1] = 0.263497 -> half-up 0.2635 |
| Abstract [DRAFT] / para 2 | 0.2647 | R | eval_table.csv line 59 [L1] = 0.264701 -> half-up 0.2647 |
| Abstract [DRAFT] / para 2 | 0.3375 | R | epoch_table.csv line 17 [test_L1_lookup_whole] = 0.337503 -> half-up 0.3375 |
| Abstract [DRAFT] / para 2 | 0.1372 | R | eval_table.csv line 68 [L1] = 0.137213 -> half-up 0.1372 |
| Abstract [DRAFT] / para 2 | 0.1665 | R | eval_table.csv line 66 [L1] = 0.166493 -> half-up 0.1665 |
| Abstract [DRAFT] / para 2 | 0.1635 | R | eval_table.csv line 64 [L1] = 0.163516 -> half-up 0.1635 |
| Abstract [DRAFT] / para 2 | 0.0293 | H | diagnostics_foldB.json max-min over the 3 final-epoch arms of L1_uncalibrated_recomputed = 0.0292795759 -> half-up 0.0293 |
| Abstract [DRAFT] / para 2 | 0.0043 | H | diagnostics_foldB.json max-min over the 3 final-epoch arms of L1_calibrated_oracle = 0.0042946422 -> half-up 0.0043 |
| 1 Introduction [PLANNED] / para 2 | 12 | V | eval_table.csv line 11: NextBrain (MRI->H&E) \| donor P85-18 \| fold 4 \| whole \| Pix2Pix \| best \| seed 1234 \| ep 4 [PSNR_dB] = 12.438910 |
| 2 Related Work [PLANNED] / para 2 | 25 | O | derived % (eval_table.csv): DERIVED P2P(line 35)-lut(line 47) [L1] ds003590 (T2w->Nissl RGB) fold - final seed 20261112 pct of baseline = 25.29721714724494929435750788 |
| 3 Data [DRAFT] / table T1r3 | 12 | V | eval_table.csv line 81: Ahead (R2*->thionin, 1 ch) \| 2 held-out donors (leave-one-donor-out) \| fold A+B \| whole, mean of 2 donors (see = 12.430937 |
| 3 Data [DRAFT] / table T1r3 | 15 | V | eval_table.csv line 71: Ahead (R2*->thionin, 1 ch) \| donor 122017 (trained on 152017) \| fold B \| whole \| Pix2Pix \| best \| seed 2026111 = 14.706515 |
| 3 Data [DRAFT] / para 2 | 21 | O | other file outputs/nextbrain_fold1_he/history.csv: outputs/nextbrain_fold1_he/history.csv = 21 |
| 3 Data [DRAFT] / para 2 | 600 | O | other file DATASET3_SHEET.md: DATASET3_SHEET.md = 600 |
| 3 Data [DRAFT] / para 2 | 12 | V | eval_table.csv line 81: Ahead (R2*->thionin, 1 ch) \| 2 held-out donors (leave-one-donor-out) \| fold A+B \| whole, mean of 2 donors (see = 12.430937 |
| 4 Methods / para 2 | 72 | O | other file outputs/nextbrain_analysis_addendum2.md: outputs/nextbrain_analysis_addendum2.md = 72 |
| 4 Methods / para 2 | 38 | V | average_row_protocol_basis.md line 9: Basis: each fold follows its governing document (folds 1-3 whole; fold 4 excluding the 38 = 38 |
| 4 Methods / para 2 | 28 | V | average_row_protocol_basis.md line 9: Basis: each fold follows its governing document (folds 1-3 whole; fold 4 excluding the 38 = 28 |
| 4 Methods / para 2 | 34 | O | derived % (eval_table.csv): DERIVED P2P(line 30)-lut(line 48) [L1] ds003590 (T2w->Nissl RGB) fold - final seed 20261111 pct of baseline = 34.45455367095471936854155997 |
| 4 Methods / para 2 | 19 | V | average_row_protocol_basis.md line 17: \| 5 \| EX9-19 \| whole \| 1077 \| 48 \| 0.1541 / 0.4953 / 13.24 \| 0.2084 / 0.4584 / 12.33 \| 0.2 = 19 |
| 4 Methods / para 2 | 48 | V | eval_table.csv line 17: NextBrain (MRI->H&E) \| donor EX9-19 \| fold 5 \| whole \| Pix2Pix \| best \| seed 1234 \| ep 17 [n_blocks] = 48 |
| 4 Methods / para 2 | 256 | O | other file DATASET2_SHEET.md: DATASET2_SHEET.md = 256 |
| 4 Methods / para 2 | 25 | O | derived % (eval_table.csv): DERIVED P2P(line 35)-lut(line 47) [L1] ds003590 (T2w->Nissl RGB) fold - final seed 20261112 pct of baseline = 25.29721714724494929435750788 |
| 4 Methods / para 2 | 10 | V | eval_table.csv line 62: Ahead (R2*->thionin, 1 ch) \| donor 152017 (trained on 122017) \| fold A \| whole \| Pix2Pix \| best \| seed 2026111 = 9.593828 |
| 4 Methods / para 2 | 99 | O | other file PROTOCOL_DATASET2.md: PROTOCOL_DATASET2.md = 99 |
| 4 Methods / para 2 | 394 | O | other file PROTOCOL_DATASET3.md: PROTOCOL_DATASET3.md = 394 |
| 4 Methods / para 2 | 256 | O | other file DATASET2_SHEET.md: DATASET2_SHEET.md = 256 |
| 4 Methods / para 3 | 32 | O | other file configs/dataset3_pix2pix_1ch.json: configs/dataset3_pix2pix_1ch.json = 32 |
| 4 Methods / para 3 | 32 | O | other file configs/dataset3_pix2pix_1ch.json: configs/dataset3_pix2pix_1ch.json = 32 |
| 4 Methods / para 3 | 256 | O | other file configs/nextbrain_fold1_he.json: configs/nextbrain_fold1_he.json = 256 |
| 4 Methods / para 3 | 100 | V | eval_table.csv line 23: NextBrain (MRI->H&E) \| donor EX9-19 \| fold 5 \| whole \| Pix2Pix \| final \| seed 1234 \| ep 100 [epoch] = 100 |
| 4 Methods / para 3 | 0.999 | R | configs/nextbrain_fold5_he.json beta2 = 0.999 |
| 4 Methods / para 3 | 0.02 | H | basis.json /protocol/per_fold/3/paired_ci95[1] = 0.019670360 -> half-up 0.02 |
| 4 Methods / para 3 | 100 | R | eval_table.csv line 23 [epoch] = 100 -> half-up 100 |
| 4 Methods / para 3 | 50 | O | other file configs/nextbrain_fold1_he.json: configs/nextbrain_fold1_he.json = 50 |
| 4 Methods / para 3 | 50 | O | other file configs/nextbrain_fold1_he.json: configs/nextbrain_fold1_he.json = 50 |
| 4 Methods / para 3 | 1234 | K | eval_table.csv line 2: NextBrain (MRI->H&E) \| donor P57-16 \| fold 1 \| whole \| Pix2Pix \| best \| seed 1234 \| ep 53 [seed] = 1234 |
| 4 Methods / para 3 | 100 | R | eval_table.csv line 23 [epoch] = 100 -> half-up 100 |
| 4 Methods / para 3 | 53 | K | eval_table.csv line 2: NextBrain (MRI->H&E) \| donor P57-16 \| fold 1 \| whole \| Pix2Pix \| best \| seed 1234 \| ep 53 [epoch] = 53 |
| 4 Methods / para 3 | 17 | K | eval_table.csv line 17: NextBrain (MRI->H&E) \| donor EX9-19 \| fold 5 \| whole \| Pix2Pix \| best \| seed 1234 \| ep 17 [epoch] = 17 |
| 4 Methods / para 3 | 20261111 | R | eval_table.csv line 29 [seed] = 20261111 -> half-up 20261111 |
| 4 Methods / para 3 | 20261112 | R | eval_table.csv line 35 [seed] = 20261112 -> half-up 20261112 |
| 4 Methods / para 3 | 20261113 | R | eval_table.csv line 41 [seed] = 20261113 -> half-up 20261113 |
| 4 Methods / para 4 | 256 | O | other file DATASET2_SHEET.md: DATASET2_SHEET.md = 256 |
| 4 Methods / para 4 | 256 | O | other file DATASET2_SHEET.md: DATASET2_SHEET.md = 256 |
| 4 Methods / para 5 | 20261111 | R | eval_table.csv line 29 [seed] = 20261111 -> half-up 20261111 |
| 4 Methods / para 5 | 37 | O | other file outputs/nextbrain_fold1_he/history.csv: outputs/nextbrain_fold1_he/history.csv = 37 |
| 4 Methods / para 5 | 226 | O | other file SPLIT_DATASET2.md: SPLIT_DATASET2.md = 226 |
| 4 Methods / para 5 | 201 | O | other file PROTOCOL_DATASET2.md: PROTOCOL_DATASET2.md = 201 |
| 4 Methods / para 5 | 57 | O | other file LOCK_HASHES.txt: LOCK_HASHES.txt = 57 |
| 4 Methods / para 5 | 47 | V | eval_table.csv line 20: NextBrain (MRI->H&E) \| donor EX9-19 \| fold 5 \| excl_flagged \| Pix2Pix \| best \| seed 1234 \| ep 17 [n_blocks] = 47 |
| 4 Methods / para 5 | 114 | O | other file SPLIT_DATASET2.md: SPLIT_DATASET2.md = 114 |
| 4 Methods / para 5 | 92 | V | eval_table.csv line 29: ds003590 (T2w->Nissl RGB) \| held-out blocks of the single donor (within-donor) \| fold - \| pooled (both test bl = 92 |
| 4 Methods / para 5 | 96 | O | other file DATASET3_SHEET.md: DATASET3_SHEET.md = 96.39 |
| 4 Methods / para 5 | 152 | O | other file PROTOCOL_DATASET2.md: PROTOCOL_DATASET2.md = 152 |
| 4 Methods / para 5 | 378 | O | other file PROTOCOL_DATASET2.md: PROTOCOL_DATASET2.md = 378 |
| 4 Methods / para 5 | 434 | O | other file PROTOCOL_DATASET2.md: PROTOCOL_DATASET2.md = 434 |
| 4 Methods / para 5 | 20261114 | O | other file PROTOCOL_DATASET3.md: PROTOCOL_DATASET3.md = 20261114 |
| 4 Methods / para 5 | 35 | O | other file PROTOCOL_DATASET3.md: PROTOCOL_DATASET3.md = 35 |
| 4 Methods / para 5 | 12 | K | eval_table.csv line 81: Ahead (R2*->thionin, 1 ch) \| 2 held-out donors (leave-one-donor-out) \| fold A+B \| whole, mean of 2 donors (see = 12.430937 |
| 4 Methods / para 5 | 196 | O | other file PROTOCOL_DATASET3.md: PROTOCOL_DATASET3.md = 196 |
| 4 Methods / para 5 | 48 | V | eval_table.csv line 17: NextBrain (MRI->H&E) \| donor EX9-19 \| fold 5 \| whole \| Pix2Pix \| best \| seed 1234 \| ep 17 [n_blocks] = 48 |
| 4 Methods / para 5 | 15 | K | eval_table.csv line 71: Ahead (R2*->thionin, 1 ch) \| donor 122017 (trained on 152017) \| fold B \| whole \| Pix2Pix \| best \| seed 2026111 = 14.706515 |
| 4 Methods / para 5 | 359 | K | eval_table.csv line 56: Ahead (R2*->thionin, 1 ch) \| donor 152017 (trained on 122017) \| fold A \| whole \| Lookup (gray-level LUT) \| n/a = 359 |
| 4 Methods / para 5 | 176 | V | eval_table.csv line 69: Ahead (R2*->thionin, 1 ch) \| donor 122017 (trained on 152017) \| fold B \| whole \| Pix2Pix \| best \| seed 2026111 = 176 |
| 4 Methods / para 5 | 43 | O | other file BASIS_NOTE.md: BASIS_NOTE.md = 43 |
| 4 Methods / para 5 | 384 | V | eval_table.csv line 64: Ahead (R2*->thionin, 1 ch) \| donor 122017 (trained on 152017) \| fold B \| whole \| Lookup (gray-level LUT) \| n/a = 384 |
| 4 Methods / para 7 | 20261111 | R | eval_table.csv line 53 [seed] = 20261111 -> half-up 20261111 |
| 4 Methods / para 7 | 100 | K | eval_table.csv line 29: ds003590 (T2w->Nissl RGB) \| held-out blocks of the single donor (within-donor) \| fold - \| pooled (both test bl = 100 |
| 4 Methods / para 7 | 1,000 | K | eval_table.csv line 55: ds003590 (T2w->Nissl RGB) \| held-out blocks of the single donor (within-donor) \| fold - \| pooled (both test bl = 1000 |
| 4 Methods / para 7 | 200 | V | eval_table.csv line 53: ds003590 (T2w->Nissl RGB) \| held-out blocks of the single donor (within-donor) \| fold - \| pooled (both test bl = 200 |
| 4 Methods / para 7 | 500 | V | eval_table.csv line 54: ds003590 (T2w->Nissl RGB) \| held-out blocks of the single donor (within-donor) \| fold - \| pooled (both test bl = 500 |
| 4 Methods / para 7 | 1,000 | V | eval_table.csv line 55: ds003590 (T2w->Nissl RGB) \| held-out blocks of the single donor (within-donor) \| fold - \| pooled (both test bl = 1000 |
| 5 Evaluation Protocol [DRAFT / para 2 | 10 | V | eval_table.csv line 4: NextBrain (MRI->H&E) \| donor P57-16 \| fold 1 \| whole \| Mean image \| n/a (fit on training donors) \| seed \| ep = 10.059660 |
| 5 Evaluation Protocol [DRAFT / para 5 | 38 | V | average_row_protocol_basis.md line 9: Basis: each fold follows its governing document (folds 1-3 whole; fold 4 excluding the 38 = 38 |
| 5 Evaluation Protocol [DRAFT / para 6 | 10,000 | V | average_row_protocol_basis.md line 48: Method as `paired_diff.md`: mean of donor means, 95% CI from the two-stage bootstrap (dono = 10000 |
| 5 Evaluation Protocol [DRAFT / para 6 | 12345 | V | average_row_protocol_basis.md line 48: Method as `paired_diff.md`: mean of donor means, 95% CI from the two-stage bootstrap (dono = 12345 |
| 5 Evaluation Protocol [DRAFT / para 6 | 1,077 | R | eval_table.csv line 17 [n_slices] = 1077 -> half-up 1077 |
| 5 Evaluation Protocol [DRAFT / para 6 | 48 | K | eval_table.csv line 17: NextBrain (MRI->H&E) \| donor EX9-19 \| fold 5 \| whole \| Pix2Pix \| best \| seed 1234 \| ep 17 [n_blocks] = 48 |
| 5 Evaluation Protocol [DRAFT / para 6 | 34 | O | derived % (eval_table.csv): DERIVED P2P(line 30)-lut(line 48) [L1] ds003590 (T2w->Nissl RGB) fold - final seed 20261111 pct of baseline = 34.45455367095471936854155997 |
| 5 Evaluation Protocol [DRAFT / para 6 | 19 | V | average_row_protocol_basis.md line 17: \| 5 \| EX9-19 \| whole \| 1077 \| 48 \| 0.1541 / 0.4953 / 13.24 \| 0.2084 / 0.4584 / 12.33 \| 0.2 = 19 |
| 5 Evaluation Protocol [DRAFT / para 6 | 48 | R | eval_table.csv line 17 [n_blocks] = 48 -> half-up 48 |
| 5 Evaluation Protocol [DRAFT / para 6 | 1,043 | R | eval_table.csv line 20 [n_slices] = 1043 -> half-up 1043 |
| 5 Evaluation Protocol [DRAFT / para 6 | 47 | R | eval_table.csv line 20 [n_blocks] = 47 -> half-up 47 |
| 5 Evaluation Protocol [DRAFT / para 7 | 47 | K | eval_table.csv line 20: NextBrain (MRI->H&E) \| donor EX9-19 \| fold 5 \| excl_flagged \| Pix2Pix \| best \| seed 1234 \| ep 17 [n_blocks] = 47 |
| 6.1 NextBrain [DRAFT] / table T2r1 | 53 | V | eval_table.csv line 2: NextBrain (MRI->H&E) \| donor P57-16 \| fold 1 \| whole \| Pix2Pix \| best \| seed 1234 \| ep 53 [epoch] = 53 |
| 6.1 NextBrain [DRAFT] / table T2r1 | 0.1493 | R | eval_table.csv line 2 [L1] = 0.149281 -> half-up 0.1493 |
| 6.1 NextBrain [DRAFT] / table T2r1 | 0.4102 | R | eval_table.csv line 2 [SSIM] = 0.410243 -> half-up 0.4102 |
| 6.1 NextBrain [DRAFT] / table T2r1 | 12.96 | R | eval_table.csv line 2 [PSNR_dB] = 12.960214 -> half-up 12.96 |
| 6.1 NextBrain [DRAFT] / table T2r1 | 0.1501 | R | eval_table.csv line 3 [L1] = 0.150117 -> half-up 0.1501 |
| 6.1 NextBrain [DRAFT] / table T2r1 | 0.4489 | R | eval_table.csv line 3 [SSIM] = 0.448934 -> half-up 0.4489 |
| 6.1 NextBrain [DRAFT] / table T2r1 | 13.60 | R | eval_table.csv line 3 [PSNR_dB] = 13.598401 -> half-up 13.60 |
| 6.1 NextBrain [DRAFT] / table T2r1 | 0.2619 | R | eval_table.csv line 4 [L1] = 0.261884 -> half-up 0.2619 |
| 6.1 NextBrain [DRAFT] / table T2r1 | 0.2370 | R | eval_table.csv line 4 [SSIM] = 0.236980 -> half-up 0.2370 |
| 6.1 NextBrain [DRAFT] / table T2r1 | 10.06 | R | eval_table.csv line 4 [PSNR_dB] = 10.059660 -> half-up 10.06 |
| 6.1 NextBrain [DRAFT] / table T2r2 | 0.1239 | R | eval_table.csv line 5 [L1] = 0.123945 -> half-up 0.1239 |
| 6.1 NextBrain [DRAFT] / table T2r2 | 0.4935 | R | eval_table.csv line 5 [SSIM] = 0.493528 -> half-up 0.4935 |
| 6.1 NextBrain [DRAFT] / table T2r2 | 14.12 | R | eval_table.csv line 5 [PSNR_dB] = 14.123243 -> half-up 14.12 |
| 6.1 NextBrain [DRAFT] / table T2r2 | 0.1352 | R | eval_table.csv line 6 [L1] = 0.135151 -> half-up 0.1352 |
| 6.1 NextBrain [DRAFT] / table T2r2 | 0.5218 | R | eval_table.csv line 6 [SSIM] = 0.521755 -> half-up 0.5218 |
| 6.1 NextBrain [DRAFT] / table T2r2 | 15.23 | R | eval_table.csv line 6 [PSNR_dB] = 15.226530 -> half-up 15.23 |
| 6.1 NextBrain [DRAFT] / table T2r2 | 0.3007 | R | eval_table.csv line 7 [L1] = 0.300735 -> half-up 0.3007 |
| 6.1 NextBrain [DRAFT] / table T2r2 | 0.2836 | R | eval_table.csv line 7 [SSIM] = 0.283563 -> half-up 0.2836 |
| 6.1 NextBrain [DRAFT] / table T2r2 | 9.17 | R | eval_table.csv line 7 [PSNR_dB] = 9.173860 -> half-up 9.17 |
| 6.1 NextBrain [DRAFT] / table T2r3 | 0.1380 | R | eval_table.csv line 8 [L1] = 0.138047 -> half-up 0.1380 |
| 6.1 NextBrain [DRAFT] / table T2r3 | 0.4766 | R | eval_table.csv line 8 [SSIM] = 0.476624 -> half-up 0.4766 |
| 6.1 NextBrain [DRAFT] / table T2r3 | 13.64 | R | eval_table.csv line 8 [PSNR_dB] = 13.639421 -> half-up 13.64 |
| 6.1 NextBrain [DRAFT] / table T2r3 | 0.1237 | R | eval_table.csv line 9 [L1] = 0.123652 -> half-up 0.1237 |
| 6.1 NextBrain [DRAFT] / table T2r3 | 0.5195 | R | eval_table.csv line 9 [SSIM] = 0.519536 -> half-up 0.5195 |
| 6.1 NextBrain [DRAFT] / table T2r3 | 14.81 | R | eval_table.csv line 9 [PSNR_dB] = 14.809763 -> half-up 14.81 |
| 6.1 NextBrain [DRAFT] / table T2r3 | 0.2475 | R | eval_table.csv line 10 [L1] = 0.247499 -> half-up 0.2475 |
| 6.1 NextBrain [DRAFT] / table T2r3 | 0.2951 | R | eval_table.csv line 10 [SSIM] = 0.295097 -> half-up 0.2951 |
| 6.1 NextBrain [DRAFT] / table T2r3 | 10.35 | R | eval_table.csv line 10 [PSNR_dB] = 10.354831 -> half-up 10.35 |
| 6.1 NextBrain [DRAFT] / table T2r4 | 38 | V | average_row_protocol_basis.md line 9: Basis: each fold follows its governing document (folds 1-3 whole; fold 4 excluding the 38 = 38 |
| 6.1 NextBrain [DRAFT] / table T2r4 | 956 | V | eval_table.csv line 14: NextBrain (MRI->H&E) \| donor P85-18 \| fold 4 \| excl_flagged \| Pix2Pix \| best \| seed 1234 \| ep 4 [n_slices] = 956 |
| 6.1 NextBrain [DRAFT] / table T2r4 | 0.1487 | R | eval_table.csv line 14 [L1] = 0.148730 -> half-up 0.1487 |
| 6.1 NextBrain [DRAFT] / table T2r4 | 0.4249 | R | eval_table.csv line 14 [SSIM] = 0.424922 -> half-up 0.4249 |
| 6.1 NextBrain [DRAFT] / table T2r4 | 12.68 | R | eval_table.csv line 14 [PSNR_dB] = 12.682338 -> half-up 12.68 |
| 6.1 NextBrain [DRAFT] / table T2r4 | 0.1560 | R | eval_table.csv line 15 [L1] = 0.156017 -> half-up 0.1560 |
| 6.1 NextBrain [DRAFT] / table T2r4 | 0.4432 | R | eval_table.csv line 15 [SSIM] = 0.443196 -> half-up 0.4432 |
| 6.1 NextBrain [DRAFT] / table T2r4 | 13.03 | R | eval_table.csv line 15 [PSNR_dB] = 13.034009 -> half-up 13.03 |
| 6.1 NextBrain [DRAFT] / table T2r4 | 0.2632 | R | eval_table.csv line 16 [L1] = 0.263200 -> half-up 0.2632 |
| 6.1 NextBrain [DRAFT] / table T2r4 | 0.2594 | R | eval_table.csv line 16 [SSIM] = 0.259397 -> half-up 0.2594 |
| 6.1 NextBrain [DRAFT] / table T2r4 | 10.01 | R | eval_table.csv line 16 [PSNR_dB] = 10.013836 -> half-up 10.01 |
| 6.1 NextBrain [DRAFT] / table T2r5 | 1,077 | R | eval_table.csv line 17 [n_slices] = 1077 -> half-up 1077 |
| 6.1 NextBrain [DRAFT] / table T2r5 | 17 | V | eval_table.csv line 17: NextBrain (MRI->H&E) \| donor EX9-19 \| fold 5 \| whole \| Pix2Pix \| best \| seed 1234 \| ep 17 [epoch] = 17 |
| 6.1 NextBrain [DRAFT] / table T2r5 | 0.1541 | R | eval_table.csv line 17 [L1] = 0.154056 -> half-up 0.1541 |
| 6.1 NextBrain [DRAFT] / table T2r5 | 0.4953 | R | eval_table.csv line 17 [SSIM] = 0.495306 -> half-up 0.4953 |
| 6.1 NextBrain [DRAFT] / table T2r5 | 13.24 | R | eval_table.csv line 17 [PSNR_dB] = 13.244029 -> half-up 13.24 |
| 6.1 NextBrain [DRAFT] / table T2r5 | 0.2084 | R | eval_table.csv line 18 [L1] = 0.208364 -> half-up 0.2084 |
| 6.1 NextBrain [DRAFT] / table T2r5 | 0.4584 | R | eval_table.csv line 18 [SSIM] = 0.458397 -> half-up 0.4584 |
| 6.1 NextBrain [DRAFT] / table T2r5 | 12.33 | R | eval_table.csv line 18 [PSNR_dB] = 12.328666 -> half-up 12.33 |
| 6.1 NextBrain [DRAFT] / table T2r5 | 0.2930 | R | eval_table.csv line 19 [L1] = 0.292990 -> half-up 0.2930 |
| 6.1 NextBrain [DRAFT] / table T2r5 | 0.3252 | R | eval_table.csv line 19 [SSIM] = 0.325202 -> half-up 0.3252 |
| 6.1 NextBrain [DRAFT] / table T2r5 | 9.66 | R | eval_table.csv line 19 [PSNR_dB] = 9.655477 -> half-up 9.66 |
| 6.1 NextBrain [DRAFT] / table T2r6 | 0.1428 | R | eval_table.csv line 72 [L1] = 0.142812 -> half-up 0.1428 |
| 6.1 NextBrain [DRAFT] / table T2r6 | 0.4601 | R | eval_table.csv line 72 [SSIM] = 0.460125 -> half-up 0.4601 |
| 6.1 NextBrain [DRAFT] / table T2r6 | 13.33 | R | eval_table.csv line 72 [PSNR_dB] = 13.329849 -> half-up 13.33 |
| 6.1 NextBrain [DRAFT] / table T2r6 | 0.1547 | R | eval_table.csv line 73 [L1] = 0.154660 -> half-up 0.1547 |
| 6.1 NextBrain [DRAFT] / table T2r6 | 0.4784 | R | eval_table.csv line 73 [SSIM] = 0.478363 -> half-up 0.4784 |
| 6.1 NextBrain [DRAFT] / table T2r6 | 13.80 | R | eval_table.csv line 73 [PSNR_dB] = 13.799474 -> half-up 13.80 |
| 6.1 NextBrain [DRAFT] / table T2r6 | 0.2733 | R | eval_table.csv line 74 [L1] = 0.273262 -> half-up 0.2733 |
| 6.1 NextBrain [DRAFT] / table T2r6 | 0.2800 | R | eval_table.csv line 74 [SSIM] = 0.280048 -> half-up 0.2800 |
| 6.1 NextBrain [DRAFT] / table T2r6 | 9.85 | R | eval_table.csv line 74 [PSNR_dB] = 9.851533 -> half-up 9.85 |
| 6.1 NextBrain [DRAFT] / para 2 | 38 | V | average_row_protocol_basis.md line 9: Basis: each fold follows its governing document (folds 1-3 whole; fold 4 excluding the 38 = 38 |
| 6.1 NextBrain [DRAFT] / para 2 | 28 | V | average_row_protocol_basis.md line 9: Basis: each fold follows its governing document (folds 1-3 whole; fold 4 excluding the 38 = 28 |
| 6.1 NextBrain [DRAFT] / para 2 | 956 | R | eval_table.csv line 14 [n_slices] = 956 -> half-up 956 |
| 6.1 NextBrain [DRAFT] / para 2 | 994 | V | eval_table.csv line 11: NextBrain (MRI->H&E) \| donor P85-18 \| fold 4 \| whole \| Pix2Pix \| best \| seed 1234 \| ep 4 [n_slices] = 994 |
| 6.1 NextBrain [DRAFT] / para 2 | 1,077 | R | eval_table.csv line 17 [n_slices] = 1077 -> half-up 1077 |
| 6.1 NextBrain [DRAFT] / para 2 | 48 | V | eval_table.csv line 17: NextBrain (MRI->H&E) \| donor EX9-19 \| fold 5 \| whole \| Pix2Pix \| best \| seed 1234 \| ep 17 [n_blocks] = 48 |
| 6.1 NextBrain [DRAFT] / para 2 | 34 | O | derived % (eval_table.csv): DERIVED P2P(line 30)-lut(line 48) [L1] ds003590 (T2w->Nissl RGB) fold - final seed 20261111 pct of baseline = 34.45455367095471936854155997 |
| 6.1 NextBrain [DRAFT] / para 2 | 19 | V | average_row_protocol_basis.md line 33: ## 3. All-excluding-flagged basis (fold 4: 956; fold 5 excluding block EX9-19/48: 1,043 sl = 19 |
| 6.1 NextBrain [DRAFT] / para 2 | 48 | V | eval_table.csv line 17: NextBrain (MRI->H&E) \| donor EX9-19 \| fold 5 \| whole \| Pix2Pix \| best \| seed 1234 \| ep 17 [n_blocks] = 48 |
| 6.1 NextBrain [DRAFT] / para 2 | 19 | K | average_row_protocol_basis.md line 33: ## 3. All-excluding-flagged basis (fold 4: 956; fold 5 excluding block EX9-19/48: 1,043 sl = 19 |
| 6.1 NextBrain [DRAFT] / para 2 | 48 | R | eval_table.csv line 17 [n_blocks] = 48 -> half-up 48 |
| 6.1 NextBrain [DRAFT] / para 2 | 1,043 | R | eval_table.csv line 20 [n_slices] = 1043 -> half-up 1043 |
| 6.1 NextBrain [DRAFT] / para 2 | 47 | R | eval_table.csv line 20 [n_blocks] = 47 -> half-up 47 |
| 6.1 NextBrain [DRAFT] / para 2 | 994 | K | eval_table.csv line 11: NextBrain (MRI->H&E) \| donor P85-18 \| fold 4 \| whole \| Pix2Pix \| best \| seed 1234 \| ep 4 [n_slices] = 994 |
| 6.1 NextBrain [DRAFT] / para 2 | 0.1593 | R | eval_table.csv line 11 [L1] = 0.159257 -> half-up 0.1593 |
| 6.1 NextBrain [DRAFT] / para 2 | 0.4104 | R | eval_table.csv line 11 [SSIM] = 0.410417 -> half-up 0.4104 |
| 6.1 NextBrain [DRAFT] / para 2 | 12.44 | R | eval_table.csv line 11 [PSNR_dB] = 12.438910 -> half-up 12.44 |
| 6.1 NextBrain [DRAFT] / para 2 | 0.1701 | R | eval_table.csv line 12 [L1] = 0.170147 -> half-up 0.1701 |
| 6.1 NextBrain [DRAFT] / para 2 | 0.4258 | R | eval_table.csv line 12 [SSIM] = 0.425802 -> half-up 0.4258 |
| 6.1 NextBrain [DRAFT] / para 2 | 12.73 | R | eval_table.csv line 12 [PSNR_dB] = 12.725440 -> half-up 12.73 |
| 6.1 NextBrain [DRAFT] / para 2 | 0.2581 | R | eval_table.csv line 13 [L1] = 0.258099 -> half-up 0.2581 |
| 6.1 NextBrain [DRAFT] / para 2 | 0.2539 | R | eval_table.csv line 13 [SSIM] = 0.253874 -> half-up 0.2539 |
| 6.1 NextBrain [DRAFT] / para 2 | 10.24 | R | eval_table.csv line 13 [PSNR_dB] = 10.244851 -> half-up 10.24 |
| 6.1 NextBrain [DRAFT] / para 2 | -0.0008 | H | basis.json /protocol/per_fold/1/paired_L1_diff = -0.00083610 -> half-up -0.0008 |
| 6.1 NextBrain [DRAFT] / para 2 | -0.0112 | H | basis.json /protocol/per_fold/2/paired_L1_diff = -0.01120583 -> half-up -0.0112 |
| 6.1 NextBrain [DRAFT] / para 2 | +0.0144 | H | basis.json /protocol/per_fold/3/paired_L1_diff = 0.014395139 -> half-up 0.0144 |
| 6.1 NextBrain [DRAFT] / para 2 | -0.0073 | H | basis.json /protocol/per_fold/4/paired_L1_diff = -0.00728711 -> half-up -0.0073 |
| 6.1 NextBrain [DRAFT] / para 2 | -0.0109 | H | basis.json /whole/per_fold/4/paired_L1_diff = -0.01088978 -> half-up -0.0109 |
| 6.1 NextBrain [DRAFT] / para 2 | -0.0543 | H | basis.json /protocol/per_fold/5/paired_L1_diff = -0.05430727 -> half-up -0.0543 |
| 6.1 NextBrain [DRAFT] / para 2 | -0.0615 | R | average_row_protocol_basis.md line 17 cell -0.0615 |
| 6.1 NextBrain [DRAFT] / para 2 | -0.0452 | R | average_row_protocol_basis.md line 17 cell -0.0452 |
| 6.1 NextBrain [DRAFT] / para 2 | -0.0118 | H | basis.json /protocol/paired_L1_mean_of_donor_means = -0.01184823 -> half-up -0.0118 |
| 6.1 NextBrain [DRAFT] / para 2 | -0.0347 | R | average_row_protocol_basis.md line 18 cell -0.0347 |
| 6.1 NextBrain [DRAFT] / para 2 | +0.0055 | R | average_row_protocol_basis.md line 18 cell 0.0055 |
| 6.1 NextBrain [DRAFT] / para 2 | -0.0126 | H | basis.json /whole/paired_L1_mean_of_donor_means = -0.01256877 -> half-up -0.0126 |
| 6.1 NextBrain [DRAFT] / para 2 | -0.0350 | R | average_row_protocol_basis.md line 53 cell -0.0350 |
| 6.1 NextBrain [DRAFT] / para 2 | +0.0049 | R | average_row_protocol_basis.md line 53 cell 0.0049 |
| 6.1 NextBrain [DRAFT] / para 2 | -0.0125 | R | average_row_protocol_basis.md line 54 cell -0.0125 |
| 6.1 NextBrain [DRAFT] / para 2 | -0.0366 | R | average_row_protocol_basis.md line 54 cell -0.0366 |
| 6.1 NextBrain [DRAFT] / para 2 | +0.0055 | R | average_row_protocol_basis.md line 54 cell 0.0055 |
| 6.1 NextBrain [DRAFT] / para 2 | 17 | K | eval_table.csv line 17: NextBrain (MRI->H&E) \| donor EX9-19 \| fold 5 \| whole \| Pix2Pix \| best \| seed 1234 \| ep 17 [epoch] = 17 |
| 6.1 NextBrain [DRAFT] / para 2 | 26 | O | derived % (eval_table.csv): DERIVED P2P(line 45)-lut(line 48) [L1] ds003590 (T2w->Nissl RGB) fold - best seed 20261113 pct of baseline = 25.66203717651312023619437833 |
| 6.2 Dataset #2 [DRAFT] / para 2 | 96 | O | other file DATASET3_SHEET.md: DATASET3_SHEET.md = 96.39 |
| 6.2 Dataset #2 [DRAFT] / para 2 | 152 | O | other file PROTOCOL_DATASET2.md: PROTOCOL_DATASET2.md = 152 |
| 6.2 Dataset #2 [DRAFT] / para 2 | 378 | O | other file PROTOCOL_DATASET2.md: PROTOCOL_DATASET2.md = 378 |
| 6.2 Dataset #2 [DRAFT] / para 2 | 434 | O | other file PROTOCOL_DATASET2.md: PROTOCOL_DATASET2.md = 434 |
| 6.2 Dataset #2 [DRAFT] / para 2 | 92 | R | eval_table.csv line 29 [n_slices] = 92 -> half-up 92 |
| 6.2 Dataset #2 [DRAFT] / table T3r1 | 0.0664 | R | eval_table.csv line 48 [L1] = 0.066386 -> half-up 0.0664 |
| 6.2 Dataset #2 [DRAFT] / table T3r1 | 0.0869 | R | eval_table.csv line 49 [L1] = 0.086912 -> half-up 0.0869 |
| 6.2 Dataset #2 [DRAFT] / table T3r1 | 0.0755 | R | eval_table.csv line 47 [L1] = 0.075534 -> half-up 0.0755 |
| 6.2 Dataset #2 [DRAFT] / table T3r2 | 0.1169 | R | eval_table.csv line 51 [L1] = 0.116887 -> half-up 0.1169 |
| 6.2 Dataset #2 [DRAFT] / table T3r2 | 0.2220 | R | eval_table.csv line 52 [L1] = 0.221984 -> half-up 0.2220 |
| 6.2 Dataset #2 [DRAFT] / table T3r2 | 0.1637 | R | eval_table.csv line 50 [L1] = 0.163724 -> half-up 0.1637 |
| 6.2 Dataset #2 [DRAFT] / table T3r3 | 20261111 | R | eval_table.csv line 29 [seed] = 20261111 -> half-up 20261111 |
| 6.2 Dataset #2 [DRAFT] / table T3r3 | 12 | K | eval_table.csv line 23: NextBrain (MRI->H&E) \| donor EX9-19 \| fold 5 \| whole \| Pix2Pix \| final \| seed 1234 \| ep 100 [PSNR_dB] = 12.183682 |
| 6.2 Dataset #2 [DRAFT] / table T3r3 | 13 | K | eval_table.csv line 80: Ahead (R2*->thionin, 1 ch) \| 2 held-out donors (leave-one-donor-out) \| fold A+B \| whole, mean of 2 donors (see = 12.685315 |
| 6.2 Dataset #2 [DRAFT] / table T3r3 | 0.0893 | R | eval_table.csv line 30 [L1] = 0.089259 -> half-up 0.0893 |
| 6.2 Dataset #2 [DRAFT] / table T3r3 | 0.0884 | R | eval_table.csv line 36 [L1] = 0.088369 -> half-up 0.0884 |
| 6.2 Dataset #2 [DRAFT] / table T3r3 | 0.0892 | R | eval_table.csv line 42 [L1] = 0.089171 -> half-up 0.0892 |
| 6.2 Dataset #2 [DRAFT] / table T3r3 | 0.1023 | R | eval_table.csv line 31 [L1] = 0.102335 -> half-up 0.1023 |
| 6.2 Dataset #2 [DRAFT] / table T3r3 | 0.1024 | R | eval_table.csv line 37 [L1] = 0.102446 -> half-up 0.1024 |
| 6.2 Dataset #2 [DRAFT] / table T3r3 | 0.1034 | R | eval_table.csv line 43 [L1] = 0.103388 -> half-up 0.1034 |
| 6.2 Dataset #2 [DRAFT] / table T3r3 | 0.0951 | R | eval_table.csv line 29 [L1] = 0.095086 -> half-up 0.0951 |
| 6.2 Dataset #2 [DRAFT] / table T3r3 | 0.0946 | R | eval_table.csv line 35 [L1] = 0.094642 -> half-up 0.0946 |
| 6.2 Dataset #2 [DRAFT] / table T3r3 | 0.0955 | R | eval_table.csv line 41 [L1] = 0.095507 -> half-up 0.0955 |
| 6.2 Dataset #2 [DRAFT] / table T3r4 | 52 | K | eval_table.csv line 38: ds003590 (T2w->Nissl RGB) \| held-out blocks of the single donor (within-donor) \| fold - \| pooled (both test bl = 52 |
| 6.2 Dataset #2 [DRAFT] / table T3r4 | 0.1172 | R | eval_table.csv line 33 [L1] = 0.117205 -> half-up 0.1172 |
| 6.2 Dataset #2 [DRAFT] / table T3r4 | 0.0794 | R | eval_table.csv line 39 [L1] = 0.079376 -> half-up 0.0794 |
| 6.2 Dataset #2 [DRAFT] / table T3r4 | 0.0834 | R | eval_table.csv line 45 [L1] = 0.083422 -> half-up 0.0834 |
| 6.2 Dataset #2 [DRAFT] / table T3r4 | 0.1259 | R | eval_table.csv line 34 [L1] = 0.125853 -> half-up 0.1259 |
| 6.2 Dataset #2 [DRAFT] / table T3r4 | 0.0959 | R | eval_table.csv line 40 [L1] = 0.095939 -> half-up 0.0959 |
| 6.2 Dataset #2 [DRAFT] / table T3r4 | 0.0964 | R | eval_table.csv line 46 [L1] = 0.096389 -> half-up 0.0964 |
| 6.2 Dataset #2 [DRAFT] / table T3r4 | 0.1211 | R | eval_table.csv line 32 [L1] = 0.121059 -> half-up 0.1211 |
| 6.2 Dataset #2 [DRAFT] / table T3r4 | 0.0868 | R | eval_table.csv line 38 [L1] = 0.086757 -> half-up 0.0868 |
| 6.2 Dataset #2 [DRAFT] / table T3r4 | 0.0892 | R | eval_table.csv line 44 [L1] = 0.089201 -> half-up 0.0892 |
| 6.2 Dataset #2 [DRAFT] / para 3 | 92 | R | eval_table.csv line 29 [n_slices] = 92 -> half-up 92 |
| 6.2 Dataset #2 [DRAFT] / para 3 | 20261112 | R | eval_table.csv line 35 [seed] = 20261112 -> half-up 20261112 |
| 6.2 Dataset #2 [DRAFT] / para 3 | 52 | K | eval_table.csv line 38: ds003590 (T2w->Nissl RGB) \| held-out blocks of the single donor (within-donor) \| fold - \| pooled (both test bl = 52 |
| 6.2 Dataset #2 [DRAFT] / para 3 | 92 | R | eval_table.csv line 47 [n_slices] = 92 -> half-up 92 |
| 6.2 Dataset #2 [DRAFT] / para 3 | 0.567 | R | eval_table.csv line 47 [SSIM] = 0.566525 -> half-up 0.567 |
| 6.2 Dataset #2 [DRAFT] / para 3 | 0.425 | R | eval_table.csv line 41 [SSIM] (ds003590, Pix2Pix final, seed 20261113, pooled) = 0.425462 -> half-up 0.425; the three final-epoch cells are 0.427734, 0.429961, 0.425462, 0.427719 -> range 0.425-0.430 |
| 6.2 Dataset #2 [DRAFT] / para 3 | 0.430 | R | eval_table.csv line 35 [SSIM] = 0.429961 -> half-up 0.430 |
| 6.2 Dataset #2 [DRAFT] / para 3 | 18.40 | R | eval_table.csv line 47 [PSNR_dB] = 18.396250 -> half-up 18.40 |
| 6.2 Dataset #2 [DRAFT] / para 3 | 16.20 | R | eval_table.csv line 41 [PSNR_dB] = 16.196795 -> half-up 16.20 |
| 6.2 Dataset #2 [DRAFT] / para 3 | 16.25 | R | eval_table.csv line 29 [PSNR_dB] = 16.250273 -> half-up 16.25 |
| 6.3 Extension, exploratory [ / para 2 | 200 | K | eval_table.csv line 53: ds003590 (T2w->Nissl RGB) \| held-out blocks of the single donor (within-donor) \| fold - \| pooled (both test bl = 200 |
| 6.3 Extension, exploratory [ / para 2 | 500 | K | eval_table.csv line 54: ds003590 (T2w->Nissl RGB) \| held-out blocks of the single donor (within-donor) \| fold - \| pooled (both test bl = 500 |
| 6.3 Extension, exploratory [ / para 2 | 1,000 | K | eval_table.csv line 55: ds003590 (T2w->Nissl RGB) \| held-out blocks of the single donor (within-donor) \| fold - \| pooled (both test bl = 1000 |
| 6.3 Extension, exploratory [ / para 2 | 0.0897 | R | eval_table.csv line 53 [L1] = 0.089733 -> half-up 0.0897 |
| 6.3 Extension, exploratory [ / para 2 | 0.0966 | R | eval_table.csv line 54 [L1] = 0.096646 -> half-up 0.0966 |
| 6.3 Extension, exploratory [ / para 2 | 0.0937 | R | eval_table.csv line 55 [L1] = 0.093650 -> half-up 0.0937 |
| 6.3 Extension, exploratory [ / para 2 | 20261111 | R | eval_table.csv line 29 [seed] = 20261111 -> half-up 20261111 |
| 6.3 Extension, exploratory [ / para 2 | 100 | K | eval_table.csv line 29: ds003590 (T2w->Nissl RGB) \| held-out blocks of the single donor (within-donor) \| fold - \| pooled (both test bl = 100 |
| 6.3 Extension, exploratory [ / para 2 | 0.0951 | R | eval_table.csv line 29 [L1] = 0.095086 -> half-up 0.0951 |
| 6.3 Extension, exploratory [ / para 2 | 92 | R | eval_table.csv line 47 [n_slices] = 92 -> half-up 92 |
| 6.4 Dataset #3 [DRAFT] / para 2 | 12 | K | eval_table.csv line 81: Ahead (R2*->thionin, 1 ch) \| 2 held-out donors (leave-one-donor-out) \| fold A+B \| whole, mean of 2 donors (see = 12.430937 |
| 6.4 Dataset #3 [DRAFT] / para 2 | 15 | V | eval_table.csv line 6: NextBrain (MRI->H&E) \| donor P41-16 \| fold 2 \| whole \| Lookup (gray-level LUT) \| n/a (fit on training donors) = 15.226530 |
| 6.4 Dataset #3 [DRAFT] / para 2 | 359 | R | eval_table.csv line 58 [n_slices] = 359 -> half-up 359 |
| 6.4 Dataset #3 [DRAFT] / para 2 | 0.3306 | R | eval_table.csv line 57 [L1] = 0.330610 -> half-up 0.3306 |
| 6.4 Dataset #3 [DRAFT] / para 2 | 0.3375 | R | epoch_table.csv line 17 [test_L1_lookup_whole] = 0.337503 -> half-up 0.3375 |
| 6.4 Dataset #3 [DRAFT] / para 2 | 20261115 | R | eval_table.csv line 58 [seed] = 20261115 -> half-up 20261115 |
| 6.4 Dataset #3 [DRAFT] / para 2 | 16 | K | eval_table.csv line 78: ds003590 (T2w->Nissl RGB) \| held-out blocks of the single donor (within-donor) \| fold - \| pooled (both test bl = 16.229264 |
| 6.4 Dataset #3 [DRAFT] / para 2 | 17 | K | eval_table.csv line 17: NextBrain (MRI->H&E) \| donor EX9-19 \| fold 5 \| whole \| Pix2Pix \| best \| seed 1234 \| ep 17 [epoch] = 17 |
| 6.4 Dataset #3 [DRAFT] / para 2 | 0.2644 | R | eval_table.csv line 58 [L1] = 0.264365 -> half-up 0.2644 |
| 6.4 Dataset #3 [DRAFT] / para 2 | 0.2647 | R | eval_table.csv line 59 [L1] = 0.264701 -> half-up 0.2647 |
| 6.4 Dataset #3 [DRAFT] / para 2 | 0.2635 | R | eval_table.csv line 60 [L1] = 0.263497 -> half-up 0.2635 |
| 6.4 Dataset #3 [DRAFT] / para 2 | 0.2555 | R | eval_table.csv line 61 [L1] = 0.255521 -> half-up 0.2555 |
| 6.4 Dataset #3 [DRAFT] / para 2 | 0.2976 | R | eval_table.csv line 62 [L1] = 0.297604 -> half-up 0.2976 |
| 6.4 Dataset #3 [DRAFT] / para 2 | 0.2683 | R | eval_table.csv line 63 [L1] = 0.268257 -> half-up 0.2683 |
| 6.4 Dataset #3 [DRAFT] / para 2 | 336 | K | eval_table.csv line 60: Ahead (R2*->thionin, 1 ch) \| donor 152017 (trained on 122017) \| fold A \| whole \| Pix2Pix \| final \| seed 202611 = 336 |
| 6.4 Dataset #3 [DRAFT] / para 2 | 356 | R | eval_table.csv line 63 [n_slices_pix2pix_L1_below_lookup] = 356 -> half-up 356 |
| 6.4 Dataset #3 [DRAFT] / para 2 | 359 | R | eval_table.csv line 61 [n_slices] = 359 -> half-up 359 |
| 6.4 Dataset #3 [DRAFT] / para 2 | 15 | K | eval_table.csv line 71: Ahead (R2*->thionin, 1 ch) \| donor 122017 (trained on 152017) \| fold B \| whole \| Pix2Pix \| best \| seed 2026111 = 14.706515 |
| 6.4 Dataset #3 [DRAFT] / para 2 | 12 | K | eval_table.csv line 81: Ahead (R2*->thionin, 1 ch) \| 2 held-out donors (leave-one-donor-out) \| fold A+B \| whole, mean of 2 donors (see = 12.430937 |
| 6.4 Dataset #3 [DRAFT] / para 2 | 384 | R | eval_table.csv line 66 [n_slices] = 384 -> half-up 384 |
| 6.4 Dataset #3 [DRAFT] / para 2 | 0.1879 | R | eval_table.csv line 65 [L1] = 0.187926 -> half-up 0.1879 |
| 6.4 Dataset #3 [DRAFT] / para 2 | 0.1635 | R | epoch_table.csv line 23 [test_L1_lookup_whole] = 0.163516 -> half-up 0.1635 |
| 6.4 Dataset #3 [DRAFT] / para 2 | 0.1665 | R | eval_table.csv line 66 [L1] = 0.166493 -> half-up 0.1665 |
| 6.4 Dataset #3 [DRAFT] / para 2 | 0.1617 | R | eval_table.csv line 67 [L1] = 0.161737 -> half-up 0.1617 |
| 6.4 Dataset #3 [DRAFT] / para 2 | 0.1372 | R | eval_table.csv line 68 [L1] = 0.137213 -> half-up 0.1372 |
| 6.4 Dataset #3 [DRAFT] / para 2 | 0.1595 | R | eval_table.csv line 69 [L1] = 0.159450 -> half-up 0.1595 |
| 6.4 Dataset #3 [DRAFT] / para 2 | 0.1572 | R | eval_table.csv line 70 [L1] = 0.157185 -> half-up 0.1572 |
| 6.4 Dataset #3 [DRAFT] / para 2 | 0.1534 | R | eval_table.csv line 71 [L1] = 0.153366 -> half-up 0.1534 |
| 6.4 Dataset #3 [DRAFT] / para 2 | 138 | K | eval_table.csv line 66: Ahead (R2*->thionin, 1 ch) \| donor 122017 (trained on 152017) \| fold B \| whole \| Pix2Pix \| final \| seed 202611 = 138 |
| 6.4 Dataset #3 [DRAFT] / para 2 | 169 | K | eval_table.csv line 67: Ahead (R2*->thionin, 1 ch) \| donor 122017 (trained on 152017) \| fold B \| whole \| Pix2Pix \| final \| seed 202611 = 169 |
| 6.4 Dataset #3 [DRAFT] / para 2 | 370 | K | eval_table.csv line 68: Ahead (R2*->thionin, 1 ch) \| donor 122017 (trained on 152017) \| fold B \| whole \| Pix2Pix \| final \| seed 202611 = 370 |
| 6.4 Dataset #3 [DRAFT] / para 2 | 176 | K | eval_table.csv line 69: Ahead (R2*->thionin, 1 ch) \| donor 122017 (trained on 152017) \| fold B \| whole \| Pix2Pix \| best \| seed 2026111 = 176 |
| 6.4 Dataset #3 [DRAFT] / para 2 | 215 | K | eval_table.csv line 70: Ahead (R2*->thionin, 1 ch) \| donor 122017 (trained on 152017) \| fold B \| whole \| Pix2Pix \| best \| seed 2026111 = 215 |
| 6.4 Dataset #3 [DRAFT] / para 2 | 216 | K | eval_table.csv line 71: Ahead (R2*->thionin, 1 ch) \| donor 122017 (trained on 152017) \| fold B \| whole \| Pix2Pix \| best \| seed 2026111 = 216 |
| 6.4 Dataset #3 [DRAFT] / para 2 | 384 | R | eval_table.csv line 64 [n_slices] = 384 -> half-up 384 |
| 6.4 Dataset #3 [DRAFT] / para 2 | 0.08 | H | eval_table.csv Ahead min [SSIM] (line 64) = 0.0825250000 -> half-up 0.08 |
| 6.4 Dataset #3 [DRAFT] / para 2 | 0.23 | R | eval_table.csv line 65 [SSIM] = 0.227217 (Ahead max over all rows: Mean image, fold B) -> half-up 0.23 |
| 6.4 Dataset #3 [DRAFT] / para 2 | 16 | K | eval_table.csv line 32: ds003590 (T2w->Nissl RGB) \| held-out blocks of the single donor (within-donor) \| fold - \| pooled (both test bl = 15.802822 |
| 6.4 Dataset #3 [DRAFT] / para 2 | 0.649 | H | diagnostics_foldA.json min over 6 Pix2Pix arms of mean_pearson_r = 0.6487941613 -> half-up 0.649 |
| 6.4 Dataset #3 [DRAFT] / para 2 | 0.733 | H | diagnostics_foldA.json max over 6 Pix2Pix arms of mean_pearson_r = 0.7332020304 -> half-up 0.733 |
| 6.4 Dataset #3 [DRAFT] / para 2 | 0.477 | H | diagnostics_foldB.json min over 6 Pix2Pix arms of mean_pearson_r = 0.4772956795 -> half-up 0.477 |
| 6.4 Dataset #3 [DRAFT] / para 2 | 0.554 | H | diagnostics_foldB.json /arms/seed20261117_best/mean_pearson_r = 0.5544801861 -> half-up 0.554 |
| 6.4 Dataset #3 [DRAFT] / para 2 | 0.353 | H | diagnostics_foldA.json gray_level_LUT mean_pearson_r = 0.3533635870 -> half-up 0.353 |
| 6.4 Dataset #3 [DRAFT] / para 2 | 0.164 | H | diagnostics_foldB.json gray_level_LUT mean_pearson_r = 0.1642158252 -> half-up 0.164 |
| 6.4 Dataset #3 [DRAFT] / para 2 | 0.408 | H | diagnostics_foldA.json mean_train_target mean_pearson_r = 0.4080905207 -> half-up 0.408 |
| 6.4 Dataset #3 [DRAFT] / para 2 | 0.311 | H | diagnostics_foldB.json mean_train_target mean_pearson_r = 0.3113812652 -> half-up 0.311 |
| 6.4 Dataset #3 [DRAFT] / para 2 | 0.147 | H | diagnostics_foldA.json min L1_calibrated_oracle (Pix2Pix) = 0.1471230973 -> half-up 0.147 |
| 6.4 Dataset #3 [DRAFT] / para 2 | 0.167 | H | diagnostics_foldA.json max L1_calibrated_oracle (Pix2Pix) = 0.1671508066 -> half-up 0.167 |
| 6.4 Dataset #3 [DRAFT] / para 2 | 0.115 | H | diagnostics_foldB.json min L1_calibrated_oracle (Pix2Pix) = 0.1147222915 -> half-up 0.115 |
| 6.4 Dataset #3 [DRAFT] / para 2 | 0.121 | H | diagnostics_foldB.json max L1_calibrated_oracle (Pix2Pix) = 0.1207278631 -> half-up 0.121 |
| 6.4 Dataset #3 [DRAFT] / para 2 | 0.2207 | H | diagnostics_foldA.json gray_level_LUT L1_calibrated_oracle = 0.2207188036 -> half-up 0.2207 |
| 6.4 Dataset #3 [DRAFT] / para 2 | 0.1293 | H | diagnostics_foldB.json gray_level_LUT L1_calibrated_oracle = 0.1293316417 -> half-up 0.1293 |
| 6.4 Dataset #3 [DRAFT] / para 2 | 0.2318 | H | diagnostics_foldA.json mean_train_target L1_calibrated_oracle = 0.2317897210 -> half-up 0.2318 |
| 6.4 Dataset #3 [DRAFT] / para 2 | 0.1261 | H | diagnostics_foldB.json mean_train_target L1_calibrated_oracle = 0.1261197499 -> half-up 0.1261 |
| 6.4 Dataset #3 [DRAFT] / para 2 | 0.0293 | H | diagnostics_foldB.json max-min over the 3 final-epoch arms of L1_uncalibrated_recomputed = 0.0292795759 -> half-up 0.0293 |
| 6.4 Dataset #3 [DRAFT] / para 2 | 0.0043 | H | diagnostics_foldB.json max-min over the 3 final-epoch arms of L1_calibrated_oracle = 0.0042946422 -> half-up 0.0043 |
| 6.4 Dataset #3 [DRAFT] / para 2 | 359 | V | eval_table.csv line 56: Ahead (R2*->thionin, 1 ch) \| donor 152017 (trained on 122017) \| fold A \| whole \| Lookup (gray-level LUT) \| n/a = 359 |
| 6.4 Dataset #3 [DRAFT] / para 2 | 384 | K | eval_table.csv line 64: Ahead (R2*->thionin, 1 ch) \| donor 122017 (trained on 152017) \| fold B \| whole \| Lookup (gray-level LUT) \| n/a = 384 |
| 6.4 Dataset #3 [DRAFT] / para 2 | -0.157 | H | outputs/dataset3/qc_run.log thionin_vs_R2star_pearson_122017 = -0.1571136426 -> half-up -0.157 |
| 6.4 Dataset #3 [DRAFT] / para 2 | +0.279 | H | basis.json /whole/mean_5_donors/mean_train_target\|SSIM = 0.278943230 -> half-up 0.279 |
| 6.5 Qualitative [DRAFT] / para 2 | 25% | V | eval_table.csv line 82: Ahead (R2*->thionin, 1 ch) \| 2 held-out donors (leave-one-donor-out) \| fold A+B \| whole, mean of 2 donors (see = 0.250510 |
| 6.5 Qualitative [DRAFT] / para 2 | 50% | K | eval_table.csv line 17: NextBrain (MRI->H&E) \| donor EX9-19 \| fold 5 \| whole \| Pix2Pix \| best \| seed 1234 \| ep 17 [SSIM] = 0.495306 |
| 6.5 Qualitative [DRAFT] / para 2 | 75% | O | other file DATASET3_SHEET.md: DATASET3_SHEET.md = 75 |
| 6.5 Qualitative [DRAFT] / para 2 | 19 | V | average_row_protocol_basis.md line 33: ## 3. All-excluding-flagged basis (fold 4: 956; fold 5 excluding block EX9-19/48: 1,043 sl = 19 |
| 6.5 Qualitative [DRAFT] / para 2 | 37 | O | other file SPLIT_DATASET2.md: SPLIT_DATASET2.md = 37 |
| 6.5 Qualitative [DRAFT] / para 2 | 807 | O | other file outputs/nextbrain_fold1_he/history.csv: outputs/nextbrain_fold1_he/history.csv = 807.0 |
| 7 Discussion [PLANNED; hypot / para 4 | 1,000 | R | eval_table.csv line 55 [epoch] = 1000 -> half-up 1000 |
| 7 Discussion [PLANNED; hypot / para 6 | 50 | O | other file PROTOCOL_DATASET2.md: PROTOCOL_DATASET2.md = 50 |
| 8 Limitations [DRAFT] / para 4 | 0.491 | R | qc/dataset2_full_qc.md line 217: val slice 2, iou identity = 0.491 (3 dp as stored; script formats f"{iou:.3f}") |
| 8 Limitations [DRAFT] / para 4 | 0.515 | R | qc/dataset2_full_qc.md line 216: train slice 620, iou identity = 0.515 (3 dp as stored; script formats f"{iou:.3f}") |
| 8 Limitations [DRAFT] / para 4 | 620 | R | qc/dataset2_full_qc.md line 216: train slice 620 |
| 8 Limitations [DRAFT] / para 6 | 850 | O | other file PROTOCOL_DATASET3.md: PROTOCOL_DATASET3.md = 850 |
| 9 Reproducibility and Integr / para 2 | 70167959 | V | git commit id; exists in repo (`git cat-file -e`) |
| 9 Reproducibility and Integr / para 2 | 6865544 | V | git commit id; exists in repo (`git cat-file -e`) |
| 9 Reproducibility and Integr / para 2 | 102 | O | other file outputs/dataset3/dice_coronal_122017.csv: outputs/dataset3/dice_coronal_122017.csv = 102 |
| Appendix A: Deviations Log [ / para 4 | 26 | O | derived % (eval_table.csv): DERIVED P2P(line 29)-lut(line 47) [L1] ds003590 (T2w->Nissl RGB) fold - final seed 20261111 pct of baseline = 25.88503190616146371170598671 |
| Appendix A: Deviations Log [ / para 4 | 100 | K | eval_table.csv line 23: NextBrain (MRI->H&E) \| donor EX9-19 \| fold 5 \| whole \| Pix2Pix \| final \| seed 1234 \| ep 100 [epoch] = 100 |
| Appendix A: Deviations Log [ / para 12 | 28 | V | average_row_protocol_basis.md line 9: Basis: each fold follows its governing document (folds 1-3 whole; fold 4 excluding the 38 = 28 |
| Appendix A: Deviations Log [ / para 12 | 16 | V | eval_table.csv line 68: Ahead (R2*->thionin, 1 ch) \| donor 122017 (trained on 152017) \| fold B \| whole \| Pix2Pix \| final \| seed 202611 = 15.707922 |
| Appendix B: Mentor Action It / table T4r1 | 6865544 | V | git commit id; exists in repo (`git cat-file -e`) |
