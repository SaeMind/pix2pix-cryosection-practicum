"""Dataset #3 (Ahead brains 12-2017 and 15-2017, MNI 2009b 0.5 mm files) volume I/O, normalization and resizing. Standard library + numpy + PIL; reuses the NIfTI reader of mpbench.dataset2_io.

Files (under <data_dir>/mni_<donor>/): thionin (target) and quantitative R2* (input), float32, 394 x 466 x 378 voxels, 0.5 mm, RAS. One channel each.
Coronal slices are taken along voxel axis 1 (RAS A-P). The sectioning axis is UNVERIFIED. A slice is vol[:, k, :] (rows = voxel axis 0, columns = voxel axis 2), the rule of
mpbench.dataset2_io (rows = first remaining voxel axis).

Rules (PROTOCOL_DATASET3.md, SPLIT_DATASET3.md, PROTOCOL_DATASET3_ADDENDUM1.md):
- Non-finite voxels (the 12-2017 thionin has 2 NaN voxels) are background (set to 0). Tissue mask = finite and > 0.
- Normalization x_norm = clip((x - low) / (high - low), 0, 1) inside the volume's own tissue mask, 0 outside, applied at native resolution BEFORE resizing.
  R2*: per donor from that donor's own positive values (low = 1st, high = 99.5th percentile); thionin: low = 0, high = 99.5th percentile of the TRAINING donor's train slices only.
- Resizing to the 256 x 256 harness grid (the Dataset #2 / NextBrain convention): the longer side is scaled to 256 (the other side by the same factor, rounded), BILINEAR interpolation
  on float32 (PIL mode "F"), centred, zero padded; then quantized to uint8 as round(255 * x). The identical function is applied to input and target; the evaluation mask is derived from
  the resized, quantized target (thionin > 0), the Dataset #2 convention, so the mask is resized by the same rule through the image it is derived from.
Raw files under ~/practicum_data/ahead are read-only; nothing here writes to them. The test donor's thionin file is never opened by the fold loader (see scripts/dataset3_common.py)."""
from __future__ import annotations
import hashlib, logging
from pathlib import Path
import numpy as np
from PIL import Image
from .dataset2_io import axcodes, read_nifti

log = logging.getLogger("mpbench.dataset3")
CORONAL_AXIS = 1
DONORS = ("122017", "152017")
FILES = {"thionin": "Ahead_brain_{d}_thionin-mni2009b.nii.gz", "r2star": "Ahead_brain_{d}_MRI-quantitative-R2star-mni2009b.nii.gz"}
EXPECTED_SHAPE, EXPECTED_ZOOM, EXPECTED_AXCODES = (394, 466, 378), 0.5, "RAS"
GRID = 256


class TargetAccessError(PermissionError):
    """A thionin target was requested for the test donor (never allowed) or the fold's test split."""


def tissue_mask(v: np.ndarray) -> np.ndarray:
    return np.isfinite(v) & (v > 0)


def clean(v: np.ndarray) -> np.ndarray:
    """float32 copy with non-finite voxels set to 0 (background)."""
    return np.where(np.isfinite(v), v, 0).astype(np.float32, copy=False)


def positive_values(slices) -> np.ndarray:
    """Finite values > 0 over an iterable of 2D native slices (float32 in, float32 out)."""
    parts = []
    for s in slices:
        parts.append(s[np.isfinite(s) & (s > 0)])
    if not parts: raise ValueError("no slices given")
    out = np.concatenate(parts)
    if out.size == 0: raise ValueError("no positive finite values in the given slices")
    return out


def fit_percentiles(slices, qs=(1, 99.5)):
    v = positive_values(slices); return [float(x) for x in np.percentile(v, qs)]


def normalize(s: np.ndarray, low: float, high: float) -> np.ndarray:
    """clip((x - low) / (high - low), 0, 1) inside the tissue mask (finite and > 0), 0 outside; float32."""
    if not high > low: raise ValueError(f"normalization needs high > low, got low {low}, high {high}")
    m = tissue_mask(s); x = np.zeros(s.shape, np.float32)
    x[m] = np.clip((s[m].astype(np.float64) - low) / (high - low), 0.0, 1.0)
    return x


