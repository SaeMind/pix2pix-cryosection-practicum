#!/usr/bin/env python3
"""closeout_checklist.py: milestone checklist with evidence paths and PASS/FAIL per row. Unlocked tooling; exit code 1 if any row FAILs.
usage: python closeout_checklist.py [--root .] [--manifest MANIFEST_SHA256.txt] [--closeout-dir DIR] [--out PATH.md]

Rows: (1) 5 folds trained to epoch 100; (2) fold 5 scored once per checkpoint (best and final); (3) consolidated table complete (no PENDING);
(4) figure png + pdf; (5) sha256 manifest present, no MISSING entry for a required item (results, fold 5 scores, locks, table, figure, pip freeze), every entry re-verifies; (6) an annotated tag exists whose message names nextbrain-fold3-oct30 and contains 'not merged to master' (case-insensitive), and whose commit is an ancestor of, or equal to, HEAD.
Fold 5 access is existence-only plus the `epoch` column of its history.csv: no metric, no results file and no test image is opened by this script."""
import argparse, csv, hashlib, re, subprocess, sys
from pathlib import Path


def last_epoch(path):
    ep = None
    with open(path, newline="") as f:
        rd = csv.reader(f); i = next(rd).index("epoch")           # positional: only the epoch field of each row is taken; no other column is parsed, kept or printed
        for row in rd:
            if row: ep = int(row[i])
    return ep


REQUIRED = ("results.json", "score_best.json", "score_final.json", "LOCK_HASHES.txt", "results_consolidated", "val_curves", "pip_freeze")   # MISSING entries for these fail the row; others (e.g. eval.log of a fold) are informational


