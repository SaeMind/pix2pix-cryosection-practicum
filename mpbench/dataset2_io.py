"""Dataset #2 (ds003590 sub-01) volume I/O and resampling. Standard library + numpy + scipy + PIL; no nibabel.

Histology (nissl, uint8 RGB, 448x320x628x3, 0.25 mm) and T2w MRI (float32, 316x220x538, 0.5 mm) live on different grids. A histology slice
(index k on the split axis, default 2) is paired with the T2w resampled onto that slice's grid through both sform affines (trilinear,
zero outside the MRI field of view). The harness grid then follows the NextBrain convention: longer side scaled to N (bilinear), centred,
zero padded to NxN.

Registration quality between the two volumes is UNVERIFIED; the sectioning axis is UNVERIFIED (inferred axis 2).
"""
from __future__ import annotations
import gzip, logging, struct
from dataclasses import dataclass
from pathlib import Path
import numpy as np
from PIL import Image
from scipy.ndimage import map_coordinates

log = logging.getLogger("mpbench.dataset2")
SPLIT_AXIS = 2
NIFTI_DTYPES = {2: np.uint8, 4: np.int16, 8: np.int32, 16: np.float32, 64: np.float64, 512: np.uint16}
HIST_FILE = "derivatives_historecon_sub-01_sub-01_res-0.25_nissl.nii.gz"
T2W_FILE = "sub-01_ses-7T_anat_sub-01_ses-7T_T2w.nii.gz"


@dataclass(frozen=True)
class Nifti:
    data: np.ndarray        # spatial axes first (Fortran-order read); RGB volumes keep a trailing channel axis
    affine: np.ndarray      # 4x4 voxel -> world (sform)
    zooms: tuple
    path: str

    @property
    def axcodes(self) -> str:
        return axcodes(self.affine)


def axcodes(affine) -> str:
    """Direction each voxel axis points towards, as in RAS+ (R/L, A/P, S/I), from the dominant world component of each affine column."""
    M = np.asarray(affine)[:3, :3]; out = []
    for c in range(3):
        col = M[:, c]; a = int(np.argmax(np.abs(col))); out.append(("RL", "AP", "SI")[a][int(col[a] < 0)])
    return "".join(out)


def read_nifti(path) -> Nifti:
    """Minimal NIfTI-1 (little-endian, .nii or .nii.gz) reader using the sform. Raises if the sform code is 0 or the header is not NIfTI-1."""
    p = Path(path); op = gzip.open if p.suffix == ".gz" else open
    with op(p, "rb") as f: raw = f.read()
    if struct.unpack("<i", raw[0:4])[0] != 348: raise ValueError(f"{p}: not a little-endian NIfTI-1 header")
    if raw[344:348] not in (b"n+1\0", b"ni1\0"): raise ValueError(f"{p}: bad NIfTI magic")
    dim = struct.unpack("<8h", raw[40:56]); dt = struct.unpack("<h", raw[70:72])[0]; off = int(struct.unpack("<f", raw[108:112])[0])
    pix = struct.unpack("<8f", raw[76:108]); scode = struct.unpack("<h", raw[254:256])[0]
    if scode <= 0: raise ValueError(f"{p}: sform_code is {scode}; this reader requires an sform")
    if dt not in NIFTI_DTYPES: raise ValueError(f"{p}: unsupported datatype {dt}")
    scl_slope, scl_inter = struct.unpack("<2f", raw[112:120])
    if scl_slope not in (0.0, 1.0) or scl_inter != 0.0: raise ValueError(f"{p}: non-trivial scl_slope/inter not supported")
    shape = tuple(int(v) for v in dim[1:dim[0] + 1]); n = int(np.prod(shape))
    data = np.frombuffer(raw, NIFTI_DTYPES[dt], n, off).reshape(shape, order="F")
    aff = np.eye(4); aff[:3, :] = np.array(struct.unpack("<12f", raw[280:328]), dtype=np.float64).reshape(3, 4)
    return Nifti(data=data, affine=aff, zooms=tuple(float(v) for v in pix[1:4]), path=str(p))


