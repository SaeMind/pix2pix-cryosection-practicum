# Fold 3, 1,000-epoch Pix2Pix run on a cloud GPU (RunPod / Lambda)

Status: **prepared, not run.** Only a 1-epoch, 4-record smoke test was executed (local MPS, discarded). Exploratory and post hoc; not covered by the pre-registration. Retrospective multi-dataset evaluation; one fold, one held-out donor (P58-16), one seed; no significance claims.

## What is identical to the 100-epoch fold 3 run, and what is not
Identical (copied from `scripts/train_nextbrain_fold.py`, train mode, and `configs/nextbrain_fold3_he.json`): splits (`splits/nextbrain_fold3.json`, read-only, its SHA-256 is logged), exclusion of Case 4 block 28 (`P85-18/28`) and Case 5 block 48 (`EX9-19/48`) from train and validation at run time, U-Net 256 generator (ngf 32, batch norm, dropout), PatchGAN D (ndf 32, 3 layers), vanilla GAN + 100 x L1, Adam lr 2e-4 betas (0.5, 0.999), batch size 1, seed 1234 (per-epoch order seed = 1234 + epoch), 256 x 256 preprocessing, validation metric (masked L1, MRI > 0), best-validation checkpointing (`ckpt_best.pt` whenever validation L1 improves).

**Decision for you:** "identical hyperparameters" does not fix the schedule for 1,000 epochs. The 100-epoch run used 50 constant + 50 linear-decay epochs. I used **500 + 500** (same proportion) in `config_fold3_1000ep.json`. Alternatives: 50 + 950 (long decay), or constant lr for 1,000 (the approach in `EXTENSION_PLAN.md`). Edit `epochs_const` / `epochs_decay` before launch; total is their sum.

Dropped: the epoch-10 stop rule and the baseline-reference plotting of the 100-epoch script (not needed for a run you launch deliberately). Not bitwise reproducible against the local MPS run (CUDA kernels, different RNG streams); compare behaviour, not digits.

## Files
`train_fold3_1000ep.py` (the run), `config_fold3_1000ep.json`, `make_file_list.py` (files to copy), `requirements.txt`. The repo clone must be present for `models/networks.py`, the split and the metadata CSV; none are modified.

## Instance
Any single GPU with >= 16 GB (e.g. A10/A100/RTX 4090); the model is small (batch 1, 256 x 256). Disk: ~5 GB for the data subset + ~0.2 GB per checkpoint. Epoch time on a cloud GPU is **UNVERIFIED** (the local MPS run took about 300 s/epoch, i.e. about 83 h for 1,000 epochs; a datacenter GPU should be faster but I have not measured it). Do a 2-epoch timing run first.

## Steps
```bash
# 0. on your machine: list the needed files (3,955 slices x MRI+H&E = 7,910 files; no Case 3 files) and copy only those
python scripts/cloud_fold3_1000ep/make_file_list.py > files_needed.txt
rsync -a --files-from=files_needed.txt ~/Data/NextBrain/ <user>@<instance>:/workspace/NextBrain/

# 1. on the instance
git clone https://github.com/SaeMind/pix2pix-cryosection-practicum.git && cd pix2pix-cryosection-practicum
git checkout nextbrain-fold3-oct30     # branch; v1.0 does not contain the cloud script or addendum, so never check it out on the cloud instance. The repo is private, authenticate first
python3.11 -m venv .venv && source .venv/bin/activate
pip install -r scripts/cloud_fold3_1000ep/requirements.txt     # on a CUDA host use the torch build matching the driver, e.g. --index-url https://download.pytorch.org/whl/cu121
tmux new -s fold3
python scripts/cloud_fold3_1000ep/train_fold3_1000ep.py --root /workspace/NextBrain --out_dir /workspace/out_fold3_1000ep 2>&1 | tee -a /workspace/train.log
```
Resume after a preempted instance: re-run the same command; it continues from `ckpt_latest.pt`. Use a persistent volume, and consider `--ckpt_every 5` to cut checkpoint I/O (172 MB per write).

## Timing run (1 + 1 epochs), do this before the full launch
Which code to check out: the branch `nextbrain-fold3-oct30` (or a commit on it that contains `config_timing_1ep.json`; the launch-lock commit `9b71b77` has the cloud script and `ADDENDUM_LAUNCH_LOCK.md` but not the timing config). **Never `v1.0`**: it lacks the cloud script and the addendum. Check that `sha256sum scripts/cloud_fold3_1000ep/config_fold3_1000ep.json` equals `d569084893b626c7cc3ad42df6260767351862174b0dc79550591b2ccac73b50` (`ADDENDUM_LAUNCH_LOCK.md`) before the full launch.

`config_timing_1ep.json` is the locked config with only `epochs_const` = 1 and `epochs_decay` = 1 changed (2 epochs). Use a **separate** `--out_dir`: the script resumes from `ckpt_latest.pt`, so reusing the full-run directory would contaminate it. Delete the timing directory afterwards.
```bash
python scripts/cloud_fold3_1000ep/train_fold3_1000ep.py --root /workspace/NextBrain --config scripts/cloud_fold3_1000ep/config_timing_1ep.json --out_dir /workspace/out_timing_1ep 2>&1 | tee /workspace/timing.log
```
Rule: seconds per epoch = mean of the `seconds` column of `/workspace/out_timing_1ep/history.csv` (2 rows; epoch 1 includes GPU warm-up, so this is slightly conservative; the one-off data preload before epoch 1 is not included).

**Projected hours = (seconds per epoch x 1000) / 3600.** If projected hours exceed 100, stop: do not launch the 500 + 500 run; prepare a 250 + 250 addendum (deviation 13) instead. The 100 h limit is a budget rule set before any measurement. The local MPS figure (about 300 s/epoch) is not a prediction for a cloud GPU (UNVERIFIED).

## Outputs (in `--out_dir`)
`history.csv` (epoch, lr, G, D, train_L1, val_L1, seconds, best; rewritten atomically every epoch), `ckpt_best.pt` (best validation L1), `ckpt_latest.pt` (resume state), `run_info.json` (device, torch version, split and networks.py SHA-256, config), `TRAINING_DONE`. Copy back at least `history.csv`, `ckpt_best.pt`, `run_info.json`, then record SHA-256 of the checkpoint.

## Cautions
- **Data licence:** NextBrain is CC BY-NC-ND 4.0 as stated for the article; applicability to the data record and to cloud copies is UNVERIFIED (see `README.md`). Delete the data subset and instance volume when finished; do not publish checkpoints.
- No test scoring is included. Scoring fold 3 test slices with a new checkpoint is a further look at the test set, so decide the checkpoint rule first (best-validation and/or final) and write it down before scoring. Do not overwrite `outputs/nextbrain_fold3_he/`.
- Train L1 in `history.csv` is unmasked and in train mode (dropout on); validation L1 is masked and in eval mode, as in the 100-epoch run.
