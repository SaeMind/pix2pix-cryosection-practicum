"""Tests for the metric definitions and stored-score loaders in scripts/final_eval_lib.py (synthetic data; no dataset needed),
plus one integration test that is skipped when the stored score files are absent."""
import json
import sys
from pathlib import Path

import numpy as np
import pytest

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "scripts"))
import final_eval_lib as L  # noqa: E402


# ---------------------------------------------------------------- metrics
def test_identical_images_are_perfect():
    x = np.random.RandomState(0).rand(32, 32, 3); m = np.ones((32, 32), bool)
    assert L.masked_l1(x, x, m) == 0.0
    assert L.masked_psnr(x, x, m) == pytest.approx(120.0)       # MSE floored at 1e-12
    assert L.masked_ssim(x, x, m) == pytest.approx(1.0)


def test_constant_offset_l1_and_psnr():
    t = np.full((16, 16, 3), 0.5); p = t + 0.1; m = np.ones((16, 16), bool)
    assert L.masked_l1(p, t, m) == pytest.approx(0.1)
    assert L.masked_psnr(p, t, m) == pytest.approx(20.0)         # 10 log10(1/0.01)


def test_mask_restricts_pixels():
    t = np.zeros((8, 8, 3)); p = t.copy(); p[:4] = 1.0
    m = np.zeros((8, 8), bool); m[4:] = True
    assert L.masked_l1(p, t, m) == 0.0
    m[:] = False; m[:4] = True
    assert L.masked_l1(p, t, m) == 1.0


def test_empty_mask_raises():
    z = np.zeros((4, 4, 3)); m = np.zeros((4, 4), bool)
    for f in (L.masked_l1, L.masked_psnr, L.masked_ssim):
        with pytest.raises(ValueError):
            f(z, z, m)


def test_ssim_accepts_single_channel_and_drops_for_noise():
    rs = np.random.RandomState(1); t = rs.rand(32, 32); m = np.ones((32, 32), bool)
    assert L.masked_ssim(t, t, m) == pytest.approx(1.0)
    assert L.masked_ssim(np.clip(t + rs.randn(32, 32) * 0.3, 0, 1), t, m) < 0.9


def test_summarize_uses_ddof1():
    mean, sd, n = L.summarize([1.0, 2.0, 3.0, 4.0])
    assert (mean, n) == (2.5, 4) and sd == pytest.approx(np.std([1, 2, 3, 4], ddof=1))
    assert np.isnan(L.summarize([5.0])[1])
    with pytest.raises(ValueError):
        L.summarize([])


def test_percentile_picks_best_median_worst_and_tiebreak():
    vals = [0.3, 0.1, 0.2, 0.1, 0.5]; ids = ["e", "d", "c", "b", "a"]
    pk = L.percentile_picks(vals, ids)
    assert ids[pk["best"]] == "b" and ids[pk["worst"]] == "a" and ids[pk["median"]] == "c"


# ---------------------------------------------------------------- population / pooling
def _arms(n, v):
    return {a: {m: np.full(n, v + i, float) for m in L.METRICS} for i, a in enumerate(L.ARMS)}


def test_select_population_drops_only_flagged_blocks():
    ids = ["P85-18/28/slice_00", "P85-18/27/slice_00", "EX9-19/48/slice_01", "EX9-19/01/slice_01"]
    i2, a2 = L.select_population(ids, _arms(4, 0.1), "excl_flagged")
    assert i2 == ["P85-18/27/slice_00", "EX9-19/01/slice_01"] and len(a2["pix2pix"]["L1"]) == 2
    assert L.select_population(ids, _arms(4, 0.1), "whole")[0] == ids
    with pytest.raises(ValueError):
        L.select_population(ids, _arms(4, 0.1), "bogus")


