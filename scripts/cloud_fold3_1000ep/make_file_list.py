#!/usr/bin/env python3
"""List the NextBrain image files fold 3 training needs (train + validation records minus the two excluded blocks; MRI and H&E only; NO test-donor files),
relative to the NextBrain root, for  rsync -a --files-from=files_needed.txt  (avoids copying the ~20 GB archive).  Reads only the repo's split and metadata CSV.
usage: python make_file_list.py --repo /path/to/repo > files_needed.txt"""
import argparse, csv, json
from pathlib import Path
ap = argparse.ArgumentParser(); ap.add_argument("--repo", default=str(Path(__file__).resolve().parents[2])); a = ap.parse_args(); repo = Path(a.repo)
S = json.load(open(repo / "splits/nextbrain_fold3.json")); excl = {"P85-18/28", "EX9-19/48"}
meta = {f"{r['case_id']}/{r['block']}/{r['slice']}": r for r in csv.DictReader(open(repo / "outputs/nextbrain_metadata/nextbrain_all_cases.csv"))}
seen = set()
for r in S["train"] + S["val"]:
    if f"{r['subject']}/{r['block']}" in excl: continue
    m = meta[r["id"]]
    for k in ("path_MRI", "path_HE"): seen.add(f"Case{m['case_number']}/{m[k]}")
print("\n".join(sorted(seen)))
