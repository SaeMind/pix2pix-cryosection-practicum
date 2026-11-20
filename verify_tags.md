# verify_tags: file-checkable [VERIFY] tags

Resolved 2026-11-19 at HEAD `705365d`, read-only (no repo file changed except this file and `number_audit_v2.md`; the NextBrain data under `~/Data/NextBrain` was only opened for reading). Retrospective multi-dataset evaluation; descriptive only. The docx has no `[VERIFY]` tags (it uses UNVERIFIED); the tags below are those of `paper/2d_sections.md`.

## 0. Index of the tags in `paper/2d_sections.md`

| line | tag | file-checkable? | resolution |
|---|---|---|---|
| 5 | `[VERIFY]` (legend: statements not checked against a file) | no (a convention) | n/a |
| 13 | "human brain hemispheres (ex vivo [VERIFY])" | partly | section (d): not stated in the NextBrain READMEs; **not resolved** |
| 13 | "MRI slice, 8-bit gray (contrast and scanner [VERIFY])" | yes | section (d): 8-bit gray **confirmed** for all 5,160 files; contrast = T2-weighted per the dataset README; scanner **not stated** |
| 38 | `[VERIFY against git history]` (split never revised after test results) | yes | section (a): **no evidence of a change** after any lock timestamp or test-score timestamp |
| 101 | `[VERIFY: how the in-donor lookup halves were drawn]` | yes | section (b): alternating **blocks**, not slices |
| 111 | "NextBrain 8-bit MRI as provided [VERIFY]" | yes | section (c): no intensity normalisation beyond the stored 8-bit values; resampling and the fixed [-1, 1] map apply |
| 100 | `[VERIFY: shift magnitude does not line up with the direction ...; five donors, post hoc]` | no (interpretation) | not file-checkable |
| 105 | `[VERIFY: interpretation of the oracle calibration result]` | no (interpretation) | not file-checkable |
| 111 | `[VERIFY: interpretation]` (L1 favours a conditional-mean prediction) | no (interpretation) | not file-checkable |

## (a) Were the splits or PROTOCOL files changed after the lock or test-score timestamps?

**Answer: no change found.** What was checked, for all 273 hash entries of the two `LOCK_HASHES.txt` files (180 in the root file, 93 in `out/r4m_audit/LOCK_HASHES.txt`, working-tree version including its 15 uncommitted appended lines):

1. **Content:** the SHA-256 of every file on disk equals the locked hash: 273 of 273 match (no file missing).
2. **Git history:** for the 219 tracked entries, every commit that touched the file was listed with its commit time (converted to UTC) and the blob at that commit was hashed. **0 files have a version with different content committed after the lock time or after the first commit that holds the locked content.** One file has an older, different version (`outputs/nextbrain_fold1_he/history.csv`: commit `bd93c4e` of 2026-10-30T13:50:15Z, i.e. mid-training, before its lock at 2026-10-30T19:22:10Z; the locked content first appears in `7016795` on 2026-11-06). That is a pre-lock change, not a post-lock one, and it is a training log, not a split or protocol.
3. **Untracked entries:** 54 entries are not in git (including `splits/nextbrain_fold1.json` to `fold4.json`, which are git-ignored by `/splits/`); for them only the hash and the file mtime are available.
4. **Timestamps:** commit times are normally *after* the lock time (the lock is written, then committed minutes later). That does not matter because the content is identical (hash). Of the 46 split, protocol, config, pre-registration and deviation entries below, 40 have an mtime at or before their lock time, 5 are undated in the lock file (the Oct 16 R4-M `METRIC_LOCK*.md` and `out/r4m/split.json`, whose lock lines carry no timestamp), and **1 has an mtime 1 second after its lock time**: `outputs/nextbrain_prereg_addendum3.md` (lock 2026-10-30T03:31:29Z, mtime 03:31:30Z, hash still equal to the locked hash, 6 h 26 min before the first NextBrain test result). A 1-second gap with an identical hash is consistent with the lock being written while the file was being saved; I cannot tell from the files whether it was rewritten with identical content.

### Splits, PROTOCOL, SPLIT, configs, pre-registration and deviation files in the locks

Lock time = the timestamp in the comment of the block that holds the hash. "commits" = commits touching the file; "differing" = commits whose content differs from the locked hash; "first commit" = first commit holding the locked content (UTC).

