"""Tests for mpbench3d: output shapes, parameter counts, patch-sampler guards on a synthetic volume and on the locked Dataset #3 split (synthetic all-tissue mask), and that no val/test/buffer-range patch is ever returned."""
import copy, json, sys
from pathlib import Path
import numpy as np
import pytest
import torch

ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT))
from mpbench3d.models3d import PatchGAN3D, UNet3DGenerator, count_params
from mpbench3d.patch_sampler import ForbiddenSplitError, PatchSampler, SplitError

FOLD = {"train_slices": list(range(10, 30)) + list(range(60, 80)), "val_slices": list(range(110, 125)), "test_slices": list(range(150, 190)), "buffer_slices": 8}   # synthetic; train blocks 20 slices, gaps >= 30 > 9


@pytest.mark.parametrize("base,depth,n", [(16, 4, 1543585), (32, 4, 6167361), (8, 3, 91729), (4, 2, 4873)])
def test_generator_params(base, depth, n):
    assert count_params(UNet3DGenerator(1, 1, base, depth)) == n


@pytest.mark.parametrize("ndf,n", [(8, 177385), (16, 698833), (32, 2773921)])
def test_discriminator_params(ndf, n):
    assert count_params(PatchGAN3D(2, ndf, 3)) == n


def test_generator_shape_and_range():
    g = UNet3DGenerator(1, 1, 4, 3).eval()
    with torch.no_grad(): y = g(torch.randn(1, 1, 16, 24, 32))
    assert y.shape == (1, 1, 16, 24, 32) and float(y.abs().max()) <= 1.0
    with pytest.raises(ValueError): g(torch.randn(1, 1, 12, 16, 16))   # 12 not divisible by 8


def test_discriminator_shape():
    d = PatchGAN3D(2, 4, 3).eval()
    with torch.no_grad(): y = d(torch.randn(1, 2, 32, 32, 32))
    assert y.shape == (1, 1, 2, 2, 2)


def test_sampler_synthetic_never_leaves_train():
    mask = np.ones((48, 200, 48), bool); s = PatchSampler(mask, FOLD, shape=(16, 16, 16), seed=1); train = set(FOLD["train_slices"]); forbidden = set(FOLD["val_slices"]) | set(FOLD["test_slices"])
    for _ in range(3000):
        o, sl = s.sample(); ys = set(range(sl[1].start, sl[1].stop))
        assert ys <= train and not ys & forbidden and mask[sl].shape == (16, 16, 16)
    assert s.extract(np.zeros(mask.shape), sl).shape == (16, 16, 16)


def test_sampler_refuses_val_test_and_buffer_ranges():
    s = PatchSampler(np.ones((32, 200, 32), bool), FOLD, shape=(16, 16, 16))
    for split in ("val", "test", "validation", "all"):
        with pytest.raises(ForbiddenSplitError): s.sample(split)
    for y0 in (110, 150, 31, 85, 5):    # val, test, buffer/gap after a train block, gap before the next, straddles the first block start
        with pytest.raises(ForbiddenSplitError): s.assert_train_only(y0, y0 + 16)
    with pytest.raises(ForbiddenSplitError): s.extract(np.zeros((32, 200, 32)), (slice(0, 16), slice(110, 126), slice(0, 16)))
    s.assert_train_only(10, 26)   # inside a train block: allowed


def test_sampler_refuses_extent_longer_than_train_block():
    with pytest.raises(ValueError): PatchSampler(np.ones((70, 200, 70), bool), FOLD, shape=(64, 64, 64))   # train blocks hold 20 slices


def test_sampler_refuses_bad_split():
    bad = copy.deepcopy(FOLD); bad["val_slices"] = [31]                 # 1 slice after train slice 30: inside the buffer
    with pytest.raises(SplitError): PatchSampler(np.ones((32, 200, 32), bool), bad, shape=(16, 16, 16))
    ov = copy.deepcopy(FOLD); ov["test_slices"] = [10, 11]
    with pytest.raises(SplitError): PatchSampler(np.ones((32, 200, 32), bool), ov, shape=(16, 16, 16))


def test_sampler_tissue_fraction_and_determinism():
    m = np.zeros((48, 200, 48), bool); m[:, 10:30, :] = True
    s1, s2 = PatchSampler(m, FOLD, shape=(16, 16, 16), seed=7, min_tissue_fraction=0.9), PatchSampler(m, FOLD, shape=(16, 16, 16), seed=7, min_tissue_fraction=0.9)
    for _ in range(50):
        o1, sl = s1.sample(); o2, _ = s2.sample(); assert o1 == o2 and m[sl].mean() >= 0.9
    with pytest.raises(RuntimeError): PatchSampler(np.zeros((48, 200, 48), bool), FOLD, shape=(16, 16, 16), max_tries=20).sample()


@pytest.mark.parametrize("fold_id,shape", [("A", (64, 48, 64)), ("B", (64, 32, 64)), ("A", (96, 48, 96))])
def test_locked_split_patches_inside_train_blocks(fold_id, shape):
    doc = json.load(open(ROOT / "splits/dataset3_split.json")); f = doc["folds"][fold_id]; s = PatchSampler(np.ones((394, 466, 378), bool), f, shape=shape, seed=3)
    train = set(f["train_slices"]); other = set(f["val_slices"])   # test indices belong to the other donor in leave-one-donor-out folds
    for _ in range(500):
        _, sl = s.sample(); ys = set(range(sl[1].start, sl[1].stop)); assert ys <= train and not ys & other


@pytest.mark.parametrize("fold_id,shape", [("A", (64, 64, 64)), ("A", (96, 96, 96)), ("B", (64, 64, 64)), ("B", (64, 48, 64))])
def test_locked_split_refuses_shapes_that_do_not_fit(fold_id, shape):
    doc = json.load(open(ROOT / "splits/dataset3_split.json"))
    with pytest.raises(ValueError): PatchSampler(np.ones((394, 466, 378), bool), doc["folds"][fold_id], shape=shape)


def test_locked_split_refuses_test_donor_volume_and_test_request():
    doc = json.load(open(ROOT / "splits/dataset3_split.json")); f = doc["folds"]["A"]; m = np.ones((394, 466, 378), bool)
    with pytest.raises(ForbiddenSplitError): PatchSampler(m, f, shape=(64, 48, 64), donor=f["test_donor"])
    s = PatchSampler(m, f, shape=(64, 48, 64), donor=f["train_donor"])
    for split in ("val", "test"):
        with pytest.raises(ForbiddenSplitError): s.sample(split)
    for y0 in (f["val_slices"][0], f["val_slices"][0] - 20, 91, 100):   # validation block, inside the buffer before it, buffer after train block 1, gap
        with pytest.raises(ForbiddenSplitError): s.assert_train_only(y0, y0 + 48)


def test_generator_resize_variant_shape_and_params():
    g = UNet3DGenerator(1, 1, 4, 3, up="resize").eval()
    with torch.no_grad(): y = g(torch.randn(1, 1, 16, 16, 16))
    assert y.shape == (1, 1, 16, 16, 16) and float(y.abs().max()) <= 1.0
    assert count_params(UNet3DGenerator(1, 1, 16, 4, up="resize")) == 1049857
    with pytest.raises(ValueError): UNet3DGenerator(1, 1, 4, 3, up="bogus")
