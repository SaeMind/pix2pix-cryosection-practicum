#!/usr/bin/env python3
"""Assert every number quoted in the Results paragraphs of methods_results_findings1_2.md against
paper/figures/figure_data.csv. Read-only; no new analysis (only the recomputations the text itself states:
fold-5 share and the other-four mean, both from CSV values).
Each number is rounded half-up to the decimals it is quoted at. Prints PASS / FAIL / NOT FOUND with the CSV
value beside the quoted value. Exit code 1 if any FAIL or NOT FOUND.
Run from anywhere:  python3 paper/draft/numbers_check.py
"""
import sys
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

import pandas as pd

CSV = Path(__file__).resolve().parents[1] / "figures" / "figure_data.csv"
df = pd.read_csv(CSV)
results = []


def rnd(v, dec):
    q = Decimal(1).scaleb(-dec)
    return Decimal(repr(float(v))).quantize(q, rounding=ROUND_HALF_UP)


def get(figure, panel, series, x, col="y"):
    m = df[(df.figure == figure) & (df.panel == panel) & (df.series == series) & (df.x.astype(str).str.startswith(x))]
    if len(m) != 1 or pd.isna(m[col].iloc[0]):
        return None
    return float(m[col].iloc[0])


def check(name, csv_val, quoted, dec):
    if csv_val is None:
        print(f"NOT FOUND  {name:58s} quoted {quoted}")
        results.append("NOT FOUND")
        return
    r = rnd(csv_val, dec)
    ok = r == Decimal(quoted)
    print(f"{'PASS' if ok else 'FAIL':9s}  {name:58s} quoted {quoted:>8s}  csv {csv_val:+.6f} -> {r}")
    results.append("PASS" if ok else "FAIL")


def check_bool(name, ok, detail):
    print(f"{'PASS' if ok else 'FAIL':9s}  {name:58s} {detail}")
    results.append("PASS" if ok else "FAIL")


A, B, F3 = "A_L1", "B_paired_diff", None
f = {k: f"fold {k}" for k in range(1, 6)}

# ---- pooled
pp, pl = get("F2", A, "Pix2Pix", "pooled"), get("F2", A, "Lookup", "pooled")
pd_, plo, phi = (get("F2", B, "pooled_whole", "pooled K=5", c) for c in ("y", "ci_lo", "ci_hi"))
check("pooled Pix2Pix L1", pp, "0.1449", 4)
check("pooled lookup L1", pl, "0.1575", 4)
check("pooled paired difference", pd_, "-0.0126", 4)
check("pooled CI lower", plo, "-0.0350", 4)
check("pooled CI upper", phi, "0.0049", 4)

# ---- per-fold whole differences
d = {k: get("F2", B, "whole", f[k]) for k in range(1, 6)}
for k, q in zip((1, 2, 3, 4), ("-0.0008", "-0.0112", "0.0144", "-0.0109")):
    check(f"fold {k} whole paired difference", d[k], q, 4)
check("fold 5 whole paired difference", d[5], "-0.0543", 4)

# ---- recomputed: fold 5 share, other-four mean
if None not in d.values() and pd_ is not None:
    check("fold 5 share (fold5_diff/5)/pooled_diff", (d[5] / 5) / pd_, "0.864", 3)
    check("mean difference over folds 1-4", sum(d[k] for k in (1, 2, 3, 4)) / 4, "-0.0021", 4)
    # informational (not asserted): the text prints the formula with rounded inputs
    print(f"INFO       (-0.0543/5)/-0.0126 from the rounded inputs printed in the text = {(-0.0543/5)/-0.0126:.4f}; "
          f"unrounded CSV values give {(d[5]/5)/pd_:.4f}")
else:
    for n, q in (("fold 5 share", "0.864"), ("mean over folds 1-4", "-0.0021")):
        print(f"NOT FOUND  {n:58s} quoted {q}")
        results.append("NOT FOUND")

# ---- per-fold L1 and ranges (3 decimals)
lut = {k: get("F2", A, "Lookup", f[k]) for k in range(1, 6)}
p2p = {k: get("F2", A, "Pix2Pix", f[k]) for k in range(1, 6)}
check("fold 5 lookup L1", lut[5], "0.208", 3)
if None not in (lut[1], lut[2], lut[3], lut[4]):
    check("other-fold lookup L1 minimum (folds 1-4)", min(lut[k] for k in range(1, 5)), "0.124", 3)
    check("other-fold lookup L1 maximum (folds 1-4)", max(lut[k] for k in range(1, 5)), "0.170", 3)
