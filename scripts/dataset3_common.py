"""Shared helpers for Dataset #3 (Ahead brains, R2* to thionin): the fold loader, baselines and masked single-channel metrics.

Dataset3Fold(fold) reads ONLY what a fold may read:
- training donor: R2* and thionin (train and validation slices);
- test donor: R2* only. The test donor's thionin file is never opened, and arrays(split='test') raises TargetAccessError; test_inputs() returns inputs only.
It verifies the split JSON hash against LOCK_HASHES.txt, recomputes the zero-overlap and 35-slice buffer assertions, verifies every data file's SHA-256 against
~/practicum_data/ahead/SHA256SUMS.txt, and recomputes the normalization constants (R2* per donor from that donor's own positive values, 1st and 99.5th percentiles; thionin high =
99.5th percentile of the training donor's train slices) and asserts they equal the constants stored in the locked JSON. Slices that are empty in the volume are skipped and logged.
Images are uint8 on the 256 x 256 harness grid (mpbench.dataset3_io.to_grid: bilinear, longer side 256, centred, zero padded, round(255 x)); the evaluation mask is B > 0 on that grid.
usage (QC and full preprocessing): scripts/dataset3_qc_loader.py"""
import logging, sys
from pathlib import Path
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from mpbench import dataset3_io as io
from mpbench.adapters import dataset3 as d3

log = logging.getLogger("mpbench.dataset3")
METS = ("L1", "SSIM", "PSNR")
TargetAccessError = io.TargetAccessError


class Dataset3Fold:
    def __init__(self, fold: str, data_dir="~/practicum_data/ahead", repo_root=".", verify_sha: bool = True, verify_geometry: bool = True):
        if fold not in d3.FOLDS: raise ValueError(f"fold must be one of {sorted(d3.FOLDS)}")
        self.fold, self.repo_root = fold, repo_root; self.doc = d3.load_locked_split(repo_root=repo_root)
        f = self.doc["folds"][fold]; self.train_donor, self.test_donor = f["train_donor"], f["test_donor"]; self.f = f
        kw = dict(verify_geometry=verify_geometry, verify_sha=verify_sha)
        self._r_tr = io.Dataset3Volume(data_dir, self.train_donor, "r2star", **kw); self._t_tr = io.Dataset3Volume(data_dir, self.train_donor, "thionin", **kw)
        self._r_te = io.Dataset3Volume(data_dir, self.test_donor, "r2star", **kw)   # no thionin volume is created for the test donor
        self.skipped = []
        self.train_slices = self._usable("train"); self.val_slices = self._usable("val"); self.test_slices = self._usable("test")
        self._set_constants()

    def _usable(self, split):
        vols = (self._r_te,) if split == "test" else (self._r_tr, self._t_tr); keep = []
        for k in self.f[{"train": "train_slices", "val": "val_slices", "test": "test_slices"}[split]]:
            bad = [v.contrast for v in vols if v.is_empty(k)]
            if bad: self.skipped.append((split, int(k), "empty " + "+".join(bad))); log.warning("skip %s slice %d: empty in %s", split, k, "+".join(bad)); continue
            keep.append(int(k))
        return keep

    def _set_constants(self):
        n = self.f["normalization"]
        # constants follow the locked rule on the slices LISTED in the split (a listed slice that is skipped as empty contributes no positive voxels in its empty contrast only)
        lo, hi = io.fit_percentiles((self._r_tr.slice(k) for k in self.f["train_slices"]), (1, 99.5)); self.r2_train = (lo, hi)
        lo_t, hi_t = io.fit_percentiles((self.f_te(k) for k in self.f["test_slices"] if not self._r_te.is_empty(k)), (1, 99.5)); self.r2_test = (lo_t, hi_t)
        self.t_high = io.fit_percentiles((self._t_tr.slice(k) for k in self.f["train_slices"]), (99.5,))[0]
        chk = [("r2star_input_train_donor", self.r2_train, ("low_p1", "high_p99.5")), ("r2star_input_test_donor", self.r2_test, ("low_p1", "high_p99.5"))]
        for key, got, names in chk:
            for g, nm in zip(got, names):
                if not np.isclose(g, n[key][nm], rtol=1e-6, atol=0): raise d3.SplitError(f"{key}.{nm}: recomputed {g} != locked {n[key][nm]}")
        if not np.isclose(self.t_high, n["thionin_target"]["high_p99.5"], rtol=1e-6, atol=0): raise d3.SplitError(f"thionin_target.high_p99.5: recomputed {self.t_high} != locked {n['thionin_target']['high_p99.5']}")

    def f_te(self, k):
        return self._r_te.slice(k)

    def ids(self, split):
        donor = self.test_donor if split == "test" else self.train_donor
        return [f"{donor}/y{k:03d}" for k in {"train": self.train_slices, "val": self.val_slices, "test": self.test_slices}[split]]

    def arrays(self, split):
        """(ids, A uint8 [n,256,256] R2* input, B uint8 [n,256,256] thionin target) for 'train' or 'val'. Raises TargetAccessError for 'test'."""
        if split == "test": raise TargetAccessError("the test donor's thionin target is never loaded; use test_inputs()")
        if split not in ("train", "val"): raise ValueError(split)
        ks = self.train_slices if split == "train" else self.val_slices; lo, hi = self.r2_train
        A = np.stack([io.to_grid(io.normalize(self._r_tr.slice(k), lo, hi)) for k in ks]) if ks else np.zeros((0, io.GRID, io.GRID), np.uint8)
        B = np.stack([io.to_grid(io.normalize(self._t_tr.slice(k), 0.0, self.t_high)) for k in ks]) if ks else np.zeros((0, io.GRID, io.GRID), np.uint8)
        return self.ids(split), A, B

    def test_inputs(self):
        """(ids, A uint8 [n,256,256]) for the test donor: R2* only, normalized with the test donor's own constants."""
        lo, hi = self.r2_test
        return self.ids("test"), np.stack([io.to_grid(io.normalize(self._r_te.slice(k), lo, hi)) for k in self.test_slices])

    def records(self, splits=("train", "val"), inputs_only=False):
        return d3.records_from_split(self.doc, self.fold, splits, inputs_only)


