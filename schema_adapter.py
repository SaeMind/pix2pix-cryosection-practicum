#!/usr/bin/env python3
"""schema_adapter.py: read NextBrain per-slice results in either schema into ONE long-form table. Unlocked analysis helper (post hoc); it does not score anything.

Schemas handled (see SCHEMA_NOTES.md):
  folds1-4 : scripts/eval_nextbrain_test_fold.py results.json. Keys: fold, target, test_case, checkpoint ("ckpt_best.pt"), checkpoint_sha256, best_epoch, best_val_L1, n_test,
             n_test_flagged, primary_excl_flagged, secondary_incl_flagged, per_slice {metric: [..]} (Pix2Pix only), per_slice_ids. Baseline per-slice values live in a separate
             file (only fold 3 has one: outputs/nextbrain_fold3_he/baseline_per_slice.json, per_slice {arm: {metric: [..]}}).
  fold5    : score_fold.py score_{best,final}.json. Keys: fold, checkpoint ("best"/"final"), checkpoint_file, checkpoint_epoch, protocol_commit, head_commit, lock_hashes_sha256,
             scored_utc, primary_endpoint, secondary_paired, descriptive_whole, descriptive_excluding_block_EX9_19_48, paired_excluding_block_EX9_19_48, per_slice {arm: {metric: [..]}},
             per_slice_ids. No `target`, no `best_epoch`, no primary_excl_flagged / secondary_incl_flagged.
Long-form columns: fold, donor, block, slice_id, flagged, checkpoint, schema, arm, metric, value.
Usage: python schema_adapter.py RESULTS.json [--baseline BASELINE.json] [--csv out.csv]   (never point it at real fold 5 files before the protocol allows scoring)"""
import argparse, csv, json
from pathlib import Path

ARMS = ("pix2pix", "gray_level_LUT", "mean_train_target")
METRICS = ("L1", "SSIM", "PSNR")
FLAGGED_DEFAULT = ("P85-18/28", "EX9-19/48")        # Case 4 block 28, Case 5 block 48 (excluded from train and val only)
COLUMNS = ("fold", "donor", "block", "slice_id", "flagged", "checkpoint", "schema", "arm", "metric", "value")


def detect_schema(res):
    if "primary_endpoint" in res and "descriptive_whole" in res:
        return "fold5"
    if "primary_excl_flagged" in res and "secondary_incl_flagged" in res:
        return "folds1-4"
    raise ValueError(f"unrecognised results schema; keys = {sorted(res)}")


def _norm_checkpoint(name):
    n = str(name).lower()
    if "best" in n: return "best"
    if "final" in n: return "final"
    raise ValueError(f"cannot normalise checkpoint name {name!r}")


def normalise_header(res, target_default="HE"):
    """One header dict for both schemas. `target` is absent in the fold 5 schema: it is filled from target_default and marked inferred."""
    s = detect_schema(res)
    if s == "folds1-4":
        h = dict(fold=res["fold"], target=res["target"], target_inferred=False, test_case=res["test_case"], checkpoint=_norm_checkpoint(res["checkpoint"]), checkpoint_file=res["checkpoint"],
                 checkpoint_sha256=res["checkpoint_sha256"], best_epoch=res["best_epoch"], best_val_L1=res["best_val_L1"], n_test=res["n_test"], n_test_flagged=res["n_test_flagged"],
                 protocol_commit=None, head_commit=None, lock_hashes_sha256=None, scored_utc=None)
    else:
        h = dict(fold=res["fold"], target=res.get("target", target_default), target_inferred="target" not in res, test_case=res["test_case"], checkpoint=_norm_checkpoint(res["checkpoint"]),
                 checkpoint_file=res["checkpoint_file"], checkpoint_sha256=res["checkpoint_sha256"], best_epoch=res["checkpoint_epoch"], best_val_L1=res.get("best_val_L1"),
                 n_test=res["n_test"], n_test_flagged=res["n_test_flagged"], protocol_commit=res["protocol_commit"], head_commit=res["head_commit"],
                 lock_hashes_sha256=res["lock_hashes_sha256"], scored_utc=res["scored_utc"])
    h["schema"] = s
    return h


def _arm_metric_lists(res, schema, baseline):
    """-> {arm: {metric: list}} regardless of schema. folds1-4 per_slice is {metric: list} (Pix2Pix only); fold 5 is {arm: {metric: list}}."""
    ps = res["per_slice"]
    if schema == "fold5":
        return {arm: ps[arm] for arm in ps}
    out = {"pix2pix": ps}
    if baseline is not None:
        if baseline["per_slice_ids"] != res["per_slice_ids"]:
            raise ValueError("baseline per_slice_ids differ from results per_slice_ids; refusing to pair by position")
        out.update(baseline["per_slice"])
    return out


def long_rows(res, baseline=None, flagged=FLAGGED_DEFAULT, target_default="HE"):
    h = normalise_header(res, target_default)
    ids = res["per_slice_ids"]
    if len(ids) != len(set(ids)): raise ValueError("duplicate per_slice_ids")
    if len(ids) != h["n_test"]: raise ValueError(f"n_test {h['n_test']} != {len(ids)} per_slice_ids")
    flagged = set(flagged); rows = []
    for arm, mets in _arm_metric_lists(res, h["schema"], baseline).items():
        for metric, vals in mets.items():
            if len(vals) != len(ids): raise ValueError(f"{arm}/{metric}: {len(vals)} values for {len(ids)} ids")
            for sid, v in zip(ids, vals):
                donor, block = sid.split("/")[0], "/".join(sid.split("/")[:2])
                rows.append(dict(fold=h["fold"], donor=donor, block=block, slice_id=sid, flagged=block in flagged, checkpoint=h["checkpoint"], schema=h["schema"], arm=arm, metric=metric, value=float(v)))
    return rows


def load_results(path, baseline_path=None, **kw):
    res = json.load(open(path)); base = json.load(open(baseline_path)) if baseline_path else None
    return normalise_header(res), long_rows(res, base, **kw)


def write_csv(rows, path):
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=COLUMNS); w.writeheader(); w.writerows(rows)


def read_csv(path):
    with open(path, newline="") as f:
        return [dict(r, fold=int(r["fold"]), flagged=r["flagged"] == "True", value=float(r["value"])) for r in csv.DictReader(f)]


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0]); ap.add_argument("results"); ap.add_argument("--baseline"); ap.add_argument("--csv"); a = ap.parse_args()
    head, rows = load_results(a.results, a.baseline)
    print(json.dumps(head, indent=1)); print(f"{len(rows)} long-form rows; arms: {sorted({r['arm'] for r in rows})}")
    if a.csv: write_csv(rows, a.csv); print("wrote", a.csv)
