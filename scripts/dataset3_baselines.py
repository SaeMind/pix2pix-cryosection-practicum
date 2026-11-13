"""Dataset #3 baselines per fold: mean_train_target and gray_level_LUT, fitted on the TRAINING donor's train slices only, evaluated on the fold's VALIDATION block only (training donor).
No test-donor slice is opened for scoring and the test donor's thionin is never loaded. Mask = thionin > 0 on the harness grid. Single channel.
Lookup: 256 bins (one per integer R2* level 0-255 of the uint8 input), mean training thionin per level over pixels with thionin > 0, np.interp over populated levels (flat beyond the ends), applied as lut[A]; same construction as scripts/dataset2_baselines.py.
usage: nice -n 19 pix2pix_env/bin/python scripts/dataset3_baselines.py --out qc/dataset3_val_baselines"""
import argparse, json, sys
from pathlib import Path
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dataset3_common import METS, Dataset3Fold, fit_baselines, slice_metrics

ap = argparse.ArgumentParser(); ap.add_argument("--data-dir", default="~/practicum_data/ahead"); ap.add_argument("--out", required=True); a = ap.parse_args()
ROOT = Path(__file__).resolve().parents[1]; (ROOT / Path(a.out).parent).mkdir(parents=True, exist_ok=True)
for fold in ("A", "B"):
    F = Dataset3Fold(fold, data_dir=a.data_dir, repo_root=str(ROOT)); tr_ids, trA, trB = F.arrays("train"); va_ids, vaA, vaB = F.arrays("val"); assert not set(tr_ids) & set(va_ids)
    mean_img, lut = fit_baselines(trA, trB); per = {b: {m: [] for m in (*METS, "L1_full")} for b in ("mean_train_target", "gray_level_LUT")}
    for A, B in zip(vaA, vaB):
        m = B > 0; tgt = B.astype(np.float32) / 255.0
        for b, pr in (("mean_train_target", mean_img), ("gray_level_LUT", lut[A])):
            for mn, x in zip((*METS, "L1_full"), slice_metrics(pr, tgt, m)): per[b][mn].append(x)
    summ = {b: {m: {"mean": float(np.mean(v)), "sd": float(np.std(v, ddof=1))} for m, v in d.items()} for b, d in per.items()}
    res = {"fold": fold, "train_donor": F.train_donor, "fit_on": f"{F.train_donor} train slices only, {len(tr_ids)} coronal slices", "evaluated_on": f"{F.train_donor} validation block only, {len(va_ids)} coronal slices {va_ids[0].split('/')[1]}..{va_ids[-1].split('/')[1]}",
           "lookup_bins": 256, "mask": "thionin > 0 on the 256x256 harness grid (single channel)", "normalization": {"r2star_train_donor": list(F.r2_train), "thionin_high": F.t_high}, "summary": summ, "per_slice": {"ids": va_ids, **per}}
    Path(ROOT / f"{a.out}_fold{fold}.json").write_text(json.dumps(res, indent=1))
    L = [f"# Dataset #3 baselines, fold {fold} (fit on {F.train_donor} train, evaluated on {F.train_donor} validation only)", "",
         "Retrospective multi-dataset evaluation; pipeline validation, two donors, descriptive only. No test-donor slice was scored; the test donor's thionin was not loaded. Registration accuracy and the sectioning axis are UNVERIFIED.",
         f"Fit: {res['fit_on']}. Evaluated: {res['evaluated_on']}. Mask: thionin > 0 on the harness grid. Lookup bins: 256.", "",
         "| baseline | L1 mean (SD) | SSIM mean (SD) | PSNR mean (SD) | L1_full mean (SD) |", "|---|---|---|---|---|"]
    for b, d in summ.items(): L.append(f"| {b} | " + " | ".join(f"{d[m]['mean']:.4f} ({d[m]['sd']:.4f})" for m in (*METS, "L1_full")) + " |")
    Path(ROOT / f"{a.out}_fold{fold}.md").write_text("\n".join(L) + "\n"); print("\n".join(L), "\n", flush=True)
