#!/usr/bin/env python3
"""eval_all.py: one L1 / SSIM / PSNR table for every 2D dataset, lookup baseline in the same table, plus the cross-dataset matrix.

Retrospective multi-dataset evaluation. Descriptive only: no significance claims, no clinical validation.

What it does (and does not do)
- NO retraining, NO new inference, NO split change. It reads the per-slice test scores that the dataset scorers already wrote for the
  EXISTING checkpoints (each checkpoint was scored once under a once-only sentinel; running inference again would be a further test look).
- It re-aggregates those per-slice values with one definition (mean over slices; SD over slices, ddof=1), checks every aggregate against the
  stored aggregate / consolidated table, and re-hashes each checkpoint file (SHA-256) against the hash stored in its score file.
- Checkpoint SHA-256 values are in the output so each table cell can be traced to a file.

Usage (repo root, project env has no pandas):   pix2pix_env/bin/python -I eval_all.py
Outputs: results/eval_table.csv, results/epoch_table.csv, results/generalization_matrix.csv, results/README_eval.md
"""
import csv, hashlib, json, sys
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "results"
TOL = 1e-9
LOCK = (ROOT / "LOCK_HASHES.txt").read_text()
PROTOCOL_POP = {1: "whole", 2: "whole", 3: "whole", 4: "excl_flagged", 5: "whole"}  # BASIS_NOTE.md: each fold follows its governing document
ARM_LABEL = {"pix2pix": "Pix2Pix", "gray_level_LUT": "Lookup (gray-level LUT)", "mean_train_target": "Mean image"}
METRICS = ("L1", "SSIM", "PSNR")
rows, epoch_rows, xcheck, ckpts = [], [], [], {}


def J(p): return json.load(open(ROOT / p))


def sha256(p):
    h = hashlib.sha256()
    with open(ROOT / p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""): h.update(b)
    return h.hexdigest()


def register_ckpt(path, stored_sha):
    """Re-hash the checkpoint file; compare with the hash stored in its score file; note whether LOCK_HASHES.txt lists it."""
    if path not in ckpts:
        actual = sha256(path)
        ckpts[path] = dict(sha256=actual, matches_score_file=(actual == stored_sha), in_LOCK_HASHES=(actual in LOCK))
        xcheck.append((f"sha256 {path}", ckpts[path]["matches_score_file"], f"score file {stored_sha[:12]}.. file {actual[:12]}.. in LOCK_HASHES={ckpts[path]['in_LOCK_HASHES']}"))
    return ckpts[path]


def stats(ps, sel):
    out = {}
    for m in METRICS:
        v = np.asarray(ps[m], float)[sel]
        assert np.isfinite(v).all(), f"non-finite {m}"
        out[m] = (float(v.mean()), float(v.std(ddof=1)) if len(v) > 1 else float("nan"))
    return out


def add(dataset, unit, fold, pop, arm, ck_kind, seed, epoch, ck_path, ck_info, n, nb, st, primary, source, below=None, agg="mean over slices"):
    rows.append(dict(
        dataset=dataset, held_out_unit=unit, fold=fold, population=pop, method=ARM_LABEL.get(arm, arm), checkpoint_kind=ck_kind, seed=seed, epoch=epoch,
        checkpoint_path=ck_path, checkpoint_sha256=(ck_info["sha256"] if ck_info else ""), sha256_matches_score_file=(ck_info["matches_score_file"] if ck_info else ""),
        n_slices=n, n_blocks=nb, L1=st["L1"][0], L1_sd=st["L1"][1], SSIM=st["SSIM"][0], SSIM_sd=st["SSIM"][1], PSNR_dB=st["PSNR"][0], PSNR_sd=st["PSNR"][1],
        n_slices_pix2pix_L1_below_lookup=("" if below is None else below), primary_per_protocol=primary, aggregation=agg, source=source))


def check(label, a, b, tol=TOL):
    ok = abs(a - b) <= tol
    xcheck.append((label, ok, f"computed {a:.10f} stored {b:.10f}"))


def nb_block(rid): return rid.rsplit("/", 1)[0]  # 'P57-16/01/slice_00' -> 'P57-16/01'


# ------------------------------------------------------------------------------------------------------------------ NextBrain
cons = {}
for r in csv.DictReader(open(ROOT / "outputs/closeout/results_consolidated.csv")):
    if r["scope"] == "fold": cons[(int(r["fold"]), r["checkpoint"], r["population"], r["arm"], r["metric"])] = float(r["mean"])

