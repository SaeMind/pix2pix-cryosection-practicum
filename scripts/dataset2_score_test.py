"""Dataset #2 test scoring per PROTOCOL_DATASET2.md and PROTOCOL_DATASET2_ADDENDUM1.md. Descriptive only: no bootstrap, no significance, no seed selection.
Metrics and mask come from dataset2_common.slice_metrics (mask = nissl > 0 on the harness grid; L1 over masked pixels x 3 channels on [0,1]).
Each evaluation (one checkpoint, or the baselines) is exclusive-create sentineled BEFORE any test slice is opened: .scored_<seed>_<final|best>, .scored_baselines
(and the protocol's runs/<run>/test_eval_STARTED_<ckpt>). A sentinel that already exists means refuse; a crash is logged to DEVIATIONS_DATASET2.md and never re-run.
--split val is the verification mode: scores val slices, writes nothing, creates no sentinel (used to prove the code reproduces the stored val numbers).
usage: .venv/bin/python scripts/dataset2_score_test.py --split val|test [--out qc/dataset2_test_scores]"""
import argparse, hashlib, json, sys, traceback
from datetime import datetime, timezone
from pathlib import Path
import numpy as np
import torch
sys.path.insert(0, str(Path(__file__).resolve().parent)); sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from dataset2_common import METS, d2, open_volumes, slice_metrics
from models import networks

SEEDS = (20261111, 20261112, 20261113)
CKPTS = ("final", "best")          # final = primary, best = secondary
NAMES = (*METS, "L1_full")


def now(): return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def block_index(doc, k):
    for i, b in enumerate(doc["blocks"]):
        if b["range"][0] <= k <= b["range"][1]: return i
    raise AssertionError(f"slice {k} in no block")


def summarize(doc, ids, per):
    """Per-slice lists -> per-block means and pooled mean (descriptive; no intervals)."""
    blocks = {}
    for k_i, k in enumerate(ids): blocks.setdefault(block_index(doc, k), []).append(k_i)
    out = {"pooled": {m: float(np.mean(per[m])) for m in NAMES}, "n_slices": len(ids), "blocks": {}}
    for bi, rows in sorted(blocks.items()):
        out["blocks"][f"block{bi}_{doc['blocks'][bi]['range'][0]}-{doc['blocks'][bi]['range'][1]}"] = {"n": len(rows), **{m: float(np.mean([per[m][r] for r in rows])) for m in NAMES}}
    return out


def load_slices(vols, doc, split):
    ids = [k for k in doc["nonempty_slice_indices"][split] if k not in set(vols.empty)]
    A, B = zip(*[vols.pair(k) for k in ids]); return ids, np.stack(A), np.stack(B)


def fit_baselines(trA, trB):
    mean_img = (trB.astype(np.float64).mean(axis=0) / 255.0).astype(np.float32)
    lsum = np.zeros((256, 3)); lcnt = np.zeros(256)
    for A, B in zip(trA, trB):
        m = B.max(axis=2) > 0
        for c in range(3): lsum[:, c] += np.bincount(A[m], weights=B[..., c][m].astype(np.float64), minlength=256)
        lcnt += np.bincount(A[m], minlength=256)
    have = np.where(lcnt > 0)[0]; lut = np.zeros((256, 3), np.float32)
    for c in range(3): lut[:, c] = np.interp(np.arange(256), have, lsum[have, c] / lcnt[have] / 255.0)
    return mean_img, lut


def score_baselines(doc, mean_img, lut, ids, A_, B_):
    per = {b: {m: [] for m in NAMES} for b in ("mean_train_target", "gray_level_LUT")}
    for A, B in zip(A_, B_):
        mk = B.max(axis=2) > 0; tgt = B.astype(np.float32) / 255.0
        for b, pr in (("mean_train_target", mean_img), ("gray_level_LUT", lut[A])):
            for mn, x in zip(NAMES, slice_metrics(pr, tgt, mk)): per[b][mn].append(x)
    return {b: {"per_slice": {"ids": ids, **per[b]}, **summarize(doc, ids, per[b])} for b in per}


def build_G(cfg, ck_path, dev):
    G = networks.define_G(1, 3, cfg["ngf"], cfg["netG"], cfg["norm"], cfg["use_dropout"])
    ck = torch.load(ck_path, map_location="cpu", weights_only=False); G.load_state_dict(ck["G"]); G = G.to(dev).eval(); return G, ck


