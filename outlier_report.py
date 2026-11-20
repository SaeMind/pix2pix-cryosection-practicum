#!/usr/bin/env python3
"""Builds outlier_report.md. POST HOC. No inference, no training: reads only stored per-slice scores and tables.
Run from the repo root after eval_all.py:  pix2pix_env/bin/python -I outlier_report.py
Sources: results/eval_table.csv, results/epoch_table.csv, paired_diff_tables/long_all.csv, outputs/nextbrain_fold{3,5}_he/*, outputs/closeout/diagnostics/*.csv,
outputs/dataset3/diagnostics/diagnostics_fold{A,B}.json, outputs/nextbrain_analysis_addendum2.md."""
import csv, json
from collections import OrderedDict, defaultdict
from pathlib import Path
import numpy as np
from decimal import Decimal, ROUND_HALF_UP, getcontext

getcontext().rounding = ROUND_HALF_UP  # printed decimals round half up
H = lambda x: Decimal(repr(float(x)))

R = Path(__file__).resolve().parent
E = list(csv.DictReader(open(R / "results/eval_table.csv")))
PX, LK, MI = "Pix2Pix", "Lookup (gray-level LUT)", "Mean image"
f4 = lambda x: f"{H(float(x)):.4f}"
NBPOP = {"1": "whole", "2": "whole", "3": "whole", "4": "excl_flagged", "5": "whole"}


def loo_z(vals):
    v = np.asarray(vals, float); out = []
    for i in range(len(v)):
        o = np.delete(v, i); s = o.std(ddof=1)
        out.append((v[i] - o.mean()) / s if s > 0 else np.nan)
    return out


def first(ds, fold, pop, method, kind=None, seed=None):
    for r in E:
        if r["dataset"].startswith(ds) and r["fold"] == fold and r["population"] == pop and r["method"] == method and (kind is None or r["checkpoint_kind"] == kind) and (seed is None or r["seed"] == seed): return r
    raise KeyError((ds, fold, pop, method, kind, seed))


flags = defaultdict(list)  # key -> list of rule ids
note = {}
# ---- R2: leave-one-out z across the 5 NextBrain folds (protocol population, best checkpoint)
z2 = {}
for m in (PX, LK, MI):
    rows = [first("NextBrain", k, NBPOP[k], m, "best" if m == PX else None) for k in "12345"]
    z = loo_z([float(r["L1"]) for r in rows])
    for k, r, zz in zip("12345", rows, z):
        z2[(m, k)] = zz
        if abs(zz) > 2: flags[("NextBrain", k, NBPOP[k], m, "best" if m == PX else "n/a", "1234" if m == PX else "")].append("R2"); note[("R2", m, k)] = zz
# ---- R1 / R4 / R3 / R5 on Pix2Pix rows
def unit_lookup(r):
    return first(r["dataset"].split(" ")[0], r["fold"], r["population"], LK)
px_rows = [r for r in E if r["method"] == PX and r["fold"] in ("1", "2", "3", "4", "5", "A", "B", "-") and ("extension" not in r["checkpoint_kind"]) and (not r["dataset"].startswith("ds0") or r["population"] == "pooled (both test blocks)") and r["population"] in ("whole", "excl_flagged", "pooled (both test blocks)")]
for r in px_rows:
    key = (r["dataset"].split(" ")[0], r["fold"], r["population"], r["method"], r["checkpoint_kind"], r["seed"])
    lk = unit_lookup(r)
    if float(r["L1"]) > float(lk["L1"]): flags[key].append("R1")
    if int(r["n_slices_pix2pix_L1_below_lookup"]) * 2 < int(r["n_slices"]): flags[key].append("R4")
# R3: seed spread of final-epoch Pix2Pix L1 within a dataset/fold
r3 = {}
for ds, fold, pop in [("ds003590", "-", "pooled (both test blocks)"), ("Ahead", "A", "whole"), ("Ahead", "B", "whole")]:
    v = [float(r["L1"]) for r in px_rows if r["dataset"].startswith(ds) and r["fold"] == fold and r["population"] == pop and r["checkpoint_kind"] == "final"]
    spread = (max(v) - min(v)) / np.mean(v); r3[(ds, fold)] = (min(v), max(v), spread)
    if spread > 0.10:
        for r in px_rows:
            if r["dataset"].startswith(ds) and r["fold"] == fold and r["population"] == pop and r["checkpoint_kind"] == "final": flags[(ds, fold, pop, PX, "final", r["seed"])].append("R3")
