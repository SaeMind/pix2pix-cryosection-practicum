#!/usr/bin/env python3
"""paired_diff.py: paired per-slice analysis, Pix2Pix minus a comparator, for K held-out donors (one per fold). Unlocked, post hoc helper; fold 5 is scored ONLY by the locked score_fold.py.
d = metric(Pix2Pix) - metric(comparator) on the same slice. For L1 a NEGATIVE d favours Pix2Pix; for SSIM and PSNR a POSITIVE d does.
Per fold: n slices/blocks, mean d, 95% CI by block-clustered bootstrap (10,000 resamples, RandomState(12345), the `boot` algorithm of the folds 1-4 scorer),
two-sided Wilcoxon signed-rank (SENSITIVITY ONLY: slices within a block are correlated, so it is anti-conservative), Cohen's dz = mean(d)/sd(d). Two populations: whole test set
(the fold 5 primary population) and excluding flagged blocks (P85-18/28, EX9-19/48).
Pooled: cluster = donor. Two-stage bootstrap (donors with replacement, then blocks within each drawn donor with replacement), seed 12345. Statistic = mean of donor means
(equal weight per donor); slice-weighted pooled mean also given. Donor-level table of per-fold means; Wilcoxon on donor means is reported with its minimum attainable p (2/2^K).
Labels: fold 5, whole test, L1 vs gray_level_LUT, best-validation checkpoint = "confirmatory (PROTOCOL_FOLD5.md primary)"; other fold 5 rows = "pre-registered secondary/supplement";
folds 1-4 and every pooled result = "exploratory / post hoc".
Reading convention: CI wholly below zero -> "lower L1 than the <comparator> in that fold" (<comparator> = gray-level lookup or mean-target baseline); CI including zero -> "no difference detected"; never extended beyond the folds analysed.
(CI wholly above zero -> "higher L1 than the <comparator> in that fold" is the symmetric wording added here; one-block folds -> "not estimable".)
usage: python paired_diff.py --results F1.json:BASE1.json --results F3.json:BASE3.json ... [--comparator gray_level_LUT] [--metric L1] [--checkpoint best] [--json out.json]
       python paired_diff.py --table long.csv"""
import argparse, json, math, sys
from pathlib import Path
import numpy as np
from scipy.stats import wilcoxon

import schema_adapter as sa

B_DEFAULT, SEED = 10000, 12345
HIGHER_BETTER = ("SSIM", "PSNR")


def boot_ci(d, blocks, B=B_DEFAULT, seed=SEED):
    """Block-clustered bootstrap of the mean over pooled slices; identical algorithm to boot() in scripts/eval_nextbrain_test_fold.py."""
    d = np.asarray(d, float); ub = sorted(set(blocks)); idx = {b: i for i, b in enumerate(ub)}; bi = np.array([idx[b] for b in blocks])
    sums = np.bincount(bi, weights=d, minlength=len(ub)); cnt = np.bincount(bi, minlength=len(ub))
    draw = np.random.RandomState(seed).randint(0, len(ub), size=(B, len(ub)))
    m = sums[draw].sum(1) / cnt[draw].sum(1)
    return [float(np.percentile(m, 2.5)), float(np.percentile(m, 97.5))]


def wilcoxon_p(d):
    d = np.asarray(d, float)
    if len(d) == 0 or np.all(d == 0): return float("nan")
    return float(wilcoxon(d, alternative="two-sided").pvalue)


def cohens_dz(d):
    d = np.asarray(d, float)
    if len(d) < 2 or d.std(ddof=1) == 0: return float("nan")
    return float(d.mean() / d.std(ddof=1))


def summarize(d, blocks, metric="L1", B=B_DEFAULT, seed=SEED):
    d = np.asarray(d, float); nb = len(set(blocks))
    out = dict(n_slices=int(len(d)), n_blocks=int(nb), mean_diff=float(d.mean()) if len(d) else float("nan"), wilcoxon_p_sensitivity_only=wilcoxon_p(d), cohens_dz=cohens_dz(d),
               frac_slices_pix2pix_better=float((d > 0).mean() if metric in HIGHER_BETTER else (d < 0).mean()) if len(d) else float("nan"))
    if nb >= 2: out["ci95_block_bootstrap"] = boot_ci(d, list(blocks), B, seed); out["ci_estimable"] = True
    else: out["ci95_block_bootstrap"] = [float("nan"), float("nan")]; out["ci_estimable"] = False   # one block: resampling cannot vary
    return out


COMP_NAME = {"gray_level_LUT": "gray-level lookup", "mean_train_target": "mean-target baseline"}


