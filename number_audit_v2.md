# number_audit_v2 (read-only)

Audited 2026-11-19 against HEAD `9c07bf9`. Nothing in the repo was changed except writing this file and `verify_tags.md`; the docx was not edited. Retrospective multi-dataset evaluation; descriptive only.

## 1. Result

**Numeric mismatches: 2 (both in the docx, both double-rounding errors). Claim-level mismatch: 1 (docx "0.52"). `paper/2d_sections.md`: 0 mismatches.**

| # | where | text | correct under half-up | cause |
|---|---|---|---|---|
| 1 | docx 6.4 Dataset #3, para 2 | Pearson r "0.477 to **0.555** (B)" | **0.554** (stored 0.5544801861, `diagnostics_foldB.json` seed 20261117 best) | the 4-dp value 0.5545 (`diagnostics/DIAGNOSTICS.md` line 31) was rounded a second time |
| 2 | docx 6.2 Dataset #2, para 3 | SSIM "0.567 vs **0.426**-0.430" | **0.425** (stored 0.425462, `eval_table.csv` line 41, seed 20261113 final) | 0.4255 rounded a second time; the range is 0.425-0.430 |
| 3 | docx 8 Limitations, para 4 | "one slice at **0.52** mask overlap in QC" | no slice is at 0.52: lowest IoU 0.491 (val slice 2), next 0.515 (train slice 620), both stored to 3 dp | 0.52 is a re-rounding of the 3-dp 0.515, and there are two slices at or below 0.52 (section 6) |

The `paper/2d_sections.md` mismatches of the first audit (`number_audit.md`: `0.1417` and `0.0936`) are fixed at HEAD (now `0.1418`, `0.0937`; both are exact ties in the stored CSVs). The first audit reported "the docx has no numeric mismatch" and that all section 6.4 numbers reproduce: that was wrong for items 1 and 2 above. The earlier pass accepted a number when some stored value rounded to it; here both numbers were matched by coincidence to other cells (0.555 to `diagnostics_foldA.json` 0.5553, 0.426 to other SSIM rows). They were found by a double-rounding scan (section 3, step 5) and then checked by hand against the full-precision sources.

Fix suggestions (not applied): docx 6.4 `0.477 to 0.554 (B)`; docx 6.2 `0.425-0.430`; docx 8 `lowest identity-orientation IoU 0.491 (val slice 2); next 0.515 (train slice 620)`.

## 2. Scope

- **docx:** `~/Downloads/Manuscript_Draft_v1.docx` **does not exist** (not in Downloads, Documents, Desktop or iCloud). The only manuscript files are `Manuscript_Draft_v0.docx` (Nov 13) and `Manuscript_Draft_v0_corrected.docx` (Nov 19 19:13). I audited **`Manuscript_Draft_v0_corrected.docx`**, the same file the first audit used. If a v1 exists elsewhere, send the path and I will rerun; this script-based run takes a few minutes.
- **Text:** `paper/2d_sections.md` at HEAD (working tree identical: `git diff HEAD -- paper results` is empty).
- **Sources:** `results/eval_table.csv`, `results/epoch_table.csv`, `outputs/closeout/average_row_protocol_basis.md` (4-dp) and its `.json` (full precision, same values). For init_gain and the IoU values also the scripts and `qc/dataset2_full_qc.md`. Numbers that none of the three files contain were looked up in the other stored files named per row (configs, splits, diagnostics, `qc/`, `outputs/dataset3/`, `paired_diff_tables/`).

## 3. Rule and method