# R5: |best - final| test L1 > 0.01 within a run
r5 = []
for r in px_rows:
    if r["checkpoint_kind"] != "best": continue
    pair = [x for x in px_rows if x["dataset"] == r["dataset"] and x["fold"] == r["fold"] and x["seed"] == r["seed"] and x["checkpoint_kind"] == "final" and x["population"] == r["population"]]
    if r["dataset"].startswith("NextBrain"): continue
    if pair and abs(float(r["L1"]) - float(pair[0]["L1"])) > 0.01:
        r5.append((r, pair[0])); flags[(r["dataset"].split(" ")[0], r["fold"], r["population"], PX, "best", r["seed"])].append("R5"); flags[(r["dataset"].split(" ")[0], r["fold"], r["population"], PX, "final", r["seed"])].append("R5")
s5b, s5f = first("NextBrain", "5", "whole", PX, "best"), first("NextBrain", "5", "whole", PX, "final")
if abs(float(s5b["L1"]) - float(s5f["L1"])) > 0.01:
    r5.append((s5b, s5f)); flags[("NextBrain", "5", "whole", PX, "best", "1234")].append("R5"); flags[("NextBrain", "5", "whole", PX, "final", "1234")].append("R5")
# R7: two-unit dataset, lookup L1 of a unit > 1.5x the other unit's
lkA, lkB = float(first("Ahead", "A", "whole", LK)["L1"]), float(first("Ahead", "B", "whole", LK)["L1"]); ratio7 = lkA / lkB
if ratio7 > 1.5 or ratio7 < 1 / 1.5: flags[("Ahead", "A" if ratio7 > 1 else "B", "whole", LK, "n/a", "")].append("R7")

# ---- block level (all five folds, best checkpoint) from long_all.csv
blk = defaultdict(lambda: defaultdict(dict))  # fold -> block -> arm -> list
for r in csv.DictReader(open(R / "paired_diff_tables/long_all.csv")):
    if r["metric"] != "L1" or r["checkpoint"] != "best" or r["arm"] not in ("pix2pix", "gray_level_LUT"): continue
    blk[r["fold"]].setdefault(r["block"], {"pix2pix": [], "gray_level_LUT": [], "flag": r["flagged"] == "True"})[r["arm"]].append(float(r["value"]))
r6 = []
for k in "12345":
    names = list(blk[k]);
    for arm in ("pix2pix", "gray_level_LUT"):
        v = [np.mean(blk[k][b][arm]) for b in names]; z = loo_z(v)
        for b, vv, zz in zip(names, v, z):
            if zz > 2: r6.append((k, b, arm, vv, zz, blk[k][b]["flag"]))

# ---- per-block breakdown folds 3 and 5 (stored per-slice scores)
def per_block(k):
    if k == 3:
        Rr = json.load(open(R / "outputs/nextbrain_fold3_he/results.json")); B = json.load(open(R / "outputs/nextbrain_fold3_he/baseline_per_slice.json"))
        ids, p, l = Rr["per_slice_ids"], np.array(Rr["per_slice"]["L1"]), np.array(B["per_slice"]["gray_level_LUT"]["L1"])
    else:
        S = json.load(open(R / "outputs/nextbrain_fold5_he/score_best.json")); ids, p, l = S["per_slice_ids"], np.array(S["per_slice"]["pix2pix"]["L1"]), np.array(S["per_slice"]["gray_level_LUT"]["L1"])
    d = p - l; bl = np.array([i.rsplit("/", 1)[0] for i in ids]); N = len(d); rows = []
    for b in OrderedDict.fromkeys(bl):
        s = bl == b; rows.append(dict(block=b, n=int(s.sum()), P=p[s].mean(), L=l[s].mean(), d=d[s].mean(), contrib=d[s].sum() / N, worse=(d[s] > 0).mean()))
    order = sorted(rows, key=lambda r: -r["contrib"]); drop = {}
    for kk in (1, 3, 5, 10):
        s = ~np.isin(bl, [r["block"] for r in order[:kk]]); drop[kk] = d[s].mean()
    rk = lambda x: np.argsort(np.argsort(x)).astype(float)
    sp = lambda a, b: float(np.corrcoef(rk(a), rk(b))[0, 1])
    dd, PP, LL = [r["d"] for r in rows], [r["P"] for r in rows], [r["L"] for r in rows]
    return dict(rows=rows, N=N, dmean=d.mean(), drop=drop, npos=sum(r["d"] > 0 for r in rows), nb=len(rows), sp_d_L=sp(dd, LL), sp_d_P=sp(dd, PP), order=order)
