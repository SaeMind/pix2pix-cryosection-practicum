"""Dataset #3 scorer (R2* -> thionin): the only script that may load a test donor's thionin target. Modes:
  --split val      validation check, NO test data: re-scores every checkpoint on the training donor's validation block and compares with the logged validation values (runs/*/history.csv at
                   the checkpoint's epoch) and the validation baselines (qc/dataset3_val_baselines_fold{A,B}.json). Writes outputs/dataset3/score_val_check.json.
  --split test     scores the test donor ONCE per checkpoint (12 evaluations: fold A tests 15-2017, fold B tests 12-2017; seeds 20261115-17; ckpt_final primary, ckpt_best secondary), plus the lookup
                   and mean-image baselines fitted on the training donor's train slices. Once-only sentinels (written BEFORE the evaluation; an existing sentinel aborts that fold, nothing is re-run):
                   outputs/dataset3/test_scores/test_targets_loaded_fold{X}.STARTED (the test thionin is read once per fold) and one STARTED file per evaluation. A crashed evaluation is logged in
                   DEVIATIONS_DATASET3.md by hand and is not re-run.
  --split summary  reads the stored test score JSONs only (no data loaded) and writes outputs/dataset3/test_scores/SUMMARY.{md,json}. Descriptive only: no bootstrap, no interval, no seed selection.
Every checkpoint's SHA-256 is verified against LOCK_HASHES.txt before it is loaded. Test thionin is normalized with the TRAINING donor's locked constant (0 .. thionin_high_p99.5), resized as the training
targets were; mask = thionin > 0 on the 256 x 256 grid; a test slice whose resized mask is empty is excluded from every arm and listed. Retrospective multi-dataset evaluation; registration, the sectioning axis
and the R2* units are UNVERIFIED.
usage: nice -n 19 pix2pix_env/bin/python -I scripts/dataset3_score_test.py --split val|test|summary"""
import argparse, csv, hashlib, json, sys, time
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT / "scripts")); sys.path.insert(0, str(ROOT))
SEEDS = (20261115, 20261116, 20261117); CKPTS = ("final", "best"); FOLDS = ("A", "B"); OUT = ROOT / "outputs/dataset3/test_scores"
now = lambda: time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def lock_hashes():
    out = {}
    for ln in (ROOT / "LOCK_HASHES.txt").read_text().splitlines():
        p = ln.split(None, 1)
        if len(p) == 2 and len(p[0]) == 64 and not ln.startswith("#"): out[p[1].strip()] = p[0]
    return out


def load_G(path, cfg, dev):
    import torch
    from models import networks
    rel = str(Path(path).relative_to(ROOT)); want = lock_hashes().get(rel)
    if want is None or sha(path) != want: sys.exit(f"{rel}: SHA-256 missing from or different from LOCK_HASHES.txt; refusing to load")
    ck = torch.load(path, map_location=dev, weights_only=False)
    G = networks.define_G(cfg["input_nc"], cfg["output_nc"], cfg["ngf"], cfg["netG"], cfg["norm"], cfg["use_dropout"]); G.load_state_dict(ck["G"]); G.to(dev).eval()
    return G, ck


def predict(G, A, dev):
    import torch
    out = []
    with torch.no_grad():
        for a in A:
            t = torch.from_numpy(a)[None, None].float().div(127.5).sub(1).to(dev)
            out.append(((G(t)[0, 0] + 1) / 2).clamp(0, 1).cpu().numpy().astype(np.float32))
    return out


def metrics_for(preds, B):
    from dataset3_common import slice_metrics
    r = {"L1": [], "SSIM": [], "PSNR": [], "L1_full": []}
    for pr, b in zip(preds, B):
        for k, x in zip(("L1", "SSIM", "PSNR", "L1_full"), slice_metrics(pr, b.astype(np.float32) / 255.0, b > 0)): r[k].append(x)
    return r


def get_device(a):
    import torch
    return torch.device(a.device) if a.device else torch.device("cuda" if torch.cuda.is_available() else "mps" if torch.backends.mps.is_available() else "cpu")


