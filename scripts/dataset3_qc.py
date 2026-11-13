"""Dataset #3 (Ahead brains, MNI 2009b 0.5 mm files) read-only QC: intensity stats, coronal tissue-mask Dice (thionin vs R2*), QC figures, section-sampling residuals.
Axis 1 (RAS A-P) is treated as the coronal axis: UNVERIFIED anatomically. Nothing under ~/practicum_data is modified.
usage: nice -n 19 pix2pix_env/bin/python scripts/dataset3_qc.py   -> outputs/dataset3/{qc_<donor>_z<k>.png, dice_coronal_<donor>.csv, qc_summary.json}
Tissue mask rule (both contrasts): finite and > 0 (exact zeros are background; both files are ~75% exact zeros)."""
import csv, json
from pathlib import Path
import nibabel as nib
import numpy as np
from scipy import ndimage as ndi
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]; D = Path("~/practicum_data/ahead").expanduser(); OUT = ROOT / "outputs/dataset3"; OUT.mkdir(parents=True, exist_ok=True)
DONORS = ("122017", "152017"); AX = 1; MIN_PX = 100
NAMES = {"T": "thionin-mni2009b", "R2": "MRI-quantitative-R2star-mni2009b", "R1": "MRI-quantitative-R1-mni2009b", "PD": "MRI-proton-density-mni2009b"}


def load(d, k): return np.asarray(nib.load(str(D / f"mni_{d}" / f"Ahead_brain_{d}_{NAMES[k]}.nii.gz")).dataobj, dtype=np.float32)


def mask_of(v): return np.isfinite(v) & (v > 0)


def acf(x, maxlag):
    out = []
    for lag in range(1, maxlag + 1):
        a, b = x[:-lag], x[lag:]; ok = np.isfinite(a) & np.isfinite(b)
        if ok.sum() < 10: out.append(float("nan")); continue
        a, b = a[ok] - a[ok].mean(), b[ok] - b[ok].mean(); d = np.sqrt((a * a).sum() * (b * b).sum()); out.append(float((a * b).sum() / d) if d > 0 else float("nan"))
    return out


def residual_curve(S, M, ax):
    s = np.moveaxis(S, ax, 0); m = np.moveaxis(M, ax, 0); r = np.full(s.shape[0], np.nan)
    for k in range(1, s.shape[0] - 1):
        mm = m[k - 1] & m[k] & m[k + 1]
        if mm.sum() >= MIN_PX: r[k] = float(np.abs(s[k] - 0.5 * (s[k - 1] + s[k + 1]))[mm].mean())
    return r


def detrend(r, win=15):
    x = r.copy(); idx = np.arange(len(x)); ok = np.isfinite(x)
    if ok.sum() < 10: return x
    xi = np.interp(idx, idx[ok], x[ok]); med = ndi.median_filter(xi, size=win, mode="nearest"); out = xi - med; out[~ok] = np.nan; return out


def periodicity(r, maxlag=40):
    d = detrend(r); a = acf(d, maxlag); a_arr = np.array(a)
    peaks = [(l + 1, a[l]) for l in range(1, maxlag - 1) if np.isfinite(a[l]) and a[l] > 0.2 and a[l] >= a[l - 1] and a[l] >= a[l + 1]]
    peaks = sorted(peaks, key=lambda t: -t[1])[:5]
    clear = False
    if peaks:
        p = peaks[0][0]
        if peaks[0][1] > 0.3 and 2 * p <= maxlag and np.nanmax(a_arr[max(2 * p - 2, 0):min(2 * p + 1, maxlag)]) > 0.2: clear = True
    return {"acf_lag1_to_40": [round(x, 3) for x in a], "peaks_lag_acf_top5": [(int(p), round(v, 3)) for p, v in peaks], "pattern": "clear periodic peak with harmonic" if clear else "UNVERIFIED (no clear pattern by the stated rule)"}