PB = {3: per_block(3), 5: per_block(5)}

# ---- diagnostics for conclusions
def rdp(path): return {r["donor"]: r for r in csv.DictReader((R / path).read_text().split("\n", 1)[1].splitlines())}
W1, GAP = rdp("outputs/closeout/diagnostics/table2_W1_MRI_shift.csv"), rdp("outputs/closeout/diagnostics/table4_lookup_in_vs_cross.csv")
w1c, gc = "W1_vs_pooled_other4(gray levels,0-255)", "gap = cross_donor_L1 minus in_donor_L1"
DG = {f: json.load(open(R / f"outputs/dataset3/diagnostics/diagnostics_fold{f}.json"))["arms"] for f in "AB"}
EPR = list(csv.DictReader(open(R / "results/epoch_table.csv")))
ext = {int(r["epoch"]): float(r["test_L1_whole"]) for r in EPR if "extension" in r["run"]}
d2fin = [float(r["L1"]) for r in px_rows if r["dataset"].startswith("ds0") and r["checkpoint_kind"] == "final"]
d2lk = float(first("ds003590", "-", "pooled (both test blocks)", LK)["L1"])
nbbest = {k: int(r["epoch"]) for k in "12345" for r in [first("NextBrain", k, NBPOP[k], PX, "best")]}

md = []; A = md.append
A("# Outlier report (POST HOC)\n")
A("**Post hoc.** Everything here is exploratory and was written after all test scores existed. No inference, no retraining, no split or checkpoint change: only stored per-slice scores and the diagnostic tables already in the repo were read (`outlier_report.py`). Retrospective multi-dataset evaluation; descriptive only; no significance claims. \"Confidence\" below is my confidence in the stated conclusion given the stored evidence, not a statistical quantity.\n")
A("Reproducibility: this script reads files under the gitignored `outputs/` directory (force-added in part; `outputs/closeout/diagnostics/` is untracked), so the report reproduces locally only.\n")
A("I do not know which four outliers you flagged; section 1 lists everything that meets an explicit rule so you can match them. Rule hits are grouped into eight outlier units in section 3: O1-O4 are NextBrain (O1 sign flip, O2-O3 two-SD folds, O4 flagged blocks), O5-O8 are ds003590, Ahead and the checkpoint rule.\n")