@torch.no_grad()
def score_G(G, dev, A_, B_):
    per = {m: [] for m in NAMES}
    for A, B in zip(A_, B_):
        pr = ((G(torch.from_numpy(A)[None, None].float().div(127.5).sub(1).to(dev))[0] + 1) / 2).clamp(0, 1).permute(1, 2, 0).cpu().numpy().astype(np.float32)
        for mn, x in zip(NAMES, slice_metrics(pr, B.astype(np.float32) / 255.0, B.max(axis=2) > 0)): per[mn].append(x)
    return per


def deviation(msg):
    with open("DEVIATIONS_DATASET2.md", "a") as f: f.write(f"\n## {now()}: {msg}\n")


def take_sentinel(path, text):
    try:
        with open(path, "x") as f: f.write(text + "\n")
    except FileExistsError: return False
    return True


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--split", choices=("val", "test"), required=True); ap.add_argument("--data-dir", default="~/practicum_data/ds003590/data")
    ap.add_argument("--config", default="configs/nextbrain_fold5_he.json"); ap.add_argument("--repo-root", default="."); ap.add_argument("--out", default="qc/dataset2_test_scores")
    a = ap.parse_args(); test = a.split == "test"; cfg = json.load(open(a.config))
    dev = torch.device("cuda" if torch.cuda.is_available() else "mps" if torch.backends.mps.is_available() else "cpu")
    doc = d2.load_frozen_split(repo_root=a.repo_root); vols = open_volumes(a.data_dir, doc)
    tr = [k for k in doc["nonempty_slice_indices"]["train"] if k not in set(vols.empty)]; trA, trB = zip(*[vols.pair(k) for k in tr]); trA, trB = np.stack(trA), np.stack(trB)
    out = Path(a.out); cache = {}
    print(f"split {a.split}; device {dev}; t2w_hi {vols.t2w_hi}", flush=True)

    def data():
        if "d" not in cache: cache["d"] = load_slices(vols, doc, a.split)
        return cache["d"]

    # baselines (once)
    sent = ".scored_baselines"
    if not test or take_sentinel(sent, f"{now()} baselines test scoring started"):
        try:
            ids, A_, B_ = data(); mean_img, lut = fit_baselines(trA, trB); res = score_baselines(doc, mean_img, lut, ids, A_, B_)
            payload = {"split": a.split, "scored_utc": now(), "baselines_fit_on": f"train, {len(tr)} slices", "t2w_hi": vols.t2w_hi, "results": res}
            if test: out.mkdir(parents=True, exist_ok=True); (out / "baselines_test.json").write_text(json.dumps(payload, indent=1)); print("wrote", out / "baselines_test.json")
            else: print("VAL baselines (verification):", {b: {m: round(res[b]["pooled"][m], 6) for m in NAMES} for b in res})
        except Exception:
            tb = traceback.format_exc(); print(tb); deviation(f"baselines test scoring crashed; not re-run.\n\n```\n{tb}\n```")
    else: print("baselines: sentinel exists; refusing to score again")

    for seed in SEEDS:
        for ck in CKPTS:
            tag = f"{seed}_{ck}"; run = Path(a.repo_root) / "runs" / f"dataset2_seed{seed}"; path = run / f"ckpt_{ck}.pt"
            if test and not take_sentinel(f".scored_{tag}", f"{now()} {path} test scoring started"):
                print(f"{tag}: sentinel exists; refusing to score again"); continue
            if test: take_sentinel(str(run / f"test_eval_STARTED_{ck}"), f"{now()} {path}")
            try:
                ids, A_, B_ = data(); G, meta = build_G(cfg, path, dev); per = score_G(G, dev, A_, B_); summ = summarize(doc, ids, per)
                payload = {"split": a.split, "seed": seed, "checkpoint": ck, "role": "primary" if ck == "final" else "secondary", "ckpt_path": str(path), "ckpt_epoch": meta["epoch"], "ckpt_val_L1_stored": meta["val_L1"],
                           "ckpt_sha256": hashlib.sha256(path.read_bytes()).hexdigest(), "scored_utc": now(), "per_slice": {"ids": ids, **per}, **summ}
                if test: out.mkdir(parents=True, exist_ok=True); (out / f"seed{seed}_{ck}.json").write_text(json.dumps(payload, indent=1)); print("wrote", out / f"seed{seed}_{ck}.json")
                else: print(f"VAL {tag}: epoch {meta['epoch']} L1 {summ['pooled']['L1']:.6f} (stored in ckpt {meta['val_L1']:.6f}) SSIM {summ['pooled']['SSIM']:.4f} PSNR {summ['pooled']['PSNR']:.3f}", flush=True)
            except Exception:
                tb = traceback.format_exc(); print(tb); deviation(f"{tag} test scoring crashed; not re-run.\n\n```\n{tb}\n```")


if __name__ == "__main__":
    main()
