# Model card: Pix2Pix MRI-to-histology (research prototype)

Status: research use only. Not clinically validated; not for diagnosis, prognosis or any patient-facing use.
Model weights are not released pending permission from the source data owners. Version v1.0. All results below are
from a retrospective multi-dataset evaluation (stored test scores, one training seed per NextBrain donor, three per
ds003590 / Ahead fold); descriptive only, no significance claims.

## Model

- Pix2Pix conditional GAN (U-Net 256 generator, PatchGAN discriminator, L1 weight 100), forked from
  junyanz/pytorch-CycleGAN-and-pix2pix (BSD licence retained in `LICENSE`).
- Task 1: MRI slice to H&E-stained histology slice. Task 2 (MRI to LFB) is defined in the pre-registration but is
  secondary.
- Images are resized to 256 x 256 with zero padding; the evaluation region is the nonzero-MRI tissue mask.

## Training data and licence status

- NextBrain: UCL NextBrain cases 1 to 5 (human brain hemispheres), obtained from the source (DOI 10.5522/04/24243835).
- Licence: the source states CC BY-NC-ND 4.0 for the article; whether that applies to the dataset record is UNVERIFIED.
  Whether derivative works such as trained weights are permitted under that licence is UNVERIFIED and is being
  raised with the data owners.
- Other trained models (same architecture, separate weights): ds003590 (T2w MRI to Nissl, one subject) and Ahead (R2* to thionin, two donors, each held out once);
  sources and licences are in `README.md`. All were trained for 100 epochs; the NextBrain folds were not trained longer.
- Two blocks are excluded. Only complete non-empty MRI/H&E/LFB triplets are used.
- No NextBrain images are distributed here.

## Evaluation protocol

- Leave-one-donor-out: five folds; fold k holds out all of case k as test. Validation blocks are whole blocks from the
  four training donors, never single slices, so slices of one block never straddle splits.
- Metrics inside the tissue mask: masked L1 (primary), SSIM and PSNR (secondary), computed per slice, then summarised
  per held-out donor with a block-level bootstrap 95 percent confidence interval.
- Baselines on the same grid: lookup baseline and mean-target baseline.
- Test set is evaluated once per fold after training completes; the rule is fixed in the pre-registration and its
  addenda (SHA-256 hashes in `out/r4m_audit/LOCK_HASHES.txt`).

Held-out test results, mean over slices (SD over slices in `results/final/final_table_per_dataset.csv`); lookup = gray-level lookup baseline.
A persistence/identity baseline is not defined for these cross-modality tasks and was not computed.

| Dataset (held-out units) | n slices | L1 Pix2Pix | L1 lookup | SSIM Pix2Pix | SSIM lookup | PSNR Pix2Pix | PSNR lookup |
|---|---|---|---|---|---|---|---|
| NextBrain MRI to H&E (5 donors, best-validation ckpt) | 5,034 | 0.143 | 0.155 | 0.461 | 0.478 | 13.33 | 13.77 |
| ds003590 T2w to Nissl (1 subject, 2 blocks; within-subject) | 92 | 0.095 | 0.076 | 0.428 | 0.567 | 16.23 | 18.40 |
| Ahead R2* to thionin (2 donors, final ckpt) | 743 | 0.208 | 0.248 | 0.170 | 0.085 | 12.75 | 11.24 |

Pix2Pix has lower L1 than the lookup on NextBrain and Ahead and higher on ds003590, and higher SSIM than the lookup only on Ahead. NextBrain per-donor differences
are inconsistent in sign (the pooled difference is concentrated in donor EX9-19, where the lookup is poor), and four high-error blocks are diagnosed in
`results/outlier_diagnosis/DIAGNOSIS.md` (two are mismatched MRI/H&E pairs excluded from training). Absolute values are not comparable across datasets.

## Limitations

- Single stain and batch: H&E from one protocol; stain and donor effects are confounded. Generalisation to other
  stains, scanners or sites is untested.
- Five donors: few independent units; no significance claims.
- MRI-to-histology alignment error is not quantified here; the source README gives no registration error figure
  (UNVERIFIED).
- Pixelwise L1, SSIM and PSNR do not measure histological or diagnostic fidelity. Generated images can look plausible
  and be wrong; do not interpret them as tissue.
- Early best-validation checkpoints on NextBrain (epochs 3-53); no longer-training evidence for NextBrain.
- The masked scores only cover pixels where the MRI is nonzero; some slices have a tiny mask and extreme L1 (see `results/final/README.md`).
- Retrospective multi-dataset evaluation only.

## Intended use and out-of-scope use

Intended: methods research and reproducibility checks on synthetic data.
Out of scope: clinical decision support, patient care, any claim of clinical validity.
