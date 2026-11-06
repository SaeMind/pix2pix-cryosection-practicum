"""Tests for train_nextbrain_ext.py and score_ext.py (EXTENSION_PLAN.md). Synthetic data only: tiny unet_128 networks on random 128x128 arrays, CPU, subprocesses of pix2pix_env/bin/python.
No real image, no real checkpoint, no fold 5 file, no GPU. Run:  python3 -m pytest tests/test_train_ext.py"""
import hashlib, json, os, shutil, subprocess, sys
from pathlib import Path

import pytest

REAL = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REAL))
import train_nextbrain_ext as tx
import schema_adapter as sa

PY = str(REAL / "pix2pix_env/bin/python")
ENV = {"PATH": "/usr/bin:/bin:/usr/local/bin", "OMP_NUM_THREADS": "1", "HOME": os.environ.get("HOME", "/tmp")}
CFG = dict(name="synthetic", fold=1, target="HE", ngf=8, ndf=8, netG="unet_128", netD="basic", n_layers_D=3, norm="batch", use_dropout=True, gan_mode="vanilla", lambda_L1=100.0, lr=0.0002,
           beta1=0.5, beta2=0.999, seed=1234, image_size=128, exclude_blocks=[])
MAKE = r'''
import sys, json, numpy as np, torch
sys.path.insert(0, sys.argv[1]); from models import networks
cfg = json.load(open(sys.argv[2])); out = sys.argv[3]; orig_best = float(sys.argv[4]); epoch = int(sys.argv[5]); torch.manual_seed(0); rng = np.random.RandomState(0)
G = networks.init_net(networks.define_G(1, 3, cfg["ngf"], cfg["netG"], cfg["norm"], cfg["use_dropout"]), "normal", 0.02)
D = networks.init_net(networks.define_D(4, cfg["ndf"], cfg["netD"], cfg["n_layers_D"], cfg["norm"]), "normal", 0.02)
oG = torch.optim.Adam(G.parameters(), lr=2e-4, betas=(0.5, 0.999)); oD = torch.optim.Adam(D.parameters(), lr=2e-4, betas=(0.5, 0.999))
A = torch.randn(1, 1, 128, 128); B = torch.randn(1, 3, 128, 128); f = G(A); l = (D(torch.cat([A, f.detach()], 1)).mean() + (f - B).abs().mean()); l.backward(); oD.step(); oG.step()
for o in (oG, oD):
    for g in o.param_groups: g["lr"] = 0.0                      # exactly what the original run leaves after its last scheduler step
vals = [orig_best + 0.05, orig_best, orig_best + 0.01, orig_best + 0.02][:epoch] if epoch <= 4 else [orig_best + 0.01 * i for i in range(epoch)]
hist = [dict(epoch=i + 1, val_L1=v) for i, v in enumerate(vals)]
torch.save(dict(G=G.state_dict(), D=D.state_dict(), oG=oG.state_dict(), oD=oD.state_dict(), sG={}, sD={}, hist=hist, best_val=min(vals), best_ep=vals.index(min(vals)) + 1, epoch=epoch, rng_cpu=torch.get_rng_state(), rng_mps=None), out)
with open(out.replace("ckpt_latest.pt", "history.csv"), "w") as fh:
    fh.write("epoch,lr,G,D,train_L1,val_L1,seconds,best\n")
    for h in hist: fh.write(f"{h['epoch']},0.0002,1,1,0.1,{h['val_L1']:.5f},1,0\n")
rn = np.random.RandomState(1); np.savez(sys.argv[6], TA=rn.randint(0, 255, (6, 128, 128), dtype=np.uint8), TB=rn.randint(0, 255, (6, 128, 128, 3), dtype=np.uint8),
         VA=rn.randint(0, 255, (4, 128, 128), dtype=np.uint8), VB=rn.randint(0, 255, (4, 128, 128, 3), dtype=np.uint8))
np.savez(sys.argv[7], TeA=rn.randint(0, 255, (6, 128, 128), dtype=np.uint8), TeB=rn.randint(0, 255, (6, 128, 128, 3), dtype=np.uint8), ids=np.array([f"P57-16/{10 + i // 3}/s{i}" for i in range(6)]))
'''


