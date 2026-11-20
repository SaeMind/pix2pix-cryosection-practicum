#!/usr/bin/env python3
"""Builds paper/2d_sections.md. Every result number in the output is read from a result file by this script (no typed-in results); narrative claims such as "lower than the lookup" are asserted against the data before the text is written (the script stops if one is false). Dataset descriptors (sizes, voxel sizes, licences) are quoted from the protocol and sheet files named in the text.
Run from the repo root after eval_all.py:   pix2pix_env/bin/python -I paper/build_2d_sections.py
Inputs: results/{eval_table,epoch_table,generalization_matrix}.csv, results/README_eval.md, outputs/closeout/average_row_protocol_basis.json,
outputs/closeout/diagnostics/*.csv, outputs/dataset3/diagnostics/diagnostics_fold{A,B}.json, outputs/dataset3/test_scores/fold{A,B}_baselines.json,
outputs/nextbrain_fold5_he/score_best.json, outputs/nextbrain_analysis_addendum2.md, outputs/nextbrain_fold*_he/train.log, configs/*.json, splits/*.json."""
import csv, json, re
from pathlib import Path
import numpy as np

R = Path(__file__).resolve().parents[1]
rd = lambda p: list(csv.DictReader(open(R / p)))
J = lambda p: json.load(open(R / p))
E, EP = rd("results/eval_table.csv"), rd("results/epoch_table.csv")
PB = J("outputs/closeout/average_row_protocol_basis.json")["bases"]["protocol"]
S5 = J("outputs/nextbrain_fold5_he/score_best.json")["primary_endpoint"]["result"]
cfg = J("configs/nextbrain_fold5_he.json")
sp2, sp3 = J("splits/dataset2_split.json"), J("splits/dataset3_split.json")
f4 = lambda x: f"{float(x):.4f}"; f2 = lambda x: f"{float(x):.2f}"
POP = {1: "whole", 2: "whole", 3: "whole", 4: "excl_flagged", 5: "whole"}


def get(ds, fold, pop, method, kind=None, seed=None):
    for r in E:
        if r["dataset"].startswith(ds) and r["fold"] == str(fold) and r["population"] == pop and r["method"] == method and (kind is None or r["checkpoint_kind"] == kind) and (seed is None or r["seed"] == str(seed)):
            return r
    raise KeyError((ds, fold, pop, method, kind, seed))


def agg(ds, method, kind=None, fold=None, popstart=""):
    for r in E:
        if r["dataset"].startswith(ds) and r["method"] == method and (fold is None or r["fold"] == fold) and r["population"].startswith(popstart) and (kind is None or r["checkpoint_kind"] == kind): return r
    raise KeyError((ds, method, kind, fold, popstart))


trip = lambda r: f"{f4(r['L1'])} / {f4(r['SSIM'])} / {f2(r['PSNR_dB'])}"
LK, MI, PX = "Lookup (gray-level LUT)", "Mean image", "Pix2Pix"

# ---- NextBrain table
nb_rows, bestep = [], {}
for e in EP:
    if e["dataset"] == "NextBrain" and "best-validation" in e["item"]: bestep[int(e["unit"].split()[1])] = (int(e["epoch"]), float(e["val_L1_at_best"]), float(e["val_L1_at_epoch100"]), e["unit"])
for k in range(1, 6):
    p, l, m = get("NextBrain", k, POP[k], PX, "best"), get("NextBrain", k, POP[k], LK), get("NextBrain", k, POP[k], MI); pf = PB["per_fold"][str(k)]
    d, ci = pf["paired_L1_diff"], pf["paired_ci95"]
    nb_rows.append((k, pf["donor"], {"whole": "whole", "excl_flagged": "excluding flagged"}[POP[k]], p["n_slices"], bestep[k][0], trip(p), trip(l), trip(m), f"{d:+.4f} [{ci[0]:+.4f}, {ci[1]:+.4f}]", d))
mean5 = {a: agg("NextBrain", a, popstart="protocol") for a in (PX, LK, MI)}
below = [r for r in nb_rows if r[9] < 0]; above = [r for r in nb_rows if r[9] > 0]
tbl_nb = ["| fold | held-out donor | population | n slices | best-val epoch | Pix2Pix L1 / SSIM / PSNR (dB) | Lookup L1 / SSIM / PSNR | Mean image L1 / SSIM / PSNR | paired L1 d (Pix2Pix - lookup) [95% block bootstrap CI] |", "|---|---|---|---|---|---|---|---|---|"]
for r in nb_rows: tbl_nb.append("| " + " | ".join(str(x) for x in r[:9]) + " |")
tbl_nb.append(f"| **5-donor mean** | - | - | {mean5[PX]['n_slices']} | - | **{trip(mean5[PX])}** | **{trip(mean5[LK])}** | **{trip(mean5[MI])}** | **{PB['paired_L1_mean_of_donor_means']:+.4f} [{PB['paired_L1_ci95'][0]:+.4f}, {PB['paired_L1_ci95'][1]:+.4f}]** |")
allw = {a: agg("NextBrain", a, popstart="all whole") for a in (PX, LK)}
ci5 = S5["ci95_block_bootstrap"]

