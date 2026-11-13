"""Random 3D patch sampling inside a tissue mask, restricted to the TRAIN block ranges of a locked split JSON (splits/dataset3_split.json layout: folds[F].train_slices / val_slices / test_slices / buffer_slices,
indexed along the coronal axis, voxel axis 1 of the raw MNI volumes).
Guards: (1) the split is re-checked (train and validation slices disjoint, every train slice at least buffer_slices + 1 indices from every validation slice; the test slices are checked the same way only when they index
the same volume, i.e. when the fold has no train_donor/test_donor pair or both are equal; in leave-one-donor-out folds the test indices belong to the OTHER donor, so the sampler instead refuses a volume labelled with the test donor); (2) a patch is drawn only if ALL of its axis-1 indices are train
slices, i.e. it lies inside one train block and never touches a buffer, validation or test slice; (3) requests for the 'val' or 'test' range raise ForbiddenSplitError; (4) every returned patch is re-checked against the
train set before it is returned. If no train block is long enough for the requested axis-1 extent the constructor raises (the locked Dataset #3 train blocks are 49 slices long for fold A and 44 for fold B, so cubes of
edge 64 or 96 do not fit; use an anisotropic shape or a smaller edge).
usage: s = PatchSampler(mask, split_doc["folds"]["A"], shape=(64, 48, 64), seed=0); origin, sl = s.sample()   # sl is a tuple of slices into the raw volume"""
from typing import Dict, Iterable, List, Tuple
import numpy as np


class SplitError(ValueError):
    """The split JSON violates the zero-overlap or buffer rule."""


class ForbiddenSplitError(PermissionError):
    """A validation or test range was requested; patches are drawn from train blocks only."""


class PatchSampler:
    def __init__(self, mask: np.ndarray, fold: Dict, shape: Tuple[int, int, int] = (64, 48, 64), axis: int = 1, seed: int = 0, min_tissue_fraction: float = 0.5, max_tries: int = 2000, donor: str = None):
        if mask.ndim != 3: raise ValueError("mask must be 3D")
        if donor is not None and donor == fold.get("test_donor"): raise ForbiddenSplitError(f"volume of donor {donor} is the fold's test donor; patches are drawn from the training donor only")
        self.test_same_volume = fold.get("train_donor") is None or fold.get("train_donor") == fold.get("test_donor")
        self.mask, self.axis, self.shape, self.min_frac, self.max_tries = mask.astype(bool, copy=False), axis, tuple(int(s) for s in shape), float(min_tissue_fraction), max_tries
        self.rng = np.random.default_rng(seed); self.buffer = int(fold["buffer_slices"])
        self.train = sorted(int(k) for k in fold["train_slices"]); self._val = set(int(k) for k in fold["val_slices"]); self._test = set(int(k) for k in fold["test_slices"]); self._train_set = set(self.train)
        self._check_split()
        ext = self.shape[axis]; self.runs = [(a, b) for a, b in self._runs(self.train) if b - a + 1 >= ext]
        if not self.runs: raise ValueError(f"no train block holds an axis-{axis} extent of {ext} (train block lengths {[b - a + 1 for a, b in self._runs(self.train)]})")
        self._starts = [y for a, b in self.runs for y in range(a, b - ext + 2)]
        if any(self.mask.shape[i] < self.shape[i] for i in range(3)): raise ValueError("patch larger than the volume")

    @staticmethod
    def _runs(idx: Iterable[int]) -> List[Tuple[int, int]]:
        out, s, p = [], None, None
        for x in sorted(idx):
            if s is None: s = p = x
            elif x == p + 1: p = x
            else: out.append((s, p)); s = p = x
        if s is not None: out.append((s, p))
        return out

    def _check_split(self):
        other = self._val | (self._test if self.test_same_volume else set())
        if self._train_set & other: raise SplitError("train slices overlap validation or test slices of the same volume")
        if self.test_same_volume and self._val & self._test: raise SplitError("validation and test slices overlap")
        o = np.array(sorted(other)); t = np.array(self.train)
        if o.size and t.size:
            d = int(np.abs(t[:, None] - o[None, :]).min())
            if d < self.buffer + 1: raise SplitError(f"minimum train-to-validation/test index distance {d} < buffer {self.buffer} + 1")

    def assert_train_only(self, y0: int, y1: int):
        """Raise unless every axis-1 index in [y0, y1) is a train slice."""
        bad = [k for k in range(y0, y1) if k not in self._train_set]
        if bad:
            kind = "validation" if any(k in self._val for k in bad) else "test" if any(k in self._test for k in bad) else "buffer/gap"
            raise ForbiddenSplitError(f"axis-{self.axis} range [{y0}, {y1}) touches {kind} slices {bad[:3]}...")

    def sample(self, split: str = "train") -> Tuple[Tuple[int, int, int], Tuple[slice, slice, slice]]:
        if split != "train": raise ForbiddenSplitError(f"requested split {split!r}: only 'train' ranges can be sampled")
        ax = self.axis; others = [i for i in range(3) if i != ax]
        for _ in range(self.max_tries):
            o = [0, 0, 0]; o[ax] = int(self._starts[self.rng.integers(len(self._starts))])
            for i in others: o[i] = int(self.rng.integers(0, self.mask.shape[i] - self.shape[i] + 1))
            sl = tuple(slice(o[i], o[i] + self.shape[i]) for i in range(3))
            if self.mask[sl].mean() >= self.min_frac:
                self.assert_train_only(sl[ax].start, sl[ax].stop); return tuple(o), sl
        raise RuntimeError(f"no patch with tissue fraction >= {self.min_frac} found in {self.max_tries} tries")

    def extract(self, volume: np.ndarray, sl: Tuple[slice, slice, slice]) -> np.ndarray:
        self.assert_train_only(sl[self.axis].start, sl[self.axis].stop); return volume[sl]
