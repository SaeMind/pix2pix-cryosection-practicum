"""Dataset #2 EXTENSION test scoring per PROTOCOL_DATASET2_ADDENDUM2.md (EXPLORATORY; the test split was already scored for the 100-epoch checkpoints). Descriptive only.
Scores seed 20261111 snapshots at epochs 200, 500 and 1000 ONLY (no other epoch is accepted; no epoch selection by test score). Baselines are not re-scored: qc/dataset2_test_scores/baselines_test.json is reused.
Metrics, mask and per-block/pooled summaries are the existing ones: imported from dataset2_score_test.py (hashed, unmodified) and dataset2_common.slice_metrics.
Each snapshot's SHA-256 is checked against LOCK_HASHES.txt first. Each evaluation is exclusive-create sentineled (.scored_ext_<epoch>) BEFORE any test slice is opened; an existing sentinel means refuse; a crash is logged to DEVIATIONS_DATASET2.md and never re-run.
--split val is the verification mode: scores val slices, writes nothing, creates no sentinel, and compares each result with the validation L1 stored in the checkpoint and in history_ext.csv.
usage: .venv/bin/python scripts/dataset2_score_ext.py --split val|test [--out qc/dataset2_test_scores_ext]"""
import argparse, csv, hashlib, json, sys, traceback
from pathlib import Path
import numpy as np
import torch
sys.path.insert(0, str(Path(__file__).resolve().parent)); sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from dataset2_common import d2, open_volumes
from dataset2_score_test import NAMES, build_G, deviation, load_slices, now, score_G, summarize, take_sentinel

SEED, EPOCHS = 20261111, (200, 500, 1000)


def locked_hash(repo, rel):
    for ln in (Path(repo) / "LOCK_HASHES.txt").read_text().splitlines():
        if ln and not ln.startswith("#") and ln.split(None, 1)[1].strip() == rel: return ln.split()[0]
    return None


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--split", choices=("val", "test"), required=True); ap.add_argument("--data-dir", default="~/practicum_data/ds003590/data")
    ap.add_argument("--config", default="configs/nextbrain_fold5_he.json"); ap.add_argument("--repo-root", default="."); ap.add_argument("--out", default="qc/dataset2_test_scores_ext")
    a = ap.parse_args(); test = a.split == "test"; cfg = json.load(open(a.config)); root = Path(a.repo_root)
    dev = torch.device("cuda" if torch.cuda.is_available() else "mps" if torch.backends.mps.is_available() else "cpu")
    run = root / f"runs/dataset2_seed{SEED}_ext"; assert (run / "TRAINING_DONE").exists(), "extension training has not finished"
    hist = {int(r["epoch"]): r for r in csv.DictReader(open(run / "history_ext.csv"))}
    for e in EPOCHS:   # verify every snapshot against the lock before anything is opened
        rel = str((run / f"ckpt_ep{e}.pt").relative_to(root)); lk = locked_hash(a.repo_root, rel); h = hashlib.sha256((root / rel).read_bytes()).hexdigest()
        assert lk is not None and lk == h, f"{rel}: hash {h} differs from LOCK_HASHES.txt ({lk}); refusing"
    doc = d2.load_frozen_split(repo_root=a.repo_root); vols = open_volumes(a.data_dir, doc); out = Path(a.out); cache = {}
    print(f"split {a.split}; device {dev}; t2w_hi {vols.t2w_hi}; snapshots {EPOCHS}", flush=True)
    for e in EPOCHS:
        path = run / f"ckpt_ep{e}.pt"
        if test and not take_sentinel(f".scored_ext_{e}", f"{now()} {path} extension test scoring started"):
            print(f"ep{e}: sentinel exists; refusing to score again"); continue
        try:
            if "d" not in cache: cache["d"] = load_slices(vols, doc, a.split)
            ids, A_, B_ = cache["d"]; G, meta = build_G(cfg, path, dev); per = score_G(G, dev, A_, B_); summ = summarize(doc, ids, per)
            payload = {"split": a.split, "seed": SEED, "extension": True, "exploratory": True, "epoch": e, "ckpt_path": str(path), "ckpt_epoch": meta["epoch"], "ckpt_val_L1_stored": meta["val_L1"],
                       "ckpt_sha256": hashlib.sha256(path.read_bytes()).hexdigest(), "scored_utc": now(), "per_slice": {"ids": ids, **per}, **summ}
            if test: out.mkdir(parents=True, exist_ok=True); (out / f"seed{SEED}_ep{e}.json").write_text(json.dumps(payload, indent=1)); print("wrote", out / f"seed{SEED}_ep{e}.json")
            else: print(f"VAL ep{e}: ckpt epoch {meta['epoch']} L1 {summ['pooled']['L1']:.6f} (stored in ckpt {meta['val_L1']:.6f}; history_ext {float(hist[e]['val_L1']):.6f}) SSIM {summ['pooled']['SSIM']:.4f} PSNR {summ['pooled']['PSNR']:.3f}", flush=True)
        except Exception:
            tb = traceback.format_exc(); print(tb); deviation(f"extension ep{e} test scoring crashed; not re-run.\n\n```\n{tb}\n```")


if __name__ == "__main__":
    main()