# ---- NextBrain counts from train logs and split sizes
cnt = {}
for k in range(1, 6):
    t = (R / f"outputs/nextbrain_fold{k}_he/train.log").read_text(); m = re.search(r"preloaded train (\d+) val (\d+)", t); cnt[k] = (int(m[1]), int(m[2]))
fl = re.search(r"block 28: MRI (\d+x\d+) vs H&E (\d+x\d+); block 48: MRI (\d+x\d+) vs H&E (\d+x\d+)", (R / "outputs/nextbrain_analysis_addendum2.md").read_text())
n_whole = {k: get("NextBrain", k, "whole", PX, "best")["n_slices"] for k in range(1, 6)}
n_flag4 = int(n_whole[4]) - int(get("NextBrain", 4, "excl_flagged", PX, "best")["n_slices"]); n_flag5 = int(n_whole[5]) - int(get("NextBrain", 5, "excl_flagged", PX, "best")["n_slices"])

# ---- ds003590
T2HI = J("qc/dataset2_test_scores/baselines_test.json")['t2w_hi']
SEC = float(np.median([float(r['seconds']) for k in range(1, 6) for r in rd(f'outputs/nextbrain_fold{k}_he/history.csv')]))
def d2(kind, seed): return get("ds003590", "-", "pooled (both test blocks)", PX, kind, seed)
d2lk, d2mi = get("ds003590", "-", "pooled (both test blocks)", LK), get("ds003590", "-", "pooled (both test blocks)", MI)
d2fin = [d2("final", s) for s in (20261111, 20261112, 20261113)]; d2best = [d2("best", s) for s in (20261111, 20261112, 20261113)]
d2ext = {ep: get("ds003590", "-", "pooled (both test blocks)", PX, f"extension ep{ep} (exploratory)") for ep in (200, 500, 1000)}
blocks2 = [tuple(x["range"]) for x in sp2["blocks"] if x["split"] == "test"]

# ---- Ahead
def d3(fold, kind, seed): return get("Ahead", fold, "whole", PX, kind, seed)
SEEDS3 = (20261115, 20261116, 20261117)
D3 = {f: dict(lk=get("Ahead", f, "whole", LK), mi=get("Ahead", f, "whole", MI), fin=[d3(f, "final", s) for s in SEEDS3], best=[d3(f, "best", s) for s in SEEDS3]) for f in "AB"}
DG = {f: J(f"outputs/dataset3/diagnostics/diagnostics_fold{f}.json") for f in "AB"}
SH = {f: J(f"outputs/dataset3/test_scores/fold{f}_baselines.json")["shift"] for f in "AB"}
spf = sp3["folds"]

# ---- outlier tables (post hoc)
def rdp(path): return list(csv.DictReader((R / path).read_text().split("\n", 1)[1].splitlines()))  # first line of these files is the POST HOC banner


W1 = {r["donor"]: r for r in rdp("outputs/closeout/diagnostics/table2_W1_MRI_shift.csv")}
GAP = {r["donor"]: r for r in rdp("outputs/closeout/diagnostics/table4_lookup_in_vs_cross.csv")}
LAB = {r["donor"]: r for r in rdp("outputs/closeout/diagnostics/table3_HE_Lab_shift.csv")}
w1col = "W1_vs_pooled_other4(gray levels,0-255)"; gapcol = "gap = cross_donor_L1 minus in_donor_L1"
fold_of = {r[1]: r[0] for r in nb_rows}
w1max = max(W1, key=lambda d: float(W1[d][w1col])); gapmax = max(GAP, key=lambda d: float(GAP[d][gapcol])); demax = max(LAB, key=lambda d: float(LAB[d]["deltaE_of_mean_diff"]))
pfold3 = PB["per_fold"]["3"]

def chk(cond, msg):
    if not cond: raise SystemExit("narrative claim not supported by the data: " + msg)


