"""Dataset #3 loader tests. Synthetic volumes only for the logic tests (no Ahead files needed); one real-data test skips if ~/practicum_data/ahead or the locked split is absent."""
import copy, gzip, hashlib, json, logging, struct, sys
from pathlib import Path
import numpy as np
import pytest
from mpbench import dataset3_io as io
from mpbench.adapters import dataset3 as d3
from mpbench.schema import SchemaError

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "scripts"))
import dataset3_common as common   # noqa: E402

SHAPE = (8, 120, 6)   # voxel axes 0, 1 (coronal), 2


def write_nifti(path, data, zooms=(0.5, 0.5, 0.5)):
    hdr = bytearray(352); struct.pack_into("<i", hdr, 0, 348); shape = data.shape
    struct.pack_into("<8h", hdr, 40, *([len(shape)] + list(shape) + [1] * (7 - len(shape)))); struct.pack_into("<h", hdr, 70, 16); struct.pack_into("<h", hdr, 72, 32)
    struct.pack_into("<8f", hdr, 76, 1, *zooms, 0, 0, 0, 0); struct.pack_into("<f", hdr, 108, 352.0); struct.pack_into("<2f", hdr, 112, 1.0, 0.0)
    struct.pack_into("<h", hdr, 254, 1); aff = np.diag([zooms[0], zooms[1], zooms[2], 1.0]); struct.pack_into("<12f", hdr, 280, *aff[:3].ravel()); hdr[344:348] = b"n+1\0"
    with gzip.open(path, "wb") as f: f.write(bytes(hdr) + np.asfortranarray(data.astype(np.float32)).tobytes(order="F"))


def make_volume(seed, scale, extent=(5, 114), nan_at=None, empty=()):
    rng = np.random.default_rng(seed); v = np.zeros(SHAPE, np.float32)
    for k in range(extent[0], extent[1] + 1):
        if k in empty: continue
        v[1:7, k, 1:5] = (rng.random((6, 4)) * 0.9 + 0.1) * scale
    if nan_at is not None: v[nan_at] = np.nan
    return v


def build_world(tmp_path, r2_scale=(100.0, 0.1), nan_thionin=False, empty_r2_train=(), write_test_thionin=False):
    """Two synthetic donors (122017: R2* scale r2_scale[0], 152017: r2_scale[1]), a locked split JSON, a lock file and SHA256SUMS.txt under tmp_path."""
    data = tmp_path / "data"; vols = {}
    for i, (d, sc) in enumerate(zip(io.DONORS, r2_scale)):
        (data / f"mni_{d}").mkdir(parents=True)
        vols[(d, "r2star")] = make_volume(10 + i, sc, empty=empty_r2_train if d == "122017" else ())
        vols[(d, "thionin")] = make_volume(20 + i, 50.0, nan_at=(2, 10, 2) if (nan_thionin and d == "122017") else None)
    sums = []
    for (d, c), v in vols.items():
        if c == "thionin" and d == "152017" and not write_test_thionin: continue   # fold A's test-donor target is deliberately absent
        p = data / f"mni_{d}" / io.FILES[c].format(d=d); write_nifti(p, v); sums.append(f"{io.sha256_file(p)}  mni_{d}/{p.name}")
    (data / "SHA256SUMS.txt").write_text("\n".join(sums) + "\n")
    # fold A: train donor 122017, test donor 152017 (R2* only). Fold B is built the other way but the test run only exercises fold A's loader and B's assertions.
    train, val, test = list(range(5, 15)) + list(range(55, 65)), list(range(100, 110)), list(range(10, 111))
    def folds_entry(tr, te):
        r_tr = io.fit_percentiles((io.clean(vols[(tr, "r2star")][:, k, :]) for k in train), (1, 99.5)); r_te = io.fit_percentiles((io.clean(vols[(te, "r2star")][:, k, :]) for k in test), (1, 99.5))
        t_hi = io.fit_percentiles((io.clean(vols[(tr, "thionin")][:, k, :]) for k in train), (99.5,))[0]
        return {"train_donor": tr, "test_donor": te, "train_slices": train, "val_slices": val, "test_slices": test,
                "normalization": {"r2star_input_train_donor": {"low_p1": r_tr[0], "high_p99.5": r_tr[1]}, "r2star_input_test_donor": {"low_p1": r_te[0], "high_p99.5": r_te[1]}, "thionin_target": {"high_p99.5": t_hi}}}
    doc = {"buffer_slices": 35, "donors": {d: {"extent": [5, 114]} for d in io.DONORS}, "folds": {"A": folds_entry("122017", "152017"), "B": folds_entry("152017", "122017")}}
    (tmp_path / "splits").mkdir(); sp = tmp_path / "splits/dataset3_split.json"; sp.write_text(json.dumps(doc, indent=1))
    (tmp_path / "LOCK_HASHES.txt").write_text("# test lock\n" + f"{hashlib.sha256(sp.read_bytes()).hexdigest()}  splits/dataset3_split.json\n")
    return data, doc, vols


