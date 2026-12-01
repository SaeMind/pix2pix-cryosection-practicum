# History rewrite, 2026-12-01

`git filter-repo --invert-paths` removed from all local branches and tags: `outputs/figures_fold3/` (18 NextBrain-derived PNGs) and `outputs/closeout/panels_windowed/fold{1..5}_panels_windowed.png`.
Done on a clone, then applied to this working copy. **Not pushed**: `private-origin` still holds the old history and the old `v1.0`. A pre-rewrite backup bundle is kept outside the repository (`../pytorch-CycleGAN-and-pix2pix_pre_rewrite_20261201.bundle`; it contains the removed images).
filter-repo also strips GPG signatures, so 486 of 616 commits changed SHA (all commits that descend from a signed one), not only those touching the removed paths. Full map: `HISTORY_REWRITE_COMMIT_MAP.txt` (old, new).

| ref | old | new |
|---|---|---|
| master | 5ddaa9a | cc3bb9c |
| nextbrain-fold3-oct30 | 129706e | 1b2bfc0 |
| lab-upload-clean | 109ad53 | 109ad53 (unchanged) |
| tag v1.0 (commit) | 129706e | 1b2bfc0 |
| tag nextbrain-2d-v1 (commit) | 7016795 | 0ed7221 |
| tag 2d-eval-v1 (commit) | 1c1b12e | 2d46930 |
| commit bd93c4e (fold 3 scripts, first commit with the images) | bd93c4e | d5e1f41 |
| commit eeaa5b9 (fold 5 protocol commit) | eeaa5b9 | 19ed9b8 |
| commit b2bd14f (extension trainer) | b2bd14f | 183f2b9 |

## Commit ids updated in prose
README.md, STATUS.md, audit_2d.md, checks_nov19.md, number_audit.md, number_audit_v2.md, verify_tags.md, DEVIATIONS_FOLD5.md: every cited old commit id was replaced with its new id (66 occurrences, same abbreviation length). Dates and times in those documents are unchanged and still correct (commit timestamps are preserved).

## Deliberately NOT edited (hash-locked; editing would break their recorded SHA-256)
`LOCK_HASHES.txt` and `PROTOCOL_FOLD5.md` (cite protocol commit `eeaa5b9383f41f27fe22114a561bdafb9404728d`, now `19ed9b8...`), `MANIFEST_SHA256.txt`, `outputs/nextbrain_fold5_he/score_best.json` and `score_final.json` (record `protocol_commit` and `head_commit` of the scoring run). Read the old ids in these files through `HISTORY_REWRITE_COMMIT_MAP.txt`. Consequence: `score_fold.py` guard (f), "protocol commit is an ancestor of HEAD", would refuse a fold 5 re-score on this history; fold 5 is already scored and its once-only sentinel exists, so this only matters if someone tries to score again.
Code and tests that mention `protocol_commit` as a field name (`score_fold.py`, `schema_adapter.py`, `tests/`) contain no commit ids and are unchanged.
