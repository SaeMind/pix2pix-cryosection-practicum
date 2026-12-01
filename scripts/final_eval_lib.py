"""Shared helpers for the final results tables and figures: metric definitions and loaders for the STORED per-slice test scores.

Nothing here trains, runs a model, or writes a score.  Retrospective multi-dataset evaluation; descriptive only.

Metric definitions (identical to scripts/nextbrain_baselines_harness_grid.py `metrics`, documented in STATUS.md section 4):
  images are float in [0, 1]; the evaluation mask is a boolean (H, W) array (MRI > 0 for NextBrain, target > 0 for the others);
  L1   = mean |pred - target| over masked pixels (all channels);
  PSNR = 10 log10(1 / MSE) over masked pixels, MSE floored at 1e-12;
  SSIM = skimage structural_similarity(target, pred, channel_axis=2, data_range=1) SSIM map, averaged over channels, then over masked pixels.
"""
from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
METRICS = ("L1", "SSIM", "PSNR")
ARMS = ("pix2pix", "lookup", "mean_image")
FLAGGED_BLOCKS = ("P85-18/28", "EX9-19/48")
# population used for the protocol-primary NextBrain row of each fold (BASIS_NOTE.md): fold 4 excludes the flagged test block, the others are whole.
NB_PROTOCOL_POP = {1: "whole", 2: "whole", 3: "whole", 4: "excl_flagged", 5: "whole"}


# ------------------------------------------------------------------ metrics
def masked_l1(pred, tgt, mask):
    pred, tgt = np.asarray(pred, float), np.asarray(tgt, float)
    mask = np.asarray(mask, bool)
    if not mask.any():
        raise ValueError("empty mask")
    return float(np.abs(pred - tgt)[mask].mean())


def masked_psnr(pred, tgt, mask):
    pred, tgt = np.asarray(pred, float), np.asarray(tgt, float)
    mask = np.asarray(mask, bool)
    if not mask.any():
        raise ValueError("empty mask")
    mse = float(((pred - tgt)[mask] ** 2).mean())
    return float(10 * np.log10(1.0 / max(mse, 1e-12)))


def masked_ssim(pred, tgt, mask):
    from skimage.metrics import structural_similarity as ssim
    pred, tgt = np.asarray(pred, float), np.asarray(tgt, float)
    mask = np.asarray(mask, bool)
    if not mask.any():
        raise ValueError("empty mask")
    if pred.ndim == 2:
        pred, tgt = pred[..., None], tgt[..., None]
    _, smap = ssim(tgt, pred, channel_axis=2, data_range=1.0, full=True)
    return float(smap.mean(axis=2)[mask].mean())


def summarize(values):
    """(mean, SD over slices with ddof=1, n); SD is NaN for n < 2."""
    v = np.asarray(values, float)
    if v.size == 0:
        raise ValueError("no values")
    return float(v.mean()), (float(v.std(ddof=1)) if v.size > 1 else float("nan")), int(v.size)


# ------------------------------------------------------------------ stored-score containers
@dataclass
class Unit:
    """One held-out unit (donor / fold / block set) with per-slice scores for each arm.
    scores[arm][metric] -> np.ndarray over slices; for Pix2Pix with several seeds, `seed_scores` keeps each seed's array."""
    dataset: str
    unit: str
    population: str
    checkpoint: str
    ids: list
    scores: dict
    seeds: list = field(default_factory=list)
    seed_scores: dict = field(default_factory=dict)   # seed -> {metric: array}
    note: str = ""


def _J(p):
    return json.load(open(ROOT / p))


def _arr(d):
    return {m: np.asarray(d[m], float) for m in METRICS}


def load_nextbrain(root=ROOT):
    """5 donors, best-validation checkpoint (protocol primary), seed 1234.  Fold 4 keeps the flagged block in the stored arrays; use `population`
    to drop it.  Returns {fold: (ids, {arm: {metric: array}})} for the WHOLE test set."""
    out = {}
    for k in range(1, 6):
        if k == 5:
            d = _J("outputs/nextbrain_fold5_he/score_best.json")
            ids = d["per_slice_ids"]; ps = d["per_slice"]
            arms = {"pix2pix": _arr(ps["pix2pix"]), "lookup": _arr(ps["gray_level_LUT"]), "mean_image": _arr(ps["mean_train_target"])}
        else:
            R = _J(f"outputs/nextbrain_fold{k}_he/results.json")
            bp = "outputs/nextbrain_fold3_he/baseline_per_slice.json" if k == 3 else f"outputs/recompute_baselines/fold{k}_baseline_per_slice.json"
            B = _J(bp)
            if B["per_slice_ids"] != R["per_slice_ids"]:
                raise ValueError(f"fold {k}: baseline and model slice ids differ")
            ids = R["per_slice_ids"]
            arms = {"pix2pix": _arr(R["per_slice"]), "lookup": _arr(B["per_slice"]["gray_level_LUT"]), "mean_image": _arr(B["per_slice"]["mean_train_target"])}
        out[k] = (ids, arms)
    return out


def select_population(ids, arms, population):
    """population 'whole' keeps everything; 'excl_flagged' drops slices of the two flagged blocks."""
    if population == "whole":
        keep = np.ones(len(ids), bool)
    elif population == "excl_flagged":
        keep = np.array([("/".join(i.split("/")[:2]) not in FLAGGED_BLOCKS) for i in ids])
    else:
        raise ValueError(population)
    return [i for i, k in zip(ids, keep) if k], {a: {m: v[keep] for m, v in d.items()} for a, d in arms.items()}


