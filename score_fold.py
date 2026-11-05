#!/usr/bin/env python3
"""Fold 5 scoring, pre-registered in PROTOCOL_FOLD5.md. Folds 1-4 are scored by scripts/eval_nextbrain_test_fold.py, which is NOT changed.
usage: python score_fold.py --checkpoint {best,final} --root ~/Data/NextBrain [--config configs/nextbrain_fold5_he.json] [--out_dir outputs/nextbrain_fold5_he]

Refuses to run unless ALL of these hold (checked before torch is imported and before any test image is opened):
  1. every entry of LOCK_HASHES.txt verifies (same check as `shasum -a 256 -c LOCK_HASHES.txt`);
  2. the tracked source/config/protocol/lock files (SCOPE below) are clean and tracked (outputs/ and runs/ are excluded by design; ignored files are covered by hashes);
  3. the protocol commit named in LOCK_HASHES.txt is an ancestor of HEAD, and the protocol, folds1-4_sha256.txt and this script match that commit byte for byte;
  4. runs/fold5/TRAINING_DONE exists and the requested checkpoint exists;
  5. no .scored_<checkpoint> sentinel exists. The sentinel is created atomically BEFORE the first test image is read, so each checkpoint is scored at most once (a crash consumes it; recover only via a dated Deviation entry).
Scoring code (load, metrics, boot, baselines) is copied from scripts/eval_nextbrain_test_fold.py and scripts/nextbrain_baselines_harness_grid_folds.py; the paired statistics are new and defined in PROTOCOL_FOLD5.md."""
import argparse, csv, hashlib, json, os, re, subprocess, sys, time
from pathlib import Path

REPO = Path(__file__).resolve().parent
os.chdir(REPO)
SCOPE = ["scripts", "configs", "models", "util", "data", "options", "train.py", "test.py", "PROTOCOL_FOLD5.md", "LOCK_HASHES.txt", "folds1-4_sha256.txt", "score_fold.py"]
MUST_BE_TRACKED = ["PROTOCOL_FOLD5.md", "LOCK_HASHES.txt", "folds1-4_sha256.txt", "score_fold.py"]
MUST_MATCH_COMMIT = ["PROTOCOL_FOLD5.md", "folds1-4_sha256.txt", "score_fold.py"]
CKPT = {"best": "ckpt_best.pt", "final": "ckpt_final_ep100.pt"}


def refuse(msg):
    sys.exit(f"REFUSED: {msg}")


