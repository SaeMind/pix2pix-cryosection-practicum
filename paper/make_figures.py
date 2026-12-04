#!/usr/bin/env python3
"""Figures F2-F6 for the 2D paper. READ-ONLY on stored scores: no training, no inference,
no test re-scoring, no NextBrain (or any other) image is read or drawn.

Inputs (all stored):
  results/eval_table.csv, results/epoch_table.csv
  paired_diff_tables/long_all.csv  (+ best_LUT.json for the stored block-bootstrap intervals)
  outputs/dataset3/diagnostics/diagnostics_fold{A,B}.json
  runs/*/history.csv, outputs/nextbrain_fold*_he/history.csv
Outputs: paper/figures/F2..F6 (.pdf vector + .png 300 dpi), figure_data.csv, CAPTIONS.md
Run from the repo root:  python3 paper/make_figures.py
"""
import json
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.lines import Line2D
from matplotlib.patches import Patch

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "paper" / "figures"
OUT.mkdir(parents=True, exist_ok=True)

# Okabe-Ito colour-blind-safe palette
C = dict(black="#000000", orange="#E69F00", sky="#56B4E9", green="#009E73",
         yellow="#F0E442", blue="#0072B2", verm="#D55E00", purple="#CC79A7", grey="#7F7F7F")
P2P, LUT, MEAN, FLAG = C["blue"], C["orange"], C["grey"], C["verm"]
# seed colours: seed 1 blue, seed 2 GREEN (green is reserved for seed 2), seed 3 purple. Vermilion is reserved for "flagged".
SEEDCOL = [C["blue"], C["green"], C["purple"]]
FOLDCOL = [C["blue"], C["sky"], C["purple"], C["black"], C["grey"]]  # NextBrain folds (no green, no vermilion)

plt.rcParams.update({
    "pdf.fonttype": 42, "ps.fonttype": 42, "font.size": 8, "axes.titlesize": 9,
    "axes.labelsize": 8, "legend.fontsize": 7, "xtick.labelsize": 7, "ytick.labelsize": 7,
    "axes.spines.top": False, "axes.spines.right": False, "figure.dpi": 100,
    "savefig.dpi": 300, "font.family": "DejaVu Sans",
})

DATA = []  # rows for figure_data.csv


def rec(fig, panel, series, x, y, lo=None, hi=None, note="", source=""):
    DATA.append(dict(figure=fig, panel=panel, series=series, x=x, y=y, ci_lo=lo, ci_hi=hi,
                     note=note, source=source))


def save(fig, name):
    fig.savefig(OUT / f"{name}.pdf", bbox_inches="tight")
    fig.savefig(OUT / f"{name}.png", dpi=300, bbox_inches="tight")
    plt.close(fig)
    print("wrote", name)


ev = pd.read_csv(ROOT / "results/eval_table.csv", dtype={"fold": str, "seed": str})
ep = pd.read_csv(ROOT / "results/epoch_table.csv")
lg = pd.read_csv(ROOT / "paired_diff_tables/long_all.csv")
pdj = json.load(open(ROOT / "paired_diff_tables/best_LUT.json"))
SRC_EV, SRC_PD = "results/eval_table.csv", "paired_diff_tables/best_LUT.json"

is_nb = ev.dataset.str.startswith("NextBrain")
is_ds = ev.dataset.str.startswith("ds003590")
is_ah = ev.dataset.str.startswith("Ahead")
is_p2p = ev.method == "Pix2Pix"
is_lut = ev.method.str.startswith("Lookup")
is_mean = ev.method == "Mean image"

# ------------------------------------------------------------------ F2
nb = ev[is_nb & ev.fold.isin(list("12345")) & (ev.population == "whole")]
p2p = {f: nb[(nb.fold == f) & (nb.method == "Pix2Pix") & (nb.checkpoint_kind == "best")].L1.iloc[0] for f in "12345"}
lut = {f: nb[(nb.fold == f) & is_lut.loc[nb.index]].L1.iloc[0] for f in "12345"}
donor = {f: nb[nb.fold == f].held_out_unit.iloc[0].replace("donor ", "") for f in "12345"}
pooled = ev[is_nb & (ev.fold == "1-5") & (ev.population == "all whole")]
pp = pooled[pooled.method == "Pix2Pix"].L1.iloc[0]
pl = pooled[pooled.method.str.startswith("Lookup")].L1.iloc[0]

