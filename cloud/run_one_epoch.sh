#!/usr/bin/env bash
# One-epoch test of the 3D Pix2Pix model on a rented GPU. NOT RUN: written only (declared before 3D training). Read cloud/ONE_EPOCH_TEST.md first.
#   locally:   bash cloud/run_one_epoch.sh push USER@HOST [FOLD=A]      # copies code + the training donor's R2*/thionin only (never the test donor's thionin)
#   on remote: bash cloud/run_one_epoch.sh run  [FOLD=A]                # env, checksum, tests, CUDA benchmark, then the one-epoch trainer if it exists
set -euo pipefail
MODE="${1:?mode: push|run}"; FOLD="${3:-${2:-A}}"
case "$FOLD" in A) DONOR=122017;; B) DONOR=152017;; *) echo "FOLD must be A or B"; exit 2;; esac   # training donor of the fold (splits/dataset3_split.json)
AHEAD_LOCAL="$HOME/practicum_data/ahead"; REMOTE_DIR='~/p3d'
FILES=("mni_${DONOR}/Ahead_brain_${DONOR}_MRI-quantitative-R2star-mni2009b.nii.gz" "mni_${DONOR}/Ahead_brain_${DONOR}_thionin-mni2009b.nii.gz")
if [ "$MODE" = push ]; then
  HOST="${2:?USER@HOST}"; FOLD="${3:-A}"; case "$FOLD" in A) DONOR=122017;; B) DONOR=152017;; esac
  FILES=("mni_${DONOR}/Ahead_brain_${DONOR}_MRI-quantitative-R2star-mni2009b.nii.gz" "mni_${DONOR}/Ahead_brain_${DONOR}_thionin-mni2009b.nii.gz")
  ssh "$HOST" "mkdir -p $REMOTE_DIR/data/ahead/mni_${DONOR}"
  for f in "${FILES[@]}"; do rsync -avP "$AHEAD_LOCAL/$f" "$HOST:$REMOTE_DIR/data/ahead/$f"; done
  grep -F -e "mni_${DONOR}/" "$AHEAD_LOCAL/SHA256SUMS.txt" | grep -e R2star -e thionin > /tmp/ahead_sums_${DONOR}.txt
  rsync -avP /tmp/ahead_sums_${DONOR}.txt "$HOST:$REMOTE_DIR/data/ahead/SHA256SUMS.txt"
  rsync -avP --exclude '.git' --exclude 'runs' --exclude 'outputs' --exclude 'pix2pix_env' --exclude '__pycache__' ./mpbench ./mpbench3d ./models ./scripts ./tests ./configs ./splits ./cloud ./LOCK_HASHES.txt ./PROTOCOL_DATASET3*.md "$HOST:$REMOTE_DIR/"
  echo "pushed fold $FOLD training donor $DONOR only; now: ssh $HOST 'cd $REMOTE_DIR && bash cloud/run_one_epoch.sh run $FOLD'"; exit 0
fi
[ "$MODE" = run ] || { echo "mode must be push or run"; exit 2; }
cd "$(dirname "$0")/.."; ts() { date -u +%FT%TZ; }; echo "$(ts) start on $(hostname)"; nvidia-smi --query-gpu=name,memory.total,driver_version --format=csv
# 1. environment (pins from `pip freeze` of pix2pix_env; torch/torchvision come from the CUDA wheel index, the rest from cloud/requirements_pinned.txt)
python3 -m venv .venv && . .venv/bin/activate && pip install -q --upgrade pip
pip install -q torch==2.4.0 torchvision==0.19.0 --index-url https://download.pytorch.org/whl/cu121      # check the CUDA version of the image; adjust the index (cu118/cu124) if needed
grep -E '^(numpy|nibabel|scikit-image|pillow|scipy|pytest)==' cloud/requirements_pinned.txt | xargs pip install -q
python - <<'PY'
import torch; print("torch", torch.__version__, "cuda", torch.cuda.is_available(), torch.cuda.get_device_name(0) if torch.cuda.is_available() else "")
PY
# 2. data checksums (only the files listed in data/ahead/SHA256SUMS.txt)
( cd data/ahead && sha256sum -c SHA256SUMS.txt )
# 3. code checks: hashed files must match, then the unit tests
sha256sum -c LOCK_HASHES.txt 2>/dev/null | grep -v ': OK$' | grep -E 'mpbench3d|test_models3d|dataset3d' && { echo "hash mismatch in 3D files"; exit 3; } || true
python -m pytest -q tests/test_models3d.py
# 4. CUDA benchmark (random tensors; same script as the MPS benchmark; both upsampling variants)
mkdir -p outputs/3d
for UP in transpose resize; do python scripts/dataset3d_benchmark.py --all --device cuda --up $UP --edges 32 48 64 96 128 --bases 16 32 --out outputs/3d/benchmark_cuda_${UP}.json --budget-min 8; done
# 5. one-epoch trainer: scripts/dataset3d_train.py DOES NOT EXIST YET (UNVERIFIED design); it must be written and hashed (LOCK_HASHES.txt, "declared before 3D training") before this step can run
if [ -f scripts/dataset3d_train.py ]; then
  OUT="runs/dataset3d_fold${FOLD}_oneepoch"; python scripts/dataset3d_train.py --fold "$FOLD" --epochs 1 --patches-per-epoch 500 --patch 64 48 64 --base 16 --out "$OUT" --data-dir data/ahead
  cat "$OUT"/history.csv
else
  echo "scripts/dataset3d_train.py not present: stopping after the benchmark (exit 4)"; exit 4
fi
echo "$(ts) done; copy back: outputs/3d/benchmark_cuda_*.json and $OUT/history.csv (not the checkpoint)"