def to_grid(x: np.ndarray, n: int = GRID) -> np.ndarray:
    """float32 HxW in [0, 1] -> uint8 nxn: longer side scaled to n (BILINEAR, PIL mode F), centred, zero padded; round(255 * x)."""
    h, w = x.shape; s = n / max(h, w); nw, nh = round(w * s), round(h * s); y0, x0 = (n - nh) // 2, (n - nw) // 2
    r = np.asarray(Image.fromarray(np.ascontiguousarray(x, dtype=np.float32), mode="F").resize((nw, nh), Image.BILINEAR))
    out = np.zeros((n, n), np.uint8); out[y0:y0 + nh, x0:x0 + nw] = np.clip(np.rint(np.clip(r, 0.0, 1.0) * 255.0), 0, 255).astype(np.uint8)
    return out


def sha256_file(path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 22), b""): h.update(b)
    return h.hexdigest()


def read_sums(data_dir) -> dict:
    """{relative path: sha256} from <data_dir>/SHA256SUMS.txt ('<sha256>  <mni_donor/file>' lines); empty if the file is absent."""
    p = Path(data_dir).expanduser() / "SHA256SUMS.txt"
    if not p.exists(): return {}
    out = {}
    for line in p.read_text().splitlines():
        parts = line.split(None, 1)
        if len(parts) == 2 and len(parts[0]) == 64: out[parts[1].strip()] = parts[0]
    return out


class Dataset3Volume:
    """One donor x one contrast. Reads the file on first use, verifies geometry (optional) and the SHA-256 against SHA256SUMS.txt (optional), and serves native coronal slices."""

    def __init__(self, data_dir, donor: str, contrast: str, verify_geometry: bool = True, verify_sha: bool = True):
        if donor not in DONORS: raise ValueError(f"unknown donor {donor!r}")
        if contrast not in FILES: raise ValueError(f"unknown contrast {contrast!r}")
        self.donor, self.contrast = donor, contrast; self.path = Path(data_dir).expanduser() / f"mni_{donor}" / FILES[contrast].format(d=donor)
        rel = f"mni_{donor}/{self.path.name}"
        if verify_sha:
            want = read_sums(data_dir).get(rel)
            if want is None: raise FileNotFoundError(f"no SHA-256 for {rel} in SHA256SUMS.txt")
            got = sha256_file(self.path)
            if got != want: raise ValueError(f"{rel} sha256 {got} != recorded {want}")
        nii = read_nifti(self.path)
        if verify_geometry:
            assert nii.data.shape == EXPECTED_SHAPE, f"{rel} shape {nii.data.shape}"
            assert np.allclose(nii.zooms, EXPECTED_ZOOM, atol=1e-3), f"{rel} zooms {nii.zooms}"
            assert axcodes(nii.affine) == EXPECTED_AXCODES, f"{rel} axcodes {axcodes(nii.affine)}"
        self.zooms, self.affine = nii.zooms, nii.affine
        self._by_k = np.ascontiguousarray(np.moveaxis(nii.data.astype(np.float32, copy=False), CORONAL_AXIS, 0)); self.n_slices = self._by_k.shape[0]
        self.n_nonfinite = int((~np.isfinite(self._by_k)).sum())
        if self.n_nonfinite: log.warning("%s: %d non-finite voxels treated as background", rel, self.n_nonfinite)

    def slice(self, k: int) -> np.ndarray:
        """Native float32 slice k (rows = voxel axis 0, columns = voxel axis 2); non-finite voxels are returned as 0."""
        return clean(self._by_k[k])

    def tissue_pixels(self, k: int) -> int:
        return int(tissue_mask(self._by_k[k]).sum())

    def is_empty(self, k: int) -> bool:
        return self.tissue_pixels(k) == 0
