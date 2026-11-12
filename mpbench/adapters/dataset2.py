"""Dataset #2 (ds003590 sub-01, nissl) adapter: frozen split -> benchmark schema records and a Fold.

Same schema as the NextBrain adapter (PairRecord, Fold). One record per non-empty slice on axis 2 inside a split block. Each record addresses a
slice (slice_index) inside two volume files given relative to the dataset root, because this dataset is 3D volumes, not per-slice images.
Registration is "unverified" for every pair (T2w-to-histology alignment not verified), so manifest validation rejects the dataset by design,
as for NextBrain.

The frozen split is enforced here: the split file's SHA-256 must equal its entry in LOCK_DATASET2.txt, the three splits must be disjoint,
the minimum index distance between slices of different splits must be at least buffer + 1, and every listed slice must lie in a block of its split.
"""
from __future__ import annotations
import hashlib, json, logging
from pathlib import Path
from ..loader import Fold
from ..schema import DatasetManifest, PairRecord

log = logging.getLogger("mpbench.dataset2")
DATASET_ID, SUBJECT = "ds003590", "sub-01"
SPLITS = ("train", "val", "test")
HIST_REL = "data/derivatives_historecon_sub-01_sub-01_res-0.25_nissl.nii.gz"
T2W_REL = "data/sub-01_ses-7T_anat_sub-01_ses-7T_T2w.nii.gz"
HIST_SIZE_WH = (320, 448)   # (width, height) of an axis-2 histology slice (448 rows x 320 columns); the resampled T2w is on the same grid


class SplitError(AssertionError):
    """The frozen split is missing, altered, overlapping or violates the buffer."""


def block_of(split_doc: dict, k: int):
    for b in split_doc["blocks"]:
        if b["range"][0] <= k <= b["range"][1]: return b
    return None


def locked_hash(lock_file, rel_path: str) -> str:
    for line in Path(lock_file).read_text().splitlines():
        parts = line.split(None, 1)
        if len(parts) == 2 and parts[1].strip() == rel_path: return parts[0]
    raise SplitError(f"{rel_path} has no entry in {lock_file}")


def load_frozen_split(split_json="splits/dataset2_split.json", lock_file="LOCK_DATASET2.txt", repo_root=".") -> dict:
    root = Path(repo_root); sp = root / split_json
    got = hashlib.sha256(sp.read_bytes()).hexdigest(); want = locked_hash(root / lock_file, split_json)
    if got != want: raise SplitError(f"{split_json} sha256 {got} != locked {want}; the frozen split was changed")
    doc = json.loads(sp.read_text()); assert_split(doc); return doc


def assert_split(doc: dict) -> None:
    """Zero-overlap and buffer assertions, recomputed from the stored ranges and index lists (not trusted from the file's own summary)."""
    G = int(doc["buffer_slices"]); idx = {}
    for s in SPLITS:
        idx[s] = sorted(i for a, b in doc["ranges"][s] for i in range(a, b + 1))
        ne = doc["nonempty_slice_indices"][s]
        if not set(ne) <= set(idx[s]): raise SplitError(f"{s}: non-empty indices outside the split's blocks")
        for k in ne:
            blk = block_of(doc, k)
            if blk is None or blk["split"] != s: raise SplitError(f"slice {k} listed in {s} but lies in block {blk}")
    for i, p in enumerate(SPLITS):
        for q in SPLITS[i + 1:]:
            if set(idx[p]) & set(idx[q]): raise SplitError(f"{p} and {q} share slice indices")
            d = min(abs(x - y) for x in idx[p] for y in idx[q])
            if d < G + 1: raise SplitError(f"{p}-{q} minimum index distance {d} is below buffer + 1 = {G + 1}")


def fold_from_split(doc: dict) -> Fold:
    ids = {s: {f"{SUBJECT}/block{i}/slice_{k:02d}" for i, b in enumerate(doc["blocks"]) if b["split"] == s for k in doc["nonempty_slice_indices"][s] if b["range"][0] <= k <= b["range"][1]} for s in SPLITS}
    return Fold(fold="dataset2", ids=ids, raw=doc)


def records_from_split(doc: dict, splits=SPLITS, empty_indices=None) -> list:
    """Records for non-empty slices of the requested splits. `empty_indices` (e.g. Dataset2Volumes.empty) is cross-checked: any listed slice that is
    empty in the volume is skipped and logged; a slice that is empty in the volume but listed as non-empty is not silently kept."""
    empty = set(empty_indices or ()); out = []
    for i, b in enumerate(doc["blocks"]):
        if b["split"] not in splits: continue
        for k in doc["nonempty_slice_indices"][b["split"]]:
            if not (b["range"][0] <= k <= b["range"][1]): continue
            if k in empty: log.warning("skip slice %d (block %d, %s): empty in the volume", k, i, b["split"]); continue
            out.append(PairRecord(dataset_id=DATASET_ID, subject_id=SUBJECT, block_id=f"block{i}", slice_index=k, input_paths={"T2w": T2W_REL}, target_path=HIST_REL,
                                  target_stain="nissl", input_size=HIST_SIZE_WH, target_size=HIST_SIZE_WH, registration_status="unverified", verified_pair=False,
                                  flags=(f"split:{b['split']}", "split_axis_unverified"), license="CC0", source_url="https://openneuro.org/datasets/ds003590",
                                  source_version="UNVERIFIED"))
    return out


def split_of_record(rec: PairRecord) -> str:
    return next(f.split(":")[1] for f in rec.flags if f.startswith("split:"))


def manifest_from_split(doc: dict, empty_indices=None) -> DatasetManifest:
    recs = records_from_split(doc, empty_indices=empty_indices)
    return DatasetManifest(dataset_id=DATASET_ID, pair_count_listed=len(recs), pair_count_verified=sum(r.verified_pair for r in recs), records=recs,
                           license="CC0", source_url="https://openneuro.org/datasets/ds003590", source_version="UNVERIFIED")