def make_fold(tmp_path, fold="A", **kw):
    data, doc, vols = build_world(tmp_path, **kw); return common.Dataset3Fold(fold, data_dir=data, repo_root=tmp_path, verify_geometry=False), data, doc, vols


def test_shapes_dtypes_and_ids(tmp_path):
    f, _, doc, _ = make_fold(tmp_path)
    ids, A, B = f.arrays("train")
    assert A.shape == B.shape == (20, 256, 256) and A.dtype == B.dtype == np.uint8 and len(ids) == 20 and ids[0] == "122017/y005"
    vids, VA, VB = f.arrays("val"); assert VA.shape == (10, 256, 256) and vids[-1] == "122017/y109"
    tids, TA = f.test_inputs(); assert TA.shape == (101, 256, 256) and TA.dtype == np.uint8 and tids[0] == "152017/y010"
    m = B > 0; assert m.any() and (A > 0).any() and B.max() <= 255
    # rows 0 and 255 are padding: slice is 8 x 6 native (rows = axis 0), longer side 8 -> 256, other side round(6 * 32) = 192 centred
    assert not A[:, :, :32].any() and not A[:, :, 224:].any() and A[:, :, 32:224].any()


def test_normalization_is_per_donor_and_has_no_test_target(tmp_path, monkeypatch):
    opened = []; orig = io.read_nifti
    monkeypatch.setattr(io, "read_nifti", lambda p: (opened.append(str(p)), orig(p))[1])
    f, _, doc, _ = make_fold(tmp_path, r2_scale=(100.0, 0.1))   # donors' R2* differ 1000-fold
    assert not any("152017" in p and "thionin" in p for p in opened), opened            # the test donor's thionin was never opened (the file does not even exist)
    assert any("152017" in p and "R2star" in p for p in opened) and any("122017" in p and "thionin" in p for p in opened)
    _, A, _ = f.arrays("train"); _, TA = f.test_inputs()
    # per-donor scaling: the 1000-fold smaller donor still spans the same normalized range (a training-donor-only fit would give a constant input)
    assert A.max() >= 250 and TA.max() >= 250 and TA.mean() > 0.3 * A.mean()
    n = doc["folds"]["A"]["normalization"]; assert f.r2_train == pytest.approx((n["r2star_input_train_donor"]["low_p1"], n["r2star_input_train_donor"]["high_p99.5"]))
    assert f.t_high == pytest.approx(n["thionin_target"]["high_p99.5"])


def test_split_guard_refuses_test_target(tmp_path):
    f, _, doc, _ = make_fold(tmp_path)
    with pytest.raises(io.TargetAccessError): f.arrays("test")
    with pytest.raises(io.TargetAccessError): d3.records_from_split(doc, "A", ("test",))
    with pytest.raises(io.TargetAccessError): f.records(("train", "test"))
    recs = f.records(("test",), inputs_only=True)
    assert len(recs) == 101 and all("target_withheld" in r.flags and r.target_path == d3.WITHHELD and "thionin" not in r.target_path for r in recs)
    for r in recs[:3]: r.validate()
    for r in f.records(("train", "val"))[:3]: r.validate()
    assert d3.fold_from_split(doc, "A").ids["train"] and d3.manifest_from_split(doc, "A").pair_count_verified == 0


def test_nan_voxels_are_background(tmp_path):
    f, data, _, vols = make_fold(tmp_path, nan_thionin=True)
    vol = io.Dataset3Volume(data, "122017", "thionin", verify_geometry=False)
    assert vol.n_nonfinite == 1 and np.isfinite(vol.slice(10)).all() and vol.slice(10)[2, 2] == 0 and not io.tissue_mask(vol._by_k[10])[2, 2]
    _, A, B = f.arrays("train"); assert B.dtype == np.uint8 and np.isfinite(f.t_high) and np.isfinite(f.r2_train).all()
    x = io.normalize(np.array([[np.nan, -1.0, 0.0, 5.0, 100.0]], np.float32), 1.0, 10.0); assert x.tolist() == [[0.0, 0.0, 0.0, pytest.approx(4.0 / 9.0), 1.0]]


def test_empty_slices_are_skipped_and_logged(tmp_path, caplog):
    with caplog.at_level(logging.WARNING, logger="mpbench.dataset3"):
        f, _, _, _ = make_fold(tmp_path, empty_r2_train=(7, 62))
    assert (("train", 7, "empty r2star") in f.skipped) and (("train", 62, "empty r2star") in f.skipped) and 7 not in f.train_slices and 62 not in f.train_slices
    assert len(f.train_slices) == 18 and "skip train slice 7" in caplog.text
    ids, A, B = f.arrays("train"); assert A.shape[0] == 18 and "122017/y007" not in ids


