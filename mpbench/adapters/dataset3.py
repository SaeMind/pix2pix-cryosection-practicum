"""Dataset #3 (Ahead brains, R2* to thionin, MNI 2009b 0.5 mm) adapter: locked split -> benchmark schema records and a Fold.

Same schema as the Dataset #2 and NextBrain adapters (PairRecord, Fold). One record per usable coronal slice (voxel axis 1; the sectioning axis is UNVERIFIED) of a split of a fold.
Fold A trains on donor 12-2017 and tests on 15-2017; fold B reverses (splits/dataset3_split.json, SPLIT_DATASET3.md). Registration is "unverified" for every pair, so manifest
validation rejects the dataset by design, as for the other datasets.

The locked split is enforced here: the split file's SHA-256 must equal its entry in LOCK_HASHES.txt; per fold, train and validation slices are disjoint, the minimum index distance
between train and validation slices is at least buffer + 1 with buffer = 35, the test donor differs from the training donor, and every listed train / validation slice lies inside
the training donor's extent. Records of the test split carry NO target (placeholder path only): asking for them without inputs_only=True raises TargetAccessError.
"""
from __future__ import annotations
import hashlib, json, logging
from pathlib import Path
from ..dataset3_io import DONORS, TargetAccessError
from ..loader import Fold
from ..schema import DatasetManifest, PairRecord

log = logging.getLogger("mpbench.dataset3")
DATASET_ID = "ahead-mni2009b"
SPLIT_JSON, LOCK_FILE = "splits/dataset3_split.json", "LOCK_HASHES.txt"
FOLDS = {"A": ("122017", "152017"), "B": ("152017", "122017")}   # fold -> (training donor, test donor)
SPLITS = ("train", "val", "test")
EXPECTED_BUFFER = 35
INPUT_REL = "mni_{d}/Ahead_brain_{d}_MRI-quantitative-R2star-mni2009b.nii.gz"
TARGET_REL = "mni_{d}/Ahead_brain_{d}_thionin-mni2009b.nii.gz"
WITHHELD = "withheld/test-target-not-available"   # placeholder, not a file: the test donor's thionin is never opened
SIZE_WH = (378, 394)   # (width, height) of a native coronal slice (rows = voxel axis 0, columns = voxel axis 2)


class SplitError(AssertionError):
    """The locked split is missing, altered, overlapping or violates the buffer."""


def locked_hash(lock_file, rel_path: str) -> str:
    found = []
    for line in Path(lock_file).read_text().splitlines():
        if line.startswith("#"): continue
        parts = line.split(None, 1)
        if len(parts) == 2 and parts[1].strip() == rel_path: found.append(parts[0])
    if not found: raise SplitError(f"{rel_path} has no entry in {lock_file}")
    if len(set(found)) > 1: raise SplitError(f"{rel_path} has conflicting entries in {lock_file}")
    return found[0]


def load_locked_split(split_json=SPLIT_JSON, lock_file=LOCK_FILE, repo_root=".") -> dict:
    root = Path(repo_root); sp = root / split_json
    got = hashlib.sha256(sp.read_bytes()).hexdigest(); want = locked_hash(root / lock_file, split_json)
    if got != want: raise SplitError(f"{split_json} sha256 {got} != locked {want}; the locked split was changed")
    doc = json.loads(sp.read_text()); assert_split(doc); return doc


def assert_split(doc: dict) -> None:
    """Zero-overlap, buffer and donor assertions recomputed from the stored index lists (not trusted from the file's own summary)."""
    G = int(doc["buffer_slices"])
    if G != EXPECTED_BUFFER: raise SplitError(f"buffer_slices is {G}, expected {EXPECTED_BUFFER}")
    for name, (tr, te) in FOLDS.items():
        f = doc["folds"].get(name)
        if f is None: raise SplitError(f"fold {name} missing")
        if (f["train_donor"], f["test_donor"]) != (tr, te) or tr == te: raise SplitError(f"fold {name}: donors {f['train_donor']}/{f['test_donor']} do not match {tr}/{te}")
        train, val, test = f["train_slices"], f["val_slices"], f["test_slices"]
        for nm, lst in (("train", train), ("val", val), ("test", test)):
            if not lst or len(set(lst)) != len(lst): raise SplitError(f"fold {name}: {nm} slices empty or duplicated")
        if set(train) & set(val): raise SplitError(f"fold {name}: train and val share slice indices")
        d = min(abs(x - y) for x in train for y in val)
        if d < G + 1: raise SplitError(f"fold {name}: minimum train-val index distance {d} is below buffer + 1 = {G + 1}")
        lo, hi = doc["donors"][tr]["extent"]
        if not all(lo <= k <= hi for k in train + val): raise SplitError(f"fold {name}: train/val slices outside the training donor's extent {lo}-{hi}")


def split_ids(doc: dict, fold: str, split: str) -> list:
    f = doc["folds"][fold]; donor = f["test_donor"] if split == "test" else f["train_donor"]
    return [f"{donor}/y{k:03d}" for k in f[{"train": "train_slices", "val": "val_slices", "test": "test_slices"}[split]]]


def fold_from_split(doc: dict, fold: str) -> Fold:
    return Fold(fold=f"dataset3-{fold}", ids={s: set(split_ids(doc, fold, s)) for s in SPLITS}, raw=doc)


def records_from_split(doc: dict, fold: str, splits=("train", "val"), inputs_only: bool = False) -> list:
    """Records for the requested splits of one fold. The test split is returned only with inputs_only=True and then carries the placeholder target_path WITHHELD (not a file) and the flag 'target_withheld'."""
    if "test" in splits and not inputs_only: raise TargetAccessError("records of the test split carry no target; pass inputs_only=True to get input-only records")
    f = doc["folds"][fold]; out = []
    for s in splits:
        donor = f["test_donor"] if s == "test" else f["train_donor"]; slices = f[{"train": "train_slices", "val": "val_slices", "test": "test_slices"}[s]]
        for k in slices:
            out.append(PairRecord(dataset_id=DATASET_ID, subject_id=donor, block_id=f"fold{fold}-{s}", slice_index=int(k), input_paths={"R2star": INPUT_REL.format(d=donor)},
                                  target_path=WITHHELD if s == "test" else TARGET_REL.format(d=donor), target_stain="thionin (Nissl)", input_size=SIZE_WH, target_size=SIZE_WH,
                                  registration_status="unverified", verified_pair=False,
                                  flags=(f"split:{s}", f"fold:{fold}", "split_axis_unverified") + (("target_withheld",) if s == "test" else ()),
                                  license="CC BY 4.0", source_url="https://doi.org/10.21942/uva.16834186" if donor == "122017" else "https://doi.org/10.21942/uva.14260088",
                                  source_version="v1 (MNI-coregistration record)"))
    return out


def split_of_record(rec: PairRecord) -> str:
    return next(f.split(":")[1] for f in rec.flags if f.startswith("split:"))


def manifest_from_split(doc: dict, fold: str, splits=("train", "val")) -> DatasetManifest:
    recs = records_from_split(doc, fold, splits)
    return DatasetManifest(dataset_id=DATASET_ID, pair_count_listed=len(recs), pair_count_verified=sum(r.verified_pair for r in recs), records=recs, license="CC BY 4.0",
                           source_url="https://doi.org/10.21942/uva.16834186", source_version="v1 (MNI-coregistration record)")
