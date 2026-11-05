#!/bin/bash
# P4b chain: recompute per-slice baselines for folds 1, 2, 4 (POST HOC).
# Gate 1: runs/fold5/TRAINING_DONE exists (only its EXISTENCE is checked; no other fold 5 file is read, listed or created).
# Gate 2: runs/P4B_GO exists. Create it yourself (touch runs/P4B_GO) only AFTER fold 5 scoring is finished, because the refit for folds 1, 2, 4
#         trains on EX9-19 (Case 5), which is fold 5's test donor, and must not open those images before fold 5 scoring.
# usage (from the repo root): nohup caffeinate -dimsu bash chain_p4b.sh > /dev/null 2>&1 &
cd "$(dirname "$0")" || exit 1
LOG=runs/chain_p4b.log
echo "$(date -u +%FT%TZ) chain_p4b: waiting for runs/fold5/TRAINING_DONE and runs/P4B_GO" >> "$LOG"
while [ ! -e runs/fold5/TRAINING_DONE ] || [ ! -e runs/P4B_GO ]; do sleep 60; done
echo "$(date -u +%FT%TZ) chain_p4b: both gates open; starting recompute_baselines.py (nice -n 19, CPU)" >> "$LOG"
nice -n 19 pix2pix_env/bin/python -W ignore recompute_baselines.py --folds 1 2 4 >> "$LOG" 2>&1
echo "$(date -u +%FT%TZ) chain_p4b: recompute_baselines.py exit code $?" >> "$LOG"
