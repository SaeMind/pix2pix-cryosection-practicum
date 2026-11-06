"""Tests for the close-out tooling (closeout_table.py, closeout_figure.py, closeout_manifest.sh, closeout_checklist.py).

Everything runs on synthetic trees under tmp_path plus tests/fixtures/synthetic_fold5_score_best.json (output of the locked scorer on random data). The one test marked
`real_folds14` reads the REAL folds 1-4 results.json files (and nothing of fold 5: the fold 5 directory is pointed at a non-existent temp path).
Run:  python3 -m pytest tests/test_closeout.py            (synthetic + folds 1-4)
      python3 -m pytest tests/test_closeout.py -m "not real_folds14"   (synthetic only)"""
import csv, hashlib, json, random, re, shutil, subprocess, sys
from pathlib import Path

import pytest

REAL = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REAL))
import closeout_table as ct
import closeout_figure as cf
import closeout_checklist as cc
import schema_adapter as sa

FIX5 = REAL / "tests/fixtures/synthetic_fold5_score_best.json"
DONORS = {1: "P57-16", 2: "P41-16", 3: "P58-16", 4: "P85-18"}


def _w(p, obj):
    p.parent.mkdir(parents=True, exist_ok=True); p.write_text(json.dumps(obj))


def make_fold(root, k, seed, with_baseline=False, nslice=12):
    rnd = random.Random(seed); donor = DONORS[k]; blocks = ["10", "28"] if k == 4 else ["10", "11"]
    ids = [f"{donor}/{blocks[i % 2]}/slice_{i:02d}" for i in range(nslice)]; nfl = sum(1 for i in ids if i.startswith("P85-18/28"))
    ps = {"L1": [0.10 + 0.05 * rnd.random() for _ in ids], "SSIM": [0.5 + 0.1 * rnd.random() for _ in ids], "PSNR": [14 + rnd.random() for _ in ids]}
    res = dict(fold=k, target="HE", test_case=donor, checkpoint="ckpt_best.pt", checkpoint_sha256="0" * 64, best_epoch=17, best_val_L1=0.1, n_test=nslice, n_test_flagged=nfl,
               primary_excl_flagged={}, secondary_incl_flagged={}, per_slice=ps, per_slice_ids=ids)
    od = root / f"outputs/nextbrain_fold{k}_he"; _w(od / "results.json", res)
    if with_baseline:
        _w(od / "baseline_per_slice.json", dict(per_slice={a: {m: [0.2 + 0.05 * rnd.random() for _ in ids] for m in sa.METRICS} for a in ("mean_train_target", "gray_level_LUT")}, per_slice_ids=ids))
    return res


def make_tree(root, fold5=False):
    for k in (1, 2, 3, 4): make_fold(root, k, k, with_baseline=(k == 3))
    if fold5:
        d = root / "outputs/nextbrain_fold5_he"; d.mkdir(parents=True, exist_ok=True); shutil.copy(FIX5, d / "score_best.json")
    return root


def mean(v): return sum(v) / len(v)


# ------------------------------------------------------------------ table
def test_table_fold5_pending(tmp_path):
    make_tree(tmp_path); rows = ct.main(["--root", str(tmp_path)])
    pend = [r for r in rows if r["status"] == "PENDING"]
    assert {(r["fold"], r["checkpoint"]) for r in pend if r["scope"] == "fold"} == {(5, "best"), (5, "final")}
    assert not any(r["status"] == "CONFIRMATORY" for r in rows)
    assert {r["status"] for r in rows if r["scope"] == "fold" and r["fold"] in (1, 2, 3, 4)} == {"EXPLORATORY (post hoc)"}
    assert any(r["scope"] == "pooled_1-4" for r in rows) and any(r["scope"] == "pooled_1-5" and r["status"] == "PENDING" for r in rows)
    out = tmp_path / "outputs/closeout"; assert (out / "results_consolidated.csv").exists() and "PENDING" in (out / "results_consolidated.md").read_text()
    assert "Retrospective multi-dataset evaluation" in (out / "results_consolidated.md").read_text()


