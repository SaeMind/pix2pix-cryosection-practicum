"""Tests for paired_diff.py and schema_adapter.py on SYNTHETIC data only.
The fold 5 fixture is tests/fixtures/synthetic_fold5_score_best.json, the output of the locked score_fold.py run on the 20-slice random fixture of test_score_guards.py
(CPU, in a temp repo). No real fold 5 file is read. The two optional real-data smoke tests read folds 1-4 outputs only, and skip if those are absent.
Run:  nice -n 19 python3 -m pytest tests/test_paired_diff.py"""
import ast, json, math, sys
from pathlib import Path

import numpy as np
import pytest

REAL = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REAL))
import paired_diff as pdf          # noqa: E402
import schema_adapter as sa        # noqa: E402

FIXTURE = REAL / "tests/fixtures/synthetic_fold5_score_best.json"
LEGACY_KEYS = {"fold", "target", "test_case", "checkpoint", "checkpoint_sha256", "best_epoch", "best_val_L1", "n_test", "n_test_flagged", "primary_excl_flagged", "secondary_incl_flagged", "per_slice", "per_slice_ids"}
FOLD5_ADDED = {"checkpoint_file", "checkpoint_epoch", "protocol_commit", "head_commit", "lock_hashes_sha256", "scored_utc", "primary_endpoint", "secondary_paired", "descriptive_whole",
               "descriptive_excluding_block_EX9_19_48", "paired_excluding_block_EX9_19_48"}


def legacy(fold, donor, n_blocks=6, per=5, effect=-0.03, noise=0.004, seed=0, block_ids=None, extra_flagged_shift=0.0, with_baseline=True):
    """Synthetic folds 1-4-schema results.json (+ baseline_per_slice.json). Pix2Pix = LUT + effect (+ shift on block 28 of P85-18) + noise."""
    rs = np.random.RandomState(seed); blocks = block_ids or [f"{b:02d}" for b in range(1, n_blocks + 1)]
    ids = [f"{donor}/{b}/slice_{k:02d}" for b in blocks for k in range(per)]
    lut = {m: rs.uniform(0.15, 0.25, len(ids)) if m == "L1" else rs.uniform(0.3, 0.5, len(ids)) if m == "SSIM" else rs.uniform(10, 14, len(ids)) for m in sa.METRICS}
    mean_t = {m: v + 0.05 * (1 if m == "L1" else -1 if m == "SSIM" else -1) for m, v in lut.items()}
    shift = np.array([extra_flagged_shift if i.startswith("P85-18/28/") else 0.0 for i in ids])
    p2p = {"L1": lut["L1"] + effect + shift + rs.normal(0, noise, len(ids)), "SSIM": lut["SSIM"] - effect + rs.normal(0, noise, len(ids)), "PSNR": lut["PSNR"] - 20 * effect + rs.normal(0, 0.05, len(ids))}
    nfl = sum(i.startswith(("P85-18/28/", "EX9-19/48/")) for i in ids)
    res = dict(fold=fold, target="HE", test_case=donor, checkpoint="ckpt_best.pt", checkpoint_sha256="x" * 64, best_epoch=3, best_val_L1=0.13, n_test=len(ids), n_test_flagged=nfl,
               primary_excl_flagged={}, secondary_incl_flagged={}, per_slice={m: list(map(float, v)) for m, v in p2p.items()}, per_slice_ids=ids)
    base = dict(fold=fold, target="HE", test_case=donor, n_test=len(ids), grid="harness", provenance="synthetic", per_slice_ids=ids,
                per_slice={"gray_level_LUT": {m: list(map(float, v)) for m, v in lut.items()}, "mean_train_target": {m: list(map(float, v)) for m, v in mean_t.items()}}) if with_baseline else None
    return res, base


def rows_for(specs):
    rows = []
    for res, base in specs: rows += sa.long_rows(res, base)
    return rows


def fixture_rows(checkpoint="best"):
    res = json.load(open(FIXTURE)); res["checkpoint"] = checkpoint
    return sa.long_rows(res)


# ---- paired_diff ----------------------------------------------------------------------------------------------------------------------------------------------------------
def test_boot_ci_is_the_folds_1_4_algorithm():
    src = (REAL / "scripts/eval_nextbrain_test_fold.py").read_text(); fn = next(n for n in ast.parse(src).body if isinstance(n, ast.FunctionDef) and n.name == "boot")
    ns = {"np": np}; exec(ast.get_source_segment(src, fn), ns)
    rs = np.random.RandomState(7); d = rs.normal(0, 1, 120); bl = [f"b{i // 8}" for i in range(120)]
    assert pdf.boot_ci(d, bl) == ns["boot"](d, bl)


