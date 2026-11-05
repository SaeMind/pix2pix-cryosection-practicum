#!/usr/bin/env python3
"""POST HOC, unlocked analysis (NOT part of the pre-registered protocol).
usage: nice -n 19 pix2pix_env/bin/python recompute_baselines.py [--root ~/Data/NextBrain] [--folds 1 2 4] [--out_dir outputs/recompute_baselines] [--tol 1e-6]

Recomputes PER-SLICE L1/SSIM/PSNR for the two baselines (mean_train_target, gray_level_LUT) on the TEST split of folds 1, 2, 4 (fold 3 already has
outputs/nextbrain_fold3_he/baseline_per_slice.json). Each baseline is refit on that fold's TRAIN split minus the flagged blocks, exactly as in
scripts/nextbrain_baselines_harness_grid_folds.py (harness grid, mask = MRI > 0). The fitting/scoring code is COPIED from that script, because
scripts/eval_nextbrain_test_fold.py contains no baseline-refit logic and is not import-safe (module-level argparse, asserts, and it writes test_eval_STARTED.txt),
so it is neither imported nor run. It is only hash-checked against LOCK_HASHES.txt. Pix2Pix values are NOT recomputed; no checkpoint is loaded; CPU/numpy only.

REGRESSION CHECK (per fold, before anything is written): recomputed baseline summaries (mean and SD of L1/SSIM/PSNR, primary = excluding flagged records,
secondary = including) must match outputs/nextbrain_baselines_harness_grid_fold{k}.json within --tol (default 1e-6); the test ids/order must equal results.json
per_slice_ids of that fold. The observed maximum absolute difference is reported and stored. On any failure: stop, write nothing for that fold, exit 1.
Existing files are never overwritten. Reads no fold 5 file (it does not touch runs/fold5 or outputs/nextbrain_fold5_he)."""
import argparse, csv, hashlib, json, sys
from pathlib import Path
import numpy as np
from PIL import Image
from skimage.metrics import structural_similarity as ssim

ap = argparse.ArgumentParser()
ap.add_argument("--root", default="~/Data/NextBrain"); ap.add_argument("--folds", type=int, nargs="+", default=[1, 2, 4])
ap.add_argument("--out_dir", default="outputs/recompute_baselines"); ap.add_argument("--tol", type=float, default=1e-6); a = ap.parse_args()
assert 5 not in a.folds, "fold 5 is out of scope for this script"
root = Path(a.root).expanduser(); N = 256; TARGET = "HE"; excl = {"P85-18/28", "EX9-19/48"}
OUT = Path(a.out_dir); OUT.mkdir(parents=True, exist_ok=True)

# the locked eval script must be unchanged (it is not run or edited here)
lock = {l.split()[1]: l.split()[0] for l in open("LOCK_HASHES.txt") if len(l.split()) == 2}
eh = hashlib.sha256(open("scripts/eval_nextbrain_test_fold.py", "rb").read()).hexdigest()
assert eh == lock["scripts/eval_nextbrain_test_fold.py"], "scripts/eval_nextbrain_test_fold.py differs from LOCK_HASHES.txt"
print("eval_nextbrain_test_fold.py sha256 matches LOCK_HASHES.txt:", eh, flush=True)

meta = {f"{r['case_id']}/{r['block']}/{r['slice']}": r for r in csv.DictReader(open("outputs/nextbrain_metadata/nextbrain_all_cases.csv"))}
flagged = lambda r: f"{r['subject']}/{r['block']}" in excl
METS = ("L1", "SSIM", "PSNR"); BASES = ("mean_train_target", "gray_level_LUT")

cache = {}
def get(rid):   # copy of get() in scripts/nextbrain_baselines_harness_grid_folds.py (= load() in eval_nextbrain_test_fold.py)
    if rid not in cache:
        m = meta[rid]; cd = root / f"Case{m['case_number']}"
        he = Image.open(cd / m[f"path_{TARGET}"]).convert("RGB"); mri = Image.open(cd / m["path_MRI"]).convert("L").resize(he.size, Image.BILINEAR)
        s = N / max(he.size); nw, nh = round(he.size[0] * s), round(he.size[1] * s); y0, x0 = (N - nh) // 2, (N - nw) // 2
        A = np.zeros((N, N), np.uint8); B = np.zeros((N, N, 3), np.uint8)
        A[y0:y0 + nh, x0:x0 + nw] = np.asarray(mri.resize((nw, nh), Image.BILINEAR)); B[y0:y0 + nh, x0:x0 + nw] = np.asarray(he.resize((nw, nh), Image.BILINEAR))
        cache[rid] = (A, B)
    return cache[rid]


