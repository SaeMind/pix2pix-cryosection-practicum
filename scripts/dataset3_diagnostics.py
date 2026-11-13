"""Dataset #3 exploratory diagnostics (PROTOCOL_DATASET3_ADDENDUM2_EXPLORATORY.md): a SECOND test look, declared as such. Changes no reported result; selects no seed or checkpoint.
For each fold it reads the test donor's thionin once (sentinel first), runs a second inference pass of the same 12 checkpoints (SHA-256 checked against LOCK_HASHES.txt by the scorer's loader) with the same frozen
preprocessing, and computes per arm (12 Pix2Pix checkpoints, gray-level lookup, mean image):
  (a) mean per-slice Pearson r over the mask; (b) L1 after ONE global least-squares affine map y ~ a*p + b per test donor, fitted on the pooled masked pixels of all that donor's test slices (oracle: uses the test target;
  no clipping), plus the uncalibrated L1 recomputed here and compared with the stored first-pass value (tolerance 1e-4 on the mean; a disagreement is reported, not fixed).
It also draws the fixed-position panels (rows at round(q*(n-1)), q = .25/.5/.75) from the final-epoch checkpoints. Outputs in outputs/dataset3/diagnostics/. Once-only sentinels: an existing sentinel aborts that fold.
usage: nice -n 19 pix2pix_env/bin/python -I -W ignore scripts/dataset3_diagnostics.py"""
import argparse, json, sys, time
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT / "scripts")); sys.path.insert(0, str(ROOT))
import dataset3_score_test as sc   # the hashed first-pass scorer: imported for load_G / predict / get_device only (its run_* functions are not called)
from dataset3_common import Dataset3Fold, fit_baselines
from mpbench import dataset3_io as io

OUT = ROOT / "outputs/dataset3/diagnostics"; SEEDS, CKPTS, FOLDS = sc.SEEDS, sc.CKPTS, sc.FOLDS; now = sc.now
LEGEND = "Lookup = non-ML gray-level pixel-value matching from the training donor"; CAPTION = "Display window only; exploratory; fixed-position slices."


def pearson(p, t):
    p, t = p.astype(np.float64), t.astype(np.float64)
    if p.std() == 0 or t.std() == 0: return float("nan")
    return float(np.corrcoef(p, t)[0, 1])


def arm_stats(preds, B, stored_l1):
    masks = [b > 0 for b in B]; tg = [b.astype(np.float32) / 255.0 for b in B]
    P = np.concatenate([p[m].astype(np.float64) for p, m in zip(preds, masks)]); T = np.concatenate([t[m].astype(np.float64) for t, m in zip(tg, masks)])
    a = float(np.cov(P, T, bias=True)[0, 1] / P.var()) if P.var() > 0 else 0.0; b0 = float(T.mean() - a * P.mean())
    l1 = [float(np.abs(p[m] - t[m]).mean()) for p, t, m in zip(preds, tg, masks)]; l1c = [float(np.abs(a * p[m] + b0 - t[m]).mean()) for p, t, m in zip(preds, tg, masks)]
    r = [pearson(p[m], t[m]) for p, t, m in zip(preds, tg, masks)]; nn = int(np.isnan(r).sum())
    return {"mean_pearson_r": float(np.nanmean(r)), "n_slices_without_r": nn, "affine_a": a, "affine_b": b0, "L1_uncalibrated_recomputed": float(np.mean(l1)), "L1_uncalibrated_stored_first_pass": float(np.mean(stored_l1)),
            "abs_diff_recomputed_vs_stored": abs(float(np.mean(l1)) - float(np.mean(stored_l1))), "L1_calibrated_oracle": float(np.mean(l1c)), "per_slice_r": r}


def pct(x, m, lo=1, hi=99): v = x[m]; return float(np.percentile(v, lo)), float(np.percentile(v, hi))