def test_table_fold5_fixture_labels_and_values(tmp_path):
    make_tree(tmp_path, fold5=True); rows = ct.main(["--root", str(tmp_path)])
    conf = [r for r in rows if r["status"] == "CONFIRMATORY"]
    assert conf and all(r["fold"] == 5 and r["checkpoint"] == "best" and r["population"] == "whole" for r in conf)
    f5 = json.load(open(FIX5)); got = next(r for r in conf if r["arm"] == "pix2pix" and r["metric"] == "L1")
    assert got["mean"] == pytest.approx(mean(f5["per_slice"]["pix2pix"]["L1"])) and got["n_slices"] == 20
    ex = next(r for r in rows if r["fold"] == 5 and r["population"] == "excl_flagged" and r["arm"] == "pix2pix" and r["metric"] == "L1")
    assert ex["status"] == "EXPLORATORY (post hoc)" and ex["n_slices"] == 20 - f5["n_test_flagged"]
    assert any(r["status"] == "PENDING" and r["checkpoint"] == "final" for r in rows)           # final not yet scored
    assert any(r["scope"] == "pooled_1-5" and r["status"] == "EXPLORATORY (post hoc)" for r in rows)


def test_table_pooled_math_and_arms(tmp_path):
    make_tree(tmp_path); rows = ct.main(["--root", str(tmp_path)])
    per = {k: json.load(open(tmp_path / f"outputs/nextbrain_fold{k}_he/results.json"))["per_slice"]["L1"] for k in (1, 2, 3)}
    p = [r for r in rows if r["scope"] == "pooled_1-4" and r["arm"] == "pix2pix" and r["metric"] == "L1" and r["population"] == "whole"]
    dm = next(r for r in p if r["aggregate"] == "mean_of_donor_means"); sw = next(r for r in p if r["aggregate"] == "slice_weighted")
    r4 = json.load(open(tmp_path / "outputs/nextbrain_fold4_he/results.json"))["per_slice"]["L1"]; allv = [per[1], per[2], per[3], r4]
    assert dm["mean"] == pytest.approx(mean([mean(v) for v in allv])) and sw["mean"] == pytest.approx(mean([x for v in allv for x in v])) and dm["n_slices"] == 48
    assert not any(r["scope"].startswith("pooled") and r["arm"] == "gray_level_LUT" for r in rows)   # only fold 3 has it: not pooled
    assert any(r["fold"] == 3 and r["arm"] == "gray_level_LUT" for r in rows)
    f4 = [r for r in rows if r["fold"] == 4 and r["arm"] == "pix2pix" and r["metric"] == "L1"]; assert {r["population"] for r in f4} == {"whole", "excl_flagged"}
    assert {r["population"] for r in rows if r["fold"] == 1} == {"whole"}


@pytest.mark.real_folds14
def test_table_real_folds_1_to_4(tmp_path):
    rows = ct.main(["--root", str(REAL), "--fold5-dir", str(tmp_path / "no_fold5"), "--out-dir", str(tmp_path / "out")])
    for k in (1, 2, 3, 4):
        n = json.load(open(REAL / f"outputs/nextbrain_fold{k}_he/results.json"))["n_test"]
        assert next(r for r in rows if r["fold"] == k and r["arm"] == "pix2pix" and r["metric"] == "L1" and r["population"] == "whole")["n_slices"] == n
    assert any(r["fold"] == 3 and r["arm"] == "gray_level_LUT" for r in rows)
    assert {(r["fold"], r["checkpoint"]) for r in rows if r["status"] == "PENDING" and r["scope"] == "fold"} == {(5, "best"), (5, "final")}


# ------------------------------------------------------------------ figure
def write_hist(p, n, best_at, rnd, start=1):
    p.parent.mkdir(parents=True, exist_ok=True)
    with open(p, "w", newline="") as f:
        w = csv.writer(f); w.writerow(["epoch", "lr", "G", "D", "train_L1", "val_L1", "seconds", "best"])
        for e in range(start, n + 1): w.writerow([e, 2e-4, 5, 0.5, 0.05, 0.14 + 0.002 * abs(e - best_at) + 0.001 * rnd.random(), 300, int(e == best_at)])


