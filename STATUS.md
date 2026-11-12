# STATUS: NextBrain leave-one-donor-out audit

Audited from the working tree on branch `nextbrain-fold3-oct30` (HEAD `bd93c4e`, uncommitted changes present), system clock 2026-11-01T04:53Z.
Everything below was read from code, logs, JSON and git on disk. Nothing was retrained or re-scored for this audit. Items I could not check are marked UNVERIFIED.
Retrospective multi-dataset evaluation; one held-out donor per fold, one seed, no significance claims, no clinical validation.

Case-to-donor map (from `splits/*.json`): Case 1 = P57-16, Case 2 = P41-16, Case 3 = P58-16, Case 4 = P85-18, Case 5 = EX9-19. Task: MRI to H&E only (no LFB model was trained).

## 1. Folds: checkpoints, epochs, metric files

Directory pattern `outputs/nextbrain_fold{k}_he/`. Planned length is 100 epochs (50 constant, 50 linear decay), batch size 1, seed 1234.

| Fold | Held-out | Epochs completed (history.csv rows) | `TRAINING_DONE` | `ckpt_best.pt` (epoch) | `ckpt_latest.pt` | `results.json` / `results.md` | Pix2Pix test L1 (primary) |
|---|---|---|---|---|---|---|---|
| 1 | Case 1 P57-16 | 100 | yes | 53 (val L1 0.1283) | yes | yes | 0.1493 |
| 2 | Case 2 P41-16 | 100 | yes | 3 (0.1441) | yes | yes | 0.1239 |
| 3 | Case 3 P58-16 | 100 | yes | 3 (0.1370) | yes | yes (+ `baseline_per_slice.json`) | 0.1380 |
| 4 | Case 4 P85-18 | 100 | yes | 4 (0.1255) | yes | yes | 0.1487 (0.1593 incl. flagged) |
| 5 | Case 5 EX9-19 | 26, then stopped | no | present, mid-run (best 0.1386 at epoch 17) | present (epoch 26) | none | not evaluated |

- Fold 5 is not running. `outputs/queue_state.json` still says `"training"`, but there is no `train_nextbrain` or `run_queue` process, and `train.log`/`ckpt_latest.pt` were last written 2026-10-31T09:19Z (epoch 26 of 100). The queue state is stale. Why it stopped is UNVERIFIED (no error in the log tail).
- Folds 2, 3, 4 select the best-validation checkpoint at epoch 3 or 4, so the evaluated model for those folds is a very early one. Whether that reflects overfitting or noisy validation is UNVERIFIED.
- Metric files per fold: `history.csv` (per-epoch G, D, train L1, validation masked L1), `train.log`, `results.json` (mean, SD, block-bootstrap CI, per-slice values), `results.md`, `val_curve_epoch*.png`. Baseline files: `outputs/nextbrain_baselines_harness_grid_fold{1,2,4,5}.{json,md}` and, for fold 3, `outputs/nextbrain_baselines_harness_grid.{json,md}` (no `_fold3` file).
- The one-time test evaluation guard (`test_eval_STARTED.txt`) exists for folds 1 to 4. `LOCK_HASHES.txt` entries for folds 1, 2, 4 were appended after the test evaluation and are labelled "not a pre-registration".
- Tracked-vs-working-tree drift: git has `outputs/nextbrain_fold1_he/history.csv` and `train.log` as an incomplete 44-epoch version; the working tree has all 100 epochs (uncommitted).
- Test L1 for the lookup baseline on the same grid (primary): fold 1 0.1501, fold 2 0.1352, fold 3 0.1237, fold 4 0.1560, fold 5 0.2007. Pix2Pix is lower than lookup in folds 1, 2, 4 and higher in fold 3. Fold 5 has no model result. These are descriptions of single runs, not tests of a difference.

The new `run_lopo.py` (this commit) does not touch any of the directories above.

## 2. Case 4 block 28 and Case 5 block 48; test-set completeness

Short answer: yes for train and validation, and the test sets are whole.

