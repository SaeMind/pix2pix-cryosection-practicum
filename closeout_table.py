#!/usr/bin/env python3
"""closeout_table.py: consolidated NextBrain results table (results_consolidated.csv / .md). Unlocked, post hoc tooling; it scores nothing and loads no checkpoint.
usage: python closeout_table.py [--root .] [--fold5-dir <root>/outputs/nextbrain_fold5_he] [--out-dir <root>/outputs/closeout]

Inputs: folds 1-4 outputs/nextbrain_fold{k}_he/results.json (+ per-slice baselines when present: outputs/nextbrain_fold{k}_he/baseline_per_slice.json or
outputs/recompute_baselines/fold{k}_baseline_per_slice.json), all read through schema_adapter.py. Fold 5 rows are added only when <fold5-dir>/score_{best,final}.json exist;
otherwise they are written as PENDING. Fold 5 files are never opened unless they exist, and this script must not be pointed at them before the protocol allows scoring.

Status labels: fold 5 whole-test, best-validation checkpoint = CONFIRMATORY. Everything else (folds 1-4, fold 5 final checkpoint, fold 5 excluding block EX9-19/48, all pooled rows)
= EXPLORATORY (post hoc). Retrospective multi-dataset evaluation; one held-out donor per fold; no significance claims; no clinical validation.
Pooled rows: mean of the per-fold means (one donor per fold) and slice-weighted mean; both over the arms present in every pooled fold."""
import argparse, csv, json, math, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import schema_adapter as sa

CONF = "CONFIRMATORY"; EXPL = "EXPLORATORY (post hoc)"; PEND = "PENDING"
CSV_COLS = ("scope", "fold", "donor", "checkpoint", "population", "aggregate", "arm", "metric", "mean", "sd", "n_slices", "n_blocks", "status", "source")


def _mean(v): return sum(v) / len(v)
def _sd(v):
    if len(v) < 2: return float("nan")
    m = _mean(v); return math.sqrt(sum((x - m) ** 2 for x in v) / (len(v) - 1))


def status_for(fold, ckpt, pop):
    return CONF if (fold == 5 and ckpt == "best" and pop == "whole") else EXPL


def unit_stats(unit):
    """-> {(pop, arm, metric): (mean, sd, n_slices, n_blocks)}; 'excl_flagged' only when the test set has flagged records."""
    groups = {}
    for r in unit["rows"]: groups.setdefault((r["arm"], r["metric"]), []).append(r)
    out = {}
    has_flag = unit["head"]["n_test_flagged"] > 0
    for (arm, metric), rs in groups.items():
        for pop in ("whole", "excl_flagged") if has_flag else ("whole",):
            sel = rs if pop == "whole" else [r for r in rs if not r["flagged"]]
            v = [r["value"] for r in sel]
            out[(pop, arm, metric)] = (_mean(v), _sd(v), len(v), len({r["block"] for r in sel}))
    return out


def build_units(root, fold5_dir):
    units, pending = [], []
    for k in (1, 2, 3, 4):
        od = root / f"outputs/nextbrain_fold{k}_he"; rp = od / "results.json"
        if not rp.exists(): pending.append((k, "best", str(rp))); continue
        bp = next((p for p in (od / "baseline_per_slice.json", root / f"outputs/recompute_baselines/fold{k}_baseline_per_slice.json") if p.exists()), None)
        head, rows = sa.load_results(rp, bp)
        units.append(dict(head=head, rows=rows, source=str(rp), baseline=str(bp) if bp else None))
    for ck in ("best", "final"):
        p = fold5_dir / f"score_{ck}.json"
        if p.exists():
            head, rows = sa.load_results(p); units.append(dict(head=head, rows=rows, source=str(p), baseline=None))
        else: pending.append((5, ck, str(p)))
    for u in units: u["stats"] = unit_stats(u)
    return units, pending


def pooled_rows(units, label, folds):
    sel = [u for u in units if u["head"]["fold"] in folds and u["head"]["checkpoint"] == "best"]
    if len(sel) != len(folds): return []
    keys = set.intersection(*[set(u["stats"]) for u in sel]) if sel else set()
    rows = []
    for (pop, arm, metric) in sorted(keys):
        st = [u["stats"][(pop, arm, metric)] for u in sel]; n = sum(s[2] for s in st)
        for agg, val in (("mean_of_donor_means", _mean([s[0] for s in st])), ("slice_weighted", sum(s[0] * s[2] for s in st) / n)):
            rows.append(dict(scope=label, fold="+".join(map(str, folds)), donor="", checkpoint="best", population=pop, aggregate=agg, arm=arm, metric=metric, mean=val, sd="", n_slices=n,
                             n_blocks=sum(s[3] for s in st), status=EXPL, source=";".join(u["source"] for u in sel)))
    return rows


