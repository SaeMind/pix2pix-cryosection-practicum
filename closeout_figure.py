#!/usr/bin/env python3
"""closeout_figure.py: validation L1 vs epoch for all 5 folds, best epoch marked, fold 5 resume marker. Unlocked tooling; uses only the epoch and val_L1 columns of history.csv.
usage: python closeout_figure.py --fold5-history PATH [--root .] [--histories H1 H2 H3 H4] [--resume-epoch 26] [--out-stem <root>/outputs/closeout/val_curves_5folds]

--fold5-history is REQUIRED and has no default. Do NOT pass the real fold 5 history.csv before fold 5 scoring (the status rules only allow its epoch and seconds columns until then);
test with a synthetic history. Best epoch = epoch of the minimum val_L1 (first on ties), the same rule as the best-validation checkpoint. If an epoch occurs twice (resume), the LAST row is kept.
Writes <out-stem>.png and <out-stem>.pdf at 300 dpi."""
import argparse, csv, sys
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt


def read_history(path):
    by = {}
    with open(path, newline="") as f:
        rd = csv.DictReader(f)
        if not {"epoch", "val_L1"} <= set(rd.fieldnames or ()): raise ValueError(f"{path}: needs columns epoch and val_L1, has {rd.fieldnames}")
        for r in rd: by[int(r["epoch"])] = float(r["val_L1"])
    ep = sorted(by); return ep, [by[e] for e in ep]


def best_of(ep, v):
    i = min(range(len(v)), key=lambda j: (v[j], ep[j])); return ep[i], v[i]


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0]); ap.add_argument("--root", default="."); ap.add_argument("--fold5-history", required=True)
    ap.add_argument("--histories", nargs=4, help="history.csv for folds 1-4 (default <root>/outputs/nextbrain_fold{k}_he/history.csv)"); ap.add_argument("--resume-epoch", type=int, default=26); ap.add_argument("--out-stem"); a = ap.parse_args(argv)
    root = Path(a.root).resolve(); hs = a.histories or [str(root / f"outputs/nextbrain_fold{k}_he/history.csv") for k in (1, 2, 3, 4)]; hs = list(hs) + [a.fold5_history]
    stem = Path(a.out_stem) if a.out_stem else root / "outputs/closeout/val_curves_5folds"; stem.parent.mkdir(parents=True, exist_ok=True)
    fig, ax = plt.subplots(figsize=(8, 4.8)); cols = plt.get_cmap("tab10").colors
    for k, p in enumerate(hs, 1):
        ep, v = read_history(p); be, bv = best_of(ep, v); c = cols[k - 1]
        ax.plot(ep, v, color=c, lw=1.2, label=f"Fold {k} (best {bv:.4f} @ epoch {be})"); ax.plot([be], [bv], marker="*", ms=11, color=c, mec="black", mew=0.6, zorder=5)
        print(f"fold {k}: epochs {ep[0]}-{ep[-1]}, best val_L1 {bv:.4f} at epoch {be}")
        if k == 5:
            ax.axvline(a.resume_epoch, color=c, ls="--", lw=1); ax.text(a.resume_epoch + 0.8, ax.get_ylim()[1], f"fold 5 resumed at epoch {a.resume_epoch}", color=c, fontsize=7, va="top", rotation=90)
            print(f"resume_marker_epoch={a.resume_epoch}")
    ax.set_xlabel("epoch"); ax.set_ylabel("validation masked L1 (lower is better)"); ax.set_title("NextBrain MRI to H&E: validation L1 by epoch, 5 folds (validation set only; star = best epoch)", fontsize=9)
    ax.grid(alpha=0.3); ax.legend(fontsize=7, loc="upper right"); fig.tight_layout()
    for ext in ("png", "pdf"): fig.savefig(f"{stem}.{ext}", dpi=300)
    print(f"wrote {stem}.png and {stem}.pdf (300 dpi)")


if __name__ == "__main__":
    main()