check("fold 5 Pix2Pix L1 (best-val)", p2p[5], "0.154", 3)
if None not in (p2p[1], p2p[2], p2p[3], p2p[4]):
    check("other-fold Pix2Pix L1 minimum (folds 1-4)", min(p2p[k] for k in range(1, 5)), "0.124", 3)
    check("other-fold Pix2Pix L1 maximum (folds 1-4)", max(p2p[k] for k in range(1, 5)), "0.159", 3)

# ---- fold 4
check("fold 4 whole difference", d[4], "-0.0109", 4)
check("fold 4 whole CI lower", get("F2", B, "whole", f[4], "ci_lo"), "-0.0208", 4)
check("fold 4 whole CI upper", get("F2", B, "whole", f[4], "ci_hi"), "-0.0015", 4)
check("fold 4 protocol-basis difference", get("F2", B, "excl_flagged", f[4]), "-0.0073", 4)
check("fold 4 protocol-basis CI lower", get("F2", B, "excl_flagged", f[4], "ci_lo"), "-0.0143", 4)
check("fold 4 protocol-basis CI upper", get("F2", B, "excl_flagged", f[4], "ci_hi"), "0.0005", 4)
check("fold 4 protocol-basis Pix2Pix L1", get("F2", A, "Pix2Pix excl_flagged", f[4]), "0.1487", 4)
check("fold 4 protocol-basis lookup L1", get("F2", A, "Lookup excl_flagged", f[4]), "0.1560", 4)

# ---- fold 5 excluding flagged, final vs best
check("fold 5 excl-flagged difference", get("F2", B, "excl_flagged", f[5]), "-0.0576", 4)
check("fold 5 excl-flagged CI lower", get("F2", B, "excl_flagged", f[5], "ci_lo"), "-0.0627", 4)
check("fold 5 excl-flagged CI upper", get("F2", B, "excl_flagged", f[5], "ci_hi"), "-0.0524", 4)
check("fold 5 excl-flagged Pix2Pix L1", get("F2", A, "Pix2Pix excl_flagged", f[5]), "0.1431", 4)
check("fold 5 excl-flagged lookup L1", get("F2", A, "Lookup excl_flagged", f[5]), "0.2007", 4)
check("fold 5 final-epoch Pix2Pix L1", get("F2", A, "Pix2Pix final ep100", f[5]), "0.1673", 4)
check("fold 5 best-validation Pix2Pix L1", p2p[5], "0.1541", 4)

# ---- block counts from F3 rows: blocks where Pix2Pix L1 is LOWER than lookup (block-mean diff < 0)
blk = df[(df.figure == "F3") & (df.series == "block_mean_diff")]
for k, lower_q, n_q in ((3, 14, 40), (5, 47, 48)):
    b = blk[blk.panel.str.startswith(f"fold {k} ")]
    if b.empty:
        print(f"NOT FOUND  F3 rows for fold {k}")
        results.append("NOT FOUND")
        continue
    lower = int((b.y < 0).sum())
    check_bool(f"fold {k}: blocks with Pix2Pix lower / total", lower == lower_q and len(b) == n_q,
               f"quoted {lower_q}/{n_q}  csv {lower}/{len(b)}")
b5 = blk[blk.panel.str.startswith("fold 5 ")]
if not b5.empty:
    higher = b5[b5.y > 0].x.tolist()
    check_bool("fold 5: the only block with Pix2Pix higher is EX9-19/48", higher == ["EX9-19/48"],
               f"quoted ['EX9-19/48']  csv {higher}")

# ---- "86%" in finding 1 must equal round(100 * 0.864), and appear in the draft
draft = (Path(__file__).resolve().parent / "methods_results_findings1_2.md").read_text()
share_csv = (d[5] / 5) / pd_ if (None not in d.values() and pd_ is not None) else None
check_bool('"86%" in finding 1 == round(100 * 0.864)', round(100 * 0.864) == 86 and "86%" in draft,
           f'round(100*0.864) = {round(100 * 0.864)}; "86%" in draft: {"86%" in draft}')
if share_csv is not None:
    check_bool('"86%" == round(100 * CSV share)', round(100 * share_csv) == 86, f"round(100*{share_csv:.6f}) = {round(100 * share_csv)}")

n = {s: results.count(s) for s in ("PASS", "FAIL", "NOT FOUND")}
print(f"\nSUMMARY: {n['PASS']} PASS, {n['FAIL']} FAIL, {n['NOT FOUND']} NOT FOUND")
sys.exit(1 if n["FAIL"] or n["NOT FOUND"] else 0)