chk([r[0] for r in above] == [3], "fold 3 is the only fold with Pix2Pix L1 above the lookup")
chk(float(mean5[LK]["SSIM"]) > float(mean5[PX]["SSIM"]) and float(mean5[LK]["PSNR_dB"]) > float(mean5[PX]["PSNR_dB"]), "lookup 5-donor SSIM and PSNR above Pix2Pix")
chk(all(bestep[k][2] > bestep[k][1] for k in range(1, 6)), "val L1 at epoch 100 above val L1 at best epoch in every fold")
chk(all(float(d2lk[m]) < float(r[m]) if m == "L1" else float(d2lk[m]) > float(r[m]) for r in d2fin + d2best for m in ("L1", "SSIM", "PSNR_dB")), "ds003590 lookup better than every Pix2Pix checkpoint on L1, SSIM, PSNR")
chk(all(int(r["n_slices_pix2pix_L1_below_lookup"]) == 0 for r in d2fin), "ds003590 final checkpoints never below lookup per slice")
ext_l1 = [float(d2fin[0]["L1"])] + [float(d2ext[ep]["L1"]) for ep in (200, 500, 1000)]
chk(not (ext_l1 == sorted(ext_l1) or ext_l1 == sorted(ext_l1, reverse=True)), "extension L1 not monotonic in epoch")
for f in "AB": chk(np.mean([float(r["L1"]) for r in D3[f]["fin"]]) < float(D3[f]["lk"]["L1"]), f"Ahead fold {f} Pix2Pix final seed-mean L1 below lookup")
chk(all(float(r["SSIM"]) > float(D3[f]["lk"]["SSIM"]) for f in "AB" for r in D3[f]["fin"]), "Ahead Pix2Pix SSIM above lookup")
chk(float(D3["A"]["lk"]["L1"]) > float(D3["B"]["lk"]["L1"]) and float(D3["A"]["mi"]["L1"]) > float(D3["B"]["mi"]["L1"]) and min(float(r["L1"]) for r in D3["A"]["fin"]) > max(float(r["L1"]) for r in D3["B"]["fin"]), "Ahead fold A L1 above fold B for all arms")
for k in (4, 5): chk((float(get("NextBrain", k, "whole", PX, "best")["L1"]) - float(get("NextBrain", k, "whole", LK)["L1"]) < 0) == (float(get("NextBrain", k, "excl_flagged", PX, "best")["L1"]) - float(get("NextBrain", k, "excl_flagged", LK)["L1"]) < 0), f"fold {k} sign unchanged by flagged exclusion")
chk(max(float(get("NextBrain", k, "whole", LK)["L1"]) for k in range(1, 6)) == float(get("NextBrain", 5, "whole", LK)["L1"]), "fold 5 lookup L1 highest")
chk(w1max == "EX9-19" and gapmax == "EX9-19" and w1max != "P58-16", "EX9-19 largest W1 and gap; P58-16 not largest W1")
chk(PB["paired_L1_ci95"][0] < 0 < PB["paired_L1_ci95"][1], "5-donor paired CI includes zero")
chk(S5["ci95_block_bootstrap"][1] < 0, "fold 5 CI excludes zero")

def fx(s): return f"{float(s):.4f}"
arm = lambda f, a: DG[f]["arms"][a]

md = []
A = md.append
A("# 2D Pix2Pix: Methods, Results and Limitations (draft from result files)\n")
A("Status: DRAFT. Retrospective multi-dataset evaluation of 2D Pix2Pix translation from MRI-type input to histology-type output, with non-learned baselines. Descriptive only; no significance claims; this is not a clinical validation.\n")
A("How numbers get here: `paper/build_2d_sections.py` reads them from `results/eval_table.csv`, `results/epoch_table.csv`, `results/generalization_matrix.csv` (made by `eval_all.py` from the stored per-slice test scores of the existing checkpoints) and from the project files named in the text. Statements that are not a number from a file and that I could not check against a file are marked **[VERIFY]**. No outlier report exists as a document (`audit_2d.md`, item 7); the outlier findings below are assembled from the post hoc diagnostic files and are post hoc.\n")