def test_hash_mismatch_raises(tmp_path):
    data, doc, _ = build_world(tmp_path)
    sp = tmp_path / "splits/dataset3_split.json"; changed = json.loads(sp.read_text()); changed["note"] = "edited"; sp.write_text(json.dumps(changed))
    with pytest.raises(d3.SplitError, match="locked split was changed"): common.Dataset3Fold("A", data_dir=data, repo_root=tmp_path, verify_geometry=False)
    (tmp_path / "LOCK_HASHES.txt").write_text("# no entry\n")
    with pytest.raises(d3.SplitError, match="no entry"): d3.load_locked_split(repo_root=tmp_path)


def test_data_file_hash_mismatch_raises(tmp_path):
    data, doc, vols = build_world(tmp_path)
    p = data / "mni_122017" / io.FILES["r2star"].format(d="122017"); write_nifti(p, vols[("122017", "r2star")] * 2.0)
    with pytest.raises(ValueError, match="sha256"): common.Dataset3Fold("A", data_dir=data, repo_root=tmp_path, verify_geometry=False)


def test_split_assertions(tmp_path):
    _, doc, _ = build_world(tmp_path)
    d3.assert_split(doc)
    bad = copy.deepcopy(doc); bad["folds"]["A"]["val_slices"] = [14] + bad["folds"]["A"]["val_slices"]
    with pytest.raises(d3.SplitError, match="share slice"): d3.assert_split(bad)
    bad = copy.deepcopy(doc); bad["folds"]["A"]["val_slices"] = list(range(99, 109))   # distance 99 - 64 = 35 < 36
    with pytest.raises(d3.SplitError, match="buffer"): d3.assert_split(bad)
    bad = copy.deepcopy(doc); bad["buffer_slices"] = 20
    with pytest.raises(d3.SplitError, match="expected 35"): d3.assert_split(bad)
    bad = copy.deepcopy(doc); bad["folds"]["B"]["test_donor"] = "152017"
    with pytest.raises(d3.SplitError, match="donors"): d3.assert_split(bad)
    bad = copy.deepcopy(doc); bad["donors"]["122017"]["extent"] = [5, 100]
    with pytest.raises(d3.SplitError, match="extent"): d3.assert_split(bad)


def test_resize_rule():
    x = np.zeros((8, 6), np.float32); x[2:6, 1:5] = 0.5
    a, b = io.to_grid(x), io.to_grid(x.copy())
    assert a.shape == (256, 256) and a.dtype == np.uint8 and np.array_equal(a, b)            # same function for input and target
    assert not a[:, :32].any() and not a[:, 224:].any() and a.max() == 128                   # centred, zero padded; round(255 * 0.5) = 128
    w = np.zeros((6, 8), np.float32); w[1:5, 2:6] = 1.0; g = io.to_grid(w)
    assert g.shape == (256, 256) and not g[:32].any() and not g[224:].any()                  # longer side is the columns


def test_baselines_fit_train_only_arrays():
    rng = np.random.default_rng(0); A = rng.integers(0, 256, (4, 256, 256), dtype=np.uint8); B = (A // 2).astype(np.uint8); mean_img, lut = common.fit_baselines(A, B)
    assert mean_img.shape == (256, 256) and mean_img.dtype == np.float32 and lut.shape == (256,)
    assert lut[100] == pytest.approx(50 / 255.0, abs=1e-6) and np.all(np.diff(lut) >= -1e-6)
    pred = lut[A]; m = B > 0; assert np.abs(pred - B / 255.0)[m].max() < 0.01


def test_metrics_single_channel():
    pytest.importorskip("skimage")
    t = np.random.default_rng(1).random((256, 256)).astype(np.float32); m = t > 0.2
    l1, ss, ps, l1f = common.slice_metrics(t.copy(), t, m); assert l1 == 0.0 and ss == pytest.approx(1.0) and ps > 100 and l1f == 0.0


def test_real_data_fold_a_loads_if_present():
    data = Path("~/practicum_data/ahead").expanduser()
    if not (data / "mni_122017").exists() or not (REPO / "splits/dataset3_split.json").exists(): pytest.skip("Ahead data or locked split not present")
    f = common.Dataset3Fold("A", data_dir=data, repo_root=REPO)
    assert (len(f.train_slices), len(f.val_slices), len(f.test_slices)) == (196, 48, 359) and f.skipped == []
    ids, A, B = f.arrays("val"); assert A.shape == B.shape == (48, 256, 256) and (B > 0).any()
    with pytest.raises(io.TargetAccessError): f.arrays("test")
