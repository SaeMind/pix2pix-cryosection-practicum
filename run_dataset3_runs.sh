#!/bin/bash
# Dataset #3 protocol training runs, sequential: folds A and B x seeds 20261115, 20261116, 20261117 (6 runs, 100 epochs each).
# Training only: this runner contains no evaluation call (no test-donor target is loaded; no test slice is scored).
# Skips a run whose TRAINING_DONE exists; stops (non-zero) if a run directory exists without it (a partial run is never overwritten or resumed).
# launch: nohup caffeinate -dimsu nice -n 19 bash run_dataset3_runs.sh > runs/dataset3_runs_launch.log 2>&1 &
cd "$(dirname "$0")" || exit 1
PY=pix2pix_env/bin/python
ts() { date -u +%FT%TZ; }
echo "$(ts) runner start"
for SEED in 20261115 20261116 20261117; do
  for FOLD in A B; do
    OUT="runs/dataset3_fold${FOLD}_seed${SEED}"
    if [ -f "$OUT/TRAINING_DONE" ]; then echo "$(ts) skip $OUT (TRAINING_DONE exists)"; continue; fi
    if [ -e "$OUT" ] && [ -n "$(ls -A "$OUT" 2>/dev/null)" ]; then echo "$(ts) STOP: $OUT exists without TRAINING_DONE (partial run); refusing to overwrite"; exit 3; fi
    echo "$(ts) start fold $FOLD seed $SEED -> $OUT"
    "$PY" -I scripts/dataset3_train.py --fold "$FOLD" --seed "$SEED" --epochs 100 --out "$OUT" || { echo "$(ts) FAILED fold $FOLD seed $SEED (exit $?)"; exit 4; }
    echo "$(ts) finished fold $FOLD seed $SEED"
  done
done
echo "$(ts) runner done: all 6 runs finished"
