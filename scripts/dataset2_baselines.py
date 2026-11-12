"""Dataset #2 baselines: mean_train_target and gray_level_LUT, fitted on TRAIN slices only, evaluated on VAL slices only. No test slice is opened.
Mask = nissl > 0 on the harness grid (target-derived evaluation region, identical for every method; predictions never see it).
usage: nice -n 19 .venv/bin/python scripts/dataset2_baselines.py --out qc/dataset2_val_baselines"""
import argparse, json, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent))
from dataset2_common import METS, d2, load_split, open_volumes, slice_metrics


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--data-dir", default="~/practicum_data/ds003590/data"); ap.add_argument("--out", required=True); ap.add_argument("--repo-root", default=".")
    a = ap.parse_args(); doc = d2.load_frozen_split(repo_root=a.repo_root); vols = open_volumes(a.data_dir, doc)
    tr_ids, trA, trB = load_split(vols, doc, "train"); va_ids, vaA, vaB = load_split(vols, doc, "val")
    assert not set(tr_ids) & set(va_ids)
    # fit on train only
    mean_img = (trB.astype(np.float64).mean(axis=0) / 255.0).astype(np.float32)
    lsum = np.zeros((256, 3)); lcnt = np.zeros(256)
    for A, B in zip(trA, trB):
        m = B.max(axis=2) > 0
        for c in range(3): lsum[:, c] += np.bincount(A[m], weights=B[..., c][m].astype(np.float64), minlength=256)
        lcnt += np.bincount(A[m], minlength=256)
    have = np.where(lcnt > 0)[0]; lut = np.zeros((256, 3), np.float32)
    for c in range(3): lut[:, c] = np.interp(np.arange(256), have, lsum[have, c] / lcnt[have] / 255.0)
    per = {b: {m: [] for m in (*METS, "L1_full")} for b in ("mean_train_target", "gray_level_LUT")}
    for A, B in zip(vaA, vaB):
        m = B.max(axis=2) > 0; tgt = B.astype(np.float32) / 255.0
        for b, pr in (("mean_train_target", mean_img), ("gray_level_LUT", lut[A])):
            for mn, x in zip((*METS, "L1_full"), slice_metrics(pr, tgt, m)): per[b][mn].append(x)
    summ = {b: {m: {"mean": float(np.mean(v)), "sd": float(np.std(v, ddof=1))} for m, v in d.items()} for b, d in per.items()}
    res = {"fit_on": f"train, {len(tr_ids)} non-empty slices", "evaluated_on": f"val only, {len(va_ids)} non-empty slices (1 block, {doc['ranges']['val']})", "t2w_hi_train_only": vols.t2w_hi,
           "mask": "nissl>0 on the 256x256 harness grid", "summary": summ, "per_slice": {"ids": va_ids, **per}, "split_axis_status": doc["split_axis_status"]}
    Path(a.out + ".json").write_text(json.dumps(res, indent=1))
    L = ["# Dataset #2 baselines (fit on train, evaluated on val only)", "", "Retrospective multi-dataset evaluation; pipeline validation, one donor, within-donor description, no significance claims. No test slice was opened.",
         f"Fit: {res['fit_on']}. Evaluated: {res['evaluated_on']}. Mask: nissl>0 on the harness grid. Split axis 2 is UNVERIFIED.", "",
         "| baseline | L1 mean (SD) | SSIM mean (SD) | PSNR mean (SD) | L1_full mean (SD) |", "|---|---|---|---|---|"]
    for b, d in summ.items(): L.append(f"| {b} | " + " | ".join(f"{d[m]['mean']:.4f} ({d[m]['sd']:.4f})" for m in (*METS, "L1_full")) + " |")
    Path(a.out + ".md").write_text("\n".join(L) + "\n"); print("\n".join(L))


if __name__ == "__main__":
    main()
