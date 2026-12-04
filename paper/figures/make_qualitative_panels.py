#!/usr/bin/env python3
"""Qualitative panels Q1 (NextBrain folds 3, 5), Q2 (ds003590), Q3 (Ahead folds A, B).

Selection (no hand-picking): per dataset/fold, rank the stored test slices by the stored per-slice L1 difference
(Pix2Pix minus gray-level lookup; ascending, ties by slice id) and take the slices at the 25th / 50th / 75th percentile
position, index = floor(q*(n-1) + 0.5) (half-up).  Selection reads stored scores only.

Predictions: NO prediction arrays are stored in the repo, so the three selected slices per panel are run once through the
stored checkpoint (inference only; no training, no re-scoring, no sentinel is created or touched, no .scored_* file is
read or written).  Every recomputed Pix2Pix and lookup L1 is checked against the stored per-slice L1 (abs diff <= TOL);
on any mismatch the panel is NOT drawn and the script exits non-zero.  Test targets of the selected slices are read for
display, which is an additional read of those test slices.

Checkpoints: NextBrain ckpt_best.pt (folds 3, 5); ds003590 runs/dataset2_seed20261111/ckpt_final.pt;
Ahead runs/dataset3_fold{A,B}_seed20261115/ckpt_final.pt.  Checkpoint SHA-256 must equal the stored hash.

Outputs: paper/figures/Q1_nextbrain, Q2_ds003590, Q3_ahead (.png 300 dpi + .pdf), qualitative_selection.csv,
and a section appended to CAPTIONS.md (only with --captions; refuses to append twice).
Run from anywhere:  nice -n 19 pix2pix_env/bin/python paper/figures/make_qualitative_panels.py
"""
import argparse, csv, hashlib, json, sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "scripts"))
OUT = ROOT / "paper" / "figures"
TOL = 2e-4
N = 256
QS = (0.25, 0.50, 0.75)
C = dict(black="#000000", orange="#E69F00", sky="#56B4E9", green="#009E73", blue="#0072B2", verm="#D55E00", purple="#CC79A7")


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def pick(ids, l1_p, l1_l):
    """Return [(label, index)] at the 25/50/75th percentile of (pix2pix - lookup), plus the diff array."""
    diff = np.asarray(l1_p, float) - np.asarray(l1_l, float)
    order = sorted(range(len(ids)), key=lambda i: (diff[i], str(ids[i])))
    return [(f"p{int(q * 100)}", order[int(np.floor(q * (len(ids) - 1) + 0.5))]) for q in QS], diff


def to_u8(x):
    return x if x.dtype == np.uint8 else (np.clip(x, 0, 1) * 255 + 0.5).astype(np.uint8)