A("## 1. Rules and flagged rows\n")
A("| rule | definition |\n|---|---|")
A("| R1 | A Pix2Pix row whose L1 is higher than the lookup L1 of the same unit (same dataset, fold and population). |")
A("| R2 | Leave-one-out two-SD rule over the 5 NextBrain folds (protocol population, best-validation checkpoint), per method: z = (L1 of the fold minus the mean of the other four) / SD of the other four (ddof 1); flagged if abs(z) > 2. With four reference values this is fragile. |")
A("| R3 | Seed spread: final-epoch Pix2Pix L1 over the 3 seeds of a dataset/fold, (max - min) / mean > 0.10. |")
A("| R4 | Pix2Pix L1 is below the lookup's on fewer than half of the slices of the unit. |")
A("| R5 | Checkpoint sensitivity: absolute difference between the best-validation and final-epoch test L1 of the same run > 0.01. |")
A("| R6 | Block level (NextBrain, all folds, best checkpoint): leave-one-out z > 2 of a block's mean L1 against the other blocks of the same fold, per arm. |")
A("| R7 | Two-unit dataset (Ahead): the lookup L1 of one fold is more than 1.5 times the other fold's. |\n")
A(f"R2 z-scores (L1 by fold 1-5). Pix2Pix: " + ", ".join(f"{H(z2[(PX,k)]):+.2f}" for k in "12345") + "; lookup: " + ", ".join(f"{H(z2[(LK,k)]):+.2f}" for k in "12345") + "; mean image: " + ", ".join(f"{H(z2[(MI,k)]):+.2f}" for k in "12345") + ".\n")
A("### 1a. Flagged rows of `results/eval_table.csv`\n")
A("| dataset | fold | population | method | checkpoint | seed | L1 | lookup L1 (same unit) | slices Pix2Pix < lookup | rules |\n|---|---|---|---|---|---|---|---|---|---|")
allrows = [r for r in E if r["fold"] in ("1", "2", "3", "4", "5", "A", "B", "-") and "extension" not in r["checkpoint_kind"]]
nflag = 0; seen_rows = set()
for r in allrows:
    key = (r["dataset"].split(" ")[0], r["fold"], r["population"], r["method"], "best" if (r["dataset"].startswith("NextBrain") and r["method"] == PX and r["checkpoint_kind"] == "best") else r["checkpoint_kind"].split(" ")[0] if r["method"] == PX else "n/a", r["seed"] if r["method"] == PX else "")
    if r["method"] == PX: key = (r["dataset"].split(" ")[0], r["fold"], r["population"], PX, r["checkpoint_kind"], r["seed"])
    elif r["dataset"].startswith("NextBrain"): key = (r["dataset"].split(" ")[0], r["fold"], r["population"], r["method"], "n/a" if r["method"] != PX else "best", "")
    else: key = (r["dataset"].split(" ")[0], r["fold"], r["population"], r["method"], "n/a", "")
    fl = sorted(set(flags.get(key, [])))
    if not fl or r["population"] not in ("whole", "excl_flagged", "pooled (both test blocks)") or key in seen_rows: continue
    seen_rows.add(key)
    nflag += 1; lk = unit_lookup(r) if r["method"] == PX else None
    A(f"| {r['dataset'].split(' (')[0]} | {r['fold']} | {r['population']} | {r['method']} | {r['checkpoint_kind'].split(' (')[0]} | {r['seed'] or '-'} | {f4(r['L1'])} | {f4(lk['L1']) if lk else '-'} | {r['n_slices_pix2pix_L1_below_lookup'] or '-'} / {r['n_slices']} | {', '.join(fl)} |")
d2b = [(r, first('ds003590', '-', r['population'], LK)) for r in E if r['dataset'].startswith('ds0') and r['method'] == PX and r['population'].startswith('axis-2') and 'extension' not in r['checkpoint_kind']]
d2b_n = sum(float(a['L1']) > float(b['L1']) for a, b in d2b)
A(f"\n{nflag} rows are flagged. Not flagged by any rule: all other rows of `results/eval_table.csv` (including the aggregate rows, which were not tested, and the {len(d2b)} ds003590 block-level Pix2Pix rows, of which {d2b_n} have L1 above the lookup's in the same block, so R1 also holds at block level there; these rows are not listed individually).\n")
A("### 1b. R3 and R5 detail\n")
for (ds, fold), (lo, hi, sp) in r3.items(): A(f"- R3 {ds}{' fold ' + fold if fold != '-' else ''}: final-epoch L1 {f4(lo)} to {f4(hi)}, spread {H(sp*100):.1f}% of the mean.")
for a, b in r5: A(f"- R5 {a['dataset'].split(' (')[0]}{' fold ' + a['fold'] if a['fold'] != '-' else ''} seed {a['seed']}: best (epoch {a['epoch']}) L1 {f4(a['L1'])} vs final (epoch {b['epoch']}) L1 {f4(b['L1'])}.")
A("")
A("### 1c. R6 flagged blocks (NextBrain, best checkpoint)\n")
A("| fold | block | arm | block mean L1 | z | flagged record block |\n|---|---|---|---|---|---|")
for k, b, arm, vv, zz, fg in r6: A(f"| {k} | {b} | {arm} | {H(vv):.4f} | {H(zz):+.1f} | {'yes' if fg else 'no'} |")
A("")