pf = {(r["fold"], r["population"]): r for r in pdj["folds"]}
pool_w = pdj["pooled"]["whole"]

fig, (a1, a2) = plt.subplots(1, 2, figsize=(7.2, 3.1), gridspec_kw=dict(width_ratios=[1.05, 1]))
labels = [f"fold {f}\n{donor[f]}" for f in "12345"] + ["pooled\n(mean)"]
x = np.arange(6)
yp = [p2p[f] for f in "12345"] + [pp]
yl = [lut[f] for f in "12345"] + [pl]
a1.bar(x - 0.19, yp, 0.36, color=P2P)
a1.bar(x + 0.19, yl, 0.36, color=LUT)
a1.axvline(4.5, color="k", lw=0.5, ls=":")
# protocol basis (excluding the flagged block) for folds 4 and 5: hatched overlay on the whole-population bars
for f in "45":
    ex = ev[is_nb & (ev.fold == f) & (ev.population == "excl_flagged")]
    xp, xl_ = int(f) - 1, int(f) - 1
    ep_, el_ = ex[(ex.method == "Pix2Pix") & (ex.checkpoint_kind == "best")].L1.iloc[0], ex[ex.method.str.startswith("Lookup")].L1.iloc[0]
    a1.bar(xp - 0.19, ep_, 0.36, fill=False, hatch="////", edgecolor="k", lw=0)
    a1.bar(xl_ + 0.19, el_, 0.36, fill=False, hatch="////", edgecolor="k", lw=0)
    rec("F2", "A_L1", "Pix2Pix excl_flagged", f"fold {f} {donor[f]}", ep_, note="protocol basis (excluding flagged block); best-val ckpt; hatched overlay", source=SRC_EV)
    rec("F2", "A_L1", "Lookup excl_flagged", f"fold {f} {donor[f]}", el_, note="protocol basis (excluding flagged block); hatched overlay", source=SRC_EV)
# NextBrain final-epoch Pix2Pix rows: third marker where eval_table.csv has them
fin = ev[is_nb & (ev.method == "Pix2Pix") & (ev.checkpoint_kind == "final") & (ev.population == "whole") & ev.fold.isin(list("12345"))]
for f in "12345":
    r_ = fin[fin.fold == f]
    if len(r_):
        a1.scatter([int(f) - 1 - 0.19], [r_.L1.iloc[0]], marker="D", s=26, facecolor="white", edgecolor="k", zorder=5, lw=1.1)
        rec("F2", "A_L1", "Pix2Pix final ep100", f"fold {f} {donor[f]}", r_.L1.iloc[0], note="whole; final checkpoint (third marker)", source=SRC_EV)
        print(f"  F2 third marker: fold {f} final-epoch Pix2Pix L1 = {r_.L1.iloc[0]:.6f}")
    else:
        print(f"  F2 third marker: fold {f} final-epoch Pix2Pix: NOT AVAILABLE (not in results/eval_table.csv; nothing computed)")
        rec("F2", "A_L1", "Pix2Pix final ep100", f"fold {f} {donor[f]}", float("nan"), note="NOT AVAILABLE in eval_table.csv; not computed", source=SRC_EV)
print("  F2 third marker: pooled final-epoch Pix2Pix: NOT AVAILABLE (not computed)")
a1.set_xticks(x, labels)
a1.set_ylabel("Test L1 (intensity in [0, 1])")
a1.set_title("A. Per-fold test L1, whole population")
a1.legend(handles=[Patch(color=P2P, label="Pix2Pix, best-val ckpt (seed 1234)"), Patch(color=LUT, label="Gray-level lookup"),
                   Patch(fill=False, hatch="////", edgecolor="k", lw=0, label="excl. flagged block (folds 4, 5)"),
                   Line2D([], [], marker="D", ls="", mfc="white", mec="k", label="Pix2Pix, final ep 100 (fold 5 only)")],
          frameon=False, loc="upper left", fontsize=6.5)
a1.set_ylim(0, 0.30)
for f, i in zip("12345", range(5)):
    rec("F2", "A_L1", "Pix2Pix", f"fold {f} {donor[f]}", p2p[f], note="whole; best-val ckpt", source=SRC_EV)
    rec("F2", "A_L1", "Lookup", f"fold {f} {donor[f]}", lut[f], note="whole", source=SRC_EV)
