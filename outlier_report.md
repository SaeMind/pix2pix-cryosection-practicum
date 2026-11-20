# Outlier report (POST HOC)

**Post hoc.** Everything here is exploratory and was written after all test scores existed. No inference, no retraining, no split or checkpoint change: only stored per-slice scores and the diagnostic tables already in the repo were read (`outlier_report.py`). Retrospective multi-dataset evaluation; descriptive only; no significance claims. "Confidence" below is my confidence in the stated conclusion given the stored evidence, not a statistical quantity.

Reproducibility: this script reads files under the gitignored `outputs/` directory (force-added in part; `outputs/closeout/diagnostics/` is untracked), so the report reproduces locally only.

I do not know which four outliers you flagged; section 1 lists everything that meets an explicit rule so you can match them. Rule hits are grouped into eight outlier units in section 3: O1-O4 are NextBrain (O1 sign flip, O2-O3 two-SD folds, O4 flagged blocks), O5-O8 are ds003590, Ahead and the checkpoint rule.

## 1. Rules and flagged rows

| rule | definition |
|---|---|
| R1 | A Pix2Pix row whose L1 is higher than the lookup L1 of the same unit (same dataset, fold and population). |
| R2 | Leave-one-out two-SD rule over the 5 NextBrain folds (protocol population, best-validation checkpoint), per method: z = (L1 of the fold minus the mean of the other four) / SD of the other four (ddof 1); flagged if abs(z) > 2. With four reference values this is fragile. |
| R3 | Seed spread: final-epoch Pix2Pix L1 over the 3 seeds of a dataset/fold, (max - min) / mean > 0.10. |
| R4 | Pix2Pix L1 is below the lookup's on fewer than half of the slices of the unit. |
| R5 | Checkpoint sensitivity: absolute difference between the best-validation and final-epoch test L1 of the same run > 0.01. |
| R6 | Block level (NextBrain, all folds, best checkpoint): leave-one-out z > 2 of a block's mean L1 against the other blocks of the same fold, per arm. |
| R7 | Two-unit dataset (Ahead): the lookup L1 of one fold is more than 1.5 times the other fold's. |

R2 z-scores (L1 by fold 1-5). Pix2Pix: +0.61, -3.49, -0.44, +0.55, +1.18; lookup: -0.15, -0.69, -1.22, +0.05, +4.58; mean image: -0.57, +1.80, -1.60, -0.50, +1.08.

### 1a. Flagged rows of `results/eval_table.csv`

| dataset | fold | population | method | checkpoint | seed | L1 | lookup L1 (same unit) | slices Pix2Pix < lookup | rules |
|---|---|---|---|---|---|---|---|---|---|
| NextBrain | 2 | whole | Pix2Pix | best | 1234 | 0.1239 | 0.1352 | 657 / 938 | R2 |
| NextBrain | 3 | whole | Pix2Pix | best | 1234 | 0.1380 | 0.1237 | 363 / 1045 | R1, R4 |
| NextBrain | 5 | whole | Pix2Pix | best | 1234 | 0.1541 | 0.2084 | 1013 / 1077 | R5 |
| NextBrain | 5 | whole | Lookup (gray-level LUT) | n/a | - | 0.2084 | - | - / 1077 | R2 |
| NextBrain | 5 | whole | Pix2Pix | final | 1234 | 0.1673 | 0.2084 | 956 / 1077 | R5 |
| ds003590 | - | pooled (both test blocks) | Pix2Pix | final | 20261111 | 0.0951 | 0.0755 | 0 / 92 | R1, R4, R5 |
| ds003590 | - | pooled (both test blocks) | Pix2Pix | best | 20261111 | 0.1211 | 0.0755 | 0 / 92 | R1, R4, R5 |
| ds003590 | - | pooled (both test blocks) | Pix2Pix | final | 20261112 | 0.0946 | 0.0755 | 0 / 92 | R1, R4 |
| ds003590 | - | pooled (both test blocks) | Pix2Pix | best | 20261112 | 0.0868 | 0.0755 | 2 / 92 | R1, R4 |
| ds003590 | - | pooled (both test blocks) | Pix2Pix | final | 20261113 | 0.0955 | 0.0755 | 0 / 92 | R1, R4 |
| ds003590 | - | pooled (both test blocks) | Pix2Pix | best | 20261113 | 0.0892 | 0.0755 | 0 / 92 | R1, R4 |
| Ahead | A | whole | Lookup (gray-level LUT) | n/a | - | 0.3375 | - | - / 359 | R7 |
| Ahead | A | whole | Pix2Pix | final | 20261116 | 0.2647 | 0.3375 | 339 / 359 | R5 |
| Ahead | A | whole | Pix2Pix | best | 20261116 | 0.2976 | 0.3375 | 340 / 359 | R5 |
| Ahead | B | whole | Pix2Pix | final | 20261115 | 0.1665 | 0.1635 | 138 / 384 | R1, R3, R4 |
| Ahead | B | whole | Pix2Pix | final | 20261116 | 0.1617 | 0.1635 | 169 / 384 | R3, R4 |
| Ahead | B | whole | Pix2Pix | final | 20261117 | 0.1372 | 0.1635 | 370 / 384 | R3, R5 |
| Ahead | B | whole | Pix2Pix | best | 20261115 | 0.1595 | 0.1635 | 176 / 384 | R4 |
| Ahead | B | whole | Pix2Pix | best | 20261117 | 0.1534 | 0.1635 | 216 / 384 | R5 |