def panel(fold, ids, tA, tB, finals, lut_pred, train_donor, test_donor):
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    n = len(ids); rows = [int(round(q * (n - 1))) for q in (0.25, 0.5, 0.75)]; cols = ["Input R2*"] + [f"Pix2Pix final seed {s}" for s in SEEDS] + ["Lookup", "Target", f"Error of seed {SEEDS[0]}"]
    fig, ax = plt.subplots(3, 7, figsize=(17.5, 8.6))
    for ri, k in enumerate(rows):
        t = tB[k].astype(np.float32) / 255.0; m = tB[k] > 0; lo, hi = pct(t, m); ilo, ihi = pct(tA[k].astype(np.float32), m)
        ims = [(tA[k].astype(np.float32), ilo, ihi)] + [(finals[s][k], lo, hi) for s in SEEDS] + [(lut_pred[k], lo, hi), (t, lo, hi), (np.abs(finals[SEEDS[0]][k] - t), 0.0, hi - lo)]
        for ci, (im, vmin, vmax) in enumerate(ims):
            a = ax[ri, ci]; a.imshow(im, cmap="gray", vmin=vmin, vmax=vmax); a.set_xticks([]); a.set_yticks([])
            if ri == 0: a.set_title(cols[ci], fontsize=9)
        ax[ri, 0].set_ylabel(f"{ids[k]}\n(position {int(round([.25, .5, .75][ri] * 100))}%)", fontsize=8)
    fig.suptitle(f"Fold {fold}: trained on {train_donor}, tested on {test_donor}", fontsize=11)
    fig.text(0.5, 0.035, LEGEND, ha="center", fontsize=9); fig.text(0.5, 0.01, CAPTION, ha="center", fontsize=9); fig.subplots_adjust(left=0.05, right=0.99, top=0.92, bottom=0.08, wspace=0.03, hspace=0.05)
    fig.savefig(OUT / f"panel_dataset3_fold{fold}.png", dpi=130); plt.close(fig); return [ids[k] for k in rows]


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--data-dir", default="~/practicum_data/ahead"); ap.add_argument("--device", default=None); a = ap.parse_args()
    cfg = json.load(open(ROOT / "configs/dataset3_pix2pix_1ch.json")); dev = sc.get_device(a); OUT.mkdir(parents=True, exist_ok=True); allres = {}
    for fold in FOLDS:
        loaded = OUT / f"second_look_targets_fold{fold}.STARTED"
        if loaded.exists() or any(OUT.glob(f"fold{fold}_*.STARTED")): print(f"fold {fold}: a sentinel exists; not re-running (log a deviation if it crashed)"); continue
        F = Dataset3Fold(fold, data_dir=a.data_dir, repo_root=str(ROOT)); tr_ids, trA, trB = F.arrays("train"); mean_img, lut = fit_baselines(trA, trB); te_ids, tA = F.test_inputs()
        loaded.write_text(f"{now()} fold {fold}: SECOND test look, test donor {F.test_donor} thionin read again (once)\n")
        vol = io.Dataset3Volume(a.data_dir, F.test_donor, "thionin"); tB = np.stack([io.to_grid(io.normalize(vol.slice(k), 0.0, F.t_high)) for k in F.test_slices]); del vol
        base = json.load(open(ROOT / f"outputs/dataset3/test_scores/fold{fold}_baselines.json")); ids = base["ids"]; keep = [i for i, x in enumerate(te_ids) if x in set(ids)]
        assert [te_ids[i] for i in keep] == ids; tA, tB = tA[keep], tB[keep]; print(f"{now()} fold {fold}: {len(ids)} test slices (second look)", flush=True)
        res = {"fold": fold, "train_donor": F.train_donor, "test_donor": F.test_donor, "n_slices": len(ids), "arms": {}}; finals = {}; lut_pred = [lut[x] for x in tA]
        arms = [("mean_train_target", None, None), ("gray_level_LUT", None, None)] + [(f"seed{s}_{c}", s, c) for s in SEEDS for c in CKPTS]
        for name, s, c in arms:
            (OUT / f"fold{fold}_{name}.STARTED").write_text(f"{now()} fold {fold} {name} diagnostics started\n")
            if s is None: preds = [mean_img] * len(tA) if name == "mean_train_target" else lut_pred; stored = base["arms"][name]["L1"]
            else:
                G, ck = sc.load_G(ROOT / f"runs/dataset3_fold{fold}_seed{s}/ckpt_{c}.pt", cfg, dev); preds = sc.predict(G, tA, dev); stored = json.load(open(ROOT / f"outputs/dataset3/test_scores/fold{fold}_{name}.json"))["arms"]["pix2pix"]["L1"]
                if c == "final": finals[s] = preds
            st = arm_stats(preds, tB, stored); res["arms"][name] = st
            print(f"{now()} fold {fold} {name}: mean r {st['mean_pearson_r']:.4f} L1 {st['L1_uncalibrated_recomputed']:.4f} (stored {st['L1_uncalibrated_stored_first_pass']:.4f}) calibrated L1 {st['L1_calibrated_oracle']:.4f} (a {st['affine_a']:.3f}, b {st['affine_b']:.3f})", flush=True)
        res["panel_rows"] = panel(fold, ids, tA, tB, finals, lut_pred, F.train_donor, F.test_donor); allres[fold] = res; (OUT / f"diagnostics_fold{fold}.json").write_text(json.dumps(res))
    summ = json.load(open(ROOT / "outputs/dataset3/test_scores/SUMMARY.json")); L = ["# Dataset #3 exploratory diagnostics (second test look; oracle calibration), descriptive only", "",
        "Retrospective multi-dataset evaluation; exploratory, declared in `PROTOCOL_DATASET3_ADDENDUM2_EXPLORATORY.md`; changes no reported result, selects no seed or checkpoint; no interval, no significance claim. Calibrated L1 uses a single global affine map per test donor fitted on that donor's test target (an oracle diagnostic, not attainable at deployment). Uncalibrated L1 is the first-pass value from `SUMMARY.md`; the recomputed value is in the JSON. Mean r = mean per-slice Pearson r over the mask.", ""]
    for fold, res in allres.items():
        L += [f"## Fold {fold}: trained on {res['train_donor']}, tested on {res['test_donor']} ({res['n_slices']} slices)", "", "| arm | seed | checkpoint | mean per-slice r | L1 (SUMMARY.md) | calibrated L1 (oracle) | affine a, b | recomputed-vs-stored L1 diff |", "|---|---|---|---|---|---|---|---|"]
        for name, st in res["arms"].items():
            if name.startswith("seed"): sd, ck = name[4:].split("_"); un = summ[fold]["runs"][f"{sd}_{ck}"]["L1"]; tag = f"| Pix2Pix | {sd} | {ck} |"
            else: un = summ[fold]["baselines"][name]["L1"]; tag = f"| {name} | - | - |"
            L.append(f"{tag} {st['mean_pearson_r']:.4f} | {un:.4f} | {st['L1_calibrated_oracle']:.4f} | {st['affine_a']:.3f}, {st['affine_b']:.3f} | {st['abs_diff_recomputed_vs_stored']:.1e} |")
        L += ["", f"Panel rows (fixed positions 25/50/75%): {', '.join(res['panel_rows'])}. Error column = absolute error over the whole grid, scale 0 to the width of the display window.", ""]
    (OUT / "DIAGNOSTICS.md").write_text("\n".join(L) + "\n"); print("\n".join(L)); print(f"{now()} diagnostics finished")


if __name__ == "__main__":
    main()