def test_figure_synthetic(tmp_path):
    rnd = random.Random(0)
    for k, b in zip((1, 2, 3, 4), (30, 45, 17, 60)): write_hist(tmp_path / f"h{k}.csv", 100, b, rnd)
    write_hist(tmp_path / "h5.csv", 60, 17, rnd); stem = tmp_path / "fig"
    cf.main(["--histories", *[str(tmp_path / f"h{k}.csv") for k in (1, 2, 3, 4)], "--fold5-history", str(tmp_path / "h5.csv"), "--out-stem", str(stem)])
    png = (tmp_path / "fig.png").read_bytes(); assert png[:8] == b"\x89PNG\r\n\x1a\n" and (tmp_path / "fig.pdf").read_bytes()[:4] == b"%PDF"
    i = png.find(b"pHYs"); ppm = int.from_bytes(png[i + 4:i + 8], "big"); assert abs(ppm / 39.3701 - 300) < 1            # 300 dpi in the PNG header
    h, w = int.from_bytes(png[20:24], "big"), int.from_bytes(png[16:20], "big"); assert w >= 2000 and h >= 1200


def test_figure_best_epoch_and_duplicates(tmp_path):
    p = tmp_path / "h.csv"; p.write_text("epoch,val_L1\n1,0.3\n2,0.2\n3,0.2\n26,0.5\n26,0.1\n")      # duplicate epoch 26: last row wins
    ep, v = cf.read_history(p); assert ep == [1, 2, 3, 26] and v[-1] == 0.1 and cf.best_of(ep, v) == (26, 0.1)
    p.write_text("epoch,val_L1\n1,0.3\n2,0.2\n3,0.2\n"); assert cf.best_of(*cf.read_history(p)) == (2, 0.2)                          # tie: earliest
    p.write_text("epoch,x\n1,2\n")
    with pytest.raises(ValueError): cf.read_history(p)


def test_figure_requires_fold5_history_argument():
    r = subprocess.run([sys.executable, str(REAL / "closeout_figure.py")], capture_output=True, text=True); assert r.returncode != 0 and "--fold5-history" in r.stderr


def test_figure_resume_marker_reported(tmp_path, capsys):
    rnd = random.Random(1)
    for k in range(1, 6): write_hist(tmp_path / f"h{k}.csv", 40, 10 + k, rnd)
    cf.main(["--histories", *[str(tmp_path / f"h{k}.csv") for k in (1, 2, 3, 4)], "--fold5-history", str(tmp_path / "h5.csv"), "--out-stem", str(tmp_path / "f")])
    assert "resume_marker_epoch=26" in capsys.readouterr().out


# ------------------------------------------------------------------ manifest
def run_manifest(root):
    return subprocess.run(["bash", str(REAL / "closeout_manifest.sh"), str(root)], capture_output=True, text=True, env={"PATH": "/usr/bin:/bin:/usr/local/bin", "PY": sys.executable, "HOME": str(root)})


def test_manifest_partial_tree(tmp_path):
    make_tree(tmp_path); (tmp_path / "configs").mkdir(); (tmp_path / "configs/a.json").write_text("{}"); (tmp_path / "LOCK_HASHES.txt").write_text("x\n")
    ck = tmp_path / "outputs/nextbrain_fold1_he/ckpt_best.pt"; ck.write_bytes(b"abc" * 100)
    r = run_manifest(tmp_path); assert r.returncode == 0, r.stderr
    txt = (tmp_path / "MANIFEST_SHA256.txt").read_text()
    assert f"{hashlib.sha256(b'{}').hexdigest()}  configs/a.json" in txt and f"{hashlib.sha256(ck.read_bytes()).hexdigest()}  outputs/nextbrain_fold1_he/ckpt_best.pt" in txt
    assert "300  outputs/nextbrain_fold1_he/ckpt_best.pt" in txt                                    # size section
    assert "MISSING  outputs/nextbrain_fold5_he/score_best.json" in txt and "MISSING  outputs/nextbrain_fold5_he/score_final.json" in txt
    assert "## environment" in txt and (tmp_path / "outputs/closeout/pip_freeze.txt").exists() and re.search(r"[0-9a-f]{64}  outputs/closeout/pip_freeze.txt", txt)
    for l in txt.splitlines():                                                                    # every hashed line re-verifies
        m = re.match(r"^([0-9a-f]{64})  (.+)$", l)
        if m: assert hashlib.sha256((tmp_path / m.group(2)).read_bytes()).hexdigest() == m.group(1)


