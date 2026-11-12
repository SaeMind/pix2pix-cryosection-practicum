"""Benchmark schema v1 (standard library only).

A PairRecord is one (inputs -> target) pair. A DatasetManifest lists the records of one dataset together with the claimed pair counts.
Validation is strict: a dataset is REJECTED if its verified pair count differs from its listed count, or if it contains any unverified pair.
A pair is unverified when registration_status == "unverified" or verified_pair is False. Paths are relative; absolute paths are rejected.
"""
from __future__ import annotations
from dataclasses import dataclass, field
from pathlib import PurePosixPath, PureWindowsPath

SCHEMA_VERSION = "1"
REGISTRATION_STATUSES = ("registered_by_source", "registered_by_us", "unregistered", "unverified")


class SchemaError(ValueError):
    """Raised when a record or manifest violates the schema."""


def _check_relative(path: str, what: str, errs: list) -> None:
    if not isinstance(path, str) or not path:
        errs.append(f"{what}: empty or non-string path"); return
    if PurePosixPath(path).is_absolute() or PureWindowsPath(path).is_absolute() or path.startswith(("~", "\\")):
        errs.append(f"{what}: absolute path not allowed: {path!r}")
    if ".." in PurePosixPath(path.replace("\\", "/")).parts:
        errs.append(f"{what}: parent-directory component not allowed: {path!r}")


def _check_size(size, what: str, errs: list) -> None:
    if not (isinstance(size, (tuple, list)) and len(size) == 2 and all(isinstance(v, int) and not isinstance(v, bool) and v > 0 for v in size)):
        errs.append(f"{what}: expected (width, height) positive integers, got {size!r}")


@dataclass(frozen=True)
class PairRecord:
    dataset_id: str
    subject_id: str
    block_id: str
    slice_index: int
    input_paths: dict          # modality name -> relative path
    target_path: str           # relative path
    target_stain: str
    input_size: tuple          # (width, height) of the first/primary input
    target_size: tuple         # (width, height)
    registration_status: str   # one of REGISTRATION_STATUSES
    verified_pair: bool
    flags: tuple = ()
    license: str = "UNVERIFIED"
    source_url: str = "UNVERIFIED"
    source_version: str = "UNVERIFIED"

    @property
    def record_id(self) -> str:
        return f"{self.subject_id}/{self.block_id}/slice_{self.slice_index:02d}"

    @property
    def is_unverified(self) -> bool:
        return self.registration_status == "unverified" or not self.verified_pair

    def errors(self) -> list:
        e: list = []
        for name in ("dataset_id", "subject_id", "block_id", "target_stain", "license", "source_url", "source_version"):
            if not isinstance(getattr(self, name), str) or not getattr(self, name):
                e.append(f"{name}: must be a non-empty string")
        if not isinstance(self.slice_index, int) or isinstance(self.slice_index, bool) or self.slice_index < 0:
            e.append(f"slice_index: must be a non-negative integer, got {self.slice_index!r}")
        if not isinstance(self.input_paths, dict) or not self.input_paths:
            e.append("input_paths: must be a non-empty mapping modality -> relative path")
        else:
            for m, p in self.input_paths.items(): _check_relative(p, f"input_paths[{m!r}]", e)
        _check_relative(self.target_path, "target_path", e)
        _check_size(self.input_size, "input_size", e); _check_size(self.target_size, "target_size", e)
        if self.registration_status not in REGISTRATION_STATUSES:
            e.append(f"registration_status: {self.registration_status!r} not in {REGISTRATION_STATUSES}")
        if not isinstance(self.verified_pair, bool):
            e.append("verified_pair: must be a bool")
        elif self.verified_pair and self.registration_status == "unverified":
            e.append("verified_pair is True but registration_status is 'unverified'")
        if not isinstance(self.flags, (tuple, list)) or not all(isinstance(f, str) for f in self.flags):
            e.append("flags: must be a sequence of strings")
        return [f"{self.record_id}: {x}" for x in e]

    def validate(self) -> None:
        e = self.errors()
        if e: raise SchemaError("; ".join(e))


@dataclass
class DatasetManifest:
    dataset_id: str
    pair_count_listed: int
    pair_count_verified: int
    records: list = field(default_factory=list)
    license: str = "UNVERIFIED"
    source_url: str = "UNVERIFIED"
    source_version: str = "UNVERIFIED"

    def errors(self) -> list:
        e: list = []
        if self.pair_count_verified != self.pair_count_listed:
            e.append(f"verified pair count {self.pair_count_verified} differs from listed count {self.pair_count_listed}")
        if len(self.records) != self.pair_count_listed:
            e.append(f"{len(self.records)} records present but pair_count_listed is {self.pair_count_listed}")
        actual_verified = sum(1 for r in self.records if r.verified_pair)
        if actual_verified != self.pair_count_verified:
            e.append(f"records mark {actual_verified} pairs verified but pair_count_verified is {self.pair_count_verified}")
        unv = [r.record_id for r in self.records if r.is_unverified]
        if unv:
            e.append(f"{len(unv)} unverified pair(s), e.g. {unv[:3]}")
        ids = [(r.record_id, r.target_stain) for r in self.records]
        if len(ids) != len(set(ids)): e.append("duplicate (record id, target stain) entries")
        for r in self.records:
            if r.dataset_id != self.dataset_id: e.append(f"{r.record_id}: dataset_id {r.dataset_id!r} != manifest {self.dataset_id!r}"); break
        for r in self.records:
            e += r.errors()
            if len(e) > 50: e.append("..."); break
        return e

    def validate(self) -> "DatasetManifest":
        e = self.errors()
        if e: raise SchemaError(f"dataset {self.dataset_id!r} rejected: " + " | ".join(e))
        return self