A("## Methods\n")
A("### Data\n")
A("| dataset | donors | input | target | licence (as recorded in project files) |\n|---|---|---|---|---|")
A(f"| NextBrain | 5 donors (cases 1-5: {', '.join(r[1] for r in nb_rows)}), human brain hemispheres (ex vivo [VERIFY]) | MRI slice, 8-bit gray (contrast and scanner [VERIFY]) | H&E, RGB, histology in-plane 0.1 mm (`outputs/nextbrain_prereg.md`) | CC BY-NC-ND 4.0 per `README.md`; whether the field belongs to the data record is UNVERIFIED |")
A(f"| ds003590 (OpenNeuro; project \"Dataset #2\") | 1 donor (`sub-01`; per the cited paper one left hemisphere of the Allen donor, not stated in the dataset files) | T2w, 316 x 220 x 538 at 0.5 mm | Nissl, RGB, 448 x 320 x 628 at 0.25 mm (`PROTOCOL_DATASET2.md`) | CC0 (`DATASET2_SHEET.md`) |")
A(f"| Ahead brains (project \"Dataset #3\") | 2 donors (12-2017, 15-2017) | quantitative R2*, MNI 2009b space, 394 x 466 x 378 at 0.5 mm | thionin (Nissl), 1 channel, same grid (`PROTOCOL_DATASET3.md`) | CC BY 4.0 (`DATASET3_SHEET.md`) |\n")
A("### Preprocessing\n")
A(f"All pairs are placed on a 256 x 256 grid: scale = 256 / max(height, width), bilinear resize, centred zero padding (`outputs/nextbrain_prereg.md`; the same convention is used for the other two datasets, `PROTOCOL_DATASET2.md`, `PROTOCOL_DATASET3.md`). The generator input is 1 channel scaled to [-1, 1]; metrics are computed on [0, 1] images. The evaluation mask is the tissue mask: MRI > 0 for NextBrain (derived from the input), Nissl > 0 for ds003590 and thionin > 0 for Ahead (derived from the target; the predictor never sees the mask).\n")
A(f"- **NextBrain.** Each modality is resized independently; only complete non-empty triplets are used. Two histology blocks with mismatched MRI and H&E canvases (P85-18 block 28: MRI {fl[1]} vs H&E {fl[2]}; EX9-19 block 48: MRI {fl[3]} vs H&E {fl[4]}; {n_flag4 + n_flag5} records, `outputs/nextbrain_analysis_addendum2.md`) are excluded from training and validation in every fold; test sets keep all complete triplets and both populations are reported. Training / validation slices after exclusion: " + "; ".join(f"fold {k}: {cnt[k][0]} / {cnt[k][1]}" for k in range(1, 6)) + " (`outputs/nextbrain_fold{k}_he/train.log`).")
A(f"- **ds003590.** Each histology slice along axis 2 (the inferred sectioning axis, UNVERIFIED) is paired with the T2w trilinearly resampled onto that slice through both affines. T2w is converted to uint8 as `clip(t2w / hi, 0, 1) * 255` with hi = {T2HI:.4f}, the 99.5th percentile of positive resampled T2w over training slices (`PROTOCOL_DATASET2.md`). Empty histology slices are excluded; slices per split (non-empty): train {sp2['nonempty_slices']['train']}, validation {sp2['nonempty_slices']['val']}, test {sp2['nonempty_slices']['test']}.")
A(f"- **Ahead.** Coronal slices (axis 1, UNVERIFIED as the sectioning axis) of the MNI 2009b R2* and thionin volumes. R2* is normalised per donor (1st and 99.5th percentile of that donor's positive R2* values) because the two donors' R2* scales differ: median positive R2* {spf['A']['pre_amendment_diagnostic']['train_donor_median_positive_r2star']:.2f} (12-2017) vs {spf['A']['pre_amendment_diagnostic']['test_donor_median_positive_r2star']:.4f} (15-2017), ratio {spf['A']['pre_amendment_diagnostic']['train_donor_median_positive_r2star'] / spf['A']['pre_amendment_diagnostic']['test_donor_median_positive_r2star']:.0f} (units UNVERIFIED). The thionin target is divided by the 99.5th percentile of the training donor's training slices ({spf['A']['normalization']['thionin_target']['high_p99.5']:.2f} for fold A, {spf['B']['normalization']['thionin_target']['high_p99.5']:.2f} for fold B) and applied unchanged to the test donor. Per-donor scaling of the input uses the test donor's own input values (not its target), a declared departure from a training-donor-only fit.\n")
A("### Pix2Pix configuration\n")
A(f"Pix2Pix with a `{cfg['netG']}` generator (ngf {cfg['ngf']}, {cfg['norm']} norm, dropout during training) and a PatchGAN discriminator (`{cfg['netD']}`, {cfg['n_layers_D']} layers, ndf {cfg['ndf']}), {cfg['gan_mode']} GAN loss, lambda_L1 {cfg['lambda_L1']:g}, Adam (lr {cfg['lr']:g}, beta1 {cfg['beta1']}, beta2 {cfg['beta2']}), batch size {cfg['batch_size']}, {cfg['epochs_const']} epochs at constant learning rate then {cfg['epochs_decay']} epochs of linear decay (100 epochs), no flip augmentation, no other augmentation. The hyper-parameters were fixed in the fold 5 config and reused unchanged for ds003590 and Ahead (`PROTOCOL_DATASET2.md`, `configs/dataset3_pix2pix_1ch.json`). Generator channels, read from the checkpoints: 1 -> 3 for NextBrain and ds003590, 1 -> 1 for Ahead (`results/README_eval.md`). NextBrain: one run per fold (seed {cfg['seed']}); ds003590: 3 seeds (20261111-20261113); Ahead: 3 seeds per fold (20261115-20261117). Training ran on an Apple GPU (MPS), median {SEC:.0f} s per epoch on NextBrain (`history.csv`). A model is evaluated in eval mode, so it returns one deterministic output per input slice.\n")
A("### Baselines\n")
A("The **lookup baseline** is non-ML pixel-value matching: for each of the 256 integer input gray levels, the mean training target value (per colour channel) over mask pixels with that level; levels absent from the training set are filled by linear interpolation and held flat beyond the ends; the prediction is `lut[input]`, zero outside the mask. It is fit on the training split only, never on validation or test slices, and uses no learned parameters (`scripts/dataset2_common.py`, `scripts/dataset3_common.py`, `scripts/nextbrain_baselines_harness_grid.py`). The **mean-image baseline** is the pixelwise mean of the training targets over the whole grid (unmasked, so weak by construction).\n")
A("### Splits (donor-level where donors allow it)\n")
A(f"- **NextBrain:** leave-one-donor-out, 5 folds; validation = whole blocks taken from the 4 training donors (never single slices); the held-out donor supplies the whole test set.")
A(f"- **ds003590:** one donor, so a patient-level split is impossible; the split is {sp2['n_blocks']} contiguous blocks along axis 2 separated by {sp2['buffer_slices']}-slice ({sp2['buffer_mm']} mm) buffers (the largest first lag with mean Pearson r < 0.2 in brain-mask voxels, `SPLIT_DATASET2.md`; threshold is a judgment), block labels assigned with seed {sp2['seed']}: test blocks = axis-2 slices " + " and ".join(f"{a}-{b}" for a, b in blocks2) + ". All results are **within-donor and not generalizable**.")
A(f"- **Ahead:** leave-one-donor-out with 2 donors: fold A trains on 12-2017 ({spf['A']['counts']['train']} train / {spf['A']['counts']['val']} validation slices) and tests on 15-2017 ({spf['A']['counts']['test']} slices); fold B trains on 15-2017 ({spf['B']['counts']['train']} / {spf['B']['counts']['val']}) and tests on 12-2017 ({spf['B']['counts']['test']}). The validation block is separated from the training blocks by a {sp3['buffer_slices']}-slice ({sp3['buffer_mm']} mm) buffer; seed {sp3['seed']}.")
A("- Each protocol declares that its split was never revised after test results were seen [VERIFY against git history]. Protocols, splits and scripts for ds003590 and Ahead were hashed in `LOCK_HASHES.txt` before scoring; each checkpoint was scored on test once (sentinel files). Logged exceptions: for NextBrain folds 1-4 the checkpoint and result hashes were recorded after the one-time test evaluation and the fold 3 evaluation was launched by an unverified process (`STATUS.md`, `HANDOFF_LOG.md`); NextBrain fold 5 training was interrupted at epoch 26 and resumed; further deviations are in `DEVIATIONS_*.md` and `ERRATA_DATASET3.md`.\n")
A("### Metrics and aggregation\n")
A("L1 (mean absolute error over masked pixels and channels, [0, 1] images), SSIM (`skimage` defaults: 7 x 7 uniform window, `data_range` 1; map computed on the whole image, averaged over channels and then over mask pixels) and PSNR (10 log10(1 / MSE) over masked pixels), per slice, then averaged over slices (`results/README_eval.md`). NextBrain aggregates are unweighted means over donors. Primary checkpoint: best-validation for NextBrain; final epoch (100) for ds003590 and Ahead; the other checkpoint is reported as secondary. Absolute values are not comparable across datasets (different masks, stains and channels).\n")