nb_unit = {}
for k in range(1, 6):
    cfg = J(f"configs/nextbrain_fold{k}_he.json"); excl = set(cfg["exclude_blocks"])
    if k <= 4:
        R = J(f"outputs/nextbrain_fold{k}_he/results.json"); ids = R["per_slice_ids"]
        arms = {"best": {"pix2pix": R["per_slice"]}}; ck = {"best": ("outputs/nextbrain_fold%d_he/ckpt_best.pt" % k, R["checkpoint_sha256"], R["best_epoch"])}
        bp = "outputs/nextbrain_fold3_he/baseline_per_slice.json" if k == 3 else f"outputs/recompute_baselines/fold{k}_baseline_per_slice.json"
        B = J(bp); assert B["per_slice_ids"] == ids, f"fold {k}: baseline ids differ"; base = B["per_slice"]; src_base = bp; src_p = f"outputs/nextbrain_fold{k}_he/results.json"
        arms["best"].update(base)
    else:
        SB, SF = J("outputs/nextbrain_fold5_he/score_best.json"), J("outputs/nextbrain_fold5_he/score_final.json"); ids = SB["per_slice_ids"]; assert SF["per_slice_ids"] == ids
        arms = {"best": SB["per_slice"], "final": SF["per_slice"]}
        ck = {"best": ("outputs/nextbrain_fold5_he/" + SB["checkpoint_file"], SB["checkpoint_sha256"], SB["checkpoint_epoch"]), "final": ("outputs/nextbrain_fold5_he/" + SF["checkpoint_file"], SF["checkpoint_sha256"], SF["checkpoint_epoch"])}
        src_p = "outputs/nextbrain_fold5_he/score_{best,final}.json"; src_base = src_p
    flagged = np.array([nb_block(i) in excl for i in ids]); blocks = np.array([nb_block(i) for i in ids]); donor = ids[0].split("/")[0]
    nb_unit[k] = donor
    pops = {"whole": np.ones(len(ids), bool)}
    if flagged.any(): pops["excl_flagged"] = ~flagged
    for kind in arms:
        path, sha, ep = ck[kind]; info = register_ckpt(path, sha)
        for pop, sel in pops.items():
            lut = arms[kind]["gray_level_LUT"]
            for arm in ("pix2pix", "gray_level_LUT", "mean_train_target"):
                st = stats(arms[kind][arm], sel)
                below = int((np.asarray(arms[kind]["pix2pix"]["L1"])[sel] < np.asarray(lut["L1"])[sel]).sum()) if arm == "pix2pix" else None
                primary = "yes" if (kind == "best" and pop == PROTOCOL_POP[k]) else "no"
                add("NextBrain (MRI->H&E)", f"donor {donor}", k, pop, arm, kind if arm == "pix2pix" else "n/a (fit on training donors)", "1234" if arm == "pix2pix" else "", ep if arm == "pix2pix" else "",
                    path if arm == "pix2pix" else "", info if arm == "pix2pix" else None, int(sel.sum()), len(set(blocks[sel])), st, primary, src_p if arm == "pix2pix" else src_base, below)
                for m in METRICS:
                    key = (k, kind, pop, arm, m)
                    if key in cons: check(f"NextBrain fold {k} {kind} {pop} {arm} {m} vs results_consolidated.csv", st[m][0], cons[key], 1e-9)
    if k <= 4:  # stored aggregates in results.json
        for pop, key in (("excl_flagged" if flagged.any() else "whole", "primary_excl_flagged"), ("whole", "secondary_incl_flagged")):
            sel = pops.get(pop)
            if sel is None: continue
            for m in METRICS: check(f"NextBrain fold {k} pix2pix {pop} {m} vs results.json {key}", float(np.mean(np.asarray(R['per_slice'][m])[sel])), R[key][m]["mean"])
    best_hist = list(csv.DictReader(open(ROOT / f"outputs/nextbrain_fold{k}_he/history.csv")))
    vb = min(best_hist, key=lambda r: float(r["val_L1"]))
    if k <= 4: check(f"NextBrain fold {k} min val_L1 in history.csv vs results.json best_val_L1", float(vb["val_L1"]), R["best_val_L1"], 1e-5)
    epoch_rows.append(dict(dataset="NextBrain", unit=f"fold {k} ({donor})", run="seed 1234", item="best-validation checkpoint (primary)", epoch=ck["best"][2],
                           val_L1_at_best=(float(vb["val_L1"]) if vb else ""), val_L1_at_epoch100=float(best_hist[-1]["val_L1"]), test_L1_whole=stats(arms["best"]["pix2pix"], pops["whole"])["L1"][0],
                           test_L1_lookup_whole=stats(arms["best"]["gray_level_LUT"], pops["whole"])["L1"][0], source=f"outputs/nextbrain_fold{k}_he/history.csv + {src_p}"))
    if "final" in arms:
        epoch_rows.append(dict(dataset="NextBrain", unit=f"fold {k} ({donor})", run="seed 1234", item="final checkpoint, epoch 100 (secondary)", epoch=ck["final"][2], val_L1_at_best="",
                               val_L1_at_epoch100=float(best_hist[-1]["val_L1"]), test_L1_whole=stats(arms["final"]["pix2pix"], pops["whole"])["L1"][0],
                               test_L1_lookup_whole=stats(arms["final"]["gray_level_LUT"], pops["whole"])["L1"][0], source=f"outputs/nextbrain_fold{k}_he/history.csv + {src_p}"))