rec("F2", "A_L1", "Pix2Pix", "pooled", pp, note="all whole; mean of 5 donor means", source=SRC_EV)
rec("F2", "A_L1", "Lookup", "pooled", pl, note="all whole; mean of 5 donor means", source=SRC_EV)

# panel B: paired difference (Pix2Pix minus lookup), block-bootstrap 95% CI (stored)
yy = np.arange(6)[::-1]  # fold 1 on top
for f, y in zip("12345", yy[:5]):
    r = pf[(int(f), "whole")]
    lo, hi = r["ci95_block_bootstrap"]
    a2.errorbar(r["mean_diff"], y, xerr=[[r["mean_diff"] - lo], [hi - r["mean_diff"]]], fmt="o", color=P2P,
                capsize=2.5, ms=4.5, label="whole" if f == "1" else None)
    rec("F2", "B_paired_diff", "whole", f"fold {f} {donor[f]}", r["mean_diff"], lo, hi,
        note="Pix2Pix minus lookup, L1; 95% CI block bootstrap (stored)", source=SRC_PD)
    if f in ("4", "5"):  # excluding flagged block, secondary
        e = pf[(int(f), "excluding_flagged")]
        elo, ehi = e["ci95_block_bootstrap"]
        a2.errorbar(e["mean_diff"], y - 0.25, xerr=[[e["mean_diff"] - elo], [ehi - e["mean_diff"]]], fmt="s",
                    mfc="white", color=C["black"], capsize=2.5, ms=4,
                    label="excl. flagged block" if f == "4" else None)
        rec("F2", "B_paired_diff", "excl_flagged", f"fold {f} {donor[f]}", e["mean_diff"], elo, ehi,
            note="excluding flagged block; secondary", source=SRC_PD)
pm, (plo, phi) = pool_w["mean_of_donor_means"], pool_w["ci95_mean_of_donor_means"]
a2.errorbar(pm, yy[5], xerr=[[pm - plo], [phi - pm]], fmt="D", color=C["black"], capsize=2.5, ms=5,
            label="pooled (cluster = donor)")
rec("F2", "B_paired_diff", "pooled_whole", "pooled K=5", pm, plo, phi,
    note="mean of donor means; two-stage bootstrap CI (stored)", source=SRC_PD)
a2.axvline(0, color="k", lw=0.7)
a2.set_yticks(yy, [f"fold {f} {donor[f]}" for f in "12345"] + ["pooled"])
a2.set_xlabel("Paired L1 difference, Pix2Pix minus lookup\n(negative = Pix2Pix lower)")
a2.set_title("B. Paired difference, 95% interval")
a2.legend(frameon=False, loc="upper center", bbox_to_anchor=(0.45, -0.25), ncol=2, fontsize=6.5)
a2.set_xlim(-0.075, 0.03)
fig.tight_layout()
save(fig, "F2_nextbrain_per_fold")

# ------------------------------------------------------------------ F3
def block_diff(fold, ckpt):
    d = lg[(lg.fold == fold) & (lg.checkpoint == ckpt) & (lg.metric == "L1")]
    pv = d.pivot_table(index=["block", "flagged"], columns="arm", values="value").reset_index()
    pv["diff"] = pv["pix2pix"] - pv["gray_level_LUT"]
    # block means; blocks are the unit shown
    g = d.pivot_table(index=["block", "slice_id", "flagged"], columns="arm", values="value").reset_index()
    g["diff"] = g["pix2pix"] - g["gray_level_LUT"]
    b = g.groupby("block").agg(diff=("diff", "mean"), n=("diff", "size"), flagged=("flagged", "max")).reset_index()
    return b.sort_values("diff").reset_index(drop=True), g


