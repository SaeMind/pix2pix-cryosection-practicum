# Sensitivity: slices with MRI-mask / tissue overlap > 0.5

Post hoc, exploratory. Stored per-slice scores only (same populations, checkpoints and seed-averaging as `results/final/final_table_*.csv`); no training, inference or re-scoring. The overlap itself was computed from the images (`scripts/sensitivity_overlap.py`, read-only). Retrospective multi-dataset evaluation; descriptive, no significance claims. The 0.5 threshold is a judgment.

**Overlap definition (my choice; the request did not define it).** On the 256 x 256 scoring grid: IoU between the input mask (input > 0, the mask NextBrain is scored on) and a tissue mask. Tissue mask: NextBrain = H&E non-background by a fixed color/brightness threshold (not validated); ds003590 and Ahead = target > 0 (their scoring mask). The tissue definitions are therefore not equivalent across datasets. A second variant, the share of the input mask lying on tissue, is in the CSVs (`variant = mri_on_tissue`).

## Slices excluded (IoU <= 0.5)

| dataset | slices | excluded | kept | L1 Pix2Pix all -> kept | L1 lookup all -> kept | Pix2Pix vs lookup ordering |
|---|---|---|---|---|---|---|
| NextBrain (5 donors, protocol population) | 5,034 | 315 | 4,719 | 0.1431 -> 0.1313 | 0.1554 -> 0.1460 | unchanged |
| ds003590 (1 subject) | 92 | 0 | 92 | 0.0951 | 0.0755 | unchanged (nothing excluded) |
| Ahead (2 donors) | 743 | 32 | 711 | 0.2078 -> 0.2082 | 0.2476 -> 0.2504 | unchanged |

Variant `mri_on_tissue`: excluded 97 / 0 / 16 slices; ordering unchanged. Per unit (IoU variant), excluded: NextBrain folds 1-5 = 73, 39, 71, 66 (fold 4 protocol population), 66; Ahead A / B = 14 / 18. No per-unit ordering changed on any of L1, SSIM, PSNR. "Ordering" = which arm is better on each metric (lower L1; higher SSIM, PSNR) for the pooled dataset and for each unit, before vs after.

What the ordering is, in both cases: NextBrain pooled Pix2Pix has lower L1 than the lookup but also lower SSIM and PSNR; ds003590 the lookup is better on all three; Ahead Pix2Pix is better on all three. NextBrain per unit stays mixed (fold 3 lookup better on L1: 0.1263 vs 0.1136 kept; folds 1, 2, 4, 5 Pix2Pix lower, fold 1 by only 0.002 kept).

## Caveats
- Fold 5 includes the flagged block EX9-19/48 in the protocol population; all 34 of its slices fail the overlap test, so 34 of fold 5's 66 exclusions are that block. Fold 4 already omits P85-18/28.
- Removing low-overlap slices lowers NextBrain L1 for both arms, as expected; it does not show the model is better, because the exclusion rule uses the images and not the model.
- Not comparable across datasets (different masks and tissue definitions). ds003590 is one subject (within-subject, not generalisable).

Files: `slice_overlap.csv` (per slice), `sensitivity_per_dataset.csv`, `sensitivity_per_unit.csv`. Reproduce: `scripts/sensitivity_overlap.py` then `scripts/sensitivity_masked.py` (project env).