def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def make_world(tmp, orig_best=0.9, epoch=4):
    """tmp/orig/{ckpt_latest.pt, history.csv}, tmp/cfg.json, tmp/data.npz, tmp/test.npz. orig_best large -> the rule continues; tiny -> it stops."""
    (tmp / "orig").mkdir(); (tmp / "cfg.json").write_text(json.dumps(CFG))
    r = subprocess.run([PY, "-c", MAKE, str(REAL), str(tmp / "cfg.json"), str(tmp / "orig/ckpt_latest.pt"), str(orig_best), str(epoch), str(tmp / "data.npz"), str(tmp / "test.npz")], capture_output=True, text=True, env=ENV)
    assert r.returncode == 0, r.stderr[-2000:]
    return tmp


def train(tmp, out="run_ext", extra=(), start_epoch=4, max_epoch=8, record_every=2, start_ckpt=None):
    cmd = [PY, "-W", "ignore", str(REAL / "train_nextbrain_ext.py"), "--config", str(tmp / "cfg.json"), "--start_ckpt", str(start_ckpt or tmp / "orig/ckpt_latest.pt"), "--out_dir", str(tmp / out), "--device", "cpu",
           "--synthetic_npz", str(tmp / "data.npz"), "--start_epoch", str(start_epoch), "--max_epoch", str(max_epoch), "--record_every", str(record_every), "--smoke_iters", "2", *extra]
    return subprocess.run(cmd, capture_output=True, text=True, env=ENV, cwd=tmp)


def score(tmp, which, out="run_ext"):
    cmd = [PY, "-W", "ignore", str(REAL / "score_ext.py"), "--config", str(tmp / "cfg.json"), "--ext_dir", str(tmp / out), "--checkpoint", which, "--device", "cpu", "--synthetic_npz", str(tmp / "test.npz")]
    return subprocess.run(cmd, capture_output=True, text=True, env=ENV, cwd=tmp)


def rows(path):
    import csv
    return list(csv.DictReader(l for l in open(path) if not l.startswith("#")))


@pytest.fixture(scope="module")
def finished(tmp_path_factory):
    """A finished extension: orig best 0.9 so every block improves; runs epochs 5..8, records at 6 and 8, stops at max_epoch."""
    t = make_world(tmp_path_factory.mktemp("ext")); r = train(t); assert r.returncode == 0, r.stdout[-1500:] + r.stderr[-1500:]; return t


# ------------------------------------------------------------------ pure functions
def test_rule_decision_and_block_record(tmp_path):
    assert tx.rule_decision(0.13, 0.12, 0.005, 200, 1000) == ("continue", pytest.approx(0.01))
    assert tx.rule_decision(0.13, 0.126, 0.005, 200, 1000)[0] == "stop_rule"
    assert tx.rule_decision(0.5, 0.25, 0.25, 200, 1000)[0] == "stop_rule"              # exactly equal to the bar (binary-exact values) is NOT an improvement (strictly greater)
    assert tx.rule_decision(0.13, 0.10, 0.005, 1000, 1000)[0] == "stop_max_epoch"
    hist = [dict(epoch=e, val_L1=v) for e, v in zip(range(1, 9), (0.30, 0.20, 0.25, 0.22, 0.21, 0.19, 0.2, 0.15))]
    # block (2,4] = epochs 3,4 (0.25, 0.22); everything at epoch <= 2 (0.30, 0.20) and the original best 0.5 count as "before": best before = 0.20
    r2 = tx.block_record(hist[:4], 4, 2, 0.5, 0.01, 8); assert r2["best_val_L1_in_block"] == 0.22 and r2["best_epoch_in_block"] == 4 and r2["best_val_L1_so_far"] == 0.2 and r2["improvement_vs_previous_best"] == pytest.approx(0.2 - 0.22) and r2["rule_decision"] == "stop_rule"
    r3 = tx.block_record(hist[:6], 6, 2, 0.5, 0.02, 8); assert r3["best_val_L1_in_block"] == 0.19 and r3["best_val_L1_so_far"] == 0.19 and r3["improvement_vs_previous_best"] == pytest.approx(0.20 - 0.19) and r3["rule_decision"] == "stop_rule"
    r3b = tx.block_record(hist[:6], 6, 2, 0.5, 0.005, 8); assert r3b["rule_decision"] == "continue"
    r4 = tx.block_record(hist, 8, 2, 0.5, 0.01, 8); assert r4["rule_decision"] == "stop_max_epoch" and r4["best_val_L1_in_block"] == 0.15
    r5 = tx.block_record(hist[:2], 2, 2, 0.5, 0.01, 8); assert r5["best_val_L1_so_far"] == 0.2 and r5["improvement_vs_previous_best"] == pytest.approx(0.3)      # the original best (0.5) is part of "before"
    with pytest.raises(AssertionError): tx.block_record(hist[:7], 8, 2, 0.5, 0.01, 8)