def test_known_effect_is_detected_per_fold_and_pooled():
    rows = rows_for([legacy(f, f"D{f}", effect=-0.03, seed=f) for f in (1, 2, 3)])
    res = pdf.analyze(rows, B=2000)
    for r in [x for x in res["folds"] if x["population"] == "whole"]:
        assert -0.034 < r["mean_diff"] < -0.026 and r["ci95_block_bootstrap"][1] < 0
        assert r["reading"] == f"lower L1 than the gray-level lookup in fold {r['fold']} ({r['donor']})"
        assert r["cohens_dz"] < -3 and r["wilcoxon_p_sensitivity_only"] < 1e-4 and r["n_slices"] == 30 and r["n_blocks"] == 6
        assert r["label"] == "exploratory / post hoc"
    p = res["pooled"]["whole"]; assert p["K_donors"] == 3 and p["ci95_mean_of_donor_means"][1] < 0 and "lower L1" in p["reading"] and p["label"] == "exploratory / post hoc"


def test_null_effect_gives_no_difference_detected():
    res = pdf.analyze(rows_for([legacy(1, "D1", effect=0.0, noise=0.02, n_blocks=10, per=6, seed=3)]), B=2000)
    r = res["folds"][0]; lo, hi = r["ci95_block_bootstrap"]
    assert lo < 0 < hi and r["reading"] == "no difference detected in fold 1 (D1)"


def test_single_block_edge_case_is_not_estimable_and_does_not_crash():
    res = pdf.analyze(rows_for([legacy(1, "D1", n_blocks=1, per=12, seed=4)]), B=500)
    r = res["folds"][0]
    assert r["n_blocks"] == 1 and r["ci_estimable"] is False and all(math.isnan(x) for x in r["ci95_block_bootstrap"]) and "not estimable" in r["reading"]
    assert math.isfinite(r["mean_diff"]) and math.isfinite(r["cohens_dz"])


def test_populations_whole_vs_excluding_flagged():
    flagged_fold = legacy(4, "P85-18", block_ids=["01", "02", "03", "28", "29"], effect=-0.03, extra_flagged_shift=0.20, seed=5)   # block 28 is flagged and much worse
    clean_fold = legacy(3, "P58-16", seed=6)
    res = pdf.analyze(rows_for([clean_fold, flagged_fold]), B=1000)
    get = lambda f, pop: next(x for x in res["folds"] if x["fold"] == f and x["population"] == pop)
    w, e = get(4, "whole"), get(4, "excluding_flagged")
    assert w["n_slices"] == 25 and e["n_slices"] == 20 and w["n_blocks"] == 5 and e["n_blocks"] == 4 and w["mean_diff"] > e["mean_diff"] + 0.03 and not e["identical_to_whole"]
    cw, ce = get(3, "whole"), get(3, "excluding_flagged")
    assert ce["identical_to_whole"] and cw["mean_diff"] == ce["mean_diff"] and cw["ci95_block_bootstrap"] == ce["ci95_block_bootstrap"]


def test_labels_confirmatory_only_for_fold5_primary():
    rows = rows_for([legacy(f, f"D{f}", seed=f) for f in (1, 2, 3, 4)]) + fixture_rows("best") + [dict(r, checkpoint="final") for r in fixture_rows("best")]
    res = pdf.analyze(rows, B=500)
    lab = {(x["fold"], x["population"]): x["label"] for x in res["folds"]}
    assert lab[(5, "whole")] == "confirmatory (PROTOCOL_FOLD5.md primary)" and lab[(5, "excluding_flagged")] == "pre-registered secondary/supplement"
    assert all(lab[(f, p)] == "exploratory / post hoc" for f in (1, 2, 3, 4) for p in ("whole", "excluding_flagged"))
    assert all(p["label"] == "exploratory / post hoc" for p in res["pooled"].values())
    fin = {(x["fold"], x["population"]): x["label"] for x in pdf.analyze(rows, checkpoint="final", B=500)["folds"]}
    assert fin[(5, "whole")] == "pre-registered secondary/supplement"                                       # final-epoch checkpoint is never the confirmatory one
    assert pdf.analyze(rows, comparator="mean_train_target", B=500)["folds"][-2]["label"] == "pre-registered secondary/supplement"


def test_pooled_five_donors_table_and_caveat():
    res = pdf.analyze(rows_for([legacy(f, f"D{f}", effect=-0.02 - 0.004 * f, seed=10 + f) for f in range(1, 6)]), B=1000)
    p = res["pooled"]["whole"]; means = [t["mean_diff"] for t in p["donor_table"]]
    assert p["K_donors"] == 5 and len(p["donor_table"]) == 5 and abs(p["mean_of_donor_means"] - np.mean(means)) < 1e-12 and p["ci95_mean_of_donor_means"][1] < 0
    assert p["donor_wilcoxon_min_attainable_p"] == pytest.approx(0.0625) and "cannot reach 0.05" in p["caveat"] and p["donor_wilcoxon_p_sensitivity_only"] == pytest.approx(0.0625)


