"""Dataset #2 report artefacts from the stored score files: consolidated results table (CSV + MD), validation-curve figure, prediction panels.
Reads qc/dataset2_test_scores/*.json and runs/dataset2_seed*/history.csv. Does NOT score: no metric is computed here except the per-pixel error map shown in the panels.
Panel slices are chosen by position, not by score: in each test block the slices at 25%, 50% and 75% of the block's non-empty slice list. Panel model = seed 20261111 final (primary role).
Retrospective multi-dataset evaluation; one donor, two test blocks, descriptive only.
usage: python3 scripts/dataset2_report.py [--out outputs/dataset2] [--no-panels]"""
import argparse, csv, json, sys
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT))
SEEDS, CKPTS, METS = (20261111, 20261112, 20261113), ("final", "best"), ("L1", "SSIM", "PSNR")
LEGEND = "Lookup = non-ML pixel-value matching from the training set"
CAVEAT = "Retrospective multi-dataset evaluation. One donor, two test blocks, descriptive only; within-donor, not generalizable. Split axis and registration quality UNVERIFIED."


def results_rows(sd):
    rows = []; base = json.load(open(sd / "baselines_test.json"))["results"]
    entries = [(f"Pix2Pix seed {s} {ck}" + (" (primary)" if ck == "final" else " (secondary)"), json.load(open(sd / f"seed{s}_{ck}.json"))) for s in SEEDS for ck in CKPTS]
    entries += [("Lookup (gray_level_LUT)", base["gray_level_LUT"]), ("Mean image (mean_train_target)", base["mean_train_target"])]
    for name, r in entries:
        for blk, v in r["blocks"].items(): rows.append(dict(method=name, block=blk, n=v["n"], **{m: v[m] for m in METS}))
        rows.append(dict(method=name, block="pooled (slice-weighted)", n=r["n_slices"], **{m: r["pooled"][m] for m in METS}))
    return rows


