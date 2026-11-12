"""Synthetic fixtures (random small PNGs, metadata CSV in the NextBrain column layout, fold JSONs). No real data is used or embedded.
CLI: python -m mpbench._synthetic --out DIR   (writes DIR/data/, DIR/metadata.csv, DIR/split_clean.json, DIR/split_bad_subject.json, DIR/split_bad_block.json)"""
from __future__ import annotations
import argparse, csv, hashlib, json
from pathlib import Path

COLUMNS = ["case_id", "case_number", "block", "slice", "path_MRI", "path_HE", "path_LFB", "size_MRI", "size_HE", "size_LFB", "sizes_match_MRI_HE_LFB",
           "correspondence_status", "complete_nonempty_triplet", "sha256_MRI", "visual_qc_status"]
SUBJECTS = ("S1", "S2", "S3")   # S1, S2 train/val; S3 test
BLOCKS = ("01", "02", "03")
N_SLICES = 3


def make_dataset(out_dir, size=(40, 32), seed=0) -> Path:
    """Write random PNGs under out_dir/data/Case{n}/... and return the metadata CSV path (out_dir/metadata.csv)."""
    import numpy as np
    from PIL import Image
    out = Path(out_dir); data = out / "data"; rng = np.random.default_rng(seed); rows = []
    w, h = size
    for n, subj in enumerate(SUBJECTS, start=1):
        for b in BLOCKS:
            for z in range(N_SLICES):
                rel = {m: f"{subj}/histology/{b}/slices_{m}/slice_{z:02d}.png" for m in ("MRI", "HE", "LFB")}
                for m, p in rel.items():
                    arr = rng.integers(1, 255, (h, w) if m == "MRI" else (h, w, 3), dtype=np.uint8)
                    f = data / f"Case{n}" / p; f.parent.mkdir(parents=True, exist_ok=True); Image.fromarray(arr).save(f)
                sha = hashlib.sha256((data / f"Case{n}" / rel["MRI"]).read_bytes()).hexdigest()
                rows.append(dict(case_id=subj, case_number=n, block=b, slice=f"slice_{z:02d}", path_MRI=rel["MRI"], path_HE=rel["HE"], path_LFB=rel["LFB"],
                                 size_MRI=f"{w}x{h}", size_HE=f"{w}x{h}", size_LFB=f"{w}x{h}", sizes_match_MRI_HE_LFB="True", correspondence_status="complete",
                                 complete_nonempty_triplet="True", sha256_MRI=sha, visual_qc_status="NOT_REVIEWED"))
    csv_path = out / "metadata.csv"
    with open(csv_path, "w", newline="") as f:
        wr = csv.DictWriter(f, fieldnames=COLUMNS); wr.writeheader(); wr.writerows(rows)
    return csv_path


def _rec(row):
    return {"id": f"{row['case_id']}/{row['block']}/{row['slice']}", "subject": row["case_id"], "z": int(row["slice"].split("_")[1]), "hash": row["sha256_MRI"], "block": row["block"]}


def make_split(csv_path, kind="clean") -> dict:
    """kind: clean | subject_overlap (a test-subject record also in train) | val_block_in_train (a validation block also present in train)."""
    rows = list(csv.DictReader(open(csv_path)))
    tr = [_rec(r) for r in rows if r["case_id"] in ("S1", "S2") and r["block"] != "03"]
    va = [_rec(r) for r in rows if r["case_id"] in ("S1", "S2") and r["block"] == "03"]
    te = [_rec(r) for r in rows if r["case_id"] == "S3"]
    if kind == "subject_overlap":
        extra = dict(tr[0]); extra.update(id="S3/00/extra_train", subject="S3", hash="x" * 64); tr.append(extra)
    elif kind == "val_block_in_train":
        extra = dict(va[0]); extra.update(id=f"{va[0]['subject']}/03/extra_train", hash="y" * 64); tr.append(extra)
    elif kind != "clean":
        raise ValueError(kind)
    return {"fold": 1, "test_case_number": 3, "train": tr, "val": va, "test": te}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(); ap.add_argument("--out", required=True); a = ap.parse_args(argv)
    csv_path = make_dataset(a.out)
    for kind, name in (("clean", "split_clean.json"), ("subject_overlap", "split_bad_subject.json"), ("val_block_in_train", "split_bad_block.json")):
        json.dump(make_split(csv_path, kind), open(Path(a.out) / name, "w"))
    print(f"synthetic fixtures written to {a.out}"); return 0


if __name__ == "__main__":
    raise SystemExit(main())