def test_dataset_row_pools_slices_and_reports_unit_spread():
    u1 = L.Unit("D", "u1", "whole", "final", ["a", "b"], _arms(2, 0.1)); u2 = L.Unit("D", "u2", "whole", "final", ["c", "d", "e", "f"], _arms(4, 0.3))
    r = L.dataset_row([u1, u2])
    assert r["n_slices"] == 6 and r["n_units"] == 2
    assert r["L1_pix2pix_mean"] == pytest.approx((2 * 0.1 + 4 * 0.3) / 6)           # slice-weighted
    assert r["L1_pix2pix_unit_mean"] == pytest.approx(0.2)                           # unweighted over units
    assert r["L1_pix2pix_unit_sd"] == pytest.approx(np.std([0.1, 0.3], ddof=1))


# ---------------------------------------------------------------- loaders on synthetic score files
def _dump(root, rel, obj):
    p = root / rel; p.parent.mkdir(parents=True, exist_ok=True); p.write_text(json.dumps(obj))


def _ps(n, v):
    return {"L1": [v] * n, "SSIM": [0.5] * n, "PSNR": [15.0] * n, "L1_full": [v] * n}


def test_ds003590_loader_averages_seeds(tmp_path, monkeypatch):
    monkeypatch.setattr(L, "ROOT", tmp_path)
    ids = [1, 2, 3]; seeds = (11, 12, 13)
    for s, v in zip(seeds, (0.1, 0.2, 0.3)):
        _dump(tmp_path, f"qc/dataset2_test_scores/seed{s}_final.json", {"per_slice": {"ids": ids, **_ps(3, v)}})
    _dump(tmp_path, "qc/dataset2_test_scores/baselines_test.json", {"results": {"gray_level_LUT": {"per_slice": {"ids": ids, **_ps(3, 0.05)}},
                                                                                 "mean_train_target": {"per_slice": {"ids": ids, **_ps(3, 0.4)}}}})
    (u,) = L.ds003590_units(seeds=seeds)
    assert u.scores["pix2pix"]["L1"] == pytest.approx([0.2] * 3) and u.scores["lookup"]["L1"][0] == 0.05 and len(u.seed_scores) == 3


def test_ds003590_loader_rejects_mismatched_ids(tmp_path, monkeypatch):
    monkeypatch.setattr(L, "ROOT", tmp_path)
    _dump(tmp_path, "qc/dataset2_test_scores/seed11_final.json", {"per_slice": {"ids": [1, 2], **_ps(2, 0.1)}})
    _dump(tmp_path, "qc/dataset2_test_scores/seed12_final.json", {"per_slice": {"ids": [1, 3], **_ps(2, 0.1)}})
    _dump(tmp_path, "qc/dataset2_test_scores/baselines_test.json", {"results": {"gray_level_LUT": {"per_slice": {"ids": [1, 2], **_ps(2, 0.05)}},
                                                                                 "mean_train_target": {"per_slice": {"ids": [1, 2], **_ps(2, 0.4)}}}})
    with pytest.raises(ValueError):
        L.ds003590_units(seeds=(11, 12))


def test_ahead_loader_rejects_mismatched_ids(tmp_path, monkeypatch):
    monkeypatch.setattr(L, "ROOT", tmp_path)
    arms = {"gray_level_LUT": _ps(2, 0.2), "mean_train_target": _ps(2, 0.3)}
    _dump(tmp_path, "outputs/dataset3/test_scores/foldA_baselines.json", {"ids": ["x/y1", "x/y2"], "arms": arms, "train_donor": "1", "test_donor": "2"})
    _dump(tmp_path, "outputs/dataset3/test_scores/foldA_seed7_final.json", {"ids": ["x/y1", "x/y9"], "arms": {"pix2pix": _ps(2, 0.1)}})
    with pytest.raises(ValueError):
        L.ahead_units(seeds=(7,))


# ---------------------------------------------------------------- integration (skipped without the stored scores)
@pytest.mark.skipif(not (REPO / "results/eval_table.csv").exists() or not (REPO / "outputs/nextbrain_fold5_he/score_best.json").exists(),
                    reason="stored score files not present")
def test_stored_scores_match_eval_table():
    import make_final_tables as T
    units = L.all_units()
    assert T.cross_check(units) == []
    assert sum(len(u.ids) for u in units if u.dataset.startswith("NextBrain")) == 5034