| file | lock file | lock time (UTC) | block kind | on disk = locked | commits | differing | first commit with locked content | mtime (UTC) | mtime <= lock |
|---|---|---|---|---|---:|---:|---|---|---|
| `PROTOCOL_FOLD5.md` | root | 2026-11-05T22:53:26Z | before | yes | 1 | 0 | eeaa5b9 2026-11-05T22:53:26Z | 2026-11-05T22:53:13Z | yes |
| `splits/nextbrain_fold5.json` | root | 2026-11-05T22:53:26Z | before | yes | 1 | 0 | 2d18c43 2026-11-06T00:13:15Z | 2026-10-30T00:05:15Z | yes |
| `configs/nextbrain_fold5_he.json` | root | 2026-11-05T22:53:26Z | before | yes | 1 | 0 | bd93c4e 2026-10-30T13:50:15Z | 2026-10-30T01:04:31Z | yes |
| `splits/dataset2_split.json` | root | 2026-11-12T02:10:32Z | before | yes | 1 | 0 | 572e714 2026-11-12T02:10:41Z | 2026-11-12T02:10:13Z | yes |
| `splits/dataset2_autocorr_mask.json` | root | 2026-11-12T02:10:32Z | before | yes | 1 | 0 | 572e714 2026-11-12T02:10:41Z | 2026-11-12T02:10:12Z | yes |
| `SPLIT_DATASET2.md` | root | 2026-11-12T02:10:32Z | before | yes | 1 | 0 | 572e714 2026-11-12T02:10:41Z | 2026-11-12T02:10:32Z | yes |
| `PROTOCOL_DATASET2.md` | root | 2026-11-12T02:32:24Z | before | yes | 1 | 0 | b0eaafd 2026-11-12T02:32:24Z | 2026-11-12T02:29:40Z | yes |
| `PROTOCOL_DATASET2_ADDENDUM1.md` | root | 2026-11-12T02:52:58Z | before | yes | 1 | 0 | c1098e7 2026-11-12T02:55:09Z | 2026-11-12T02:52:58Z | yes |
| `PROTOCOL_DATASET2_ADDENDUM2.md` | root | 2026-11-12T17:07:18Z | before | yes | 1 | 0 | 182c559 2026-11-12T17:09:05Z | 2026-11-12T17:07:13Z | yes |
| `splits/dataset3_split.json` | root | 2026-11-13T02:01:46Z | before | yes | 1 | 0 | 670c5c9 2026-11-13T02:01:58Z | 2026-11-13T02:01:23Z | yes |
| `SPLIT_DATASET3.md` | root | 2026-11-13T02:01:46Z | before | yes | 1 | 0 | 670c5c9 2026-11-13T02:01:58Z | 2026-11-13T02:01:40Z | yes |
| `PROTOCOL_DATASET3.md` | root | 2026-11-13T02:01:46Z | before | yes | 1 | 0 | 670c5c9 2026-11-13T02:01:58Z | 2026-11-13T02:01:40Z | yes |
| `PROTOCOL_DATASET3_ADDENDUM1.md` | root | 2026-11-13T04:15:31Z | before | yes | 1 | 0 | dfb4d57 2026-11-13T04:17:17Z | 2026-11-13T04:15:14Z | yes |
| `configs/dataset3_pix2pix_1ch.json` | root | 2026-11-13T04:47:34Z | before | yes | 1 | 0 | d710569 2026-11-13T04:48:10Z | 2026-11-13T04:46:58Z | yes |
| `PROTOCOL_DATASET3_ADDENDUM2_EXPLORATORY.md` | root | 2026-11-13T07:56:36Z | before | yes | 1 | 0 | 9a47946 2026-11-13T07:59:32Z | 2026-11-13T07:56:33Z | yes |
| `DEVIATIONS_DATASET3.md` | root | 2026-11-13T07:59:25Z | after | yes | 1 | 0 | 9a47946 2026-11-13T07:59:32Z | 2026-11-13T07:59:25Z | yes |
| `ERRATA_DATASET3.md` | root | 2026-11-13T14:29:21Z | after | yes | 1 | 0 | 5fbd27c 2026-11-13T14:29:29Z | 2026-11-13T14:29:21Z | yes |
| `splits/dataset3d_split.json` | root | 2026-11-13T14:34:40Z | before | yes | 1 | 0 | 2a0a6a1 2026-11-13T14:38:28Z | 2026-11-13T14:33:48Z | yes |
| `SPLIT_DATASET3D.md` | root | 2026-11-13T14:34:40Z | before | yes | 1 | 0 | 2a0a6a1 2026-11-13T14:38:28Z | 2026-11-13T14:34:17Z | yes |
| `PROTOCOL_DATASET3D.md` | root | 2026-11-13T14:34:40Z | before | yes | 1 | 0 | 2a0a6a1 2026-11-13T14:38:28Z | 2026-11-13T14:34:40Z | yes |
| `configs/dataset3d_pix2pix.json` | root | 2026-11-13T14:34:40Z | before | yes | 1 | 0 | 2a0a6a1 2026-11-13T14:38:28Z | 2026-11-13T14:34:17Z | yes |
| `out/r4m_audit/METRIC_LOCK.md` | r4m_audit | no timestamp | undated | yes | 1 | 0 | 35cae65 2026-10-16T12:24:08Z | 2026-10-16T06:22:34Z | n/a |
| `out/r4m_audit/METRIC_LOCK_ADDENDUM.md` | r4m_audit | no timestamp | undated | yes | 1 | 0 | 35cae65 2026-10-16T12:24:08Z | 2026-10-16T06:22:59Z | n/a |
| `out/r4m_audit/METRIC_LOCK_ADDENDUM_2.md` | r4m_audit | no timestamp | undated | yes | 1 | 0 | 35cae65 2026-10-16T12:24:08Z | 2026-10-16T11:54:06Z | n/a |
| `out/r4m_audit/METRIC_LOCK_ADDENDUM_3.md` | r4m_audit | no timestamp | undated | yes | 1 | 0 | 35cae65 2026-10-16T12:24:08Z | 2026-10-16T12:14:29Z | n/a |
| `out/r4m/split.json` | r4m_audit | no timestamp | undated | yes | 1 | 0 | 35cae65 2026-10-16T12:24:08Z | 2026-10-16T05:39:55Z | n/a |
| `out/r4m_audit/addendum4_pet_only.md` | r4m_audit | 2026-10-23T11:25:03Z | before | yes | 1 | 0 | 8ca6fdf 2026-10-23T11:25:03Z | 2026-10-23T11:24:57Z | yes |
| `out/r4m_audit/addendum4a_clarification.md` | r4m_audit | 2026-10-23T11:40:55Z | before | yes | 1 | 0 | ea679ad 2026-10-23T11:40:56Z | 2026-10-23T11:40:55Z | yes |
| `outputs/nextbrain_prereg.md` | r4m_audit | 2026-10-30T00:03:56Z | before | yes | 1 | 0 | bd93c4e 2026-10-30T13:50:15Z | 2026-10-30T00:03:48Z | yes |
| `outputs/nextbrain_prereg_addendum1.md` | r4m_audit | 2026-10-30T00:05:30Z | before | yes | 1 | 0 | bd93c4e 2026-10-30T13:50:15Z | 2026-10-30T00:05:30Z | yes |
| `outputs/nextbrain_train_prereg.md` | r4m_audit | 2026-10-30T00:14:58Z | before | yes | 1 | 0 | bd93c4e 2026-10-30T13:50:15Z | 2026-10-30T00:14:58Z | yes |
| `outputs/nextbrain_train_prereg_addendum1.md` | r4m_audit | 2026-10-30T00:21:13Z | before | yes | 1 | 0 | bd93c4e 2026-10-30T13:50:15Z | 2026-10-30T00:21:13Z | yes |
| `outputs/nextbrain_analysis_addendum2.md` | r4m_audit | 2026-10-30T00:33:43Z | before | yes | 1 | 0 | bd93c4e 2026-10-30T13:50:15Z | 2026-10-30T00:33:35Z | yes |
| `splits/nextbrain_fold1.json` | r4m_audit | 2026-10-30T00:51:48Z | before | yes | untracked | n/a | - | 2026-10-30T00:05:15Z | yes |
| `splits/nextbrain_fold2.json` | r4m_audit | 2026-10-30T00:51:48Z | before | yes | untracked | n/a | - | 2026-10-30T00:05:15Z | yes |
| `splits/nextbrain_fold3.json` | r4m_audit | 2026-10-30T00:51:48Z | before | yes | untracked | n/a | - | 2026-10-30T00:05:15Z | yes |
| `splits/nextbrain_fold4.json` | r4m_audit | 2026-10-30T00:51:48Z | before | yes | untracked | n/a | - | 2026-10-30T00:05:15Z | yes |
| `splits/nextbrain_fold5.json` | r4m_audit | 2026-10-30T00:51:48Z | before | yes | 1 | 0 | 2d18c43 2026-11-06T00:13:15Z | 2026-10-30T00:05:15Z | yes |
| `configs/nextbrain_fold3_he.json` | r4m_audit | 2026-10-30T00:51:48Z | before | yes | 1 | 0 | bd93c4e 2026-10-30T13:50:15Z | 2026-10-30T00:33:43Z | yes |
| `outputs/nextbrain_eval_addendum3.md` | r4m_audit | 2026-10-30T00:52:02Z | before | yes | 1 | 0 | bd93c4e 2026-10-30T13:50:15Z | 2026-10-30T00:52:02Z | yes |
| `configs/nextbrain_fold1_he.json` | r4m_audit | 2026-10-30T01:14:22Z | before | yes | 1 | 0 | bd93c4e 2026-10-30T13:50:15Z | 2026-10-30T01:04:31Z | yes |
| `configs/nextbrain_fold2_he.json` | r4m_audit | 2026-10-30T01:14:22Z | before | yes | 1 | 0 | bd93c4e 2026-10-30T13:50:15Z | 2026-10-30T01:04:31Z | yes |
| `configs/nextbrain_fold4_he.json` | r4m_audit | 2026-10-30T01:14:22Z | before | yes | 1 | 0 | bd93c4e 2026-10-30T13:50:15Z | 2026-10-30T01:04:31Z | yes |
| `configs/nextbrain_fold5_he.json` | r4m_audit | 2026-10-30T01:14:22Z | before | yes | 1 | 0 | bd93c4e 2026-10-30T13:50:15Z | 2026-10-30T01:04:31Z | yes |
| `outputs/nextbrain_prereg_addendum2.md` | r4m_audit | 2026-10-30T03:15:43Z | before | yes | 1 | 0 | bd93c4e 2026-10-30T13:50:15Z | 2026-10-30T03:15:35Z | yes |
| `outputs/nextbrain_prereg_addendum3.md` | r4m_audit | 2026-10-30T03:31:29Z | before | yes | 1 | 0 | bd93c4e 2026-10-30T13:50:15Z | 2026-10-30T03:31:30Z | NO |