19 rows are flagged. Not flagged by any rule: all other rows of `results/eval_table.csv` (including the aggregate rows, which were not tested, and the 12 ds003590 block-level Pix2Pix rows, of which 12 have L1 above the lookup's in the same block, so R1 also holds at block level there; these rows are not listed individually).

### 1b. R3 and R5 detail

- R3 ds003590: final-epoch L1 0.0946 to 0.0955, spread 0.9% of the mean.
- R3 Ahead fold A: final-epoch L1 0.2635 to 0.2647, spread 0.5% of the mean.
- R3 Ahead fold B: final-epoch L1 0.1372 to 0.1665, spread 18.9% of the mean.
- R5 ds003590 seed 20261111: best (epoch 1) L1 0.1211 vs final (epoch 100) L1 0.0951.
- R5 Ahead fold A seed 20261116: best (epoch 2) L1 0.2976 vs final (epoch 100) L1 0.2647.
- R5 Ahead fold B seed 20261117: best (epoch 44) L1 0.1534 vs final (epoch 100) L1 0.1372.
- R5 NextBrain fold 5 seed 1234: best (epoch 17) L1 0.1541 vs final (epoch 100) L1 0.1673.

### 1c. R6 flagged blocks (NextBrain, best checkpoint)

| fold | block | arm | block mean L1 | z | flagged record block |
|---|---|---|---|---|---|
| 1 | P57-16/12 | pix2pix | 0.2445 | +2.8 | no |
| 1 | P57-16/25 | pix2pix | 0.2467 | +2.9 | no |
| 1 | P57-16/40 | pix2pix | 0.2270 | +2.2 | no |
| 1 | P57-16/12 | gray_level_LUT | 0.2631 | +3.3 | no |
| 1 | P57-16/25 | gray_level_LUT | 0.2282 | +2.1 | no |
| 2 | P41-16/15 | pix2pix | 0.1702 | +2.4 | no |
| 2 | P41-16/18 | pix2pix | 0.1649 | +2.1 | no |
| 2 | P41-16/21 | pix2pix | 0.1684 | +2.3 | no |
| 2 | P41-16/21 | gray_level_LUT | 0.2045 | +3.2 | no |
| 3 | P58-16/28 | pix2pix | 0.2152 | +3.4 | no |
| 3 | P58-16/19 | gray_level_LUT | 0.1763 | +2.6 | no |
| 3 | P58-16/24 | gray_level_LUT | 0.1730 | +2.4 | no |
| 3 | P58-16/28 | gray_level_LUT | 0.1902 | +3.5 | no |
| 4 | P85-18/28 | pix2pix | 0.4241 | +6.1 | yes |
| 4 | P85-18/41 | pix2pix | 0.2832 | +2.1 | no |
| 4 | P85-18/28 | gray_level_LUT | 0.5256 | +11.2 | yes |
| 5 | EX9-19/15 | pix2pix | 0.2740 | +2.1 | no |
| 5 | EX9-19/48 | pix2pix | 0.4905 | +9.2 | yes |
| 5 | EX9-19/15 | gray_level_LUT | 0.3240 | +2.7 | no |
| 5 | EX9-19/48 | gray_level_LUT | 0.4432 | +6.8 | yes |

## 2. Per-block breakdown, NextBrain folds 3 and 5

Pix2Pix = best-validation checkpoint; lookup = gray-level LUT; d = Pix2Pix minus lookup (L1), per block mean of slice differences; contribution = block sum of d / fold slice count (blocks sum to the fold mean d). Positive d = Pix2Pix worse. Block order along the specimen is UNVERIFIED (block numbers are labels). Source: `outputs/nextbrain_fold3_he/{results.json,baseline_per_slice.json}`, `outputs/nextbrain_fold5_he/score_best.json`.

### Fold 3 (P58-16): 1045 slices, 40 blocks, mean d +0.0144

- Blocks with d > 0: 26 of 40. Fold mean d after removing the top 1 / 3 / 5 / 10 blocks by contribution to the positive side: +0.0134 / +0.0115 / +0.0095 / +0.0044.
- Spearman correlation across blocks of d with the block's lookup L1: -0.19; with the block's Pix2Pix L1: +0.67.

| block | n | Pix2Pix L1 | lookup L1 | d | contribution | slices Pix2Pix worse |
|---|---|---|---|---|---|---|
| P58-16/05 | 40 | 0.137 | 0.098 | +0.039 | +0.0015 | 98% |
| P58-16/25 | 41 | 0.144 | 0.107 | +0.037 | +0.0015 | 98% |
| P58-16/10 | 40 | 0.135 | 0.102 | +0.033 | +0.0013 | 98% |
| P58-16/07 | 41 | 0.129 | 0.099 | +0.030 | +0.0012 | 93% |
| P58-16/38 | 26 | 0.164 | 0.118 | +0.046 | +0.0011 | 100% |
| P58-16/21 | 39 | 0.180 | 0.151 | +0.029 | +0.0011 | 82% |
| P58-16/17 | 39 | 0.154 | 0.126 | +0.028 | +0.0010 | 92% |
| P58-16/26 | 39 | 0.157 | 0.131 | +0.027 | +0.0010 | 74% |
| P58-16/08 | 18 | 0.114 | 0.133 | -0.019 | -0.0003 | 11% |
| P58-16/11 | 19 | 0.102 | 0.122 | -0.020 | -0.0004 | 11% |
| P58-16/01 | 17 | 0.096 | 0.120 | -0.024 | -0.0004 | 18% |

(Largest positive contributors first; the 3 most negative blocks last. All blocks: appendix.)

### Fold 5 (EX9-19): 1077 slices, 48 blocks, mean d -0.0543

- Blocks with d > 0: 1 of 48. Fold mean d after removing the top 1 / 3 / 5 / 10 blocks by contribution to the positive side: -0.0576 / -0.0586 / -0.0594 / -0.0617.
- Spearman correlation across blocks of d with the block's lookup L1: -0.22; with the block's Pix2Pix L1: +0.38.

| block | n | Pix2Pix L1 | lookup L1 | d | contribution | slices Pix2Pix worse |
|---|---|---|---|---|---|---|
| EX9-19/18 | 37 | 0.145 | 0.232 | -0.087 | -0.0030 | 0% |
| EX9-19/45 | 33 | 0.118 | 0.211 | -0.093 | -0.0029 | 0% |
| EX9-19/24 | 42 | 0.126 | 0.197 | -0.070 | -0.0027 | 0% |
| EX9-19/37 | 42 | 0.200 | 0.260 | -0.060 | -0.0023 | 0% |
| EX9-19/19 | 37 | 0.126 | 0.193 | -0.067 | -0.0023 | 0% |
| EX9-19/47 | 35 | 0.099 | 0.170 | -0.071 | -0.0023 | 0% |
| EX9-19/01 | 32 | 0.177 | 0.245 | -0.068 | -0.0020 | 0% |
| EX9-19/09 | 34 | 0.167 | 0.231 | -0.064 | -0.0020 | 0% |
| EX9-19/48 | 34 | 0.491 | 0.443 | +0.047 | +0.0015 | 100% |

(Largest negative contributors first; every block with the opposite sign to the fold mean is listed. All blocks: appendix.)

## 3. Conclusions per outlier

Confidence: high = several stored files agree and I see no competing reading; medium = consistent evidence but a competing reading remains; unresolved = the stored evidence cannot separate causes. All are post hoc.

| id | unit (rules) | conclusion | confidence | evidence file |
|---|---|---|---|---|
| O1 | NextBrain fold 3, P58-16 (R1, R4) | Pix2Pix L1 above the lookup (+0.0144) because the lookup is unusually good on this donor (lookup L1 0.1237, the lowest of the five folds), not because Pix2Pix is unusually bad (Pix2Pix z -0.44). The excess is broad, not block-driven: 26 of 40 blocks are positive and removing the 10 largest positive blocks still leaves +0.0044. Cross-donor lookup L1 is close to the in-donor lookup L1 (gap -0.0040), i.e. a global LUT transfers well to this donor. Caveat: across blocks, d tracks the block's Pix2Pix L1 more than the lookup's (Spearman +0.67 vs -0.19), so within the fold the block-to-block variation is not lookup-driven. | high for "broad, not a few blocks"; medium for "lookup-driven" | section 2; `results/eval_table.csv`; `outputs/closeout/diagnostics/table4_lookup_in_vs_cross.csv` |
| O2 | NextBrain fold 5 lookup (R2, z +4.58) | The lookup, not Pix2Pix, is the outlier: lookup L1 0.2084 vs Pix2Pix 0.1541 (z +1.18). The donor has the largest MRI gray-level shift against the other four (W1 55.2; others 24.4-38.3) and the largest cross-donor minus in-donor lookup gap (+0.0435); an in-donor LUT gives 0.1649, comparable to the in-donor values of the other four donors (0.1054-0.1668; the in-donor variant fits the LUT on alternate blocks (sorted block IDs, i % 2) of the donor's own test slices and scores it on the other blocks, then swaps and averages, so it is optimistic). So a global gray-level LUT is miscalibrated for this donor's MRI intensities. The flagged block is not the cause (excluding it moves lookup L1 from 0.2084 to 0.2007). 47 of 48 blocks favour Pix2Pix. | high | `outputs/closeout/diagnostics/table2_W1_MRI_shift.csv`, `table4_lookup_in_vs_cross.csv`; `results/eval_table.csv`; `outputs/nextbrain_fold5_he/score_best.json` |
| O3 | NextBrain fold 2 Pix2Pix (R2, z -3.49) | Pix2Pix L1 0.1239 is the lowest of the five folds, while the lookup (z -0.69) is not. The in-donor lookup is also low (0.1054; gap +0.0298), which points to an easier donor, but I cannot separate donor ease from the epoch-3 checkpoint. With four reference folds the z is fragile. | unresolved (medium that it is donor-related) | `results/eval_table.csv`; `outputs/closeout/diagnostics/table4_lookup_in_vs_cross.csv`; `results/epoch_table.csv` |
| O4 | NextBrain flagged blocks, e.g. fold 5 block EX9-19/48 (R6) | Block 48 is the only fold 5 block where Pix2Pix is worse than the lookup (d +0.047), and both arms fail on it (Pix2Pix 0.491, lookup 0.443, vs fold block means of about 0.1-0.2). It is one of the two blocks flagged from image sizes and visual QC (mismatched MRI/H&E canvases; a 1.60x stretch under the resize rule), not from scores; fold 4 block 28 behaves the same way in 1c. Both arms failing on the same block fits an input-pairing problem. Exact mechanism (misalignment or not) is UNVERIFIED. Other R6 hits (blocks of unflagged records) are in 1c and are not explained here. | medium that it is a pairing artefact; unresolved on mechanism | section 1c, section 2; `outputs/nextbrain_analysis_addendum2.md` |
| O5 | ds003590, all checkpoints (R1, R4) | The lookup beats every Pix2Pix checkpoint on L1 (lookup 0.0755; Pix2Pix final 0.0946-0.0955) and on all 92 slices for the final checkpoints. More epochs did not change it: test L1 at epochs 200 / 500 / 1000 is 0.0897 / 0.0966 / 0.0937 (one seed). So the gap is not an epoch-count effect within the tested range. Why the lookup is so strong here (single donor, lookup fit on neighbouring blocks of the same donor, near-monotone T2w-Nissl mapping, or registration quality) is not separable from the stored scores. | high for "not fixed by longer training"; unresolved for cause | `results/eval_table.csv`, `results/epoch_table.csv` |
| O6 | Ahead fold A vs fold B level (R7, lookup ratio 2.06) | All arms are much worse in fold A. The oracle diagnostic shows most of the fold A error is a global intensity offset: an affine map fitted on the test target lowers Pix2Pix L1 from 0.2644 to 0.1502 (fold B: 0.1665 to 0.1207) while per-slice Pearson r is 0.724. The donors' thionin and R2* intensity scales differ (R2* median ratio about 850, units UNVERIFIED). Whether that is a donor property or a consequence of the normalization design (target scale from the training donor, per-donor R2* scaling) cannot be separated. | high that it is mainly calibration; unresolved dataset vs normalization | `outputs/dataset3/diagnostics/diagnostics_foldA.json`, `outputs/dataset3/test_scores/foldA_baselines.json` |
| O7 | Ahead fold B seeds (R3, R1 for seed 20261115) | Final-epoch L1 0.1372 to 0.1665 across seeds (19% spread); seed 20261115 is above the lookup, the other two below. Same data and split, so this is training variability across seeds; the mechanism (GAN instability, init) is not tested. | high that it is seed variability; mechanism unresolved | `results/eval_table.csv` |
| O8 | Best-validation checkpoints (R5) | Best-validation selection picks very early epochs (NextBrain folds 2-4 at epoch 3-4; ds003590 seed 20261111 at epoch 1; Ahead fold A at epochs 1-2) and gives test L1 that differs from the final checkpoint by more than 0.01 in the runs listed in 1b. A noisy or small validation set is the likely driver (ds003590 validation is a single 47-slice block per protocol) but I did not test it. | medium | `results/epoch_table.csv`, `PROTOCOL_DATASET2.md` |

## 4. Dataset cause vs pipeline cause

| id | classification | basis |
|---|---|---|
| O1 | dataset-leaning (lookup-favourable donor); pipeline co-factor unresolved (epoch-3 checkpoint) | lookup is the unusual arm; breadth across blocks; I did not test a later checkpoint |
| O2 | dataset (MRI intensity shift) | W1 shift and cross vs in-donor lookup gap point the same way; Pix2Pix unaffected |
| O3 | unresolved | donor ease and early checkpoint both fit |
| O4 | pipeline (pairing / resize geometry of the flagged blocks), on a dataset feature | both arms fail; the flag was set from canvas sizes before scores |
| O5 | unresolved (dataset/design: single donor, lookup fit within donor; registration UNVERIFIED) | not an epoch effect |
| O6 | mixed: donor intensity difference (dataset) and normalization design (pipeline); split unresolved | oracle calibration result |
| O7 | pipeline (seed variability) | same data and split |
| O8 | pipeline (checkpoint selection on noisy validation) | early best epochs; test L1 shifts between checkpoints |

One pipeline note relevant to fold 5: training was interrupted at epoch 26 and resumed. The best-validation checkpoint used as primary is epoch 17 and was saved before the interruption (`outputs/nextbrain_fold5_he/train.log` ends at epoch 26; `ckpt_best.pt` is older than the last log line, file times Oct 31 08:33 vs 09:19), so the interruption does not touch the primary row; the final-epoch secondary row does come from the resumed run.

## Appendix: all blocks, folds 3 and 5

### Fold 3

| block | n | Pix2Pix L1 | lookup L1 | d | contribution |
|---|---|---|---|---|---|
| P58-16/01 | 17 | 0.096 | 0.120 | -0.024 | -0.0004 |
| P58-16/02 | 18 | 0.138 | 0.123 | +0.015 | +0.0003 |
| P58-16/03 | 40 | 0.135 | 0.110 | +0.025 | +0.0010 |
| P58-16/04 | 18 | 0.113 | 0.122 | -0.010 | -0.0002 |
| P58-16/05 | 40 | 0.137 | 0.098 | +0.039 | +0.0015 |
| P58-16/06 | 40 | 0.104 | 0.097 | +0.006 | +0.0002 |
| P58-16/07 | 41 | 0.129 | 0.099 | +0.030 | +0.0012 |
| P58-16/08 | 18 | 0.114 | 0.133 | -0.019 | -0.0003 |
| P58-16/09 | 18 | 0.109 | 0.125 | -0.016 | -0.0003 |
| P58-16/10 | 40 | 0.135 | 0.102 | +0.033 | +0.0013 |
| P58-16/11 | 19 | 0.102 | 0.122 | -0.020 | -0.0004 |
| P58-16/12 | 18 | 0.106 | 0.114 | -0.009 | -0.0001 |
| P58-16/13 | 20 | 0.130 | 0.107 | +0.023 | +0.0004 |
| P58-16/14 | 18 | 0.151 | 0.137 | +0.014 | +0.0002 |
| P58-16/15 | 19 | 0.133 | 0.112 | +0.022 | +0.0004 |
| P58-16/16 | 17 | 0.121 | 0.134 | -0.013 | -0.0002 |
| P58-16/17 | 39 | 0.154 | 0.126 | +0.028 | +0.0010 |
| P58-16/18 | 19 | 0.140 | 0.116 | +0.024 | +0.0004 |
| P58-16/19 | 17 | 0.179 | 0.176 | +0.003 | +0.0000 |
| P58-16/20 | 17 | 0.127 | 0.119 | +0.008 | +0.0001 |
| P58-16/21 | 39 | 0.180 | 0.151 | +0.029 | +0.0011 |
| P58-16/22 | 38 | 0.114 | 0.097 | +0.017 | +0.0006 |
| P58-16/23 | 19 | 0.119 | 0.120 | -0.000 | -0.0000 |
| P58-16/24 | 23 | 0.180 | 0.173 | +0.007 | +0.0002 |
| P58-16/25 | 41 | 0.144 | 0.107 | +0.037 | +0.0015 |
| P58-16/26 | 39 | 0.157 | 0.131 | +0.027 | +0.0010 |
| P58-16/27 | 20 | 0.104 | 0.104 | -0.001 | -0.0000 |
| P58-16/28 | 38 | 0.215 | 0.190 | +0.025 | +0.0009 |
| P58-16/29 | 25 | 0.124 | 0.129 | -0.006 | -0.0001 |
| P58-16/30 | 18 | 0.135 | 0.138 | -0.002 | -0.0000 |
| P58-16/31 | 18 | 0.153 | 0.139 | +0.014 | +0.0002 |
| P58-16/32 | 39 | 0.102 | 0.106 | -0.004 | -0.0001 |
| P58-16/33 | 18 | 0.155 | 0.136 | +0.019 | +0.0003 |
| P58-16/34 | 18 | 0.127 | 0.137 | -0.011 | -0.0002 |
| P58-16/35 | 18 | 0.149 | 0.141 | +0.008 | +0.0001 |
| P58-16/36 | 19 | 0.167 | 0.128 | +0.039 | +0.0007 |
| P58-16/37 | 18 | 0.102 | 0.103 | -0.001 | -0.0000 |
| P58-16/38 | 26 | 0.164 | 0.118 | +0.046 | +0.0011 |
| P58-16/39 | 39 | 0.166 | 0.152 | +0.013 | +0.0005 |
| P58-16/40 | 39 | 0.128 | 0.118 | +0.010 | +0.0004 |

### Fold 5

| block | n | Pix2Pix L1 | lookup L1 | d | contribution |
|---|---|---|---|---|---|
| EX9-19/01 | 32 | 0.177 | 0.245 | -0.068 | -0.0020 |
| EX9-19/02 | 21 | 0.134 | 0.153 | -0.020 | -0.0004 |
| EX9-19/03 | 32 | 0.191 | 0.221 | -0.030 | -0.0009 |
| EX9-19/04 | 11 | 0.223 | 0.228 | -0.005 | -0.0001 |
| EX9-19/05 | 16 | 0.144 | 0.181 | -0.036 | -0.0005 |
| EX9-19/06 | 12 | 0.133 | 0.154 | -0.021 | -0.0002 |
| EX9-19/07 | 18 | 0.130 | 0.211 | -0.081 | -0.0013 |
| EX9-19/08 | 16 | 0.105 | 0.185 | -0.081 | -0.0012 |
| EX9-19/09 | 34 | 0.167 | 0.231 | -0.064 | -0.0020 |
| EX9-19/10 | 16 | 0.101 | 0.167 | -0.066 | -0.0010 |
| EX9-19/11 | 17 | 0.177 | 0.207 | -0.030 | -0.0005 |
| EX9-19/12 | 23 | 0.136 | 0.184 | -0.047 | -0.0010 |
| EX9-19/13 | 17 | 0.114 | 0.177 | -0.063 | -0.0010 |
| EX9-19/14 | 16 | 0.095 | 0.155 | -0.060 | -0.0009 |
| EX9-19/15 | 31 | 0.274 | 0.324 | -0.050 | -0.0014 |
| EX9-19/16 | 17 | 0.105 | 0.152 | -0.048 | -0.0008 |
| EX9-19/17 | 35 | 0.129 | 0.190 | -0.062 | -0.0020 |
| EX9-19/18 | 37 | 0.145 | 0.232 | -0.087 | -0.0030 |
| EX9-19/19 | 37 | 0.126 | 0.193 | -0.067 | -0.0023 |
| EX9-19/20 | 32 | 0.123 | 0.184 | -0.060 | -0.0018 |
| EX9-19/21 | 15 | 0.106 | 0.145 | -0.039 | -0.0005 |
| EX9-19/22 | 22 | 0.113 | 0.191 | -0.078 | -0.0016 |
| EX9-19/23 | 17 | 0.135 | 0.175 | -0.040 | -0.0006 |
| EX9-19/24 | 42 | 0.126 | 0.197 | -0.070 | -0.0027 |
| EX9-19/25 | 33 | 0.224 | 0.273 | -0.049 | -0.0015 |
| EX9-19/26 | 16 | 0.145 | 0.171 | -0.026 | -0.0004 |
| EX9-19/27 | 10 | 0.150 | 0.180 | -0.030 | -0.0003 |
| EX9-19/28 | 17 | 0.116 | 0.203 | -0.087 | -0.0014 |
| EX9-19/29 | 15 | 0.116 | 0.154 | -0.038 | -0.0005 |
| EX9-19/30 | 17 | 0.122 | 0.175 | -0.053 | -0.0008 |
| EX9-19/31 | 16 | 0.113 | 0.162 | -0.049 | -0.0007 |
| EX9-19/32 | 17 | 0.117 | 0.183 | -0.066 | -0.0010 |
| EX9-19/33 | 17 | 0.129 | 0.200 | -0.071 | -0.0011 |
| EX9-19/34 | 18 | 0.104 | 0.173 | -0.069 | -0.0012 |
| EX9-19/35 | 17 | 0.111 | 0.155 | -0.044 | -0.0007 |
| EX9-19/36 | 17 | 0.156 | 0.209 | -0.053 | -0.0008 |
| EX9-19/37 | 42 | 0.200 | 0.260 | -0.060 | -0.0023 |
| EX9-19/38 | 17 | 0.142 | 0.207 | -0.065 | -0.0010 |
| EX9-19/39 | 16 | 0.128 | 0.183 | -0.055 | -0.0008 |
| EX9-19/40 | 16 | 0.108 | 0.162 | -0.054 | -0.0008 |
| EX9-19/41 | 31 | 0.185 | 0.245 | -0.060 | -0.0017 |
| EX9-19/42 | 9 | 0.180 | 0.229 | -0.049 | -0.0004 |
| EX9-19/43 | 34 | 0.094 | 0.149 | -0.055 | -0.0017 |
| EX9-19/44 | 16 | 0.172 | 0.217 | -0.045 | -0.0007 |
| EX9-19/45 | 33 | 0.118 | 0.211 | -0.093 | -0.0029 |
| EX9-19/46 | 18 | 0.126 | 0.176 | -0.050 | -0.0008 |
| EX9-19/47 | 35 | 0.099 | 0.170 | -0.071 | -0.0023 |
| EX9-19/48 | 34 | 0.491 | 0.443 | +0.047 | +0.0015 |