summary = {"mask_rule": "finite and > 0", "coronal_axis": "axis 1 (RAS A-P); UNVERIFIED", "donors": {}}
vols = {}
for d in DONORS:
    V = {k: load(d, k) for k in NAMES}; M = {k: mask_of(v) for k, v in V.items()}; info = {"volumes": {}}
    print(f"=== donor {d}", flush=True)
    for k, v in V.items():
        fin = v[np.isfinite(v)]; nz = [int(((np.moveaxis(v, a, 0) != 0) & np.isfinite(np.moveaxis(v, a, 0))).reshape(v.shape[a], -1).any(axis=1).sum()) for a in range(3)]
        st = dict(min=float(fin.min()), max=float(fin.max()), mean=float(fin.mean()), frac_exact_zero=float((v == 0).mean()), n_nan=int((~np.isfinite(v)).sum()), nonempty_slices_ax0_ax1_ax2=nz, n_slices=list(v.shape))
        info["volumes"][k] = st
        print(f"  {NAMES[k]:36s} min {st['min']:.5g} max {st['max']:.5g} mean {st['mean']:.5g} zeros {st['frac_exact_zero']:.4f} nan {st['n_nan']} nonempty slices (ax0/ax1/ax2) {nz} of {list(v.shape)}", flush=True)
    T, R = V["T"], V["R2"]; mt, mr = M["T"], M["R2"]; s1t = np.moveaxis(mt, AX, 0); s1r = np.moveaxis(mr, AX, 0); dice = {}
    for k in range(s1t.shape[0]):
        a, b = s1t[k], s1r[k]
        if a.sum() + b.sum() == 0: continue
        dice[k] = float(2 * (a & b).sum() / (a.sum() + b.sum()))
    ks = sorted(dice); vals = np.array([dice[k] for k in ks]); ext = [min(k for k in ks if s1t[k].sum() > 0), max(k for k in ks if s1t[k].sum() > 0)]
    pos = {q: int(round(ext[0] + q * (ext[1] - ext[0]))) for q in (0.25, 0.5, 0.75)}
    with open(OUT / f"dice_coronal_{d}.csv", "w", newline="") as f:
        w = csv.writer(f); w.writerow(["coronal_k", "thionin_mask_px", "r2star_mask_px", "dice"]); [w.writerow([k, int(s1t[k].sum()), int(s1r[k].sum()), f"{dice[k]:.4f}"]) for k in ks]
    print(f"  tissue extent (thionin mask) coronal slices {ext[0]}..{ext[1]} ({ext[1] - ext[0] + 1}); Dice slices {len(ks)}; median {np.median(vals):.4f} mean {vals.mean():.4f} min {vals.min():.4f} p5 {np.percentile(vals, 5):.4f} p25 {np.percentile(vals, 25):.4f} p75 {np.percentile(vals, 75):.4f}", flush=True)
    print("  Dice per coronal slice (k:dice):", flush=True)
    for i in range(0, len(ks), 10): print("   " + "  ".join(f"{k}:{dice[k]:.3f}" for k in ks[i:i + 10]), flush=True)
    for q, k in pos.items():
        t = T[:, k, :]; r = R[:, k, :]; m = mt[:, k, :]
        win = lambda im, mm: np.clip((im - np.percentile(im[mm], 1)) / max(np.percentile(im[mm], 99) - np.percentile(im[mm], 1), 1e-9), 0, 1) * mm if mm.any() else im * 0
        g = ndi.gaussian_filter(t, 1.0); gm = np.hypot(ndi.sobel(g, 0), ndi.sobel(g, 1)); edge = gm > np.percentile(gm[m], 85) if m.any() else gm > 1e9; edge &= ndi.binary_dilation(m, iterations=1)
        rgb = np.stack([win(r, mr[:, k, :])] * 3, -1); rgb[edge] = [1, 0, 0]
        fig, axs = plt.subplots(1, 3, figsize=(10.5, 4.2))
        for a_, im, kw, tt in ((axs[0], win(t, m).T, dict(cmap="gray"), "thionin (Nissl), 1-99% window"), (axs[1], win(r, mr[:, k, :]).T, dict(cmap="gray"), "R2*, 1-99% window"), (axs[2], rgb.transpose(1, 0, 2), {}, "thionin edges (red) on R2*")):
            a_.imshow(im, origin="lower", **kw); a_.set_title(tt, fontsize=8); a_.set_xticks([]); a_.set_yticks([])
        fig.suptitle(f"Ahead {d} coronal slice {k} (axis 1, UNVERIFIED), {int(q * 100)}% of tissue extent; mask Dice {dice[k]:.3f}", fontsize=9)
        fig.text(0.01, 0.01, "Display window only; MNI 2009b 0.5 mm resampled data; registration accuracy UNVERIFIED. Edges: Sobel of Gaussian-smoothed thionin, top 15% inside mask.", fontsize=6); fig.tight_layout(rect=(0, 0.03, 1, 0.94)); fig.savefig(OUT / f"qc_{d}_z{k}.png", dpi=130); plt.close(fig)
    info.update(coronal_extent=ext, n_dice_slices=len(ks), dice_median=float(np.median(vals)), dice_mean=float(vals.mean()), dice_min=float(vals.min()), qc_slices={str(int(q * 100)): k for q, k in pos.items()}, qc_slice_dice={str(int(q * 100)): dice[k] for q, k in pos.items()})
    # step 2: sampling residuals per axis on thionin
    info["sampling"] = {}
    for ax in range(3):
        r = residual_curve(T, mt, ax); p = periodicity(r); info["sampling"][str(ax)] = {"n_valid": int(np.isfinite(r).sum()), "r_mean": float(np.nanmean(r)), **p}
        print(f"  sampling residual axis {ax}: valid {int(np.isfinite(r).sum())}/{len(r)}, mean r {np.nanmean(r):.4f}; top peaks (lag, acf) {p['peaks_lag_acf_top5']}; acf lags 1-12 {p['acf_lag1_to_40'][:12]} -> {p['pattern']}", flush=True)
    summary["donors"][d] = info; vols[d] = {"R2": R, "R1": V["R1"], "T": T}
# cross-donor contrast scale / sign check (both donors are in the same MNI template space; input contrasts only)
a, b = vols["122017"]["R2"], vols["152017"]["R2"]; both = (a > 0) & (b > 0)
cd = {"R2star_voxelwise_pearson_12_vs_15_over_joint_positive_voxels": float(np.corrcoef(a[both], b[both])[0, 1]), "R2star_median_12": float(np.median(a[a > 0])), "R2star_median_15": float(np.median(b[b > 0])), "n_joint_voxels": int(both.sum())}
a1, b1 = vols["122017"]["R1"], vols["152017"]["R1"]; bo = (a1 > 0) & (b1 > 0)
cd.update(R1_voxelwise_pearson_12_vs_15=float(np.corrcoef(a1[bo], b1[bo])[0, 1]), R1_median_12=float(np.median(a1[a1 > 0])), R1_median_15=float(np.median(b1[b1 > 0])))
for d in DONORS:
    T, R = vols[d]["T"], vols[d]["R2"]; both = (T > 0) & (R > 0); cd[f"thionin_vs_R2star_pearson_{d}"] = float(np.corrcoef(T[both], R[both])[0, 1])
summary["cross_donor"] = cd; print("=== cross-donor input scale/sign check:", json.dumps(cd, indent=1), flush=True)
json.dump(summary, open(OUT / "qc_summary.json", "w"), indent=1)