def nextbrain_units():
    units = []
    for k, (ids, arms) in load_nextbrain().items():
        pop = NB_PROTOCOL_POP[k]
        ids2, arms2 = select_population(ids, arms, pop)
        donor = ids[0].split("/")[0]
        units.append(Unit("NextBrain (MRI to H&E)", f"fold {k}, donor {donor}", pop, "best-validation", ids2, arms2, seeds=[1234]))
    return units


def ds003590_units(seeds=(20261111, 20261112, 20261113), checkpoint="final"):
    B = _J("qc/dataset2_test_scores/baselines_test.json")["results"]
    ids = None; seed_scores = {}
    for s in seeds:
        S = _J(f"qc/dataset2_test_scores/seed{s}_{checkpoint}.json")["per_slice"]
        if ids is None:
            ids = S["ids"]
        elif ids != S["ids"]:
            raise ValueError("ds003590: slice ids differ between seeds")
        seed_scores[s] = _arr(S)
    bl = B["gray_level_LUT"]["per_slice"]; bm = B["mean_train_target"]["per_slice"]
    if bl["ids"] != ids or bm["ids"] != ids:
        raise ValueError("ds003590: baseline ids differ")
    p2p = {m: np.mean([seed_scores[s][m] for s in seeds], axis=0) for m in METRICS}
    return [Unit("ds003590 (T2w to Nissl)", "single subject, 2 held-out blocks", "pooled", checkpoint, ids,
                 {"pix2pix": p2p, "lookup": _arr(bl), "mean_image": _arr(bm)}, seeds=list(seeds), seed_scores=seed_scores,
                 note="Pix2Pix per-slice score = mean over seeds; within-subject (n=1), not generalisable")]


def ahead_units(seeds=(20261115, 20261116, 20261117), checkpoint="final"):
    units = []
    for fold in ("A", "B"):
        base = _J(f"outputs/dataset3/test_scores/fold{fold}_baselines.json")
        ids = base["ids"]; seed_scores = {}
        for s in seeds:
            S = _J(f"outputs/dataset3/test_scores/fold{fold}_seed{s}_{checkpoint}.json")
            if S["ids"] != ids:
                raise ValueError(f"Ahead fold {fold}: ids differ for seed {s}")
            seed_scores[s] = _arr(S["arms"]["pix2pix"])
        p2p = {m: np.mean([seed_scores[s][m] for s in seeds], axis=0) for m in METRICS}
        units.append(Unit("Ahead (R2* to thionin)", f"fold {fold}: train {base['train_donor']}, test {base['test_donor']}", "whole", checkpoint, ids,
                          {"pix2pix": p2p, "lookup": _arr(base["arms"]["gray_level_LUT"]), "mean_image": _arr(base["arms"]["mean_train_target"])},
                          seeds=list(seeds), seed_scores=seed_scores, note="Pix2Pix per-slice score = mean over seeds"))
    return units


def all_units():
    return nextbrain_units() + ds003590_units() + ahead_units()


# ------------------------------------------------------------------ aggregation
def pool(units):
    """Pool the slices of several units of one dataset: arrays are concatenated (slice-weighted)."""
    arms = {a: {m: np.concatenate([u.scores[a][m] for u in units]) for m in METRICS} for a in ARMS}
    ids = [i for u in units for i in u.ids]
    return ids, arms


def dataset_row(units):
    """One headline row: pooled slice-level mean and SD per arm/metric, plus unit-level mean and SD across units (n_units)."""
    ids, arms = pool(units)
    row = {"dataset": units[0].dataset, "n_units": len(units), "n_slices": len(ids), "checkpoint": units[0].checkpoint,
           "population": "/".join(sorted({u.population for u in units})), "seeds": ";".join(str(s) for s in units[0].seeds)}
    for a in ARMS:
        for m in METRICS:
            mean, sd, _ = summarize(arms[a][m])
            row[f"{m}_{a}_mean"], row[f"{m}_{a}_sd"] = mean, sd
            um = [float(u.scores[a][m].mean()) for u in units]
            row[f"{m}_{a}_unit_mean"] = float(np.mean(um)); row[f"{m}_{a}_unit_sd"] = float(np.std(um, ddof=1)) if len(um) > 1 else float("nan")
    # spread of the dataset-level Pix2Pix mean across training seeds (only where several seeds exist)
    if len(units[0].seeds) > 1 and units[0].seed_scores:
        for m in METRICS:
            per_seed = []
            for s in units[0].seeds:
                v = np.concatenate([u.seed_scores[s][m] for u in units]); per_seed.append(float(v.mean()))
            row[f"{m}_pix2pix_seed_sd"] = float(np.std(per_seed, ddof=1))
    return row


def unit_row(u):
    row = {"dataset": u.dataset, "unit": u.unit, "population": u.population, "checkpoint": u.checkpoint, "n_slices": len(u.ids)}
    for a in ARMS:
        for m in METRICS:
            mean, sd, _ = summarize(u.scores[a][m]); row[f"{m}_{a}_mean"], row[f"{m}_{a}_sd"] = mean, sd
    return row


def percentile_picks(values, ids):
    """Best / median / worst slice by `values` (lower L1 = better).  Ties broken by slice id; median = index floor((n-1)/2 + 0.5) in ascending order."""
    order = sorted(range(len(ids)), key=lambda i: (float(values[i]), str(ids[i])))
    n = len(order)
    return {"best": order[0], "median": order[int(np.floor((n - 1) * 0.5 + 0.5))], "worst": order[-1]}