# ------------------------------------------------------------------------------------------------------------------ Dataset #2 (ds003590)
split2 = J("splits/dataset2_split.json"); tblocks = split2["ranges"]["test"]
BL2 = {f"{a}-{b}": (a, b) for a, b in tblocks}  # ranges are axis-2 slice indices of the 2 test blocks (splits/dataset2_split.json)
SEEDS2, d2_pooled = (20261111, 20261112, 20261113), {}
BT = J("qc/dataset2_test_scores/baselines_test.json")
for seed in SEEDS2:
    for kind in ("final", "best"):
        S = J(f"qc/dataset2_test_scores/seed{seed}_{kind}.json"); ps, ids = S["per_slice"], np.asarray(S["per_slice"]["ids"])
        info = register_ckpt(S["ckpt_path"], S["ckpt_sha256"]); assert S["split"] == "test" and len(ids) == 92
        for pooled_name, sel in [("pooled (both test blocks)", np.ones(len(ids), bool))] + [(f"axis-2 slices {lab}", (ids >= a) & (ids <= b)) for lab, (a, b) in BL2.items()]:
            st = stats(ps, sel); lutps = BT["results"]["gray_level_LUT"]["per_slice"]; assert list(lutps["ids"]) == list(ids)
            below = int((np.asarray(ps["L1"])[sel] < np.asarray(lutps["L1"])[sel]).sum())
            add("ds003590 (T2w->Nissl RGB)", "held-out blocks of the single donor (within-donor)", "-", pooled_name, "pix2pix", kind, seed, S["ckpt_epoch"], S["ckpt_path"], info, int(sel.sum()), 1 if pooled_name.startswith("axis") else 2, st,
                "yes" if kind == "final" else "no", f"qc/dataset2_test_scores/seed{seed}_{kind}.json", below)
            if pooled_name.startswith("pooled"): d2_pooled[(seed, kind)] = st
        for m in METRICS: check(f"ds003590 seed {seed} {kind} pooled {m} vs stored 'pooled'", float(np.mean(ps[m])), S["pooled"][m])
        epoch_rows.append(dict(dataset="ds003590", unit="2 held-out blocks (92 slices)", run=f"seed {seed}", item=f"{kind} checkpoint", epoch=S["ckpt_epoch"], val_L1_at_best=S["ckpt_val_L1_stored"], val_L1_at_epoch100="",
                               test_L1_whole=float(np.mean(ps["L1"])), test_L1_lookup_whole=float(np.mean(BT["results"]["gray_level_LUT"]["per_slice"]["L1"])), source=f"qc/dataset2_test_scores/seed{seed}_{kind}.json (epoch/val L1 from the score file)"))
for arm in ("gray_level_LUT", "mean_train_target"):
    ps = BT["results"][arm]["per_slice"]; ids = np.asarray(ps["ids"])
    for pooled_name, sel in [("pooled (both test blocks)", np.ones(len(ids), bool))] + [(f"axis-2 slices {lab}", (ids >= a) & (ids <= b)) for lab, (a, b) in BL2.items()]:
        add("ds003590 (T2w->Nissl RGB)", "held-out blocks of the single donor (within-donor)", "-", pooled_name, arm, "n/a (fit on training slices)", "", "", "", None, int(sel.sum()), 1 if pooled_name.startswith("axis") else 2, stats(ps, sel), "yes", "qc/dataset2_test_scores/baselines_test.json")
    for m in METRICS: check(f"ds003590 {arm} pooled {m} vs stored 'pooled'", float(np.mean(ps[m])), BT["results"][arm]["pooled"][m])