def world_box(vol: Nifti):
    s = vol.data.shape[:3]; c = np.array([[i, j, k, 1] for i in (0, s[0] - 1) for j in (0, s[1] - 1) for k in (0, s[2] - 1)], float).T
    w = (vol.affine @ c)[:3]; return w.min(1), w.max(1)


def verify_geometry(hist: Nifti, mri: Nifti, tol: float = 1e-3) -> dict:
    """Dimensions, voxel spacing, axis codes and world-box containment. Raises AssertionError on a mismatch with the documented geometry."""
    assert hist.data.shape == (448, 320, 628, 3), f"histology shape {hist.data.shape}"
    assert mri.data.shape == (316, 220, 538), f"T2w shape {mri.data.shape}"
    assert np.allclose(hist.zooms, 0.25, atol=tol) and np.allclose(mri.zooms, 0.5, atol=tol), (hist.zooms, mri.zooms)
    assert hist.axcodes == mri.axcodes == "ILP", (hist.axcodes, mri.axcodes)
    hl, hh = world_box(hist); ml, mh = world_box(mri)
    inside = bool(np.all(hl >= ml) and np.all(hh <= mh))
    assert inside, "histology world box is not inside the T2w world box"
    return {"hist_shape": hist.data.shape, "mri_shape": mri.data.shape, "hist_zooms": hist.zooms, "mri_zooms": mri.zooms, "axcodes": hist.axcodes,
            "hist_world_box": (hl.tolist(), hh.tolist()), "mri_world_box": (ml.tolist(), mh.tolist()), "hist_box_inside_mri_box": inside,
            "relative_rotation_deg": float(np.degrees(np.arccos(np.clip((np.trace((mri.affine[:3, :3] / np.linalg.norm(mri.affine[:3, :3], axis=0)).T @ (hist.affine[:3, :3] / np.linalg.norm(hist.affine[:3, :3], axis=0))) - 1) / 2, -1, 1))))}


def empty_slices(hist: Nifti, axis: int = SPLIT_AXIS) -> list:
    """Indices along `axis` whose RGB slice is all zero (no brain voxel)."""
    other = tuple(i for i in range(3) if i != axis)
    return [int(i) for i in np.nonzero(((hist.data.max(axis=3) > 0).sum(axis=other)) == 0)[0]]


def histology_slice(hist: Nifti, k: int, axis: int = SPLIT_AXIS) -> np.ndarray:
    """uint8 HxWx3 (rows = first remaining voxel axis)."""
    return np.ascontiguousarray(np.take(hist.data, k, axis=axis))


def resample_mri_slice(hist: Nifti, mri: Nifti, k: int, axis: int = SPLIT_AXIS) -> np.ndarray:
    """T2w sampled (trilinear, zero outside the T2w grid) at the world position of every voxel of histology slice k. float32, same HxW as the slice."""
    s = hist.data.shape[:3]; ax = [i for i in range(3) if i != axis]
    a, b = np.meshgrid(np.arange(s[ax[0]], dtype=np.float64), np.arange(s[ax[1]], dtype=np.float64), indexing="ij")
    ijk = np.zeros((4, a.size)); ijk[ax[0]] = a.ravel(); ijk[ax[1]] = b.ravel(); ijk[axis] = k; ijk[3] = 1
    vox = (np.linalg.inv(mri.affine) @ (hist.affine @ ijk))[:3]
    out = map_coordinates(mri.data.astype(np.float32, copy=False), vox, order=1, mode="constant", cval=0.0)
    return out.reshape(a.shape).astype(np.float32)