def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def check(root, manifest, cdir=None):
    cdir = Path(cdir).resolve() if cdir else root / "outputs/closeout"; rel = lambda p: str(p.relative_to(root)) if p.is_relative_to(root) else str(p)
    rows = []
    # 1. folds trained to epoch 100
    det, ev, ok = [], [], True
    for k in range(1, 6):
        h = root / f"outputs/nextbrain_fold{k}_he/history.csv"; done = root / ("runs/fold5/TRAINING_DONE" if k == 5 else f"outputs/nextbrain_fold{k}_he/TRAINING_DONE"); ev += [str(h.relative_to(root)), str(done.relative_to(root))]
        e = last_epoch(h) if h.exists() else None; good = e is not None and e >= 100 and done.exists(); ok &= good; det.append(f"fold {k}: last epoch {e}, TRAINING_DONE {'yes' if done.exists() else 'NO'}")
    rows.append(("5 folds trained to epoch 100", ev, ok, "; ".join(det)))
    # 2. fold 5 scored once per checkpoint
    ev, ok, det = [], True, []
    for ck in ("best", "final"):
        j = root / f"outputs/nextbrain_fold5_he/score_{ck}.json"; s = root / f"outputs/nextbrain_fold5_he/.scored_{ck}"; ev += [str(j.relative_to(root)), str(s.relative_to(root))]
        good = j.exists() and s.exists(); ok &= good; det.append(f"{ck}: score file {'yes' if j.exists() else 'NO'}, once-only sentinel {'yes' if s.exists() else 'NO'}")
    rows.append(("fold 5 scored once per checkpoint (best, final)", ev, ok, "; ".join(det)))
    # 3. consolidated table
    csvp = cdir / "results_consolidated.csv"; mdp = cdir / "results_consolidated.md"
    if csvp.exists() and mdp.exists():
        with open(csvp, newline="") as f: sts = [r["status"] for r in csv.DictReader(f)]
        npend = sum(s == "PENDING" for s in sts); ok = npend == 0 and len(sts) > 0; det = f"{len(sts)} rows, {npend} PENDING, {sum(s == 'CONFIRMATORY' for s in sts)} CONFIRMATORY"
    else: ok, det = False, "table files missing"
    rows.append(("consolidated results table", [rel(csvp), rel(mdp)], ok, det))
    # 4. figure
    fp = [cdir / "val_curves_5folds.png", cdir / "val_curves_5folds.pdf"]
    ok = all(p.exists() and p.stat().st_size > 0 for p in fp); rows.append(("validation-curve figure (png + pdf)", [rel(p) for p in fp], ok, "present" if ok else "missing or empty"))
    # 5. manifest
    if manifest.exists():
        ents = [(m.group(1), m.group(2)) for l in manifest.read_text().splitlines() if (m := re.match(r"^([0-9a-f]{64})  (.+)$", l))]
        miss = [l.split("  ", 1)[1] for l in manifest.read_text().splitlines() if l.startswith("MISSING")]; req = [m for m in miss if any(t in m for t in REQUIRED)]
        bad = [p for h, p in ents if not (root / p).exists() or sha(root / p) != h]
        ok = bool(ents) and not req and not bad; det = f"{len(ents)} entries, {len(miss)} MISSING patterns ({len(req)} required: {req[:4]}), {len(bad)} failing re-hash" + (f" ({bad[:3]})" if bad else "")
    else: ok, det = False, "manifest missing"
    rows.append(("sha256 manifest verifies", [str(manifest.relative_to(root)) if manifest.is_relative_to(root) else str(manifest)], ok, det))
    # 6. annotated tag naming the source branch, ancestor-or-equal of HEAD (relaxed from "tag at HEAD": close-out artifacts are committed after the tag because outputs/ is git-ignored)
    g = lambda *x: subprocess.run(["git", "-C", str(root), *x], capture_output=True, text=True)
    good, seen = [], []
    for ln in g("tag", "--list", "--format=%(refname:short) %(objecttype)").stdout.splitlines():
        name, _, otype = ln.partition(" ")
        if otype != "tag": seen.append(f"{name} (lightweight)"); continue
        msg = g("tag", "--list", "--format=%(contents)", name).stdout; commit = g("rev-parse", f"{name}^{{commit}}").stdout.strip()
        named = "nextbrain-fold3-oct30" in msg and "not merged to master" in msg.lower(); anc = bool(commit) and g("merge-base", "--is-ancestor", commit, "HEAD").returncode == 0
        seen.append(f"{name} (annotated, message ok: {named}, ancestor-or-equal of HEAD: {anc})")
        if named and anc: good.append(f"{name} -> {commit[:7]}")
    rows.append(("annotated tag (names nextbrain-fold3-oct30, 'not merged to master'; ancestor-or-equal of HEAD)", ["git tag --list", "git rev-parse <tag>^{commit}", "git merge-base --is-ancestor <tag> HEAD"], bool(good), "; ".join(good) if good else ("; ".join(seen) if seen else "no tag")))
    return rows


def render(rows):
    L = ["# Milestone close-out checklist", "", "| # | item | result | evidence | detail |", "|---|---|---|---|---|"]
    for i, (item, ev, ok, det) in enumerate(rows, 1): L.append(f"| {i} | {item} | **{'PASS' if ok else 'FAIL'}** | {'<br>'.join('`' + e + '`' for e in ev)} | {det} |")
    n = sum(ok for _, _, ok, _ in rows); L += ["", f"{n}/{len(rows)} PASS."]; return "\n".join(L)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0]); ap.add_argument("--root", default="."); ap.add_argument("--manifest"); ap.add_argument("--out"); ap.add_argument("--closeout-dir", help="where the table and figure are (default <root>/outputs/closeout)"); a = ap.parse_args(argv)
    root = Path(a.root).resolve(); manifest = Path(a.manifest).resolve() if a.manifest else root / "MANIFEST_SHA256.txt"; rows = check(root, manifest, a.closeout_dir); text = render(rows); print(text)
    if a.out: Path(a.out).write_text(text + "\n")
    return 0 if all(ok for _, _, ok, _ in rows) else 1


if __name__ == "__main__":
    sys.exit(main())