def test_sd20_reference_uses_last_20_epochs_only(tmp_path):
    h = tmp_path / "h.csv"; h.write_text("epoch,lr,G,D,train_L1,val_L1,seconds,best\n" + "".join(f"{e},0,0,0,0,{0.5 if e <= 80 else 0.1 + 0.001 * (e % 2)},1,0\n" for e in range(1, 101)))
    sd, m = tx.sd20_reference(h, 100); assert sd == pytest.approx(0.001 * (20 / 19) ** 0.5 / 2, rel=1e-6) and m == pytest.approx(0.1005)
    with pytest.raises(ValueError): tx.sd20_reference(h, 99)


# ------------------------------------------------------------------ training
def test_lr_is_reset_from_zero_and_constant_and_original_untouched(finished):
    ms = json.load(open(finished / "run_ext/EXT_START.json"))
    assert ms["stored_optimizer_lr_in_start_ckpt"] == 0.0 and ms["lr_set_to"] == 0.0002                          # the 0.0 trap is real and handled
    h = rows(finished / "run_ext/history.csv"); assert [int(x["epoch"]) for x in h] == [5, 6, 7, 8] and {float(x["lr"]) for x in h} == {0.0002}
    done = dict(l.split(": ", 1) for l in (finished / "run_ext/EXT_DONE.txt").read_text().splitlines())
    assert done["start_ckpt_unchanged"] == "True" and done["final_epoch"] == "8" and done["final_checkpoint"] == "ckpt_ep8.pt" and done["reason"] == "epoch_max"
    assert done["start_ckpt_sha256_before"] == sha(finished / "orig/ckpt_latest.pt") == ms["start_ckpt_sha256"]
    assert sorted(p.name for p in (finished / "orig").iterdir()) == ["ckpt_latest.pt", "history.csv"]              # nothing written next to the original


def test_record_cadence_snapshots_and_hashes(finished):
    rec = rows(finished / "run_ext/EXT_RECORD.csv"); assert [r["epoch"] for r in rec] == ["6", "8"] and [r["rule_decision"] for r in rec] == ["continue", "stop_max_epoch"]
    for r in rec: assert r["snapshot_sha256"] == sha(finished / "run_ext" / r["snapshot_file"])
    head = (finished / "run_ext/EXT_RECORD.csv").read_text().splitlines()[:2]; assert head[0].startswith("# EXPLORATORY") and "sd20_reference" in head[1]
    assert (finished / "run_ext/ckpt_best.pt").exists() and (finished / "run_ext/ckpt_latest.pt").exists()
    ms = json.load(open(finished / "run_ext/EXT_START.json")); assert ms["score_ext_sha256"] == sha(REAL / "score_ext.py") and ms["synthetic"] is True


def test_rule_stops_the_run_when_no_improvement(tmp_path):
    t = make_world(tmp_path, orig_best=0.001); r = train(t)                                                       # original best is unbeatable -> stop at the first record
    assert r.returncode == 0, r.stderr[-1500:]; done = (t / "run_ext/EXT_DONE.txt").read_text()
    assert "reason: rule" in done and "final_epoch: 6" in done and "final_checkpoint: ckpt_ep6.pt" in done and not (t / "run_ext/ckpt_ep8.pt").exists()