def reading(stats, where, metric="L1", comparator="gray_level_LUT"):
    if not stats["ci_estimable"]: return f"CI not estimable (single block) in {where}; no reading"
    lo, hi = stats["ci95_block_bootstrap"]
    below, above = ("lower", "higher")                      # the CI is on d = Pix2Pix minus the comparator, so below zero always means a lower value of the metric
    if hi < 0: return f"{below} {metric} than the {COMP_NAME[comparator]} in {where}"
    if lo > 0: return f"{above} {metric} than the {COMP_NAME[comparator]} in {where}"
    return f"no difference detected in {where}"


def label(fold, population, metric, comparator, checkpoint):
    if fold == "pooled": return "exploratory / post hoc"
    if int(fold) == 5:
        if population == "whole" and metric == "L1" and comparator == "gray_level_LUT" and checkpoint == "best": return "confirmatory (PROTOCOL_FOLD5.md primary)"
        return "pre-registered secondary/supplement"
    return "exploratory / post hoc"


def pair(rows, fold, metric="L1", comparator="gray_level_LUT", checkpoint="best"):
    """Aligned arrays for one fold. Returns None with a reason if the comparator arm is absent."""
    sel = [r for r in rows if r["fold"] == fold and r["metric"] == metric and r["checkpoint"] == checkpoint]
    a = {r["slice_id"]: r for r in sel if r["arm"] == "pix2pix"}; c = {r["slice_id"]: r for r in sel if r["arm"] == comparator}
    if not a: return None, f"no pix2pix {metric} rows for checkpoint {checkpoint}"
    if not c: return None, f"no per-slice {comparator} {metric} values"
    if set(a) != set(c): return None, "pix2pix and comparator slice ids differ"
    ids = sorted(a)
    return dict(ids=ids, d=np.array([a[i]["value"] - c[i]["value"] for i in ids]), blocks=[a[i]["block"] for i in ids], donors=[a[i]["donor"] for i in ids], flagged=np.array([a[i]["flagged"] for i in ids])), None


def pooled_two_stage(per_donor, B=B_DEFAULT, seed=SEED):
    """per_donor: {donor: (d array, blocks list)}. Resample donors, then blocks within each drawn donor. -> CIs for mean-of-donor-means and the slice-weighted pooled mean."""
    donors = sorted(per_donor); K = len(donors); prep = []
    for dn in donors:
        d, bl = per_donor[dn]; ub = sorted(set(bl)); idx = {b: i for i, b in enumerate(ub)}; bi = np.array([idx[b] for b in bl])
        prep.append((np.bincount(bi, weights=np.asarray(d, float), minlength=len(ub)), np.bincount(bi, minlength=len(ub))))
    rs = np.random.RandomState(seed); dr = rs.randint(0, K, size=(B, K)); m_donor = np.empty(B); m_slice = np.empty(B)
    for b in range(B):
        means, tot_s, tot_n = [], 0.0, 0
        for k in dr[b]:
            sums, cnt = prep[k]; j = rs.randint(0, len(cnt), size=len(cnt)); s, n = sums[j].sum(), cnt[j].sum()
            means.append(s / n); tot_s += s; tot_n += n
        m_donor[b] = np.mean(means); m_slice[b] = tot_s / tot_n
    ci = lambda x: [float(np.percentile(x, 2.5)), float(np.percentile(x, 97.5))]
    return dict(ci95_mean_of_donor_means=ci(m_donor), ci95_slice_weighted=ci(m_slice), n_resamples=B, seed=seed)


