"""Loader: read a metadata CSV (through an adapter) and a fold JSON, and iterate pairs with paths resolved under a user-supplied root.

Records never contain absolute paths; the root is joined only at iteration time.
CLI: python -m mpbench.loader --meta <csv> --root <data dir> [--adapter nextbrain] [--fold <fold.json> --split train|val|test]
"""
from __future__ import annotations
import argparse, json
from dataclasses import dataclass
from pathlib import Path
from typing import Iterator, Optional


@dataclass(frozen=True)
class Fold:
    fold: object
    ids: dict          # split name -> set of record ids ("subject/block/slice_NN")
    raw: dict          # the parsed JSON


@dataclass(frozen=True)
class Pair:
    record: object
    input_files: dict  # modality -> Path under root
    target_file: Path


def read_metadata(csv_path, adapter: str = "nextbrain", **kw) -> list:
    if adapter == "nextbrain":
        from .adapters import nextbrain as mod
    elif adapter == "digimouse":
        from .adapters import digimouse as mod
    else:
        raise ValueError(f"unknown adapter {adapter!r}")
    return mod.records_from_csv(csv_path, **kw)


def read_fold(path) -> Fold:
    d = json.load(open(path))
    ids = {s: {r["id"] if isinstance(r, dict) else r for r in d.get(s, [])} for s in ("train", "val", "test")}
    return Fold(fold=d.get("fold"), ids=ids, raw=d)


def iter_pairs(records, root, fold: Optional[Fold] = None, split: Optional[str] = None, stain: Optional[str] = None, check_exists: bool = True) -> Iterator[Pair]:
    root = Path(root).expanduser()
    if (fold is None) != (split is None): raise ValueError("fold and split must be given together")
    keep = fold.ids[split] if fold is not None else None
    for r in records:
        if keep is not None and r.record_id not in keep: continue
        if stain is not None and r.target_stain != stain: continue
        p = Pair(r, {m: root / rel for m, rel in r.input_paths.items()}, root / r.target_path)
        if check_exists:
            for f in (*p.input_files.values(), p.target_file):
                if not f.is_file(): raise FileNotFoundError(f"{r.record_id}: missing file under root: {f}")
        yield p


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0]); ap.add_argument("--meta", required=True); ap.add_argument("--root", required=True)
    ap.add_argument("--adapter", default="nextbrain"); ap.add_argument("--fold"); ap.add_argument("--split", choices=["train", "val", "test"]); ap.add_argument("--stain")
    ap.add_argument("--check-exists", action="store_true", help="require every file to exist under --root (default: metadata only)"); a = ap.parse_args(argv)
    recs = read_metadata(a.meta, a.adapter); fold = read_fold(a.fold) if a.fold else None
    n = sum(1 for _ in iter_pairs(recs, a.root, fold, a.split, a.stain, a.check_exists))
    print(f"{n} pairs ({len(recs)} records read; fold={a.fold}, split={a.split}, stain={a.stain})"); return 0


if __name__ == "__main__":
    raise SystemExit(main())
