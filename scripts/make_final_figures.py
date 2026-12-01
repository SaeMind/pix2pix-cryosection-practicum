#!/usr/bin/env python3
"""Final figures (300 dpi PNG + vector PDF): best / median / worst test slice per dataset, plus a pixel-free per-slice L1 summary.

Selection (no hand-picking): per dataset, rank ALL held-out test slices (pooled over donors/folds) by the STORED per-slice Pix2Pix L1 (ascending; ties by slice id).
best = first, worst = last, median = index floor((n-1)/2 + 0.5).  NextBrain: protocol population (fold 4 without the flagged block), best-validation checkpoints, seed 1234.
ds003590: seed 20261111 final checkpoint.  Ahead: seed 20261115 final checkpoint, folds A and B pooled.
NO training, NO re-scoring, NO weight or split change.  The three selected slices per dataset are run once through the stored checkpoint (inference only, checkpoint SHA-256
verified against the stored score file) and each recomputed Pix2Pix and lookup L1 must match the stored per-slice value (abs diff <= 2e-4) or the script exits non-zero without drawing.
This reads the selected test inputs/targets once more (post hoc, display only); no sentinel is created or touched.

Outputs (results/final/figures/):
  best_median_worst_<dataset>.png/.pdf     image panels (contain dataset pixels: do NOT publish; NextBrain is CC BY-NC-ND per the README, status of the others in the repo is UNVERIFIED)
  best_median_worst_selection.csv          which slice, which checkpoint (SHA-256), stored vs recomputed L1
  per_slice_L1_summary.png/.pdf            pixel-free: per-slice L1 of Pix2Pix and lookup per held-out unit, selected slices marked
Run (repo root):  nice -n 19 pix2pix_env/bin/python scripts/make_final_figures.py [--only nextbrain|ds003590|ahead|summary]
"""
import argparse
import csv
import sys
import textwrap
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE)); sys.path.insert(0, str(ROOT / "paper" / "figures"))
import final_eval_lib as L  # noqa: E402
import make_qualitative_panels as Q  # noqa: E402  (adapters: stored-score loading, checkpoint hash check, inference, lookup fit)

OUT = ROOT / "results" / "final" / "figures"
TOL = 2e-4
C = Q.C
ORDER = ("best", "median", "worst")
CHOSEN = {}    # str(slice id) -> label, set per dataset before the adapter runs


def my_pick(ids, l1_p, l1_l):
    """Replacement for Q.pick: return the pre-selected slices that belong to this adapter's id list, labelled best/median/worst."""
    diff = np.asarray(l1_p, float) - np.asarray(l1_l, float)
    return [(CHOSEN[str(i)], k) for k, i in enumerate(ids) if str(i) in CHOSEN], diff


Q.pick = my_pick


def choose(ids, values):
    pk = L.percentile_picks(values, ids)
    return {str(ids[pk[k]]): k for k in ORDER}, {k: float(values[pk[k]]) for k in ORDER}


def stored_nextbrain():
    ids, vals = [], []
    for k, (i, arms) in L.load_nextbrain().items():
        i2, a2 = L.select_population(i, arms, L.NB_PROTOCOL_POP[k])
        ids += i2; vals += list(a2["pix2pix"]["L1"])
    return ids, np.array(vals)


def stored_ds003590():
    S = L._J("qc/dataset2_test_scores/seed20261111_final.json")["per_slice"]
    return S["ids"], np.array(S["L1"], float)


def stored_ahead():
    ids, vals = [], []
    for f in ("A", "B"):
        S = L._J(f"outputs/dataset3/test_scores/fold{f}_seed20261115_final.json")
        ids += list(S["ids"]); vals += list(S["arms"]["pix2pix"]["L1"])
    return ids, np.array(vals, float)


def run_nextbrain(ids, vals):
    CHOSEN.clear(); ch, _ = choose(ids, vals); CHOSEN.update(ch)
    folds = sorted({int(next(k for k, (i, _a) in L.load_nextbrain().items() if sid in set(i))) for sid in ch})
    blocks = []
    for k in folds:
        b = Q.nextbrain(k); b["short"] = f"fold {k}"; blocks.append(b)
    return blocks


def run_ds003590(ids, vals):
    CHOSEN.clear(); ch, _ = choose(ids, vals); CHOSEN.update(ch)
    b = Q.ds003590(); b["short"] = "ds003590"
    return [b]