- The exclusion list is `"exclude_blocks": ["P85-18/28", "EX9-19/48"]` in all five `configs/nextbrain_fold{k}_he.json`. These are Case 4 block 28 (P85-18) and Case 5 block 48 (EX9-19).
- The split JSONs themselves still contain those blocks. The exclusion is applied at run time in `scripts/train_nextbrain_fold.py:20-22`:
  ```python
  excl = set(cfg["exclude_blocks"])
  keep = lambda recs: [r for r in recs if f"{r['subject']}/{r['block']}" not in excl]
  train, val = keep(S["train"]), keep(S["val"])
  ```
- Verified on the split files: flagged records per split (train / val / test) are fold 1: 72/0/0, fold 2: 72/0/0, fold 3: 34/38/0, fold 4: 34/0/38, fold 5: 38/0/34. The 72 flagged records are P85-18/28 plus EX9-19/48.
- Verified in the training logs ("preloaded train .. val .." line), counts after exclusion: fold 1 3578/404, fold 2 3626/436, fold 3 3588/367, fold 4 3603/441, fold 5 3573/384. Each equals the split count minus the flagged records.
- Test sets are whole: `scripts/eval_nextbrain_test_fold.py` scores every record in `S["test"]` (1018, 938, 1045, 994 slices for folds 1-4). In folds 4 and 5 the held-out donor is the flagged donor, so the flagged block stays in test: it is reported separately (primary excludes the 38 flagged records, secondary includes them). Fold 4: primary L1 0.1487, secondary 0.1593.
- Test isolation: `scripts/train_nextbrain_fold.py:26-27` asserts no train/val record shares an id or subject with the test set.
- Not unified: `scripts/nextbrain_baselines.py` (the first baseline script) fits on `sp["train"]` without removing the flagged blocks, so its numbers differ from the harness-grid baselines that are used in the model comparison.

## 3. Is the lookup baseline fit on training data only?

Yes, for the baselines used in the comparison. In `scripts/nextbrain_baselines_harness_grid.py` (fold 3) and the identical lines 51-52 of `scripts/nextbrain_baselines_harness_grid_folds.py` (folds 1, 2, 4, 5):

```python
tr = [r["id"] for r in sp["train"] if not flagged(r)]; va = [r for r in sp["val"] if not flagged(r)]; te = sp["test"]
assert not ({r["id"] for r in va} | set(tr)) & {r["id"] for r in te}
```
(`nextbrain_baselines_harness_grid.py:48-49`). The lookup table (global MRI-gray-level to RGB mean) is accumulated only over `tr` and then interpolated:

```python
for rid in tr:
    A, B = get(rid); m = A > 0; msum += B
    for c in range(3): lsum[:, c] += np.bincount(A[m], weights=B[..., c][m].astype(np.float64), minlength=256)
    lcnt += np.bincount(A[m], minlength=256)
mean_img = (msum / len(tr) / 255.0).astype(np.float32); have = np.where(lcnt > 0)[0]; lut = np.zeros((256, 3), np.float32)
for c in range(3): lut[:, c] = np.interp(np.arange(256), have, lsum[have, c] / lcnt[have] / 255.0)
```
(`nextbrain_baselines_harness_grid.py:51-57`). Validation and test records are used only for scoring. The assert checks id overlap only, not subject overlap, but the splits are donor-level (checked in section 2). Validation blocks are not used in the fit, so the lookup uses slightly fewer images than the model's training set plus validation.

## 4. SSIM settings

Same function, copied (not imported) into `scripts/nextbrain_baselines*.py`, `scripts/eval_nextbrain_test*.py` and the new `run_lopo.py`:

```python
_, smap = ssim(tgt, pred, channel_axis=2, data_range=1.0, full=True)
return l1, float(smap.mean(axis=2)[mask].mean()), ...
```

| Setting | Model (test eval) | Lookup / mean-image baselines |
|---|---|---|
| Library | `skimage.metrics.structural_similarity`, scikit-image 0.26.0 | same |
| Window size | default (`win_size=None`, which gives 7 for this skimage version) | same |
| Window type | default uniform (`gaussian_weights=False`), K1 0.01, K2 0.03 | same |
| Data range | `data_range=1.0` (images scaled to [0,1]) | same |
| Channels | RGB, `channel_axis=2`; map averaged over channels | same |
| Masking | SSIM map computed on the whole 256x256 image, then averaged only over pixels where the MRI > 0 on the harness grid (mask applied after the map, so window context includes background) | same mask |
| Prediction | generator in eval mode, output clamped to [0,1] | `lut[A] * m` (zero outside the mask) or the unmasked mean image |

