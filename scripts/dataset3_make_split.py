"""Dataset #3 (Ahead brains, MNI 2009b 0.5 mm) two-donor leave-one-donor-out split along the coronal axis (axis 1, RAS A-P; UNVERIFIED anatomically). Declared before any Dataset #3 scoring.
Input R2* only, target thionin (1 channel). Fold A: train 12-2017, test 15-2017. Fold B: train 15-2017, test 12-2017.
Rule per training donor: usable slice = thionin tissue mask >= 100 px AND R2* tissue mask >= 100 px (tissue = finite and > 0); extent = first..last usable slice; 5 equal contiguous blocks separated by G excluded slices (G = buffer from outputs/dataset3/autocorr_mask.json);
one block -> validation, drawn with numpy.random.default_rng(20261114).integers(0, 5), donor 12-2017 first, then 15-2017; the other 4 blocks -> train. The whole test donor (all its usable slices) is the test set of the fold.
Normalization (amended 2026-11-12 before any training or scoring; the first draft fitted R2* constants on the training donor only and was never locked because the donors' R2* scales differ ~850x):
  R2* INPUT is normalized per donor from that donor's own R2* values only (low/high = 1st / 99.5th percentile of positive R2*; training donor: its train slices; test donor: all its usable slices; input statistics, no thionin used).
  thionin TARGET constant (high = 99.5th percentile of positive thionin, low = 0) is fitted on the training donor's train slices only and used for the test donor.
usage: nice -n 19 pix2pix_env/bin/python scripts/dataset3_make_split.py  -> splits/dataset3_split.json"""
import json
from pathlib import Path
import nibabel as nib
import numpy as np

ROOT = Path(__file__).resolve().parents[1]; D = Path("~/practicum_data/ahead").expanduser(); SEED, N_BLOCKS, AX, MIN_PX = 20261114, 5, 1, 100
G = json.load(open(ROOT / "outputs/dataset3/autocorr_mask.json"))["buffer_slices"]; MM = 0.5
DON = ("122017", "152017"); rng = np.random.default_rng(SEED); val_block = {d: int(rng.integers(0, N_BLOCKS)) for d in DON}


def load(d, nm): return np.asarray(nib.load(str(D / f"mni_{d}" / f"Ahead_brain_{d}_{nm}-mni2009b.nii.gz")).dataobj, dtype=np.float32)


V, info = {}, {}
for d in DON:
    T, R = load(d, "thionin"), load(d, "MRI-quantitative-R2star"); mt = np.isfinite(T) & (T > 0); mr = np.isfinite(R) & (R > 0)
    ct = np.moveaxis(mt, AX, 0).reshape(T.shape[AX], -1).sum(1); cr = np.moveaxis(mr, AX, 0).reshape(T.shape[AX], -1).sum(1); usable = (ct >= MIN_PX) & (cr >= MIN_PX); nz = np.nonzero(usable)[0]
    lo, hi = int(nz.min()), int(nz.max()); L = hi - lo + 1; avail = L - (N_BLOCKS - 1) * G; base, rem = divmod(avail, N_BLOCKS); assert base > 0
    lens = [base + (1 if i < rem else 0) for i in range(N_BLOCKS)]; blocks, s = [], lo
    for n in lens: blocks.append((s, s + n - 1)); s += n + G
    assert blocks[-1][1] == hi
    V[d] = dict(T=T, R=R, usable=usable, ext=(lo, hi), blocks=blocks)
    info[d] = {"extent": [lo, hi], "n_extent_slices": L, "n_usable_slices": int(usable.sum()), "n_empty_inside_extent": int(L - usable[lo:hi + 1].sum()), "blocks": [list(b) for b in blocks], "val_block_index": val_block[d]}


def idx_of(d, kind):
    out = []
    for i, (a, b) in enumerate(V[d]["blocks"]):
        if (kind == "val") == (i == val_block[d]): out += list(range(a, b + 1))
    return sorted(out)