_nr = [block_diff(f_, "best")[0].n for f_ in (3, 5)]
NRTXT = f"{int(min(x_.min() for x_ in _nr))}-{int(max(x_.max() for x_ in _nr))}"
print("  F3 slices per block, folds 3 and 5 pooled range:", NRTXT)
fig, axs = plt.subplots(1, 2, figsize=(7.4, 3.2), sharey=True)
cross = []
NR = []
for ax, (fold, ckpt, lab) in zip(axs, [(3, "best", "fold 3 (P58-16)"), (5, "best", "fold 5 (EX9-19)")]):
    b, g = block_diff(fold, ckpt)
    cross.append((fold, g["diff"].mean(), pf[(fold, "whole")]["mean_diff"]))
    cols = [FLAG if fl else (P2P if v < 0 else C["purple"]) for v, fl in zip(b["diff"], b["flagged"])]
    ax.bar(np.arange(len(b)), b["diff"], color=cols, width=0.85)
    NR.append((b.n.min(), b.n.max()))
    for i, r in b[b.flagged].iterrows():
        ax.annotate("flagged", (i, r["diff"]), xytext=(0, 5 if r["diff"] >= 0 else -9),
                    textcoords="offset points", ha="center", fontsize=6.5, color=FLAG)
        ax.plot(i, r["diff"], marker="v" if r["diff"] < 0 else "^", color=FLAG, ms=4, mec="k", mew=0.4)
    ax.axhline(0, color="k", lw=0.7)
    ax.set_xlabel(f"Test blocks sorted by paired difference (n = {len(b)})\nequal weight per block; blocks have {NRTXT} slices")
    ax.set_title(lab + (": no flagged block" if not b.flagged.any() else ""))
    for i, r in b.iterrows():
        rec("F3", lab, "block_mean_diff", r["block"], r["diff"], note=f"rank {i+1}; n_slices={r['n']}; flagged={bool(r['flagged'])}; best-val ckpt",
            source="paired_diff_tables/long_all.csv")
axs[0].set_ylabel("Block-mean L1 difference, Pix2Pix minus lookup\n(negative = Pix2Pix lower)")
axs[0].legend(handles=[Line2D([], [], marker="s", ls="", color=P2P, label="Pix2Pix lower"),
                       Line2D([], [], marker="s", ls="", color=C["purple"], label="Pix2Pix higher"),
                       Line2D([], [], marker="s", ls="", color=FLAG, label="flagged block")],
              frameon=False, loc="upper left")
fig.tight_layout()
save(fig, "F3_nextbrain_block_paired_diff")
for fold, mine, stored in cross:
    print(f"  cross-check fold {fold}: mean slice diff from long_all {mine:+.6f} vs stored {stored:+.6f}")
    assert abs(mine - stored) < 1e-6, "long_all does not reproduce stored mean_diff"

# ------------------------------------------------------------------ F4 (ds003590)
d3 = ev[is_ds & (ev.population == "pooled (both test blocks)")]
ext = d3[d3.checkpoint_kind.astype(str).str.startswith("extension")]
seeds = ["20261111", "20261112", "20261113"]
fig, ax = plt.subplots(figsize=(6.4, 3.3))
xt, xl = [], []
pos = 0
for kind, name in [("best", "best-val\ncheckpoint"), ("final", "final\n(epoch 100)")]:
    for k, s in enumerate(seeds):
        r = d3[(d3.checkpoint_kind == kind) & (d3.seed == s) & (d3.method == "Pix2Pix")].iloc[0]
        ax.scatter(pos + (k - 1) * 0.18, r.L1, color=SEEDCOL[k], s=28, zorder=3,
                   label=f"seed {s}" if kind == "best" else None)
        rec("F4", "ckpt", f"seed {s}", f"{kind} (epoch {r.epoch})", r.L1,
            note="pooled 92 test slices; 2 blocks; single animal/subject", source=SRC_EV)
    xt.append(pos); xl.append(name); pos += 1
for e_ in [200, 500, 1000]:
    r = ext[ext.epoch.astype(str) == str(e_)].iloc[0]
    ax.scatter(pos, r.L1, marker="s", color=SEEDCOL[0], edgecolor="k", s=32, zorder=3,
               label="seed 20261111 extension (exploratory)" if e_ == 200 else None)
    rec("F4", "extension", "seed 20261111 extension", f"epoch {e_}", r.L1,
        note="exploratory / post hoc; one seed", source=SRC_EV)
    xt.append(pos); xl.append(f"extension\nepoch {e_}"); pos += 1