def analyze(rows, metric="L1", comparator="gray_level_LUT", checkpoint="best", B=B_DEFAULT, seed=SEED):
    folds = sorted({r["fold"] for r in rows}); res = dict(metric=metric, comparator=comparator, checkpoint=checkpoint, folds=[], skipped={}, pooled={})
    usable = {}
    for f in folds:
        p, why = pair(rows, f, metric, comparator, checkpoint)
        if p is None: res["skipped"][f] = why; continue
        usable[f] = p
        for pop in ("whole", "excluding_flagged"):
            keep = np.ones(len(p["d"]), bool) if pop == "whole" else ~p["flagged"]
            blocks = [b for b, k in zip(p["blocks"], keep) if k]; st = summarize(p["d"][keep], blocks, metric, B, seed)
            donor = p["donors"][0]; ident = pop == "excluding_flagged" and not p["flagged"].any()
            res["folds"].append(dict(fold=f, donor=donor, population=pop, identical_to_whole=bool(ident), label=label(f, pop, metric, comparator, checkpoint), reading=reading(st, f"fold {f} ({donor})", metric, comparator), **st))
    for pop in ("whole", "excluding_flagged"):
        per_donor, table = {}, []
        for f, p in usable.items():
            keep = np.ones(len(p["d"]), bool) if pop == "whole" else ~p["flagged"]
            if not keep.any(): continue
            dn = p["donors"][0]; per_donor[dn] = (p["d"][keep], [b for b, k in zip(p["blocks"], keep) if k])
            table.append(dict(fold=f, donor=dn, n_slices=int(keep.sum()), n_blocks=len(set(per_donor[dn][1])), mean_diff=float(p["d"][keep].mean())))
        K = len(per_donor)
        if K < 2: res["pooled"][pop] = dict(label=label("pooled", pop, metric, comparator, checkpoint), note=f"pooling needs K>=2 donors with the comparator arm; have {K}", donor_table=table); continue
        means = np.array([t["mean_diff"] for t in table]); ci = pooled_two_stage(per_donor, B, seed)
        lo, hi = ci["ci95_mean_of_donor_means"]; slice_w = float(np.concatenate([v[0] for v in per_donor.values()]).mean())
        res["pooled"][pop] = dict(label=label("pooled", pop, metric, comparator, checkpoint), K_donors=K, folds=[t["fold"] for t in table], mean_of_donor_means=float(means.mean()), slice_weighted_mean=slice_w,
                                  donor_wilcoxon_p_sensitivity_only=wilcoxon_p(means), donor_wilcoxon_min_attainable_p=2.0 / 2 ** K, cohens_dz_across_donors=cohens_dz(means), donor_table=table,
                                  reading=reading(dict(ci_estimable=True, ci95_block_bootstrap=[lo, hi]), f"the {K} folds analysed ({', '.join(str(t['fold']) for t in table)})", metric, comparator),
                                  caveat=(f"K={K}: at most {K ** K} distinct donor resamples and the donor-level Wilcoxon cannot go below p={2.0 / 2 ** K:.4f}" + ("; it cannot reach 0.05" if 2.0 / 2 ** K >= 0.05 else "")), **ci)
    return res


def to_markdown(res):
    f = lambda x: "nan" if x is None or (isinstance(x, float) and math.isnan(x)) else f"{x:+.4f}"
    L = [f"# Paired difference, Pix2Pix minus {res['comparator']} ({res['metric']}, {res['checkpoint']}-validation checkpoint)", "",
         "Retrospective multi-dataset evaluation. d = Pix2Pix minus comparator on the same slice" + (" (negative favours Pix2Pix)." if res["metric"] not in HIGHER_BETTER else " (positive favours Pix2Pix)."),
         "Wilcoxon p is a sensitivity check only (correlated slices; anti-conservative). Folds 1-4 and all pooled rows are exploratory / post hoc; no result is extended beyond the folds analysed.", ""]
    for pop in ("whole", "excluding_flagged"):
        L += [f"## Per fold, population: {pop.replace('_', ' ')}", "", "| fold | donor | n slices | n blocks | mean d | 95% CI (block bootstrap) | Wilcoxon p | dz | label | reading |", "|---|---|---|---|---|---|---|---|---|---|"]
        for r in [x for x in res["folds"] if x["population"] == pop]:
            lo, hi = r["ci95_block_bootstrap"]; w = r["wilcoxon_p_sensitivity_only"]
            L.append(f"| {r['fold']} | {r['donor']} | {r['n_slices']} | {r['n_blocks']} | {f(r['mean_diff'])} | [{f(lo)}, {f(hi)}] | {'nan' if math.isnan(w) else format(w, '.3g')} | {r['cohens_dz']:.2f} | {r['label']}{' (same as whole: no flagged records)' if r['identical_to_whole'] else ''} | {r['reading']} |")
        L.append("")
    for fo, why in res["skipped"].items(): L.append(f"- fold {fo} SKIPPED: {why}")
    L.append("")
    for pop, p in res["pooled"].items():
        L += [f"## Pooled (cluster = donor), population: {pop.replace('_', ' ')}  [{p['label']}]", ""]
        if "note" in p: L += [p["note"], ""]; continue
        L += [f"K = {p['K_donors']} donors (folds {p['folds']}); mean of donor means {f(p['mean_of_donor_means'])}, 95% CI [{f(p['ci95_mean_of_donor_means'][0])}, {f(p['ci95_mean_of_donor_means'][1])}] (two-stage bootstrap, {p['n_resamples']} resamples, seed {p['seed']}); "
              f"slice-weighted mean {f(p['slice_weighted_mean'])}, CI [{f(p['ci95_slice_weighted'][0])}, {f(p['ci95_slice_weighted'][1])}]. Donor-level Wilcoxon p {p['donor_wilcoxon_p_sensitivity_only']:.3g} (sensitivity only). Reading: {p['reading']}. {p['caveat']}.", "",
              "| fold | donor | n slices | n blocks | mean d |", "|---|---|---|---|---|"] + [f"| {t['fold']} | {t['donor']} | {t['n_slices']} | {t['n_blocks']} | {f(t['mean_diff'])} |" for t in p["donor_table"]] + [""]
    return "\n".join(L)