# exploratory extension (seed 20261111 only; epochs 200/500/1000 were the only extension checkpoints scored on test)
for ep in (200, 500, 1000):
    S = J(f"qc/dataset2_test_scores_ext/seed20261111_ep{ep}.json"); ps = S["per_slice"]; info = register_ckpt(S["ckpt_path"], S["ckpt_sha256"])
    add("ds003590 (T2w->Nissl RGB)", "held-out blocks of the single donor (within-donor)", "-", "pooled (both test blocks)", "pix2pix", f"extension ep{ep} (exploratory)", 20261111, ep, S["ckpt_path"], info, 92, 2, stats(ps, np.ones(92, bool)), "no",
        f"qc/dataset2_test_scores_ext/seed20261111_ep{ep}.json", int((np.asarray(ps["L1"]) < np.asarray(BT["results"]["gray_level_LUT"]["per_slice"]["L1"])).sum()))
    epoch_rows.append(dict(dataset="ds003590", unit="2 held-out blocks (92 slices)", run="seed 20261111 extension (exploratory)", item=f"extension checkpoint epoch {ep}", epoch=ep, val_L1_at_best="", val_L1_at_epoch100="",
                           test_L1_whole=float(np.mean(ps["L1"])), test_L1_lookup_whole=float(np.mean(BT["results"]["gray_level_LUT"]["per_slice"]["L1"])), source=f"qc/dataset2_test_scores_ext/seed20261111_ep{ep}.json"))
    check(f"ds003590 extension ep{ep} pooled L1 vs stored", float(np.mean(ps["L1"])), S["pooled"]["L1"])

# ------------------------------------------------------------------------------------------------------------------ Dataset #3 (Ahead)
SEEDS3, d3_seedmeans = (20261115, 20261116, 20261117), {}
SUM3 = J("outputs/dataset3/test_scores/SUMMARY.json")
for fold in ("A", "B"):
    BS = J(f"outputs/dataset3/test_scores/fold{fold}_baselines.json"); n = len(BS["ids"]); unit = f"donor {BS['test_donor']} (trained on {BS['train_donor']})"
    for arm in ("gray_level_LUT", "mean_train_target"):
        st = stats(BS["arms"][arm], np.ones(n, bool)); add("Ahead (R2*->thionin, 1 ch)", unit, fold, "whole", arm, "n/a (fit on training donor)", "", "", "", None, n, "-", st, "yes", f"outputs/dataset3/test_scores/fold{fold}_baselines.json")
        check(f"Ahead fold {fold} {arm} L1 vs SUMMARY.json", st["L1"][0], SUM3[fold]["baselines"][arm]["L1"])
    for kind in ("final", "best"):
        per = []
        for seed in SEEDS3:
            S = J(f"outputs/dataset3/test_scores/fold{fold}_seed{seed}_{kind}.json"); assert S["ids"] == BS["ids"]
            path = f"runs/dataset3_fold{fold}_seed{seed}/ckpt_{kind}.pt"; info = register_ckpt(path, S["ckpt_sha256"])
            hist = list(csv.DictReader(open(ROOT / f"runs/dataset3_fold{fold}_seed{seed}/history.csv"))); hb = min(hist, key=lambda r: float(r["val_L1"]))
            xcheck.append((f"Ahead fold {fold} seed {seed}: epoch of min val_L1 in history.csv ({hb['epoch']}) vs best checkpoint epoch ({S['epoch'] if kind == 'best' else 'n/a'})", kind == "final" or int(hb["epoch"]) == S["epoch"], ""))
            ps = S["arms"]["pix2pix"]; st = stats(ps, np.ones(n, bool)); per.append(st)
            below = int((np.asarray(ps["L1"]) < np.asarray(BS["arms"]["gray_level_LUT"]["L1"])).sum())
            add("Ahead (R2*->thionin, 1 ch)", unit, fold, "whole", "pix2pix", kind, seed, S["epoch"], path, info, n, "-", st, "yes" if kind == "final" else "no", f"outputs/dataset3/test_scores/fold{fold}_seed{seed}_{kind}.json", below)
            check(f"Ahead fold {fold} seed {seed} {kind} L1 vs SUMMARY.json", st["L1"][0], SUM3[fold]["runs"][f"{seed}_{kind}"]["L1"])
            epoch_rows.append(dict(dataset="Ahead", unit=unit, run=f"fold {fold} seed {seed}", item=f"{kind} checkpoint", epoch=S["epoch"], val_L1_at_best=float(hb["val_L1"]), val_L1_at_epoch100=float(hist[-1]["val_L1"]), test_L1_whole=st["L1"][0],
                                   test_L1_lookup_whole=float(np.mean(BS["arms"]["gray_level_LUT"]["L1"])), source=f"outputs/dataset3/test_scores/fold{fold}_seed{seed}_{kind}.json"))
        d3_seedmeans[(fold, kind)] = {m: float(np.mean([p[m][0] for p in per])) for m in METRICS}
    d3_seedmeans[(fold, "LUT")] = {m: stats(BS["arms"]["gray_level_LUT"], np.ones(n, bool))[m][0] for m in METRICS}
    d3_seedmeans[(fold, "mean")] = {m: stats(BS["arms"]["mean_train_target"], np.ones(n, bool))[m][0] for m in METRICS}