46 rows. "block kind" is my reading of the lock comment: *before* = declared/hashed before the stage it protects; *after* = recorded after scoring, explicitly "not a pre-registration".

### Against the test-score timestamps

Score time = mtime of the score files written by the scorer (the lock file also records "recorded after scoring" times).

| group | files | latest mtime in group (UTC) | earliest test-score mtime (UTC) | margin | earliest score file |
|---|---:|---|---|---|---|
| NextBrain folds 1-4 (preregistration, splits, configs) | 20 | 2026-10-30T03:31:30Z | 2026-10-30T09:57:14Z | 6:25:44 | `outputs/nextbrain_fold3_he/results.json (first fold 3 result)` |
| NextBrain fold 5 (PROTOCOL_FOLD5, split, config) | 5 | 2026-11-05T22:53:13Z | 2026-11-06T06:58:17Z | 8:05:04 | `outputs/nextbrain_fold5_he/score_best.json` |
| ds003590 (split, SPLIT, PROTOCOL + addenda 1) | 5 | 2026-11-12T02:52:58Z | 2026-11-12T04:25:04Z | 1:32:06 | `qc/dataset2_test_scores/baselines_test.json` |
| ds003590 extension (PROTOCOL addendum 2) | 1 | 2026-11-12T17:07:13Z | 2026-11-12T21:23:07Z | 4:15:54 | `qc/dataset2_test_scores_ext/seed20261111_ep200.json` |
| Ahead (split, SPLIT, PROTOCOL, addendum 1, config) | 5 | 2026-11-13T04:46:58Z | 2026-11-13T07:18:54Z | 2:31:56 | `outputs/dataset3/test_scores/foldA_baselines.json` |