The win_size default is from reading the signature (`win_size=None`) and the skimage documentation convention; I did not trace it in the skimage source (UNVERIFIED). Border pixels of the SSIM map are included in the masked mean (skimage `full=True` returns an uncropped map); I did not verify the border handling in the source (UNVERIFIED). Training-time validation (`train_nextbrain_fold.py:80-88`) computes masked L1 only, no SSIM. L1 and PSNR use the same mask. "Original grid" baseline numbers (each modality resized separately) are reference-only and not comparable with model scores.

## 5. Baselines

| Baseline | Exists? | Where |
|---|---|---|
| Lookup (global MRI gray-level to RGB LUT, `gray_level_LUT`) | yes, all 5 folds, H&E | `scripts/nextbrain_baselines_harness_grid{,_folds}.py` |
| Mean-image (mean training H&E, `mean_train_target`) | yes, all 5 folds, H&E | same scripts |
| Standalone U-Net regression baseline (U-Net with L1 only, no discriminator) | no | no script, config or output; the only U-Net is the Pix2Pix generator (`netG: unet_256`) trained with GAN + L1 |
| LFB-target model or LFB harness-grid baselines | no | LFB baselines exist only on the original grid (`outputs/nextbrain_baselines.json`) |
| Per-slice baselines for plotting | fold 3 only | `outputs/nextbrain_fold3_he/baseline_per_slice.json` |

## 6. README state and upload blockers

README state: `README.md` has 44 uncommitted added lines (NextBrain licensing, limitations, how-to-run, evaluation protocol). It describes the repo as a research code fork with no results ("Results are TBD and are not part of this repository"), states that no data or weights are redistributed, and says NextBrain training is "not documented as a public procedure". The run-instructions section covers the D2 ablation only. Untracked and uncommitted: `.github/workflows/ci.yml`, `Dockerfile.cpu`, `MODEL_CARD.md`, `REPRODUCE.md`, `mpbench/`, `pyproject.toml`, `tests/`. The CI workflow and Dockerfile have not been run (UNVERIFIED).

Blockers for a public upload, most serious first:

1. **NextBrain-derived images are committed and contradict the README.** `git ls-files outputs/figures_fold3` lists 18 PNGs (`tile_r*_c*.png`, `panels_fold3.png`, `perslice_L1_fold3.png`, `val_curve_fold3.png`) added in commit `bd93c4e`, which is also on `private-origin/nextbrain-fold3-oct30`. `scripts/make_figures_fold3.py` builds them from NextBrain images; I opened `tile_r1_c1.png` and it is an MRI slice. The README says no NextBrain images or derived images are tracked in git history, which is false for HEAD. NextBrain is CC BY-NC-ND 4.0 per the README (the field's scope is UNVERIFIED), and ND is a problem for derivatives. The tiles must be removed from history (not only the tree) before any public push. I did not view every tile, so whether all 18 contain data-derived pixels is UNVERIFIED (the val curve and per-slice L1 plots probably do not).
2. **License for the project code is undecided.** `LICENSE_PROJECT_TBD.md` says TBD, and the README says model weights are not to be released until the data-owner question is resolved. A public repo with no license grants no reuse rights.
3. **Uncommitted and stale state.** The README edits, `LOCK_HASHES.txt`, fold 1 history/log, and queue files are uncommitted; the committed fold 1 history is a partial 44-epoch file; the queue state claims fold 5 is training.
4. **Fold 5 is incomplete,** so there is no five-fold result to publish yet.
5. **Local paths in tracked files.** 8 tracked lines contain `/Users/gihbeom` (in `outputs/queue_state.json` and `outputs/queue.log`).
6. **Remote layout.** `origin` points at `vishwaparekh/pytorch-CycleGAN-and-pix2pix`; the project remote is `private-origin` (`SaeMind/pix2pix-cryosection-practicum`). A public push needs the right remote chosen deliberately.
7. **Reproducibility is not demonstrated.** The README itself marks the D2 run instructions and requirements as unverified, and the NextBrain pipeline has no public procedure.

No secrets were found in a `git grep` for key, token and password patterns (a pattern search, not a full secret scan).