# ------------------------------------------------------------------------------------------------------------------ dataset-level aggregates (appended to the same table)
def agg_rows():
    out = []
    mk = lambda **kw: out.append(kw)
    # NextBrain: mean of donor means, protocol basis (primary) and all-whole basis (sensitivity)
    for basis, popsel in (("protocol basis (fold 4 excl. flagged; others whole)", PROTOCOL_POP), ("all whole", {k: "whole" for k in range(1, 6)})):
        for arm in ("pix2pix", "gray_level_LUT", "mean_train_target"):
            sel = [r for r in rows if r["dataset"].startswith("NextBrain") and r["method"] == ARM_LABEL[arm] and r["population"] == popsel[r["fold"]] and (arm != "pix2pix" or r["checkpoint_kind"] == "best")]
            # baselines are duplicated per checkpoint kind for fold 5; keep one per fold
            seen, uniq = set(), []
            for r in sel:
                if r["fold"] in seen: continue
                seen.add(r["fold"]); uniq.append(r)
            assert len(uniq) == 5, (arm, len(uniq))
            mk(dataset="NextBrain (MRI->H&E)", held_out_unit="5 held-out donors", fold="1-5", population=basis, method=ARM_LABEL[arm], checkpoint_kind="best" if arm == "pix2pix" else "n/a", seed="1234" if arm == "pix2pix" else "", epoch="",
               checkpoint_path="(per-fold best-validation checkpoints; see rows above)" if arm == "pix2pix" else "", checkpoint_sha256="", sha256_matches_score_file="", n_slices=sum(r["n_slices"] for r in uniq), n_blocks=sum(r["n_blocks"] for r in uniq),
               L1=np.mean([r["L1"] for r in uniq]), L1_sd="", SSIM=np.mean([r["SSIM"] for r in uniq]), SSIM_sd="", PSNR_dB=np.mean([r["PSNR_dB"] for r in uniq]), PSNR_sd="",
               n_slices_pix2pix_L1_below_lookup=(sum(r["n_slices_pix2pix_L1_below_lookup"] for r in uniq) if arm == "pix2pix" else ""), primary_per_protocol="yes" if basis.startswith("protocol") else "no",
               aggregation="unweighted mean of the 5 donor means (each donor counts once)", source="rows above")
    # ds003590: mean over the 3 seeds of the pooled value (final = primary, best = secondary)
    for kind in ("final", "best"):
        v = {m: float(np.mean([d2_pooled[(s, kind)][m][0] for s in SEEDS2])) for m in METRICS}
        mk(dataset="ds003590 (T2w->Nissl RGB)", held_out_unit="held-out blocks of the single donor (within-donor)", fold="-", population="pooled (both test blocks), mean over 3 seeds", method="Pix2Pix", checkpoint_kind=kind, seed="20261111/12/13", epoch=100 if kind == "final" else "best-val (differs by seed)",
           checkpoint_path="(3 checkpoints; see rows above)", checkpoint_sha256="", sha256_matches_score_file="", n_slices=92, n_blocks=2, L1=v["L1"], L1_sd="", SSIM=v["SSIM"], SSIM_sd="", PSNR_dB=v["PSNR"], PSNR_sd="",
           n_slices_pix2pix_L1_below_lookup="", primary_per_protocol="yes" if kind == "final" else "no", aggregation="mean over 3 seeds of the slice-weighted pooled value", source="rows above")
    # Ahead: mean over the 2 folds of the seed-mean
    for kind, label in (("final", "Pix2Pix"), ("best", "Pix2Pix"), ("LUT", ARM_LABEL["gray_level_LUT"]), ("mean", ARM_LABEL["mean_train_target"])):
        v = {m: float(np.mean([d3_seedmeans[(f, kind)][m] for f in ("A", "B")])) for m in METRICS}
        mk(dataset="Ahead (R2*->thionin, 1 ch)", held_out_unit="2 held-out donors (leave-one-donor-out)", fold="A+B", population="whole, mean of 2 donors (seed-mean within donor)", method=label, checkpoint_kind=(kind if kind in ("final", "best") else "n/a"),
           seed="20261115/16/17" if kind in ("final", "best") else "", epoch=100 if kind == "final" else ("best-val (differs by run)" if kind == "best" else ""), checkpoint_path="(6 checkpoints per kind; see rows above)" if kind in ("final", "best") else "", checkpoint_sha256="", sha256_matches_score_file="",
           n_slices=359 + 384, n_blocks="-", L1=v["L1"], L1_sd="", SSIM=v["SSIM"], SSIM_sd="", PSNR_dB=v["PSNR"], PSNR_sd="", n_slices_pix2pix_L1_below_lookup="", primary_per_protocol="yes" if kind in ("final", "LUT", "mean") else "no",
           aggregation="mean over the 2 donors of the mean over 3 seeds (baselines: mean over the 2 donors)", source="rows above")
    return out