A("## Results\n")
A("### NextBrain: five held-out donors\n")
A(f"Each fold follows the document that governed it: folds 1-3 and 5 on the whole test set, fold 4 excluding its {n_flag4} flagged records (`BASIS_NOTE.md`). Best-validation checkpoint, one seed per fold.\n")
A("\n".join(tbl_nb) + "\n")
A(f"Pix2Pix has the lower L1 in folds {', '.join(str(r[0]) for r in below)} and the higher L1 in fold{'s' if len(above) > 1 else ''} {', '.join(str(r[0]) for r in above)}. The donor-level mean paired difference is {PB['paired_L1_mean_of_donor_means']:+.4f} with a 95% interval ({PB['resamples']:,} two-stage bootstrap resamples, donors then blocks, seed {PB['seed']}) of [{PB['paired_L1_ci95'][0]:+.4f}, {PB['paired_L1_ci95'][1]:+.4f}], which includes zero. On SSIM and PSNR the lookup's 5-donor mean is higher than Pix2Pix's ({f4(mean5[LK]['SSIM'])} vs {f4(mean5[PX]['SSIM'])}; {f2(mean5[LK]['PSNR_dB'])} vs {f2(mean5[PX]['PSNR_dB'])} dB). Only the fold 5 whole-test best-validation comparison against the lookup was fixed as the confirmatory endpoint before scoring (`PROTOCOL_FOLD5.md`): mean per-slice L1 difference {S5['mean_diff']:+.4f} (95% block bootstrap interval [{ci5[0]:+.4f}, {ci5[1]:+.4f}]), Pix2Pix lower on {S5['frac_slices_pix2pix_better'] * 100:.1f}% of the {S5['n_slices']} slices ({S5['n_blocks']} blocks). Every other row, including the 5-donor mean, is post hoc. With the all-whole basis (fold 4 including its flagged records) the 5-donor mean L1 is {f4(allw[PX]['L1'])} for Pix2Pix and {f4(allw[LK]['L1'])} for the lookup. With five donors and one seed each these are observations, not detected differences.\n")