lk = d3[is_lut.loc[d3.index]].L1.iloc[0]
mn = d3[is_mean.loc[d3.index]].L1.iloc[0]
ax.axhline(lk, color=LUT, ls="--", lw=1.3, label=f"Gray-level lookup ({lk:.3f})")
ax.axhline(mn, color=MEAN, ls=":", lw=1.3, label=f"Mean image ({mn:.3f})")
rec("F4", "reference", "Lookup", "all", lk, note="pooled 92 test slices", source=SRC_EV)
rec("F4", "reference", "Mean image", "all", mn, note="pooled 92 test slices", source=SRC_EV)
ax.set_xticks(xt, xl)
ax.set_ylabel("Test L1 (mean abs. error, intensity in [0, 1])")
ax.set_ylim(0.05, 0.21)
ax.set_title("ds003590 (T2w to Nissl RGB): test L1 per checkpoint, pooled test blocks")
ax.legend(frameon=False, ncol=3, loc="upper center", fontsize=6.5)
fig.tight_layout()
save(fig, "F4_ds003590_checkpoints")

# ------------------------------------------------------------------ F5 (Ahead)
DIAG_GAPS = []
diag = {f: json.load(open(ROOT / f"outputs/dataset3/diagnostics/diagnostics_fold{f}.json")) for f in "AB"}
fig, axs = plt.subplots(1, 2, figsize=(7.0, 3.2), sharey=False)
for ax, f in zip(axs, "AB"):
    arms = diag[f]["arms"]
    sk = [f"seed{s}_final" for s in ("20261115", "20261116", "20261117")]
    for i, k in enumerate(sk):
        a = arms[k]
        ax.scatter(i - 0.1, a["L1_uncalibrated_recomputed"], color=P2P, s=30, zorder=3,
                   label="as scored (uncalibrated)" if i == 0 else None)
        ax.scatter(i + 0.1, a["L1_calibrated_oracle"], facecolor="white", edgecolor=P2P, linewidth=1.3, marker="^", s=36, zorder=3,
                   label="oracle-calibrated (hollow; diagnostic only)" if i == 0 else None)
        ax.plot([i - 0.1, i + 0.1], [a["L1_uncalibrated_recomputed"], a["L1_calibrated_oracle"]], color="0.8", lw=0.8, zorder=1)
        s = k.split("_")[0].replace("seed", "")
        rec("F5", f"fold {f} ({diag[f]['train_donor']} to {diag[f]['test_donor']})", f"seed {s} uncalibrated", "final epoch 100",
            a["L1_uncalibrated_recomputed"], note="as scored", source="outputs/dataset3/diagnostics/diagnostics_fold%s.json" % f)
        rec("F5", f"fold {f} ({diag[f]['train_donor']} to {diag[f]['test_donor']})", f"seed {s} oracle-calibrated", "final epoch 100",
            a["L1_calibrated_oracle"], note="per-fold affine fitted on the test slices: diagnostic, not a result",
            source="outputs/dataset3/diagnostics/diagnostics_fold%s.json" % f)
    for key, col, ls, nm in [("gray_level_LUT", LUT, "--", "Lookup"), ("mean_train_target", MEAN, ":", "Mean image")]:
        u, o = arms[key]["L1_uncalibrated_recomputed"], arms[key]["L1_calibrated_oracle"]
        ax.axhline(u, color=col, ls=ls, lw=1.2, label=f"{nm}, uncalibrated")
        ax.axhline(o, color=col, ls=ls, lw=0.7, alpha=0.6, label=f"{nm}, oracle-calibrated")
        rec("F5", f"fold {f}", f"{nm} uncalibrated", "reference", u, source="outputs/dataset3/diagnostics/diagnostics_fold%s.json" % f)
        rec("F5", f"fold {f}", f"{nm} oracle-calibrated", "reference", o,
            note="diagnostic only", source="outputs/dataset3/diagnostics/diagnostics_fold%s.json" % f)
    ax.set_xticks(range(3), ["seed\n20261115", "seed\n20261116", "seed\n20261117"])
    ax.set_title(f"Fold {f}: train {diag[f]['train_donor']}, test {diag[f]['test_donor']}\n({diag[f]['n_slices']} test slices)")
    ax.set_xlim(-0.5, 2.5)
axs[0].set_ylabel("Test L1 at final epoch 100 (intensity in [0, 1])")
h, l = axs[1].get_legend_handles_labels()
fig.legend(h, l, frameon=False, fontsize=6.5, loc="lower center", ncol=3, bbox_to_anchor=(0.5, -0.12))
fig.tight_layout()
save(fig, "F5_ahead_final_calibration")

# ------------------------------------------------------------------ F6 (validation curves)
runs = []
for k in range(1, 6):
    runs.append(("NextBrain (MRI to H&E)", f"fold {k}", f"outputs/nextbrain_fold{k}_he/history.csv"))
