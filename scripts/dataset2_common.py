"""Shared helpers for the Dataset #2 baselines and smoke test: train/val arrays on the harness grid and masked metrics. Never opens test slices."""
import sys
from pathlib import Path
import numpy as np
from skimage.metrics import structural_similarity as ssim
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from mpbench import dataset2_io as io
from mpbench.adapters import dataset2 as d2

METS = ("L1", "SSIM", "PSNR")


def open_volumes(data_dir, doc):
    """Volumes with the T2w scale fitted on TRAINING slices only."""
    v = io.Dataset2Volumes(data_dir, t2w_hi=1.0, verify=True)
    v.t2w_hi = io.fit_t2w_scale(v.hist, v.mri, doc["nonempty_slice_indices"]["train"]); return v


def load_split(vols, doc, split):
    assert split in ("train", "val"), "test slices are not loaded by this module (no test-split scoring before the protocol is locked)"
    ids = [k for k in doc["nonempty_slice_indices"][split] if k not in set(vols.empty)]
    A, B = zip(*[vols.pair(k) for k in ids]); return ids, np.stack(A), np.stack(B)


def slice_metrics(pred, tgt, mask):
    """pred, tgt float32 HxWx3 in [0,1]; mask HxW bool (nissl > 0 on the harness grid). Same definitions as run_lopo.slice_metrics:
    L1 and MSE over masked pixels x 3 channels; SSIM skimage defaults with data_range 1 on the RGB image, map averaged over channels then masked pixels;
    PSNR = 10 log10(1 / MSE_masked). Also returns L1 over the whole 256x256 image."""
    d = (pred - tgt)[mask]; l1 = float(np.abs(d).mean()); mse = float((d ** 2).mean())
    _, smap = ssim(tgt, pred, channel_axis=2, data_range=1.0, full=True)
    return l1, float(smap.mean(axis=2)[mask].mean()), float(10 * np.log10(1.0 / max(mse, 1e-12))), float(np.abs(pred - tgt).mean())
