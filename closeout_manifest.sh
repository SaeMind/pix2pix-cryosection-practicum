#!/bin/bash
# closeout_manifest.sh: write MANIFEST_SHA256.txt (configs, splits, locks, logs, results, figures, a pip freeze, checkpoints with sizes and hashes).
# usage: nice -n 19 bash closeout_manifest.sh [ROOT=.]      env: PY (default pix2pix_env/bin/python), OUT (default MANIFEST_SHA256.txt), FREEZE (default outputs/closeout/pip_freeze.txt)
# Lines of the form "<sha256>  <path>" are `shasum -a 256 -c` compatible. Patterns with no match are written as "MISSING  <pattern>" (e.g. fold 5 results before scoring); never an error.
# Run it only when the files exist and the protocol allows reading fold 5 outputs; it hashes bytes only, it displays no metric.
set -u
cd "${1:-.}" || exit 1
PY="${PY:-pix2pix_env/bin/python}"; OUT="${OUT:-MANIFEST_SHA256.txt}"; FREEZE="${FREEZE:-outputs/closeout/pip_freeze.txt}"
list() { local pat f m; for pat in "$@"; do m=0; for f in $pat; do if [ -f "$f" ]; then echo "$(shasum -a 256 "$f" | awk '{print $1}')  $f"; m=1; fi; done; [ $m = 0 ] && echo "MISSING  $pat"; done; return 0; }
mkdir -p "$(dirname "$FREEZE")"
if "$PY" -m pip freeze > "$FREEZE" 2>/dev/null; then :; else echo "pip freeze failed with PY=$PY" > "$FREEZE"; fi
{
  echo "# MANIFEST_SHA256.txt generated $(date -u +%FT%TZ) in $(pwd)"
  echo "# git HEAD: $(git rev-parse HEAD 2>/dev/null || echo none)"
  echo; echo "## configs";     list "configs/*.json"
  echo; echo "## splits";      list "splits/*.json"
  echo; echo "## locks";       list LOCK_HASHES.txt PROTOCOL_FOLD5.md folds1-4_sha256.txt score_fold.py scripts/eval_nextbrain_test_fold.py
  echo; echo "## logs";        for k in 1 2 3 4 5; do list "outputs/nextbrain_fold${k}_he/train.log" "outputs/nextbrain_fold${k}_he/eval.log" "outputs/nextbrain_fold${k}_he/history.csv"; done; list "runs/fold5/train.log" outputs/queue.log
  echo; echo "## results";     for k in 1 2 3 4; do list "outputs/nextbrain_fold${k}_he/results.json" "outputs/nextbrain_fold${k}_he/results.md"; done; list outputs/nextbrain_fold3_he/baseline_per_slice.json "outputs/recompute_baselines/*.json" outputs/nextbrain_fold5_he/score_best.json outputs/nextbrain_fold5_he/score_final.json outputs/closeout/results_consolidated.csv outputs/closeout/results_consolidated.md
  echo; echo "## figures";     list "outputs/closeout/*.png" "outputs/closeout/*.pdf" "outputs/figures_fold3/*.png"
  echo; echo "## environment"; list "$FREEZE"
  echo; echo "## checkpoints (sha256  path)"; list "outputs/nextbrain_fold*_he/ckpt_*.pt" "runs/fold*/ckpt*.pt"
  echo; echo "## checkpoint sizes (bytes  path)"
  for f in outputs/nextbrain_fold*_he/ckpt_*.pt runs/fold*/ckpt*.pt; do [ -f "$f" ] && echo "$(stat -f %z "$f")  $f"; done
  echo
} > "$OUT"
echo "wrote $OUT: $(grep -c -E '^[0-9a-f]{64}  ' "$OUT") hashed files, $(grep -c '^MISSING' "$OUT") MISSING patterns"
