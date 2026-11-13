# NextBrain: which population is primary for each fold (basis note)

Written 2026-11-12. Retrospective multi-dataset evaluation; one held-out donor per fold, one seed; descriptive only, no significance claim, no clinical validation. Post hoc, unlocked note. No re-scoring and no training; computed from stored per-slice values (`paired_diff_tables/long_all.csv`) by `scripts/nextbrain_basis_sensitivity.py`; tables in `outputs/closeout/average_row_protocol_basis.md` (`average_row.md` is unchanged).

## The conflict
- `outputs/nextbrain_analysis_addendum2.md` (hash in `out/r4m_audit/LOCK_HASHES.txt`, 2026-10-30): the 72 flagged records (P85-18/28: 38; EX9-19/48: 34) are excluded from training and validation; test sets keep all complete triplets; "Every test metric is reported two ways: excluding the 72 flagged records (primary) and including them (secondary)." `outputs/nextbrain_eval_addendum3.md` line 11 repeats this. Read literally, the excluding basis is primary in every fold, including fold 5 (1,043 slices, 47 blocks).
- `PROTOCOL_FOLD5.md` (hash in `LOCK_HASHES.txt`, written 2026-11-05, before any fold 5 scoring): the test set is whole, including EX9-19/48; "The whole test set (including EX9-19/48) is the primary population; in fold 4 the primary table excluded 38 flagged test slices. Folds 1-3 had no flagged test records" (section 6, item 1); primary endpoint = mean over all test slices of the whole set; excluding EX9-19/48 is a "descriptive supplement, not an endpoint" (section 5).
- The two documents therefore disagree on fold 5's primary population. `PROTOCOL_FOLD5.md` lists the whole-test-set choice under "Differences from folds 1-4 (declared before scoring)" but does not say that it supersedes addendum 2 (not found in the file).

## Decision
Each fold follows its governing document: folds 1-3 whole (no flagged test records, so both bases are identical); fold 4 excluding the 38 flagged records of P85-18/28 (956 records, 40 blocks; addendum 2, addendum 3 and `PROTOCOL_FOLD5.md` item 1 agree); fold 5 whole (1,077 slices, 48 blocks; `PROTOCOL_FOLD5.md`, the fold-specific protocol for the held-out donor it scores). Both fold 5 populations are reported everywhere. The earlier `average_row.md` and the interval in `paired_diff.md` use the all-whole basis; that was a basis choice for those files, not the protocol basis for fold 4.

## Sensitivity (donor-level paired L1 difference, Pix2Pix best-validation minus lookup; mean of donor means, 95% CI from the two-stage bootstrap of `paired_diff.py`, 10,000 resamples, seed 12345)
| basis | folds | 5-donor mean L1 Pix2Pix / lookup / mean image | donor mean d | 95% CI |
|---|---|---|---|---|
| protocol | 1-3 whole, 4 excluding (956), 5 whole (1,077) | 0.1428 / 0.1547 / 0.2733 | -0.0118 | [-0.0347, +0.0055] |
| all whole | all whole (fold 4: 994) | 0.1449 / 0.1575 / 0.2722 | -0.0126 | [-0.0350, +0.0049] |
| all excluding flagged | fold 4: 956; fold 5: 1,043 (47 blocks) | 0.1406 / 0.1531 / 0.2735 | -0.0125 | [-0.0366, +0.0055] |

The earlier interval [-0.0350, +0.0049] used the **all-whole** basis. The whole and excluding rows reproduce `paired_diff.md` to four decimals. On all three bases the interval includes zero and the fold signs are unchanged (fold 3 positive, the others negative); the basis moves the donor mean by at most 0.0008 and the interval ends by at most 0.0016. Five donors, one seed: no significance claim.

## Limits
- All rows are exploratory / post hoc except the fold 5 whole-test best-validation L1 comparison against the lookup, as already labelled in `paired_diff.md`.
- The excluding basis for fold 5 removes one block (34 slices); the flagged blocks were excluded from training and validation by design (addendum 2).
