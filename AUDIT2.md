# AUDIT2: NextBrain LOPO results table, timing, fold 5 stop, SSIM trace, validation curves

Read-only report. No existing file was changed; this file and `outputs/val_curves_all_folds.png` are new. Numbers come from `outputs/nextbrain_fold{k}_he/results.json`, `outputs/nextbrain_baselines_harness_grid_fold{1,2,4,5}.json` and, for fold 3, `outputs/nextbrain_baselines_harness_grid.json` (its `fold` field is 3). Retrospective multi-dataset evaluation; one held-out donor per fold, one seed. Observations only; no significance claims and no clinical validation.

## 1. Test L1, SSIM, PSNR: Pix2Pix vs lookup vs mean-image

Task MRI to H&E, harness grid, mask = MRI > 0. Cells are mean [95% CI]; CI = block-level bootstrap (10,000 resamples of the held-out donor's blocks, seed 12345) of that method's own pooled mean, not of a paired difference. Pix2Pix = best-validation checkpoint (epoch in the method cell). Fold 5 has no model result: training did not finish and the one-time test evaluation was never run.

### Primary (flagged blocks excluded: Case 4 block 28, Case 5 block 48)

| fold | held-out | n test (slices/blocks) | method | L1 [95% CI] | SSIM [95% CI] | PSNR dB [95% CI] |
|---|---|---|---|---|---|---|
| 1 | P57-16 | 1018/44 | Pix2Pix (best-val ckpt, ep 53) | 0.1493 [0.1382, 0.1619] | 0.4102 [0.3810, 0.4365] | 12.96 [12.51, 13.36] |
| 1 | P57-16 | 1018/44 | lookup (gray_level_LUT) | 0.1501 [0.1394, 0.1623] | 0.4489 [0.4146, 0.4798] | 13.60 [13.16, 13.99] |
| 1 | P57-16 | 1018/44 | mean-image (mean_train_target) | 0.2619 [0.2464, 0.2763] | 0.2370 [0.2183, 0.2543] | 10.06 [9.64, 10.53] |
| 2 | P41-16 | 938/40 | Pix2Pix (best-val ckpt, ep 3) | 0.1239 [0.1182, 0.1301] | 0.4935 [0.4631, 0.5210] | 14.12 [13.80, 14.45] |
| 2 | P41-16 | 938/40 | lookup (gray_level_LUT) | 0.1352 [0.1283, 0.1425] | 0.5218 [0.4880, 0.5509] | 15.23 [14.90, 15.57] |
| 2 | P41-16 | 938/40 | mean-image (mean_train_target) | 0.3007 [0.2797, 0.3216] | 0.2836 [0.2640, 0.3030] | 9.17 [8.61, 9.77] |
| 3 | P58-16 | 1045/40 | Pix2Pix (best-val ckpt, ep 3) | 0.1380 [0.1291, 0.1476] | 0.4766 [0.4464, 0.5029] | 13.64 [13.22, 14.04] |
| 3 | P58-16 | 1045/40 | lookup (gray_level_LUT) | 0.1237 [0.1163, 0.1323] | 0.5195 [0.4838, 0.5510] | 14.81 [14.32, 15.26] |
| 3 | P58-16 | 1045/40 | mean-image (mean_train_target) | 0.2475 [0.2339, 0.2600] | 0.2951 [0.2779, 0.3102] | 10.35 [9.92, 10.85] |
| 4 | P85-18 | 956/40 | Pix2Pix (best-val ckpt, ep 4) | 0.1487 [0.1383, 0.1601] | 0.4249 [0.3914, 0.4568] | 12.68 [12.24, 13.11] |
| 4 | P85-18 | 956/40 | lookup (gray_level_LUT) | 0.1560 [0.1483, 0.1642] | 0.4432 [0.4020, 0.4806] | 13.03 [12.64, 13.42] |
| 4 | P85-18 | 956/40 | mean-image (mean_train_target) | 0.2632 [0.2482, 0.2777] | 0.2594 [0.2360, 0.2809] | 10.01 [9.59, 10.46] |
| 5 | EX9-19 | 1043/47 | Pix2Pix | **no model result** | **no model result** | **no model result** |
| 5 | EX9-19 | 1043/47 | lookup (gray_level_LUT) | 0.2007 [0.1883, 0.2137] | 0.4725 [0.4362, 0.5040] | 12.53 [12.07, 12.98] |
| 5 | EX9-19 | 1043/47 | mean-image (mean_train_target) | 0.2942 [0.2767, 0.3123] | 0.3337 [0.3092, 0.3580] | 9.64 [9.18, 10.10] |

### Secondary (flagged blocks included; identical to primary for folds 1 to 3)

Differs from primary only in folds 4 and 5, where the held-out donor holds the flagged block.

| fold | held-out | n test (slices/blocks) | method | L1 [95% CI] | SSIM [95% CI] | PSNR dB [95% CI] |
|---|---|---|---|---|---|---|
| 4 | P85-18 | 994/41 | Pix2Pix (best-val ckpt, ep 4) | 0.1593 [0.1407, 0.1860] | 0.4104 [0.3652, 0.4502] | 12.44 [11.74, 13.01] |
| 4 | P85-18 | 994/41 | lookup (gray_level_LUT) | 0.1701 [0.1499, 0.2028] | 0.4258 [0.3711, 0.4729] | 12.73 [11.93, 13.34] |
| 4 | P85-18 | 994/41 | mean-image (mean_train_target) | 0.2581 [0.2399, 0.2751] | 0.2539 [0.2286, 0.2772] | 10.24 [9.68, 10.91] |
| 5 | EX9-19 | 1077/48 | Pix2Pix | **no model result** | **no model result** | **no model result** |
| 5 | EX9-19 | 1077/48 | lookup (gray_level_LUT) | 0.2084 [0.1910, 0.2286] | 0.4584 [0.4129, 0.4985] | 12.33 [11.72, 12.88] |
| 5 | EX9-19 | 1077/48 | mean-image (mean_train_target) | 0.2930 [0.2761, 0.3109] | 0.3252 [0.2950, 0.3532] | 9.66 [9.20, 10.10] |

Observations (descriptive, single run per fold):
- Both Pix2Pix and lookup are well below mean-image on L1 in every fold; the CIs do not overlap with mean-image.
- Pix2Pix vs lookup on L1: lower in folds 1, 2, 4 (fold 1 by 0.0008, with heavily overlapping CIs) and higher in fold 3. On SSIM and PSNR the lookup baseline is higher in all four folds with a model result. L1 alone therefore overstates the model's standing; `STATUS.md` section 1 listed L1 only and should be read with this in mind.
- Folds 2, 3 and 4 use epoch 3 or 4 checkpoints (see section 5), selected as the minimum of 100 noisy validation values, so those test numbers describe a near-untrained generator.

## 2. Seconds per epoch and wall-clock estimates

Source: the `seconds` column of each `history.csv` (equals the `sec` field in `train.log`). It covers one training pass plus one validation pass; it excludes the ~30 s data preload and the test evaluation. Device: MPS (Apple GPU), batch size 1, one run at a time.

| fold | epochs logged | sec/epoch mean | median | min | max | est. 100 ep (mean x 100) | est. 100 ep (median x 100) | est. 1000 ep (mean x 1000) | est. 1000 ep (median x 1000) | logged total |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 100 | 338 | 298 | 280 | 895 | 9.4 h | 8.3 h | 93.8 h | 82.8 h | 9.4 h |
| 2 | 100 | 299 | 300 | 274 | 324 | 8.3 h | 8.3 h | 83.1 h | 83.3 h | 8.3 h |
| 3 | 100 | 323 | 309 | 219 | 501 | 9.0 h | 8.6 h | 89.7 h | 85.8 h | 9.0 h |
| 4 | 100 | 301 | 301 | 287 | 319 | 8.4 h | 8.4 h | 83.7 h | 83.7 h | 8.4 h |
| 5 | 26 (stopped) | 303 | 298 | 293 | 391 | 8.4 h | 8.3 h | 84.0 h | 82.8 h | 2.2 h |

- Undisturbed rate is about 300 s/epoch (folds 2 and 4 have no epoch above 1.25 times the median). Estimate: about 8.3 to 8.4 h for 100 epochs and about 83 to 84 h (3.5 days) for 1,000 epochs per fold, so about 42 h for 5 folds at 100 epochs and about 17 days at 1,000 epochs, run serially.
- Fold 1 has 21 epochs above 1.25 times the median (peak 895 s) and fold 3 has 7; these look like contention with other work on the machine, which inflates the means. The cause is UNVERIFIED (the logs do not say).
- 1,000 epochs is a straight linear extrapolation. The configs fix the learning-rate schedule at 50 constant plus 50 decay epochs and the training script asserts `epochs == epochs_const + epochs_decay`, so a 1,000-epoch run needs a changed schedule, which is a hyperparameter change; I did not model that. Per-fold epoch time also scales with the number of training slices (3573 to 3626).

## 3. Fold 5: last 40 lines of `train.log`, error signs, why it stopped

The log has 30 lines in total, so the 40-line tail is the whole file:

```
initialize network with normal
initialize network with normal
preloaded train 3573 val 384 in 26s; device mps; excluded ['EX9-19/48', 'P85-18/28']
epoch   1/100 lr 2.00e-04 G 7.9330 D 0.5107 L1 0.0654 val_L1 0.1586 best 0.1586@1 sec 296 *
epoch   2/100 lr 2.00e-04 G 6.2646 D 0.5374 L1 0.0494 val_L1 0.1633 best 0.1586@1 sec 297
epoch   3/100 lr 2.00e-04 G 5.6542 D 0.5809 L1 0.0454 val_L1 0.1476 best 0.1476@3 sec 299 *
epoch   4/100 lr 2.00e-04 G 5.2052 D 0.5915 L1 0.0415 val_L1 0.1475 best 0.1475@4 sec 297 *
epoch   5/100 lr 2.00e-04 G 4.8433 D 0.6044 L1 0.0384 val_L1 0.1455 best 0.1455@5 sec 298 *
epoch   6/100 lr 2.00e-04 G 4.6303 D 0.6113 L1 0.0364 val_L1 0.1480 best 0.1455@5 sec 298
epoch   7/100 lr 2.00e-04 G 4.4366 D 0.6214 L1 0.0348 val_L1 0.1507 best 0.1455@5 sec 301
epoch   8/100 lr 2.00e-04 G 4.2905 D 0.6256 L1 0.0335 val_L1 0.1438 best 0.1438@8 sec 298 *
epoch   9/100 lr 2.00e-04 G 4.1606 D 0.6292 L1 0.0323 val_L1 0.1481 best 0.1438@8 sec 301
epoch  10/100 lr 2.00e-04 G 4.0536 D 0.6329 L1 0.0313 val_L1 0.1484 best 0.1438@8 sec 297
EPOCH-10 CHECK: val L1 0.1484 (min over epochs 1-10 0.1438) | 200-iteration reference 0.1925 | validation lookup baseline: harness grid 0.1443, original grid 0.1443
epoch  11/100 lr 2.00e-04 G 3.9675 D 0.6362 L1 0.0306 val_L1 0.1414 best 0.1414@11 sec 300 *
epoch  12/100 lr 2.00e-04 G 3.8828 D 0.6374 L1 0.0298 val_L1 0.1419 best 0.1414@11 sec 299
epoch  13/100 lr 2.00e-04 G 3.8202 D 0.6383 L1 0.0292 val_L1 0.1419 best 0.1414@11 sec 298
epoch  14/100 lr 2.00e-04 G 3.7532 D 0.6401 L1 0.0285 val_L1 0.1461 best 0.1414@11 sec 295
epoch  15/100 lr 2.00e-04 G 3.7170 D 0.6407 L1 0.0282 val_L1 0.1419 best 0.1414@11 sec 296
epoch  16/100 lr 2.00e-04 G 3.6737 D 0.6386 L1 0.0276 val_L1 0.1398 best 0.1398@16 sec 306 *
epoch  17/100 lr 2.00e-04 G 3.6502 D 0.6370 L1 0.0274 val_L1 0.1386 best 0.1386@17 sec 310 *
epoch  18/100 lr 2.00e-04 G 3.6273 D 0.6347 L1 0.0270 val_L1 0.1449 best 0.1386@17 sec 305
epoch  19/100 lr 2.00e-04 G 3.6300 D 0.6302 L1 0.0268 val_L1 0.1436 best 0.1386@17 sec 293
epoch  20/100 lr 2.00e-04 G 3.6296 D 0.6244 L1 0.0266 val_L1 0.1470 best 0.1386@17 sec 294
epoch  21/100 lr 2.00e-04 G 3.6841 D 0.6108 L1 0.0266 val_L1 0.1448 best 0.1386@17 sec 300
epoch  22/100 lr 2.00e-04 G 3.7811 D 0.5907 L1 0.0268 val_L1 0.1433 best 0.1386@17 sec 297
epoch  23/100 lr 2.00e-04 G 3.9730 D 0.5595 L1 0.0274 val_L1 0.1459 best 0.1386@17 sec 296
epoch  24/100 lr 2.00e-04 G 4.1738 D 0.5262 L1 0.0279 val_L1 0.1477 best 0.1386@17 sec 300
epoch  25/100 lr 2.00e-04 G 4.3489 D 0.5041 L1 0.0285 val_L1 0.1409 best 0.1386@17 sec 303
epoch  26/100 lr 2.00e-04 G 4.5390 D 0.4734 L1 0.0290 val_L1 0.1469 best 0.1386@17 sec 391
```

Error signs in the log: a case-insensitive grep for error, oom, out of memory, killed, traceback, nan, sleep, warning and interrupt found nothing. The log ends mid-run at epoch 26, with no `STOP`, `DONE` or traceback line and no `TRAINING_DONE`, `STOPPED_AT_EPOCH_10.txt` or `results.json`. Epoch 26 took 391 s (about 90 s more than the ~300 s norm). `outputs/queue.log` has no line after the epoch-10 check at 2026-10-31T12:58:35Z, and `queue_state.json` still shows fold 5 as `"training"`. No process is running.

Time zones: `stat` and `pmset` use local time (CDT, UTC-5); `queue.log` uses UTC. The last write to `train.log` and `ckpt_latest.pt` was 2026-10-31 09:19:55 CDT = 14:19:55Z, i.e. about 2.2 h after the 12:08:04Z launch, consistent with 26 epochs at about 300 s. **Correction:** `STATUS.md` says "2026-10-31T09:19Z"; that is the local CDT time mislabelled as UTC.

macOS power log (`pmset -g log`), independent of the training log:
- 09:20:11 CDT: "Entering DarkWake state due to 'Clamshell Sleep'" (display off), 16 s after the last log write.
- 09:20:26 CDT: "Entering Sleep state due to 'Clamshell Sleep'" (on battery, 80%).
- 09:29 to 09:38 CDT: repeated maintenance DarkWakes.
- `sysctl kern.boottime`: the machine booted at 2026-10-31 10:17:36 CDT, about 57 minutes after the last write, so a restart happened after the sleep.
- `caffeinate -i` (used in the launch command) prevents idle sleep only; it does not prevent clamshell sleep.

Most likely cause: closing the laptop lid at 09:20 CDT put the Mac to sleep and suspended the training process, and the later restart at 10:17 CDT ended it, so no error was ever written. This rests on timing agreement with the power log and the absence of any error line. The training log itself does not state a reason, so the cause is **UNVERIFIED**; I did not find the reason for the 10:17 restart (a crash, update or manual restart cannot be told apart). An OOM kill is not supported by anything I found (I searched the unified log for jetsam/memorystatus lines and found none for python in the last 20 h, and there is no python crash report in `~/Library/Logs/DiagnosticReports`), but that check is limited to what the OS retained.

## 4. skimage `structural_similarity`, installed scikit-image 0.26.0

File: `pix2pix_env/lib/python3.11/site-packages/skimage/metrics/_structural_similarity.py`.

Signature (lines 15 to 25): `win_size=None`, `data_range=None`, `channel_axis=None`, `gaussian_weights=False`, `full=False`, `**kwargs`. `K1`, `K2` and `use_sample_covariance` come from kwargs (lines 161 to 162 `K1 = kwargs.pop('K1', 0.01)`, `K2 = kwargs.pop('K2', 0.03)`; sample covariance on, line 242 `cov_norm = NP / (NP - 1)  # sample covariance`).

Default window size, lines 177 to 183:
```python
    if win_size is None:
        if gaussian_weights:
            # set win_size used by crop to match the filter size
            r = int(truncate * sigma + 0.5)  # radius as in ndimage
            win_size = 2 * r + 1
        else:
            win_size = 7  # backwards compatibility
```
With the repo's call, `ssim(tgt, pred, channel_axis=2, data_range=1.0, full=True)`, `gaussian_weights` stays False, so **win_size = 7** and the local means use a uniform filter (lines 227 to 232: `filter_func = uniform_filter; filter_args = {'size': win_size}`), not the 11-tap Gaussian of Wang et al.

Does `full=True` return border pixels? **Yes.** The border strip is excluded only from the scalar `mssim`, not from the returned map `S`. Lines 271 to 292:
```python
    # to avoid edge effects will ignore filter radius strip around edges
    pad = (win_size - 1) // 2

    # compute (weighted) mean of ssim. Use float64 for accuracy.
    mssim = crop(S, pad).mean(dtype=np.float64)
    ...
        if full:
            return mssim, S
```
`S` has the full input shape, so a 3-pixel strip (pad = 3) at each edge is present in it. Those edge values come from `scipy.ndimage.uniform_filter` with its default boundary mode (`'reflect'`, scipy's documented default; I did not open scipy to confirm). With `channel_axis=2` the function loops over channels (lines 139 to 150: `for ch in range(nch): ch_result = structural_similarity(im1[_at(ch)], im2[_at(ch)], **args)`; `... elif full: mssim[ch], S[_at(ch)] = ch_result`) and returns a full HxWx3 `S`.

Consequence for this repo: `smap.mean(axis=2)[mask].mean()` (in `run_lopo.py` and the eval and baseline scripts) averages the uncropped map over all MRI > 0 pixels, so edge-strip pixels count whenever tissue reaches within 3 pixels of the 256 x 256 border (the longer image side is scaled to exactly 256, so it can). This resolves the two items that `STATUS.md` section 4 marked UNVERIFIED: window size 7 and border inclusion are now verified from source. The size of the border effect on the reported SSIM values was not measured.

## 5. Validation masked L1 vs epoch, folds 1 to 4

Plot: `outputs/val_curves_all_folds.png` (epoch on x, validation masked L1 on y, one line per fold, dotted horizontal lines = the lookup baseline's validation L1 for that fold; data are scalar metrics from `history.csv` and the baseline JSON, no image pixels). `outputs/` is ignored by git for `*.png`.

Per fold (validation set, flagged blocks removed):

| fold | minimum val L1 (epoch) | mean of last 10 epochs | lookup val L1 |
|---|---|---|---|
| 1 | 0.1283 (53) | 0.1566 | 0.1334 |
| 2 | 0.1441 (3) | 0.1525 | 0.1606 |
| 3 | 0.1370 (3) | 0.1434 | 0.1439 |
| 4 | 0.1255 (4) | 0.1419 | 0.1380 |

What the curves show: validation L1 is noisy epoch to epoch (swings of 0.01 to 0.03), and there is no clear downward trend after the first few epochs, while training L1 keeps falling (fold 5 log: 0.065 to 0.027). The minimum is reached in epoch 3 or 4 in three of four folds, then validation L1 rises. Taking the minimum of 100 noisy values is an optimistically biased pick for the validation score, and the last-10-epoch mean sits above the lookup baseline in folds 1 and 4 and about equal in fold 3. Overfitting is one explanation; the log does not establish it and I did not test it (UNVERIFIED).