def fov_fraction(hist: Nifti, mri: Nifti, k: int, axis: int = SPLIT_AXIS) -> float:
    """Fraction of the histology slice's voxels whose world position falls inside the T2w voxel grid."""
    s = hist.data.shape[:3]; ax = [i for i in range(3) if i != axis]
    a, b = np.meshgrid(np.arange(s[ax[0]], dtype=np.float64), np.arange(s[ax[1]], dtype=np.float64), indexing="ij")
    ijk = np.zeros((4, a.size)); ijk[ax[0]] = a.ravel(); ijk[ax[1]] = b.ravel(); ijk[axis] = k; ijk[3] = 1
    vox = (np.linalg.inv(mri.affine) @ (hist.affine @ ijk))[:3]; m = np.array(mri.data.shape[:3])[:, None]
    return float(np.mean(np.all((vox >= 0) & (vox <= m - 1), axis=0)))


def t2w_to_uint8(t2w_slice: np.ndarray, hi: float) -> np.ndarray:
    """Linear map [0, hi] -> [0, 255], clipping negatives (ringing) and values above hi. `hi` must come from training slices only."""
    return (np.clip(t2w_slice / hi, 0.0, 1.0) * 255.0).round().astype(np.uint8)


def to_harness_grid(a_gray: np.ndarray, b_rgb: np.ndarray, n: int = 256):
    """NextBrain harness grid: both images scaled so the longer side is n (bilinear), centred, zero padded to nxn. a_gray uint8 HxW; b_rgb uint8 HxWx3."""
    h, w = a_gray.shape; assert b_rgb.shape[:2] == (h, w)
    s = n / max(h, w); nw, nh = round(w * s), round(h * s); y0, x0 = (n - nh) // 2, (n - nw) // 2
    A = np.zeros((n, n), np.uint8); B = np.zeros((n, n, 3), np.uint8)
    A[y0:y0 + nh, x0:x0 + nw] = np.asarray(Image.fromarray(a_gray).resize((nw, nh), Image.BILINEAR))
    B[y0:y0 + nh, x0:x0 + nw] = np.asarray(Image.fromarray(b_rgb).resize((nw, nh), Image.BILINEAR))
    return A, B


def fit_t2w_scale(hist: Nifti, mri: Nifti, train_indices, step: int = 1, q: float = 99.5) -> float:
    """99.5th percentile of the positive resampled T2w values over TRAINING slices only (every `step`-th)."""
    vals = []
    for k in list(train_indices)[::step]:
        t = resample_mri_slice(hist, mri, k); vals.append(t[t > 0])
    return float(np.percentile(np.concatenate(vals), q))


class Dataset2Volumes:
    """Opens both volumes, verifies geometry once, and yields harness-grid pairs. Slices are cached on demand."""

    def __init__(self, data_dir, t2w_hi: float, n: int = 256, verify: bool = True):
        d = Path(data_dir).expanduser()
        self.hist = read_nifti(d / HIST_FILE); self.mri = read_nifti(d / T2W_FILE); self.n, self.t2w_hi = n, t2w_hi
        self.geometry = verify_geometry(self.hist, self.mri) if verify else None
        self.empty = empty_slices(self.hist); self._empty = set(self.empty); self._by_k = None
        log.info("histology empty slices on axis %d: %d", SPLIT_AXIS, len(self.empty))

    def histology(self, k: int) -> np.ndarray:
        """Histology slice k. The Fortran-order volume is re-laid out once (slice-major, C order); strided per-slice reads take seconds each."""
        if self._by_k is None: self._by_k = np.ascontiguousarray(np.moveaxis(self.hist.data, SPLIT_AXIS, 0)) if self.hist.data.ndim == 4 else None
        return self._by_k[k] if self._by_k is not None else histology_slice(self.hist, k)

    def raw_pair(self, k: int):
        if k in self._empty: raise ValueError(f"slice {k} is empty (no brain voxel); it is excluded")
        return t2w_to_uint8(resample_mri_slice(self.hist, self.mri, k), self.t2w_hi), self.histology(k)

    def pair(self, k: int):
        A, B = self.raw_pair(k); return to_harness_grid(A, B, self.n)