def run_val(a):
    from dataset3_common import Dataset3Fold, fit_baselines
    cfg = json.load(open(ROOT / "configs/dataset3_pix2pix_1ch.json")); dev = get_device(a); res = {"mode": "val", "device": str(dev), "folds": {}}; ok = True
    for fold in FOLDS:
        F = Dataset3Fold(fold, data_dir=a.data_dir, repo_root=str(ROOT)); tr_ids, trA, trB = F.arrays("train"); va_ids, vaA, vaB = F.arrays("val"); mean_img, lut = fit_baselines(trA, trB)
        bl = json.load(open(ROOT / f"qc/dataset3_val_baselines_fold{fold}.json"))["summary"]; fr = {"baselines": {}, "checkpoints": {}}
        for name, pr in (("mean_train_target", [mean_img] * len(vaA)), ("gray_level_LUT", [lut[x] for x in vaA])):
            m = metrics_for(pr, vaB); d = {k: abs(float(np.mean(m[k])) - bl[name][k]["mean"]) for k in ("L1", "SSIM", "PSNR", "L1_full")}; good = max(d.values()) < 5e-6; ok &= good
            fr["baselines"][name] = {"L1": float(np.mean(m["L1"])), "max_abs_diff_vs_qc_json": max(d.values()), "pass": good}
        for s in SEEDS:
            h = list(csv.DictReader(open(ROOT / f"runs/dataset3_fold{fold}_seed{s}/history.csv")))
            for c in CKPTS:
                G, ck = load_G(ROOT / f"runs/dataset3_fold{fold}_seed{s}/ckpt_{c}.pt", cfg, dev); row = h[ck["epoch"] - 1]; assert int(row["epoch"]) == ck["epoch"]
                m = metrics_for(predict(G, vaA, dev), vaB); mean = {k: float(np.mean(v)) for k, v in m.items()}
                d = {"L1": abs(mean["L1"] - float(row["val_L1"])), "SSIM": abs(mean["SSIM"] - float(row["val_SSIM"])), "PSNR": abs(mean["PSNR"] - float(row["val_PSNR"])), "L1_full": abs(mean["L1_full"] - float(row["val_L1_full"]))}
                good = d["L1"] < 1.5e-5 and d["SSIM"] < 1.5e-5 and d["PSNR"] < 1e-3 and d["L1_full"] < 1.5e-5; ok &= good
                fr["checkpoints"][f"seed{s}_{c}"] = {"epoch": ck["epoch"], "rescored_val_L1": mean["L1"], "logged_val_L1": float(row["val_L1"]), "abs_diff": d, "pass": good}
                print(f"{now()} fold {fold} seed {s} {c}: epoch {ck['epoch']} rescored val L1 {mean['L1']:.6f} logged {float(row['val_L1']):.6f} max diff {max(d.values()):.2e} {'PASS' if good else 'FAIL'}", flush=True)
        for n, v in fr["baselines"].items(): print(f"{now()} fold {fold} {n}: val L1 {v['L1']:.4f} {'PASS' if v['pass'] else 'FAIL'}", flush=True)
        res["folds"][fold] = fr
    res["all_pass"] = bool(ok); (ROOT / "outputs/dataset3").mkdir(parents=True, exist_ok=True); (ROOT / "outputs/dataset3/score_val_check.json").write_text(json.dumps(res, indent=1)); print(f"{now()} validation check all_pass={ok}")
    sys.exit(0 if ok else 5)


def run_test(a):
    from dataset3_common import Dataset3Fold, fit_baselines
    from mpbench import dataset3_io as io
    cfg = json.load(open(ROOT / "configs/dataset3_pix2pix_1ch.json")); dev = get_device(a); OUT.mkdir(parents=True, exist_ok=True)
    for fold in FOLDS:
        loaded = OUT / f"test_targets_loaded_fold{fold}.STARTED"
        if loaded.exists() or any(OUT.glob(f"fold{fold}_*.STARTED")): print(f"fold {fold}: a sentinel exists; not re-running (log a deviation if it crashed)"); continue
        F = Dataset3Fold(fold, data_dir=a.data_dir, repo_root=str(ROOT)); tr_ids, trA, trB = F.arrays("train"); mean_img, lut = fit_baselines(trA, trB); te_ids, tA = F.test_inputs()
        loaded.write_text(f"{now()} fold {fold}: test donor {F.test_donor} thionin read once\n")
        vol = io.Dataset3Volume(a.data_dir, F.test_donor, "thionin"); tB = np.stack([io.to_grid(io.normalize(vol.slice(k), 0.0, F.t_high)) for k in F.test_slices]); del vol
        keep = [i for i in range(len(te_ids)) if (tB[i] > 0).any()]; excl = [te_ids[i] for i in range(len(te_ids)) if i not in keep]; ids = [te_ids[i] for i in keep]; tA, tB = tA[keep], tB[keep]
        print(f"{now()} fold {fold}: test donor {F.test_donor}, {len(ids)} slices scored; skipped empty R2* {[s for s in F.skipped if s[0]=='test']}; excluded empty thionin mask {excl}", flush=True)
        shift = {"train_donor": F.train_donor, "test_donor": F.test_donor, "r2star_train_donor_p1_p99_5": list(F.r2_train), "r2star_test_donor_p1_p99_5": list(F.r2_test)}
        for nm, X, Bm in (("train_donor_train_slices", trA, trB), ("test_donor_test_slices", tA, tB)):
            shift[nm] = {"median_normalized_R2star_nonzero_pixels": float(np.median(X[X > 0]) / 255.0), "median_normalized_R2star_in_thionin_mask": float(np.median(X[Bm > 0]) / 255.0), "median_thionin_in_mask": float(np.median(Bm[Bm > 0]) / 255.0)}
        evals = [("baselines", None, None)] + [(f"seed{s}_{c}", s, c) for s in SEEDS for c in CKPTS]
        for name, s, c in evals:
            sent = OUT / f"fold{fold}_{name}.STARTED"; sent.write_text(f"{now()} fold {fold} {name} test evaluation started\n")
            if s is None:
                per = {"mean_train_target": metrics_for([mean_img] * len(tA), tB), "gray_level_LUT": metrics_for([lut[x] for x in tA], tB)}; rec = {"arms": per}
            else:
                G, ck = load_G(ROOT / f"runs/dataset3_fold{fold}_seed{s}/ckpt_{c}.pt", cfg, dev); rec = {"seed": s, "checkpoint": c, "epoch": ck["epoch"], "ckpt_sha256": sha(ROOT / f"runs/dataset3_fold{fold}_seed{s}/ckpt_{c}.pt"), "arms": {"pix2pix": metrics_for(predict(G, tA, dev), tB)}}
            rec.update(fold=fold, train_donor=F.train_donor, test_donor=F.test_donor, ids=ids, excluded_empty_mask=excl, shift=shift, scored_at=now())
            (OUT / f"fold{fold}_{name}.json").write_text(json.dumps(rec)); print(f"{now()} fold {fold} {name} scored: " + ", ".join(f"{k} L1 {np.mean(v['L1']):.4f}" for k, v in rec["arms"].items()), flush=True)
    print(f"{now()} test scoring finished")


