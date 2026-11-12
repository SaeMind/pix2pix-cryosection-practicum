"""Dataset #2 extension report artefacts (EXPLORATORY; PROTOCOL_DATASET2_ADDENDUM2.md). Reads stored scores; scores nothing.
Writes outputs/dataset2/results_table_ext.{csv,md}, val_curves_ext.png and windowed panels_ext_ep{100,200,500,1000}.png. The tagged results_table.* and val_curves.png are not touched.
Panel slices are the fixed positional ones (z108, 122, 136, 400, 412, 423), not chosen by score. Display window = 1st-99th percentile of the target inside the tissue mask (nissl > 0), shared across the Pix2Pix, Lookup and Target
columns of a row; MRI windowed separately. Error map is |Pix2Pix - Target| on a fixed 0-0.4 scale. Windowing is display only; metrics are never computed from windowed images.
Epoch 100 panels use seed 20261111 final; epochs 200/500/1000 are the extension snapshots (hash-checked against LOCK_HASHES.txt).
usage: python3 scripts/dataset2_ext_report.py [--out outputs/dataset2] [--no-panels]"""
import argparse, csv, hashlib, json, sys
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "scripts"))
SEEDS, EXT, METS = (20261111, 20261112, 20261113), (200, 500, 1000), ("L1", "SSIM", "PSNR")
SLICES = (108, 122, 136, 400, 412, 423)
LEGEND = "Lookup = non-ML gray-level pixel-value matching from the training set"
CAPTION = "Exploratory; one seed; discriminator and optimizer restarted at epoch 100; display window only."
CAVEAT = "Retrospective multi-dataset evaluation. One donor, two test blocks, descriptive only; within-donor, not generalizable. Split axis and registration quality UNVERIFIED."