# --------------------------------------------------------------------------- dataset adapters
# Each adapter returns a dict: title, rows=[dict(slice_id, pos, diff, l1p_s, l1l_s, l1p, l1l, flagged, A, P, L, T, gray)], key_bits
def nextbrain(k):
    import torch
    from PIL import Image
    from models import networks
    torch.set_num_threads(2)
    cfg = json.load(open(ROOT / f"configs/nextbrain_fold{k}_he.json")); TARGET = cfg["target"]; excl = set(cfg["exclude_blocks"])
    root = Path("~/Data/NextBrain").expanduser()
    if k == 5:
        d = json.load(open(ROOT / "outputs/nextbrain_fold5_he/score_best.json"))
        ids, sp_p, sp_l, ck_sha = d["per_slice_ids"], d["per_slice"]["pix2pix"]["L1"], d["per_slice"]["gray_level_LUT"]["L1"], d.get("checkpoint_sha256")
    else:
        R = json.load(open(ROOT / f"outputs/nextbrain_fold{k}_he/results.json"))
        bp = ROOT / ("outputs/nextbrain_fold3_he/baseline_per_slice.json" if k == 3 else f"outputs/recompute_baselines/fold{k}_baseline_per_slice.json")
        B = json.load(open(bp)); assert B["per_slice_ids"] == R["per_slice_ids"]
        ids, sp_p, sp_l, ck_sha = R["per_slice_ids"], R["per_slice"]["L1"], B["per_slice"]["gray_level_LUT"]["L1"], R.get("checkpoint_sha256")
    sp = json.load(open(ROOT / cfg["splits"])); te = sp["test"]; assert [r["id"] for r in te] == ids
    flagged = lambda r: f"{r['subject']}/{r['block']}" in excl
    flag = {r["id"]: flagged(r) for r in te}
    picks, diff = pick(ids, sp_p, sp_l)
    ckf = ROOT / f"outputs/nextbrain_fold{k}_he/ckpt_best.pt"
    assert ck_sha is None or sha(ckf) == ck_sha, f"fold {k}: checkpoint sha256 differs from stored"
    meta = {f"{r['case_id']}/{r['block']}/{r['slice']}": r for r in csv.DictReader(open(ROOT / cfg["metadata"]))}

    def load(rid):
        m = meta[rid]; cd = root / f"Case{m['case_number']}"
        he = Image.open(cd / m[f"path_{TARGET}"]).convert("RGB"); mri = Image.open(cd / m["path_MRI"]).convert("L").resize(he.size, Image.BILINEAR)
        s = N / max(he.size); nw, nh = round(he.size[0] * s), round(he.size[1] * s); y0, x0 = (N - nh) // 2, (N - nw) // 2
        A = np.zeros((N, N), np.uint8); Bm = np.zeros((N, N, 3), np.uint8)
        A[y0:y0 + nh, x0:x0 + nw] = np.asarray(mri.resize((nw, nh), Image.BILINEAR)); Bm[y0:y0 + nh, x0:x0 + nw] = np.asarray(he.resize((nw, nh), Image.BILINEAR))
        return A, Bm

    # lookup fitted on training records minus flagged blocks (as recompute_baselines / closeout build_panels)
    lsum = np.zeros((256, 3)); lcnt = np.zeros(256)
    for r in sp["train"]:
        if flagged(r): continue
        A, Bm = load(r["id"]); m = A > 0
        for c in range(3): lsum[:, c] += np.bincount(A[m], weights=Bm[..., c][m].astype(np.float64), minlength=256)
        lcnt += np.bincount(A[m], minlength=256)
    have = np.where(lcnt > 0)[0]; lut = np.zeros((256, 3), np.float32)
    for c in range(3): lut[:, c] = np.interp(np.arange(256), have, lsum[have, c] / lcnt[have] / 255.0)
    G = networks.define_G(1, 3, cfg["ngf"], cfg["netG"], cfg["norm"], cfg["use_dropout"]); ck = torch.load(ckf, map_location="cpu", weights_only=False); G.load_state_dict(ck["G"]); G.eval()
    rows = []
    with torch.no_grad():
        for pos, i in picks:
            A, Bm = load(ids[i]); m = A > 0; T = Bm.astype(np.float32) / 255.0
            P = ((G(torch.from_numpy(A)[None, None].float().div(127.5).sub(1))[0] + 1) / 2).clamp(0, 1).permute(1, 2, 0).numpy().astype(np.float32)
            L = lut[A] * m[..., None]
            rows.append(dict(slice_id=ids[i], pos=pos, diff=float(diff[i]), l1p_s=float(sp_p[i]), l1l_s=float(sp_l[i]), l1p=float(np.abs(P - T)[m].mean()), l1l=float(np.abs(L - T)[m].mean()),
                             flagged=flag[ids[i]], A=A, P=P, L=L, T=T, gray=False))
    return dict(name=f"NextBrain fold {k} (test donor {te[0]['subject']})", rows=rows, n=len(ids), ckpt=f"best-validation epoch {ck.get('epoch')}", seed="1234", ckpt_path=str(ckf.relative_to(ROOT)), ckpt_sha=sha(ckf))


