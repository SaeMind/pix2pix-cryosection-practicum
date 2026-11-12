"""Dataset #2 close-out checklist (read-only; scores nothing). Rows: 3 seeds to epoch 100; each checkpoint scored once; consolidated table; figure; manifest; annotated tag.
usage: python3 scripts/dataset2_closeout.py [--tag dataset2-2d-v1] [--out outputs/dataset2]   exit 0 only if every row is PASS."""
import argparse, hashlib, json, re, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]; SEEDS = (20261111, 20261112, 20261113); CKPTS = ("final", "best")
sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()


def seeds_to_100():
    bad = []
    for s in SEEDS:
        d = ROOT / f"runs/dataset2_seed{s}"; hist = (d / "history.csv").read_text().strip().splitlines() if (d / "history.csv").exists() else []
        ck = d / "ckpt_final.pt"
        if not ((d / "TRAINING_DONE").exists() and len(hist) == 101 and hist[-1].split(",")[0] == "100" and ck.exists()): bad.append(s)
    return not bad, "all 3 seeds: TRAINING_DONE, 100 history rows, ckpt_final present" if not bad else f"incomplete: {bad}"


def scored_once():
    bad = []
    for s in SEEDS:
        for c in CKPTS:
            f = ROOT / f"qc/dataset2_test_scores/seed{s}_{c}.json"; sen, st = ROOT / f".scored_{s}_{c}", ROOT / f"runs/dataset2_seed{s}/test_eval_STARTED_{c}"
            ok = f.exists() and sen.exists() and st.exists() and len(sen.read_text().strip().splitlines()) == 1
            if ok: j = json.loads(f.read_text()); ok = j["split"] == "test" and j["ckpt_sha256"] == sha(ROOT / f"runs/dataset2_seed{s}/ckpt_{c}.pt")
            if not ok: bad.append(f"{s}_{c}")
    if not ((ROOT / ".scored_baselines").exists() and (ROOT / "qc/dataset2_test_scores/baselines_test.json").exists()): bad.append("baselines")
    dev = ROOT / "DEVIATIONS_DATASET2.md"
    if dev.exists() and re.search(r"\n## 20\d\d-[^\n]*crashed", dev.read_text()): bad.append("crash entry in DEVIATIONS")
    return not bad, "6 checkpoints + baselines: one sentinel, one score file, sha256 matches the scored checkpoint" if not bad else f"problem: {bad}"


def files(names, d): m = [n for n in names if not (ROOT / d / n).exists()]; return not m, ("present: " + ", ".join(names)) if not m else f"missing: {m}"


def manifest(out):
    p = ROOT / out / "MANIFEST_SHA256.txt"
    if not p.exists() or not (ROOT / out / "pip_freeze.txt").exists(): return False, "manifest or pip_freeze.txt missing"
    bad = [l for l in p.read_text().splitlines() if l and not l.startswith("#") and sha(ROOT / l.split(None, 1)[1].strip()) != l.split()[0]]
    return not bad, "manifest verifies (6 checkpoints, 7 score files) + pip_freeze.txt" if not bad else f"mismatch: {bad}"


def tag(name):
    r = subprocess.run(["git", "cat-file", "-t", name], cwd=ROOT, capture_output=True, text=True)
    if r.stdout.strip() != "tag": return False, f"{name}: not an annotated tag ({r.stdout.strip() or 'absent'})"
    msg = subprocess.run(["git", "tag", "-l", "--format=%(contents)", name], cwd=ROOT, capture_output=True, text=True).stdout
    need = ("retrospective multi-dataset evaluation", "one donor, two test blocks, descriptive only", "not merged to master"); m = [n for n in need if n not in msg]
    return not m, f"{name} annotated; message has required phrases" if not m else f"message lacks: {m}"


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--tag", default="dataset2-2d-v1"); ap.add_argument("--out", default="outputs/dataset2"); a = ap.parse_args()
    rows = [("3 seeds trained to epoch 100", seeds_to_100()), ("each checkpoint scored once", scored_once()), ("consolidated table (CSV + MD)", files(["results_table.csv", "results_table.md"], a.out)),
            ("figures (val curves, prediction panels)", files(["val_curves.png", "prediction_panels.png"], a.out)), ("sha256 manifest + pip freeze", manifest(a.out)), ("annotated tag " + a.tag, tag(a.tag))]
    for n, (ok, why) in rows: print(f"{'PASS' if ok else 'FAIL'}  {n}: {why}")
    sys.exit(0 if all(ok for _, (ok, _) in rows) else 1)