def table(out):
    sd, se = ROOT / "qc/dataset2_test_scores", ROOT / "qc/dataset2_test_scores_ext"; base = json.load(open(sd / "baselines_test.json"))["results"]
    entries = [(f"Pix2Pix seed {s} epoch 100 (final)", json.load(open(sd / f"seed{s}_final.json"))) for s in SEEDS]
    entries += [(f"Pix2Pix seed 20261111 extension epoch {e}", json.load(open(se / f"seed20261111_ep{e}.json"))) for e in EXT]
    entries += [("Lookup (gray_level_LUT)", base["gray_level_LUT"]), ("Mean image (mean_train_target)", base["mean_train_target"])]
    rows = []
    for name, r in entries:
        for blk, v in r["blocks"].items(): rows.append(dict(method=name, block=blk, n=v["n"], **{m: v[m] for m in METS}))
        rows.append(dict(method=name, block="pooled (slice-weighted)", n=r["n_slices"], **{m: r["pooled"][m] for m in METS}))
    with open(out / "results_table_ext.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["method", "block", "n", *METS]); w.writeheader(); [w.writerow({k: (f"{v:.6f}" if isinstance(v, float) else v) for k, v in r.items()}) for r in rows]
    L = ["# Dataset #2 test results with the exploratory extension", "", CAVEAT, "", CAPTION, "", LEGEND + ". Mask: nissl > 0 on the 256x256 harness grid. L1 lower is better; SSIM and PSNR higher is better. No intervals, no p-values, no epoch selected by test score.", "",
         "| method | block | n | L1 | SSIM | PSNR (dB) |", "|---|---|---|---|---|---|"]
    L += [f"| {r['method']} | {r['block']} | {r['n']} | {r['L1']:.4f} | {r['SSIM']:.4f} | {r['PSNR']:.2f} |" for r in rows]
    (out / "results_table_ext.md").write_text("\n".join(L) + "\n")


def curves(out):
    h0 = list(csv.DictReader(open(ROOT / "runs/dataset2_seed20261111/history.csv"))); h1 = list(csv.DictReader(open(ROOT / "runs/dataset2_seed20261111_ext/history_ext.csv")))
    ep = [int(r["epoch"]) for r in h0] + [int(r["epoch"]) for r in h1]; v = [float(r["val_L1"]) for r in h0] + [float(r["val_L1"]) for r in h1]; assert ep == list(range(1, 1001)), "epochs not 1..1000"
    vb = json.load(open(ROOT / "qc/dataset2_val_baselines.json")); fig, ax = plt.subplots(figsize=(8, 4))
    ax.plot(ep, v, color="#1f77b4", lw=0.9, label="Pix2Pix seed 20261111 (validation)"); ax.axvline(100, color="0.3", ls="-.", lw=1, label="epoch 100: extension starts (D and Adam restarted, lr back to 2e-4)")
    for e in (100, *EXT): ax.plot(e, v[e - 1], "o", color="#d95f02", ms=4)
    for name, ls in (("gray_level_LUT", "--"), ("mean_train_target", ":")):
        ps = vb["per_slice"][name]; ax.axhline(float(np.mean(ps)) if isinstance(ps, list) else float(np.mean(ps["L1"])), color="0.5", ls=ls, lw=1, label=f"{'Lookup' if name == 'gray_level_LUT' else 'Mean image'} (val)")
    ax.set_xlabel("epoch"); ax.set_ylabel("validation L1 (masked)"); ax.set_title("Dataset #2 validation L1, epochs 1-1000 (val block z2-58); dots = epochs 100/200/500/1000", fontsize=9); ax.legend(fontsize=7)
    fig.text(0.01, 0.025, LEGEND + ". Validation only; no test slice used.", fontsize=6); fig.text(0.01, 0.005, CAPTION, fontsize=6); fig.tight_layout(rect=(0, 0.05, 1, 1)); fig.savefig(out / "val_curves_ext.png", dpi=160); plt.close(fig)


def locked_ok(rel):
    for ln in (ROOT / "LOCK_HASHES.txt").read_text().splitlines():
        if ln and not ln.startswith("#") and ln.split(None, 1)[1].strip() == rel: return ln.split()[0] == hashlib.sha256((ROOT / rel).read_bytes()).hexdigest()
    return False


def panels(out, data_dir, cfg_path):
    import torch
    from mpbench import dataset2_io as io
    from mpbench.adapters import dataset2 as d2
    from models import networks
    doc = d2.load_frozen_split(repo_root=ROOT); v = io.Dataset2Volumes(data_dir, t2w_hi=1.0, verify=True); v.t2w_hi = io.fit_t2w_scale(v.hist, v.mri, doc["nonempty_slice_indices"]["train"])
    tr = [k for k in doc["nonempty_slice_indices"]["train"] if k not in set(v.empty)]; TA, TB = zip(*[v.pair(k) for k in tr]); TB = np.stack(TB)
    assert all(k in doc["nonempty_slice_indices"]["test"] for k in SLICES)
    lsum = np.zeros((256, 3)); lcnt = np.zeros(256)
    for A, B in zip(TA, TB):
        m = B.max(axis=2) > 0
        for c in range(3): lsum[:, c] += np.bincount(A[m], weights=B[..., c][m].astype(np.float64), minlength=256)
        lcnt += np.bincount(A[m], minlength=256)
    have = np.where(lcnt > 0)[0]; lut = np.stack([np.interp(np.arange(256), have, lsum[have, c] / lcnt[have] / 255.0) for c in range(3)], 1).astype(np.float32)
    cfg = json.load(open(cfg_path))
    for e in (100, *EXT):
        rel = "runs/dataset2_seed20261111/ckpt_final.pt" if e == 100 else f"runs/dataset2_seed20261111_ext/ckpt_ep{e}.pt"; assert locked_ok(rel), f"{rel} does not match LOCK_HASHES.txt"
        G = networks.define_G(1, 3, cfg["ngf"], cfg["netG"], cfg["norm"], cfg["use_dropout"]); G.load_state_dict(torch.load(ROOT / rel, map_location="cpu", weights_only=False)["G"]); G.eval()
        fig, axs = plt.subplots(len(SLICES), 5, figsize=(11, 2.2 * len(SLICES)))
        for r, k in enumerate(SLICES):
            A, B = v.pair(k); tgt = B.astype(np.float32) / 255.0; mk = B.max(axis=2) > 0
            with torch.no_grad(): pr = ((G(torch.from_numpy(A)[None, None].float().div(127.5).sub(1))[0] + 1) / 2).clamp(0, 1).permute(1, 2, 0).numpy()
            lk = lut[A] * mk[..., None]; err = np.abs(pr - tgt).mean(axis=2) * mk
            lo, hi = np.percentile(tgt[mk], (1, 99)); win = lambda im: np.clip((im - lo) / max(hi - lo, 1e-6), 0, 1)   # shared target-based window (display only)
            pos = A[A > 0]; mlo, mhi = (np.percentile(pos, 1), np.percentile(pos, 99)) if pos.size else (0, 255)
            for c, (im, kw) in enumerate(((A, dict(cmap="gray", vmin=mlo, vmax=mhi)), (win(pr), {}), (win(lk), {}), (win(tgt), {}), (err, dict(cmap="magma", vmin=0, vmax=0.4)))):
                ax = axs[r, c]; ax.imshow(im, **kw); ax.set_xticks([]); ax.set_yticks([])
                if r == 0: ax.set_title(("MRI (T2w, 1-99% window)", "Pix2Pix", "Lookup", "Target (nissl)", "Error |Pix2Pix - Target|")[c], fontsize=8)
            axs[r, 0].set_ylabel(f"z{k}", fontsize=8)
        fig.suptitle(f"Dataset #2 test slices, Pix2Pix seed 20261111 epoch {e}" + (" (final of original run)" if e == 100 else " (extension snapshot)") + ". Positional slices, not chosen by score.", fontsize=8)
        fig.text(0.01, 0.026, LEGEND, fontsize=7); fig.text(0.01, 0.015, CAPTION + " Metrics are computed on unwindowed images.", fontsize=6); fig.text(0.01, 0.004, CAVEAT, fontsize=6)
        fig.tight_layout(rect=(0, 0.04, 1, 0.97)); fig.savefig(out / f"panels_ext_ep{e}.png", dpi=130); plt.close(fig); print("wrote", out / f"panels_ext_ep{e}.png")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--out", default="outputs/dataset2"); ap.add_argument("--no-panels", action="store_true"); ap.add_argument("--data-dir", default="~/practicum_data/ds003590/data")
    ap.add_argument("--config", default="configs/nextbrain_fold5_he.json"); a = ap.parse_args(); out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    table(out); curves(out); print("wrote results_table_ext.{csv,md}, val_curves_ext.png")
    if not a.no_panels: panels(out, a.data_dir, a.config)
