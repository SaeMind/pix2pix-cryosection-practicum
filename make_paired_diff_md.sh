#!/bin/bash
# Regenerates paired_diff_tables/*.md|json and paired_diff.md from paired_diff_tables/long_*.csv (post hoc, unlocked). Statistics come only from paired_diff.py.
cd "$(dirname "$0")" || exit 1
PY=pix2pix_env/bin/python; T=paired_diff_tables
$PY -W ignore paired_diff.py --table $T/long_all.csv --checkpoint best --comparator gray_level_LUT --json $T/best_LUT.json > $T/best_LUT.md
$PY -W ignore paired_diff.py --table $T/long_all.csv --checkpoint best --comparator mean_train_target --json $T/best_meantarget.json > $T/best_meantarget.md
$PY -W ignore paired_diff.py --table $T/long_fold5_final.csv --checkpoint final --comparator gray_level_LUT --json $T/fold5_final_LUT.json > $T/fold5_final_LUT.md
$PY -W ignore paired_diff.py --table $T/long_fold5_final.csv --checkpoint final --comparator mean_train_target --json $T/fold5_final_meantarget.json > $T/fold5_final_meantarget.md
{
cat <<'HDR'
# P6: 5-fold paired statistics (Pix2Pix minus comparator, L1)

Retrospective multi-dataset evaluation. Post hoc, unlocked analysis (schema_adapter.py, paired_diff.py; K = 5 held-out donors, one per fold). No significance claim and no clinical-validation claim is made.

## Labels

- **Confirmatory:** fold 5, whole test set, L1 vs gray_level_LUT, best-validation checkpoint (PROTOCOL_FOLD5.md primary). Only this row.
- **Exploratory / post hoc:** folds 1-4 and every pooled row.
- **Pre-registered secondary/supplement:** other fold 5 rows (excluding-flagged population, final-epoch checkpoint, mean-target comparator).
- **n donors = 5.** The donor-level Wilcoxon cannot go below p = 2/2^5 = 0.0625, so it cannot reach 0.05. Per-slice Wilcoxon p values are a sensitivity check only (adjacent slices are correlated; anti-conservative).
- Reading wording is comparator-specific: "than the gray-level lookup" in lookup tables, "than the mean-target baseline" in mean-target tables.

## Provenance and checks

- Folds 1-4 results files: `shasum -a 256 -c folds1-4_sha256.txt` all OK.
- Recomputed baselines (sha256 in `recompute_sha256.txt`) match the expected hashes for folds 1, 2, 4. Fold 3 uses `outputs/nextbrain_fold3_he/baseline_per_slice.json`; fold 5 baselines come from score_best.json / score_final.json.
- Alignment: per_slice_ids identical and in the same order for folds 1-4 (baseline vs Pix2Pix); flagged counts equal stored n_test_flagged (0, 0, 0, 38; fold 5: 34); flagged_mask agrees where present (fold 3 file has none; flagged derived from block names).
- Long-form tables and JSON are in `paired_diff_tables/`.

# 1. PRIMARY: best-validation checkpoint, comparator gray_level_LUT

HDR
sed -e '1,/^$/d' $T/best_LUT.md | sed 's/^## /### /'
echo; echo "# 2. SECONDARY: best-validation checkpoint, comparator mean training target"; echo
sed -e '1,/^$/d' $T/best_meantarget.md | sed 's/^## /### /'
echo; echo "# 3. Fold 5 final-epoch checkpoint (score_final.json), pre-registered secondary, fold 5 only (no pooling)"; echo; echo "## 3a. comparator gray_level_LUT"; echo
sed -e '1,/^$/d' $T/fold5_final_LUT.md | sed 's/^## /### /'
echo; echo "## 3b. comparator mean training target"; echo
sed -e '1,/^$/d' $T/fold5_final_meantarget.md | sed 's/^## /### /'
cat <<'LIM'

# Limitations

Each fold holds out one donor, so the five folds are five donors, not five independent samples of a population; K = 5 limits every pooled interval and the donor-level Wilcoxon (minimum p = 0.0625). Adjacent slices within a block are correlated, so slice-level Wilcoxon p values are anti-conservative and the block bootstrap is the primary interval. Fold 5 resumed training from epoch 26 (best-validation epoch 17 predates the resume point). The fold 4 and fold 5 primaries differ in population: fold 4's stored primary excludes flagged blocks, while the fold 5 primary is the whole test set (both populations are shown here for every fold). Best-validation epochs are early (53, 3, 3, 4, 17 for folds 1-5), so the best-validation checkpoints are lightly trained models selected on validation L1. Per-fold directions are heterogeneous (fold 3 is above the lookup, folds 2, 4 and 5 below, fold 1 no difference detected). Fold 3 flagged-block status was derived from block names because its baseline file has no flagged_mask. No significance claim and no clinical-validation claim is made.
LIM
} > paired_diff.md
