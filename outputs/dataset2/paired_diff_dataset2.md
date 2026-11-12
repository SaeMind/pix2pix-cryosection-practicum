# Dataset #2 paired per-slice differences, Pix2Pix minus comparator (L1)

Retrospective multi-dataset evaluation. One donor, two test blocks, descriptive only: no bootstrap, no interval, no p-value, no significance claim. Within-donor, not generalizable.
d = metric(Pix2Pix) - metric(comparator) on the same slice (negative favours Pix2Pix).
Lookup = non-ML pixel-value matching from the training set (gray_level_LUT).

## vs gray_level_LUT

| seed | ckpt | block | n | mean d | median d | frac slices Pix2Pix better |
|---|---|---|---|---|---|---|
| 20261111 | final | block1_96-152 | 51 | +0.0229 | +0.0234 | 0.00 |
| 20261111 | final | block4_378-434 | 41 | +0.0154 | +0.0153 | 0.00 |
| 20261111 | final | pooled | 92 | +0.0196 | +0.0194 | 0.00 |
| 20261111 | best | block1_96-152 | 51 | +0.0508 | +0.0528 | 0.00 |
| 20261111 | best | block4_378-434 | 41 | +0.0389 | +0.0402 | 0.00 |
| 20261111 | best | pooled | 92 | +0.0455 | +0.0458 | 0.00 |
| 20261112 | final | block1_96-152 | 51 | +0.0220 | +0.0228 | 0.00 |
| 20261112 | final | block4_378-434 | 41 | +0.0155 | +0.0158 | 0.00 |
| 20261112 | final | pooled | 92 | +0.0191 | +0.0186 | 0.00 |
| 20261112 | best | block1_96-152 | 51 | +0.0130 | +0.0134 | 0.00 |
| 20261112 | best | block4_378-434 | 41 | +0.0090 | +0.0092 | 0.05 |
| 20261112 | best | pooled | 92 | +0.0112 | +0.0111 | 0.02 |
| 20261113 | final | block1_96-152 | 51 | +0.0228 | +0.0232 | 0.00 |
| 20261113 | final | block4_378-434 | 41 | +0.0165 | +0.0166 | 0.00 |
| 20261113 | final | pooled | 92 | +0.0200 | +0.0193 | 0.00 |
| 20261113 | best | block1_96-152 | 51 | +0.0170 | +0.0175 | 0.00 |
| 20261113 | best | block4_378-434 | 41 | +0.0095 | +0.0104 | 0.00 |
| 20261113 | best | pooled | 92 | +0.0137 | +0.0137 | 0.00 |

## vs mean_train_target

| seed | ckpt | block | n | mean d | median d | frac slices Pix2Pix better |
|---|---|---|---|---|---|---|
| 20261111 | final | block1_96-152 | 51 | -0.0276 | -0.0285 | 1.00 |
| 20261111 | final | block4_378-434 | 41 | -0.1196 | -0.1211 | 1.00 |
| 20261111 | final | pooled | 92 | -0.0686 | -0.0390 | 1.00 |
| 20261111 | best | block1_96-152 | 51 | +0.0003 | +0.0011 | 0.49 |
| 20261111 | best | block4_378-434 | 41 | -0.0961 | -0.0988 | 1.00 |
| 20261111 | best | pooled | 92 | -0.0427 | -0.0157 | 0.72 |
| 20261112 | final | block1_96-152 | 51 | -0.0285 | -0.0292 | 1.00 |
| 20261112 | final | block4_378-434 | 41 | -0.1195 | -0.1204 | 1.00 |
| 20261112 | final | pooled | 92 | -0.0691 | -0.0394 | 1.00 |
| 20261112 | best | block1_96-152 | 51 | -0.0375 | -0.0377 | 1.00 |
| 20261112 | best | block4_378-434 | 41 | -0.1260 | -0.1275 | 1.00 |
| 20261112 | best | pooled | 92 | -0.0770 | -0.0500 | 1.00 |
| 20261113 | final | block1_96-152 | 51 | -0.0277 | -0.0301 | 1.00 |
| 20261113 | final | block4_378-434 | 41 | -0.1186 | -0.1192 | 1.00 |
| 20261113 | final | pooled | 92 | -0.0682 | -0.0380 | 1.00 |
| 20261113 | best | block1_96-152 | 51 | -0.0335 | -0.0341 | 1.00 |
| 20261113 | best | block4_378-434 | 41 | -0.1256 | -0.1272 | 1.00 |
| 20261113 | best | pooled | 92 | -0.0745 | -0.0394 | 1.00 |

