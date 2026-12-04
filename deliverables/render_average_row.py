"""Render the protocol-basis table of outputs/closeout/average_row_protocol_basis.md (stored values only, no recomputation) to deliverables/presentation_images/average_row.png.
usage: pix2pix_env/bin/python -I deliverables/render_average_row.py"""
import re
from pathlib import Path
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
ROOT = Path(__file__).resolve().parents[1]; txt = (ROOT / "outputs/closeout/average_row_protocol_basis.md").read_text()
sec = txt.split("## 1. Protocol basis")[1].split("## 2.")[0]; rows = [l for l in sec.splitlines() if l.startswith("| ") and not l.startswith("|---") and not l.startswith("| fold")]
assert len(rows) == 6, len(rows); POP = {"whole": "whole", "excl": "excluding flagged", "-": "protocol basis"}; body = []
for l in rows:
    c = [x.strip().strip("*").strip() for x in l.strip("|").split("|")]; fold, pop = c[0], c[2]; trip = [t.split(" / ") for t in c[5:8]]; assert all(len(t) == 3 for t in trip), c
    body.append(([f"Fold {fold}" if fold.isdigit() else "5-donor mean", POP.get(pop, "-")] + [v for t in trip for v in t], not fold.isdigit()))
hdr1 = ["", "", "Pix2Pix", "", "", "Lookup", "", "", "Mean image", "", ""]; hdr2 = ["", "population"] + ["L1", "SSIM", "PSNR"] * 3; hdr2[0] = "fold"
fig, ax = plt.subplots(figsize=(13.5, 4.8), dpi=170); fig.patch.set_facecolor("#FAF7F0"); ax.set_facecolor("#FAF7F0"); ax.axis("off")
widths = [0.15, 0.16] + [0.068] * 9; gaps = [0, 0, 0, 0, 0, 0.02, 0, 0, 0.02, 0, 0]; xs = []; acc = 0.0
for w, g in zip(widths, gaps): acc += g; xs.append(acc); acc += w
ys = [0.86 - 0.115 * i for i in range(2 + len(body))]
for j, h in enumerate(hdr1):
    if h: ax.text(xs[j] + 0.105, 0.95, h, ha="center", va="center", fontsize=12, fontweight="bold", color="#1b2a41", transform=ax.transAxes)
for j, h in enumerate(hdr2): ax.text(xs[j] + 0.01, ys[0], h, ha="left", va="center", fontsize=10.5, fontweight="bold", color="#1b2a41", transform=ax.transAxes)
for i, (cells, is_mean) in enumerate(body, start=1):
    if is_mean: ax.add_patch(plt.Rectangle((0, ys[i] - 0.055), 1, 0.11, color="#E8E2D3", transform=ax.transAxes, zorder=0))
    for j, v in enumerate(cells): ax.text(xs[j] + 0.01, ys[i], v, ha="left", va="center", fontsize=11, fontweight="bold" if is_mean else "normal", color="#1b2a41", transform=ax.transAxes)
ax.plot([0, 1], [ys[0] - 0.05] * 2, color="#1b2a41", lw=1, transform=ax.transAxes)
fig.text(0.5, 0.04, "L1 (lower is better), SSIM, PSNR in dB; mean over test slices per donor; last row = unweighted mean of the 5 donors.\nPix2Pix = best-validation checkpoint; Lookup = non-ML gray-level pixel-value matching from the training set. One seed per fold; descriptive only.",
         ha="center", fontsize=8.5, color="#3a3a3a"); (ROOT / "deliverables/presentation_images").mkdir(parents=True, exist_ok=True); fig.savefig(ROOT / "deliverables/presentation_images/average_row.png", facecolor=fig.get_facecolor()); print("written")