def run_summary(a):
    L = ["# Dataset #3 test scoring (R2* to thionin), descriptive only", "",
         "Retrospective multi-dataset evaluation; two donors, leave-one-donor-out, 3 seeds per fold. No bootstrap, no interval, no seed selection, no significance claim, no clinical validation. Final epoch (100) is the primary checkpoint, best-validation is secondary. Mask = thionin > 0 on the 256 x 256 grid. Registration, the sectioning axis and R2* units are UNVERIFIED. `n below lookup` = test slices where Pix2Pix L1 < lookup L1.", ""]
    allj = {}
    for fold in FOLDS:
        fb = OUT / f"fold{fold}_baselines.json"
        if not fb.exists(): L.append(f"fold {fold}: baselines not scored"); continue
        B = json.load(open(fb)); lut = np.array(B["arms"]["gray_level_LUT"]["L1"]); n = len(lut); allj[fold] = {"baselines": {k: {m: float(np.mean(v[m])) for m in ("L1", "SSIM", "PSNR", "L1_full")} for k, v in B["arms"].items()}, "runs": {}, "shift": B["shift"], "n": n}
        L += [f"## Fold {fold}: trained on {B['train_donor']}, tested on {B['test_donor']} ({n} slices; excluded for empty mask: {B['excluded_empty_mask'] or 'none'})", "", "| arm | seed | checkpoint | L1 | SSIM | PSNR (dB) | n below lookup |", "|---|---|---|---|---|---|---|"]
        for k, v in allj[fold]["baselines"].items(): L.append(f"| {k} | - | - | {v['L1']:.4f} | {v['SSIM']:.4f} | {v['PSNR']:.2f} | - |")
        for s in SEEDS:
            for c in CKPTS:
                p = OUT / f"fold{fold}_seed{s}_{c}.json"
                if not p.exists(): L.append(f"| Pix2Pix | {s} | {c} | not scored | | | |"); continue
                r = json.load(open(p))["arms"]["pix2pix"]; nb = int((np.array(r["L1"]) < lut).sum()); v = {m: float(np.mean(r[m])) for m in ("L1", "SSIM", "PSNR", "L1_full")}; v["n_below_lookup"] = nb; allj[fold]["runs"][f"{s}_{c}"] = v
                L.append(f"| Pix2Pix | {s} | {c}{' (primary)' if c == 'final' else ' (secondary)'} | {v['L1']:.4f} | {v['SSIM']:.4f} | {v['PSNR']:.2f} | {nb} / {n} |")
        sh = B["shift"]; L += ["", f"Input-distribution shift (R2* normalized per donor to [0,1]; median): training donor {sh['train_donor']} train slices {sh['train_donor_train_slices']['median_normalized_R2star_nonzero_pixels']:.4f} (nonzero pixels) / {sh['train_donor_train_slices']['median_normalized_R2star_in_thionin_mask']:.4f} (thionin mask); test donor {sh['test_donor']} test slices {sh['test_donor_test_slices']['median_normalized_R2star_nonzero_pixels']:.4f} / {sh['test_donor_test_slices']['median_normalized_R2star_in_thionin_mask']:.4f}. Median normalized thionin in mask: train {sh['train_donor_train_slices']['median_thionin_in_mask']:.4f}, test {sh['test_donor_test_slices']['median_thionin_in_mask']:.4f}.", ""]
    (OUT / "SUMMARY.md").write_text("\n".join(L) + "\n"); (OUT / "SUMMARY.json").write_text(json.dumps(allj, indent=1)); print("\n".join(L))


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--split", required=True, choices=["val", "test", "summary"]); ap.add_argument("--data-dir", default="~/practicum_data/ahead"); ap.add_argument("--device", default=None); a = ap.parse_args()
    {"val": run_val, "test": run_test, "summary": run_summary}[a.split](a)
