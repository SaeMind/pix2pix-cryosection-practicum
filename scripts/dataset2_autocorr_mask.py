"""Brain-mask slice autocorrelation for ds003590 historecon nissl (read-only; no nibabel available, parses NIfTI-1 directly)."""
import gzip, json, struct, sys
import numpy as np

SRC = sys.argv[1]
OUT = sys.argv[2]
LAGS = range(1, 65)
MIN_PX = 100

with gzip.open(SRC, "rb") as f:
    raw = f.read()
assert struct.unpack("<i", raw[0:4])[0] == 348, "unexpected endianness/header"
dim = struct.unpack("<8h", raw[40:56]); datatype = struct.unpack("<h", raw[70:72])[0]; bitpix = struct.unpack("<h", raw[72:74])[0]
pixdim = struct.unpack("<8f", raw[76:108]); off = int(struct.unpack("<f", raw[108:112])[0])
print("dim", dim, "datatype", datatype, "bitpix", bitpix, "pixdim", pixdim[1:4], "vox_offset", off, flush=True)
assert bitpix == 8
n = int(np.prod(dim[1:dim[0] + 1]))
buf = np.frombuffer(raw, dtype=np.uint8, count=n * (3 if datatype == 128 else 1), offset=off)
if datatype == 128:
    vol = buf.reshape((3,) + tuple(dim[1:4]), order="F"); vol = np.moveaxis(vol, 0, -1)
else:
    vol = buf.reshape(tuple(dim[1:dim[0] + 1]), order="F")
assert vol.ndim == 4 and vol.shape[3] == 3, vol.shape
gray = vol.astype(np.float32).mean(axis=3); del vol, raw, buf
mask = gray > 0
print("shape", gray.shape, "nonzero fraction", float(mask.mean()), flush=True)

def axis_stats(ax):
    g = np.ascontiguousarray(np.moveaxis(gray, ax, 0)); m = np.ascontiguousarray(np.moveaxis(mask, ax, 0))
    ns = g.shape[0]; g = g.reshape(ns, -1); m = m.reshape(ns, -1)
    res = {}
    for kind in ("union", "intersection"):
        mean_r = []; npairs = []
        for lag in LAGS:
            rs = []
            for k in range(ns - lag):
                mm = (m[k] | m[k + lag]) if kind == "union" else (m[k] & m[k + lag])
                if mm.sum() < MIN_PX: continue
                a = g[k][mm]; b = g[k + lag][mm]
                a = a - a.mean(); b = b - b.mean(); d = np.sqrt((a * a).sum() * (b * b).sum())
                if d > 0: rs.append(float((a * b).sum() / d))
            mean_r.append(float(np.mean(rs)) if rs else float("nan")); npairs.append(len(rs))
        res[kind] = {"mean_r": mean_r, "n_pairs": npairs}
    return ns, res

out = {"source": SRC, "shape": list(gray.shape), "mask_rule": "gray(mean of 3 channels) > 0", "min_px_per_pair": MIN_PX, "axes": {}}
for ax in (0, 1, 2):
    ns, res = axis_stats(ax)
    out["axes"][str(ax)] = {"n_slices": ns, **res}
    for kind, v in res.items():
        r = v["mean_r"]
        l5 = next((i + 1 for i, x in enumerate(r) if x < 0.5), None); l2 = next((i + 1 for i, x in enumerate(r) if x < 0.2), None)
        print(f"axis {ax} {kind}: lag1={r[0]:.3f} r<0.5 at {l5} r<0.2 at {l2}", flush=True)
json.dump(out, open(OUT, "w"))
