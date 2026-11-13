"""Dataset #3 results table from outputs/dataset3/test_scores/SUMMARY.json (stored first-pass values only; nothing is re-scored) and validation curves from the six runs' history.csv.
Writes outputs/dataset3/results_table_dataset3.{csv,md} and outputs/dataset3/val_curves_dataset3.png. Descriptive only; no interval, no seed selection.
usage: pix2pix_env/bin/python -I scripts/dataset3_results_table.py"""
import csv, json
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]; S = json.load(open(ROOT / "outputs/dataset3/test_scores/SUMMARY.json")); SEEDS = (20261115, 20261116, 20261117)
rows = []
for f in "AB":
    d = S[f]; tr, te = d["shift"]["train_donor"], d["shift"]["test_donor"]
    for n, v in d["baselines"].items(): rows.append([f, tr, te, d["n"], n, "", "", v["L1"], v["SSIM"], v["PSNR"], v["L1_full"], ""])
    for s in SEEDS:
        for c in ("final", "best"): v = d["runs"][f"{s}_{c}"]; rows.append([f, tr, te, d["n"], "Pix2Pix", s, c + (" (primary)" if c == "final" else " (secondary)"), v["L1"], v["SSIM"], v["PSNR"], v["L1_full"], v["n_below_lookup"]])
H = ["fold", "train_donor", "test_donor", "n_test_slices", "arm", "seed", "checkpoint", "L1", "SSIM", "PSNR_dB", "L1_full", "n_below_lookup"]
with open(ROOT / "outputs/dataset3/results_table_dataset3.csv", "w", newline="") as fh:
    w = csv.writer(fh); w.writerow(H); [w.writerow([f"{x:.6f}" if isinstance(x, float) else x for x in r]) for r in rows]
L = ["# Dataset #3 results (R2* to thionin), test donors scored once; descriptive only", "", "Retrospective multi-dataset evaluation; two donors, leave-one-donor-out, 3 seeds per fold; no interval, no seed selection, no significance claim, no clinical validation. Source: `outputs/dataset3/test_scores/SUMMARY.json`. Mask = thionin > 0 (256 x 256 grid). Lookup = non-ML gray-level pixel-value matching from the training donor. Registration, sectioning axis and R2* units are UNVERIFIED.", "",
     "| fold | train -> test | n | arm | seed | checkpoint | L1 | SSIM | PSNR (dB) | L1_full | n below lookup |", "|---|---|---|---|---|---|---|---|---|---|---|"]
for r in rows: L.append(f"| {r[0]} | {r[1]} -> {r[2]} | {r[3]} | {r[4]} | {r[5] or '-'} | {r[6] or '-'} | {r[7]:.4f} | {r[8]:.4f} | {r[9]:.2f} | {r[10]:.4f} | {(str(r[11]) + ' / ' + str(r[3])) if r[11] != '' else '-'} |")
(ROOT / "outputs/dataset3/results_table_dataset3.md").write_text("\n".join(L) + "\n")
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
base = {"A": json.load(open(ROOT / "qc/dataset3_val_baselines_foldA.json"))["summary"]["gray_level_LUT"]["L1"]["mean"], "B": json.load(open(ROOT / "qc/dataset3_val_baselines_foldB.json"))["summary"]["gray_level_LUT"]["L1"]["mean"]}
fig, ax = plt.subplots(1, 2, figsize=(11, 4), sharey=False)
for a, f in zip(ax, "AB"):
    for s in SEEDS:
        h = list(csv.DictReader(open(ROOT / f"runs/dataset3_fold{f}_seed{s}/history.csv"))); a.plot([int(x["epoch"]) for x in h], [float(x["val_L1"]) for x in h], lw=1, label=f"seed {s}")
    a.axhline(base[f], ls="--", c="k", lw=0.8, label="validation lookup"); a.set_title(f"Fold {f}: validation L1 (training donor, validation block)", fontsize=9); a.set_xlabel("epoch"); a.set_ylabel("masked L1"); a.legend(fontsize=7)
fig.text(0.5, 0.005, "Validation curves of the six protocol runs; descriptive; no checkpoint selected from them.", ha="center", fontsize=8); fig.tight_layout(rect=(0, 0.03, 1, 1)); fig.savefig(ROOT / "outputs/dataset3/val_curves_dataset3.png", dpi=130)
print("\n".join(L))