def slice_metrics(pred, tgt, mask):
    """pred, tgt float32 HxW in [0,1]; mask HxW bool (thionin > 0 on the harness grid). Single-channel version of dataset2_common.slice_metrics: L1 and MSE over masked pixels;
    SSIM = skimage defaults (win_size 7, uniform window, K1 .01, K2 .03) with data_range 1.0 on the image, SSIM map averaged over masked pixels; PSNR = 10 log10(1 / MSE_masked).
    Also returns L1 over the whole 256 x 256 image."""
    from skimage.metrics import structural_similarity as ssim
    d = (pred - tgt)[mask]; l1 = float(np.abs(d).mean()); mse = float((d ** 2).mean())
    _, smap = ssim(tgt, pred, data_range=1.0, full=True)
    return l1, float(smap[mask].mean()), float(10 * np.log10(1.0 / max(mse, 1e-12))), float(np.abs(pred - tgt).mean())


def fit_baselines(A, B):
    """Baselines fitted on training arrays only (uint8 [n,256,256]). mean image = pixelwise mean of the training targets / 255 over the whole grid (unmasked);
    lookup = 256 bins (one per integer R2* level 0-255): mean training thionin / 255 per level over pixels with B > 0 (the thionin tissue mask, as Dataset #2),
    linearly interpolated over populated levels with np.interp (flat beyond the ends), applied as lut[A]."""
    mean_img = (B.astype(np.float64).mean(axis=0) / 255.0).astype(np.float32)
    lsum = np.zeros(256); lcnt = np.zeros(256)
    for a, b in zip(A, B):
        m = b > 0
        lsum += np.bincount(a[m], weights=b[m].astype(np.float64), minlength=256); lcnt += np.bincount(a[m], minlength=256)
    have = np.where(lcnt > 0)[0]
    if have.size == 0: raise ValueError("no populated lookup levels")
    lut = np.interp(np.arange(256), have, lsum[have] / lcnt[have] / 255.0).astype(np.float32)
    return mean_img, lut