def test_pooling_skips_folds_without_comparator_and_needs_two_donors():
    rows = rows_for([legacy(1, "D1", with_baseline=False), legacy(2, "D2", with_baseline=False), legacy(3, "D3", seed=3)])
    res = pdf.analyze(rows, B=300)
    assert set(res["skipped"]) == {1, 2} and "gray_level_LUT" in res["skipped"][1] and [x["fold"] for x in res["folds"]] == [3, 3]
    assert "note" in res["pooled"]["whole"] and "K>=2" in res["pooled"]["whole"]["note"]


def test_ssim_direction_and_markdown():
    res = pdf.analyze(rows_for([legacy(1, "D1", seed=1), legacy(2, "D2", seed=2)]), metric="SSIM", B=500)
    assert all(r["mean_diff"] > 0 and r["frac_slices_pix2pix_better"] > 0.9 for r in res["folds"])
    md = pdf.to_markdown(pdf.analyze(rows_for([legacy(1, "D1")]) + fixture_rows(), B=300))
    assert "confirmatory (PROTOCOL_FOLD5.md primary)" in md and "exploratory / post hoc" in md
    assert "Retrospective multi-dataset evaluation" in md and "clinically validated" not in md.lower()


# ---- schema_adapter -------------------------------------------------------------------------------------------------------------------------------------------------------
def test_adapter_legacy_schema():
    res, base = legacy(4, "P85-18", block_ids=["01", "28"], per=3, seed=1)
    head, rows = sa.normalise_header(res), sa.long_rows(res, base)
    assert head["schema"] == "folds1-4" and head["checkpoint"] == "best" and head["checkpoint_file"] == "ckpt_best.pt" and head["best_epoch"] == 3 and head["target"] == "HE" and not head["target_inferred"]
    assert set(rows[0]) == set(sa.COLUMNS) and {r["arm"] for r in rows} == set(sa.ARMS) and len(rows) == 6 * 3 * 3
    assert {r["slice_id"] for r in rows if r["flagged"]} == {f"P85-18/28/slice_0{k}" for k in range(3)} and head["n_test_flagged"] == 3
    only_p2p = sa.long_rows(res, None); assert {r["arm"] for r in only_p2p} == {"pix2pix"}
    bad = dict(base, per_slice_ids=list(reversed(base["per_slice_ids"])))
    with pytest.raises(ValueError, match="refusing to pair by position"): sa.long_rows(res, bad)


def test_adapter_fold5_schema_from_synthetic_score_output_only():
    res = json.load(open(FIXTURE)); assert "synthetic" not in res.get("checkpoint_file", "") and res["n_test"] == 20
    head, rows = sa.normalise_header(res), sa.long_rows(res)
    assert head["schema"] == "fold5" and head["checkpoint"] == "best" and head["checkpoint_file"] == "ckpt_best.pt" and head["best_epoch"] == res["checkpoint_epoch"] == 17
    assert head["target"] == "HE" and head["target_inferred"] is True and head["protocol_commit"] == res["protocol_commit"] and head["scored_utc"] == res["scored_utc"]
    assert set(rows[0]) == set(sa.COLUMNS) and {r["arm"] for r in rows} == set(sa.ARMS) and len(rows) == 3 * 3 * 20
    assert sum(r["flagged"] for r in rows) == 3 * 3 * 5 and {r["block"] for r in rows if r["flagged"]} == {"EX9-19/48"}
    assert set(res) - LEGACY_KEYS == FOLD5_ADDED and LEGACY_KEYS - set(res) == {"target", "best_epoch", "primary_excl_flagged", "secondary_incl_flagged"}


def test_both_schemas_give_identical_columns_and_flow_into_one_analysis():
    lrows = rows_for([legacy(f, d, seed=f) for f, d in ((1, "P57-16"), (2, "P41-16"), (3, "P58-16"), (4, "P85-18"))]); frows = fixture_rows()
    assert set(lrows[0]) == set(frows[0]) and {r["schema"] for r in lrows} == {"folds1-4"} and {r["schema"] for r in frows} == {"fold5"}
    res = pdf.analyze(lrows + frows, B=500)
    assert sorted({x["fold"] for x in res["folds"]}) == [1, 2, 3, 4, 5] and res["pooled"]["whole"]["K_donors"] == 5 and not res["skipped"]
    assert next(x for x in res["folds"] if x["fold"] == 5 and x["population"] == "whole")["label"].startswith("confirmatory")
    csv_path = Path(__file__).parent / "_tmp_long.csv"
    try:
        sa.write_csv(frows, csv_path); back = sa.read_csv(csv_path)
        assert len(back) == len(frows) and back[0]["flagged"] in (True, False) and abs(back[5]["value"] - frows[5]["value"]) < 1e-12
    finally:
        csv_path.unlink(missing_ok=True)


