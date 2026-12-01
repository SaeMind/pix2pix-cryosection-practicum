# Outlier diagnosis: 5-donor NextBrain run (MRI to H&E)

Post hoc, exploratory. Retrospective multi-dataset evaluation; one seed, one checkpoint per donor, no significance claims. Nothing was retrained, no model was run, and no split, checkpoint or stored score was changed. Raw images under `~/Data/NextBrain` were opened read-only.

## Two things in the request that did not match the repo

1. **There is no 1,000-epoch 5-donor NextBrain run.** The NextBrain folds were trained for 100 epochs (50 constant, 50 linear decay) and scored at the best-validation checkpoint (epochs 53, 3, 3, 4, 17 for folds 1-5; `results/epoch_table.csv`). The only 1,000-epoch run in the repo is a ds003590 extension (one seed; `runs/dataset2_seed20261111_ext`). `EXTENSION_PLAN.md` proposed a NextBrain fold 1 extension but no such output exists. So this diagnosis uses the 100-epoch table, and it cannot say whether longer NextBrain training would change any entry.
2. **The 4 outliers are not named anywhere**, and `outlier_report.md` says the same. I used a stated rule: rank every block of every fold by the leave-one-out z of its Pix2Pix block-mean L1 (rule R6 in `outlier_report.md`; reproduces its z values) and take the top 4. The fifth block (P57-16/12, z +2.84) is within 0.1 z of the fourth (P57-16/25, +2.92), so the fourth slot is not a sharp cut. If you meant different entries, `block_scores_all.csv` has every block, both arms, all five folds.

## The four entries (`outliers.csv`)

| # | donor (case, fold) | block | slices | Pix2Pix L1 / SSIM / PSNR | lookup L1 | donor median L1 (P2P / lookup) | in excluded set? |
|---|---|---|---|---|---|---|---|
| 1 | EX9-19 (Case 5, fold 5) | 48 | 34 | 0.491 / 0.057 / 4.80 | 0.443 | 0.129 / 0.185 | yes, Case 5 block 48 |
| 2 | P85-18 (Case 4, fold 4) | 28 | 38 | 0.424 / 0.045 / 6.31 | 0.526 | 0.152 / 0.156 | yes, Case 4 block 28 |
| 3 | P58-16 (Case 3, fold 3) | 28 | 38 | 0.215 / 0.226 / 10.88 | 0.190 | 0.134 / 0.122 | no |
| 4 | P57-16 (Case 1, fold 1) | 25 | 38 | 0.247 / 0.172 / 9.68 | 0.228 | 0.142 / 0.142 | no |

Pix2Pix block L1 is 3.8x, 2.8x, 1.6x and 1.7x the donor median. The lookup baseline (a non-learned gray-level map fit on training donors) fails on the same four blocks (L1 2.4x, 3.4x, 1.6x, 1.6x its donor median; lookup z +6.8, +11.2, +3.5, +2.1). Blocks 1 and 2 are excluded from training and validation by design (`configs/nextbrain_fold*_he.json`, `exclude_blocks`) but kept in the test set: fold 4's protocol-primary row excludes block 28, while fold 5's protocol-primary row includes block 48 (excluding it is a supplementary row).

## Registration and intensity statistics, block vs donor median (`outliers.csv`, `block_image_stats.csv`)

Registration is **not measured** in this repo (no landmarks or transforms; the source README gives no error figure). These are proxies on the harness grid, defined in `scripts/outlier_block_image_stats.py`. "Robust z" = (block - donor median) / (1.4826 x MAD) across the donor's blocks.

| statistic | EX9-19/48 | donor med | P85-18/28 | donor med | P58-16/28 | donor med | P57-16/25 | donor med |
|---|---|---|---|---|---|---|---|---|
| raw canvas mismatch, MRI vs H&E (px) | 760 | 0 | 608 | 0 | 0 | 0 | 0 | 0 |
| mask IoU (MRI>0 vs H&E tissue) | 0.12 | 0.86 | 0.02 | 0.83 | 0.73 | 0.83 | 0.87 | 0.84 |
| robust z of IoU | -16.7 | | -14.1 | | -3.2 | | +0.9 | |
| MRI-mask pixels with no H&E tissue | 0.87 | 0.03 | 0.86 | 0.07 | 0.13 | 0.05 | 0.05 | 0.05 |
| mask centroid offset (256-grid px) | 24.8 | 2.2 | 62.8 | 4.1 | 9.1 | 4.2 | 1.4 | 3.0 |
| r(MRI gray, H&E luminance) | -0.01 | 0.26 | -0.33 | 0.44 | 0.25 | 0.32 | 0.24 | 0.48 |
| MRI mean gray in mask | 88.8 | 101.4 | 161.7 | 170.1 | 136.8 | 116.8 | 169.9 | 170.5 |
| H&E luminance in MRI mask | 17.5 | 131.8 | 8.7 | 109.1 | 86.7 | 114.7 | 83.5 | 116.3 |
| robust z of H&E luminance | -9.9 | | -6.4 | | -3.4 | | -2.3 | |