def metrics(pred, tgt, mask):   # copy
    d = np.abs(pred - tgt)[mask]; l1 = float(d.mean()); mse = float(((pred - tgt)[mask] ** 2).mean())
    _, smap = ssim(tgt, pred, channel_axis=2, data_range=1.0, full=True)
    return l1, float(smap.mean(axis=2)[mask].mean()), float(10 * np.log10(1.0 / max(mse, 1e-12)))


def run(fold):
    cache.clear()
    outf = OUT / f"fold{fold}_baseline_per_slice.json"
    assert not outf.exists(), f"{outf} already exists; not overwriting"
    sp = json.load(open(f"splits/nextbrain_fold{fold}.json"))
    tr = [r["id"] for r in sp["train"] if not flagged(r)]; te = sp["test"]; ids = [r["id"] for r in te]
    R = json.load(open(f"outputs/nextbrain_fold{fold}_he/results.json"))
    assert R["per_slice_ids"] == ids, f"fold {fold}: test ids/order differ from results.json per_slice_ids"
    msum = np.zeros((N, N, 3), np.float64); lsum = np.zeros((256, 3)); lcnt = np.zeros(256)
    for rid in tr:   # fit on training records only
        A, B = get(rid); m = A > 0; msum += B
        for c in range(3): lsum[:, c] += np.bincount(A[m], weights=B[..., c][m].astype(np.float64), minlength=256)
        lcnt += np.bincount(A[m], minlength=256)
        cache.pop(rid)
    mean_img = (msum / len(tr) / 255.0).astype(np.float32); have = np.where(lcnt > 0)[0]; lut = np.zeros((256, 3), np.float32)
    for c in range(3): lut[:, c] = np.interp(np.arange(256), have, lsum[have, c] / lcnt[have] / 255.0)
    print(f"fold {fold}: fit on {len(tr)} training records", flush=True)
    per = {b: {m: [] for m in METS} for b in BASES}
    for r in te:
        A, B = get(r["id"]); m = A > 0; tgt = B.astype(np.float32) / 255.0
        for b, pr in (("mean_train_target", mean_img), ("gray_level_LUT", lut[A] * m[..., None])):
            for mn, x in zip(METS, metrics(pr, tgt, m)): per[b][mn].append(x)
        cache.pop(r["id"])
    print(f"fold {fold}: scored {len(te)} test slices", flush=True)
    # regression check against the stored baseline summaries
    keep = np.array([not flagged(r) for r in te]); st = json.load(open(f"outputs/nextbrain_baselines_harness_grid_fold{fold}.json"))
    assert st["n_test"] == len(te) and st["n_test_flagged"] == int((~keep).sum()), f"fold {fold}: test counts differ from stored summary"
    worst = 0.0; rows = []
    for setname, sel in (("test_primary_excl_flagged", keep), ("test_secondary_incl_flagged", np.ones(len(te), bool))):
        for b in BASES:
            for mn in METS:
                v = np.array(per[b][mn])[sel]; new = {"mean": float(v.mean()), "sd": float(v.std(ddof=1))}
                for stat in ("mean", "sd"):
                    diff = abs(new[stat] - st[setname][b][mn][stat]); worst = max(worst, diff); rows.append((setname, b, mn, stat, new[stat], st[setname][b][mn][stat], diff))
    for row in rows:
        if row[-1] > a.tol: print("  MISMATCH %s %s %s %s new=%.9f stored=%.9f |diff|=%.3e" % row)
    print(f"fold {fold}: regression check max |diff| = {worst:.3e} (tolerance {a.tol:.0e}) over {len(rows)} summary values")
    if worst > a.tol:
        print(f"STOP: fold {fold} regression check failed; nothing written for fold {fold}."); sys.exit(1)
    res = dict(label="POST HOC", fold=fold, target=TARGET, test_case=te[0]["subject"], n_test=len(te), n_test_flagged=int((~keep).sum()), grid="harness",
               provenance="post-hoc, unlocked analysis (recompute_baselines.py); code copied from scripts/nextbrain_baselines_harness_grid_folds.py; baselines refit on train split minus flagged blocks; Pix2Pix values not recomputed",
               regression_check=dict(reference=f"outputs/nextbrain_baselines_harness_grid_fold{fold}.json", tolerance=a.tol, observed_max_abs_diff=worst, n_values_compared=len(rows), passed=True),
               flagged_mask=[bool(not k) for k in keep], per_slice=per, per_slice_ids=ids)
    json.dump(res, open(outf, "w")); print("wrote", outf, "sha256", hashlib.sha256(open(outf, "rb").read()).hexdigest(), flush=True)


for f in a.folds: run(f)
print("ALL DONE")