def build_rows(units, pending):
    rows = []
    for u in sorted(units, key=lambda u: (u["head"]["fold"], u["head"]["checkpoint"])):
        h = u["head"]
        for (pop, arm, metric), (m, s, n, nb) in sorted(u["stats"].items()):
            rows.append(dict(scope="fold", fold=h["fold"], donor=h["test_case"], checkpoint=h["checkpoint"], population=pop, aggregate="-", arm=arm, metric=metric, mean=m, sd=s, n_slices=n,
                             n_blocks=nb, status=status_for(h["fold"], h["checkpoint"], pop), source=u["source"]))
    for fold, ck, src in pending:
        rows.append(dict(scope="fold", fold=fold, donor="", checkpoint=ck, population="whole", aggregate="-", arm="all", metric="all", mean="", sd="", n_slices="", n_blocks="", status=PEND, source=src))
    rows += pooled_rows(units, "pooled_1-4", (1, 2, 3, 4)) + pooled_rows(units, "pooled_1-5", (1, 2, 3, 4, 5))
    if not any(r["scope"] == "pooled_1-5" for r in rows):
        rows.append(dict(scope="pooled_1-5", fold="1+2+3+4+5", donor="", checkpoint="best", population="whole", aggregate="-", arm="all", metric="all", mean="", sd="", n_slices="", n_blocks="", status=PEND, source="needs fold 5 score_best.json"))
    return rows


def write_csv(rows, path):
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=CSV_COLS); w.writeheader(); w.writerows(rows)


def write_md(rows, units, path):
    fmt = lambda m, s, met: ("" if m == "" else (f"{m:.2f}" if met == "PSNR" else f"{m:.4f}") + ("" if s in ("", None) or (isinstance(s, float) and math.isnan(s)) else f" ({s:.2f})" if met == "PSNR" else f" ({s:.4f})"))
    groups = {}
    for r in rows:
        if r["status"] == PEND: continue
        groups.setdefault((r["scope"], str(r["fold"]), r["checkpoint"], r["aggregate"], r["population"], r["arm"], r["status"]), {})[r["metric"]] = r
    L = ["# NextBrain consolidated results (MRI to H&E, Pix2Pix vs baselines)", "",
         "Retrospective multi-dataset evaluation. One held-out donor per fold, one seed: within-donor description only, no significance claims, no clinical validation. Test images are scored only in the fold-specific results files read here.", "",
         "Status: **CONFIRMATORY** = fold 5 whole-test set, best-validation checkpoint (the pre-registered primary population). **EXPLORATORY (post hoc)** = folds 1-4, fold 5 final checkpoint, fold 5 excluding block EX9-19/48, and every pooled row. "
         "Cells are mean (SD across slices); pooled rows have no SD. L1 and SSIM/PSNR on the harness grid, mask = MRI nonzero.", "",
         "| scope | fold | checkpoint | aggregate | population | arm | L1 | SSIM | PSNR | n_slices | n_blocks | status |", "|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for (scope, fold, ck, agg, pop, arm, st), ms in groups.items():
        any_r = next(iter(ms.values()))
        L.append(f"| {scope} | {fold} | {ck} | {agg} | {pop} | {arm} | " + " | ".join(fmt(ms[m]["mean"], ms[m]["sd"], m) if m in ms else "" for m in sa.METRICS) + f" | {any_r['n_slices']} | {any_r['n_blocks']} | {st} |")
    pend = [r for r in rows if r["status"] == PEND]
    L += ["", "## PENDING", ""] + ([f"- fold {r['fold']} {r['checkpoint']} ({r['scope']}): `{r['source']}` not found" for r in pend] if pend else ["none"])
    nob = sorted(u["head"]["fold"] for u in units if u["head"]["fold"] < 5 and u["baseline"] is None)
    L += ["", "## Notes", "", f"- Baseline arms (gray_level_LUT, mean_train_target) are per-slice for the folds listed with those arms only. Folds without per-slice baselines in this table: {nob if nob else 'none'}. For those folds only summary-level baselines exist (`outputs/nextbrain_baselines_harness_grid_fold{{k}}.json`); the per-slice recompute is post hoc job P4b.",
          "- `excl_flagged` rows appear only where the test set contains flagged records (fold 4: P85-18/28; fold 5: EX9-19/48).",
          "- Fold 5 was resumed at epoch 26; the checkpoint hash and epoch are in the fold 5 score file (UNVERIFIED until it exists).", ""]
    Path(path).write_text("\n".join(L))


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0]); ap.add_argument("--root", default="."); ap.add_argument("--fold5-dir"); ap.add_argument("--out-dir"); a = ap.parse_args(argv)
    root = Path(a.root).resolve(); f5 = Path(a.fold5_dir) if a.fold5_dir else root / "outputs/nextbrain_fold5_he"; out = Path(a.out_dir) if a.out_dir else root / "outputs/closeout"
    units, pending = build_units(root, f5); rows = build_rows(units, pending); out.mkdir(parents=True, exist_ok=True)
    write_csv(rows, out / "results_consolidated.csv"); write_md(rows, units, out / "results_consolidated.md")
    print(f"wrote {out/'results_consolidated.csv'} and .md: {len(rows)} rows; folds present {sorted({u['head']['fold'] for u in units})}; pending {[(p[0], p[1]) for p in pending]}")
    return rows


if __name__ == "__main__":
    main()
