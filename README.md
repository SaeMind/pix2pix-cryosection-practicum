# Matched-pair imaging-to-cryosection translation with Pix2Pix

Retrospective multi-dataset evaluation of Pix2Pix for translating registered imaging volumes
(CT, PET, MRI) into matched cryosection or histology-like images. This is a research code
repository for a course practicum. It is a fork of
[junyanz/pytorch-CycleGAN-and-pix2pix](https://github.com/junyanz/pytorch-CycleGAN-and-pix2pix)
(BSD license, retained in `LICENSE`); the upstream README is kept at `docs/README_upstream.md`.

Nothing in this repository is clinically validated, and no result here supports a clinical claim.

## Project goal

Build and document a leakage-controlled pipeline for translating registered imaging volumes into matched
histology-like or cryosection images, and compare a Pix2Pix model against simple baselines on held-out donors.
The long-term target is forecasting future tumour MRI from prior scans (capstone); the datasets used so far are
pipeline-development sets, not forecasting data. Headline held-out results for the completed 2D runs are in
`results/final/` (see "Headline result" below); the D2 ablation results are not part of this repository.

## What is in the repository

| Path | Contents |
|---|---|
| `models/`, `data/`, `options/`, `util/`, `train.py`, `test.py` | Upstream Pix2Pix/CycleGAN code (the top-level `data/` directory is source code, not data) |
| `qc/` | Dataset preparation and QC scripts (`prep_d2_ablation.py`, `pet_overlay.py`, `metrics.py`, `verify_manifests.sh`) |
| `out/r4m/` | Ablation scripts: data prep, training, inference and scoring (`prep_r4m.py`, `prep_pet_variants.py`, `train_r4m.py`, `train_r4m_seed.py`, `infer_score.py`, run scripts) and the fixed split (`split.json`) |
| `out/r4m_audit/` | Metric-lock documents, hash log (`LOCK_HASHES.txt`), scoring and audit scripts, result tables |
| `fetch_datasets.sh` | Downloads dataset archives and logs SHA-256 to `datasets/manifests/` |
| `CLAUDE.md` | Project rules (split protocol, leakage rule, wording) |

Data, model weights, volumes, archives and logs are excluded by `.gitignore`.

## Datasets

| ID | Dataset | Source | License |
|---|---|---|---|
| D2 | DigiMouse (CT, PET, cryosection, atlas; one animal) | USC mouse atlas, http://neuroimage.usc.edu/mouse_atlas | CC BY-SA 4.0, per the LICENSE.txt shipped in the D2 zips (read on disk; the authors' own terms page is UNVERIFIED) |
| NextBrain | UCL NextBrain cases 1-5 (ex vivo MRI + H&E, five human hemispheres), DOI 10.5522/04/24243835 | UCL research data repository | CC BY-NC-ND 4.0 as stated for the article; applicability to the dataset record UNVERIFIED (see below) |
| ds003590 | Single-subject T2w MRI + Nissl (Allen human brain atlas registration), OpenNeuro | doi:10.18112/openneuro.ds003590.v1.0.2 | CC0 (`dataset_description.json`) |
| Ahead | Two whole-brain donors, R2* MRI + thionin (Nissl), Alkemade et al., Sci Adv 2022 | Figshare, DOIs in `DATASET3_SHEET.md` | CC BY 4.0 (Figshare `license` field of the records read) |
| D1 | Virtual Mouse Brain | Dryad, doi:10.5061/dryad.1vhhmgqv8 | UNVERIFIED |
| - | Blockface imaging and other local archives referenced by early scripts | Local | UNVERIFIED |

D1 and D2 are pipeline-development sets, not forecasting training sets. D2 contains a single
animal, so every D2 result is within-animal and does not generalize. Atlas labels are never used
as an input channel.

No data are redistributed here. Obtain each dataset from its source and check its license yourself.

## Data licensing

- NextBrain (UCL NextBrain-Case-1 to -5, histology and MRI of five human brain hemispheres): the NextBrain article is licensed CC BY-NC-ND 4.0.
  The data record states "Distributed under a Creative Commons CC BY-NC-ND 4.0 International License"
  (UNVERIFIED that this field belongs to the dataset record rather than the article). No LICENSE file was found in any of the five case repositories.
- **History rewrite (2026-12-01):** 18 NextBrain-derived PNGs under `outputs/figures_fold3/` and the five `outputs/closeout/panels_windowed/fold{1..5}_panels_windowed.png`
  were tracked in earlier commits (first in `d5e1f41`, formerly `bd93c4e`). They were removed from all local branches and tags with `git filter-repo`
  (see `HISTORY_REWRITE.md` for the old-to-new commit map). The GitHub remote still has the old history until a force-push and a GitHub cache purge;
  do not make it public before then. Figures written by `scripts/make_final_figures.py` contain dataset pixels and are gitignored; do not publish them.
- Model weights trained on NextBrain are not to be released until the licence question is resolved with the data owners.
- The NextBrain data live outside the repository (`~/Data/NextBrain`) and are passed to the scripts with `--root`.

## Headline result (one command, no data needed)

The final tables are rebuilt from the stored per-slice test scores of the existing checkpoints (no training, no inference), and every per-unit mean is
checked against `results/eval_table.csv`:

```bash
python scripts/make_final_tables.py      # writes results/final/final_table_per_dataset.{csv,tex} and final_table_per_unit.{csv,tex}
```

Held-out L1 (mean over slices, Pix2Pix vs gray-level lookup; the lookup is the reference baseline, a persistence/identity baseline is not defined for
cross-modality translation): NextBrain 0.143 vs 0.155 (5 donors, 5,034 slices), ds003590 0.095 vs 0.076 (one subject), Ahead 0.208 vs 0.248 (2 donors).
Differences are descriptive: slices are not independent, units are few, and values are not comparable across datasets. See `results/final/README.md`.
Post hoc outlier analysis: `results/outlier_diagnosis/DIAGNOSIS.md`. Note the NextBrain folds were trained for 100 epochs (a 1,000-epoch run exists only for ds003590).

## How to run (synthetic only)

No real data are needed. See `REPRODUCE.md` for a clean-environment CPU procedure. In short:

```bash
python -m mpbench.synthetic_smoke
python -m pytest -q -p no:cacheprovider tests/test_schema.py tests/test_loader.py tests/test_leakage_audit.py tests/test_synthetic_smoke.py
```

A CPU container recipe, `Dockerfile.cpu`, is provided but has not been built (UNVERIFIED).
Training and evaluation on NextBrain need the source data obtained under its own licence and are not documented as a
public procedure.

## Limitations

- Single stain batch effects: the H&E images come from one staining protocol and set of batches, so stain and batch
  differences are not separated from donor differences, and results may not transfer to other stains or sites.
- Two histology blocks are excluded from the NextBrain analysis; the exclusion rule is fixed in the pre-registration
  documents and is not revised after seeing results.
- Five donor hemispheres: held-out-donor evaluation has very few independent units; no significance claims are made.
- No clinical claims: this is a retrospective multi-dataset evaluation, not clinical validation.
- Registration error between MRI and histology: the source READMEs describe the histology as non-linearly aligned to
  the corresponding MRI section (`Case1/README.md`, lines 20-21, same text in Cases 2-5), but I found no
  registration error figure in them. The source-atlas registration error is UNVERIFIED.
- Some paired images are completely black and some modalities differ in native size; only complete non-empty
  triplets are used (see the pre-registration).

## Setup

```bash
python3.11 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

`environment.yml` pins the versions read from the local `pix2pix_env` (`outputs/closeout/pip_freeze.txt`); `requirements.txt` has looser bounds.
Neither was re-solved on another machine (UNVERIFIED). Tests: `python -m pytest -q tests` (the final-table tests are in `tests/test_final_eval.py`).

## How to run

All commands are run from the repository root. Paths inside the scripts are relative to it.

```bash
# 1. Fetch D2 archives and log SHA-256 (use ROOT=/path/to/datasets to relocate)
ROOT=./datasets ./fetch_datasets.sh priority

# 2. Prepare the ablation data and the fixed blocked split
python qc/prep_d2_ablation.py --write
python out/r4m/prep_r4m.py
python out/r4m/prep_pet_variants.py

# 3. Train and score one run: <name> <variant> <n>
python out/r4m/train_r4m.py R2M ct 3
python out/r4m/infer_score.py R2M ct 3
```

`out/r4m/run_all.sh` and `out/r4m/run_pet_queue.sh` show the full run order. The exact variants
and arguments for each run are defined in those scripts and in `out/r4m_audit/METRIC_LOCK*.md`.
I did not execute these commands as part of preparing this repository for upload (UNVERIFIED
that they run end to end on a clean checkout).

## Evaluation protocol

- Blocked, interleaved split by slice with gaps between train and test blocks; never random slice splits.
- Percentile normalization uses training slices only.
- Metric definitions and decision rules were fixed in the `METRIC_LOCK*.md` files and hashed in
  `out/r4m_audit/LOCK_HASHES.txt` before the corresponding results were generated.
- No significance claims are made (n = 1 animal).

## Known limitations

- One animal (D2); results are within-animal and not generalizable.
- D1 and D2 are not longitudinal and not tumor data; they validate the pipeline only.
- Some audit scripts import `pairverify`, which lives in a separate clone and is not in this repository.
- Licenses for D1 and other local archives are unverified; license for this project's own code is TBD (see `LICENSE_PROJECT_TBD.md`).
- Reported numbers come from single training runs per condition plus the replicates listed in the audit files.
- No clinical validation of any kind.