for s in ("20261111", "20261112", "20261113"):
    runs.append(("ds003590 (T2w to Nissl)", f"seed {s}", f"runs/dataset2_seed{s}/history.csv"))
for f in "AB":
    for s in ("20261115", "20261116", "20261117"):
        runs.append((f"Ahead fold {f} (R2* to thionin)", f"seed {s}", f"runs/dataset3_fold{f}_seed{s}/history.csv"))
groups = []
for g, *_ in runs:
    if g not in groups:
        groups.append(g)
fig, axs = plt.subplots(2, 2, figsize=(7.4, 5.6))
axs = axs.ravel()
for ax, g in zip(axs, groups):
    for i, (gg, lab, p) in enumerate([r for r in runs if r[0] == g]):
        h = pd.read_csv(ROOT / p)
        ib = int(h.val_L1.idxmin())
        be, bv = int(h.epoch[ib]), float(h.val_L1[ib])
        col = (FOLDCOL if g.startswith("NextBrain") else SEEDCOL)[i]
        ax.plot(h.epoch, h.val_L1, color=col, lw=0.9, label=f"{lab} (best ep {be})")
        ax.scatter([be], [bv], color=col, edgecolor="k", s=26, zorder=4, marker="*")
        for ee, vv in zip(h.epoch, h.val_L1):
            rec("F6", g, lab, int(ee), float(vv), note="val L1", source=p)
        rec("F6", g, lab, be, bv, note="BEST-VALIDATION EPOCH (argmin val_L1)", source=p)
    ax.set_title(g + (", seed 1234" if g.startswith("NextBrain") else ""))
    ax.set_xlabel("Epoch")
    ax.set_ylabel("Validation L1 (intensity in [0, 1])")
    ax.legend(frameon=False, fontsize=6, ncol=1)
fig.suptitle("Validation L1 per epoch; star = best-validation epoch (the epoch of the stored best checkpoint)", fontsize=8)
fig.tight_layout()
save(fig, "F6_validation_curves")

# ---- assertions: history.csv argmin == results/epoch_table.csv (14 runs)
n_ok = 0
for g, lab, p in runs:
    h = pd.read_csv(ROOT / p)
    ib = int(h.val_L1.idxmin()); be, bv = int(h.epoch[ib]), float(h.val_L1[ib])
    best = ep[ep.item.str.contains("best", case=False)]
    if g.startswith("NextBrain"):
        m = best[(best.dataset == "NextBrain") & best.unit.str.startswith(lab + " (")]
    elif g.startswith("ds003590"):
        m = best[(best.dataset == "ds003590") & (best.run == lab)]
    else:
        m = best[(best.dataset == "Ahead") & (best.run == f"fold {g.split()[2]} {lab}")]
    assert len(m) == 1, (g, lab, len(m))
    assert int(m.epoch.iloc[0]) == be, (g, lab, "epoch", be, int(m.epoch.iloc[0]))
    assert abs(float(m.val_L1_at_best.iloc[0]) - bv) < 5e-7, (g, lab, "val_L1", bv, m.val_L1_at_best.iloc[0])  # table stores 6 decimals
    n_ok += 1
assert n_ok == 14, n_ok
print("  ASSERT OK: history.csv argmin epoch/val_L1 == epoch_table.csv for", n_ok, "runs (val_L1 tol 5e-7: table has 6 decimals)")

# ---- assertions: diagnostics L1_uncalibrated_recomputed == eval_table final Pix2Pix rows (Ahead)
DIAG_TOL = 1e-9
n_d = 0
for f in "AB":
    for s_ in ("20261115", "20261116", "20261117"):
        row = ev[is_ah & (ev.fold == f) & (ev.method == "Pix2Pix") & (ev.checkpoint_kind == "final") & (ev.seed == s_)]
        assert len(row) == 1
        dv = diag[f]["arms"][f"seed{s_}_final"]["L1_uncalibrated_recomputed"]
        gap = abs(dv - float(row.L1.iloc[0]))
        print(f"  diag fold {f} seed {s_}: json {dv:.12f} vs eval_table {row.L1.iloc[0]:.6f} |diff| = {gap:.2e}")
        DIAG_GAPS.append(gap)
        n_d += 1