def run_ahead(ids, vals):
    CHOSEN.clear(); ch, _ = choose(ids, vals); CHOSEN.update(ch)
    blocks = []
    for f in ("A", "B"):
        if any(sid.startswith("152017/") if f == "A" else sid.startswith("122017/") for sid in ch):
            b = Q.ahead(f); b["short"] = f"fold {f}"; blocks.append(b)
    return blocks


def draw(blocks, stem, input_desc, target_desc, n_total, extra=""):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    plt.rcParams.update({"pdf.fonttype": 42, "ps.fonttype": 42, "font.family": "DejaVu Sans"})
    rows = sorted([(b, r) for b in blocks for r in b["rows"]], key=lambda br: ORDER.index(br[1]["pos"]))
    cols = [("Input", C["black"]), ("Pix2Pix", C["blue"]), ("Lookup", C["orange"]), ("Target", C["green"]), ("Pix2Pix error x4", C["verm"])]
    nr, tile = len(rows), 2.0
    W, H = 5 * tile + 2.1, nr * tile + 1.3
    fig = plt.figure(figsize=(W, H))
    gs = fig.add_gridspec(nr, 5, left=2.1 / W, right=0.995, top=1 - 0.45 / H, bottom=0.85 / H, wspace=0.02, hspace=0.03)
    for i, (b, r) in enumerate(rows):
        err = np.clip(np.abs(r["P"] - r["T"]) * 4, 0, 1)
        inm = r["A"] > 0
        Ld = r["L"] * (inm[..., None] if r["L"].ndim == 3 else inm)
        for j, im in enumerate([r["A"], r["P"], Ld, r["T"], err]):
            ax = fig.add_subplot(gs[i, j]); ax.set_xticks([]); ax.set_yticks([])
            for s in ax.spines.values():
                s.set_visible(False)
            if im.ndim == 2:
                ax.imshow(Q.to_u8(im), cmap="gray", vmin=0, vmax=255, interpolation="nearest")
            else:
                ax.imshow(Q.to_u8(im), interpolation="nearest")
            if i == 0:
                ax.set_title(cols[j][0], fontsize=10, fontweight="bold", color=cols[j][1])
        lab = f"{r['pos'].upper()} of {n_total}\n{b['short']}  {r['slice_id']}\nL1 {r['l1p']:.3f} vs {r['l1l']:.3f}" + ("\nflagged block" if r["flagged"] else "")
        fig.text(2.0 / W, 1 - (0.45 + (i + 0.5) * tile) / H, lab, ha="right", va="center", fontsize=8)
    ck = "; ".join(dict.fromkeys(f"{b['short']}: {b['ckpt']}, seed {b['seed']}" for b in blocks))
    key = (f"Input = {input_desc}. Pix2Pix = {ck}. Lookup = gray-level lookup (fit on training data only); L1 label = Pix2Pix vs lookup. Target = histology section ({target_desc}). "
           f"Error = |prediction - target| x 4, clipped. Rows = best / median / worst of {n_total} held-out slices by Pix2Pix L1 (selection by stored scores, no hand-picking). {extra} "
           f"Retrospective multi-dataset evaluation; single slices are illustrations, not evidence of performance.")
    fig.text(0.01, 0.75 / H, "\n".join(textwrap.wrap(key, 150)), ha="left", va="top", fontsize=7)
    fig.savefig(OUT / f"{stem}.png", dpi=300); fig.savefig(OUT / f"{stem}.pdf"); plt.close(fig)
    print("wrote", stem)


def selection_rows(name, blocks, n_total):
    out = []
    for b in blocks:
        for r in b["rows"]:
            ok = abs(r["l1p"] - r["l1p_s"]) <= TOL and abs(r["l1l"] - r["l1l_s"]) <= TOL
            out.append(dict(dataset=name, rank=r["pos"], slice_id=r["slice_id"], unit=b["name"], n_ranked=n_total, pix2pix_L1_stored=round(r["l1p_s"], 6), pix2pix_L1_recomputed=round(r["l1p"], 6),
                            lookup_L1_stored=round(r["l1l_s"], 6), lookup_L1_recomputed=round(r["l1l"], 6), in_flagged_block=r["flagged"], match=ok, checkpoint=b["ckpt_path"],
                            ckpt_sha256=b["ckpt_sha"], seed=b["seed"]))
    return out


