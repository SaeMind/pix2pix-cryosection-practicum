#!/usr/bin/env bash
# Dataset #2: three training seeds, sequential, 100 epochs each. Training only; this script never calls any scorer.
# Per seed N: runs/dataset2_seed{N}/{train.log,history.csv,ckpt_best.pt,ckpt_final.pt,TRAINING_DONE}.
# Launch: caffeinate -dimsu bash run_dataset2_seeds.sh
set -u
cd "$(dirname "$0")"
PY=.venv/bin/python
for SEED in 20261111 20261112 20261113; do
  D=runs/dataset2_seed${SEED}
  if [ -f "$D/TRAINING_DONE" ]; then echo "seed $SEED already done; skipping"; continue; fi
  if [ -e "$D/history.csv" ]; then echo "seed $SEED: $D holds a partial run; refusing to overwrite (remove it deliberately)"; exit 1; fi
  mkdir -p "$D"
  echo "$(date -u +%FT%TZ) start seed $SEED"
  if $PY scripts/dataset2_train.py --seed "$SEED" --epochs 100 --out "$D" >> "$D/train.log" 2>&1; then
    date -u +%FT%TZ > "$D/TRAINING_DONE"; echo "$(date -u +%FT%TZ) done seed $SEED"
  else
    echo "$(date -u +%FT%TZ) seed $SEED FAILED (see $D/train.log); stopping"; exit 1
  fi
done