D2_SEEDS, D2_CKPTS, D2_COMP = (20261111, 20261112, 20261113), ("final", "best"), ("gray_level_LUT", "mean_train_target")


def dataset2_descriptive(scores_dir="qc/dataset2_test_scores", metric="L1"):
    """--dataset dataset2: descriptive per-slice differences d = Pix2Pix - comparator for every seed and checkpoint, per test block and pooled (slice-weighted).
    No bootstrap, no p-value, no interval (two test blocks, one donor). Reads the score files written by scripts/dataset2_score_test.py."""
    sd = Path(scores_dir); base = json.load(open(sd / "baselines_test.json"))["results"]; out = []
    for c in D2_COMP:
        bs = base[c]["per_slice"]
        for seed in D2_SEEDS:
            for ck in D2_CKPTS:
                s = json.load(open(sd / f"seed{seed}_{ck}.json")); ps = s["per_slice"]
                assert ps["ids"] == bs["ids"], f"slice ids differ for seed {seed} {ck}"
                d = np.array(ps[metric]) - np.array(bs[metric]); ids = np.array(ps["ids"]); blocks = {}
                for name in s["blocks"]:
                    lo, hi = (int(v) for v in name.split("_")[1].split("-")); m = (ids >= lo) & (ids <= hi); blocks[name] = dict(n=int(m.sum()), mean_diff=float(d[m].mean()), median_diff=float(np.median(d[m])), frac_slices_pix2pix_better=float((d[m] > 0).mean() if metric in HIGHER_BETTER else (d[m] < 0).mean()))
                out.append(dict(comparator=c, seed=seed, checkpoint=ck, metric=metric, n_slices=int(len(d)), pooled_mean_diff=float(d.mean()), pooled_median_diff=float(np.median(d)),
                                frac_slices_pix2pix_better=float((d > 0).mean() if metric in HIGHER_BETTER else (d < 0).mean()), blocks=blocks))
    return out


def dataset2_markdown(rows):
    f = lambda x: f"{x:+.4f}"; metric = rows[0]["metric"]
    L = [f"# Dataset #2 paired per-slice differences, Pix2Pix minus comparator ({metric})", "",
         "Retrospective multi-dataset evaluation. One donor, two test blocks, descriptive only: no bootstrap, no interval, no p-value, no significance claim. Within-donor, not generalizable.",
         "d = metric(Pix2Pix) - metric(comparator) on the same slice" + (" (positive favours Pix2Pix)." if metric in HIGHER_BETTER else " (negative favours Pix2Pix)."), "Lookup = non-ML pixel-value matching from the training set (gray_level_LUT).", ""]
    for c in D2_COMP:
        L += [f"## vs {c}", "", "| seed | ckpt | block | n | mean d | median d | frac slices Pix2Pix better |", "|---|---|---|---|---|---|---|"]
        for r in [x for x in rows if x["comparator"] == c]:
            for name, b in r["blocks"].items(): L.append(f"| {r['seed']} | {r['checkpoint']} | {name} | {b['n']} | {f(b['mean_diff'])} | {f(b['median_diff'])} | {b['frac_slices_pix2pix_better']:.2f} |")
            L.append(f"| {r['seed']} | {r['checkpoint']} | pooled | {r['n_slices']} | {f(r['pooled_mean_diff'])} | {f(r['pooled_median_diff'])} | {r['frac_slices_pix2pix_better']:.2f} |")
        L.append("")
    return "\n".join(L)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0]); ap.add_argument("--results", action="append", default=[], help="RESULTS.json[:BASELINE.json]; repeat per fold"); ap.add_argument("--table")
    ap.add_argument("--dataset", choices=["nextbrain", "dataset2"], default="nextbrain"); ap.add_argument("--scores-dir", default="qc/dataset2_test_scores")
    ap.add_argument("--comparator", default="gray_level_LUT", choices=["gray_level_LUT", "mean_train_target"]); ap.add_argument("--metric", default="L1", choices=list(sa.METRICS)); ap.add_argument("--checkpoint", default="best")
    ap.add_argument("--resamples", type=int, default=B_DEFAULT); ap.add_argument("--json"); a = ap.parse_args()
    if a.dataset == "dataset2":
        res = dataset2_descriptive(a.scores_dir, a.metric)
        if a.json: json.dump(res, open(a.json, "w"), indent=1)
        print(dataset2_markdown(res)); sys.exit(0)
    rows = sa.read_csv(a.table) if a.table else []
    for spec in a.results:
        p, _, b = spec.partition(":"); rows += sa.load_results(p, b or None)[1]
    if not rows: ap.error("give --results or --table")
    out = analyze(rows, a.metric, a.comparator, a.checkpoint, a.resamples)
    if a.json: json.dump(out, open(a.json, "w"), indent=1)
    print(to_markdown(out))