A("### Epoch analysis\n")
t = ["| fold | donor | best-val epoch | val L1 at best | val L1 at epoch 100 |", "|---|---|---|---|---|"]
for k in range(1, 6): t.append(f"| {k} | {bestep[k][3].split('(')[1].rstrip(')')} | {bestep[k][0]} | {f4(bestep[k][1])} | {f4(bestep[k][2])} |")
A("\n".join(t) + "\n")
nbfin = [e for e in EP if e["dataset"] == "NextBrain" and "final" in e["item"]][0]; nbbest5 = [e for e in EP if e["dataset"] == "NextBrain" and e["unit"].startswith("fold 5") and "best" in e["item"]][0]
early = [k for k in range(1, 6) if bestep[k][0] <= 5]
A(f"The best-validation epoch is {', '.join(str(bestep[k][0]) for k in range(1, 6))} for folds 1-5; folds {', '.join(map(str, early))} therefore use a checkpoint from epoch {min(bestep[k][0] for k in early)}-{max(bestep[k][0] for k in early)}. Validation L1 at epoch 100 is higher than at the best epoch in every fold. For fold 5, where both checkpoints were scored on test, whole-test L1 is {f4(nbbest5['test_L1_whole'])} for the epoch-{nbbest5['epoch']} checkpoint and {f4(nbfin['test_L1_whole'])} for the epoch-{nbfin['epoch']} checkpoint (post hoc; the lookup is {f4(nbfin['test_L1_lookup_whole'])}). No checkpoint was chosen using test scores.\n")
A(f"**ds003590.** Final-epoch (epoch 100) pooled test L1 over the 3 seeds is {', '.join(f4(r['L1']) for r in d2fin)}; best-validation checkpoints (epochs {', '.join(str(r['epoch']) for r in d2best)}) give {', '.join(f4(r['L1']) for r in d2best)}. Exploratory extension (seed 20261111, constant learning rate from epoch 100 to 1,000, discriminator and Adam restarted, so not an exact continuation; test scored only at the epochs shown): pooled L1 {f4(d2fin[0]['L1'])} at epoch 100, " + ", ".join(f"{f4(d2ext[ep]['L1'])} at epoch {ep}" for ep in (200, 500, 1000)) + f"; the lookup is {f4(d2lk['L1'])}. The extension shows no consistent trend; Pix2Pix L1 is below the lookup on " + ", ".join(f"{d2ext[ep]['n_slices_pix2pix_L1_below_lookup']}" for ep in (200, 500, 1000)) + f" of {d2lk['n_slices']} slices at epochs 200, 500, 1,000.\n")
A(f"**Ahead.** Final-epoch checkpoints: pooled test L1 fold A " + ", ".join(f4(r['L1']) for r in D3['A']['fin']) + " and fold B " + ", ".join(f4(r['L1']) for r in D3['B']['fin']) + " (seeds 20261115 / 16 / 17); best-validation checkpoints (epochs " + ", ".join(str(r['epoch']) for r in D3['A']['best']) + " in fold A; " + ", ".join(str(r['epoch']) for r in D3['B']['best']) + " in fold B): fold A " + ", ".join(f4(r['L1']) for r in D3['A']['best']) + "; fold B " + ", ".join(f4(r['L1']) for r in D3['B']['best']) + ".\n")

A("### External datasets\n")
t = ["| dataset | held-out unit | method | L1 | SSIM | PSNR (dB) | n slices | Pix2Pix L1 below lookup on |", "|---|---|---|---|---|---|---|---|"]
fin = agg("ds003590", PX, "final", popstart="pooled (both test blocks), mean")
t.append(f"| ds003590 | 2 held-out blocks of the one donor (within-donor) | Pix2Pix, final epoch, mean of 3 seeds | {f4(fin['L1'])} | {f4(fin['SSIM'])} | {f2(fin['PSNR_dB'])} | {fin['n_slices']} | " + " / ".join(f"{r['n_slices_pix2pix_L1_below_lookup']}" for r in d2fin) + " slices (per seed) |")
t.append(f"| ds003590 | same | Lookup | {f4(d2lk['L1'])} | {f4(d2lk['SSIM'])} | {f2(d2lk['PSNR_dB'])} | {d2lk['n_slices']} | - |")
t.append(f"| ds003590 | same | Mean image | {f4(d2mi['L1'])} | {f4(d2mi['SSIM'])} | {f2(d2mi['PSNR_dB'])} | {d2mi['n_slices']} | - |")
for f in "AB":
    unit = D3[f]["lk"]["held_out_unit"]
    mfin = {k: np.mean([float(r[k]) for r in D3[f]["fin"]]) for k in ("L1", "SSIM", "PSNR_dB")}
    t.append(f"| Ahead fold {f} | {unit} | Pix2Pix, final epoch, mean of 3 seeds | {f4(mfin['L1'])} | {f4(mfin['SSIM'])} | {f2(mfin['PSNR_dB'])} | {D3[f]['lk']['n_slices']} | " + " / ".join(f"{r['n_slices_pix2pix_L1_below_lookup']}" for r in D3[f]["fin"]) + " slices (per seed) |")
    for nm, r in (("Lookup", D3[f]["lk"]), ("Mean image", D3[f]["mi"])): t.append(f"| Ahead fold {f} | {unit} | {nm} | {f4(r['L1'])} | {f4(r['SSIM'])} | {f2(r['PSNR_dB'])} | {r['n_slices']} | - |")
