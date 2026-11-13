"""3D Pix2Pix networks: a U-Net generator with configurable depth and base channels, and a 3D PatchGAN discriminator. Same layout as models/networks.py (stride-2 4x4x4 convolutions down, transposed convolutions up, skip concatenation,
tanh output), single channel in and out by default; the discriminator sees the condition and the image (2 input channels).
Normalization defaults to InstanceNorm3d (batch size 1 is the intended regime); 'batch' and 'none' are available. Patch edges must be divisible by 2 ** depth.
up='transpose' (default) is the pix2pix layer; torch 2.4.0 on MPS has no ConvTranspose3d, so use up='resize' (nearest x2 + 3x3x3 conv) there.
usage: G = UNet3DGenerator(in_ch=1, out_ch=1, base=16, depth=4); D = PatchGAN3D(in_ch=2, ndf=32, n_layers=3)"""
import torch
import torch.nn as nn


def _up(kind: str, cin: int, cout: int, bias: bool) -> nn.Module:
    """x2 upsampling + channel change. 'transpose' = ConvTranspose3d(4, 2, 1) (pix2pix; NOT implemented on MPS in torch 2.4.0); 'resize' = nearest Upsample x2 + Conv3d(3, 1, 1) (runs on MPS)."""
    if kind == "transpose": return nn.ConvTranspose3d(cin, cout, 4, 2, 1, bias=bias)
    if kind == "resize": return nn.Sequential(nn.Upsample(scale_factor=2, mode="nearest"), nn.Conv3d(cin, cout, 3, 1, 1, bias=bias))
    raise ValueError(f"unknown up {kind!r}")


def _norm(kind: str, ch: int) -> nn.Module:
    if kind == "instance": return nn.InstanceNorm3d(ch, affine=True)
    if kind == "batch": return nn.BatchNorm3d(ch)
    if kind == "none": return nn.Identity()
    raise ValueError(f"unknown norm {kind!r}")


class UNet3DGenerator(nn.Module):
    """depth = number of stride-2 stages. Channels per stage i: base * min(2 ** i, max_mult). The first encoder conv has no normalization and the innermost decoder input has none (as in pix2pix)."""

    def __init__(self, in_ch: int = 1, out_ch: int = 1, base: int = 16, depth: int = 4, norm: str = "instance", max_mult: int = 8, dropout: float = 0.0, up: str = "transpose"):
        super().__init__()
        if depth < 1: raise ValueError("depth must be >= 1")
        self.depth, self.base, self.in_ch, self.out_ch = depth, base, in_ch, out_ch; ch = [base * min(2 ** i, max_mult) for i in range(depth)]; self.ch = ch
        self.enc = nn.ModuleList()
        for i in range(depth):
            layers = [nn.Conv3d(in_ch if i == 0 else ch[i - 1], ch[i], 4, 2, 1, bias=norm == "none")]
            if 0 < i < depth - 1: layers.append(_norm(norm, ch[i]))     # no norm on the first and on the innermost conv
            self.enc.append(nn.Sequential(*layers))
        self.dec = nn.ModuleList()
        for i in range(depth - 1, 0, -1):    # decoder stage producing ch[i-1] features at the resolution of encoder stage i-1
            cin = ch[i] if i == depth - 1 else 2 * ch[i]
            layers = [nn.ReLU(True), _up(up, cin, ch[i - 1], norm == "none"), _norm(norm, ch[i - 1])]
            if dropout > 0 and i >= depth - 3: layers.append(nn.Dropout3d(dropout))
            self.dec.append(nn.Sequential(*layers))
        self.out = nn.Sequential(nn.ReLU(True), _up(up, 2 * ch[0] if depth > 1 else ch[0], out_ch, True), nn.Tanh())
        self.act = nn.LeakyReLU(0.2, True)

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        f = 2 ** self.depth
        if any(s % f for s in x.shape[2:]): raise ValueError(f"patch edges {tuple(x.shape[2:])} must be divisible by {f}")
        skips = []; h = x
        for i, e in enumerate(self.enc):
            h = e(self.act(h) if i > 0 else h); skips.append(h)
        h = skips[-1]
        for j, d in enumerate(self.dec):
            h = d(h); h = torch.cat([skips[self.depth - 2 - j], h], 1)
        return self.out(h)


class PatchGAN3D(nn.Module):
    """70-style PatchGAN in 3D: n_layers stride-2 4x4x4 convs (channels ndf * min(2 ** k, 8)), one stride-1 conv, and a 1-channel prediction map."""

    def __init__(self, in_ch: int = 2, ndf: int = 32, n_layers: int = 3, norm: str = "instance"):
        super().__init__()
        seq = [nn.Conv3d(in_ch, ndf, 4, 2, 1), nn.LeakyReLU(0.2, True)]; m = 1
        for n in range(1, n_layers):
            mp, m = m, min(2 ** n, 8); seq += [nn.Conv3d(ndf * mp, ndf * m, 4, 2, 1, bias=norm == "none"), _norm(norm, ndf * m), nn.LeakyReLU(0.2, True)]
        mp, m = m, min(2 ** n_layers, 8); seq += [nn.Conv3d(ndf * mp, ndf * m, 4, 1, 1, bias=norm == "none"), _norm(norm, ndf * m), nn.LeakyReLU(0.2, True), nn.Conv3d(ndf * m, 1, 4, 1, 1)]
        self.net = nn.Sequential(*seq)

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        return self.net(x)


def count_params(module: nn.Module) -> int:
    return sum(p.numel() for p in module.parameters())
