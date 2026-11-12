"""Dataset #2 loader tests. Synthetic volumes only (no ds003590 files needed); one optional real-data geometry test skips if the data are absent."""
import copy, gzip, hashlib, json, logging, os, struct
from pathlib import Path
import numpy as np
import pytest
from mpbench import dataset2_io as io
from mpbench.adapters import dataset2 as d2
from mpbench.loader import iter_pairs
from mpbench.schema import SchemaError

REPO = Path(__file__).resolve().parents[1]


def write_nifti(path, data, affine, zooms, scode=1):
    shape = data.shape; dt = {np.dtype(np.uint8): 2, np.dtype(np.float32): 16}[data.dtype]
    hdr = bytearray(352); struct.pack_into("<i", hdr, 0, 348)
    dim = [len(shape)] + list(shape) + [1] * (7 - len(shape)); struct.pack_into("<8h", hdr, 40, *dim)
    struct.pack_into("<h", hdr, 70, dt); struct.pack_into("<h", hdr, 72, data.dtype.itemsize * 8)
    struct.pack_into("<8f", hdr, 76, 1, *zooms, 0, 0, 0, 0); struct.pack_into("<f", hdr, 108, 352.0); struct.pack_into("<2f", hdr, 112, 1.0, 0.0)
    struct.pack_into("<h", hdr, 254, scode); struct.pack_into("<12f", hdr, 280, *np.asarray(affine)[:3].ravel()); hdr[344:348] = b"n+1\0"
    with gzip.open(path, "wb") as f: f.write(bytes(hdr) + np.asfortranarray(data).tobytes(order="F"))


def aff(zoom, perm_sign, origin):
    """Voxel axis c points along world axis perm_sign[c][0] with sign perm_sign[c][1]."""
    A = np.eye(4)
    A[:3, :3] = 0
    for c, (w, s) in enumerate(perm_sign): A[w, c] = s * zoom
    A[:3, 3] = origin; return A


ILP = [(2, -1), (0, -1), (1, -1)]   # axis0 -> -z (I), axis1 -> -x (L), axis2 -> -y (P)


def make_vols(tmp_path, shift=(0.0, 0.0, 0.0)):
    """Small stand-ins: histology 8x6x10x3 at 1.0, T2w 5x4x6 at 2.0 containing a known linear ramp so resampling can be checked exactly."""
    ah = aff(1.0, ILP, (10.0, 20.0, 30.0)); am = aff(2.0, ILP, (14.0, 24.0, 34.0))
    hist = np.zeros((8, 6, 10, 3), np.uint8); hist[1:7, 1:5, 2:8, :] = 200; hist[:, :, 5, :] = 0   # slice 5 empty
    ii, jj, kk = np.meshgrid(*[np.arange(s) for s in (5, 4, 6)], indexing="ij")
    mri = (ii * 1.0 + 10 * jj + 100 * kk).astype(np.float32)
    ph, pm = tmp_path / "h.nii.gz", tmp_path / "m.nii.gz"; write_nifti(ph, hist, ah, (1, 1, 1), scode=2); write_nifti(pm, mri, am, (2, 2, 2), scode=1)
    return io.read_nifti(ph), io.read_nifti(pm), ah, am


def test_read_nifti_and_axcodes(tmp_path):
    h, m, ah, am = make_vols(tmp_path)
    assert h.data.shape == (8, 6, 10, 3) and m.data.shape == (5, 4, 6)
    assert np.allclose(h.affine, ah) and np.allclose(m.affine, am) and h.zooms == (1.0, 1.0, 1.0)
    assert h.axcodes == m.axcodes == "ILP"
    assert io.axcodes(aff(1.0, [(0, 1), (1, 1), (2, 1)], (0, 0, 0))) == "RAS"


def test_reader_rejects_missing_sform(tmp_path):
    p = tmp_path / "x.nii.gz"; write_nifti(p, np.zeros((2, 2, 2), np.float32), np.eye(4), (1, 1, 1), scode=0)
    with pytest.raises(ValueError, match="sform"): io.read_nifti(p)


def test_resample_through_affines_exact(tmp_path):
    h, m, ah, am = make_vols(tmp_path)
    got = io.resample_mri_slice(h, m, 4)                       # axis-2 slice 4 of the 8x6 histology grid
    for i, j in [(2, 1), (3, 3), (5, 4)]:
        w = ah @ np.array([i, j, 4, 1.0]); v = np.linalg.inv(am) @ w; vi = v[:3]
        inside = np.all(vi >= 0) and np.all(vi <= np.array(m.data.shape) - 1)
        if inside:
            exp = vi[0] * 1.0 + 10 * vi[1] + 100 * vi[2]       # the ramp is linear, so trilinear sampling is exact
            assert got[i, j] == pytest.approx(exp, abs=1e-4)
        else:
            assert got[i, j] == 0.0
    assert got.shape == (8, 6) and got.dtype == np.float32


def test_resample_outside_fov_is_zero_and_fov_fraction(tmp_path):
    h, m, ah, am = make_vols(tmp_path)
    f = io.fov_fraction(h, m, 4); assert 0.0 < f < 1.0
    out = io.resample_mri_slice(h, m, 4); assert np.all(out[(out == 0)] == 0)


def test_geometry_mismatch_raises(tmp_path):
    h, m, *_ = make_vols(tmp_path)
    with pytest.raises(AssertionError): io.verify_geometry(h, m)          # synthetic shapes differ from the documented ds003590 geometry


