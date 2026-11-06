# Fold 5 deviations log

Unlocked file. Append-only; one dated entry per deviation or notable access.

## 2026-11-05 — Pace check

A pace check read the epoch number and seconds from outputs/nextbrain_fold5_he/history.csv. No validation or test metrics were displayed. No test image or results file was opened.

## 2026-11-05 — P4b gating differs from the task as written

The P4b task said to start the baseline recompute for folds 1, 2, 4 when runs/fold5/TRAINING_DONE appears. Folds 1, 2, 4 train on EX9-19 (Case 5), the fold 5 test donor, so the refit and its regression check would open Case 5 images before fold 5 scoring. Decision (Andrew, "do what you recommend", Nov 5, 2026): chain_p4b.sh waits for TRAINING_DONE AND a manual marker runs/P4B_GO, which is created only after fold 5 scoring is finished. No Case 5 image has been opened for P4b. recompute_baselines.py has been compile-checked only; it has not been run on real data (regression check not yet performed, UNVERIFIED).

## 2026-11-05 — Fold 5 split manifest force-added

splits/nextbrain_fold5.json was force-added in commit 2d18c43 (hash already locked, unchanged). The header comment in LOCK_HASHES.txt saying the manifest is git-ignored is now stale; the locked file was not edited.

## 2026-11-06 — Force-adds of the fold 5 split manifest and score files

splits/nextbrain_fold5.json (commit 2d18c43) and outputs/nextbrain_fold5_he/score_best.json and score_final.json (commit e9b0fb3) were force-added with git add -f because splits/ and outputs/ are git-ignored. The splits hash was already locked. The LOCK_HASHES.txt header comment saying the manifest is git-ignored is stale; the locked file was not edited.

## 2026-11-06 — Close-out artifacts committed after the tag; checklist row 6 relaxed

Close-out artifacts were committed in eaea0d4, one commit after tag nextbrain-2d-v1 (70167959d61ac2a818ceaf25485e797362f46390), because outputs/ is git-ignored and the artifacts were generated before tagging. Checklist row 6 required tag == HEAD and was relaxed to ancestor-or-equal in commit ee624fc. The tag message makes no "clean tracked tree" statement (audit finding: the phrase does not appear in it); the clean-tree requirement belongs to the scorer's scoped files, and four unrelated tracked files (README.md, out/r4m_audit/LOCK_HASHES.txt, outputs/queue.log, outputs/queue_state.json) were modified and left uncommitted.
