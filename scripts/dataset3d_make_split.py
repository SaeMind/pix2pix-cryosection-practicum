"""Dataset #3 3D split (splits/dataset3d_split.json): per training donor ONE contiguous training region, ONE validation block of 48 coronal slices at an end of the donor's extent (the end is drawn with numpy default_rng(20261120)),
and the 35-slice buffer between them; the test donor is used whole (the same test slices as the 2D split: 359 for 15-2017, 384 for 12-2017). Extents, test slices and normalization constants are copied from the locked 2D split
(splits/dataset3_split.json, hash recorded); no volume is opened. Asserts zero overlap, buffer >= 35 slices and a training region >= 64 slices.
usage: pix2pix_env/bin/python -I scripts/dataset3d_make_split.py"""
import hashlib, json
import numpy as np
SEED, VAL_LEN, BUF, MIN_TRAIN = 20261120, 48, 35, 64
raw = open("splits/dataset3_split.json", "rb").read(); sp = json.loads(raw); rng = np.random.default_rng(SEED); doc = {"dataset": "Ahead brains R2* -> thionin, 3D", "declared": "2026-11-13, before 3D training", "seed": SEED, "split_axis": 1, "split_axis_status": sp["split_axis_status"],
    "source_2d_split": {"file": "splits/dataset3_split.json", "sha256": hashlib.sha256(raw).hexdigest()}, "buffer_slices": BUF, "val_block_slices": VAL_LEN, "folds": {}, "assertions": []}
for fold in ("A", "B"):
    f2 = sp["folds"][fold]; donor = f2["train_donor"]; lo, hi = sp["donors"][donor]["extent"]; side = ["front", "back"][int(rng.integers(2))]
    val = list(range(lo, lo + VAL_LEN)) if side == "front" else list(range(hi - VAL_LEN + 1, hi + 1))
    buf = list(range(val[-1] + 1, val[-1] + 1 + BUF)) if side == "front" else list(range(val[0] - BUF, val[0]))
    train = list(range(buf[-1] + 1, hi + 1)) if side == "front" else list(range(lo, buf[0]))
    allk = set(val) | set(buf) | set(train); assert len(allk) == len(val) + len(buf) + len(train) == hi - lo + 1 and min(allk) == lo and max(allk) == hi
    assert not set(train) & set(val) and not set(train) & set(buf) and not set(val) & set(buf)
    dist = int(np.abs(np.array(train)[:, None] - np.array(val)[None, :]).min()); assert dist >= BUF + 1, dist
    assert len(train) >= MIN_TRAIN and len(val) >= 40
    assert f2["test_donor"] != donor and len(f2["test_slices"]) == (359 if f2["test_donor"] == "152017" else 384)
    doc["folds"][fold] = {"train_donor": donor, "test_donor": f2["test_donor"], "extent": [lo, hi], "val_side": side, "train_slices": train, "val_slices": val, "buffer_slice_indices": buf, "buffer_slices": BUF, "test_slices": f2["test_slices"],
        "counts": {"train": len(train), "val": len(val), "buffer": len(buf), "test": len(f2["test_slices"])}, "train_region": [train[0], train[-1]], "val_block": [val[0], val[-1]], "min_index_distance_train_val": dist, "normalization": f2["normalization"],
        "normalization_source": "copied from the 2D locked split (R2* per donor; thionin high = 99.5th percentile of the training donor's 2D train slices); applied voxelwise at native resolution; no new constant is fitted"}
    print(fold, donor, "extent", lo, hi, "val", doc["folds"][fold]["val_block"], "buffer", buf[0], buf[-1], "train region", doc["folds"][fold]["train_region"], len(train), "min dist", dist)
doc["assertions"] = ["train, validation and buffer slices are disjoint and tile the donor's extent exactly", f"minimum train-to-validation index distance >= {BUF + 1} (35 slices between)", "training region >= 64 slices, validation block >= 40 slices", "test donor differs from training donor; test slices identical to the 2D split (359 / 384)"]
json.dump(doc, open("splits/dataset3d_split.json", "w"), indent=1); print("written splits/dataset3d_split.json")