A("## 2. Per-block breakdown, NextBrain folds 3 and 5\n")
A("Pix2Pix = best-validation checkpoint; lookup = gray-level LUT; d = Pix2Pix minus lookup (L1), per block mean of slice differences; contribution = block sum of d / fold slice count (blocks sum to the fold mean d). Positive d = Pix2Pix worse. Block order along the specimen is UNVERIFIED (block numbers are labels). Source: `outputs/nextbrain_fold3_he/{results.json,baseline_per_slice.json}`, `outputs/nextbrain_fold5_he/score_best.json`.\n")
for k, name in ((3, "P58-16"), (5, "EX9-19")):
    P = PB[k]
    A(f"### Fold {k} ({name}): {P['N']} slices, {P['nb']} blocks, mean d {H(P['dmean']):+.4f}\n")
    A(f"- Blocks with d > 0: {P['npos']} of {P['nb']}. Fold mean d after removing the top 1 / 3 / 5 / 10 blocks by contribution to the positive side: {H(P['drop'][1]):+.4f} / {H(P['drop'][3]):+.4f} / {H(P['drop'][5]):+.4f} / {H(P['drop'][10]):+.4f}.")
    A(f"- Spearman correlation across blocks of d with the block's lookup L1: {H(P['sp_d_L']):+.2f}; with the block's Pix2Pix L1: {H(P['sp_d_P']):+.2f}.\n")
    rows = sorted(P["rows"], key=lambda r: -r["contrib"]) if k == 3 else sorted(P["rows"], key=lambda r: r["contrib"])
    show = rows[:8] + [r for r in rows[8:] if r["d"] * P["dmean"] < 0 and k == 5] + (rows[-3:] if k == 3 else [])
    seen = set(); A("| block | n | Pix2Pix L1 | lookup L1 | d | contribution | slices Pix2Pix worse |\n|---|---|---|---|---|---|---|")
    for r in show:
        if r["block"] in seen: continue
        seen.add(r["block"]); A(f"| {r['block']} | {r['n']} | {H(r['P']):.3f} | {H(r['L']):.3f} | {H(r['d']):+.3f} | {H(r['contrib']):+.4f} | {H(r['worse']*100):.0f}% |")
    A(f"\n(Largest {'positive' if k == 3 else 'negative'} contributors first{'; the 3 most negative blocks last' if k == 3 else '; every block with the opposite sign to the fold mean is listed'}. All blocks: appendix.)\n")