A("\n".join(t) + "\n")
A(f"On ds003590 the lookup has lower L1 and higher SSIM and PSNR than every Pix2Pix checkpoint pooled over the two test blocks, and each final-epoch checkpoint has Pix2Pix L1 above the lookup's on all {d2lk['n_slices']} slices; for the best-validation checkpoints the counts of slices below the lookup are " + ", ".join(f"{r['n_slices_pix2pix_L1_below_lookup']}" for r in d2best) + " (seeds 20261111 / 12 / 13). This is within-donor and not generalizable. On Ahead, Pix2Pix L1 is below the lookup's in both folds on the final-epoch seed means; the seeds disagree in fold B (L1 " + f"{f4(min(float(r['L1']) for r in D3['B']['fin']))} to {f4(max(float(r['L1']) for r in D3['B']['fin']))}; slices below the lookup " + f"{min(int(r['n_slices_pix2pix_L1_below_lookup']) for r in D3['B']['fin'])} to {max(int(r['n_slices_pix2pix_L1_below_lookup']) for r in D3['B']['fin'])} of {D3['B']['lk']['n_slices']}). SSIM is higher for the lookup than for Pix2Pix on ds003590 and lower than Pix2Pix's on Ahead (table).\n")
A("**Cross-dataset generalization.** No train-on-one-dataset, test-on-another number is reported. A pair needs the same input modality, target stain, generator channels, effective resolution and mask; none of the three datasets pair up (`results/generalization_matrix.csv`, `results/README_eval.md`). The matrix therefore has numbers on the diagonal only; every other cell reads \"not comparable\" with its reason.\n")

A("### Outlier findings (post hoc)\n")
A(f"These come from the post hoc diagnostics (`outputs/closeout/diagnostics/`, `outputs/dataset3/diagnostics/DIAGNOSTICS.md`); they are descriptive and were not part of any protocol.\n")
A(f"1. **Flagged blocks.** Excluding the {n_flag4} flagged records changes the fold 4 test means from {f4(get('NextBrain', 4, 'whole', PX, 'best')['L1'])} to {f4(get('NextBrain', 4, 'excl_flagged', PX, 'best')['L1'])} (Pix2Pix) and from {f4(get('NextBrain', 4, 'whole', LK)['L1'])} to {f4(get('NextBrain', 4, 'excl_flagged', LK)['L1'])} (lookup); excluding the {n_flag5} flagged fold 5 records changes them from {f4(get('NextBrain', 5, 'whole', PX, 'best')['L1'])} to {f4(get('NextBrain', 5, 'excl_flagged', PX, 'best')['L1'])} and {f4(get('NextBrain', 5, 'whole', LK)['L1'])} to {f4(get('NextBrain', 5, 'excl_flagged', LK)['L1'])}. The sign of the Pix2Pix-minus-lookup difference does not change in either fold.")
A(f"2. **Fold 5 (EX9-19).** The lookup is worst here (whole-test L1 {f4(get('NextBrain', 5, 'whole', LK)['L1'])}, the highest of the five folds). This donor has the largest MRI gray-level shift against the pooled other four donors (Wasserstein-1 distance {float(W1['EX9-19'][w1col]):.1f} on 0-255 levels; the others range {min(float(W1[d][w1col]) for d in W1 if d != 'EX9-19'):.1f} to {max(float(W1[d][w1col]) for d in W1 if d != 'EX9-19'):.1f}) and the largest gap between the cross-donor lookup L1 and an in-donor (alternating halves of the donor's own slices [VERIFY: how the halves were drawn]) lookup L1 ({float(GAP['EX9-19'][gapcol]):+.4f}; the other donors: " + ", ".join(f"{d} {float(GAP[d][gapcol]):+.4f}" for d in GAP if d != "EX9-19") + f"). Largest shift donor: {w1max}; largest gap donor: {gapmax}. Pix2Pix is below the lookup on {get('NextBrain', 5, 'whole', PX, 'best')['n_slices_pix2pix_L1_below_lookup']} of {get('NextBrain', 5, 'whole', PX, 'best')['n_slices']} slices.")
A(f"3. **Fold 3 (P58-16).** The only fold where Pix2Pix L1 is above the lookup's: paired difference {pfold3['paired_L1_diff']:+.4f} [{pfold3['paired_ci95'][0]:+.4f}, {pfold3['paired_ci95'][1]:+.4f}]. Its MRI shift (W1 {float(W1['P58-16'][w1col]):.1f}) is not the largest; the largest H&E Lab mean shift (delta-E of the mean difference against the pooled others) belongs to {demax} ({float(LAB[demax]['deltaE_of_mean_diff']):.2f}). Taken together, shift magnitude does not line up with the direction of the Pix2Pix-lookup difference across the five donors [VERIFY: interpretation; five donors, post hoc].")
tA, tB = SH['A']['test_donor_test_slices']['median_thionin_in_mask'], SH['B']['test_donor_test_slices']['median_thionin_in_mask']
A(f"4. **Ahead folds A and B.** All arms have much higher L1 in fold A (lookup {f4(D3['A']['lk']['L1'])}, Pix2Pix final {f4(D3['A']['fin'][0]['L1'])} to {f4(max(float(r['L1']) for r in D3['A']['fin']))}) than in fold B (lookup {f4(D3['B']['lk']['L1'])}). The median thionin value inside the mask is {SH['A']['train_donor_train_slices']['median_thionin_in_mask']:.3f} (training donor) vs {tA:.3f} (test donor) in fold A, and {SH['B']['train_donor_train_slices']['median_thionin_in_mask']:.3f} vs {tB:.3f} in fold B, on the normalised scale. Mean per-slice Pearson r between prediction and target is {arm('A','seed20261115_final')['mean_pearson_r']:.3f} for the fold A seed 20261115 final checkpoint (lookup {arm('A','gray_level_LUT')['mean_pearson_r']:.3f}); an oracle global affine calibration fitted on the test target lowers its L1 from {arm('A','seed20261115_final')['L1_uncalibrated_stored_first_pass']:.4f} to {arm('A','seed20261115_final')['L1_calibrated_oracle']:.4f} (fold B seed 20261115: {arm('B','seed20261115_final')['L1_uncalibrated_stored_first_pass']:.4f} to {arm('B','seed20261115_final')['L1_calibrated_oracle']:.4f}). The calibration is an oracle diagnostic, not attainable at deployment. Cross-donor L1 therefore reflects intensity calibration as well as structure [VERIFY: interpretation of the oracle result]. The lookup has {DG['A']['arms']['gray_level_LUT']['n_slices_without_r']} slice (fold A) and {DG['B']['arms']['gray_level_LUT']['n_slices_without_r']} slices (fold B) with undefined r (`ERRATA_DATASET3.md`).\n")