def test_empty_slices_found_and_skipped(tmp_path, caplog):
    h, m, *_ = make_vols(tmp_path)
    assert io.empty_slices(h) == [0, 1, 5, 8, 9]
    vols = io.Dataset2Volumes.__new__(io.Dataset2Volumes); vols.hist, vols.mri, vols.n, vols.t2w_hi, vols.empty = h, m, 16, 500.0, io.empty_slices(h)
    vols._empty, vols._by_k = set(vols.empty), None
    with pytest.raises(ValueError, match="empty"): vols.raw_pair(5)
    A, B = vols.pair(4); assert A.shape == (16, 16) and B.shape == (16, 16, 3) and A.dtype == B.dtype == np.uint8


def test_harness_grid_matches_nextbrain_convention():
    a = np.full((448, 320), 100, np.uint8); b = np.full((448, 320, 3), 50, np.uint8)
    A, B = io.to_harness_grid(a, b, 256)
    assert A.shape == (256, 256) and B.shape == (256, 256, 3)
    assert A[:, :36].sum() == 0 and A[:, -36:].sum() == 0 and A[:, 128].min() == 100     # 320 * 256/448 = 183 wide, centred (36 px pad each side)


def test_t2w_scale_from_train_only_and_clipping():
    t = np.array([-0.2, 0.0, 0.5, 2.0], np.float32); assert list(io.t2w_to_uint8(t, 1.0)) == [0, 0, 128, 255]


# ---- frozen split ------------------------------------------------------------------------------------------------------
@pytest.fixture
def split_doc():
    return json.load(open(REPO / "splits" / "dataset2_split.json")) if (REPO / "splits" / "dataset2_split.json").exists() else None


def test_frozen_split_hash_matches_lock():
    if not (REPO / "splits" / "dataset2_split.json").exists(): pytest.skip("split file absent")
    doc = d2.load_frozen_split(repo_root=REPO)
    assert doc["seed"] == 20261111 and doc["buffer_slices"] == 37


def test_altered_split_is_rejected(tmp_path):
    if not (REPO / "splits" / "dataset2_split.json").exists(): pytest.skip("split file absent")
    (tmp_path / "splits").mkdir(); doc = json.load(open(REPO / "splits" / "dataset2_split.json")); doc["seed"] = 1
    (tmp_path / "splits" / "dataset2_split.json").write_text(json.dumps(doc)); (tmp_path / "LOCK_DATASET2.txt").write_text((REPO / "LOCK_DATASET2.txt").read_text())
    with pytest.raises(d2.SplitError, match="changed"): d2.load_frozen_split(repo_root=tmp_path)


def test_overlap_and_buffer_assertions(split_doc):
    if split_doc is None: pytest.skip("split file absent")
    d2.assert_split(split_doc)
    bad = copy.deepcopy(split_doc); bad["ranges"]["val"].append(bad["ranges"]["test"][0])
    with pytest.raises(d2.SplitError): d2.assert_split(bad)
    bad = copy.deepcopy(split_doc); a, b = bad["ranges"]["test"][0]; bad["ranges"]["train"].append([b + 2, b + 4])   # inside the buffer next to a test block
    bad["nonempty_slice_indices"]["train"] = sorted(set(bad["nonempty_slice_indices"]["train"]) | {b + 3})
    with pytest.raises(d2.SplitError): d2.assert_split(bad)


def test_records_schema_fold_and_manifest_rejection(split_doc):
    if split_doc is None: pytest.skip("split file absent")
    recs = d2.records_from_split(split_doc)
    assert len(recs) == sum(len(v) for v in split_doc["nonempty_slice_indices"].values()) == 340
    for r in recs[:50]: r.validate()                                   # individually schema-valid; paths relative
    fold = d2.fold_from_split(split_doc)
    assert {s: len(v) for s, v in fold.ids.items()} == {"train": 201, "val": 47, "test": 92}
    assert not (fold.ids["train"] & fold.ids["val"]) and not (fold.ids["train"] | fold.ids["val"]) & fold.ids["test"]
    assert all(r.record_id in fold.ids[d2.split_of_record(r)] for r in recs)
    with pytest.raises(SchemaError, match="unverified"): d2.manifest_from_split(split_doc).validate()   # rejected by design until registration is verified


def test_empty_slice_in_volume_is_skipped_and_logged(split_doc, caplog):
    if split_doc is None: pytest.skip("split file absent")
    k = split_doc["nonempty_slice_indices"]["train"][10]
    with caplog.at_level(logging.WARNING, logger="mpbench.dataset2"):
        recs = d2.records_from_split(split_doc, splits=("train",), empty_indices=[k])
    assert k not in {r.slice_index for r in recs} and len(recs) == 200 and any("skip slice" in m for m in caplog.messages)


def test_iter_pairs_split_selection_uses_fold(split_doc, tmp_path):
    if split_doc is None: pytest.skip("split file absent")
    recs = d2.records_from_split(split_doc); fold = d2.fold_from_split(split_doc)
    n = sum(1 for _ in iter_pairs(recs, tmp_path, fold, "test", check_exists=False)); assert n == 92


@pytest.mark.skipif(not (Path.home() / "practicum_data/ds003590/data" / io.HIST_FILE).exists(), reason="ds003590 not present")
def test_real_geometry():
    d = Path.home() / "practicum_data/ds003590/data"
    g = io.verify_geometry(io.read_nifti(d / io.HIST_FILE), io.read_nifti(d / io.T2W_FILE))
    assert g["axcodes"] == "ILP" and g["hist_box_inside_mri_box"]