def sha(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def git(*args):
    return subprocess.run(["git", *args], capture_output=True, text=True, cwd=REPO)


def guards(checkpoint, out_dir):
    if not (REPO / "LOCK_HASHES.txt").exists():
        refuse("LOCK_HASHES.txt is missing")
    commit, entries = None, []
    for line in (REPO / "LOCK_HASHES.txt").read_text().splitlines():
        m = re.match(r"#\s*protocol_commit:\s*([0-9a-f]{40})\s*$", line)
        if m: commit = m.group(1)
        m = re.match(r"([0-9a-f]{64})  (\S.*)$", line)
        if m: entries.append((m.group(1), m.group(2)))
    if commit is None or not entries:
        refuse("LOCK_HASHES.txt has no '# protocol_commit:' line or no hash entries")
    for h, p in entries:   # 1. hashes
        if not (REPO / p).is_file() or sha(REPO / p) != h:
            refuse(f"LOCK_HASHES.txt entry does not verify: {p}")
    need = {"PROTOCOL_FOLD5.md", "score_fold.py", "folds1-4_sha256.txt", "splits/nextbrain_fold5.json"}
    if not need <= {p for _, p in entries}:
        refuse(f"LOCK_HASHES.txt lacks entries for {sorted(need - {p for _, p in entries})}")
    st = git("status", "--porcelain", "--untracked-files=all", "--", *SCOPE)   # 2. clean tracked tree
    if st.returncode != 0 or st.stdout.strip():
        refuse("tracked source/config/protocol files are not clean:\n" + st.stdout + st.stderr)
    tr = git("ls-files", "--error-unmatch", *MUST_BE_TRACKED)
    if tr.returncode != 0:
        refuse("protocol/lock/scoring files are not all tracked in git:\n" + tr.stderr)
    if git("cat-file", "-e", f"{commit}^{{commit}}").returncode != 0:   # 3. ancestry + byte match
        refuse(f"protocol commit {commit} does not exist")
    if git("merge-base", "--is-ancestor", commit, "HEAD").returncode != 0:
        refuse(f"protocol commit {commit} is not an ancestor of HEAD")
    for p in MUST_MATCH_COMMIT:
        blob = subprocess.run(["git", "show", f"{commit}:{p}"], capture_output=True, cwd=REPO)
        if blob.returncode != 0 or hashlib.sha256(blob.stdout).hexdigest() != sha(REPO / p):
            refuse(f"{p} differs from its version at the protocol commit {commit}")
    if not (REPO / "runs/fold5/TRAINING_DONE").exists():   # 4. training finished, checkpoint present
        refuse("runs/fold5/TRAINING_DONE is missing (training not verified finished)")
    ck = Path(out_dir) / CKPT[checkpoint]
    if not ck.is_file():
        refuse(f"checkpoint not found: {ck}")
    sentinel = Path(out_dir) / f".scored_{checkpoint}"   # 5. one score per checkpoint
    try:
        fd = os.open(sentinel, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
    except FileExistsError:
        refuse(f"{sentinel} exists: this checkpoint has already been scored (or a scoring run started); it is allowed exactly once")
    head = git("rev-parse", "HEAD").stdout.strip()
    os.write(fd, f"{time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())} checkpoint={checkpoint} head={head} protocol_commit={commit}\n".encode()); os.close(fd)
    return commit, head, ck, sha(REPO / "LOCK_HASHES.txt")


ap = argparse.ArgumentParser(); ap.add_argument("--checkpoint", required=True, choices=["best", "final"]); ap.add_argument("--root", required=True)
ap.add_argument("--config", default="configs/nextbrain_fold5_he.json"); ap.add_argument("--out_dir", default="outputs/nextbrain_fold5_he"); a = ap.parse_args()
if a.config != "configs/nextbrain_fold5_he.json" or a.out_dir.rstrip("/") != "outputs/nextbrain_fold5_he":
    refuse("this script is fixed to configs/nextbrain_fold5_he.json and outputs/nextbrain_fold5_he (the hashes in LOCK_HASHES.txt are for fold 5)")
PROTOCOL_COMMIT, HEAD, CKPT_PATH, LOCK_SHA = guards(a.checkpoint, a.out_dir)

import numpy as np                                                    # noqa: E402  (imported only after the guards pass)
import torch                                                          # noqa: E402
from PIL import Image                                                 # noqa: E402
from scipy.stats import wilcoxon                                      # noqa: E402
from skimage.metrics import structural_similarity as ssim            # noqa: E402
sys.path.insert(0, "."); from models import networks                  # noqa: E402

cfg = json.load(open(a.config)); od = Path(a.out_dir); root = Path(a.root).expanduser()
assert cfg["fold"] == 5 and cfg["splits"] == "splits/nextbrain_fold5.json"
excl = set(cfg["exclude_blocks"]); N = cfg["image_size"]; TARGET = cfg["target"]
S = json.load(open(cfg["splits"])); te = S["test"]
flagged = lambda r: f"{r['subject']}/{r['block']}" in excl
meta = {f"{r['case_id']}/{r['block']}/{r['slice']}": r for r in csv.DictReader(open(cfg["metadata"]))}
dev = torch.device("cuda" if torch.cuda.is_available() else "mps" if torch.backends.mps.is_available() else "cpu")
ck = torch.load(CKPT_PATH, map_location="cpu", weights_only=False); ck_sha = sha(CKPT_PATH)
if a.checkpoint == "final": assert ck["epoch"] == 100, ck["epoch"]
G = networks.define_G(1, 3, cfg["ngf"], cfg["netG"], cfg["norm"], cfg["use_dropout"]).to(dev); G.load_state_dict(ck["G"]); G.eval()


def load(rid):   # copy of load() in scripts/eval_nextbrain_test_fold.py (harness grid)
    m = meta[rid]; cd = root / f"Case{m['case_number']}"
    he = Image.open(cd / m[f"path_{TARGET}"]).convert("RGB"); mri = Image.open(cd / m["path_MRI"]).convert("L").resize(he.size, Image.BILINEAR)
    s = N / max(he.size); nw, nh = round(he.size[0] * s), round(he.size[1] * s); y0, x0 = (N - nh) // 2, (N - nw) // 2
    A = np.zeros((N, N), np.uint8); B = np.zeros((N, N, 3), np.uint8)
    A[y0:y0 + nh, x0:x0 + nw] = np.asarray(mri.resize((nw, nh), Image.BILINEAR)); B[y0:y0 + nh, x0:x0 + nw] = np.asarray(he.resize((nw, nh), Image.BILINEAR))
    return A, B


def metrics(pred, tgt, mask):   # copy from scripts/eval_nextbrain_test_fold.py
    d = np.abs(pred - tgt)[mask]; l1 = float(d.mean()); mse = float(((pred - tgt)[mask] ** 2).mean())
    _, smap = ssim(tgt, pred, channel_axis=2, data_range=1.0, full=True)
    return l1, float(smap.mean(axis=2)[mask].mean()), float(10 * np.log10(1.0 / max(mse, 1e-12)))


def boot(vals, blocks, B=10000):   # copy from scripts/eval_nextbrain_test_fold.py: block-clustered bootstrap, RandomState(12345)
    ub = sorted(set(blocks)); idx = {b: i for i, b in enumerate(ub)}; bi = np.array([idx[b] for b in blocks])
    sums = np.bincount(bi, weights=vals, minlength=len(ub)); cnt = np.bincount(bi, minlength=len(ub))
    draw = np.random.RandomState(12345).randint(0, len(ub), size=(B, len(ub)))
    m = sums[draw].sum(1) / cnt[draw].sum(1)
    return [float(np.percentile(m, 2.5)), float(np.percentile(m, 97.5))]


# baselines: fit on training records minus flagged blocks (copy of the fit in scripts/nextbrain_baselines_harness_grid_folds.py)
tr = [r["id"] for r in S["train"] if not flagged(r)]
assert not set(tr) & {r["id"] for r in te}
msum = np.zeros((N, N, 3), np.float64); lsum = np.zeros((256, 3)); lcnt = np.zeros(256)
for rid in tr:
    A, B = load(rid); m = A > 0; msum += B
    for c in range(3): lsum[:, c] += np.bincount(A[m], weights=B[..., c][m].astype(np.float64), minlength=256)
    lcnt += np.bincount(A[m], minlength=256)
mean_img = (msum / len(tr) / 255.0).astype(np.float32); have = np.where(lcnt > 0)[0]; lut = np.zeros((256, 3), np.float32)
for c in range(3): lut[:, c] = np.interp(np.arange(256), have, lsum[have, c] / lcnt[have] / 255.0)

METS = ("L1", "SSIM", "PSNR"); METHODS = ("pix2pix", "mean_train_target", "gray_level_LUT"); per = {k: {m: [] for m in METS} for k in METHODS}
with torch.no_grad():
    for r in te:
        A, B = load(r["id"]); m = A > 0; tgt = B.astype(np.float32) / 255.0
        pr = ((G(torch.from_numpy(A)[None, None].float().div(127.5).sub(1).to(dev))[0] + 1) / 2).clamp(0, 1).permute(1, 2, 0).cpu().numpy().astype(np.float32)
        for k, p in (("pix2pix", pr), ("mean_train_target", mean_img), ("gray_level_LUT", lut[A] * m[..., None])):
            for mn, x in zip(METS, metrics(p, tgt, m)): per[k][mn].append(x)
ids = [r["id"] for r in te]; blocks = [f"{r['subject']}/{r['block']}" for r in te]; keep = np.array([not flagged(r) for r in te])


def paired(metric, comp, sel):
    d = (np.array(per["pix2pix"][metric]) - np.array(per[comp][metric]))[sel]; b = [x for x, s in zip(blocks, sel) if s]
    w = wilcoxon(d, alternative="two-sided")   # sensitivity only; slices within a block are not independent
    return dict(mean_diff=float(d.mean()), ci95_block_bootstrap=boot(d, b), wilcoxon_signed_rank_two_sided_p=float(w.pvalue), wilcoxon_statistic=float(w.statistic),
                n_slices=int(sel.sum()), n_blocks=len(set(b)), frac_slices_pix2pix_better=float((d < 0).mean() if metric != "SSIM" and metric != "PSNR" else (d > 0).mean()))


def desc(k, metric, sel):
    v = np.array(per[k][metric])[sel]; b = [x for x, s in zip(blocks, sel) if s]
    return dict(mean=float(v.mean()), sd=float(v.std(ddof=1)), ci95_block_bootstrap=boot(v, b), n_slices=int(sel.sum()), n_blocks=len(set(b)))


whole = np.ones(len(te), bool)
res = dict(fold=5, checkpoint=a.checkpoint, checkpoint_file=CKPT_PATH.name, checkpoint_sha256=ck_sha, checkpoint_epoch=int(ck["epoch"]), best_val_L1=ck.get("val_L1"),
           protocol_commit=PROTOCOL_COMMIT, head_commit=HEAD, lock_hashes_sha256=LOCK_SHA, scored_utc=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), test_case=te[0]["subject"], n_test=len(te), n_test_flagged=int((~keep).sum()),
           primary_endpoint=dict(definition="mean over all test slices of (L1_pix2pix - L1_gray_level_LUT); negative favours Pix2Pix", result=paired("L1", "gray_level_LUT", whole)),
           secondary_paired={f"{m}|{c}": paired(m, c, whole) for m in METS for c in ("gray_level_LUT", "mean_train_target") if (m, c) != ("L1", "gray_level_LUT")},
           descriptive_whole={k: {m: desc(k, m, whole) for m in METS} for k in METHODS},
           descriptive_excluding_block_EX9_19_48={k: {m: desc(k, m, keep) for m in METS} for k in METHODS},
           paired_excluding_block_EX9_19_48={f"{m}|{c}": paired(m, c, keep) for m in METS for c in ("gray_level_LUT", "mean_train_target")},
           per_slice=per, per_slice_ids=ids)
json.dump(res, open(od / f"score_{a.checkpoint}.json", "w"), indent=1)
p = res["primary_endpoint"]["result"]
print(f"PRIMARY ({a.checkpoint}): L1 diff vs gray_level_LUT = {p['mean_diff']:+.4f}, block-bootstrap 95% CI [{p['ci95_block_bootstrap'][0]:+.4f}, {p['ci95_block_bootstrap'][1]:+.4f}], Wilcoxon p = {p['wilcoxon_signed_rank_two_sided_p']:.3g}, n_slices {p['n_slices']}, n_blocks {p['n_blocks']}")
print(f"wrote {od / ('score_' + a.checkpoint + '.json')}")