rows.extend(agg_rows())

# ------------------------------------------------------------------------------------------------------------------ generalization matrix
def in_out_channels(path):
    import torch
    ck = torch.load(ROOT / path, map_location="cpu", weights_only=False); G = ck["G"]
    w = [k for k in G if k.endswith("weight") and G[k].ndim == 4]
    return int(G[w[0]].shape[1]), int(G[w[-1]].shape[1])  # first conv: in channels; last ConvTranspose2d weight is (in, out, k, k)


DS = {
    "NextBrain": dict(label="NextBrain (MRI->H&E)", ckpt="outputs/nextbrain_fold1_he/ckpt_best.pt", input="ex vivo MRI, contrast not stated in the repo files (UNVERIFIED), 8-bit gray, 0.1 mm histology grid resized per slice",
                      target="H&E stain, RGB", mm_px=None, mm_px_note="varies per block (long side resized to 256); not computed here [UNVERIFIED]", mask="MRI > 0"),
    "ds003590": dict(label="ds003590 (T2w->Nissl)", ckpt="runs/dataset2_seed20261111/ckpt_final.pt", input="T2w 7T, 0.5 mm (field strength by folder name only), resampled onto the Nissl slice",
                     target="Nissl stain, RGB", mm_px=round(0.25 * 448 / 256, 4), mm_px_note="0.25 mm x 448 / 256 (PROTOCOL_DATASET2.md numbers; not re-measured)", mask="Nissl > 0"),
    "Ahead": dict(label="Ahead (R2*->thionin)", ckpt="runs/dataset3_foldA_seed20261115/ckpt_final.pt", input="quantitative R2*, 7 T, MNI2009b 0.5 mm, per-donor normalised",
                  target="thionin (Nissl) stain, 1 channel", mm_px=round(0.5 * 394 / 256, 4), mm_px_note="0.5 mm x 394 / 256 (PROTOCOL_DATASET3.md numbers; not re-measured)", mask="thionin > 0"),
}
for k, d in DS.items(): d["in_ch"], d["out_ch"] = in_out_channels(d["ckpt"])  # read from the real checkpoints


def comparable(a, b):
    """Same input modality AND same target stain AND same output channels AND same effective resolution (mm per pixel on the 256 grid) AND same mask definition."""
    if a == b: return True, []
    A, B = DS[a], DS[b]; why = []
    if A["input"].split(",")[0] != B["input"].split(",")[0]: why.append(f"input modality differs ({A['input'].split(',')[0]} vs {B['input'].split(',')[0]})")
    if A["target"] != B["target"]: why.append(f"target differs ({A['target']} vs {B['target']})")
    if (A["in_ch"], A["out_ch"]) != (B["in_ch"], B["out_ch"]): why.append(f"channels differ (checkpoint {A['in_ch']}->{A['out_ch']} vs {B['in_ch']}->{B['out_ch']})")
    if A["mm_px"] is None or B["mm_px"] is None or A["mm_px"] != B["mm_px"]: why.append("effective resolution differs or is not established (mm/px on the 256 grid: %s vs %s)" % (A["mm_px"], B["mm_px"]))
    if A["mask"] != B["mask"]: why.append(f"evaluation mask differs ({A['mask']} vs {B['mask']})")
    return (not why), why


def agg_value(ds_key, method):
    for r in rows:
        if r["method"] != method or r["primary_per_protocol"] != "yes": continue
        if ds_key == "NextBrain" and r["dataset"].startswith("NextBrain") and r["fold"] == "1-5" and r["population"].startswith("protocol"): return r
        if ds_key == "ds003590" and r["dataset"].startswith("ds003590") and r["population"].startswith("pooled") and ("mean over 3 seeds" in r["population"] if method == "Pix2Pix" else True) and r["fold"] == "-": return r
        if ds_key == "Ahead" and r["dataset"].startswith("Ahead") and r["fold"] == "A+B": return r
    raise KeyError((ds_key, method))


def fmt(r): return f"L1 {r['L1']:.4f} | SSIM {r['SSIM']:.4f} | PSNR {r['PSNR_dB']:.2f} dB (n={r['n_slices']} slices)"


keys = list(DS)
matrix = []
for tr in keys:
    line = {"train dataset (row) \\ test dataset (column)": f"Pix2Pix trained on {DS[tr]['label']}"}
    for te in keys:
        ok, why = comparable(tr, te)
        line[DS[te]["label"]] = fmt(agg_value(te, "Pix2Pix")) if (ok and tr == te) else ("not comparable: " + "; ".join(why))
        if ok and tr != te: raise SystemExit("an off-diagonal pair passed the comparability rule; a cross-dataset checkpoint evaluation would be needed and was not run")
    matrix.append(line)
