"""Dataset #2 (ds003590, historecon nissl) blocked split along axis 2. Declared before any Dataset #2 scoring.
Usage: dataset2_make_split.py NISSL.nii.gz AUTOCORR.json OUT.json
Rule: extent = first..last axis-2 slice with any brain pixel (gray > 0). Buffer G = max over axes of the first lag with mean r < 0.2
(intersection mask), read from AUTOCORR.json. N_BLOCKS equal contiguous blocks separated by G excluded slices; block->split assignment
by a seeded permutation. Axis 2 is the INFERRED sectioning axis (UNVERIFIED: README does not state it)."""
import gzip, json, struct, sys
import numpy as np

SEED, N_BLOCKS, LABELS = 20261111, 7, ["train"] * 4 + ["val"] + ["test"] * 2
AX = 2
nissl, ac_path, out_path = sys.argv[1:4]

ac = json.load(open(ac_path))
lag02 = {a: next(i + 1 for i, x in enumerate(v["intersection"]["mean_r"]) if x < 0.2) for a, v in ac["axes"].items()}
G = max(lag02.values())

raw = gzip.open(nissl, "rb").read()
dim = struct.unpack("<8h", raw[40:56]); off = int(struct.unpack("<f", raw[108:112])[0])
vol = np.frombuffer(raw, np.uint8, int(np.prod(dim[1:5])), off).reshape(dim[1:5], order="F")
cnt = (vol.max(axis=3) > 0).sum(axis=(0, 1))
nz = np.nonzero(cnt)[0]; lo, hi = int(nz.min()), int(nz.max()); L = hi - lo + 1
usable = L - (N_BLOCKS - 1) * G; base, rem = divmod(usable, N_BLOCKS)
lens = [base + (1 if i < rem else 0) for i in range(N_BLOCKS)]
blocks, s = [], lo
for n in lens:
    blocks.append((s, s + n - 1)); s += n + G
assert blocks[-1][1] == hi
labels = list(np.random.default_rng(SEED).permutation(LABELS))
split = {k: [] for k in ("train", "val", "test")}
for (a, b), lab in zip(blocks, labels): split[str(lab)].append([a, b])
idx = {k: sorted(i for a, b in v for i in range(a, b + 1)) for k, v in split.items()}
nonempty = {k: [i for i in v if cnt[i] > 0] for k, v in idx.items()}
# zero-overlap and buffer assertions
names = list(idx)
for i, p in enumerate(names):
    for q in names[i + 1:]:
        assert not (set(idx[p]) & set(idx[q])), (p, q)
        d = min(abs(x - y) for x in idx[p] for y in idx[q]); assert d >= G + 1, (p, q, d)
mind = {f"{p}-{q}": min(abs(x - y) for x in idx[p] for y in idx[q]) for i, p in enumerate(names) for q in names[i + 1:]}
out = {"dataset": "ds003590 sub-01 historecon nissl (non-revision)", "declared": "before Dataset #2 scoring", "split_axis": AX,
       "split_axis_status": "UNVERIFIED (inferred from lowest lag-1 r and empty slices; README does not state the sectioning axis)",
       "seed": SEED, "n_blocks": N_BLOCKS, "block_labels_before_shuffle": LABELS, "buffer_slices": G, "buffer_mm": G * 0.25,
       "buffer_rule": "max over axes 0-2 of first lag with mean r<0.2, brain-mask intersection (both slices nonzero); per-axis lags: " + json.dumps(lag02),
       "extent_axis2": [lo, hi], "extent_rule": "first/last axis-2 slice with any nonzero nissl voxel",
       "blocks": [{"range": list(b), "split": str(l)} for b, l in zip(blocks, labels)],
       "ranges": split, "grid_slices": {k: len(v) for k, v in idx.items()}, "nonempty_slices": {k: len(v) for k, v in nonempty.items()},
       "nonempty_slice_indices": nonempty, "min_index_distance_between_splits": mind, "zero_overlap_assertion": "passed",
       "note": "Counts are axis-2 grid slices (0.25 mm); physical section count is UNVERIFIED. Within-donor split; no generalization claim."}
json.dump(out, open(out_path, "w"), indent=1)
print(json.dumps({k: out[k] for k in ("buffer_slices", "buffer_rule", "extent_axis2", "blocks", "grid_slices", "nonempty_slices", "min_index_distance_between_splits")}, indent=1))