def test_refusals(tmp_path):
    t = make_world(tmp_path)
    r = train(t, out="noextension"); assert r.returncode == 2 and "_ext" in r.stderr                              # name must end in _ext
    shutil.copytree(t / "orig", t / "copy_ext"); r = train(t, out="copy_ext"); assert r.returncode == 2 and "EXT_START.json" in r.stderr        # looks like a resume but was not made by this script
    (t / "hist_ext").mkdir(); shutil.copy(t / "orig/history.csv", t / "hist_ext/history.csv"); r = train(t, out="hist_ext"); assert r.returncode == 2 and "not empty" in r.stderr
    (t / "orig2_ext").mkdir(); shutil.copy(t / "orig/ckpt_latest.pt", t / "orig2_ext/ckpt_x.pt")
    r = train(t, out="orig2_ext"); assert r.returncode == 2
    r = train(t, out="same_ext", start_ckpt=t / "orig/ckpt_latest.pt", start_epoch=5); assert r.returncode == 2 and "start_epoch" in r.stderr
    r = train(t, out="x_ext", start_epoch=4, max_epoch=7); assert r.returncode == 2 and "multiples" in r.stderr
    r = train(t, out="x_ext", extra=("--lr", "0.1")); assert r.returncode == 0                                       # sanity: a valid run still works
    r = train(t, out="x_ext"); assert r.returncode == 2 and "already finished" in r.stderr


def test_out_dir_equal_to_original_dir_is_refused(tmp_path):
    t = make_world(tmp_path); (t / "orig_ext").mkdir(); (t / "orig_ext/ckpt_latest.pt").write_bytes((t / "orig/ckpt_latest.pt").read_bytes()); (t / "orig_ext/history.csv").write_bytes((t / "orig/history.csv").read_bytes())
    r = train(t, out="orig_ext", start_ckpt=t / "orig_ext/ckpt_latest.pt"); assert r.returncode == 2 and "start checkpoint" in r.stderr


def test_resume_continues_the_epoch_counter(tmp_path):
    t = make_world(tmp_path); r1 = train(t, max_epoch=6); assert r1.returncode == 0
    (t / "run_ext/EXT_DONE.txt").unlink()                                                                         # simulate a crash after epoch 6, before the final write
    r2 = train(t, max_epoch=8); assert r2.returncode == 0 and "RESUMED extension" in r2.stdout, r2.stdout[-800:] + r2.stderr[-800:]
    assert [int(x["epoch"]) for x in rows(t / "run_ext/history.csv")] == [5, 6, 7, 8] and {float(x["lr"]) for x in rows(t / "run_ext/history.csv")} == {0.0002}
    assert [r["epoch"] for r in rows(t / "run_ext/EXT_RECORD.csv")] == ["6", "8"]


# ------------------------------------------------------------------ scoring
def test_score_ext_once_per_checkpoint_and_schema(finished, tmp_path):
    w = tmp_path / "w"; shutil.copytree(finished, w)
    r = score(w, "best"); assert r.returncode == 0, r.stderr[-1500:]
    res = json.load(open(w / "run_ext/score_ext_best.json")); assert res["label"] == "EXPLORATORY (post hoc)" and res["synthetic"] is True and res["checkpoint"] == "ext_best" and res["n_test"] == 6
    head, long = sa.load_results(w / "run_ext/score_ext_best.json"); assert head["checkpoint"] == "best" and len(long) == 18          # schema_adapter reads it
    assert (w / "run_ext/.scored_ext_best").exists() and not (w / "run_ext/.scored_ext_final").exists()
    r2 = score(w, "best"); assert r2.returncode == 2 and "already been scored" in r2.stderr
    r3 = score(w, "final"); assert r3.returncode == 0 and json.load(open(w / "run_ext/score_ext_final.json"))["checkpoint_file"] == "ckpt_ep8.pt"
    assert score(w, "final").returncode == 2


def test_score_ext_guards_refuse_without_creating_a_sentinel(finished, tmp_path):
    for name, tamper in (("hash", lambda d: (d / "EXT_START.json").write_text(json.dumps({**json.load(open(d / "EXT_START.json")), "score_ext_sha256": "0" * 64}))),
                         ("unchanged", lambda d: (d / "EXT_DONE.txt").write_text((d / "EXT_DONE.txt").read_text().replace("start_ckpt_unchanged: True", "start_ckpt_unchanged: False"))),
                         ("notdone", lambda d: (d / "EXT_DONE.txt").unlink()), ("nockpt", lambda d: (d / "ckpt_best.pt").unlink())):
        w = tmp_path / name; shutil.copytree(finished, w); tamper(w / "run_ext"); r = score(w, "best")
        assert r.returncode == 2 and "REFUSED" in r.stderr, (name, r.stderr[-500:]); assert not (w / "run_ext/.scored_ext_best").exists() and not (w / "run_ext/score_ext_best.json").exists()