line = {"train dataset (row) \\ test dataset (column)": "Lookup baseline (gray-level LUT, non-ML; fit on each test dataset's own training split)"}
for te in keys: line[DS[te]["label"]] = fmt(agg_value(te, ARM_LABEL["gray_level_LUT"]))
matrix.append(line)

# ------------------------------------------------------------------------------------------------------------------ write
OUT.mkdir(exist_ok=True)  # the four output files are produced by this script; earlier versions of them are replaced
cols = list(rows[0]); w = csv.DictWriter(open(OUT / "eval_table.csv", "w", newline=""), fieldnames=cols)
w.writeheader()
for r in rows: w.writerow({k: (f"{v:.6f}" if isinstance(v, (float, np.floating)) else v) for k, v in r.items()})
ec = list(epoch_rows[0]); w = csv.DictWriter(open(OUT / "epoch_table.csv", "w", newline=""), fieldnames=ec)
w.writeheader()
for r in epoch_rows: w.writerow({k: (f"{v:.6f}" if isinstance(v, (float, np.floating)) else v) for k, v in r.items()})
mc = list(matrix[0]); w = csv.DictWriter(open(OUT / "generalization_matrix.csv", "w", newline=""), fieldnames=mc)
w.writeheader()
for r in matrix: w.writerow(r)

bad = [x for x in xcheck if not x[1]]
npass = len(xcheck) - len(bad)

# README
ck_tbl = ["| checkpoint file | SHA-256 | equals hash in score file | listed in LOCK_HASHES.txt |", "|---|---|---|---|"]
for p, i in ckpts.items(): ck_tbl.append(f"| `{p}` | `{i['sha256']}` | {i['matches_score_file']} | {i['in_LOCK_HASHES']} |")
cell_tbl = ["| matrix cell | checkpoint(s) behind the number | aggregation |", "|---|---|---|",
            "| Pix2Pix NextBrain x NextBrain | `outputs/nextbrain_fold{1..5}_he/ckpt_best.pt` (best-validation; epochs 53, 3, 3, 4, 17); fold 5 = `outputs/nextbrain_fold5_he/ckpt_best.pt` | unweighted mean of 5 donor means, protocol basis (fold 4 excluding its 38 flagged records; folds 1-3 and 5 whole) |",
            "| Pix2Pix ds003590 x ds003590 | `runs/dataset2_seed{20261111,20261112,20261113}/ckpt_final.pt` (epoch 100) | mean over 3 seeds of the slice-weighted pooled value over the 2 held-out blocks (92 slices) |",
            "| Pix2Pix Ahead x Ahead | `runs/dataset3_fold{A,B}_seed{20261115,20261116,20261117}/ckpt_final.pt` (epoch 100) | mean over 2 held-out donors of the mean over 3 seeds |",
            "| Lookup x each dataset | no checkpoint (fit on that dataset's training split only) | same aggregation as the Pix2Pix cell of that dataset |"]
