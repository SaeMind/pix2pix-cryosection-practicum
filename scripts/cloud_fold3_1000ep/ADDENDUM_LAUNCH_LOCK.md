# Addendum: launch lock for the fold 3, 1,000-epoch run

Date: 2026-12-02. Written before any launch; no run exists. Exploratory and post hoc; not covered by the pre-registration. Retrospective multi-dataset evaluation; one fold, one held-out donor (P58-16), one seed; no significance claims.

## Schedule choice
**500 constant epochs + 500 linear-decay epochs** (`epochs_const` = 500, `epochs_decay` = 500 in `config_fold3_1000ep.json`; 1,000 epochs total).

## Reason
The 100-epoch fold 3 run used 50 constant + 50 linear-decay epochs. 500 + 500 keeps the same 50/50 proportion. The alternatives named in `SETUP.md` (50 + 950, or constant learning rate for 1,000 epochs) were not chosen.

## Config lock
File: `scripts/cloud_fold3_1000ep/config_fold3_1000ep.json`

SHA-256: `d569084893b626c7cc3ad42df6260767351862174b0dc79550591b2ccac73b50`

Note on provenance: the file already contained 500 + 500 when it was first committed (`f28e4b1`). This addendum therefore changes no value in the config; it records the hash of the committed bytes and the schedule decision. All other values are unchanged from `configs/nextbrain_fold3_he.json` (ngf 32, ndf 32, unet_256, basic PatchGAN with 3 layers, batch norm, dropout, vanilla GAN, lambda_L1 100, lr 2e-4, betas 0.5 / 0.999, batch size 1, seed 1234, image size 256, exclusions `P85-18/28` and `EX9-19/48`).

`train_fold3_1000ep.py` logs the split SHA-256 and the full config into `run_info.json` at launch; compare that config with the hash above. If the config hash differs at launch time, the run is not the one locked here.

## Scope
No existing hash-locked file was edited. The 100-epoch results, splits and configs under `outputs/`, `splits/` and `configs/` are untouched. This file does not launch anything and does not decide how a future test evaluation will be done; that rule (checkpoint choice, one-time scoring) must be written down before any scoring.