1. **One rounding rule:** half up (`Decimal.quantize(ROUND_HALF_UP)`) of the full-precision stored value to the number of decimals written. A value already rounded to fewer decimals in another file is not a valid source for a coarser rounding (that is the double-rounding error above).
2. **What is audited:** every number with 2 or more decimals, every integer of 10 or more, percentages, 8-digit seeds. Not audited as results (listed in section 9): small integers (< 10), 1-decimal numbers, section and list numbers, labels (fold N, block N, dataset #N), years, dates, units/sizes, identifiers, git commit ids.
3. **Value pass:** each audited number was matched to stored values (the three files, then derived differences, then other stored files, 168 files, ~199,000 values). A number with no value that rounds to it would be reported NO SOURCE; one that matches only under another tie rule would be a rounding mismatch.
4. **Row pass:** the first audit's row pointers (341 of them point to a cell of `eval_table.csv`, `epoch_table.csv` or the basis table) were re-read directly from the CSV cells and re-rounded; **0 of 341 failed**. Context-weak decimals (34 numbers) were adjudicated by hand against the full-precision JSON/CSV sources.
5. **Double-rounding scan:** for every full-precision stored value, the value rounded to d+1 or d+2 decimals and then to d decimals was compared with the single rounding; any text number equal to a wrong double-rounded value was reviewed (4 hits: the two mismatches above and two false alarms, docx 0.167 and md 0.01, which have a correct single-rounding source).
6. **Exact-tie scan:** every CSV cell whose stored 6-dp value is an exact half-way case (section 8).

## 4. Coverage

| | docx | md |
|---|---:|---:|
| numbers extracted | 545 | 555 |
| not audited (small integers, labels, years, units, ...) | 217 | 197 |
| **audited** | **328** | **358** |
| value reproduced under half-up | 325 | 358 |
| mismatch (numeric / claim-level) | 2 / 1 | 0 / 0 |
| NO SOURCE (after hand resolution) | 0 | 0 |

How far each reproduced number is tied to the right row (the weaker the tie, the more the "match" rests on the value alone):

| tie to the source | docx | md |
|---|---:|---:|
| row re-read directly from the CSV or basis table | 168 | 157 |
| row adjudicated by hand against full-precision JSON/CSV | 19 | 15 |
| reproduced from another stored file or a stored difference | 57 | 82 |
| value reproduced, row chosen by keyword context (dataset, fold, method, seed, metric) | 44 | 53 |
| value reproduced only (mostly integer counts and config constants) | 40 | 51 |

**Limit:** the two double-rounding mismatches were hidden behind coincidental matches, so a "value reproduced" verdict without a row tie can still be a wrong number that happens to equal another cell. Every decimal has a row tie (R, H, O or K in section 10); the weakest tie is K (keyword-chosen row). Integer counts were not tied to rows beyond the value match and the first audit's manual review.

Reproduction of `paper/2d_sections.md` itself: re-running `eval_all.py`, `outlier_report.py` and `paper/build_2d_sections.py` in a clean clone gave byte-identical output (`repro_check.md`), and the generator formats with `Decimal` half-up, so numbers the generator prints from stored values cannot carry a rounding error; the 358 audited md numbers also matched independently.

## 5. init_gain

The docx (4 Methods, para 3) says "normal initialization (gain 0.02)". Sources, all read now:

| file:line | text |
|---|---|
| `scripts/train_nextbrain_fold.py:45` | `G = networks.init_net(networks.define_G(1, 3, cfg["ngf"], cfg["netG"], cfg["norm"], cfg["use_dropout"]), "normal", 0.02).to(dev)` |
| `scripts/dataset2_train.py:25` | `G = networks.init_net(networks.define_G(1, 3, cfg["ngf"], cfg["netG"], cfg["norm"], cfg["use_dropout"]), "normal", 0.02).to(dev)` |
| `scripts/dataset3_train.py:35` | `G = networks.init_net(networks.define_G(cfg["input_nc"], cfg["output_nc"], cfg["ngf"], cfg["netG"], cfg["norm"], cfg["use_dropout"]), "normal", 0.02).` |
| `run_lopo.py:101` | `G = networks.init_net(networks.define_G(1, 3, cfg["ngf"], cfg["netG"], cfg["norm"], cfg["use_dropout"]), "normal", 0.02).to(dev)` |
| `train_nextbrain_ext.py:121` | `G = networks.init_net(networks.define_G(1, 3, cfg["ngf"], cfg["netG"], cfg["norm"], cfg["use_dropout"]), "normal", 0.02).to(dev)` |
| `train_nextbrain_ext.py:122` | `D = networks.init_net(networks.define_D(4, cfg["ndf"], cfg["netD"], cfg["n_layers_D"], cfg["norm"]), "normal", 0.02).to(dev)` |
| `scripts/dataset2_train_ext.py:40` | `D = networks.init_net(networks.define_D(4, cfg["ndf"], cfg["netD"], cfg["n_layers_D"], cfg["norm"]), "normal", 0.02).to(dev)` |
| `models/networks.py:74` | `def init_weights(net, init_type="normal", init_gain=0.02):` |
| `models/networks.py:90` | `init.normal_(m.weight.data, 0.0, init_gain)` |
| `models/networks.py:102` | `init.normal_(m.weight.data, 1.0, init_gain)` |

- `0.02` is reproduced: every training script calls `networks.init_net(..., "normal", 0.02)`; the default in `models/networks.py:74` is also `0.02` (weights ~ N(0, 0.02); batch-norm weights ~ N(1, 0.02), line 102). The value is hard-coded, not read from any config: `configs/nextbrain_fold5_he.json` and `configs/dataset3_pix2pix_1ch.json` contain no `init_gain`, and no `train_opt.txt` exists for the NextBrain, ds003590 or Ahead runs.
- `train_opt.txt` files exist only for the upstream-style DigiMouse runs; e.g. `checkpoints/R1/train_opt.txt` lines 15-16: `init_gain: 0.02`, `init_type: normal`.
- The gain is not printed in `outputs/nextbrain_fold5_he/train.log` or `runs/dataset2_seed20261111/train.log` (only "initialize network with normal"). `scripts/dataset2_train_ext.py:40` (discriminator) and `train_nextbrain_ext.py` also use 0.02. No script uses another gain.
- The earlier "NO SOURCE" for this number in `number_audit.md` is resolved. Verdict: **match**.

## 6. IoU values 0.491 and 0.515 (and the docx "0.52")

**Definition (script).** `scripts/dataset2_preprocess.py:21`: `def iou(a, b): return float((a & b).sum() / max((a | b).sum(), 1))`; line 59 writes it with `f"{iou(ma, mb):.3f}"` (3 decimals, so the underlying value is not stored). `qc/dataset2_full_qc.md` line 12: "IoU = overlap of T2w>0 with nissl>0 on the histology grid under four orientation hypotheses"; the column is "iou identity" (identity orientation).

**Values, parsed from `qc/dataset2_full_qc.md` (248 processed train/val slices):**

| rank | split | slice | iou identity | file line |
|---|---|---|---|---|
| 1 | val | 2 | 0.491 | 217 |
| 2 | train | 620 | 0.515 | 216 |
| 3 | train | 619 | 0.540 | 215 |
| 4 | val | 3 | 0.570 | 218 |
| 5 | val | 4 | 0.588 | 219 |

- **0.491 = val slice 2 (line 217) and 0.515 = train slice 620 (line 216): both confirmed.** They are the two lowest identity-orientation IoU values of the 248 slices; the third is 0.540 (train 619).
- **0.491 and 0.515 also occur as other columns/rows** (`qc/dataset2_full_qc.md` lines 19, 21: rot180 = 0.491; lines 25 (flip-lr), 112 (rot180) and 235 (flip-ud) = 0.515) and `qc/dataset2_sample_qc.md` line 19 (train 620 = 0.515). Only lines 216-217 are identity-orientation IoU.
- **`0.491` also appears in `paper/2d_sections.md` line 103, but there it is an L1** (fold 5 block EX9-19/48, Pix2Pix 0.4905088 -> 0.491), unrelated to IoU; `0.515` does not appear in either text.
- **Docx "one slice at 0.52 mask overlap":** not supported as written. (i) Two slices are at or below 0.52 (0.491 and 0.515), and the minimum is 0.491, not 0.52. (ii) 0.52 can only come from 0.515 by rounding a 3-dp value again; the underlying IoU is anywhere in [0.5145, 0.5155), so 0.515 -> 0.52 is not guaranteed even under half-up. (iii) The sample QC `qc/dataset2_sample_qc.md` has only 5 slices and its lowest is 0.515 (train 620) with no 0.491 row (val 2 is not in it), which is probably where a single slice at "0.52" came from. Test blocks are not in the QC file at all (train and validation slices only).
- Suggested wording: "lowest identity-orientation IoU 0.491 (validation slice 2), next 0.515 (training slice 620); test slices not covered".

## 7. Other findings

- **R2* medians (md line 23: "35.04 (12-2017) vs 0.0411 (15-2017), ratio 852"):** reproduced from `splits/dataset3_split.json` `pre_amendment_diagnostic` (35.0413 and 0.04114; 35.0413 / 0.04114 = 851.8 -> 852). A different stored computation gives other values: `outputs/dataset3/qc_run.log` (cross-donor check) has `R2star_median_12` = 35.1115 and `R2star_median_15` = 0.04097 (ratio 857), and `SPLIT_DATASET3.md` line 50 says "35.1" and "0.041". The audit verdict is match (value reproduced), but the paper should say which statistic the 35.04/0.0411 pair is; this is a source inconsistency, not a rounding error.
- **v1 pointer re-verification:** all 341 numeric row pointers of `number_audit.md` that name a CSV or basis cell were re-read: 0 failures. The v1 mismatches (md lines 69, 73) are fixed at HEAD.
- **Claim-level items from `number_audit.md` section A and C1** (OVERSTATED "pre-registered, hash-locked" wording; "SSIM 0.08 to 0.20 throughout", Ahead mean-image SSIM 0.2272 in fold B) were not re-audited here and are unchanged.
- **md wording found while resolving tags:** `paper/2d_sections.md` line 101 says the in-donor LUT "uses alternating halves of the donor's own slices"; the script alternates *blocks* (see `verify_tags.md` (b)).

## 8. Exact-tie scan (stored 6-dp value exactly half-way at the written precision)

| file | line | column | stored | half-up | round-down | docx has | md has |
|---|---|---|---|---|---|---|---|
| `results/eval_table.csv` | 47 | PSNR_dB | 18.396250 | 18.3963 | 18.3962 | not used | not used |
| `results/eval_table.csv` | 55 | L1 | 0.093650 | 0.0937 | 0.0936 | half-up | half-up |
| `results/eval_table.csv` | 60 | L1_sd | 0.051250 | 0.0513 | 0.0512 | not used | not used |
| `results/eval_table.csv` | 66 | PSNR_sd | 2.029850 | 2.0299 | 2.0298 | not used | not used |
| `results/eval_table.csv` | 69 | L1 | 0.159450 | 0.1595 | 0.1594 | half-up | half-up |
| `results/epoch_table.csv` | 4 | val_L1_at_best | 0.137050 | 0.1371 | 0.1370 | not used | half-up |
| `results/epoch_table.csv` | 4 | val_L1_at_epoch100 | 0.146350 | 0.1464 | 0.1463 | not used | half-up |
| `results/epoch_table.csv` | 6 | val_L1_at_epoch100 | 0.141750 | 0.1418 | 0.1417 | not used | half-up |
| `results/epoch_table.csv` | 7 | val_L1_at_epoch100 | 0.141750 | 0.1418 | 0.1417 | not used | half-up |
| `results/epoch_table.csv` | 16 | test_L1_whole | 0.093650 | 0.0937 | 0.0936 | half-up | half-up |
| `results/epoch_table.csv` | 26 | test_L1_whole | 0.159450 | 0.1595 | 0.1594 | half-up | half-up |

11 exact ties; every number that appears in the texts is the half-up value; none is round-down. (A stored value like 0.141750 is the value in the stored artifact; whether the unrounded logged value is above or below it is not recoverable from the CSV.)

## 9. Numbers not audited as results

| category | count (docx + md) |
|---|---:|
| n/a (small integer, not audited) | 179 |
| n/a (label/index) | 125 |
| n/a (year) | 28 |
| n/a (section number) | 26 |
| n/a (unit/size) | 25 |
| n/a (1-decimal, not audited) | 15 |
| n/a (identifier) | 9 |
| n/a (date) | 3 |
| n/a (git commit id; exists in repo) | 3 |
| n/a (citation id) | 1 |

Small integers are counts of folds, seeds, donors, layers and the like and were not value-matched in this run (the first audit checked them by reading). The three git commit ids that look like integers (b91b445, 0ed72219) are existing commits (`git cat-file`).

## 10. Per-number table (audited numbers)

Location: docx = section / paragraph or table row; md = line number (section). Tie: **R** row re-read from the cell; **H** adjudicated by hand; **O** other/derived source; **K** keyword-chosen row; **V** value only.

| doc | location | number | verdict | tie | source and value |
|---|---|---|---|---|---|
| docx | Abstract [DRAFT] / para 2 | 0.1428 | match | R | eval_table.csv line 72 [L1] = 0.142812 -> half-up 0.1428 |
| docx | Abstract [DRAFT] / para 2 | 0.1547 | match | R | eval_table.csv line 73 [L1] = 0.154660 -> half-up 0.1547 |
| docx | Abstract [DRAFT] / para 2 | -0.0118 | match | H | basis.json /protocol/paired_L1_mean_of_donor_means = -0.0118482 -> half-up -0.0118 |
| docx | Abstract [DRAFT] / para 2 | 95% | match | K | average_row_protocol_basis.md line 11: \| fold \| donor \| population \| n slices \| n blocks \| Pix2Pix (L1 / SSIM / PSNR) \| Lookup (L = 95 |
| docx | Abstract [DRAFT] / para 2 | -0.0347 | match | R | basis md line 18 has -0.0347: True |
| docx | Abstract [DRAFT] / para 2 | +0.0055 | match | R | basis md line 18 has 0.0055: True |
| docx | Abstract [DRAFT] / para 2 | -0.0543 | match | R | basis md line 17 has -0.0543: True |
| docx | Abstract [DRAFT] / para 2 | 95% | match | V | average_row_protocol_basis.md line 11: \| fold \| donor \| population \| n slices \| n blocks \| Pix2Pix (L1 / SSIM / PSNR) \| Lookup (L = 95 |
| docx | Abstract [DRAFT] / para 2 | -0.0615 | match | R | basis md line 17 has -0.0615: True |
| docx | Abstract [DRAFT] / para 2 | -0.0452 | match | R | basis md line 17 has -0.0452: True |
| docx | Abstract [DRAFT] / para 2 | 92 | match | K | eval_table.csv line 29: ds003590 (T2w->Nissl RGB) \| held-out blocks of the single donor (within-donor) \| fold - \| pooled (both test bl = 92 |
| docx | Abstract [DRAFT] / para 2 | 1,000 | match | R | eval_table.csv line 55 [epoch] = 1000 -> half-up 1000 |
| docx | Abstract [DRAFT] / para 2 | 12 | match | K | eval_table.csv line 23: NextBrain (MRI->H&E) \| donor EX9-19 \| fold 5 \| whole \| Pix2Pix \| final \| seed 1234 \| ep 100 [PSNR_dB] = 12.183682 |
| docx | Abstract [DRAFT] / para 2 | 15 | match | K | eval_table.csv line 71: Ahead (R2*->thionin, 1 ch) \| donor 122017 (trained on 152017) \| fold B \| whole \| Pix2Pix \| best \| seed 2026111 = 14.706515 |
| docx | Abstract [DRAFT] / para 2 | 0.2635 | match | R | eval_table.csv line 60 [L1] = 0.263497 -> half-up 0.2635 |
| docx | Abstract [DRAFT] / para 2 | 0.2647 | match | R | eval_table.csv line 59 [L1] = 0.264701 -> half-up 0.2647 |
| docx | Abstract [DRAFT] / para 2 | 0.3375 | match | R | epoch_table.csv line 17 [test_L1_lookup_whole] = 0.337503 -> half-up 0.3375 |
| docx | Abstract [DRAFT] / para 2 | 0.1372 | match | R | eval_table.csv line 68 [L1] = 0.137213 -> half-up 0.1372 |
| docx | Abstract [DRAFT] / para 2 | 0.1665 | match | R | eval_table.csv line 66 [L1] = 0.166493 -> half-up 0.1665 |
| docx | Abstract [DRAFT] / para 2 | 0.1635 | match | R | eval_table.csv line 64 [L1] = 0.163516 -> half-up 0.1635 |
| docx | Abstract [DRAFT] / para 2 | 0.0293 | match | H | diag-derived B final-epoch L1 seed spread (max-min) = 0.02927957 -> half-up 0.0293 |
| docx | Abstract [DRAFT] / para 2 | 0.0043 | match (other file) | O | other file outputs/dataset3/test_scores/foldB_seed20261115_best.json: outputs/dataset3/test_scores/foldB_seed20261115_best.json = 0.004284607246518135 |
| docx | 1 Introduction [PLANNED] / para 2 | 12 | match | V | eval_table.csv line 11: NextBrain (MRI->H&E) \| donor P85-18 \| fold 4 \| whole \| Pix2Pix \| best \| seed 1234 \| ep 4 [PSNR_dB] = 12.438910 |
| docx | 2 Related Work [PLANNED] / para 2 | 25 | match (derived) | O | derived % (eval_table.csv): DERIVED P2P(line 35)-lut(line 47) [L1] ds003590 (T2w->Nissl RGB) fold - final seed 20261112 pct of baseline = 25.29721714724494929435750788 |
| docx | 3 Data [DRAFT] / table T1r3 | 12 | match | V | eval_table.csv line 81: Ahead (R2*->thionin, 1 ch) \| 2 held-out donors (leave-one-donor-out) \| fold A+B \| whole, mean of 2 donors (see = 12.430937 |
| docx | 3 Data [DRAFT] / table T1r3 | 15 | match | V | eval_table.csv line 71: Ahead (R2*->thionin, 1 ch) \| donor 122017 (trained on 152017) \| fold B \| whole \| Pix2Pix \| best \| seed 2026111 = 14.706515 |
| docx | 3 Data [DRAFT] / para 2 | 21 | match (other file) | O | other file outputs/nextbrain_fold1_he/history.csv: outputs/nextbrain_fold1_he/history.csv = 21 |
| docx | 3 Data [DRAFT] / para 2 | 600 | match (other file) | O | other file DATASET3_SHEET.md: DATASET3_SHEET.md = 600 |
| docx | 3 Data [DRAFT] / para 2 | 12 | match | V | eval_table.csv line 81: Ahead (R2*->thionin, 1 ch) \| 2 held-out donors (leave-one-donor-out) \| fold A+B \| whole, mean of 2 donors (see = 12.430937 |
| docx | 4 Methods / para 2 | 72 | match (other file) | O | other file outputs/nextbrain_analysis_addendum2.md: outputs/nextbrain_analysis_addendum2.md = 72 |
| docx | 4 Methods / para 2 | 38 | match | V | average_row_protocol_basis.md line 9: Basis: each fold follows its governing document (folds 1-3 whole; fold 4 excluding the 38 = 38 |
| docx | 4 Methods / para 2 | 28 | match | V | average_row_protocol_basis.md line 9: Basis: each fold follows its governing document (folds 1-3 whole; fold 4 excluding the 38 = 28 |
| docx | 4 Methods / para 2 | 34 | match (derived) | O | derived % (eval_table.csv): DERIVED P2P(line 30)-lut(line 48) [L1] ds003590 (T2w->Nissl RGB) fold - final seed 20261111 pct of baseline = 34.45455367095471936854155997 |
| docx | 4 Methods / para 2 | 19 | match | V | average_row_protocol_basis.md line 17: \| 5 \| EX9-19 \| whole \| 1077 \| 48 \| 0.1541 / 0.4953 / 13.24 \| 0.2084 / 0.4584 / 12.33 \| 0.2 = 19 |
| docx | 4 Methods / para 2 | 48 | match | V | eval_table.csv line 17: NextBrain (MRI->H&E) \| donor EX9-19 \| fold 5 \| whole \| Pix2Pix \| best \| seed 1234 \| ep 17 [n_blocks] = 48 |
| docx | 4 Methods / para 2 | 256 | match (other file) | O | other file DATASET2_SHEET.md: DATASET2_SHEET.md = 256 |
| docx | 4 Methods / para 2 | 25 | match (derived) | O | derived % (eval_table.csv): DERIVED P2P(line 35)-lut(line 47) [L1] ds003590 (T2w->Nissl RGB) fold - final seed 20261112 pct of baseline = 25.29721714724494929435750788 |
| docx | 4 Methods / para 2 | 10 | match | V | eval_table.csv line 62: Ahead (R2*->thionin, 1 ch) \| donor 152017 (trained on 122017) \| fold A \| whole \| Pix2Pix \| best \| seed 2026111 = 9.593828 |
| docx | 4 Methods / para 2 | 99 | match (other file) | O | other file PROTOCOL_DATASET2.md: PROTOCOL_DATASET2.md = 99 |
| docx | 4 Methods / para 2 | 394 | match (other file) | O | other file PROTOCOL_DATASET3.md: PROTOCOL_DATASET3.md = 394 |
| docx | 4 Methods / para 2 | 256 | match (other file) | O | other file DATASET2_SHEET.md: DATASET2_SHEET.md = 256 |
| docx | 4 Methods / para 3 | 32 | match (other file) | O | other file configs/dataset3_pix2pix_1ch.json: configs/dataset3_pix2pix_1ch.json = 32 |
| docx | 4 Methods / para 3 | 32 | match (other file) | O | other file configs/dataset3_pix2pix_1ch.json: configs/dataset3_pix2pix_1ch.json = 32 |
| docx | 4 Methods / para 3 | 256 | match (other file) | O | other file configs/nextbrain_fold1_he.json: configs/nextbrain_fold1_he.json = 256 |
| docx | 4 Methods / para 3 | 100 | match | V | eval_table.csv line 23: NextBrain (MRI->H&E) \| donor EX9-19 \| fold 5 \| whole \| Pix2Pix \| final \| seed 1234 \| ep 100 [epoch] = 100 |
| docx | 4 Methods / para 3 | 0.999 | match (other file) | O | other file PROTOCOL_DATASET3D.md: PROTOCOL_DATASET3D.md = 0.999 |
| docx | 4 Methods / para 3 | 0.02 | match (other file) | H | scripts: `networks.init_net(..., "normal", 0.02)`; see section 5 |
| docx | 4 Methods / para 3 | 100 | match | R | eval_table.csv line 23 [epoch] = 100 -> half-up 100 |
| docx | 4 Methods / para 3 | 50 | match (other file) | O | other file configs/nextbrain_fold1_he.json: configs/nextbrain_fold1_he.json = 50 |
| docx | 4 Methods / para 3 | 50 | match (other file) | O | other file configs/nextbrain_fold1_he.json: configs/nextbrain_fold1_he.json = 50 |
| docx | 4 Methods / para 3 | 1234 | match | K | eval_table.csv line 2: NextBrain (MRI->H&E) \| donor P57-16 \| fold 1 \| whole \| Pix2Pix \| best \| seed 1234 \| ep 53 [seed] = 1234 |
| docx | 4 Methods / para 3 | 100 | match | R | eval_table.csv line 23 [epoch] = 100 -> half-up 100 |
| docx | 4 Methods / para 3 | 53 | match | K | eval_table.csv line 2: NextBrain (MRI->H&E) \| donor P57-16 \| fold 1 \| whole \| Pix2Pix \| best \| seed 1234 \| ep 53 [epoch] = 53 |
| docx | 4 Methods / para 3 | 17 | match | K | eval_table.csv line 17: NextBrain (MRI->H&E) \| donor EX9-19 \| fold 5 \| whole \| Pix2Pix \| best \| seed 1234 \| ep 17 [epoch] = 17 |
| docx | 4 Methods / para 3 | 20261111 | match | R | eval_table.csv line 29 [seed] = 20261111 -> half-up 20261111 |
| docx | 4 Methods / para 3 | 20261112 | match | R | eval_table.csv line 35 [seed] = 20261112 -> half-up 20261112 |
| docx | 4 Methods / para 3 | 20261113 | match | R | eval_table.csv line 41 [seed] = 20261113 -> half-up 20261113 |
| docx | 4 Methods / para 4 | 256 | match (other file) | O | other file DATASET2_SHEET.md: DATASET2_SHEET.md = 256 |
| docx | 4 Methods / para 4 | 256 | match (other file) | O | other file DATASET2_SHEET.md: DATASET2_SHEET.md = 256 |
| docx | 4 Methods / para 5 | 20261111 | match | R | eval_table.csv line 29 [seed] = 20261111 -> half-up 20261111 |
| docx | 4 Methods / para 5 | 37 | match (other file) | O | other file outputs/nextbrain_fold1_he/history.csv: outputs/nextbrain_fold1_he/history.csv = 37 |
| docx | 4 Methods / para 5 | 226 | match (other file) | O | other file SPLIT_DATASET2.md: SPLIT_DATASET2.md = 226 |
| docx | 4 Methods / para 5 | 201 | match (other file) | O | other file PROTOCOL_DATASET2.md: PROTOCOL_DATASET2.md = 201 |
| docx | 4 Methods / para 5 | 57 | match (other file) | O | other file LOCK_HASHES.txt: LOCK_HASHES.txt = 57 |
| docx | 4 Methods / para 5 | 47 | match | V | eval_table.csv line 20: NextBrain (MRI->H&E) \| donor EX9-19 \| fold 5 \| excl_flagged \| Pix2Pix \| best \| seed 1234 \| ep 17 [n_blocks] = 47 |
| docx | 4 Methods / para 5 | 114 | match (other file) | O | other file SPLIT_DATASET2.md: SPLIT_DATASET2.md = 114 |
| docx | 4 Methods / para 5 | 92 | match | V | eval_table.csv line 29: ds003590 (T2w->Nissl RGB) \| held-out blocks of the single donor (within-donor) \| fold - \| pooled (both test bl = 92 |
| docx | 4 Methods / para 5 | 96 | match (other file) | O | other file DATASET3_SHEET.md: DATASET3_SHEET.md = 96.39 |
| docx | 4 Methods / para 5 | 152 | match (other file) | O | other file PROTOCOL_DATASET2.md: PROTOCOL_DATASET2.md = 152 |
| docx | 4 Methods / para 5 | 378 | match (other file) | O | other file PROTOCOL_DATASET2.md: PROTOCOL_DATASET2.md = 378 |
| docx | 4 Methods / para 5 | 434 | match (other file) | O | other file PROTOCOL_DATASET2.md: PROTOCOL_DATASET2.md = 434 |
| docx | 4 Methods / para 5 | 20261114 | match (other file) | O | other file PROTOCOL_DATASET3.md: PROTOCOL_DATASET3.md = 20261114 |
| docx | 4 Methods / para 5 | 35 | match (other file) | O | other file PROTOCOL_DATASET3.md: PROTOCOL_DATASET3.md = 35 |
| docx | 4 Methods / para 5 | 12 | match | K | eval_table.csv line 81: Ahead (R2*->thionin, 1 ch) \| 2 held-out donors (leave-one-donor-out) \| fold A+B \| whole, mean of 2 donors (see = 12.430937 |
| docx | 4 Methods / para 5 | 196 | match (other file) | O | other file PROTOCOL_DATASET3.md: PROTOCOL_DATASET3.md = 196 |
| docx | 4 Methods / para 5 | 48 | match | V | eval_table.csv line 17: NextBrain (MRI->H&E) \| donor EX9-19 \| fold 5 \| whole \| Pix2Pix \| best \| seed 1234 \| ep 17 [n_blocks] = 48 |
| docx | 4 Methods / para 5 | 15 | match | K | eval_table.csv line 71: Ahead (R2*->thionin, 1 ch) \| donor 122017 (trained on 152017) \| fold B \| whole \| Pix2Pix \| best \| seed 2026111 = 14.706515 |
| docx | 4 Methods / para 5 | 359 | match | K | eval_table.csv line 56: Ahead (R2*->thionin, 1 ch) \| donor 152017 (trained on 122017) \| fold A \| whole \| Lookup (gray-level LUT) \| n/a = 359 |
| docx | 4 Methods / para 5 | 176 | match | V | eval_table.csv line 69: Ahead (R2*->thionin, 1 ch) \| donor 122017 (trained on 152017) \| fold B \| whole \| Pix2Pix \| best \| seed 2026111 = 176 |
| docx | 4 Methods / para 5 | 43 | match (other file) | O | other file BASIS_NOTE.md: BASIS_NOTE.md = 43 |
| docx | 4 Methods / para 5 | 384 | match | V | eval_table.csv line 64: Ahead (R2*->thionin, 1 ch) \| donor 122017 (trained on 152017) \| fold B \| whole \| Lookup (gray-level LUT) \| n/a = 384 |
| docx | 4 Methods / para 7 | 20261111 | match | R | eval_table.csv line 53 [seed] = 20261111 -> half-up 20261111 |
| docx | 4 Methods / para 7 | 100 | match | K | eval_table.csv line 29: ds003590 (T2w->Nissl RGB) \| held-out blocks of the single donor (within-donor) \| fold - \| pooled (both test bl = 100 |
| docx | 4 Methods / para 7 | 1,000 | match | K | eval_table.csv line 55: ds003590 (T2w->Nissl RGB) \| held-out blocks of the single donor (within-donor) \| fold - \| pooled (both test bl = 1000 |
| docx | 4 Methods / para 7 | 200 | match | V | eval_table.csv line 53: ds003590 (T2w->Nissl RGB) \| held-out blocks of the single donor (within-donor) \| fold - \| pooled (both test bl = 200 |
| docx | 4 Methods / para 7 | 500 | match | V | eval_table.csv line 54: ds003590 (T2w->Nissl RGB) \| held-out blocks of the single donor (within-donor) \| fold - \| pooled (both test bl = 500 |
| docx | 4 Methods / para 7 | 1,000 | match | V | eval_table.csv line 55: ds003590 (T2w->Nissl RGB) \| held-out blocks of the single donor (within-donor) \| fold - \| pooled (both test bl = 1000 |
| docx | 5 Evaluation Protocol [DRAFT / para 2 | 10 | match | V | eval_table.csv line 4: NextBrain (MRI->H&E) \| donor P57-16 \| fold 1 \| whole \| Mean image \| n/a (fit on training donors) \| seed \| ep = 10.059660 |
| docx | 5 Evaluation Protocol [DRAFT / para 5 | 38 | match | V | average_row_protocol_basis.md line 9: Basis: each fold follows its governing document (folds 1-3 whole; fold 4 excluding the 38 = 38 |
| docx | 5 Evaluation Protocol [DRAFT / para 6 | 10,000 | match | V | average_row_protocol_basis.md line 48: Method as `paired_diff.md`: mean of donor means, 95% CI from the two-stage bootstrap (dono = 10000 |
| docx | 5 Evaluation Protocol [DRAFT / para 6 | 12345 | match | V | average_row_protocol_basis.md line 48: Method as `paired_diff.md`: mean of donor means, 95% CI from the two-stage bootstrap (dono = 12345 |
| docx | 5 Evaluation Protocol [DRAFT / para 6 | 1,077 | match | R | eval_table.csv line 17 [n_slices] = 1077 -> half-up 1077 |
| docx | 5 Evaluation Protocol [DRAFT / para 6 | 48 | match | K | eval_table.csv line 17: NextBrain (MRI->H&E) \| donor EX9-19 \| fold 5 \| whole \| Pix2Pix \| best \| seed 1234 \| ep 17 [n_blocks] = 48 |
| docx | 5 Evaluation Protocol [DRAFT / para 6 | 34 | match (derived) | O | derived % (eval_table.csv): DERIVED P2P(line 30)-lut(line 48) [L1] ds003590 (T2w->Nissl RGB) fold - final seed 20261111 pct of baseline = 34.45455367095471936854155997 |
| docx | 5 Evaluation Protocol [DRAFT / para 6 | 19 | match | V | average_row_protocol_basis.md line 17: \| 5 \| EX9-19 \| whole \| 1077 \| 48 \| 0.1541 / 0.4953 / 13.24 \| 0.2084 / 0.4584 / 12.33 \| 0.2 = 19 |
| docx | 5 Evaluation Protocol [DRAFT / para 6 | 48 | match | R | eval_table.csv line 17 [n_blocks] = 48 -> half-up 48 |
| docx | 5 Evaluation Protocol [DRAFT / para 6 | 1,043 | match | R | eval_table.csv line 20 [n_slices] = 1043 -> half-up 1043 |
| docx | 5 Evaluation Protocol [DRAFT / para 6 | 47 | match | R | eval_table.csv line 20 [n_blocks] = 47 -> half-up 47 |
| docx | 5 Evaluation Protocol [DRAFT / para 7 | 47 | match | K | eval_table.csv line 20: NextBrain (MRI->H&E) \| donor EX9-19 \| fold 5 \| excl_flagged \| Pix2Pix \| best \| seed 1234 \| ep 17 [n_blocks] = 47 |
| docx | 6.1 NextBrain [DRAFT] / table T2r1 | 53 | match | V | eval_table.csv line 2: NextBrain (MRI->H&E) \| donor P57-16 \| fold 1 \| whole \| Pix2Pix \| best \| seed 1234 \| ep 53 [epoch] = 53 |
| docx | 6.1 NextBrain [DRAFT] / table T2r1 | 0.1493 | match | R | eval_table.csv line 2 [L1] = 0.149281 -> half-up 0.1493 |
| docx | 6.1 NextBrain [DRAFT] / table T2r1 | 0.4102 | match | R | eval_table.csv line 2 [SSIM] = 0.410243 -> half-up 0.4102 |
| docx | 6.1 NextBrain [DRAFT] / table T2r1 | 12.96 | match | R | eval_table.csv line 2 [PSNR_dB] = 12.960214 -> half-up 12.96 |
| docx | 6.1 NextBrain [DRAFT] / table T2r1 | 0.1501 | match | R | eval_table.csv line 3 [L1] = 0.150117 -> half-up 0.1501 |
| docx | 6.1 NextBrain [DRAFT] / table T2r1 | 0.4489 | match | R | eval_table.csv line 3 [SSIM] = 0.448934 -> half-up 0.4489 |
| docx | 6.1 NextBrain [DRAFT] / table T2r1 | 13.60 | match | R | eval_table.csv line 3 [PSNR_dB] = 13.598401 -> half-up 13.60 |
| docx | 6.1 NextBrain [DRAFT] / table T2r1 | 0.2619 | match | R | eval_table.csv line 4 [L1] = 0.261884 -> half-up 0.2619 |
| docx | 6.1 NextBrain [DRAFT] / table T2r1 | 0.2370 | match | R | eval_table.csv line 4 [SSIM] = 0.236980 -> half-up 0.2370 |
| docx | 6.1 NextBrain [DRAFT] / table T2r1 | 10.06 | match | R | eval_table.csv line 4 [PSNR_dB] = 10.059660 -> half-up 10.06 |
| docx | 6.1 NextBrain [DRAFT] / table T2r2 | 0.1239 | match | R | eval_table.csv line 5 [L1] = 0.123945 -> half-up 0.1239 |
| docx | 6.1 NextBrain [DRAFT] / table T2r2 | 0.4935 | match | R | eval_table.csv line 5 [SSIM] = 0.493528 -> half-up 0.4935 |
| docx | 6.1 NextBrain [DRAFT] / table T2r2 | 14.12 | match | R | eval_table.csv line 5 [PSNR_dB] = 14.123243 -> half-up 14.12 |
| docx | 6.1 NextBrain [DRAFT] / table T2r2 | 0.1352 | match | R | eval_table.csv line 6 [L1] = 0.135151 -> half-up 0.1352 |
| docx | 6.1 NextBrain [DRAFT] / table T2r2 | 0.5218 | match | R | eval_table.csv line 6 [SSIM] = 0.521755 -> half-up 0.5218 |
| docx | 6.1 NextBrain [DRAFT] / table T2r2 | 15.23 | match | R | eval_table.csv line 6 [PSNR_dB] = 15.226530 -> half-up 15.23 |
| docx | 6.1 NextBrain [DRAFT] / table T2r2 | 0.3007 | match | R | eval_table.csv line 7 [L1] = 0.300735 -> half-up 0.3007 |
| docx | 6.1 NextBrain [DRAFT] / table T2r2 | 0.2836 | match | R | eval_table.csv line 7 [SSIM] = 0.283563 -> half-up 0.2836 |
| docx | 6.1 NextBrain [DRAFT] / table T2r2 | 9.17 | match | R | eval_table.csv line 7 [PSNR_dB] = 9.173860 -> half-up 9.17 |
| docx | 6.1 NextBrain [DRAFT] / table T2r3 | 0.1380 | match | R | eval_table.csv line 8 [L1] = 0.138047 -> half-up 0.1380 |
| docx | 6.1 NextBrain [DRAFT] / table T2r3 | 0.4766 | match | R | eval_table.csv line 8 [SSIM] = 0.476624 -> half-up 0.4766 |
| docx | 6.1 NextBrain [DRAFT] / table T2r3 | 13.64 | match | R | eval_table.csv line 8 [PSNR_dB] = 13.639421 -> half-up 13.64 |
| docx | 6.1 NextBrain [DRAFT] / table T2r3 | 0.1237 | match | R | eval_table.csv line 9 [L1] = 0.123652 -> half-up 0.1237 |
| docx | 6.1 NextBrain [DRAFT] / table T2r3 | 0.5195 | match | R | eval_table.csv line 9 [SSIM] = 0.519536 -> half-up 0.5195 |
| docx | 6.1 NextBrain [DRAFT] / table T2r3 | 14.81 | match | R | eval_table.csv line 9 [PSNR_dB] = 14.809763 -> half-up 14.81 |
| docx | 6.1 NextBrain [DRAFT] / table T2r3 | 0.2475 | match | R | eval_table.csv line 10 [L1] = 0.247499 -> half-up 0.2475 |
| docx | 6.1 NextBrain [DRAFT] / table T2r3 | 0.2951 | match | R | eval_table.csv line 10 [SSIM] = 0.295097 -> half-up 0.2951 |
| docx | 6.1 NextBrain [DRAFT] / table T2r3 | 10.35 | match | R | eval_table.csv line 10 [PSNR_dB] = 10.354831 -> half-up 10.35 |
| docx | 6.1 NextBrain [DRAFT] / table T2r4 | 38 | match | V | average_row_protocol_basis.md line 9: Basis: each fold follows its governing document (folds 1-3 whole; fold 4 excluding the 38 = 38 |
| docx | 6.1 NextBrain [DRAFT] / table T2r4 | 956 | match | V | eval_table.csv line 14: NextBrain (MRI->H&E) \| donor P85-18 \| fold 4 \| excl_flagged \| Pix2Pix \| best \| seed 1234 \| ep 4 [n_slices] = 956 |
| docx | 6.1 NextBrain [DRAFT] / table T2r4 | 0.1487 | match | R | eval_table.csv line 14 [L1] = 0.148730 -> half-up 0.1487 |
| docx | 6.1 NextBrain [DRAFT] / table T2r4 | 0.4249 | match | R | eval_table.csv line 14 [SSIM] = 0.424922 -> half-up 0.4249 |
| docx | 6.1 NextBrain [DRAFT] / table T2r4 | 12.68 | match | R | eval_table.csv line 14 [PSNR_dB] = 12.682338 -> half-up 12.68 |
| docx | 6.1 NextBrain [DRAFT] / table T2r4 | 0.1560 | match | R | eval_table.csv line 15 [L1] = 0.156017 -> half-up 0.1560 |
| docx | 6.1 NextBrain [DRAFT] / table T2r4 | 0.4432 | match | R | eval_table.csv line 15 [SSIM] = 0.443196 -> half-up 0.4432 |
| docx | 6.1 NextBrain [DRAFT] / table T2r4 | 13.03 | match | R | eval_table.csv line 15 [PSNR_dB] = 13.034009 -> half-up 13.03 |
| docx | 6.1 NextBrain [DRAFT] / table T2r4 | 0.2632 | match | R | eval_table.csv line 16 [L1] = 0.263200 -> half-up 0.2632 |
| docx | 6.1 NextBrain [DRAFT] / table T2r4 | 0.2594 | match | R | eval_table.csv line 16 [SSIM] = 0.259397 -> half-up 0.2594 |
| docx | 6.1 NextBrain [DRAFT] / table T2r4 | 10.01 | match | R | eval_table.csv line 16 [PSNR_dB] = 10.013836 -> half-up 10.01 |
| docx | 6.1 NextBrain [DRAFT] / table T2r5 | 1,077 | match | R | eval_table.csv line 17 [n_slices] = 1077 -> half-up 1077 |
| docx | 6.1 NextBrain [DRAFT] / table T2r5 | 17 | match | V | eval_table.csv line 17: NextBrain (MRI->H&E) \| donor EX9-19 \| fold 5 \| whole \| Pix2Pix \| best \| seed 1234 \| ep 17 [epoch] = 17 |
| docx | 6.1 NextBrain [DRAFT] / table T2r5 | 0.1541 | match | R | eval_table.csv line 17 [L1] = 0.154056 -> half-up 0.1541 |
| docx | 6.1 NextBrain [DRAFT] / table T2r5 | 0.4953 | match | R | eval_table.csv line 17 [SSIM] = 0.495306 -> half-up 0.4953 |
| docx | 6.1 NextBrain [DRAFT] / table T2r5 | 13.24 | match | R | eval_table.csv line 17 [PSNR_dB] = 13.244029 -> half-up 13.24 |
| docx | 6.1 NextBrain [DRAFT] / table T2r5 | 0.2084 | match | R | eval_table.csv line 18 [L1] = 0.208364 -> half-up 0.2084 |
| docx | 6.1 NextBrain [DRAFT] / table T2r5 | 0.4584 | match | R | eval_table.csv line 18 [SSIM] = 0.458397 -> half-up 0.4584 |
| docx | 6.1 NextBrain [DRAFT] / table T2r5 | 12.33 | match | R | eval_table.csv line 18 [PSNR_dB] = 12.328666 -> half-up 12.33 |
| docx | 6.1 NextBrain [DRAFT] / table T2r5 | 0.2930 | match | R | eval_table.csv line 19 [L1] = 0.292990 -> half-up 0.2930 |
| docx | 6.1 NextBrain [DRAFT] / table T2r5 | 0.3252 | match | R | eval_table.csv line 19 [SSIM] = 0.325202 -> half-up 0.3252 |
| docx | 6.1 NextBrain [DRAFT] / table T2r5 | 9.66 | match | R | eval_table.csv line 19 [PSNR_dB] = 9.655477 -> half-up 9.66 |
| docx | 6.1 NextBrain [DRAFT] / table T2r6 | 0.1428 | match | R | eval_table.csv line 72 [L1] = 0.142812 -> half-up 0.1428 |
| docx | 6.1 NextBrain [DRAFT] / table T2r6 | 0.4601 | match | R | eval_table.csv line 72 [SSIM] = 0.460125 -> half-up 0.4601 |
| docx | 6.1 NextBrain [DRAFT] / table T2r6 | 13.33 | match | R | eval_table.csv line 72 [PSNR_dB] = 13.329849 -> half-up 13.33 |
| docx | 6.1 NextBrain [DRAFT] / table T2r6 | 0.1547 | match | R | eval_table.csv line 73 [L1] = 0.154660 -> half-up 0.1547 |
| docx | 6.1 NextBrain [DRAFT] / table T2r6 | 0.4784 | match | R | eval_table.csv line 73 [SSIM] = 0.478363 -> half-up 0.4784 |
| docx | 6.1 NextBrain [DRAFT] / table T2r6 | 13.80 | match | R | eval_table.csv line 73 [PSNR_dB] = 13.799474 -> half-up 13.80 |
| docx | 6.1 NextBrain [DRAFT] / table T2r6 | 0.2733 | match | R | eval_table.csv line 74 [L1] = 0.273262 -> half-up 0.2733 |
| docx | 6.1 NextBrain [DRAFT] / table T2r6 | 0.2800 | match | R | eval_table.csv line 74 [SSIM] = 0.280048 -> half-up 0.2800 |
| docx | 6.1 NextBrain [DRAFT] / table T2r6 | 9.85 | match | R | eval_table.csv line 74 [PSNR_dB] = 9.851533 -> half-up 9.85 |
| docx | 6.1 NextBrain [DRAFT] / para 2 | 38 | match | V | average_row_protocol_basis.md line 9: Basis: each fold follows its governing document (folds 1-3 whole; fold 4 excluding the 38 = 38 |
| docx | 6.1 NextBrain [DRAFT] / para 2 | 28 | match | V | average_row_protocol_basis.md line 9: Basis: each fold follows its governing document (folds 1-3 whole; fold 4 excluding the 38 = 28 |
| docx | 6.1 NextBrain [DRAFT] / para 2 | 956 | match | R | eval_table.csv line 14 [n_slices] = 956 -> half-up 956 |
| docx | 6.1 NextBrain [DRAFT] / para 2 | 994 | match | V | eval_table.csv line 11: NextBrain (MRI->H&E) \| donor P85-18 \| fold 4 \| whole \| Pix2Pix \| best \| seed 1234 \| ep 4 [n_slices] = 994 |
| docx | 6.1 NextBrain [DRAFT] / para 2 | 1,077 | match | R | eval_table.csv line 17 [n_slices] = 1077 -> half-up 1077 |
| docx | 6.1 NextBrain [DRAFT] / para 2 | 48 | match | V | eval_table.csv line 17: NextBrain (MRI->H&E) \| donor EX9-19 \| fold 5 \| whole \| Pix2Pix \| best \| seed 1234 \| ep 17 [n_blocks] = 48 |
| docx | 6.1 NextBrain [DRAFT] / para 2 | 34 | match (derived) | O | derived % (eval_table.csv): DERIVED P2P(line 30)-lut(line 48) [L1] ds003590 (T2w->Nissl RGB) fold - final seed 20261111 pct of baseline = 34.45455367095471936854155997 |
| docx | 6.1 NextBrain [DRAFT] / para 2 | 19 | match | V | average_row_protocol_basis.md line 33: ## 3. All-excluding-flagged basis (fold 4: 956; fold 5 excluding block EX9-19/48: 1,043 sl = 19 |
| docx | 6.1 NextBrain [DRAFT] / para 2 | 48 | match | V | eval_table.csv line 17: NextBrain (MRI->H&E) \| donor EX9-19 \| fold 5 \| whole \| Pix2Pix \| best \| seed 1234 \| ep 17 [n_blocks] = 48 |
| docx | 6.1 NextBrain [DRAFT] / para 2 | 19 | match | K | average_row_protocol_basis.md line 33: ## 3. All-excluding-flagged basis (fold 4: 956; fold 5 excluding block EX9-19/48: 1,043 sl = 19 |
| docx | 6.1 NextBrain [DRAFT] / para 2 | 48 | match | R | eval_table.csv line 17 [n_blocks] = 48 -> half-up 48 |
| docx | 6.1 NextBrain [DRAFT] / para 2 | 1,043 | match | R | eval_table.csv line 20 [n_slices] = 1043 -> half-up 1043 |
| docx | 6.1 NextBrain [DRAFT] / para 2 | 47 | match | R | eval_table.csv line 20 [n_blocks] = 47 -> half-up 47 |
| docx | 6.1 NextBrain [DRAFT] / para 2 | 994 | match | K | eval_table.csv line 11: NextBrain (MRI->H&E) \| donor P85-18 \| fold 4 \| whole \| Pix2Pix \| best \| seed 1234 \| ep 4 [n_slices] = 994 |
| docx | 6.1 NextBrain [DRAFT] / para 2 | 0.1593 | match | R | eval_table.csv line 11 [L1] = 0.159257 -> half-up 0.1593 |
| docx | 6.1 NextBrain [DRAFT] / para 2 | 0.4104 | match | R | eval_table.csv line 11 [SSIM] = 0.410417 -> half-up 0.4104 |
| docx | 6.1 NextBrain [DRAFT] / para 2 | 12.44 | match | R | eval_table.csv line 11 [PSNR_dB] = 12.438910 -> half-up 12.44 |
| docx | 6.1 NextBrain [DRAFT] / para 2 | 0.1701 | match | R | eval_table.csv line 12 [L1] = 0.170147 -> half-up 0.1701 |
| docx | 6.1 NextBrain [DRAFT] / para 2 | 0.4258 | match | R | eval_table.csv line 12 [SSIM] = 0.425802 -> half-up 0.4258 |
| docx | 6.1 NextBrain [DRAFT] / para 2 | 12.73 | match | R | eval_table.csv line 12 [PSNR_dB] = 12.725440 -> half-up 12.73 |
| docx | 6.1 NextBrain [DRAFT] / para 2 | 0.2581 | match | R | eval_table.csv line 13 [L1] = 0.258099 -> half-up 0.2581 |
| docx | 6.1 NextBrain [DRAFT] / para 2 | 0.2539 | match | R | eval_table.csv line 13 [SSIM] = 0.253874 -> half-up 0.2539 |
| docx | 6.1 NextBrain [DRAFT] / para 2 | 10.24 | match | R | eval_table.csv line 13 [PSNR_dB] = 10.244851 -> half-up 10.24 |
| docx | 6.1 NextBrain [DRAFT] / para 2 | -0.0008 | match | H | basis.json /protocol/per_fold/1/paired_L1_diff = -0.0008361 -> half-up -0.0008 |
| docx | 6.1 NextBrain [DRAFT] / para 2 | -0.0112 | match | H | basis.json /protocol/per_fold/2/paired_L1_diff = -0.0112058 -> half-up -0.0112 |
| docx | 6.1 NextBrain [DRAFT] / para 2 | +0.0144 | match | H | basis.json /protocol/per_fold/3/paired_L1_diff = 0.01439513 -> half-up +0.0144 |
| docx | 6.1 NextBrain [DRAFT] / para 2 | -0.0073 | match | H | basis.json /protocol/per_fold/4/paired_L1_diff = -0.0072871 -> half-up -0.0073 |
| docx | 6.1 NextBrain [DRAFT] / para 2 | -0.0109 | match | H | basis.json /whole/per_fold/4/paired_L1_diff = -0.0108897 -> half-up -0.0109 |
| docx | 6.1 NextBrain [DRAFT] / para 2 | -0.0543 | match | H | basis.json /protocol/per_fold/5/paired_L1_diff = -0.0543072 -> half-up -0.0543 |
| docx | 6.1 NextBrain [DRAFT] / para 2 | -0.0615 | match | R | basis md line 17 has -0.0615: True |
| docx | 6.1 NextBrain [DRAFT] / para 2 | -0.0452 | match | R | basis md line 17 has -0.0452: True |
| docx | 6.1 NextBrain [DRAFT] / para 2 | -0.0118 | match | H | basis.json /protocol/paired_L1_mean_of_donor_means = -0.0118482 -> half-up -0.0118 |
| docx | 6.1 NextBrain [DRAFT] / para 2 | -0.0347 | match | R | basis md line 18 has -0.0347: True |
| docx | 6.1 NextBrain [DRAFT] / para 2 | +0.0055 | match | R | basis md line 18 has 0.0055: True |
| docx | 6.1 NextBrain [DRAFT] / para 2 | -0.0126 | match | H | basis.json /whole/paired_L1_mean_of_donor_means = -0.0125687 -> half-up -0.0126 |
| docx | 6.1 NextBrain [DRAFT] / para 2 | -0.0350 | match | R | basis md line 53 has -0.0350: True |
| docx | 6.1 NextBrain [DRAFT] / para 2 | +0.0049 | match | R | basis md line 53 has 0.0049: True |
| docx | 6.1 NextBrain [DRAFT] / para 2 | -0.0125 | match | R | basis md line 54 has -0.0125: True |
| docx | 6.1 NextBrain [DRAFT] / para 2 | -0.0366 | match | R | basis md line 54 has -0.0366: True |
| docx | 6.1 NextBrain [DRAFT] / para 2 | +0.0055 | match | R | basis md line 54 has 0.0055: True |
| docx | 6.1 NextBrain [DRAFT] / para 2 | 17 | match | K | eval_table.csv line 17: NextBrain (MRI->H&E) \| donor EX9-19 \| fold 5 \| whole \| Pix2Pix \| best \| seed 1234 \| ep 17 [epoch] = 17 |
| docx | 6.1 NextBrain [DRAFT] / para 2 | 26 | match (derived) | O | derived % (eval_table.csv): DERIVED P2P(line 45)-lut(line 48) [L1] ds003590 (T2w->Nissl RGB) fold - best seed 20261113 pct of baseline = 25.66203717651312023619437833 |
| docx | 6.2 Dataset #2 [DRAFT] / para 2 | 96 | match (other file) | O | other file DATASET3_SHEET.md: DATASET3_SHEET.md = 96.39 |
| docx | 6.2 Dataset #2 [DRAFT] / para 2 | 152 | match (other file) | O | other file PROTOCOL_DATASET2.md: PROTOCOL_DATASET2.md = 152 |
| docx | 6.2 Dataset #2 [DRAFT] / para 2 | 378 | match (other file) | O | other file PROTOCOL_DATASET2.md: PROTOCOL_DATASET2.md = 378 |
| docx | 6.2 Dataset #2 [DRAFT] / para 2 | 434 | match (other file) | O | other file PROTOCOL_DATASET2.md: PROTOCOL_DATASET2.md = 434 |
| docx | 6.2 Dataset #2 [DRAFT] / para 2 | 92 | match | R | eval_table.csv line 29 [n_slices] = 92 -> half-up 92 |
| docx | 6.2 Dataset #2 [DRAFT] / table T3r1 | 0.0664 | match | R | eval_table.csv line 48 [L1] = 0.066386 -> half-up 0.0664 |
| docx | 6.2 Dataset #2 [DRAFT] / table T3r1 | 0.0869 | match | R | eval_table.csv line 49 [L1] = 0.086912 -> half-up 0.0869 |
| docx | 6.2 Dataset #2 [DRAFT] / table T3r1 | 0.0755 | match | R | eval_table.csv line 47 [L1] = 0.075534 -> half-up 0.0755 |
| docx | 6.2 Dataset #2 [DRAFT] / table T3r2 | 0.1169 | match | R | eval_table.csv line 51 [L1] = 0.116887 -> half-up 0.1169 |
| docx | 6.2 Dataset #2 [DRAFT] / table T3r2 | 0.2220 | match | R | eval_table.csv line 52 [L1] = 0.221984 -> half-up 0.2220 |
| docx | 6.2 Dataset #2 [DRAFT] / table T3r2 | 0.1637 | match | R | eval_table.csv line 50 [L1] = 0.163724 -> half-up 0.1637 |
| docx | 6.2 Dataset #2 [DRAFT] / table T3r3 | 20261111 | match | R | eval_table.csv line 29 [seed] = 20261111 -> half-up 20261111 |
| docx | 6.2 Dataset #2 [DRAFT] / table T3r3 | 12 | match | K | eval_table.csv line 23: NextBrain (MRI->H&E) \| donor EX9-19 \| fold 5 \| whole \| Pix2Pix \| final \| seed 1234 \| ep 100 [PSNR_dB] = 12.183682 |
| docx | 6.2 Dataset #2 [DRAFT] / table T3r3 | 13 | match | K | eval_table.csv line 80: Ahead (R2*->thionin, 1 ch) \| 2 held-out donors (leave-one-donor-out) \| fold A+B \| whole, mean of 2 donors (see = 12.685315 |
| docx | 6.2 Dataset #2 [DRAFT] / table T3r3 | 0.0893 | match | R | eval_table.csv line 30 [L1] = 0.089259 -> half-up 0.0893 |
| docx | 6.2 Dataset #2 [DRAFT] / table T3r3 | 0.0884 | match | R | eval_table.csv line 36 [L1] = 0.088369 -> half-up 0.0884 |
| docx | 6.2 Dataset #2 [DRAFT] / table T3r3 | 0.0892 | match | R | eval_table.csv line 42 [L1] = 0.089171 -> half-up 0.0892 |
| docx | 6.2 Dataset #2 [DRAFT] / table T3r3 | 0.1023 | match | R | eval_table.csv line 31 [L1] = 0.102335 -> half-up 0.1023 |
| docx | 6.2 Dataset #2 [DRAFT] / table T3r3 | 0.1024 | match | R | eval_table.csv line 37 [L1] = 0.102446 -> half-up 0.1024 |
| docx | 6.2 Dataset #2 [DRAFT] / table T3r3 | 0.1034 | match | R | eval_table.csv line 43 [L1] = 0.103388 -> half-up 0.1034 |
| docx | 6.2 Dataset #2 [DRAFT] / table T3r3 | 0.0951 | match | R | eval_table.csv line 29 [L1] = 0.095086 -> half-up 0.0951 |
| docx | 6.2 Dataset #2 [DRAFT] / table T3r3 | 0.0946 | match | R | eval_table.csv line 35 [L1] = 0.094642 -> half-up 0.0946 |
| docx | 6.2 Dataset #2 [DRAFT] / table T3r3 | 0.0955 | match | R | eval_table.csv line 41 [L1] = 0.095507 -> half-up 0.0955 |
| docx | 6.2 Dataset #2 [DRAFT] / table T3r4 | 52 | match | K | eval_table.csv line 38: ds003590 (T2w->Nissl RGB) \| held-out blocks of the single donor (within-donor) \| fold - \| pooled (both test bl = 52 |
| docx | 6.2 Dataset #2 [DRAFT] / table T3r4 | 0.1172 | match | R | eval_table.csv line 33 [L1] = 0.117205 -> half-up 0.1172 |
| docx | 6.2 Dataset #2 [DRAFT] / table T3r4 | 0.0794 | match | R | eval_table.csv line 39 [L1] = 0.079376 -> half-up 0.0794 |
| docx | 6.2 Dataset #2 [DRAFT] / table T3r4 | 0.0834 | match | R | eval_table.csv line 45 [L1] = 0.083422 -> half-up 0.0834 |
| docx | 6.2 Dataset #2 [DRAFT] / table T3r4 | 0.1259 | match | R | eval_table.csv line 34 [L1] = 0.125853 -> half-up 0.1259 |
| docx | 6.2 Dataset #2 [DRAFT] / table T3r4 | 0.0959 | match | R | eval_table.csv line 40 [L1] = 0.095939 -> half-up 0.0959 |
| docx | 6.2 Dataset #2 [DRAFT] / table T3r4 | 0.0964 | match | R | eval_table.csv line 46 [L1] = 0.096389 -> half-up 0.0964 |
| docx | 6.2 Dataset #2 [DRAFT] / table T3r4 | 0.1211 | match | R | eval_table.csv line 32 [L1] = 0.121059 -> half-up 0.1211 |
| docx | 6.2 Dataset #2 [DRAFT] / table T3r4 | 0.0868 | match | R | eval_table.csv line 38 [L1] = 0.086757 -> half-up 0.0868 |
| docx | 6.2 Dataset #2 [DRAFT] / table T3r4 | 0.0892 | match | R | eval_table.csv line 44 [L1] = 0.089201 -> half-up 0.0892 |
| docx | 6.2 Dataset #2 [DRAFT] / para 3 | 92 | match | R | eval_table.csv line 29 [n_slices] = 92 -> half-up 92 |
| docx | 6.2 Dataset #2 [DRAFT] / para 3 | 20261112 | match | R | eval_table.csv line 35 [seed] = 20261112 -> half-up 20261112 |
| docx | 6.2 Dataset #2 [DRAFT] / para 3 | 52 | match | K | eval_table.csv line 38: ds003590 (T2w->Nissl RGB) \| held-out blocks of the single donor (within-donor) \| fold - \| pooled (both test bl = 52 |
| docx | 6.2 Dataset #2 [DRAFT] / para 3 | 92 | match | R | eval_table.csv line 47 [n_slices] = 92 -> half-up 92 |
| docx | 6.2 Dataset #2 [DRAFT] / para 3 | 0.567 | match | R | eval_table.csv line 47 [SSIM] = 0.566525 -> half-up 0.567 |
| docx | 6.2 Dataset #2 [DRAFT] / para 3 | 0.426 | MISMATCH (double rounding) | H | results/eval_table.csv line 41 [SSIM] ds003590 final epoch seed 20261113 pooled = 0.425462 -> half-up 3 dp = **0.425**; rounding the 4-dp value 0.4255 again gives the 0.4 |
| docx | 6.2 Dataset #2 [DRAFT] / para 3 | 0.430 | match | R | eval_table.csv line 35 [SSIM] = 0.429961 -> half-up 0.430 |
| docx | 6.2 Dataset #2 [DRAFT] / para 3 | 18.40 | match | R | eval_table.csv line 47 [PSNR_dB] = 18.396250 -> half-up 18.40 |
| docx | 6.2 Dataset #2 [DRAFT] / para 3 | 16.20 | match | R | eval_table.csv line 41 [PSNR_dB] = 16.196795 -> half-up 16.20 |
| docx | 6.2 Dataset #2 [DRAFT] / para 3 | 16.25 | match | R | eval_table.csv line 29 [PSNR_dB] = 16.250273 -> half-up 16.25 |
| docx | 6.3 Extension, exploratory [ / para 2 | 200 | match | K | eval_table.csv line 53: ds003590 (T2w->Nissl RGB) \| held-out blocks of the single donor (within-donor) \| fold - \| pooled (both test bl = 200 |
| docx | 6.3 Extension, exploratory [ / para 2 | 500 | match | K | eval_table.csv line 54: ds003590 (T2w->Nissl RGB) \| held-out blocks of the single donor (within-donor) \| fold - \| pooled (both test bl = 500 |
| docx | 6.3 Extension, exploratory [ / para 2 | 1,000 | match | K | eval_table.csv line 55: ds003590 (T2w->Nissl RGB) \| held-out blocks of the single donor (within-donor) \| fold - \| pooled (both test bl = 1000 |
| docx | 6.3 Extension, exploratory [ / para 2 | 0.0897 | match | R | eval_table.csv line 53 [L1] = 0.089733 -> half-up 0.0897 |
| docx | 6.3 Extension, exploratory [ / para 2 | 0.0966 | match | R | eval_table.csv line 54 [L1] = 0.096646 -> half-up 0.0966 |
| docx | 6.3 Extension, exploratory [ / para 2 | 0.0937 | match | R | eval_table.csv line 55 [L1] = 0.093650 -> half-up 0.0937 |
| docx | 6.3 Extension, exploratory [ / para 2 | 20261111 | match | R | eval_table.csv line 29 [seed] = 20261111 -> half-up 20261111 |
| docx | 6.3 Extension, exploratory [ / para 2 | 100 | match | K | eval_table.csv line 29: ds003590 (T2w->Nissl RGB) \| held-out blocks of the single donor (within-donor) \| fold - \| pooled (both test bl = 100 |
| docx | 6.3 Extension, exploratory [ / para 2 | 0.0951 | match | R | eval_table.csv line 29 [L1] = 0.095086 -> half-up 0.0951 |
| docx | 6.3 Extension, exploratory [ / para 2 | 92 | match | R | eval_table.csv line 47 [n_slices] = 92 -> half-up 92 |
| docx | 6.4 Dataset #3 [DRAFT] / para 2 | 12 | match | K | eval_table.csv line 81: Ahead (R2*->thionin, 1 ch) \| 2 held-out donors (leave-one-donor-out) \| fold A+B \| whole, mean of 2 donors (see = 12.430937 |
| docx | 6.4 Dataset #3 [DRAFT] / para 2 | 15 | match | V | eval_table.csv line 6: NextBrain (MRI->H&E) \| donor P41-16 \| fold 2 \| whole \| Lookup (gray-level LUT) \| n/a (fit on training donors) = 15.226530 |
| docx | 6.4 Dataset #3 [DRAFT] / para 2 | 359 | match | R | eval_table.csv line 58 [n_slices] = 359 -> half-up 359 |
| docx | 6.4 Dataset #3 [DRAFT] / para 2 | 0.3306 | match | R | eval_table.csv line 57 [L1] = 0.330610 -> half-up 0.3306 |
| docx | 6.4 Dataset #3 [DRAFT] / para 2 | 0.3375 | match | R | epoch_table.csv line 17 [test_L1_lookup_whole] = 0.337503 -> half-up 0.3375 |
| docx | 6.4 Dataset #3 [DRAFT] / para 2 | 20261115 | match | R | eval_table.csv line 58 [seed] = 20261115 -> half-up 20261115 |
| docx | 6.4 Dataset #3 [DRAFT] / para 2 | 16 | match | K | eval_table.csv line 78: ds003590 (T2w->Nissl RGB) \| held-out blocks of the single donor (within-donor) \| fold - \| pooled (both test bl = 16.229264 |
| docx | 6.4 Dataset #3 [DRAFT] / para 2 | 17 | match | K | eval_table.csv line 17: NextBrain (MRI->H&E) \| donor EX9-19 \| fold 5 \| whole \| Pix2Pix \| best \| seed 1234 \| ep 17 [epoch] = 17 |
| docx | 6.4 Dataset #3 [DRAFT] / para 2 | 0.2644 | match | R | eval_table.csv line 58 [L1] = 0.264365 -> half-up 0.2644 |
| docx | 6.4 Dataset #3 [DRAFT] / para 2 | 0.2647 | match | R | eval_table.csv line 59 [L1] = 0.264701 -> half-up 0.2647 |
| docx | 6.4 Dataset #3 [DRAFT] / para 2 | 0.2635 | match | R | eval_table.csv line 60 [L1] = 0.263497 -> half-up 0.2635 |
| docx | 6.4 Dataset #3 [DRAFT] / para 2 | 0.2555 | match | R | eval_table.csv line 61 [L1] = 0.255521 -> half-up 0.2555 |
| docx | 6.4 Dataset #3 [DRAFT] / para 2 | 0.2976 | match | R | eval_table.csv line 62 [L1] = 0.297604 -> half-up 0.2976 |
| docx | 6.4 Dataset #3 [DRAFT] / para 2 | 0.2683 | match | R | eval_table.csv line 63 [L1] = 0.268257 -> half-up 0.2683 |
| docx | 6.4 Dataset #3 [DRAFT] / para 2 | 336 | match | K | eval_table.csv line 60: Ahead (R2*->thionin, 1 ch) \| donor 152017 (trained on 122017) \| fold A \| whole \| Pix2Pix \| final \| seed 202611 = 336 |
| docx | 6.4 Dataset #3 [DRAFT] / para 2 | 356 | match | R | eval_table.csv line 63 [n_slices_pix2pix_L1_below_lookup] = 356 -> half-up 356 |
| docx | 6.4 Dataset #3 [DRAFT] / para 2 | 359 | match | R | eval_table.csv line 61 [n_slices] = 359 -> half-up 359 |
| docx | 6.4 Dataset #3 [DRAFT] / para 2 | 15 | match | K | eval_table.csv line 71: Ahead (R2*->thionin, 1 ch) \| donor 122017 (trained on 152017) \| fold B \| whole \| Pix2Pix \| best \| seed 2026111 = 14.706515 |
| docx | 6.4 Dataset #3 [DRAFT] / para 2 | 12 | match | K | eval_table.csv line 81: Ahead (R2*->thionin, 1 ch) \| 2 held-out donors (leave-one-donor-out) \| fold A+B \| whole, mean of 2 donors (see = 12.430937 |
| docx | 6.4 Dataset #3 [DRAFT] / para 2 | 384 | match | R | eval_table.csv line 66 [n_slices] = 384 -> half-up 384 |
| docx | 6.4 Dataset #3 [DRAFT] / para 2 | 0.1879 | match | R | eval_table.csv line 65 [L1] = 0.187926 -> half-up 0.1879 |
| docx | 6.4 Dataset #3 [DRAFT] / para 2 | 0.1635 | match | R | epoch_table.csv line 23 [test_L1_lookup_whole] = 0.163516 -> half-up 0.1635 |
| docx | 6.4 Dataset #3 [DRAFT] / para 2 | 0.1665 | match | R | eval_table.csv line 66 [L1] = 0.166493 -> half-up 0.1665 |
| docx | 6.4 Dataset #3 [DRAFT] / para 2 | 0.1617 | match | R | eval_table.csv line 67 [L1] = 0.161737 -> half-up 0.1617 |
| docx | 6.4 Dataset #3 [DRAFT] / para 2 | 0.1372 | match | R | eval_table.csv line 68 [L1] = 0.137213 -> half-up 0.1372 |
| docx | 6.4 Dataset #3 [DRAFT] / para 2 | 0.1595 | match | R | eval_table.csv line 69 [L1] = 0.159450 -> half-up 0.1595 |
| docx | 6.4 Dataset #3 [DRAFT] / para 2 | 0.1572 | match | R | eval_table.csv line 70 [L1] = 0.157185 -> half-up 0.1572 |
| docx | 6.4 Dataset #3 [DRAFT] / para 2 | 0.1534 | match | R | eval_table.csv line 71 [L1] = 0.153366 -> half-up 0.1534 |
| docx | 6.4 Dataset #3 [DRAFT] / para 2 | 138 | match | K | eval_table.csv line 66: Ahead (R2*->thionin, 1 ch) \| donor 122017 (trained on 152017) \| fold B \| whole \| Pix2Pix \| final \| seed 202611 = 138 |
| docx | 6.4 Dataset #3 [DRAFT] / para 2 | 169 | match | K | eval_table.csv line 67: Ahead (R2*->thionin, 1 ch) \| donor 122017 (trained on 152017) \| fold B \| whole \| Pix2Pix \| final \| seed 202611 = 169 |
| docx | 6.4 Dataset #3 [DRAFT] / para 2 | 370 | match | K | eval_table.csv line 68: Ahead (R2*->thionin, 1 ch) \| donor 122017 (trained on 152017) \| fold B \| whole \| Pix2Pix \| final \| seed 202611 = 370 |
| docx | 6.4 Dataset #3 [DRAFT] / para 2 | 176 | match | K | eval_table.csv line 69: Ahead (R2*->thionin, 1 ch) \| donor 122017 (trained on 152017) \| fold B \| whole \| Pix2Pix \| best \| seed 2026111 = 176 |
| docx | 6.4 Dataset #3 [DRAFT] / para 2 | 215 | match | K | eval_table.csv line 70: Ahead (R2*->thionin, 1 ch) \| donor 122017 (trained on 152017) \| fold B \| whole \| Pix2Pix \| best \| seed 2026111 = 215 |
| docx | 6.4 Dataset #3 [DRAFT] / para 2 | 216 | match | K | eval_table.csv line 71: Ahead (R2*->thionin, 1 ch) \| donor 122017 (trained on 152017) \| fold B \| whole \| Pix2Pix \| best \| seed 2026111 = 216 |
| docx | 6.4 Dataset #3 [DRAFT] / para 2 | 384 | match | R | eval_table.csv line 64 [n_slices] = 384 -> half-up 384 |
| docx | 6.4 Dataset #3 [DRAFT] / para 2 | 0.08 | match | R | epoch_table.csv line 8 [test_L1_lookup_whole] = 0.075534 -> half-up 0.08 |
| docx | 6.4 Dataset #3 [DRAFT] / para 2 | 0.20 | match | R | eval_table.csv line 21 [L1] = 0.200710 -> half-up 0.20 |
| docx | 6.4 Dataset #3 [DRAFT] / para 2 | 16 | match | K | eval_table.csv line 32: ds003590 (T2w->Nissl RGB) \| held-out blocks of the single donor (within-donor) \| fold - \| pooled (both test bl = 15.802822 |
| docx | 6.4 Dataset #3 [DRAFT] / para 2 | 0.649 | match (other file) | O | other file outputs/dataset3/diagnostics/diagnostics_foldA.json: outputs/dataset3/diagnostics/diagnostics_foldA.json = 0.6489271026009005 |
| docx | 6.4 Dataset #3 [DRAFT] / para 2 | 0.733 | match | H | diagA /arms/seed20261115_best/mean_pearson_r = 0.73320203 -> half-up 0.733 |
| docx | 6.4 Dataset #3 [DRAFT] / para 2 | 0.477 | match (other file) | H | diagnostics_foldB.json /arms/seed20261115_final/mean_pearson_r = 0.4772957 -> 0.477 |
| docx | 6.4 Dataset #3 [DRAFT] / para 2 | 0.555 | MISMATCH (double rounding) | H | outputs/dataset3/diagnostics/diagnostics_foldB.json /arms/seed20261117_best/mean_pearson_r = 0.5544801861 -> half-up 3 dp = **0.554**; 0.5545 is the 4-dp value printed in |
| docx | 6.4 Dataset #3 [DRAFT] / para 2 | 0.353 | match (other file) | O | other file ERRATA_DATASET3.md: ERRATA_DATASET3.md = 0.353364 |
| docx | 6.4 Dataset #3 [DRAFT] / para 2 | 0.164 | match | K | eval_table.csv line 50: ds003590 (T2w->Nissl RGB) \| held-out blocks of the single donor (within-donor) \| fold - \| pooled (both test bl = 0.163724 |
| docx | 6.4 Dataset #3 [DRAFT] / para 2 | 0.408 | match (other file) | O | other file outputs/dataset3/autocorr_mask.json: outputs/dataset3/autocorr_mask.json = 0.40808695116089877 |
| docx | 6.4 Dataset #3 [DRAFT] / para 2 | 0.311 | match (other file) | O | other file outputs/dataset3/autocorr_mask.json: outputs/dataset3/autocorr_mask.json = 0.3109352570944325 |
| docx | 6.4 Dataset #3 [DRAFT] / para 2 | 0.147 | match (other file) | O | other file outputs/dataset3/autocorr_mask.json: outputs/dataset3/autocorr_mask.json = 0.14670726809692963 |
| docx | 6.4 Dataset #3 [DRAFT] / para 2 | 0.167 | match | K | eval_table.csv line 23: NextBrain (MRI->H&E) \| donor EX9-19 \| fold 5 \| whole \| Pix2Pix \| final \| seed 1234 \| ep 100 [L1] = 0.167287 |
| docx | 6.4 Dataset #3 [DRAFT] / para 2 | 0.115 | match | H | diagB /arms/seed20261117_best/L1_calibrated_oracle = 0.11472229 -> half-up 0.115 |
| docx | 6.4 Dataset #3 [DRAFT] / para 2 | 0.121 | match | K | eval_table.csv line 32: ds003590 (T2w->Nissl RGB) \| held-out blocks of the single donor (within-donor) \| fold - \| pooled (both test bl = 0.121059 |
| docx | 6.4 Dataset #3 [DRAFT] / para 2 | 0.2207 | match (other file) | O | other file outputs/dataset3/test_scores/foldA_seed20261115_final.json: outputs/dataset3/test_scores/foldA_seed20261115_final.json = 0.22070595622062683 |
| docx | 6.4 Dataset #3 [DRAFT] / para 2 | 0.1293 | match (other file) | O | other file outputs/dataset3/test_scores/foldB_seed20261115_final.json: outputs/dataset3/test_scores/foldB_seed20261115_final.json = 0.1292666494846344 |
| docx | 6.4 Dataset #3 [DRAFT] / para 2 | 0.2318 | match (other file) | O | other file outputs/dataset3/test_scores/foldA_seed20261116_final.json: outputs/dataset3/test_scores/foldA_seed20261116_final.json = 0.23175691068172455 |
| docx | 6.4 Dataset #3 [DRAFT] / para 2 | 0.1261 | match (other file) | O | other file outputs/dataset3/test_scores/foldA_seed20261115_final.json: outputs/dataset3/test_scores/foldA_seed20261115_final.json = 0.12609028816223145 |
| docx | 6.4 Dataset #3 [DRAFT] / para 2 | 0.0293 | match | H | diag-derived B final-epoch L1 seed spread (max-min) = 0.02927957 -> half-up 0.0293 |
| docx | 6.4 Dataset #3 [DRAFT] / para 2 | 0.0043 | match (other file) | O | other file outputs/dataset3/test_scores/foldB_seed20261115_best.json: outputs/dataset3/test_scores/foldB_seed20261115_best.json = 0.004284607246518135 |
| docx | 6.4 Dataset #3 [DRAFT] / para 2 | 359 | match | V | eval_table.csv line 56: Ahead (R2*->thionin, 1 ch) \| donor 152017 (trained on 122017) \| fold A \| whole \| Lookup (gray-level LUT) \| n/a = 359 |
| docx | 6.4 Dataset #3 [DRAFT] / para 2 | 384 | match | K | eval_table.csv line 64: Ahead (R2*->thionin, 1 ch) \| donor 122017 (trained on 152017) \| fold B \| whole \| Lookup (gray-level LUT) \| n/a = 384 |
| docx | 6.4 Dataset #3 [DRAFT] / para 2 | -0.157 | match (other file) | O | other file PROTOCOL_DATASET3.md: PROTOCOL_DATASET3.md = -0.157 |
| docx | 6.4 Dataset #3 [DRAFT] / para 2 | +0.279 | match (other file) | H | outputs/dataset3/qc_run.log line 120 thionin_vs_R2star_pearson_152017 = 0.279077716735654 -> 0.279 |
| docx | 6.5 Qualitative [DRAFT] / para 2 | 25% | match | V | eval_table.csv line 82: Ahead (R2*->thionin, 1 ch) \| 2 held-out donors (leave-one-donor-out) \| fold A+B \| whole, mean of 2 donors (see = 0.250510 |
| docx | 6.5 Qualitative [DRAFT] / para 2 | 50% | match | K | eval_table.csv line 17: NextBrain (MRI->H&E) \| donor EX9-19 \| fold 5 \| whole \| Pix2Pix \| best \| seed 1234 \| ep 17 [SSIM] = 0.495306 |
| docx | 6.5 Qualitative [DRAFT] / para 2 | 75% | match (other file) | O | other file DATASET3_SHEET.md: DATASET3_SHEET.md = 75 |
| docx | 6.5 Qualitative [DRAFT] / para 2 | 19 | match | V | average_row_protocol_basis.md line 33: ## 3. All-excluding-flagged basis (fold 4: 956; fold 5 excluding block EX9-19/48: 1,043 sl = 19 |
| docx | 6.5 Qualitative [DRAFT] / para 2 | 37 | match (other file) | O | other file SPLIT_DATASET2.md: SPLIT_DATASET2.md = 37 |
| docx | 6.5 Qualitative [DRAFT] / para 2 | 807 | match (other file) | O | other file outputs/nextbrain_fold1_he/history.csv: outputs/nextbrain_fold1_he/history.csv = 807.0 |
| docx | 7 Discussion [PLANNED; hypot / para 4 | 1,000 | match | R | eval_table.csv line 55 [epoch] = 1000 -> half-up 1000 |
| docx | 7 Discussion [PLANNED; hypot / para 6 | 50 | match (other file) | O | other file PROTOCOL_DATASET2.md: PROTOCOL_DATASET2.md = 50 |
| docx | 8 Limitations [DRAFT] / para 4 | 0.52 | CLAIM-LEVEL MISMATCH | H | see section 6: 0.52 is a re-rounding of the 3-dp value 0.515 (train slice 620); two slices are <= 0.52 (val 2 = 0.491, train 620 = 0.515) |
| docx | 8 Limitations [DRAFT] / para 6 | 850 | match (other file) | O | other file PROTOCOL_DATASET3.md: PROTOCOL_DATASET3.md = 850 |
| docx | 9 Reproducibility and Integr / para 2 | 102 | match (other file) | O | other file outputs/dataset3/dice_coronal_122017.csv: outputs/dataset3/dice_coronal_122017.csv = 102 |
| docx | Appendix A: Deviations Log [ / para 4 | 26 | match (derived) | O | derived % (eval_table.csv): DERIVED P2P(line 29)-lut(line 47) [L1] ds003590 (T2w->Nissl RGB) fold - final seed 20261111 pct of baseline = 25.88503190616146371170598671 |
| docx | Appendix A: Deviations Log [ / para 4 | 100 | match | K | eval_table.csv line 23: NextBrain (MRI->H&E) \| donor EX9-19 \| fold 5 \| whole \| Pix2Pix \| final \| seed 1234 \| ep 100 [epoch] = 100 |
| docx | Appendix A: Deviations Log [ / para 12 | 28 | match | V | average_row_protocol_basis.md line 9: Basis: each fold follows its governing document (folds 1-3 whole; fold 4 excluding the 38 = 28 |
| docx | Appendix A: Deviations Log [ / para 12 | 16 | match | V | eval_table.csv line 68: Ahead (R2*->thionin, 1 ch) \| donor 122017 (trained on 152017) \| fold B \| whole \| Pix2Pix \| final \| seed 202611 = 15.707922 |
| md | line 13 (Data) | 19 | match | V | average_row_protocol_basis.md line 17: \| 5 \| EX9-19 \| whole \| 1077 \| 48 \| 0.1541 / 0.4953 / 13.24 \| 0.2084 / 0.4584 / 12.33 \| 0.2 = 19 |
| md | line 14 (Data) | 538 | match (other file) | O | other file DATASET2_SHEET.md: DATASET2_SHEET.md = 538 |
| md | line 14 (Data) | 628 | match (other file) | O | other file DATASET2_SHEET.md: DATASET2_SHEET.md = 628 |
| md | line 15 (Data) | 12 | match | V | eval_table.csv line 81: Ahead (R2*->thionin, 1 ch) \| 2 held-out donors (leave-one-donor-out) \| fold A+B \| whole, mean of 2 donors (see = 12.430937 |
| md | line 15 (Data) | 15 | match | V | eval_table.csv line 71: Ahead (R2*->thionin, 1 ch) \| donor 122017 (trained on 152017) \| fold B \| whole \| Pix2Pix \| best \| seed 2026111 = 14.706515 |
| md | line 15 (Data) | 378 | match (other file) | O | other file PROTOCOL_DATASET2.md: PROTOCOL_DATASET2.md = 378 |
| md | line 19 (Preprocessing) | 256 | match (other file) | O | other file DATASET2_SHEET.md: DATASET2_SHEET.md = 256 |
| md | line 19 (Preprocessing) | 256 | match (other file) | O | other file configs/nextbrain_fold1_he.json: configs/nextbrain_fold1_he.json = 256 |
| md | line 21 (Preprocessing) | 19 | match | V | average_row_protocol_basis.md line 17: \| 5 \| EX9-19 \| whole \| 1077 \| 48 \| 0.1541 / 0.4953 / 13.24 \| 0.2084 / 0.4584 / 12.33 \| 0.2 = 19 |
| md | line 21 (Preprocessing) | 72 | match (other file) | O | other file outputs/nextbrain_analysis_addendum2.md: outputs/nextbrain_analysis_addendum2.md = 72 |
| md | line 21 (Preprocessing) | 3578 | match (other file) | O | other file outputs/nextbrain_fold1_he/train.log: outputs/nextbrain_fold1_he/train.log = 3578 |
| md | line 21 (Preprocessing) | 404 | match (other file) | O | other file DATASET2_SHEET.md: DATASET2_SHEET.md = 404 |
| md | line 21 (Preprocessing) | 3626 | match (other file) | O | other file outputs/nextbrain_fold2_he/train.log: outputs/nextbrain_fold2_he/train.log = 3626 |
| md | line 21 (Preprocessing) | 436 | match (other file) | O | other file outputs/nextbrain_fold2_he/train.log: outputs/nextbrain_fold2_he/train.log = 436 |
| md | line 21 (Preprocessing) | 3588 | match (other file) | O | other file outputs/nextbrain_fold3_he/train.log: outputs/nextbrain_fold3_he/train.log = 3588 |
| md | line 21 (Preprocessing) | 367 | match (other file) | O | other file outputs/nextbrain_fold3_he/train.log: outputs/nextbrain_fold3_he/train.log = 367 |
| md | line 21 (Preprocessing) | 3603 | match (other file) | O | other file outputs/nextbrain_fold4_he/train.log: outputs/nextbrain_fold4_he/train.log = 3603 |
| md | line 21 (Preprocessing) | 441 | match (other file) | O | other file outputs/nextbrain_fold4_he/train.log: outputs/nextbrain_fold4_he/train.log = 441 |
| md | line 21 (Preprocessing) | 3573 | match (other file) | O | other file outputs/nextbrain_fold5_he/train.log: outputs/nextbrain_fold5_he/train.log = 3573 |
| md | line 21 (Preprocessing) | 384 | match | V | eval_table.csv line 64: Ahead (R2*->thionin, 1 ch) \| donor 122017 (trained on 152017) \| fold B \| whole \| Lookup (gray-level LUT) \| n/a = 384 |
| md | line 22 (Preprocessing) | 255 | match (other file) | O | other file PROTOCOL_DATASET2.md: PROTOCOL_DATASET2.md = 255 |
| md | line 22 (Preprocessing) | 0.7003 | match (other file) | O | other file PROTOCOL_DATASET2.md: PROTOCOL_DATASET2.md = 0.7003 |
| md | line 22 (Preprocessing) | 99 | match (other file) | O | other file PROTOCOL_DATASET2.md: PROTOCOL_DATASET2.md = 99 |
| md | line 22 (Preprocessing) | 201 | match (other file) | O | other file PROTOCOL_DATASET2.md: PROTOCOL_DATASET2.md = 201 |
| md | line 22 (Preprocessing) | 47 | match | V | eval_table.csv line 20: NextBrain (MRI->H&E) \| donor EX9-19 \| fold 5 \| excl_flagged \| Pix2Pix \| best \| seed 1234 \| ep 17 [n_blocks] = 47 |
| md | line 22 (Preprocessing) | 92 | match | V | eval_table.csv line 29: ds003590 (T2w->Nissl RGB) \| held-out blocks of the single donor (within-donor) \| fold - \| pooled (both test bl = 92 |
| md | line 23 (Preprocessing) | 99 | match (other file) | O | other file PROTOCOL_DATASET2.md: PROTOCOL_DATASET2.md = 99 |
| md | line 23 (Preprocessing) | 35.04 | match (other file) | O | other file splits/dataset3_split.json: splits/dataset3_split.json = 35.04129409790039 |
| md | line 23 (Preprocessing) | 12 | match | V | eval_table.csv line 11: NextBrain (MRI->H&E) \| donor P85-18 \| fold 4 \| whole \| Pix2Pix \| best \| seed 1234 \| ep 4 [PSNR_dB] = 12.438910 |
| md | line 23 (Preprocessing) | 0.0411 | match (other file) | H | splits/dataset3_split.json pre_amendment_diagnostic median positive R2* 15-2017 = 0.04114 -> 0.0411 |
| md | line 23 (Preprocessing) | 15 | match | V | eval_table.csv line 6: NextBrain (MRI->H&E) \| donor P41-16 \| fold 2 \| whole \| Lookup (gray-level LUT) \| n/a (fit on training donors) = 15.226530 |
| md | line 23 (Preprocessing) | 852 | match (derived) | O | splits/dataset3_split.json pre_amendment_diagnostic: 35.0413 / 0.04114 = 851.757 -> half-up 852 |
| md | line 23 (Preprocessing) | 99 | match (other file) | O | other file PROTOCOL_DATASET2.md: PROTOCOL_DATASET2.md = 99 |
| md | line 23 (Preprocessing) | 78.98 | match (other file) | O | other file qc/dataset3_val_baselines_foldA.json: qc/dataset3_val_baselines_foldA.json = 78.98301029205305 |
| md | line 23 (Preprocessing) | 102.71 | match (other file) | O | other file qc/dataset3_val_baselines_foldB.json: qc/dataset3_val_baselines_foldB.json = 102.70913116455074 |
| md | line 27 (Pix2Pix configuration) | 32 | match (other file) | O | other file configs/dataset3_pix2pix_1ch.json: configs/dataset3_pix2pix_1ch.json = 32 |
| md | line 27 (Pix2Pix configuration) | 32 | match (other file) | O | other file configs/dataset3_pix2pix_1ch.json: configs/dataset3_pix2pix_1ch.json = 32 |
| md | line 27 (Pix2Pix configuration) | 100 | match | V | eval_table.csv line 23: NextBrain (MRI->H&E) \| donor EX9-19 \| fold 5 \| whole \| Pix2Pix \| final \| seed 1234 \| ep 100 [epoch] = 100 |
| md | line 27 (Pix2Pix configuration) | 0.0002 | match (other file) | O | other file PROTOCOL_DATASET2.md: PROTOCOL_DATASET2.md = 0.0002 |
| md | line 27 (Pix2Pix configuration) | 0.999 | match (other file) | O | other file PROTOCOL_DATASET3D.md: PROTOCOL_DATASET3D.md = 0.999 |
| md | line 27 (Pix2Pix configuration) | 50 | match (other file) | O | other file PROTOCOL_DATASET2.md: PROTOCOL_DATASET2.md = 50 |
| md | line 27 (Pix2Pix configuration) | 50 | match (other file) | O | other file PROTOCOL_DATASET2.md: PROTOCOL_DATASET2.md = 50 |
| md | line 27 (Pix2Pix configuration) | 100 | match | R | eval_table.csv line 23 [epoch] = 100 -> half-up 100 |
| md | line 27 (Pix2Pix configuration) | 1234 | match | V | eval_table.csv line 2: NextBrain (MRI->H&E) \| donor P57-16 \| fold 1 \| whole \| Pix2Pix \| best \| seed 1234 \| ep 53 [seed] = 1234 |
| md | line 27 (Pix2Pix configuration) | 20261111 | match | R | eval_table.csv line 29 [seed] = 20261111 -> half-up 20261111 |
| md | line 27 (Pix2Pix configuration) | 20261113 | match | R | eval_table.csv line 41 [seed] = 20261113 -> half-up 20261113 |
| md | line 27 (Pix2Pix configuration) | 20261115 | match | R | eval_table.csv line 58 [seed] = 20261115 -> half-up 20261115 |
| md | line 27 (Pix2Pix configuration) | 20261117 | match | R | eval_table.csv line 60 [seed] = 20261117 -> half-up 20261117 |
| md | line 31 (Baselines) | 256 | match (other file) | O | other file DATASET2_SHEET.md: DATASET2_SHEET.md = 256 |
| md | line 36 (Splits (donor-level where dono) | 37 | match (other file) | O | other file SPLIT_DATASET2.md: SPLIT_DATASET2.md = 37 |
| md | line 36 (Splits (donor-level where dono) | 20261111 | match | R | eval_table.csv line 29 [seed] = 20261111 -> half-up 20261111 |
| md | line 36 (Splits (donor-level where dono) | 96 | match (other file) | O | other file qc/dataset2_test_scores/seed20261111_best.json: qc/dataset2_test_scores/seed20261111_best.json = 96 |
| md | line 36 (Splits (donor-level where dono) | 152 | match (other file) | O | other file qc/dataset2_test_scores/seed20261111_best.json: qc/dataset2_test_scores/seed20261111_best.json = 152 |
| md | line 36 (Splits (donor-level where dono) | 378 | match (other file) | O | other file qc/dataset2_test_scores/seed20261111_best.json: qc/dataset2_test_scores/seed20261111_best.json = 378 |
| md | line 36 (Splits (donor-level where dono) | 434 | match (other file) | O | other file qc/dataset2_test_scores/seed20261111_best.json: qc/dataset2_test_scores/seed20261111_best.json = 434 |
| md | line 37 (Splits (donor-level where dono) | 12 | match | K | eval_table.csv line 81: Ahead (R2*->thionin, 1 ch) \| 2 held-out donors (leave-one-donor-out) \| fold A+B \| whole, mean of 2 donors (see = 12.430937 |
| md | line 37 (Splits (donor-level where dono) | 196 | match (other file) | O | other file PROTOCOL_DATASET3.md: PROTOCOL_DATASET3.md = 196 |
| md | line 37 (Splits (donor-level where dono) | 48 | match | V | eval_table.csv line 17: NextBrain (MRI->H&E) \| donor EX9-19 \| fold 5 \| whole \| Pix2Pix \| best \| seed 1234 \| ep 17 [n_blocks] = 48 |
| md | line 37 (Splits (donor-level where dono) | 15 | match | K | eval_table.csv line 71: Ahead (R2*->thionin, 1 ch) \| donor 122017 (trained on 152017) \| fold B \| whole \| Pix2Pix \| best \| seed 2026111 = 14.706515 |
| md | line 37 (Splits (donor-level where dono) | 359 | match | R | eval_table.csv line 56 [n_slices] = 359 -> half-up 359 |
| md | line 37 (Splits (donor-level where dono) | 15 | match | K | eval_table.csv line 71: Ahead (R2*->thionin, 1 ch) \| donor 122017 (trained on 152017) \| fold B \| whole \| Pix2Pix \| best \| seed 2026111 = 14.706515 |
| md | line 37 (Splits (donor-level where dono) | 176 | match | V | eval_table.csv line 69: Ahead (R2*->thionin, 1 ch) \| donor 122017 (trained on 152017) \| fold B \| whole \| Pix2Pix \| best \| seed 2026111 = 176 |
| md | line 37 (Splits (donor-level where dono) | 43 | match (other file) | O | other file BASIS_NOTE.md: BASIS_NOTE.md = 43 |
| md | line 37 (Splits (donor-level where dono) | 12 | match | V | eval_table.csv line 81: Ahead (R2*->thionin, 1 ch) \| 2 held-out donors (leave-one-donor-out) \| fold A+B \| whole, mean of 2 donors (see = 12.430937 |
| md | line 37 (Splits (donor-level where dono) | 384 | match | V | eval_table.csv line 64: Ahead (R2*->thionin, 1 ch) \| donor 122017 (trained on 152017) \| fold B \| whole \| Lookup (gray-level LUT) \| n/a = 384 |
| md | line 37 (Splits (donor-level where dono) | 35 | match (other file) | O | other file PROTOCOL_DATASET3.md: PROTOCOL_DATASET3.md = 35 |
| md | line 37 (Splits (donor-level where dono) | 20261114 | match (other file) | O | other file PROTOCOL_DATASET3.md: PROTOCOL_DATASET3.md = 20261114 |
| md | line 38 (Splits (donor-level where dono) | 93 | match (other file) | O | other file outlier_report.md: outlier_report.md = 93 |
| md | line 38 (Splits (donor-level where dono) | 26 | match (derived) | O | derived % (eval_table.csv): DERIVED P2P(line 29)-lut(line 47) [L1] ds003590 (T2w->Nissl RGB) fold - final seed 20261111 pct of baseline = 25.88503190616146371170598671 |
| md | line 41 (Metrics and aggregation) | 10 | match | V | eval_table.csv line 4: NextBrain (MRI->H&E) \| donor P57-16 \| fold 1 \| whole \| Mean image \| n/a (fit on training donors) \| seed \| ep = 10.059660 |
| md | line 41 (Metrics and aggregation) | 100 | match | K | eval_table.csv line 23: NextBrain (MRI->H&E) \| donor EX9-19 \| fold 5 \| whole \| Pix2Pix \| final \| seed 1234 \| ep 100 [epoch] = 100 |
| md | line 47 (NextBrain: five held-out donor) | 38 | match | V | average_row_protocol_basis.md line 9: Basis: each fold follows its governing document (folds 1-3 whole; fold 4 excluding the 38 = 38 |
| md | line 49 (NextBrain: five held-out donor) | 95% | match | K | average_row_protocol_basis.md line 11: \| fold \| donor \| population \| n slices \| n blocks \| Pix2Pix (L1 / SSIM / PSNR) \| Lookup (L = 95 |
| md | line 51 (NextBrain: five held-out donor) | 1018 | match | V | eval_table.csv line 2: NextBrain (MRI->H&E) \| donor P57-16 \| fold 1 \| whole \| Pix2Pix \| best \| seed 1234 \| ep 53 [n_slices] = 1018 |
| md | line 51 (NextBrain: five held-out donor) | 53 | match | V | eval_table.csv line 2: NextBrain (MRI->H&E) \| donor P57-16 \| fold 1 \| whole \| Pix2Pix \| best \| seed 1234 \| ep 53 [epoch] = 53 |
| md | line 51 (NextBrain: five held-out donor) | 0.1493 | match | R | eval_table.csv line 2 [L1] = 0.149281 -> half-up 0.1493 |
| md | line 51 (NextBrain: five held-out donor) | 0.4102 | match | R | eval_table.csv line 2 [SSIM] = 0.410243 -> half-up 0.4102 |
| md | line 51 (NextBrain: five held-out donor) | 12.96 | match | R | eval_table.csv line 2 [PSNR_dB] = 12.960214 -> half-up 12.96 |
| md | line 51 (NextBrain: five held-out donor) | 0.1501 | match | R | eval_table.csv line 3 [L1] = 0.150117 -> half-up 0.1501 |
| md | line 51 (NextBrain: five held-out donor) | 0.4489 | match | R | eval_table.csv line 3 [SSIM] = 0.448934 -> half-up 0.4489 |
| md | line 51 (NextBrain: five held-out donor) | 13.60 | match | R | eval_table.csv line 3 [PSNR_dB] = 13.598401 -> half-up 13.60 |
| md | line 51 (NextBrain: five held-out donor) | 0.2619 | match | R | eval_table.csv line 4 [L1] = 0.261884 -> half-up 0.2619 |
| md | line 51 (NextBrain: five held-out donor) | 0.2370 | match | R | eval_table.csv line 4 [SSIM] = 0.236980 -> half-up 0.2370 |
| md | line 51 (NextBrain: five held-out donor) | 10.06 | match | R | eval_table.csv line 4 [PSNR_dB] = 10.059660 -> half-up 10.06 |
| md | line 51 (NextBrain: five held-out donor) | -0.0008 | match | H | basis.json /protocol/per_fold/1/paired_L1_diff = -0.0008361 -> half-up -0.0008 |
| md | line 51 (NextBrain: five held-out donor) | -0.0069 | match | R | basis md line 13 has -0.0069: True |
| md | line 51 (NextBrain: five held-out donor) | +0.0050 | match | R | basis md line 13 has 0.0050: True |
| md | line 52 (NextBrain: five held-out donor) | 938 | match | V | eval_table.csv line 5: NextBrain (MRI->H&E) \| donor P41-16 \| fold 2 \| whole \| Pix2Pix \| best \| seed 1234 \| ep 3 [n_slices] = 938 |
| md | line 52 (NextBrain: five held-out donor) | 0.1239 | match | R | eval_table.csv line 5 [L1] = 0.123945 -> half-up 0.1239 |
| md | line 52 (NextBrain: five held-out donor) | 0.4935 | match | R | eval_table.csv line 5 [SSIM] = 0.493528 -> half-up 0.4935 |
| md | line 52 (NextBrain: five held-out donor) | 14.12 | match | R | eval_table.csv line 5 [PSNR_dB] = 14.123243 -> half-up 14.12 |
| md | line 52 (NextBrain: five held-out donor) | 0.1352 | match | R | eval_table.csv line 6 [L1] = 0.135151 -> half-up 0.1352 |
| md | line 52 (NextBrain: five held-out donor) | 0.5218 | match | R | eval_table.csv line 6 [SSIM] = 0.521755 -> half-up 0.5218 |
| md | line 52 (NextBrain: five held-out donor) | 15.23 | match | R | eval_table.csv line 6 [PSNR_dB] = 15.226530 -> half-up 15.23 |
| md | line 52 (NextBrain: five held-out donor) | 0.3007 | match | R | eval_table.csv line 7 [L1] = 0.300735 -> half-up 0.3007 |
| md | line 52 (NextBrain: five held-out donor) | 0.2836 | match | R | eval_table.csv line 7 [SSIM] = 0.283563 -> half-up 0.2836 |
| md | line 52 (NextBrain: five held-out donor) | 9.17 | match | R | eval_table.csv line 7 [PSNR_dB] = 9.173860 -> half-up 9.17 |
| md | line 52 (NextBrain: five held-out donor) | -0.0112 | match | H | basis.json /protocol/per_fold/2/paired_L1_diff = -0.0112058 -> half-up -0.0112 |
| md | line 52 (NextBrain: five held-out donor) | -0.0178 | match | R | basis md line 14 has -0.0178: True |
| md | line 52 (NextBrain: five held-out donor) | -0.0048 | match | R | basis md line 14 has -0.0048: True |
| md | line 53 (NextBrain: five held-out donor) | 1045 | match | V | eval_table.csv line 8: NextBrain (MRI->H&E) \| donor P58-16 \| fold 3 \| whole \| Pix2Pix \| best \| seed 1234 \| ep 3 [n_slices] = 1045 |
| md | line 53 (NextBrain: five held-out donor) | 0.1380 | match | R | eval_table.csv line 8 [L1] = 0.138047 -> half-up 0.1380 |
| md | line 53 (NextBrain: five held-out donor) | 0.4766 | match | R | eval_table.csv line 8 [SSIM] = 0.476624 -> half-up 0.4766 |
| md | line 53 (NextBrain: five held-out donor) | 13.64 | match | R | eval_table.csv line 8 [PSNR_dB] = 13.639421 -> half-up 13.64 |
| md | line 53 (NextBrain: five held-out donor) | 0.1237 | match | R | eval_table.csv line 9 [L1] = 0.123652 -> half-up 0.1237 |
| md | line 53 (NextBrain: five held-out donor) | 0.5195 | match | R | eval_table.csv line 9 [SSIM] = 0.519536 -> half-up 0.5195 |
| md | line 53 (NextBrain: five held-out donor) | 14.81 | match | R | eval_table.csv line 9 [PSNR_dB] = 14.809763 -> half-up 14.81 |
| md | line 53 (NextBrain: five held-out donor) | 0.2475 | match | R | eval_table.csv line 10 [L1] = 0.247499 -> half-up 0.2475 |
| md | line 53 (NextBrain: five held-out donor) | 0.2951 | match | R | eval_table.csv line 10 [SSIM] = 0.295097 -> half-up 0.2951 |
| md | line 53 (NextBrain: five held-out donor) | 10.35 | match | R | eval_table.csv line 10 [PSNR_dB] = 10.354831 -> half-up 10.35 |
| md | line 53 (NextBrain: five held-out donor) | +0.0144 | match | H | basis.json /protocol/per_fold/3/paired_L1_diff = 0.01439513 -> half-up +0.0144 |
| md | line 53 (NextBrain: five held-out donor) | +0.0085 | match | R | basis md line 15 has 0.0085: True |
| md | line 53 (NextBrain: five held-out donor) | +0.0197 | match | R | basis md line 15 has 0.0197: True |
| md | line 54 (NextBrain: five held-out donor) | 956 | match | V | eval_table.csv line 14: NextBrain (MRI->H&E) \| donor P85-18 \| fold 4 \| excl_flagged \| Pix2Pix \| best \| seed 1234 \| ep 4 [n_slices] = 956 |
| md | line 54 (NextBrain: five held-out donor) | 0.1487 | match | R | eval_table.csv line 14 [L1] = 0.148730 -> half-up 0.1487 |
| md | line 54 (NextBrain: five held-out donor) | 0.4249 | match | R | eval_table.csv line 14 [SSIM] = 0.424922 -> half-up 0.4249 |
| md | line 54 (NextBrain: five held-out donor) | 12.68 | match | R | eval_table.csv line 14 [PSNR_dB] = 12.682338 -> half-up 12.68 |
| md | line 54 (NextBrain: five held-out donor) | 0.1560 | match | R | eval_table.csv line 15 [L1] = 0.156017 -> half-up 0.1560 |
| md | line 54 (NextBrain: five held-out donor) | 0.4432 | match | R | eval_table.csv line 15 [SSIM] = 0.443196 -> half-up 0.4432 |
| md | line 54 (NextBrain: five held-out donor) | 13.03 | match | R | eval_table.csv line 15 [PSNR_dB] = 13.034009 -> half-up 13.03 |
| md | line 54 (NextBrain: five held-out donor) | 0.2632 | match | R | eval_table.csv line 16 [L1] = 0.263200 -> half-up 0.2632 |
| md | line 54 (NextBrain: five held-out donor) | 0.2594 | match | R | eval_table.csv line 16 [SSIM] = 0.259397 -> half-up 0.2594 |
| md | line 54 (NextBrain: five held-out donor) | 10.01 | match | R | eval_table.csv line 16 [PSNR_dB] = 10.013836 -> half-up 10.01 |
| md | line 54 (NextBrain: five held-out donor) | -0.0073 | match | H | basis.json /protocol/per_fold/4/paired_L1_diff = -0.0072871 -> half-up -0.0073 |
| md | line 54 (NextBrain: five held-out donor) | -0.0143 | match | R | basis md line 16 has -0.0143: True |
| md | line 54 (NextBrain: five held-out donor) | +0.0005 | match | R | basis md line 16 has 0.0005: True |
| md | line 55 (NextBrain: five held-out donor) | 19 | match | V | average_row_protocol_basis.md line 17: \| 5 \| EX9-19 \| whole \| 1077 \| 48 \| 0.1541 / 0.4953 / 13.24 \| 0.2084 / 0.4584 / 12.33 \| 0.2 = 19 |
| md | line 55 (NextBrain: five held-out donor) | 1077 | match | V | eval_table.csv line 17: NextBrain (MRI->H&E) \| donor EX9-19 \| fold 5 \| whole \| Pix2Pix \| best \| seed 1234 \| ep 17 [n_slices] = 1077 |
| md | line 55 (NextBrain: five held-out donor) | 17 | match | V | eval_table.csv line 17: NextBrain (MRI->H&E) \| donor EX9-19 \| fold 5 \| whole \| Pix2Pix \| best \| seed 1234 \| ep 17 [epoch] = 17 |
| md | line 55 (NextBrain: five held-out donor) | 0.1541 | match | R | eval_table.csv line 17 [L1] = 0.154056 -> half-up 0.1541 |
| md | line 55 (NextBrain: five held-out donor) | 0.4953 | match | R | eval_table.csv line 17 [SSIM] = 0.495306 -> half-up 0.4953 |
| md | line 55 (NextBrain: five held-out donor) | 13.24 | match | R | eval_table.csv line 17 [PSNR_dB] = 13.244029 -> half-up 13.24 |
| md | line 55 (NextBrain: five held-out donor) | 0.2084 | match | R | eval_table.csv line 18 [L1] = 0.208364 -> half-up 0.2084 |
| md | line 55 (NextBrain: five held-out donor) | 0.4584 | match | R | eval_table.csv line 18 [SSIM] = 0.458397 -> half-up 0.4584 |
| md | line 55 (NextBrain: five held-out donor) | 12.33 | match | R | eval_table.csv line 18 [PSNR_dB] = 12.328666 -> half-up 12.33 |
| md | line 55 (NextBrain: five held-out donor) | 0.2930 | match | R | eval_table.csv line 19 [L1] = 0.292990 -> half-up 0.2930 |
| md | line 55 (NextBrain: five held-out donor) | 0.3252 | match | R | eval_table.csv line 19 [SSIM] = 0.325202 -> half-up 0.3252 |
| md | line 55 (NextBrain: five held-out donor) | 9.66 | match | R | eval_table.csv line 19 [PSNR_dB] = 9.655477 -> half-up 9.66 |
| md | line 55 (NextBrain: five held-out donor) | -0.0543 | match | H | basis.json /protocol/per_fold/5/paired_L1_diff = -0.0543072 -> half-up -0.0543 |
| md | line 55 (NextBrain: five held-out donor) | -0.0615 | match | R | basis md line 17 has -0.0615: True |
| md | line 55 (NextBrain: five held-out donor) | -0.0452 | match | R | basis md line 17 has -0.0452: True |
| md | line 56 (NextBrain: five held-out donor) | 5034 | match | V | eval_table.csv line 72: NextBrain (MRI->H&E) \| 5 held-out donors \| fold 1-5 \| protocol basis (fold 4 excl. flagged; others whole) \| Pi = 5034 |
| md | line 56 (NextBrain: five held-out donor) | 0.1428 | match | R | eval_table.csv line 72 [L1] = 0.142812 -> half-up 0.1428 |
| md | line 56 (NextBrain: five held-out donor) | 0.4601 | match | R | eval_table.csv line 72 [SSIM] = 0.460125 -> half-up 0.4601 |
| md | line 56 (NextBrain: five held-out donor) | 13.33 | match | R | eval_table.csv line 72 [PSNR_dB] = 13.329849 -> half-up 13.33 |
| md | line 56 (NextBrain: five held-out donor) | 0.1547 | match | R | eval_table.csv line 73 [L1] = 0.154660 -> half-up 0.1547 |
| md | line 56 (NextBrain: five held-out donor) | 0.4784 | match | R | eval_table.csv line 73 [SSIM] = 0.478363 -> half-up 0.4784 |
| md | line 56 (NextBrain: five held-out donor) | 13.80 | match | R | eval_table.csv line 73 [PSNR_dB] = 13.799474 -> half-up 13.80 |
| md | line 56 (NextBrain: five held-out donor) | 0.2733 | match | R | eval_table.csv line 74 [L1] = 0.273262 -> half-up 0.2733 |
| md | line 56 (NextBrain: five held-out donor) | 0.2800 | match | R | eval_table.csv line 74 [SSIM] = 0.280048 -> half-up 0.2800 |
| md | line 56 (NextBrain: five held-out donor) | 9.85 | match | R | eval_table.csv line 74 [PSNR_dB] = 9.851533 -> half-up 9.85 |
| md | line 56 (NextBrain: five held-out donor) | -0.0118 | match | H | basis.json /protocol/paired_L1_mean_of_donor_means = -0.0118482 -> half-up -0.0118 |
| md | line 56 (NextBrain: five held-out donor) | -0.0347 | match | R | basis md line 18 has -0.0347: True |
| md | line 56 (NextBrain: five held-out donor) | +0.0055 | match | R | basis md line 18 has 0.0055: True |
| md | line 58 (NextBrain: five held-out donor) | -0.0118 | match | R | basis md line 18 has -0.0118: True |
| md | line 58 (NextBrain: five held-out donor) | 95% | match | V | average_row_protocol_basis.md line 11: \| fold \| donor \| population \| n slices \| n blocks \| Pix2Pix (L1 / SSIM / PSNR) \| Lookup (L = 95 |
| md | line 58 (NextBrain: five held-out donor) | 10,000 | match | V | average_row_protocol_basis.md line 48: Method as `paired_diff.md`: mean of donor means, 95% CI from the two-stage bootstrap (dono = 10000 |
| md | line 58 (NextBrain: five held-out donor) | 12345 | match | V | average_row_protocol_basis.md line 48: Method as `paired_diff.md`: mean of donor means, 95% CI from the two-stage bootstrap (dono = 12345 |
| md | line 58 (NextBrain: five held-out donor) | -0.0347 | match | R | basis md line 18 has -0.0347: True |
| md | line 58 (NextBrain: five held-out donor) | +0.0055 | match | R | basis md line 18 has 0.0055: True |
| md | line 58 (NextBrain: five held-out donor) | 0.4784 | match | R | eval_table.csv line 73 [SSIM] = 0.478363 -> half-up 0.4784 |
| md | line 58 (NextBrain: five held-out donor) | 0.4601 | match | R | eval_table.csv line 72 [SSIM] = 0.460125 -> half-up 0.4601 |
| md | line 58 (NextBrain: five held-out donor) | 13.80 | match | R | eval_table.csv line 73 [PSNR_dB] = 13.799474 -> half-up 13.80 |
| md | line 58 (NextBrain: five held-out donor) | 13.33 | match | R | eval_table.csv line 72 [PSNR_dB] = 13.329849 -> half-up 13.33 |
| md | line 58 (NextBrain: five held-out donor) | -0.0543 | match | H | basis.json /protocol/per_fold/5/paired_L1_diff = -0.0543072 -> half-up -0.0543 |
| md | line 58 (NextBrain: five held-out donor) | 95% | match | K | average_row_protocol_basis.md line 11: \| fold \| donor \| population \| n slices \| n blocks \| Pix2Pix (L1 / SSIM / PSNR) \| Lookup (L = 95 |
| md | line 58 (NextBrain: five held-out donor) | -0.0615 | match | R | basis md line 17 has -0.0615: True |
| md | line 58 (NextBrain: five held-out donor) | -0.0452 | match | R | basis md line 17 has -0.0452: True |
| md | line 58 (NextBrain: five held-out donor) | 94.1% | match (other file) | O | other file outputs/dataset3/dice_coronal_122017.csv: outputs/dataset3/dice_coronal_122017.csv = 0.9406 |
| md | line 58 (NextBrain: five held-out donor) | 1077 | match | R | eval_table.csv line 17 [n_slices] = 1077 -> half-up 1077 |
| md | line 58 (NextBrain: five held-out donor) | 48 | match | R | eval_table.csv line 17 [n_blocks] = 48 -> half-up 48 |
| md | line 58 (NextBrain: five held-out donor) | 0.1449 | match | R | eval_table.csv line 75 [L1] = 0.144917 -> half-up 0.1449 |
| md | line 58 (NextBrain: five held-out donor) | 0.1575 | match | R | eval_table.csv line 76 [L1] = 0.157486 -> half-up 0.1575 |
| md | line 62 (Epoch analysis) | 100 | match | V | eval_table.csv line 23: NextBrain (MRI->H&E) \| donor EX9-19 \| fold 5 \| whole \| Pix2Pix \| final \| seed 1234 \| ep 100 [epoch] = 100 |
| md | line 64 (Epoch analysis) | 53 | match | V | eval_table.csv line 2: NextBrain (MRI->H&E) \| donor P57-16 \| fold 1 \| whole \| Pix2Pix \| best \| seed 1234 \| ep 53 [epoch] = 53 |
| md | line 64 (Epoch analysis) | 0.1283 | match | R | epoch_table.csv line 2 [val_L1_at_best] = 0.128340 -> half-up 0.1283 |
| md | line 64 (Epoch analysis) | 0.1520 | match | R | epoch_table.csv line 2 [val_L1_at_epoch100] = 0.151960 -> half-up 0.1520 |
| md | line 65 (Epoch analysis) | 0.1441 | match | R | epoch_table.csv line 3 [val_L1_at_best] = 0.144130 -> half-up 0.1441 |
| md | line 65 (Epoch analysis) | 0.1524 | match | R | epoch_table.csv line 3 [val_L1_at_epoch100] = 0.152440 -> half-up 0.1524 |
| md | line 66 (Epoch analysis) | 0.1371 | match | R | epoch_table.csv line 4 [val_L1_at_best] = 0.137050 -> half-up 0.1371 |
| md | line 66 (Epoch analysis) | 0.1464 | match | R | epoch_table.csv line 4 [val_L1_at_epoch100] = 0.146350 -> half-up 0.1464 |
| md | line 67 (Epoch analysis) | 0.1255 | match | R | epoch_table.csv line 5 [val_L1_at_best] = 0.125540 -> half-up 0.1255 |
| md | line 67 (Epoch analysis) | 0.1431 | match | R | eval_table.csv line 20 [L1] = 0.143088 -> half-up 0.1431 |
| md | line 68 (Epoch analysis) | 19 | match | V | average_row_protocol_basis.md line 17: \| 5 \| EX9-19 \| whole \| 1077 \| 48 \| 0.1541 / 0.4953 / 13.24 \| 0.2084 / 0.4584 / 12.33 \| 0.2 = 19 |
| md | line 68 (Epoch analysis) | 17 | match | V | eval_table.csv line 17: NextBrain (MRI->H&E) \| donor EX9-19 \| fold 5 \| whole \| Pix2Pix \| best \| seed 1234 \| ep 17 [epoch] = 17 |
| md | line 68 (Epoch analysis) | 0.1386 | match | R | epoch_table.csv line 6 [val_L1_at_best] = 0.138620 -> half-up 0.1386 |
| md | line 68 (Epoch analysis) | 0.1418 | match | H | results/epoch_table.csv line 6 [val_L1_at_epoch100] = 0.141750 -> half-up 0.1418 (exact tie; v1 found 0.1417 here, now fixed) |
| md | line 70 (Epoch analysis) | 53 | match | V | eval_table.csv line 2: NextBrain (MRI->H&E) \| donor P57-16 \| fold 1 \| whole \| Pix2Pix \| best \| seed 1234 \| ep 53 [epoch] = 53 |
| md | line 70 (Epoch analysis) | 17 | match | V | eval_table.csv line 17: NextBrain (MRI->H&E) \| donor EX9-19 \| fold 5 \| whole \| Pix2Pix \| best \| seed 1234 \| ep 17 [epoch] = 17 |
| md | line 70 (Epoch analysis) | 100 | match | K | eval_table.csv line 23: NextBrain (MRI->H&E) \| donor EX9-19 \| fold 5 \| whole \| Pix2Pix \| final \| seed 1234 \| ep 100 [epoch] = 100 |
| md | line 70 (Epoch analysis) | 0.1541 | match | R | eval_table.csv line 17 [L1] = 0.154056 -> half-up 0.1541 |
| md | line 70 (Epoch analysis) | 0.1673 | match | R | eval_table.csv line 23 [L1] = 0.167287 -> half-up 0.1673 |
| md | line 70 (Epoch analysis) | 0.2084 | match | R | eval_table.csv line 18 [L1] = 0.208364 -> half-up 0.2084 |
| md | line 72 (Epoch analysis) | 100 | match | K | eval_table.csv line 29: ds003590 (T2w->Nissl RGB) \| held-out blocks of the single donor (within-donor) \| fold - \| pooled (both test bl = 100 |
| md | line 72 (Epoch analysis) | 0.0951 | match | R | eval_table.csv line 29 [L1] = 0.095086 -> half-up 0.0951 |
| md | line 72 (Epoch analysis) | 0.0946 | match | R | eval_table.csv line 35 [L1] = 0.094642 -> half-up 0.0946 |
| md | line 72 (Epoch analysis) | 0.0955 | match | R | eval_table.csv line 41 [L1] = 0.095507 -> half-up 0.0955 |
| md | line 72 (Epoch analysis) | 52 | match | K | eval_table.csv line 38: ds003590 (T2w->Nissl RGB) \| held-out blocks of the single donor (within-donor) \| fold - \| pooled (both test bl = 52 |
| md | line 72 (Epoch analysis) | 0.1211 | match | R | eval_table.csv line 32 [L1] = 0.121059 -> half-up 0.1211 |
| md | line 72 (Epoch analysis) | 0.0868 | match | R | eval_table.csv line 38 [L1] = 0.086757 -> half-up 0.0868 |
| md | line 72 (Epoch analysis) | 0.0892 | match | R | eval_table.csv line 44 [L1] = 0.089201 -> half-up 0.0892 |
| md | line 72 (Epoch analysis) | 20261111 | match | R | eval_table.csv line 32 [seed] = 20261111 -> half-up 20261111 |
| md | line 72 (Epoch analysis) | 100 | match | K | eval_table.csv line 29: ds003590 (T2w->Nissl RGB) \| held-out blocks of the single donor (within-donor) \| fold - \| pooled (both test bl = 100 |
| md | line 72 (Epoch analysis) | 1,000 | match | K | eval_table.csv line 55: ds003590 (T2w->Nissl RGB) \| held-out blocks of the single donor (within-donor) \| fold - \| pooled (both test bl = 1000 |
| md | line 72 (Epoch analysis) | 0.0951 | match | R | eval_table.csv line 29 [L1] = 0.095086 -> half-up 0.0951 |
| md | line 72 (Epoch analysis) | 100 | match | V | eval_table.csv line 23: NextBrain (MRI->H&E) \| donor EX9-19 \| fold 5 \| whole \| Pix2Pix \| final \| seed 1234 \| ep 100 [epoch] = 100 |
| md | line 72 (Epoch analysis) | 0.0897 | match | R | eval_table.csv line 53 [L1] = 0.089733 -> half-up 0.0897 |
| md | line 72 (Epoch analysis) | 200 | match | V | eval_table.csv line 53: ds003590 (T2w->Nissl RGB) \| held-out blocks of the single donor (within-donor) \| fold - \| pooled (both test bl = 200 |
| md | line 72 (Epoch analysis) | 0.0966 | match | R | eval_table.csv line 54 [L1] = 0.096646 -> half-up 0.0966 |
| md | line 72 (Epoch analysis) | 500 | match | V | eval_table.csv line 54: ds003590 (T2w->Nissl RGB) \| held-out blocks of the single donor (within-donor) \| fold - \| pooled (both test bl = 500 |
| md | line 72 (Epoch analysis) | 0.0937 | match | K | eval_table.csv line 55: ds003590 (T2w->Nissl RGB) \| held-out blocks of the single donor (within-donor) \| fold - \| pooled (both test bl = 0.093650 |
| md | line 72 (Epoch analysis) | 1000 | match | V | eval_table.csv line 55: ds003590 (T2w->Nissl RGB) \| held-out blocks of the single donor (within-donor) \| fold - \| pooled (both test bl = 1000 |
| md | line 72 (Epoch analysis) | 0.0755 | match | R | eval_table.csv line 47 [L1] = 0.075534 -> half-up 0.0755 |
| md | line 72 (Epoch analysis) | 92 | match | R | eval_table.csv line 53 [n_slices] = 92 -> half-up 92 |
| md | line 72 (Epoch analysis) | 200 | match | V | eval_table.csv line 53: ds003590 (T2w->Nissl RGB) \| held-out blocks of the single donor (within-donor) \| fold - \| pooled (both test bl = 200 |
| md | line 72 (Epoch analysis) | 500 | match | V | eval_table.csv line 54: ds003590 (T2w->Nissl RGB) \| held-out blocks of the single donor (within-donor) \| fold - \| pooled (both test bl = 500 |
| md | line 72 (Epoch analysis) | 1,000 | match | V | eval_table.csv line 55: ds003590 (T2w->Nissl RGB) \| held-out blocks of the single donor (within-donor) \| fold - \| pooled (both test bl = 1000 |
| md | line 74 (Epoch analysis) | 0.2644 | match | R | eval_table.csv line 58 [L1] = 0.264365 -> half-up 0.2644 |
| md | line 74 (Epoch analysis) | 0.2647 | match | R | eval_table.csv line 59 [L1] = 0.264701 -> half-up 0.2647 |
| md | line 74 (Epoch analysis) | 0.2635 | match | R | eval_table.csv line 60 [L1] = 0.263497 -> half-up 0.2635 |
| md | line 74 (Epoch analysis) | 0.1665 | match | R | eval_table.csv line 66 [L1] = 0.166493 -> half-up 0.1665 |
| md | line 74 (Epoch analysis) | 0.1617 | match | R | eval_table.csv line 67 [L1] = 0.161737 -> half-up 0.1617 |
| md | line 74 (Epoch analysis) | 0.1372 | match | R | eval_table.csv line 68 [L1] = 0.137213 -> half-up 0.1372 |
| md | line 74 (Epoch analysis) | 20261115 | match | R | eval_table.csv line 61 [seed] = 20261115 -> half-up 20261115 |
| md | line 74 (Epoch analysis) | 16 | match | K | eval_table.csv line 68: Ahead (R2*->thionin, 1 ch) \| donor 122017 (trained on 152017) \| fold B \| whole \| Pix2Pix \| final \| seed 202611 = 15.707922 |
| md | line 74 (Epoch analysis) | 17 | match | V | eval_table.csv line 17: NextBrain (MRI->H&E) \| donor EX9-19 \| fold 5 \| whole \| Pix2Pix \| best \| seed 1234 \| ep 17 [epoch] = 17 |
| md | line 74 (Epoch analysis) | 36 | match | K | eval_table.csv line 69: Ahead (R2*->thionin, 1 ch) \| donor 122017 (trained on 152017) \| fold B \| whole \| Pix2Pix \| best \| seed 2026111 = 36 |
| md | line 74 (Epoch analysis) | 44 | match | K | eval_table.csv line 70: Ahead (R2*->thionin, 1 ch) \| donor 122017 (trained on 152017) \| fold B \| whole \| Pix2Pix \| best \| seed 2026111 = 44 |
| md | line 74 (Epoch analysis) | 44 | match | K | eval_table.csv line 70: Ahead (R2*->thionin, 1 ch) \| donor 122017 (trained on 152017) \| fold B \| whole \| Pix2Pix \| best \| seed 2026111 = 44 |
| md | line 74 (Epoch analysis) | 0.2555 | match | R | eval_table.csv line 61 [L1] = 0.255521 -> half-up 0.2555 |
| md | line 74 (Epoch analysis) | 0.2976 | match | R | eval_table.csv line 62 [L1] = 0.297604 -> half-up 0.2976 |
| md | line 74 (Epoch analysis) | 0.2683 | match | R | eval_table.csv line 63 [L1] = 0.268257 -> half-up 0.2683 |
| md | line 74 (Epoch analysis) | 0.1595 | match | R | eval_table.csv line 69 [L1] = 0.159450 -> half-up 0.1595 |
| md | line 74 (Epoch analysis) | 0.1572 | match | R | eval_table.csv line 70 [L1] = 0.157185 -> half-up 0.1572 |
| md | line 74 (Epoch analysis) | 0.1534 | match | R | eval_table.csv line 71 [L1] = 0.153366 -> half-up 0.1534 |
| md | line 80 (External datasets) | 0.0951 | match | R | eval_table.csv line 29 [L1] = 0.095086 -> half-up 0.0951 |
| md | line 80 (External datasets) | 0.4277 | match | R | eval_table.csv line 29 [SSIM] = 0.427734 -> half-up 0.4277 |
| md | line 80 (External datasets) | 16.23 | match | R | eval_table.csv line 78 [PSNR_dB] = 16.229264 -> half-up 16.23 |
| md | line 80 (External datasets) | 92 | match | K | eval_table.csv line 29: ds003590 (T2w->Nissl RGB) \| held-out blocks of the single donor (within-donor) \| fold - \| pooled (both test bl = 92 |
| md | line 81 (External datasets) | 0.0755 | match | R | eval_table.csv line 47 [L1] = 0.075534 -> half-up 0.0755 |
| md | line 81 (External datasets) | 0.5665 | match | R | eval_table.csv line 47 [SSIM] = 0.566525 -> half-up 0.5665 |
| md | line 81 (External datasets) | 18.40 | match | R | eval_table.csv line 47 [PSNR_dB] = 18.396250 -> half-up 18.40 |
| md | line 81 (External datasets) | 92 | match | K | eval_table.csv line 47: ds003590 (T2w->Nissl RGB) \| held-out blocks of the single donor (within-donor) \| fold - \| pooled (both test bl = 92 |
| md | line 82 (External datasets) | 0.1637 | match | R | eval_table.csv line 50 [L1] = 0.163724 -> half-up 0.1637 |
| md | line 82 (External datasets) | 0.4032 | match | R | eval_table.csv line 50 [SSIM] = 0.403194 -> half-up 0.4032 |
| md | line 82 (External datasets) | 13.94 | match | R | eval_table.csv line 50 [PSNR_dB] = 13.943643 -> half-up 13.94 |
| md | line 82 (External datasets) | 92 | match | K | eval_table.csv line 50: ds003590 (T2w->Nissl RGB) \| held-out blocks of the single donor (within-donor) \| fold - \| pooled (both test bl = 92 |
| md | line 83 (External datasets) | 152017 | match (other file) | O | other file outputs/dataset3/test_scores/foldA_seed20261115_final.json: outputs/dataset3/test_scores/foldA_seed20261115_final.json = 152017 |
| md | line 83 (External datasets) | 122017 | match (other file) | O | other file outputs/dataset3/test_scores/foldA_seed20261115_final.json: outputs/dataset3/test_scores/foldA_seed20261115_final.json = 122017 |
| md | line 83 (External datasets) | 0.2642 | match (other file) | O | other file paired_diff_tables/long_fold5_final.csv: paired_diff_tables/long_fold5_final.csv = 0.26415878534317017 |
| md | line 83 (External datasets) | 0.1842 | match (other file) | O | other file outputs/dataset3/test_scores/foldA_seed20261115_final.json: outputs/dataset3/test_scores/foldA_seed20261115_final.json = 0.18415728211402893 |
| md | line 83 (External datasets) | 10.79 | match (other file) | O | other file outputs/dataset3/test_scores/foldA_seed20261117_final.json: outputs/dataset3/test_scores/foldA_seed20261117_final.json = 10.786421560216375 |
| md | line 83 (External datasets) | 359 | match | K | eval_table.csv line 58: Ahead (R2*->thionin, 1 ch) \| donor 152017 (trained on 122017) \| fold A \| whole \| Pix2Pix \| final \| seed 202611 = 359 |
| md | line 83 (External datasets) | 339 | match | K | eval_table.csv line 58: Ahead (R2*->thionin, 1 ch) \| donor 152017 (trained on 122017) \| fold A \| whole \| Pix2Pix \| final \| seed 202611 = 339 |
| md | line 83 (External datasets) | 339 | match | K | eval_table.csv line 58: Ahead (R2*->thionin, 1 ch) \| donor 152017 (trained on 122017) \| fold A \| whole \| Pix2Pix \| final \| seed 202611 = 339 |
| md | line 83 (External datasets) | 336 | match | R | eval_table.csv line 60 [n_slices_pix2pix_L1_below_lookup] = 336 -> half-up 336 |
| md | line 84 (External datasets) | 152017 | match (other file) | O | other file outputs/dataset3/autocorr_mask.json: outputs/dataset3/autocorr_mask.json = 152017 |
| md | line 84 (External datasets) | 122017 | match (other file) | O | other file outputs/dataset3/autocorr_mask.json: outputs/dataset3/autocorr_mask.json = 122017 |
| md | line 84 (External datasets) | 0.3375 | match | R | eval_table.csv line 56 [L1] = 0.337503 -> half-up 0.3375 |
| md | line 84 (External datasets) | 0.0872 | match | R | eval_table.csv line 56 [SSIM] = 0.087214 -> half-up 0.0872 |
| md | line 84 (External datasets) | 8.46 | match | R | eval_table.csv line 56 [PSNR_dB] = 8.458156 -> half-up 8.46 |
| md | line 84 (External datasets) | 359 | match | K | eval_table.csv line 56: Ahead (R2*->thionin, 1 ch) \| donor 152017 (trained on 122017) \| fold A \| whole \| Lookup (gray-level LUT) \| n/a = 359 |
| md | line 85 (External datasets) | 152017 | match (other file) | O | other file outputs/dataset3/autocorr_mask.json: outputs/dataset3/autocorr_mask.json = 152017 |
| md | line 85 (External datasets) | 122017 | match (other file) | O | other file outputs/dataset3/autocorr_mask.json: outputs/dataset3/autocorr_mask.json = 122017 |
| md | line 85 (External datasets) | 0.3306 | match | R | eval_table.csv line 57 [L1] = 0.330610 -> half-up 0.3306 |
| md | line 85 (External datasets) | 0.1747 | match | R | eval_table.csv line 57 [SSIM] = 0.174668 -> half-up 0.1747 |
| md | line 85 (External datasets) | 8.57 | match | R | eval_table.csv line 57 [PSNR_dB] = 8.569286 -> half-up 8.57 |
| md | line 85 (External datasets) | 359 | match | K | eval_table.csv line 57: Ahead (R2*->thionin, 1 ch) \| donor 152017 (trained on 122017) \| fold A \| whole \| Mean image \| n/a (fit on trai = 359 |
| md | line 86 (External datasets) | 122017 | match (other file) | O | other file outputs/dataset3/test_scores/foldA_seed20261115_final.json: outputs/dataset3/test_scores/foldA_seed20261115_final.json = 122017 |
| md | line 86 (External datasets) | 152017 | match (other file) | O | other file outputs/dataset3/test_scores/foldA_seed20261115_final.json: outputs/dataset3/test_scores/foldA_seed20261115_final.json = 152017 |
| md | line 86 (External datasets) | 0.1551 | match (other file) | O | other file outputs/dataset3/test_scores/foldB_seed20261116_final.json: outputs/dataset3/test_scores/foldB_seed20261116_final.json = 0.15513797104358673 |
| md | line 86 (External datasets) | 0.1573 | match (other file) | O | other file outputs/dataset3/test_scores/foldB_seed20261116_final.json: outputs/dataset3/test_scores/foldB_seed20261116_final.json = 0.1572512984275818 |
| md | line 86 (External datasets) | 14.58 | match (other file) | O | other file outputs/dataset3/test_scores/foldB_seed20261116_final.json: outputs/dataset3/test_scores/foldB_seed20261116_final.json = 14.583833266305739 |
| md | line 86 (External datasets) | 384 | match | K | eval_table.csv line 66: Ahead (R2*->thionin, 1 ch) \| donor 122017 (trained on 152017) \| fold B \| whole \| Pix2Pix \| final \| seed 202611 = 384 |
| md | line 86 (External datasets) | 138 | match | K | eval_table.csv line 66: Ahead (R2*->thionin, 1 ch) \| donor 122017 (trained on 152017) \| fold B \| whole \| Pix2Pix \| final \| seed 202611 = 138 |
| md | line 86 (External datasets) | 169 | match | K | eval_table.csv line 67: Ahead (R2*->thionin, 1 ch) \| donor 122017 (trained on 152017) \| fold B \| whole \| Pix2Pix \| final \| seed 202611 = 169 |
| md | line 86 (External datasets) | 370 | match | R | eval_table.csv line 68 [n_slices_pix2pix_L1_below_lookup] = 370 -> half-up 370 |
| md | line 87 (External datasets) | 122017 | match (other file) | O | other file outputs/dataset3/autocorr_mask.json: outputs/dataset3/autocorr_mask.json = 122017 |
| md | line 87 (External datasets) | 152017 | match (other file) | O | other file outputs/dataset3/autocorr_mask.json: outputs/dataset3/autocorr_mask.json = 152017 |
| md | line 87 (External datasets) | 0.1635 | match | R | eval_table.csv line 64 [L1] = 0.163516 -> half-up 0.1635 |
| md | line 87 (External datasets) | 0.0825 | match | R | eval_table.csv line 64 [SSIM] = 0.082525 -> half-up 0.0825 |
| md | line 87 (External datasets) | 13.85 | match | R | eval_table.csv line 64 [PSNR_dB] = 13.849666 -> half-up 13.85 |
| md | line 87 (External datasets) | 384 | match | K | eval_table.csv line 64: Ahead (R2*->thionin, 1 ch) \| donor 122017 (trained on 152017) \| fold B \| whole \| Lookup (gray-level LUT) \| n/a = 384 |
| md | line 88 (External datasets) | 122017 | match (other file) | O | other file outputs/dataset3/autocorr_mask.json: outputs/dataset3/autocorr_mask.json = 122017 |
| md | line 88 (External datasets) | 152017 | match (other file) | O | other file outputs/dataset3/autocorr_mask.json: outputs/dataset3/autocorr_mask.json = 152017 |
| md | line 88 (External datasets) | 0.1879 | match | R | eval_table.csv line 65 [L1] = 0.187926 -> half-up 0.1879 |
| md | line 88 (External datasets) | 0.2272 | match | R | eval_table.csv line 65 [SSIM] = 0.227217 -> half-up 0.2272 |
| md | line 88 (External datasets) | 13.25 | match | R | eval_table.csv line 65 [PSNR_dB] = 13.247393 -> half-up 13.25 |
| md | line 88 (External datasets) | 384 | match | K | eval_table.csv line 65: Ahead (R2*->thionin, 1 ch) \| donor 122017 (trained on 152017) \| fold B \| whole \| Mean image \| n/a (fit on trai = 384 |
| md | line 90 (External datasets) | 92 | match | R | eval_table.csv line 29 [n_slices] = 92 -> half-up 92 |
| md | line 90 (External datasets) | 20261111 | match | R | eval_table.csv line 32 [seed] = 20261111 -> half-up 20261111 |
| md | line 90 (External datasets) | 12 | match | K | eval_table.csv line 81: Ahead (R2*->thionin, 1 ch) \| 2 held-out donors (leave-one-donor-out) \| fold A+B \| whole, mean of 2 donors (see = 12.430937 |
| md | line 90 (External datasets) | 13 | match | K | eval_table.csv line 2: NextBrain (MRI->H&E) \| donor P57-16 \| fold 1 \| whole \| Pix2Pix \| best \| seed 1234 \| ep 53 [PSNR_dB] = 12.960214 |
| md | line 90 (External datasets) | 0.1372 | match | R | eval_table.csv line 68 [L1] = 0.137213 -> half-up 0.1372 |
| md | line 90 (External datasets) | 0.1665 | match | R | eval_table.csv line 66 [L1] = 0.166493 -> half-up 0.1665 |
| md | line 90 (External datasets) | 138 | match | K | eval_table.csv line 66: Ahead (R2*->thionin, 1 ch) \| donor 122017 (trained on 152017) \| fold B \| whole \| Pix2Pix \| final \| seed 202611 = 138 |
| md | line 90 (External datasets) | 370 | match | R | eval_table.csv line 68 [n_slices_pix2pix_L1_below_lookup] = 370 -> half-up 370 |
| md | line 90 (External datasets) | 384 | match | K | eval_table.csv line 66: Ahead (R2*->thionin, 1 ch) \| donor 122017 (trained on 152017) \| fold B \| whole \| Pix2Pix \| final \| seed 202611 = 384 |
| md | line 100 (Outlier findings (post hoc)) | +0.0144 | match | H | basis.json /protocol/per_fold/3/paired_L1_diff = 0.01439513 -> half-up +0.0144 |
| md | line 100 (Outlier findings (post hoc)) | 0.1237 | match | K | eval_table.csv line 9: NextBrain (MRI->H&E) \| donor P58-16 \| fold 3 \| whole \| Lookup (gray-level LUT) \| n/a (fit on training donors) = 0.123652 |
| md | line 100 (Outlier findings (post hoc)) | -0.44 | match (other file) | O | other file outlier_report.md: outlier_report.md = -0.44 |
| md | line 100 (Outlier findings (post hoc)) | 26 | match (derived) | O | derived % (eval_table.csv): DERIVED P2P(line 29)-lut(line 47) [L1] ds003590 (T2w->Nissl RGB) fold - final seed 20261111 pct of baseline = 25.88503190616146371170598671 |
| md | line 100 (Outlier findings (post hoc)) | 40 | match | V | eval_table.csv line 5: NextBrain (MRI->H&E) \| donor P41-16 \| fold 2 \| whole \| Pix2Pix \| best \| seed 1234 \| ep 3 [n_blocks] = 40 |
| md | line 100 (Outlier findings (post hoc)) | 10 | match | V | eval_table.csv line 62: Ahead (R2*->thionin, 1 ch) \| donor 152017 (trained on 122017) \| fold A \| whole \| Pix2Pix \| best \| seed 2026111 = 9.593828 |
| md | line 100 (Outlier findings (post hoc)) | +0.0044 | match (other file) | O | other file outlier_report.md: outlier_report.md = 0.0044 |
| md | line 100 (Outlier findings (post hoc)) | -0.0040 | match (other file) | O | other file outputs/closeout/diagnostics/table4_lookup_in_vs_cross.csv: outputs/closeout/diagnostics/table4_lookup_in_vs_cross.csv = -0.003986055048536025 |
| md | line 100 (Outlier findings (post hoc)) | +0.67 | match (other file) | O | other file outlier_report.md: outlier_report.md = 0.67 |
| md | line 100 (Outlier findings (post hoc)) | -0.19 | match (other file) | O | other file outlier_report.md: outlier_report.md = -0.19 |
| md | line 101 (Outlier findings (post hoc)) | +4.58 | match (derived) | O | derived (eval_table.csv): DERIVED P2P(line 31)-mean(line 52) [PSNR_dB] ds003590 (T2w->Nissl RGB) fold - final seed 20261111 = 4.578602 |
| md | line 101 (Outlier findings (post hoc)) | 0.2084 | match | K | eval_table.csv line 18: NextBrain (MRI->H&E) \| donor EX9-19 \| fold 5 \| whole \| Lookup (gray-level LUT) \| n/a (fit on training donors) = 0.208364 |
| md | line 101 (Outlier findings (post hoc)) | 0.1541 | match | K | eval_table.csv line 17: NextBrain (MRI->H&E) \| donor EX9-19 \| fold 5 \| whole \| Pix2Pix \| best \| seed 1234 \| ep 17 [L1] = 0.154056 |
| md | line 101 (Outlier findings (post hoc)) | +1.18 | match (derived) | O | derived (eval_table.csv): DERIVED P2P(line 70)-mean(line 65) [PSNR_dB] Ahead (R2*->thionin, 1 ch) fold B best seed 20261116 = 1.183880 |
| md | line 101 (Outlier findings (post hoc)) | +0.0435 | match (other file) | O | other file outputs/closeout/diagnostics/table4_lookup_in_vs_cross.csv: outputs/closeout/diagnostics/table4_lookup_in_vs_cross.csv = 0.043508139812594854 |
| md | line 101 (Outlier findings (post hoc)) | 0.1649 | match (other file) | O | other file outputs/closeout/diagnostics/table4_lookup_in_vs_cross.csv: outputs/closeout/diagnostics/table4_lookup_in_vs_cross.csv = 0.16489186018740515 |
| md | line 101 (Outlier findings (post hoc)) | 0.1054 | match (other file) | H | outputs/closeout/diagnostics/table4_lookup_in_vs_cross.csv P41-16 in_donor_L1 = 0.10544740 -> 0.1054 |
| md | line 101 (Outlier findings (post hoc)) | 0.1668 | match (other file) | O | other file outputs/closeout/diagnostics/table4_lookup_in_vs_cross.csv: outputs/closeout/diagnostics/table4_lookup_in_vs_cross.csv = 0.166833343192672 |
| md | line 101 (Outlier findings (post hoc)) | 0.2084 | match | K | eval_table.csv line 18: NextBrain (MRI->H&E) \| donor EX9-19 \| fold 5 \| whole \| Lookup (gray-level LUT) \| n/a (fit on training donors) = 0.208364 |
| md | line 101 (Outlier findings (post hoc)) | 0.2007 | match | R | eval_table.csv line 21 [L1] = 0.200710 -> half-up 0.2007 |
| md | line 101 (Outlier findings (post hoc)) | 47 | match | V | eval_table.csv line 20: NextBrain (MRI->H&E) \| donor EX9-19 \| fold 5 \| excl_flagged \| Pix2Pix \| best \| seed 1234 \| ep 17 [n_blocks] = 47 |
| md | line 101 (Outlier findings (post hoc)) | 48 | match | V | eval_table.csv line 17: NextBrain (MRI->H&E) \| donor EX9-19 \| fold 5 \| whole \| Pix2Pix \| best \| seed 1234 \| ep 17 [n_blocks] = 48 |
| md | line 102 (Outlier findings (post hoc)) | -3.49 | match (other file) | O | other file outlier_report.md: outlier_report.md = -3.49 |
| md | line 102 (Outlier findings (post hoc)) | 0.1239 | match | K | eval_table.csv line 5: NextBrain (MRI->H&E) \| donor P41-16 \| fold 2 \| whole \| Pix2Pix \| best \| seed 1234 \| ep 3 [L1] = 0.123945 |
| md | line 102 (Outlier findings (post hoc)) | -0.69 | match (other file) | O | other file outlier_report.md: outlier_report.md = -0.69 |
| md | line 102 (Outlier findings (post hoc)) | 0.1054 | match (other file) | H | outputs/closeout/diagnostics/table4_lookup_in_vs_cross.csv P41-16 in_donor_L1 = 0.10544740 -> 0.1054 |
| md | line 102 (Outlier findings (post hoc)) | +0.0298 | match (other file) | O | other file outputs/closeout/diagnostics/table4_lookup_in_vs_cross.csv: outputs/closeout/diagnostics/table4_lookup_in_vs_cross.csv = 0.029752595206478744 |
| md | line 103 (Outlier findings (post hoc)) | 19 | match | K | average_row_protocol_basis.md line 33: ## 3. All-excluding-flagged basis (fold 4: 956; fold 5 excluding block EX9-19/48: 1,043 sl = 19 |
| md | line 103 (Outlier findings (post hoc)) | 48 | match | K | eval_table.csv line 17: NextBrain (MRI->H&E) \| donor EX9-19 \| fold 5 \| whole \| Pix2Pix \| best \| seed 1234 \| ep 17 [n_blocks] = 48 |
| md | line 103 (Outlier findings (post hoc)) | +0.047 | match (other file) | H | paired_diff_tables/long_all.csv fold 5 block EX9-19/48, best checkpoint, mean over 34 slices: Pix2Pix 0.4905088 minus lookup 0.4431617 = 0.0473471 -> +0.047 |
| md | line 103 (Outlier findings (post hoc)) | 0.491 | match (other file) | O | other file outlier_report.md: outlier_report.md = 0.4905 |
| md | line 103 (Outlier findings (post hoc)) | 0.443 | match (other file) | H | paired_diff_tables/long_all.csv block EX9-19/48 lookup mean over 34 slices = 0.4431617 -> 0.443 |
| md | line 104 (Outlier findings (post hoc)) | 0.0755 | match | K | eval_table.csv line 47: ds003590 (T2w->Nissl RGB) \| held-out blocks of the single donor (within-donor) \| fold - \| pooled (both test bl = 0.075534 |
| md | line 104 (Outlier findings (post hoc)) | 0.0946 | match | K | eval_table.csv line 35: ds003590 (T2w->Nissl RGB) \| held-out blocks of the single donor (within-donor) \| fold - \| pooled (both test bl = 0.094642 |
| md | line 104 (Outlier findings (post hoc)) | 0.0955 | match | K | eval_table.csv line 41: ds003590 (T2w->Nissl RGB) \| held-out blocks of the single donor (within-donor) \| fold - \| pooled (both test bl = 0.095507 |
| md | line 104 (Outlier findings (post hoc)) | 92 | match | K | eval_table.csv line 29: ds003590 (T2w->Nissl RGB) \| held-out blocks of the single donor (within-donor) \| fold - \| pooled (both test bl = 92 |
| md | line 104 (Outlier findings (post hoc)) | 200 | match | V | eval_table.csv line 53: ds003590 (T2w->Nissl RGB) \| held-out blocks of the single donor (within-donor) \| fold - \| pooled (both test bl = 200 |
| md | line 104 (Outlier findings (post hoc)) | 500 | match | V | eval_table.csv line 54: ds003590 (T2w->Nissl RGB) \| held-out blocks of the single donor (within-donor) \| fold - \| pooled (both test bl = 500 |
| md | line 104 (Outlier findings (post hoc)) | 1000 | match | V | eval_table.csv line 55: ds003590 (T2w->Nissl RGB) \| held-out blocks of the single donor (within-donor) \| fold - \| pooled (both test bl = 1000 |
| md | line 104 (Outlier findings (post hoc)) | 0.0897 | match | K | eval_table.csv line 53: ds003590 (T2w->Nissl RGB) \| held-out blocks of the single donor (within-donor) \| fold - \| pooled (both test bl = 0.089733 |
| md | line 104 (Outlier findings (post hoc)) | 0.0966 | match | K | eval_table.csv line 54: ds003590 (T2w->Nissl RGB) \| held-out blocks of the single donor (within-donor) \| fold - \| pooled (both test bl = 0.096646 |
| md | line 104 (Outlier findings (post hoc)) | 0.0937 | match | H | results/eval_table.csv line 55 [L1] ds003590 epoch 1000 = 0.093650 -> half-up 0.0937 (exact tie; v1 found 0.0936 here, now fixed) |
| md | line 105 (Outlier findings (post hoc)) | 2.06 | match (other file) | O | other file outlier_report.md: outlier_report.md = 2.06 |
| md | line 105 (Outlier findings (post hoc)) | 0.2644 | match | R | eval_table.csv line 58 [L1] = 0.264365 -> half-up 0.2644 |
| md | line 105 (Outlier findings (post hoc)) | 0.1502 | match (other file) | O | other file outlier_report.md: outlier_report.md = 0.1502 |
| md | line 105 (Outlier findings (post hoc)) | 0.1665 | match | R | eval_table.csv line 66 [L1] = 0.166493 -> half-up 0.1665 |
| md | line 105 (Outlier findings (post hoc)) | 0.1207 | match (other file) | O | other file outlier_report.md: outlier_report.md = 0.1207 |
| md | line 105 (Outlier findings (post hoc)) | 0.724 | match (other file) | O | other file DATASET2_SHEET.md: DATASET2_SHEET.md = 0.724 |
| md | line 105 (Outlier findings (post hoc)) | 850 | match (other file) | O | other file PROTOCOL_DATASET3.md: PROTOCOL_DATASET3.md = 850 |
| md | line 106 (Outlier findings (post hoc)) | 20261115 | match | K | eval_table.csv line 66: Ahead (R2*->thionin, 1 ch) \| donor 122017 (trained on 152017) \| fold B \| whole \| Pix2Pix \| final \| seed 202611 = 20261115 |
| md | line 106 (Outlier findings (post hoc)) | 0.1372 | match | K | eval_table.csv line 68: Ahead (R2*->thionin, 1 ch) \| donor 122017 (trained on 152017) \| fold B \| whole \| Pix2Pix \| final \| seed 202611 = 0.137213 |
| md | line 106 (Outlier findings (post hoc)) | 0.1665 | match | K | eval_table.csv line 66: Ahead (R2*->thionin, 1 ch) \| donor 122017 (trained on 152017) \| fold B \| whole \| Pix2Pix \| final \| seed 202611 = 0.166493 |
| md | line 106 (Outlier findings (post hoc)) | 19% | match | K | eval_table.csv line 58: Ahead (R2*->thionin, 1 ch) \| donor 152017 (trained on 122017) \| fold A \| whole \| Pix2Pix \| final \| seed 202611 = 0.190022 |
| md | line 106 (Outlier findings (post hoc)) | 20261115 | match | K | eval_table.csv line 66: Ahead (R2*->thionin, 1 ch) \| donor 122017 (trained on 152017) \| fold B \| whole \| Pix2Pix \| final \| seed 202611 = 20261115 |
| md | line 107 (Outlier findings (post hoc)) | 20261111 | match | K | eval_table.csv line 29: ds003590 (T2w->Nissl RGB) \| held-out blocks of the single donor (within-donor) \| fold - \| pooled (both test bl = 20261111 |
| md | line 107 (Outlier findings (post hoc)) | 0.01 | match | K | eval_table.csv line 29: ds003590 (T2w->Nissl RGB) \| held-out blocks of the single donor (within-donor) \| fold - \| pooled (both test bl = 0.009758 |
| md | line 107 (Outlier findings (post hoc)) | 47 | match | V | eval_table.csv line 26: NextBrain (MRI->H&E) \| donor EX9-19 \| fold 5 \| excl_flagged \| Pix2Pix \| final \| seed 1234 \| ep 100 [n_blocks] = 47 |
| md | line 111 (Limitations) | 92 | match | R | eval_table.csv line 29 [n_slices] = 92 -> half-up 92 |
| md | line 111 (Limitations) | 0.1372 | match | R | eval_table.csv line 68 [L1] = 0.137213 -> half-up 0.1372 |
| md | line 111 (Limitations) | 0.1665 | match | R | eval_table.csv line 66 [L1] = 0.166493 -> half-up 0.1665 |