def test_unrecognised_schema_is_rejected():
    with pytest.raises(ValueError, match="unrecognised results schema"): sa.detect_schema({"fold": 1})


# ---- optional smoke tests on REAL folds 1-4 outputs (read-only; never fold 5) ----------------------------------------------------------------------------------------------
@pytest.mark.skipif(not (REAL / "outputs/nextbrain_fold3_he/baseline_per_slice.json").exists(), reason="folds 1-4 outputs not present")
def test_real_fold3_both_arms_flow_through_adapter():
    head, rows = sa.load_results(REAL / "outputs/nextbrain_fold3_he/results.json", REAL / "outputs/nextbrain_fold3_he/baseline_per_slice.json")
    assert head["schema"] == "folds1-4" and head["fold"] == 3 and len(rows) == 3 * 3 * 1045 and not any(r["flagged"] for r in rows)
    r = pdf.analyze(rows, B=300)["folds"][0]; assert r["n_slices"] == 1045 and r["label"] == "exploratory / post hoc"


@pytest.mark.skipif(not (REAL / "outputs/nextbrain_fold4_he/results.json").exists(), reason="folds 1-4 outputs not present")
def test_real_fold4_has_pix2pix_only_so_pairing_is_skipped():
    head, rows = sa.load_results(REAL / "outputs/nextbrain_fold4_he/results.json")
    assert head["n_test_flagged"] == 38 and {r["arm"] for r in rows} == {"pix2pix"} and sum(r["flagged"] for r in rows if r["metric"] == "L1") == 38
    assert "gray_level_LUT" in pdf.analyze(rows, B=100)["skipped"][4]


def test_reading_wording_is_comparator_specific():
    st = dict(ci_estimable=True, ci95_block_bootstrap=[-0.2, -0.1])
    assert pdf.reading(st, "X", "L1", "mean_train_target") == "lower L1 than the mean-target baseline in X"
    assert pdf.reading(st, "X", "L1", "gray_level_LUT") == "lower L1 than the gray-level lookup in X"
    assert pdf.reading(dict(ci_estimable=True, ci95_block_bootstrap=[0.1, 0.2]), "X", "L1", "mean_train_target") == "higher L1 than the mean-target baseline in X"


# ---- --dataset dataset2 (descriptive only, synthetic score files) ---------------------------------------------------------------------------------------------------------
def _d2_scores(tmp_path, effect):
    ids = list(range(96, 100)) + list(range(378, 381)); blk = {"block1_96-99": 4, "block4_378-380": 3}
    mk = lambda v: {"ids": ids, "L1": v, "SSIM": [0.4] * 7, "PSNR": [15.0] * 7, "L1_full": v}
    lut = [0.10 + 0.001 * i for i in range(7)]; (tmp_path / "baselines_test.json").write_text(json.dumps({"results": {"gray_level_LUT": {"per_slice": mk(lut)}, "mean_train_target": {"per_slice": mk([x + 0.02 for x in lut])}}}))
    for s in pdf.D2_SEEDS:
        for ck in pdf.D2_CKPTS: (tmp_path / f"seed{s}_{ck}.json").write_text(json.dumps({"per_slice": mk([x + effect for x in lut]), "blocks": {k: {"n": n} for k, n in blk.items()}}))
    return tmp_path


def test_dataset2_descriptive_differences_and_no_inference(tmp_path):
    rows = pdf.dataset2_descriptive(_d2_scores(tmp_path, -0.03))
    assert len(rows) == 2 * 3 * 2
    r = next(x for x in rows if x["comparator"] == "gray_level_LUT" and x["seed"] == 20261111 and x["checkpoint"] == "final")
    assert r["pooled_mean_diff"] == pytest.approx(-0.03) and r["n_slices"] == 7 and set(r["blocks"]) == {"block1_96-99", "block4_378-380"}
    assert r["blocks"]["block1_96-99"]["n"] == 4 and r["frac_slices_pix2pix_better"] == 1.0
    assert not {"ci95_block_bootstrap", "wilcoxon_p_sensitivity_only"} & set(r)
    md = pdf.dataset2_markdown(rows); assert "no bootstrap" in md and "descriptive only" in md and "Lookup = non-ML pixel-value matching from the training set" in md


def test_dataset2_rejects_misaligned_slice_ids(tmp_path):
    d = _d2_scores(tmp_path, 0.0); p = d / "seed20261111_final.json"; j = json.loads(p.read_text()); j["per_slice"]["ids"][0] = 1; p.write_text(json.dumps(j))
    with pytest.raises(AssertionError): pdf.dataset2_descriptive(d)
