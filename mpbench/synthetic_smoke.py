"""In-memory CPU tensor smoke check; no datasets, checkpoints, or training loop.

Entry point: python -m mpbench.synthetic_smoke
This checks only basic CPU/autograd plumbing, not the NextBrain training harness.
"""
from __future__ import annotations


def main() -> int:
    import torch
    from torch import nn

    torch.set_num_threads(1)
    torch.set_num_interop_threads(1)
    # A private generator avoids changing the process-wide random seed.
    rng = torch.Generator(device="cpu").manual_seed(1234)
    x = torch.rand((1, 1, 8, 8), generator=rng, device="cpu", requires_grad=True)
    target = torch.zeros((1, 3, 8, 8), device="cpu")
    # Fixed weights; no optimizer, parameter updates, file IO, or downloads.
    weight = torch.ones((3, 1, 1, 1), device="cpu") / 3
    prediction = nn.functional.conv2d(x, weight)
    loss = nn.functional.l1_loss(prediction, target)
    loss.backward()
    if prediction.shape != target.shape or prediction.device.type != "cpu":
        raise RuntimeError("unexpected tensor shape or device")
    if not torch.isfinite(loss).item() or x.grad is None or not torch.isfinite(x.grad).all().item():
        raise RuntimeError("nonfinite synthetic loss or missing/invalid input gradient")
    print("SYNTHETIC_SMOKE_OK: cpu; one thread; in-memory tensors; no parameter updates")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