folds = {}
for name, tr, te in (("A", "122017", "152017"), ("B", "152017", "122017")):
    train_g, val_g = idx_of(tr, "train"), idx_of(tr, "val"); us = V[tr]["usable"]; tus = V[te]["usable"]
    train = [k for k in train_g if us[k]]; val = [k for k in val_g if us[k]]; test = [int(k) for k in np.nonzero(tus)[0]]
    assert tr != te and not (set(train) & set(val)), "train/val overlap"
    dmin = min(abs(x - y) for x in train for y in val); assert dmin >= G + 1, ("buffer violated", dmin, G)
    assert set(train + val) <= set(range(V[tr]["ext"][0], V[tr]["ext"][1] + 1)) and all(us[k] for k in train + val) and all(tus[k] for k in test)
    assert not (set(train) | set(val)) & set() and len(train) > 0 and len(val) > 0 and len(test) > 0
    # normalization: R2* per donor from its own input values; thionin from the training donor's train slices only
    sl = np.zeros(V[tr]["T"].shape[AX], bool); sl[train] = True; Rm = np.moveaxis(V[tr]["R"], AX, 0)[sl]; Tm = np.moveaxis(V[tr]["T"], AX, 0)[sl]
    rpos = Rm[np.isfinite(Rm) & (Rm > 0)]; tpos = Tm[np.isfinite(Tm) & (Tm > 0)]; r_lo, r_hi = [float(x) for x in np.percentile(rpos, (1, 99.5))]; t_hi = float(np.percentile(tpos, 99.5))
    Rt = np.moveaxis(V[te]["R"], AX, 0)[V[te]["usable"]]; rt = Rt[np.isfinite(Rt) & (Rt > 0)]; rt_lo, rt_hi = [float(x) for x in np.percentile(rt, (1, 99.5))]
    folds[name] = {"train_donor": tr, "test_donor": te, "train_slices": train, "val_slices": val, "test_slices": test,
                   "counts": {"train": len(train), "val": len(val), "test": len(test), "train_grid_slices": len(train_g), "val_grid_slices": len(val_g)},
                   "min_index_distance_train_val": int(dmin), "buffer_slices": G,
                   "normalization": {"rule": "x_norm = clip((x - low) / (high - low), 0, 1) inside the tissue mask; outside = 0",
                                     "r2star_input_train_donor": {"donor": tr, "fitted_on": f"its {len(train)} train slices, R2* only", "low_p1": r_lo, "high_p99.5": r_hi},
                                     "r2star_input_test_donor": {"donor": te, "fitted_on": f"all its {len(test)} usable slices, R2* only (input statistics; no thionin values used)", "low_p1": rt_lo, "high_p99.5": rt_hi},
                                     "thionin_target": {"fitted_on": f"donor {tr}, train slices only", "low": 0.0, "high_p99.5": t_hi}},
                   "pre_amendment_diagnostic": {"note": "with R2* constants fitted on the training donor only, test inputs were degenerate (observed before any training; draft never locked)", "fraction_test_inputs_above_train_p99.5": float((rt > r_hi).mean()), "fraction_test_inputs_below_train_p1": float((rt < r_lo).mean()), "test_donor_median_positive_r2star": float(np.median(rt)), "train_donor_median_positive_r2star": float(np.median(rpos))}}
    print(name, json.dumps({k: folds[name][k] for k in ("train_donor", "test_donor", "counts", "min_index_distance_train_val", "normalization")}), flush=True)
out = {"dataset": "Ahead brains 12-2017 and 15-2017, MNI 2009b 0.5 mm files (records 10.21942/uva.16834186 and 10.21942/uva.14260088)", "declared": "before Dataset #3 scoring", "split_axis": AX, "split_axis_status": "UNVERIFIED (axis 1 of the RAS-oriented volumes; sectioning axis not stated in the files)",
       "task": "input R2* only (1 channel), target thionin (1 channel); atlas labels and other contrasts are not used", "amendment": "2026-11-12, before any training or scoring: R2* input normalized per donor from its own R2* values; thionin target constant from the training donor only (first draft, never locked, fitted R2* on the training donor only)", "seed": SEED, "n_blocks_per_training_donor": N_BLOCKS, "buffer_slices": G, "buffer_mm": G * MM, "buffer_source": "outputs/dataset3/autocorr_mask.json (max over donors, contrasts, axes of the first lag with mean r < 0.2)",
       "tissue_mask_rule": "finite and > 0", "usable_slice_rule": f"thionin tissue mask >= {MIN_PX} px and R2* tissue mask >= {MIN_PX} px", "donors": info, "folds": folds,
       "assertions": "zero train/val overlap, min train-val index distance >= buffer + 1, test donor != training donor, all slices usable and inside the training donor's extent: passed in scripts/dataset3_make_split.py",
       "note": "Counts are coronal grid slices of the 0.5 mm resampled volumes, not physical sections. Registration accuracy UNVERIFIED."}
Path(ROOT / "splits").mkdir(exist_ok=True); json.dump(out, open(ROOT / "splits/dataset3_split.json", "w"), indent=1); print("wrote splits/dataset3_split.json")