assert n_d == 6
# eval_table.csv stores L1 rounded to 6 decimals, so 1e-9 cannot hold; the strict check is rounding-level (half a unit in the 6th decimal)
assert max(DIAG_GAPS) < 5e-7, max(DIAG_GAPS)
print(f"  ASSERT OK: diagnostics L1_uncalibrated_recomputed == eval_table final rows within rounding (max |diff| {max(DIAG_GAPS):.2e} < 5e-7; 1e-9 NOT attainable, table has 6 decimals)")
d5, dpool = pf[(5, "whole")]["mean_diff"], pool_w["mean_of_donor_means"]
print(f"  fold-5 share of pooled difference: ({d5:+.6f}/5)/{dpool:+.6f} = {(d5/5)/dpool:.4f}")
# ------------------------------------------------------------------ outputs
pd.DataFrame(DATA).to_csv(OUT / "figure_data.csv", index=False, float_format="%.6f")

CAP = """# Figure caption stubs

All figures: retrospective multi-dataset evaluation, 2D pipeline. No significance claim is made anywhere; intervals are
descriptive. "post hoc" marks anything decided or computed after seeing test results. No NextBrain image (or any image)
appears in any figure; they plot stored scores only. Every plotted number is in `figure_data.csv`.

## F2 (F2_nextbrain_per_fold)
NextBrain (MRI to H&E), five held-out donors (leave-one-donor-out folds 1-5). Checkpoint: Pix2Pix best-validation
checkpoint, seed 1234, whole test population (solid bars). (A) Test L1 for Pix2Pix and the gray-level lookup per fold and
pooled (mean of the five donor means). Hatched overlays (folds 4 and 5): the protocol basis, i.e. the same quantity
excluding the flagged block. Open diamond: Pix2Pix final-epoch-100 checkpoint, whole population; it exists in the stored
table for fold 5 only (folds 1-4 and the pooled value: NOT AVAILABLE, nothing computed). (B) Paired L1 difference,
Pix2Pix minus lookup, best-validation checkpoint, with the stored 95% block-bootstrap interval per fold and the two-stage
(cluster = donor) interval for the pooled row; open squares are folds 4 and 5 excluding the flagged block. Folds 1-4 and
the pooled row are exploratory / post hoc; K = 5 donors. Fold 5 contributes 0.864 of the pooled mean difference
((-0.054307/5)/-0.012569). No significance claim.

## F3 (F3_nextbrain_block_paired_diff)
NextBrain, folds 3 (P58-16) and 5 (EX9-19), best-validation checkpoint, seed 1234. Block-mean paired L1 difference
(Pix2Pix minus lookup), blocks sorted within each fold. Equal weight per block; blocks have 9-42 slices. Vermilion marks
the flagged block (fold 5: EX9-19/48); fold 3 has no flagged block. Block-level view is descriptive and post hoc; no
significance claim.

## F4 (F4_ds003590_checkpoints)
ds003590 (T2w to Nissl RGB), a single subject, pooled 92 test slices from two held-out blocks (within-subject, not
generalisable). Pix2Pix test L1 per seed at the best-validation and final (epoch 100) checkpoints, and at the
extension epochs 200, 500 and 1000 (seed 20261111 only; exploratory, post hoc). Dashed/dotted lines: gray-level
lookup and mean image. No significance claim.

## F5 (F5_ahead_final_calibration)
Ahead (R2* to thionin, one channel), folds A (train 122017, test 152017) and B (train 152017, test 122017), final
checkpoint (epoch 100), three seeds. Filled circles: L1 as scored; hollow triangles: L1 after a per-fold affine
calibration fitted on the test slices (oracle; post hoc diagnostic only, not a reportable result). Lines: lookup (orange)
and mean image (grey), as scored (heavy) and with the same calibration (light). The two panels use independent y-axes
(fold A and fold B ranges differ); compare within a panel only. No significance claim.

## F6 (F6_validation_curves)
Validation L1 versus epoch for every training run: NextBrain folds 1-5 (seed 1234), ds003590 seeds, Ahead folds A and B
seeds. Star: best-validation epoch (argmin of validation L1; asserted equal to results/epoch_table.csv for all 14 runs).
Validation populations differ between datasets; y-axes are not comparable across panels. No significance claim.
"""
(OUT / "CAPTIONS.md").write_text(CAP)
print("wrote figure_data.csv rows:", len(DATA))