# conclusions
f3, f5 = PB[3], PB[5]
b48 = [r for r in f5["rows"] if r["block"] == "EX9-19/48"][0]
A("## 3. Conclusions per outlier\n")
A("Confidence: high = several stored files agree and I see no competing reading; medium = consistent evidence but a competing reading remains; unresolved = the stored evidence cannot separate causes. All are post hoc.\n")
A("| id | unit (rules) | conclusion | confidence | evidence file |\n|---|---|---|---|---|")
A(f"| O1 | NextBrain fold 3, P58-16 (R1, R4) | Pix2Pix L1 above the lookup (+{H(PB[3]['dmean']):.4f}) because the lookup is unusually good on this donor (lookup L1 {f4(first('NextBrain','3','whole',LK)['L1'])}, the lowest of the five folds), not because Pix2Pix is unusually bad (Pix2Pix z {H(z2[(PX,'3')]):+.2f}). The excess is broad, not block-driven: {f3['npos']} of {f3['nb']} blocks are positive and removing the 10 largest positive blocks still leaves {H(f3['drop'][10]):+.4f}. Cross-donor lookup L1 is close to the in-donor lookup L1 (gap {H(float(GAP['P58-16'][gc])):+.4f}), i.e. a global LUT transfers well to this donor. Caveat: across blocks, d tracks the block's Pix2Pix L1 more than the lookup's (Spearman {H(f3['sp_d_P']):+.2f} vs {H(f3['sp_d_L']):+.2f}), so within the fold the block-to-block variation is not lookup-driven. | high for \"broad, not a few blocks\"; medium for \"lookup-driven\" | section 2; `results/eval_table.csv`; `outputs/closeout/diagnostics/table4_lookup_in_vs_cross.csv` |")
A(f"| O2 | NextBrain fold 5 lookup (R2, z {H(z2[(LK,'5')]):+.2f}) | The lookup, not Pix2Pix, is the outlier: lookup L1 {f4(first('NextBrain','5','whole',LK)['L1'])} vs Pix2Pix {f4(first('NextBrain','5','whole',PX,'best')['L1'])} (z {H(z2[(PX,'5')]):+.2f}). The donor has the largest MRI gray-level shift against the other four (W1 {H(float(W1['EX9-19'][w1c])):.1f}; others {H(min(float(W1[d][w1c]) for d in W1 if d!='EX9-19')):.1f}-{H(max(float(W1[d][w1c]) for d in W1 if d!='EX9-19')):.1f}) and the largest cross-donor minus in-donor lookup gap ({H(float(GAP['EX9-19'][gc])):+.4f}); an in-donor LUT gives {H(float(GAP['EX9-19']['in_donor_L1(avg of 2 swapped halves)'])):.4f}, comparable to the in-donor values of the other four donors ({H(min(float(GAP[d]['in_donor_L1(avg of 2 swapped halves)']) for d in GAP if d!='EX9-19')):.4f}-{H(max(float(GAP[d]['in_donor_L1(avg of 2 swapped halves)']) for d in GAP if d!='EX9-19')):.4f}; the in-donor variant fits the LUT on alternate blocks (sorted block IDs, i % 2) of the donor's own test slices and scores it on the other blocks, then swaps and averages, so it is optimistic). So a global gray-level LUT is miscalibrated for this donor's MRI intensities. The flagged block is not the cause (excluding it moves lookup L1 from {f4(first('NextBrain','5','whole',LK)['L1'])} to {f4(first('NextBrain','5','excl_flagged',LK)['L1'])}). {f5['nb']-f5['npos']} of {f5['nb']} blocks favour Pix2Pix. | high | `outputs/closeout/diagnostics/table2_W1_MRI_shift.csv`, `table4_lookup_in_vs_cross.csv`; `results/eval_table.csv`; `outputs/nextbrain_fold5_he/score_best.json` |")
A(f"| O3 | NextBrain fold 2 Pix2Pix (R2, z {H(z2[(PX,'2')]):+.2f}) | Pix2Pix L1 {f4(first('NextBrain','2','whole',PX,'best')['L1'])} is the lowest of the five folds, while the lookup (z {H(z2[(LK,'2')]):+.2f}) is not. The in-donor lookup is also low ({H(float(GAP['P41-16']['in_donor_L1(avg of 2 swapped halves)'])):.4f}; gap {H(float(GAP['P41-16'][gc])):+.4f}), which points to an easier donor, but I cannot separate donor ease from the epoch-{nbbest['2']} checkpoint. With four reference folds the z is fragile. | unresolved (medium that it is donor-related) | `results/eval_table.csv`; `outputs/closeout/diagnostics/table4_lookup_in_vs_cross.csv`; `results/epoch_table.csv` |")
A(f"| O4 | NextBrain flagged blocks, e.g. fold 5 block EX9-19/48 (R6) | Block 48 is the only fold 5 block where Pix2Pix is worse than the lookup (d {H(b48['d']):+.3f}), and both arms fail on it (Pix2Pix {H(b48['P']):.3f}, lookup {H(b48['L']):.3f}, vs fold block means of about 0.1-0.2). It is one of the two blocks flagged from image sizes and visual QC (mismatched MRI/H&E canvases; a 1.60x stretch under the resize rule), not from scores; fold 4 block 28 behaves the same way in 1c. Both arms failing on the same block fits an input-pairing problem. Exact mechanism (misalignment or not) is UNVERIFIED. Other R6 hits (blocks of unflagged records) are in 1c and are not explained here. | medium that it is a pairing artefact; unresolved on mechanism | section 1c, section 2; `outputs/nextbrain_analysis_addendum2.md` |")
fb = r3[("Ahead", "B")]
A(f"| O5 | ds003590, all checkpoints (R1, R4) | The lookup beats every Pix2Pix checkpoint on L1 (lookup {f4(d2lk)}; Pix2Pix final {f4(min(d2fin))}-{f4(max(d2fin))}) and on all 92 slices for the final checkpoints. More epochs did not change it: test L1 at epochs 200 / 500 / 1000 is {f4(ext[200])} / {f4(ext[500])} / {f4(ext[1000])} (one seed). So the gap is not an epoch-count effect within the tested range. Why the lookup is so strong here (single donor, lookup fit on neighbouring blocks of the same donor, near-monotone T2w-Nissl mapping, or registration quality) is not separable from the stored scores. | high for \"not fixed by longer training\"; unresolved for cause | `results/eval_table.csv`, `results/epoch_table.csv` |")
dA = DG["A"]["seed20261115_final"]; dB = DG["B"]["seed20261115_final"]
A(f"| O6 | Ahead fold A vs fold B level (R7, lookup ratio {H(ratio7):.2f}) | All arms are much worse in fold A. The oracle diagnostic shows most of the fold A error is a global intensity offset: an affine map fitted on the test target lowers Pix2Pix L1 from {H(dA['L1_uncalibrated_stored_first_pass']):.4f} to {H(dA['L1_calibrated_oracle']):.4f} (fold B: {H(dB['L1_uncalibrated_stored_first_pass']):.4f} to {H(dB['L1_calibrated_oracle']):.4f}) while per-slice Pearson r is {H(dA['mean_pearson_r']):.3f}. The donors' thionin and R2* intensity scales differ (R2* median ratio about 850, units UNVERIFIED). Whether that is a donor property or a consequence of the normalization design (target scale from the training donor, per-donor R2* scaling) cannot be separated. | high that it is mainly calibration; unresolved dataset vs normalization | `outputs/dataset3/diagnostics/diagnostics_foldA.json`, `outputs/dataset3/test_scores/foldA_baselines.json` |")
A(f"| O7 | Ahead fold B seeds (R3, R1 for seed 20261115) | Final-epoch L1 {f4(fb[0])} to {f4(fb[1])} across seeds ({H(fb[2]*100):.0f}% spread); seed 20261115 is above the lookup, the other two below. Same data and split, so this is training variability across seeds; the mechanism (GAN instability, init) is not tested. | high that it is seed variability; mechanism unresolved | `results/eval_table.csv` |")
A(f"| O8 | Best-validation checkpoints (R5) | Best-validation selection picks very early epochs (NextBrain folds 2-4 at epoch {nbbest['2']}-{nbbest['4']}; ds003590 seed 20261111 at epoch 1; Ahead fold A at epochs 1-2) and gives test L1 that differs from the final checkpoint by more than 0.01 in the runs listed in 1b. A noisy or small validation set is the likely driver (ds003590 validation is a single 47-slice block per protocol) but I did not test it. | medium | `results/epoch_table.csv`, `PROTOCOL_DATASET2.md` |")
A("")
A("## 4. Dataset cause vs pipeline cause\n")
A("| id | classification | basis |\n|---|---|---|")
A("| O1 | dataset-leaning (lookup-favourable donor); pipeline co-factor unresolved (epoch-3 checkpoint) | lookup is the unusual arm; breadth across blocks; I did not test a later checkpoint |")
A("| O2 | dataset (MRI intensity shift) | W1 shift and cross vs in-donor lookup gap point the same way; Pix2Pix unaffected |")
A("| O3 | unresolved | donor ease and early checkpoint both fit |")
A("| O4 | pipeline (pairing / resize geometry of the flagged blocks), on a dataset feature | both arms fail; the flag was set from canvas sizes before scores |")
A("| O5 | unresolved (dataset/design: single donor, lookup fit within donor; registration UNVERIFIED) | not an epoch effect |")
A("| O6 | mixed: donor intensity difference (dataset) and normalization design (pipeline); split unresolved | oracle calibration result |")
A("| O7 | pipeline (seed variability) | same data and split |")
A("| O8 | pipeline (checkpoint selection on noisy validation) | early best epochs; test L1 shifts between checkpoints |")
A("\nOne pipeline note relevant to fold 5: training was interrupted at epoch 26 and resumed. The best-validation checkpoint used as primary is epoch 17 and was saved before the interruption (`outputs/nextbrain_fold5_he/train.log` ends at epoch 26; `ckpt_best.pt` is older than the last log line, file times Oct 31 08:33 vs 09:19), so the interruption does not touch the primary row; the final-epoch secondary row does come from the resumed run.\n")

A("## Appendix: all blocks, folds 3 and 5\n")
for k in (3, 5):
    A(f"### Fold {k}\n\n| block | n | Pix2Pix L1 | lookup L1 | d | contribution |\n|---|---|---|---|---|---|")
    for r in PB[k]["rows"]: A(f"| {r['block']} | {r['n']} | {H(r['P']):.3f} | {H(r['L']):.3f} | {H(r['d']):+.3f} | {H(r['contrib']):+.4f} |")
    A("")
(R / "outlier_report.md").write_text("\n".join(md) + "\n")
print("wrote outlier_report.md; flagged rows", nflag, "R6 hits", len(r6))