def write_table(rows, out):
    with open(out / "results_table.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["method", "block", "n", *METS]); w.writeheader(); [w.writerow({k: (f"{v:.6f}" if isinstance(v, float) else v) for k, v in r.items()}) for r in rows]
    L = ["# Dataset #2 test results (consolidated)", "", CAVEAT, "", LEGEND + ". Mask: nissl > 0 on the 256x256 harness grid. L1 lower is better; SSIM and PSNR higher is better. No intervals, no p-values.", "",
         "| method | block | n | L1 | SSIM | PSNR (dB) |", "|---|---|---|---|---|---|"]
    L += [f"| {r['method']} | {r['block']} | {r['n']} | {r['L1']:.4f} | {r['SSIM']:.4f} | {r['PSNR']:.2f} |" for r in rows]
    (out / "results_table.md").write_text("\n".join(L) + "\n")


def val_curves(out):
    vb = json.load(open(ROOT / "qc/dataset2_val_baselines.json")); fig, ax = plt.subplots(figsize=(7, 4)); cols = ("#1f77b4", "#d95f02", "#1b9e77")
    for s, c in zip(SEEDS, cols):
        h = list(csv.DictReader(open(ROOT / f"runs/dataset2_seed{s}/history.csv"))); ep = [int(r["epoch"]) for r in h]; v = [float(r["val_L1"]) for r in h]
        ax.plot(ep, v, color=c, lw=1.2, label=f"seed {s}"); i = int(np.argmin(v)); ax.plot(ep[i], v[i], "o", color=c, ms=5)
    for name, ls in (("gray_level_LUT", "--"), ("mean_train_target", ":")):
        ps = vb["per_slice"][name]; ax.axhline(float(np.mean(ps)) if isinstance(ps, list) else float(np.mean(ps["L1"])) if isinstance(ps, dict) else 0, color="0.4", ls=ls, lw=1, label=f"{'Lookup' if name == 'gray_level_LUT' else 'Mean image'} (val)")
    ax.set_xlabel("epoch"); ax.set_ylabel("validation L1 (masked)"); ax.set_title("Dataset #2 validation curves (val block z2-58); dots = best-val epoch", fontsize=9)
    ax.legend(fontsize=8); fig.text(0.01, 0.01, LEGEND + ". Validation only; no test slice used.", fontsize=6.5); fig.tight_layout(rect=(0, 0.03, 1, 1)); fig.savefig(out / "val_curves.png", dpi=160); plt.close(fig)


def panels(out, data_dir, cfg_path):
    import torch
    from mpbench import dataset2_io as io
    from mpbench.adapters import dataset2 as d2
    from models import networks
    doc = d2.load_frozen_split(repo_root=ROOT); v = io.Dataset2Volumes(data_dir, t2w_hi=1.0, verify=True); v.t2w_hi = io.fit_t2w_scale(v.hist, v.mri, doc["nonempty_slice_indices"]["train"])
    tr = [k for k in doc["nonempty_slice_indices"]["train"] if k not in set(v.empty)]; TA, TB = zip(*[v.pair(k) for k in tr]); TB = np.stack(TB)
    lsum = np.zeros((256, 3)); lcnt = np.zeros(256)
    for A, B in zip(TA, TB):
        m = B.max(axis=2) > 0
        for c in range(3): lsum[:, c] += np.bincount(A[m], weights=B[..., c][m].astype(np.float64), minlength=256)
        lcnt += np.bincount(A[m], minlength=256)
    have = np.where(lcnt > 0)[0]; lut = np.stack([np.interp(np.arange(256), have, lsum[have, c] / lcnt[have] / 255.0) for c in range(3)], 1).astype(np.float32)
    cfg = json.load(open(cfg_path)); G = networks.define_G(1, 3, cfg["ngf"], cfg["netG"], cfg["norm"], cfg["use_dropout"])
    G.load_state_dict(torch.load(ROOT / "runs/dataset2_seed20261111/ckpt_final.pt", map_location="cpu", weights_only=False)["G"]); G.eval()
    ids = []
    for lo, hi in ((96, 152), (378, 434)):
        ks = [k for k in doc["nonempty_slice_indices"]["test"] if lo <= k <= hi and k not in set(v.empty)]; ids += [ks[int(round(q * (len(ks) - 1)))] for q in (0.25, 0.5, 0.75)]
    fig, axs = plt.subplots(len(ids), 5, figsize=(11, 2.2 * len(ids)))
    for r, k in enumerate(ids):
        A, B = v.pair(k); tgt = B.astype(np.float32) / 255.0; mk = B.max(axis=2) > 0
        with torch.no_grad(): pr = ((G(torch.from_numpy(A)[None, None].float().div(127.5).sub(1))[0] + 1) / 2).clamp(0, 1).permute(1, 2, 0).numpy()
        lk = lut[A] * mk[..., None]; err = np.abs(pr - tgt).mean(axis=2) * mk; pos = A[A > 0]; lo_, hi_ = (np.percentile(pos, 1), np.percentile(pos, 99)) if pos.size else (0, 255)
        for c, (im, kw) in enumerate(((A, dict(cmap="gray", vmin=lo_, vmax=hi_)), (pr, {}), (lk, {}), (tgt, {}), (err, dict(cmap="magma", vmin=0, vmax=0.4)))):
            ax = axs[r, c]; ax.imshow(im, **kw); ax.set_xticks([]); ax.set_yticks([])
            if r == 0: ax.set_title(("MRI (T2w, 1-99% window)", "Pix2Pix", "Lookup", "Target (nissl)", "Error |Pix2Pix - Target|")[c], fontsize=8)
        axs[r, 0].set_ylabel(f"z{k}", fontsize=8)
    fig.suptitle("Dataset #2 test slices (positional selection, seed 20261111 final). " + LEGEND, fontsize=8); fig.text(0.01, 0.005, CAVEAT, fontsize=6.5)
    fig.tight_layout(rect=(0, 0.015, 1, 0.97)); fig.savefig(out / "prediction_panels.png", dpi=140); plt.close(fig); return ids


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--out", default="outputs/dataset2"); ap.add_argument("--no-panels", action="store_true"); ap.add_argument("--data-dir", default="~/practicum_data/ds003590/data")
    ap.add_argument("--config", default="configs/nextbrain_fold5_he.json"); a = ap.parse_args(); out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    write_table(results_rows(ROOT / "qc/dataset2_test_scores"), out); val_curves(out); print("wrote results_table.{csv,md}, val_curves.png")
    if not a.no_panels: print("panel slices:", panels(out, a.data_dir, a.config)); print("wrote prediction_panels.png")