# ------------------------------------------------------------------ checklist
def git(root, *a): return subprocess.run(["git", "-C", str(root), *a], capture_output=True, text=True, env={"PATH": "/usr/bin:/bin:/usr/local/bin", "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@t", "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@t", "HOME": str(root)})


MSG = "close-out. Source branch: nextbrain-fold3-oct30. Not merged to master."


def atag(root, name, msg=MSG): git(root, "tag", "-a", name, "-m", msg)


def complete_tree(root):
    rnd = random.Random(2); make_tree(root, fold5=True)
    for k in range(1, 6):
        write_hist(root / f"outputs/nextbrain_fold{k}_he/history.csv", 100, 17, rnd)
        done = root / ("runs/fold5/TRAINING_DONE" if k == 5 else f"outputs/nextbrain_fold{k}_he/TRAINING_DONE"); done.parent.mkdir(parents=True, exist_ok=True); done.write_text("x")
    d = root / "outputs/nextbrain_fold5_he"; f5 = json.load(open(FIX5)); f5.update(checkpoint="final", checkpoint_file="ckpt_latest.pt"); (d / "score_final.json").write_text(json.dumps(f5)); (d / ".scored_best").write_text("x"); (d / ".scored_final").write_text("x")
    ct.main(["--root", str(root)]); cf.main(["--root", str(root), "--histories", *[str(root / f"outputs/nextbrain_fold{k}_he/history.csv") for k in (1, 2, 3, 4)],
                                          "--fold5-history", str(root / "outputs/nextbrain_fold5_he/history.csv"), "--out-stem", str(root / "outputs/closeout/val_curves_5folds")])
    (root / "LOCK_HASHES.txt").write_text("x\n"); git(root, "init", "-q"); (root / "configs").mkdir(exist_ok=True); (root / "configs/c.json").write_text("{}")
    assert run_manifest(root).returncode == 0
    git(root, "add", "-A"); git(root, "commit", "-q", "-m", "x")


def test_checklist_all_pass(tmp_path):
    complete_tree(tmp_path); atag(tmp_path, "closeout-test")
    rows = cc.check(tmp_path, tmp_path / "MANIFEST_SHA256.txt")
    assert [r[0] for r in rows if not r[2]] == [], cc.render(rows)
    assert all(r[1] for r in rows)                                    # every row carries evidence paths


def test_checklist_fails_before_fold5_scoring(tmp_path):
    make_tree(tmp_path); rnd = random.Random(3)
    for k in range(1, 6): write_hist(tmp_path / f"outputs/nextbrain_fold{k}_he/history.csv", 100 if k < 5 else 60, 17, rnd)
    for k in (1, 2, 3, 4): (tmp_path / f"outputs/nextbrain_fold{k}_he/TRAINING_DONE").write_text("x")
    git(tmp_path, "init", "-q"); ct.main(["--root", str(tmp_path)])
    rows = cc.check(tmp_path, tmp_path / "MANIFEST_SHA256.txt"); res = {r[0]: r[2] for r in rows}
    assert not any(res.values())
    txt = cc.render(rows); assert txt.count("**FAIL**") == 6 and "fold 5: last epoch 60, TRAINING_DONE NO" in txt
    assert cc.main(["--root", str(tmp_path)]) == 1


def test_checklist_detects_tampered_manifest_entry(tmp_path):
    complete_tree(tmp_path); atag(tmp_path, "t1"); (tmp_path / "configs/c.json").write_text('{"changed": 1}')
    rows = cc.check(tmp_path, tmp_path / "MANIFEST_SHA256.txt"); assert not next(r for r in rows if r[0].startswith("sha256 manifest"))[2]