def ds003590():
    import torch
    from dataset2_common import d2, open_volumes
    from dataset2_score_test import build_G, fit_baselines
    torch.set_num_threads(2)
    seed = 20261111
    S = json.load(open(ROOT / "qc/dataset2_test_scores/seed20261111_final.json")); Bl = json.load(open(ROOT / "qc/dataset2_test_scores/baselines_test.json"))["results"]["gray_level_LUT"]["per_slice"]
    ids = S["per_slice"]["ids"]; assert ids == Bl["ids"]
    picks, diff = pick(ids, S["per_slice"]["L1"], Bl["L1"])
    ckp = ROOT / f"runs/dataset2_seed{seed}/ckpt_final.pt"; assert sha(ckp) == S["ckpt_sha256"], "ds003590 checkpoint sha256 differs from stored"
    doc = d2.load_frozen_split(repo_root=str(ROOT)); vols = open_volumes("~/practicum_data/ds003590/data", doc)
    tr = [k for k in doc["nonempty_slice_indices"]["train"] if k not in set(vols.empty)]; trA, trB = zip(*[vols.pair(k) for k in tr]); _, lut = fit_baselines(np.stack(trA), np.stack(trB))
    G, ck = build_G(json.load(open(ROOT / "configs/nextbrain_fold5_he.json")), ckp, torch.device("cpu"))
    rows = []
    with torch.no_grad():
        for pos, i in picks:
            A, Bm = vols.pair(int(ids[i])); m = Bm.max(axis=2) > 0; T = Bm.astype(np.float32) / 255.0
            P = ((G(torch.from_numpy(A)[None, None].float().div(127.5).sub(1))[0] + 1) / 2).clamp(0, 1).permute(1, 2, 0).numpy().astype(np.float32); L = lut[A]
            rows.append(dict(slice_id=f"z{ids[i]}", pos=pos, diff=float(diff[i]), l1p_s=float(S["per_slice"]["L1"][i]), l1l_s=float(Bl["L1"][i]), l1p=float(np.abs(P - T)[m].mean()), l1l=float(np.abs(L - T)[m].mean()),
                             flagged=False, A=A, P=P, L=L, T=T, gray=False))
    return dict(name="ds003590 (single subject, 2 held-out blocks)", rows=rows, n=len(ids), ckpt=f"final epoch {ck.get('epoch')}", seed=str(seed), ckpt_path=str(ckp.relative_to(ROOT)), ckpt_sha=sha(ckp))


def ahead(fold):
    import torch
    import dataset3_score_test as s3
    from dataset3_common import Dataset3Fold, fit_baselines
    from mpbench import dataset3_io as io
    torch.set_num_threads(2)
    seed = 20261115; T3 = ROOT / "outputs/dataset3/test_scores"
    S = json.load(open(T3 / f"fold{fold}_seed{seed}_final.json")); Bl = json.load(open(T3 / f"fold{fold}_baselines.json"))
    ids = S["ids"]; assert ids == Bl["ids"]; l1p = S["arms"]["pix2pix"]["L1"]; l1l = Bl["arms"]["gray_level_LUT"]["L1"]
    picks, diff = pick(ids, l1p, l1l)
    ckp = ROOT / f"runs/dataset3_fold{fold}_seed{seed}/ckpt_final.pt"; assert sha(ckp) == S["ckpt_sha256"], f"Ahead fold {fold} checkpoint sha256 differs from stored"
    F = Dataset3Fold(fold, data_dir="~/practicum_data/ahead", repo_root=str(ROOT)); _, trA, trB = F.arrays("train"); _, lut = fit_baselines(trA, trB)
    cfg = json.load(open(ROOT / "configs/dataset3_pix2pix_1ch.json")); G, ck = s3.load_G(ckp, cfg, torch.device("cpu"))
    vol = io.Dataset3Volume("~/practicum_data/ahead", F.test_donor, "thionin"); lo, hi = F.r2_test
    rows = []
    for pos, i in picks:
        k = int(ids[i].split("/y")[1]); A = io.to_grid(io.normalize(F._r_te.slice(k), lo, hi)); Bm = io.to_grid(io.normalize(vol.slice(k), 0.0, F.t_high)); m = Bm > 0; T = Bm.astype(np.float32) / 255.0
        P = s3.predict(G, [A], torch.device("cpu"))[0]; L = lut[A]
        rows.append(dict(slice_id=ids[i], pos=pos, diff=float(diff[i]), l1p_s=float(l1p[i]), l1l_s=float(l1l[i]), l1p=float(np.abs(P - T)[m].mean()), l1l=float(np.abs(L - T)[m].mean()),
                         flagged=False, A=A, P=P, L=L, T=T, gray=True))
    return dict(name=f"Ahead fold {fold} (train {F.train_donor}, test {F.test_donor})", rows=rows, n=len(ids), ckpt=f"final epoch {ck.get('epoch')}", seed=str(seed), ckpt_path=str(ckp.relative_to(ROOT)), ckpt_sha=sha(ckp))