Every group's split/protocol/config files were last written before the earliest test score of that group. Not in any lock file (so no hash proves them): `BASIS_NOTE.md` (commit 2026-11-13T04:46Z, written after the NextBrain results by design: it records the basis decision), `DEVIATIONS_DATASET2.md`, `DEVIATIONS_FOLD5.md`, `EXTENSION_PLAN.md` (single or few commits; they are records and plans, not splits).

**Caveats (what this does not prove):** a matching hash proves the content equals the locked content *now*; it cannot show that the file was not changed and restored in between (the git history shows no such cycle for the 219 tracked entries, but nothing shows it for the 54 untracked ones). mtimes can be reset by copying. The lock files are text files with no signature or external timestamp: the "written" times are the author's own record, and `out/r4m_audit/LOCK_HASHES.txt` has 15 uncommitted appended lines (fold 1, 2 and 4 result hashes, recorded after evaluation, as their comments say). `[VERIFY against git history]` can therefore be replaced by: "no locked split, protocol or config file differs from its hash, and git history shows no differing version after any lock; splits for NextBrain folds 1-4 are not in git and rest on their lock hash and mtime".

## (b) How the in-donor lookup halves in table4 were drawn

Script: `outputs/closeout/diagnostics/diagnose_lookup.py` (untracked, git-ignored; `README.txt` there says "do not commit"). Lines 50-55, quoted:

