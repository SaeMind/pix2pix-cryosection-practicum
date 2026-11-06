# Milestone close-out checklist

| # | item | result | evidence | detail |
|---|---|---|---|---|
| 1 | 5 folds trained to epoch 100 | **PASS** | `outputs/nextbrain_fold1_he/history.csv`<br>`outputs/nextbrain_fold1_he/TRAINING_DONE`<br>`outputs/nextbrain_fold2_he/history.csv`<br>`outputs/nextbrain_fold2_he/TRAINING_DONE`<br>`outputs/nextbrain_fold3_he/history.csv`<br>`outputs/nextbrain_fold3_he/TRAINING_DONE`<br>`outputs/nextbrain_fold4_he/history.csv`<br>`outputs/nextbrain_fold4_he/TRAINING_DONE`<br>`outputs/nextbrain_fold5_he/history.csv`<br>`runs/fold5/TRAINING_DONE` | fold 1: last epoch 100, TRAINING_DONE yes; fold 2: last epoch 100, TRAINING_DONE yes; fold 3: last epoch 100, TRAINING_DONE yes; fold 4: last epoch 100, TRAINING_DONE yes; fold 5: last epoch 100, TRAINING_DONE yes |
| 2 | fold 5 scored once per checkpoint (best, final) | **PASS** | `outputs/nextbrain_fold5_he/score_best.json`<br>`outputs/nextbrain_fold5_he/.scored_best`<br>`outputs/nextbrain_fold5_he/score_final.json`<br>`outputs/nextbrain_fold5_he/.scored_final` | best: score file yes, once-only sentinel yes; final: score file yes, once-only sentinel yes |
| 3 | consolidated results table | **PASS** | `outputs/closeout/results_consolidated.csv`<br>`outputs/closeout/results_consolidated.md` | 117 rows, 0 PENDING, 9 CONFIRMATORY |
| 4 | validation-curve figure (png + pdf) | **PASS** | `outputs/closeout/val_curves_5folds.png`<br>`outputs/closeout/val_curves_5folds.pdf` | present |
| 5 | sha256 manifest verifies | **PASS** | `MANIFEST_SHA256.txt` | 78 entries, 3 MISSING patterns (0 required: []), 0 failing re-hash |
| 6 | git tag at HEAD | **PASS** | `git tag --points-at HEAD` | tags: ['nextbrain-2d-v1'] |

6/6 PASS.