def summary_plot(sel):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    plt.rcParams.update({"pdf.fonttype": 42, "ps.fonttype": 42, "font.family": "DejaVu Sans"})
    units = L.all_units()
    fig, axes = plt.subplots(1, 3, figsize=(11, 4.2), gridspec_kw={"width_ratios": [5, 1, 2]})
    groups = {"NextBrain (MRI to H&E)": axes[0], "ds003590 (T2w to Nissl)": axes[1], "Ahead (R2* to thionin)": axes[2]}
    rng = np.random.RandomState(0)
    for ds, ax in groups.items():
        us = [u for u in units if u.dataset == ds]
        for xi, u in enumerate(us):
            for off, arm, col in ((-0.18, "pix2pix", C["blue"]), (0.18, "lookup", C["orange"])):
                v = u.scores[arm]["L1"]
                ax.scatter(xi + off + rng.uniform(-0.08, 0.08, len(v)), v, s=2, alpha=0.25, color=col, linewidths=0)
                ax.hlines(v.mean(), xi + off - 0.15, xi + off + 0.15, color="black", lw=1.5)
        ax.set_xticks(range(len(us))); ax.set_xticklabels([u.unit.replace(", donor ", "\n").replace(": train", "\ntrain").replace(", test", "\ntest").replace("single subject, 2 held-out blocks", "1 subject\n2 blocks") for u in us], fontsize=7)
        ax.set_title(ds, fontsize=9); ax.spines[["top", "right"]].set_visible(False)
    axes[0].set_ylabel("per-slice L1 (masked, [0,1] scale)")
    h = [plt.Line2D([], [], marker="o", ls="", color=C["blue"], ms=4), plt.Line2D([], [], marker="o", ls="", color=C["orange"], ms=4), plt.Line2D([], [], color="black", lw=1.5)]
    axes[2].legend(h, ["Pix2Pix", "Lookup", "mean"], fontsize=7, frameon=False, loc="upper right")
    fig.suptitle("Per-slice held-out L1 (no image pixels). Retrospective multi-dataset evaluation; ds003590 is one subject (within-subject, not generalisable).", fontsize=8)
    fig.tight_layout(rect=(0, 0, 1, 0.94))
    fig.savefig(OUT / "per_slice_L1_summary.png", dpi=300); fig.savefig(OUT / "per_slice_L1_summary.pdf"); plt.close(fig)
    print("wrote per_slice_L1_summary")


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--only", choices=("nextbrain", "ds003590", "ahead", "summary")); a = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    sel_path = OUT / "best_median_worst_selection.csv"
    sel = [r for r in csv.DictReader(open(sel_path))] if sel_path.exists() else []
    specs = {
        "nextbrain": (stored_nextbrain, run_nextbrain, "best_median_worst_nextbrain", "ex vivo MRI", "H&E", "NextBrain (MRI to H&E)", "Protocol population, 5 donors pooled."),
        "ds003590": (stored_ds003590, run_ds003590, "best_median_worst_ds003590", "T2w MRI", "Nissl", "ds003590 (T2w to Nissl)", "Single subject; the two held-out blocks are within-subject, not generalisable."),
        "ahead": (stored_ahead, run_ahead, "best_median_worst_ahead", "R2*", "thionin", "Ahead (R2* to thionin)", "Folds A and B pooled; the two donors differ in intensity scale, so best and worst may come from different donors."),
    }
    bad = []
    for key, (stored, run, stem, inp, tgt, name, extra) in specs.items():
        if a.only and a.only != key:
            continue
        ids, vals = stored()
        blocks = run(ids, vals)
        rows = selection_rows(name, blocks, len(ids))
        if any(not r["match"] for r in rows):
            bad += [(key, r["slice_id"]) for r in rows if not r["match"]]
            print("MISMATCH, not drawn:", key, file=sys.stderr)
            continue
        draw(blocks, stem, inp, tgt, len(ids), extra)
        sel = [r for r in sel if r["dataset"] != name] + rows
    if not a.only or a.only == "summary":
        summary_plot(sel)
    if sel:
        with open(sel_path, "w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(sel[0])); w.writeheader(); w.writerows(sel)
    print("BAD:", bad)
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