```python
ub = sorted(set(blocks)); half = {b: i % 2 for i, b in enumerate(ub)}   # alternate blocks (sorted) between halves
idx = [np.array([i for i, b in enumerate(blocks) if half[b] == j]) for j in (0, 1)]
res = []
for j in (0, 1):
    lut = fit([sl[i] for i in idx[1 - j]]); res.append(float(np.mean(score(lut, [sl[i] for i in idx[j]]))))
mid = len(ub) // 2; ch = [[i for i, b in enumerate(blocks) if b in set(ub[:mid])], [i for i, b in enumerate(blocks) if b in set(ub[mid + 5:])]]   # contiguous halves, 5 blocks dropped at the boundary
```

**Reading:**
- The unit of alternation is the **block** (the donor's sorted block identifiers), not the slice: block 0, 2, 4, ... go to half 0 and block 1, 3, 5, ... to half 1 (`i % 2` over the sorted block list). Every slice of a block stays together.
- Each half's gray-level LUT is fitted on the *other* half's slices and scored on this half; the two half scores are averaged (`in_donor_L1(avg of 2 swapped halves)` in `table4_lookup_in_vs_cross.csv`). Results: P57-16 0.1548, P41-16 0.1054, P58-16 0.1277, P85-18 0.1668, EX9-19 0.1649 (`in_half0_scored`/`in_half1_scored` and the slice counts per half, e.g. 600/477 for EX9-19, are in the CSV).
- The slices are **all evaluated test slices of the donor including the flagged blocks** (the docstring says so), so the fold 4 in-donor number is on the whole set, not on the protocol basis (flagged records excluded).
- A second, contiguous variant exists (table5, `ch`): blocks `ub[:mid]` against `ub[mid+5:]`, 5 blocks dropped between them. It assumes that block-number order is spatial order, which the README of that folder marks as unverified.
- Sorting is lexicographic on the block string (`sorted(set(blocks))`); whether zero-padded block ids sort numerically was not checked here (ids in the metadata are zero-padded, e.g. "01").

**Text to fix:** `paper/2d_sections.md` line 101 says "alternating halves of the donor's own slices". The script alternates **blocks**. Suggested: "the in-donor variant fits the LUT on alternate blocks of the donor's own test slices (including flagged blocks) and scores it on the other blocks, then swaps and averages". The words "optimistic" in that sentence are an interpretation (the LUT is fitted on the donor itself); not file-checkable. The generator `paper/build_2d_sections.py` and `outlier_report.py` carry the same wording; only the md was read for this note. (`paper/build_2d_sections.py` line 188 holds the `[VERIFY: how the in-donor lookup halves were drawn]` suffix.)

**Not reproducible from a clone:** the script and its tables are untracked, so a reader of the repository cannot rerun (b). Numbers quoted in the md (0.1054, +0.0298, 0.1649, +0.0435, 0.1054-0.1668) were re-read from `table4_lookup_in_vs_cross.csv` and match under half-up (0.10544740, 0.02975260, 0.16489186, 0.04350814, 0.16683334).

## (c) Does the NextBrain loader normalise the MRI beyond the stored 8-bit values?

**Answer: no intensity normalisation (no windowing, percentile scaling, histogram matching, or per-image rescaling); two changes apply beyond reading the stored 8-bit values: resampling and a fixed linear map to [-1, 1].** Training loader, `scripts/train_nextbrain_fold.py` lines 30-40:

```python
he = Image.open(cd / m[f"path_{cfg['target']}"]).convert("RGB"); mri = Image.open(cd / m["path_MRI"]).convert("L")
mri = mri.resize(he.size, Image.BILINEAR)                   # MRI -> target grid (shape-audit rule)
s = N / max(he.size); nw, nh = round(he.size[0] * s), round(he.size[1] * s)
y0, x0 = (N - nh) // 2, (N - nw) // 2
A = np.zeros((N, N), np.uint8); B = np.zeros((N, N, 3), np.uint8)
A[y0:y0 + nh, x0:x0 + nw] = np.asarray(mri.resize((nw, nh), Image.BILINEAR))
```
and line 49: `T = lambda A, B: (torch.from_numpy(A)[None, None].float().div(127.5).sub(1)..., ...)`.

- **Stored values are 8-bit:** all 5,160 MRI files listed in `outputs/nextbrain_metadata/nextbrain_all_cases.csv` (column `mode_MRI` = L for all 5,160; the other 18 rows have no MRI path) exist under `~/Data/NextBrain` and were opened read-only: **all are 8-bit grayscale (`L`) JPEGs**, so `.convert("L")` is a no-op. They are lossy-compressed (JPEG), which is part of "as provided".
- **Changes beyond the stored values:** (1) two bilinear resamplings with 8-bit re-quantisation (MRI to the H&E canvas size, then to the 256 grid), so pixel values are interpolated; (2) zero padding to 256 x 256 (zero is also the mask value: the evaluation mask is `A > 0`); (3) the input to the network is `A / 127.5 - 1`, a fixed linear map, identical for every image.
- **No per-image or per-donor intensity statistics are used for the MRI.** The only `percentile` calls in the NextBrain scripts (`run_lopo.py:65`, `score_fold.py:126`, `scripts/eval_nextbrain_test*.py`, `score_ext.py:80`, `scripts/baseline_per_slice_fold3.py:91`) compute bootstrap interval bounds (2.5 / 97.5 %), not an intensity normalisation.
- **Same loader everywhere:** `.convert("L")` then `.resize(he.size, BILINEAR)` then the same /127.5 - 1 map appear in `run_lopo.py`, `score_fold.py`, `score_ext.py`, `recompute_baselines.py`, `train_nextbrain_ext.py`, `scripts/eval_nextbrain_test.py`, `scripts/eval_nextbrain_test_fold.py`, `scripts/baseline_per_slice_fold3.py`. The gray-level lookup and mean image work on the same 256-level `A` array.
- **Suggested text** for the md line 111: "NextBrain 8-bit JPEG MRI as provided, bilinearly resampled to the 256 grid and linearly mapped to [-1, 1]; no intensity normalisation". `PROTOCOL`/preregistration documents were not re-read for whether they promised any normalisation.

## (d) The two data-description tags in line 13

- **Contrast:** the NextBrain Case README (`~/Data/NextBrain/Case1/README.md`, MRI section; identical line in all five cases, checked by hash) says "We use a T2-weighted sequence at 400 um isotropic resolution" with TR/TE, bandwidth and echo-train parameters. So "contrast" is T2-weighted **according to the dataset's own README**. `results/README_eval.md` currently says "contrast not stated in the repo files (UNVERIFIED)"; it can cite the README instead.
- **Scanner:** the READMEs give acquisition parameters but no scanner make, model or field strength in the lines I read. **Not resolved.**
- **Ex vivo:** no README contains "ex vivo" / "ex-vivo". **Not resolved from the files** (the DOI record or the Nature paper would have to be read).
- **Note:** the READMEs call the MRI folder `mri_rotated` and describe `slices_MRI` as "masked MRI sections"; masking is part of the provided data.

