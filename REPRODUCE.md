# Reproducing the synthetic smoke run (CPU)

This covers only the synthetic checks that need no data. No NextBrain, DigiMouse or other real dataset is needed or used.

## Data

NextBrain data are not in this repository and cannot be obtained from it. Download them from the source
(DOI 10.5522/04/24243835) and follow the licence that applies to that record. Whether the CC BY-NC-ND 4.0 field
belongs to the dataset record or to the associated article is UNVERIFIED. Running anything beyond the synthetic
smoke checks below requires that data and is out of scope for this document.

## Steps (clean virtual environment, CPU only)

Requirements: Python 3.11, a shell, internet access for pip. Versions below are the ones CI uses
(`.github/workflows/ci.yml`); that they work together on your machine is UNVERIFIED until you run them.

```bash
git clone <this repository> && cd <repository directory>
python3.11 -m venv .venv-repro
source .venv-repro/bin/activate
export OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 CUDA_VISIBLE_DEVICES=""
python -m pip install "torch==2.4.0" --index-url https://download.pytorch.org/whl/cpu
python -m pip install "numpy==1.26.4" "Pillow==10.4.0" "pytest==8.3.3"
python -m pip install --no-deps -e .
```

Synthetic smoke run:

```bash
python -m mpbench.synthetic_smoke
```

Synthetic unit tests (the same allowlist as CI):

```bash
python -m pytest -q -p no:cacheprovider tests/test_schema.py tests/test_loader.py tests/test_leakage_audit.py tests/test_synthetic_smoke.py
```

Expected: the smoke script exits with status 0; the test command reports all collected tests passed (18 at the time
of writing, measured on one machine; your count is whatever pytest reports).

## Not covered

Training, evaluation and any result tables need the source data and are not part of this procedure. Results are TBD
and are not distributed with this repository.