# ------------------------------------------------------------------ P8b regressions
def test_last_epoch_takes_only_the_epoch_field(tmp_path):
    p = tmp_path / "h.csv"; p.write_text("epoch,lr,G,D,train_L1,val_L1,seconds,best\n1,x,x,x,x,NOT_A_NUMBER,300,1\n2,x,x,x,x,\"quoted,comma\",301,0\n\n37,x,x,x,x,SECRET,299,0\n")
    assert cc.last_epoch(p) == 37                      # metric fields are never parsed (they are not numeric here), only epoch is


def test_checklist_closeout_dir_inside_and_outside_root(tmp_path):
    root = tmp_path / "r"; root.mkdir(); make_tree(root); ct.main(["--root", str(root), "--out-dir", str(root / "outputs/closeout_dryrun")])
    git(root, "init", "-q"); rows = cc.check(root, root / "MANIFEST_SHA256.txt", root / "outputs/closeout_dryrun"); t = next(r for r in rows if r[0] == "consolidated results table")
    assert t[1][0] == "outputs/closeout_dryrun/results_consolidated.csv" and "PENDING" in t[3] and not t[2]
    ext = tmp_path / "elsewhere"; ct.main(["--root", str(root), "--out-dir", str(ext)])
    rows = cc.check(root, root / "MANIFEST_SHA256.txt", ext); t = next(r for r in rows if r[0] == "consolidated results table"); assert t[1][0] == str(ext / "results_consolidated.csv")   # no relative_to crash
    assert cc.main(["--root", str(root), "--closeout-dir", str(ext)]) == 1


def test_scorer_names_match_closeout_assumptions():
    src = (REAL / "score_fold.py").read_text()                                   # locked scorer text (read only): names the close-out scripts rely on
    assert 'f"score_{a.checkpoint}.json"' in src and 'f".scored_{checkpoint}"' in src and '"runs/fold5/TRAINING_DONE"' in src
    assert 'CKPT = {"best": "ckpt_best.pt", "final": "ckpt_final_ep100.pt"}' in src
    man = (REAL / "closeout_manifest.sh").read_text()
    for needle in ("outputs/nextbrain_fold5_he/score_best.json", "outputs/nextbrain_fold5_he/score_final.json", "outputs/nextbrain_fold*_he/ckpt_*.pt"): assert needle in man


# ------------------------------------------------------------------ P8c: row 6 relaxed to "annotated tag, message ok, ancestor-or-equal of HEAD"
def row6(root): return cc.check(root, root / "MANIFEST_SHA256.txt")[-1]


def test_row6_passes_when_tag_is_ancestor_of_head(tmp_path):
    complete_tree(tmp_path); atag(tmp_path, "v1"); assert row6(tmp_path)[2]                       # tag == HEAD
    (tmp_path / "later.txt").write_text("x"); git(tmp_path, "add", "later.txt"); git(tmp_path, "commit", "-q", "-m", "later")
    assert row6(tmp_path)[2] and "v1 ->" in row6(tmp_path)[3]                                    # tag one commit behind HEAD


def test_row6_fails_for_lightweight_tag_wrong_message_or_non_ancestor(tmp_path):
    complete_tree(tmp_path); git(tmp_path, "tag", "light"); r = row6(tmp_path); assert not r[2] and "lightweight" in r[3]
    git(tmp_path, "tag", "-d", "light"); atag(tmp_path, "nomsg", "close-out. Source branch: nextbrain-fold3-oct30."); assert not row6(tmp_path)[2]        # lacks 'not merged to master'
    git(tmp_path, "tag", "-d", "nomsg"); atag(tmp_path, "nobranch", "Not merged to master."); assert not row6(tmp_path)[2]                                 # lacks the branch name
    git(tmp_path, "tag", "-d", "nobranch"); git(tmp_path, "checkout", "-q", "-b", "side"); (tmp_path / "s.txt").write_text("x"); git(tmp_path, "add", "s.txt"); git(tmp_path, "commit", "-q", "-m", "s")
    atag(tmp_path, "side-tag"); git(tmp_path, "checkout", "-q", "-"); r = row6(tmp_path); assert not r[2] and "ancestor-or-equal of HEAD: False" in r[3]  # tag on a commit that is not behind HEAD
