"""Read-only: largest contiguous training region per fold if one validation block and the 35-slice buffer are removed from the training donor's coronal extent, and how many 64x48x64 / 64x32x64 patch positions
with >= 50% tissue fall inside it. Extent from the 2D locked split JSON (donors[...].extent), cross-checked against the donor's R2* tissue extent (finite and > 0, >= 100 px per slice). Tissue mask for the counts = R2* (finite and > 0)
of the TRAINING donor only: no thionin volume is opened (15-2017 thionin is the fold A test target). Positions: non-overlapping (stride = patch edge) and half-overlap (stride = edge / 2) in x and z, windows along y from the region start.
usage: nice -n 19 pix2pix_env/bin/python -I scripts/dataset3d_extent_counts.py"""
import json, sys
import numpy as np
sys.path.insert(0, "."); from mpbench import dataset3_io as io
sp = json.load(open("splits/dataset3_split.json")); BUF = 35; out = {}
for fold, donor in (("A", "122017"), ("B", "152017")):
    v = io.Dataset3Volume("~/practicum_data/ahead", donor, "r2star"); vol = np.moveaxis(v._by_k, 0, 1); m = io.tissue_mask(vol); tp = m.sum(axis=(0, 2)); ok = np.where(tp >= 100)[0]
    lo, hi = sp["donors"][donor]["extent"]; print(f"fold {fold} donor {donor}: JSON extent {lo}-{hi} ({hi-lo+1} slices); R2* extent (>=100 px) {ok.min()}-{ok.max()} ({ok.max()-ok.min()+1}); slices inside JSON extent below 100 px in R2*: {int(((tp[lo:hi+1]) < 100).sum())}")
    res = []
    for V in (40, 48):
        for side in ("val_front", "val_back"):
            a, b = (lo + V + BUF, hi) if side == "val_front" else (lo, hi - V - BUF); val = (lo, lo + V - 1) if side == "val_front" else (hi - V + 1, hi)
            row = {"V": V, "side": side, "val": val, "region": (a, b), "length": b - a + 1}
            for name, (px, py, pz) in (("64x48x64", (64, 48, 64)), ("64x32x64", (64, 32, 64))):
                for sname, div in (("nonoverlap", 1), ("half_overlap", 2)):
                    sx, sy, sz = px // div, py // div, pz // div; n = n50 = 0
                    for y0 in range(a, b - py + 2, sy):
                        for x0 in range(0, vol.shape[0] - px + 1, sx):
                            for z0 in range(0, vol.shape[2] - pz + 1, sz):
                                n += 1; n50 += m[x0:x0 + px, y0:y0 + py, z0:z0 + pz].mean() >= 0.5
                    row[f"{name}_{sname}"] = {"positions": int(n), "tissue>=50%": int(n50)}
            res.append(row); print(json.dumps(row), flush=True)
    out[fold] = {"donor": donor, "rows": res}
json.dump(out, open("outputs/dataset3/extent_counts_3d.json", "w"), indent=1, default=lambda o: list(o))