A single mid-block slice per block was also looked at (scratch only, not saved; n=1, not a measurement): in blocks 1 and 2 the MRI and H&E show different parts of the field of view; in blocks 3 and 4 they overlap well but the H&E is darker, with fine folded structure, unlike the smooth pale blocks of the same donors. Anatomy of those blocks is UNVERIFIED.

Within-donor Spearman rho between a statistic and Pix2Pix block L1 (`outlier_context_spearman.csv`, 40-48 blocks per donor) is strongest for H&E luminance (P85-18 -0.91, P58-16 -0.89, P57-16 -0.23, EX9-19 -0.18) and for mask IoU (EX9-19 -0.59, P85-18 -0.63, P58-16 -0.67, P57-16 -0.34). Darker H&E and poorer mask overlap both go with higher error across blocks, and they are correlated with each other, so these two cannot be separated here.

## Ranked likely causes

**Entries 1 and 2 (EX9-19/48, P85-18/28; in the excluded set).**
1. **Dataset defect, entangled with a preprocessing assumption (most likely, high confidence that the pair is not a valid pixel-wise pair).** The source MRI and H&E canvases differ by 760 and 608 px, mask overlap is 0.12 and 0.02 against about 0.85 for typical blocks, and 86-87% of the MRI tissue mask has no H&E tissue under it. The resize rule (MRI onto the H&E grid, then scale and pad) assumes the two cover the same field of view, which is false here, so no resizing can fix it. Whether the mismatch was shipped in the source files or arises in how those blocks were registered upstream is UNVERIFIED.
2. **Preprocessing / registration error.** Same evidence; ranked second only because the defect is visible in the raw file sizes before any of our processing. I cannot separate it from rank 1.
3. **Model failure (least likely).** The non-learned lookup fails by a similar or larger margin (L1 0.443 and 0.526), and these blocks were never in training or validation. Pix2Pix is worse than the lookup on block 48 (+0.047) and better on block 28 (-0.10), which is not a consistent model signal.

**Entries 3 and 4 (P58-16/28, P57-16/25; not excluded).**
1. **Dataset / tissue property (most likely, medium confidence).** Both arms rise together (Pix2Pix 1.6x and 1.7x the donor median, lookup 1.6x and 1.6x), H&E is darker than the donor's typical block (robust z -3.4, -2.3), and across blocks error tracks H&E luminance in P58-16 (rho -0.89). The Pix2Pix/lookup L1 ratio (1.13, 1.08) is close to each donor's median ratio (1.09, 0.98), so the model is not failing specifically here.
2. **Mild registration or mask mismatch (possible for P58-16/28 only).** Its mask IoU is low (0.73 vs 0.83, robust z -3.2) and the centroid offset is 9 px vs 4. For P57-16/25 mask overlap is normal (0.87), so this does not explain that entry.
3. **Model failure (least likely, but not excluded).** The checkpoints are early (fold 3 epoch 3, fold 1 epoch 53) and there is one seed, so under-training cannot be separated from a hard block. No longer-training evidence exists for NextBrain.

## Effect on the headline numbers (existing rows in `results/eval_table.csv`)

Dropping the excluded block changes fold 4 Pix2Pix L1 from 0.1593 to 0.1487 and fold 5 from 0.1541 to 0.1431 (lookup: 0.1701 to 0.1560 and 0.2084 to 0.2007). The two non-excluded entries are one block each in folds with 40+ blocks and are not removed anywhere.

## Limits

- Image statistics are proxies. The H&E tissue mask is a fixed color/brightness threshold, not validated. Neither a registration error nor its absence is demonstrated.
- Test images of the four donors were read for this analysis (post hoc; no score or checkpoint was touched).
- Selection of the 4 blocks follows one rule I chose; the fourth slot is nearly tied with the fifth.
- Block order along the specimen is UNVERIFIED (block numbers are labels).

## Files

`outliers.csv` (the 4 entries, scores, block value, donor median, robust z for 12 statistics), `block_scores_all.csv` (every block, both arms, 5 folds, LOO z), `block_image_stats.csv` (per-block image statistics for the four donors), `outlier_context_spearman.csv`. Scripts: `scripts/outlier_block_scores.py`, `scripts/outlier_block_image_stats.py`, `scripts/outlier_diagnosis.py`.