A("## Limitations\n")
nd = int(len(nb_rows))
A(f"The evidence base is small: NextBrain has {nd} held-out donors with one seed each, Ahead has 2 donors, and ds003590 has one donor with two test blocks ({d2lk['n_slices']} slices), so every ds003590 result is within-donor; slices within a block are highly correlated, so the slice counts overstate the independent information and no significance claim is made (only the fold 5 comparison against the lookup was a pre-specified confirmatory endpoint; everything else is post hoc). The model is deterministic at inference: it returns a single output per input slice with no sampling and no uncertainty estimate, so it cannot represent the variability of staining, and the L1 term favours a conditional-mean prediction [VERIFY: interpretation]; seed-to-seed spread on Ahead fold B (L1 {f4(min(float(r['L1']) for r in D3['B']['fin']))} to {f4(max(float(r['L1']) for r in D3['B']['fin']))} for final-epoch checkpoints) shows that a single run is not representative. There is no cross-scanner or cross-site harmonization: each dataset has its own scanner, contrast and stain, intensities are normalised within dataset (NextBrain 8-bit MRI as provided [VERIFY], ds003590 by a training-set percentile, Ahead per donor using the test donor's input statistics), models were trained and tested within a dataset, and absolute L1, SSIM and PSNR are not comparable across datasets; the registration accuracy between MRI and histology is UNVERIFIED for ds003590 and Ahead, and the sectioning axis of both is inferred. Ahead is resampled to 0.5 mm. The input-derived and target-derived masks differ by dataset, and the mean-image baseline is unmasked. The work is 2D, uses no tumor tissue, and is a retrospective multi-dataset evaluation, not a clinical validation.\n")
A("## Sources of numbers\n")
A("`results/eval_table.csv`, `results/epoch_table.csv`, `results/generalization_matrix.csv`, `results/README_eval.md`; `outputs/closeout/average_row_protocol_basis.json`; `outputs/nextbrain_fold5_he/score_best.json`; `outputs/closeout/diagnostics/table{2,3,4}*.csv`; `outputs/dataset3/diagnostics/diagnostics_fold{A,B}.json`; `outputs/dataset3/test_scores/fold{A,B}_baselines.json`; `outputs/nextbrain_fold{1..5}_he/train.log`; `outputs/nextbrain_analysis_addendum2.md`; `configs/nextbrain_fold5_he.json`; `splits/dataset{2,3}_split.json`.")
(R / "paper" / "2d_sections.md").write_text("\n".join(md) + "\n")
print("wrote paper/2d_sections.md", len("\n".join(md)), "chars")
