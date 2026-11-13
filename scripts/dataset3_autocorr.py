"""Dataset #3 brain-mask slice autocorrelation (MNI 2009b 0.5 mm Ahead volumes; read-only), mirroring scripts/dataset2_autocorr_mask.py.
For each donor, for thionin and R2*, for each axis 0-2, lags 1-64 slices (0.5 mm each): mean Pearson r over slice pairs, intersection mask (tissue = finite and > 0 in BOTH slices),
pairs with fewer than 100 masked pixels skipped. Buffer = maximum over donors, contrasts and axes of the first lag with mean r < 0.2 (the Dataset #2 reading; the sectioning axis is UNVERIFIED so no axis is privileged).
usage: nice -n 19 pix2pix_env/bin/python scripts/dataset3_autocorr.py  -> outputs/dataset3/autocorr_mask.json"""
import json
from pathlib import Path
import nibabel as nib
import numpy as np

ROOT = Path(__file__).resolve().parents[1]; D = Path("~/practicum_data/ahead").expanduser(); OUT = ROOT / "outputs/dataset3"; OUT.mkdir(parents=True, exist_ok=True)
NAMES = {"thionin": "thionin-mni2009b", "R2star": "MRI-quantitative-R2star-mni2009b"}; LAGS = range(1, 65); MIN_PX = 100; MM = 0.5
res = {"mask_rule": "finite and > 0 in both slices of a pair (intersection)", "min_px_per_pair": MIN_PX, "mm_per_slice": MM, "lags": [1, 64], "volumes": {}}
for d in ("122017", "152017"):
    for key, nm in NAMES.items():
        v = np.asarray(nib.load(str(D / f"mni_{d}" / f"Ahead_brain_{d}_{nm}.nii.gz")).dataobj, dtype=np.float32); m = np.isfinite(v) & (v > 0); v = np.where(m, v, 0).astype(np.float32)
        for ax in (0, 1, 2):
            g = np.ascontiguousarray(np.moveaxis(v, ax, 0)); mk = np.ascontiguousarray(np.moveaxis(m, ax, 0)); ns = g.shape[0]; g = g.reshape(ns, -1); mk = mk.reshape(ns, -1); mean_r, npairs = [], []
            for lag in LAGS:
                rs = []
                for k in range(ns - lag):
                    mm = mk[k] & mk[k + lag]
                    if mm.sum() < MIN_PX: continue
                    a = g[k][mm]; b = g[k + lag][mm]; a = a - a.mean(); b = b - b.mean(); dd = np.sqrt((a * a).sum() * (b * b).sum())
                    if dd > 0: rs.append(float((a * b).sum() / dd))
                mean_r.append(float(np.mean(rs)) if rs else float("nan")); npairs.append(len(rs))
            first = next((i + 1 for i, x in enumerate(mean_r) if np.isfinite(x) and x < 0.2), None)
            res["volumes"][f"{d}/{key}/axis{ax}"] = {"n_slices": ns, "mean_r": mean_r, "n_pairs": npairs, "lag1_r": mean_r[0], "first_lag_r_lt_0.2": first}
            print(f"{d} {key} axis {ax}: n_slices {ns}, lag-1 r {mean_r[0]:.3f}, first lag r<0.2: {first} ({None if first is None else first * MM} mm), min pairs {min(npairs)}", flush=True)
firsts = {k: v["first_lag_r_lt_0.2"] for k, v in res["volumes"].items()}
assert all(x is not None for x in firsts.values()), "some volume never drops below r<0.2 within 64 lags"
G = max(firsts.values()); res.update(buffer_slices=G, buffer_mm=G * MM, buffer_rule="maximum over donors, contrasts (thionin, R2*) and axes of the first lag with mean r < 0.2 (intersection mask)", first_lags=firsts, argmax=[k for k, x in firsts.items() if x == G])
json.dump(res, open(OUT / "autocorr_mask.json", "w"), indent=1); print("BUFFER", G, "slices =", G * MM, "mm; from", res["argmax"], flush=True)