mx_tbl = ["| " + " | ".join(mc) + " |", "|" + "---|" * len(mc)] + ["| " + " | ".join(r[c] for c in mc) + " |" for r in matrix]
desc_tbl = ["| dataset | input | target | generator channels (read from the checkpoint) | mm per pixel on the 256 grid | mask |", "|---|---|---|---|---|---|"]
for k, d in DS.items(): desc_tbl.append(f"| {d['label']} | {d['input']} | {d['target']} | {d['in_ch']} -> {d['out_ch']} | {d['mm_px'] if d['mm_px'] is not None else 'n/a'} ({d['mm_px_note']}) | {d['mask']} |")
readme = f"""# README_eval: metric definitions, checkpoints per cell, comparability

Retrospective multi-dataset evaluation. Descriptive only; no significance claims; no clinical validation. Generated by `eval_all.py` (repo root); nothing here was typed by hand except this template.

## What `eval_all.py` did and did not do
- **No retraining, no new inference, no split change.** The per-slice test scores it reads were written once by the dataset scorers for the existing checkpoints (once-only `.scored_*` / `test_eval_STARTED*` sentinels). Running the checkpoints on the test slices again would be an additional test look, so it was not done. The script re-aggregates those per-slice values and re-hashes the checkpoint files.
- Cross-checks run: {len(xcheck)}; passed: {npass}; failed: {len(bad)}. {'Failures: ' + '; '.join(x[0] for x in bad) if bad else 'Every recomputed aggregate equals the stored aggregate (tolerance 1e-9) and every checkpoint file hash equals the hash in its score file.'}
- Held-out unit differs by dataset: NextBrain = 5 held-out donors (leave-one-donor-out); Ahead = 2 held-out donors; **ds003590 = one donor only, so its held-out units are 2 contiguous test blocks of the same donor (within-donor, not held-out patients, not generalizable)**.

## Metric definitions (identical in every dataset scorer; read from `run_lopo.slice_metrics`, `scripts/dataset2_common.slice_metrics`, `scripts/dataset3_common.slice_metrics`)
All images are on a 256 x 256 grid, intensities in [0, 1]. Per slice, over the evaluation mask (pixels where the mask is true; the mask is MRI > 0 for NextBrain, i.e. derived from the model input, and target > 0 for ds003590 and Ahead, which the predictor never sees):
- **L1** = mean |prediction - target| over masked pixels (and over the 3 channels for RGB targets). Lower is better.
- **SSIM** = `skimage.metrics.structural_similarity`, `data_range=1.0`, default 7 x 7 uniform window (K1 0.01, K2 0.03), `full=True`; RGB uses `channel_axis=2` and the map is averaged over channels, then over masked pixels. The map is computed on the whole 256 x 256 image and only then averaged over the mask. Higher is better.
- **PSNR (dB)** = 10 log10(1 / MSE_masked), MSE over the same masked pixels. Higher is better.
- Cell value = mean over slices; SD = SD over slices (ddof 1). Aggregates across donors, folds or seeds are stated in the `aggregation` column. **Absolute values are not comparable across datasets** (different masks, stains, channels); compare each dataset only with its own lookup and mean-image rows.
- **Lookup** = non-ML gray-level pixel-value matching: the mean training target value per integer input gray level (256 levels, linear interpolation over unseen levels), fit on the training split only, applied as `lut[input]`. **Mean image** = pixelwise mean of the training targets.
- `n_slices_pix2pix_L1_below_lookup` = number of test slices where that Pix2Pix row's per-slice L1 is lower than the lookup's on the same slice (a count, not a test).

## Primary checkpoint per dataset (as fixed in each protocol before scoring)
- NextBrain: best-validation checkpoint per fold (`primary_per_protocol = yes`); fold 5 final-epoch checkpoint is a secondary row. Population: each fold follows its governing document (`BASIS_NOTE.md`): folds 1-3 whole, fold 4 excluding the 38 flagged records of block P85-18/28, fold 5 whole (1,077 slices). The other population is also in the table (`primary_per_protocol = no`) as a sensitivity row; only the fold 5 whole-test best-validation comparison against the lookup is confirmatory.
- ds003590 and Ahead: final-epoch (epoch 100) checkpoints are primary, best-validation checkpoints secondary. Extension checkpoints (seed 20261111, epochs 200 / 500 / 1000) are exploratory; epochs 300-900 were hashed but never scored on test.

## Exact checkpoint used per matrix cell
{chr(10).join(cell_tbl)}

## Cross-dataset generalization matrix (`generalization_matrix.csv`)
A pair (train dataset, test dataset) gets a number only if the two datasets match on input modality, target stain, generator channels, effective resolution on the 256 grid and mask definition. Off-diagonal pairs are written "not comparable" with the reason; no number is forced. No cross-dataset inference was run.

{chr(10).join(desc_tbl)}

{chr(10).join(mx_tbl)}

Why every off-diagonal cell fails: the three datasets differ in input contrast (MRI, T2w, R2*) and target stain (H&E, Nissl RGB, thionin one channel); Ahead's generator is 1 -> 1 channel while the other two are 1 -> 3. Resolution and masks also differ. The NextBrain effective resolution is not established in the repo files ([UNVERIFIED]); the other two are derived from the protocol numbers and were not re-measured.

## Epoch analysis
`results/epoch_table.csv`: best-validation epoch and validation L1 per run, test L1 for the best / final checkpoints (NextBrain fold 5, ds003590, Ahead), and the exploratory ds003590 extension (epochs 100 / 200 / 500 / 1000). No epoch was selected on test scores.

## Checkpoint hashes
{chr(10).join(ck_tbl)}

## Not verified here
Sectioning axis (ds003590, Ahead), registration accuracy (ds003590, Ahead), R2* units, NextBrain MRI contrast and effective resolution, and whether the post hoc per-slice NextBrain baselines (`outputs/recompute_baselines/`, `outputs/nextbrain_fold3_he/baseline_per_slice.json`) equal the baselines of the original scoring beyond the check against `results_consolidated.csv` made here.
"""
(OUT / "README_eval.md").write_text(readme)
print(f"rows {len(rows)}, epoch rows {len(epoch_rows)}; cross-checks {npass}/{len(xcheck)} pass")
for x in bad: print("FAIL", x)
sys.exit(1 if bad else 0)