# --------------------------------------------------------------------------- drawing
def draw(blocks, stem, input_desc, target_desc, extra_key=""):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    plt.rcParams.update({"pdf.fonttype": 42, "ps.fonttype": 42, "font.family": "DejaVu Sans"})
    rows = [(b, r) for b in blocks for r in b["rows"]]
    cols = [("Input", C["black"]), ("Pix2Pix", C["blue"]), ("Lookup", C["orange"]), ("Target", C["green"]), ("Pix2Pix error x4", C["verm"])]
    nr = len(rows); tile = 2.0
    fig = plt.figure(figsize=(5 * tile + 1.9, nr * tile + 1.15))
    gs = fig.add_gridspec(nr, 5, left=1.9 / (5 * tile + 1.9), right=0.995, top=1 - 0.45 / (nr * tile + 1.15), bottom=0.7 / (nr * tile + 1.15), wspace=0.02, hspace=0.03)
    for i, (b, r) in enumerate(rows):
        err = np.clip(np.abs(r["P"] - r["T"]) * 4, 0, 1)
        inm = r["A"] > 0   # display only: lookup shown inside the input tissue (L1 is scored on the target mask, unchanged)
        Ld = r["L"] * (inm[..., None] if r["L"].ndim == 3 else inm)
        ims = [r["A"], r["P"], Ld, r["T"], err]
        for j, im in enumerate(ims):
            ax = fig.add_subplot(gs[i, j]); ax.set_xticks([]); ax.set_yticks([])
            for s in ax.spines.values(): s.set_visible(False)
            if im.ndim == 2: ax.imshow(to_u8(im), cmap="gray", vmin=0, vmax=255, interpolation="nearest")
            else: ax.imshow(to_u8(im), interpolation="nearest")
            if i == 0: ax.set_title(cols[j][0], fontsize=10, fontweight="bold", color=cols[j][1])
        lab = f"{b['short']}\n{r['slice_id']}\n{r['pos']} of P2P-lookup\nL1 {r['l1p']:.3f} vs {r['l1l']:.3f}" + ("\nflagged block" if r["flagged"] else "")
        fig.text(1.8 / (5 * tile + 1.9), 1 - (0.45 + (i + 0.5) * tile) / (nr * tile + 1.15), lab, ha="right", va="center", fontsize=8, color=C["black"])
    ck = "; ".join(f"{b['short']}: {b['ckpt']}, seed {b['seed']}" for b in blocks)
    key = (f"Key: Input = {input_desc}. Pix2Pix = {ck}. Lookup = gray-level lookup (fit on training only). Target = histology section ({target_desc}). "
           f"Error = |prediction - target| x 4, clipped to [0, 1]. Rows = test slices at the 25th / 50th / 75th percentile of per-slice L1 difference (Pix2Pix minus lookup). {extra_key}")
    import textwrap
    fig.text(0.01, 0.6 / (nr * tile + 1.15), "\n".join(textwrap.wrap(key, 150)), ha="left", va="top", fontsize=7)
    fig.savefig(OUT / f"{stem}.png", dpi=300); fig.savefig(OUT / f"{stem}.pdf"); plt.close(fig)
    print("wrote", stem)
    return key


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--captions", action="store_true", help="append slice ids and selection rule to CAPTIONS.md"); ap.add_argument("--only", choices=("Q1", "Q2", "Q3"))
    a = ap.parse_args()
    specs = {"Q1": ("Q1_nextbrain", lambda: [dict(nextbrain(3), short="fold 3"), dict(nextbrain(5), short="fold 5")], "ex vivo MRI", "H&E", ""),
             "Q2": ("Q2_ds003590", lambda: [dict(ds003590(), short="ds003590")], "T2w MRI", "Nissl", "Single subject; the two held-out blocks are within-subject, not generalisable."),
             "Q3": ("Q3_ahead", lambda: [dict(ahead("A"), short="fold A"), dict(ahead("B"), short="fold B")], "R2*", "thionin", "")}
    index, keys, bad = [], {}, []
    for q, (stem, build, inp, tgt, extra) in specs.items():
        if a.only and q != a.only: continue
        blocks = build()
        for b in blocks:
            for r in b["rows"]:
                ok = abs(r["l1p"] - r["l1p_s"]) <= TOL and abs(r["l1l"] - r["l1l_s"]) <= TOL
                index.append(dict(panel=q, block=b["name"], n_test=b["n"], position=r["pos"], slice_id=r["slice_id"], l1_diff_p2p_minus_lookup=round(r["diff"], 6), pix2pix_L1_stored=round(r["l1p_s"], 6),
                                  pix2pix_L1_recomputed=round(r["l1p"], 6), lookup_L1_stored=round(r["l1l_s"], 6), lookup_L1_recomputed=round(r["l1l"], 6), in_flagged_block=r["flagged"], match=ok,
                                  checkpoint=b["ckpt_path"], ckpt_sha256=b["ckpt_sha"], seed=b["seed"]))
                if not ok: bad.append((q, b["name"], r["slice_id"]))
        if any(x[0] == q for x in bad): print(f"{q}: L1 MISMATCH vs stored; panel NOT drawn", flush=True); continue
        keys[q] = draw(blocks, stem, inp, tgt, extra)
    with open(OUT / "qualitative_selection.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(index[0].keys())); w.writeheader(); w.writerows(index)
    if a.captions and not bad:
        cp = OUT / "CAPTIONS.md"; txt = cp.read_text()
        if "## Q1 (Q1_nextbrain)" in txt: sys.exit("CAPTIONS.md already has Q1-Q3; not appending twice")
        L = ["", "## Qualitative panels Q1-Q3 (Q1_nextbrain, Q2_ds003590, Q3_ahead)",
             "Selection rule (fixed in code, not hand-picked): per dataset/fold, the stored test slices are ranked by per-slice L1 difference (Pix2Pix minus gray-level lookup; ascending; ties by slice id) and the slices at the",
             "25th / 50th / 75th percentile positions, index floor(q(n-1)+0.5), are shown. Selection reads stored scores only. No prediction arrays were stored, so the nine/three selected slices per panel were run once through the stored",
             "checkpoint (inference only, no training or re-scoring; recomputed Pix2Pix and lookup L1 were checked against the stored per-slice L1, tolerance 2e-4). Reading those test targets is an extra look at the selected test slices.",
             "Illustrative, not evidence of generalisation; descriptive only. No significance claim. See `qualitative_selection.csv` for stored vs recomputed L1.", ""]
        for q, (stem, *_r) in specs.items():
            if a.only and q != a.only: continue
            L.append(f"### {q} ({stem})")
            for blk in dict.fromkeys(x["block"] for x in index if x["panel"] == q):
                rr = [x for x in index if x["panel"] == q and x["block"] == blk]
                L.append(f"- {blk}, n_test = {rr[0]['n_test']}: " + "; ".join(f"{x['position']} = {x['slice_id']} (diff {x['l1_diff_p2p_minus_lookup']:+.4f}{', flagged block' if x['in_flagged_block'] else ''})" for x in rr))
            L.append(f"- {keys[q]}"); L.append("")
        cp.write_text(txt.rstrip("\n") + "\n" + "\n".join(L))
    print("BAD:", bad); sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
