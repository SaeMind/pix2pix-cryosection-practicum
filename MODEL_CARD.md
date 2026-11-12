# Model card: Pix2Pix MRI-to-histology (research prototype)

Status: research use only. Not clinically validated; not for diagnosis, prognosis or any patient-facing use.
Model weights are not released pending permission from the source data owners. No results are reported in this
document: all result fields are TBD.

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

| Metric | Model | Lookup baseline | Mean-target baseline |
|---|---|---|---|
| Masked L1 (95% block-bootstrap CI) | TBD | TBD | TBD |
| SSIM (95% CI) | TBD | TBD | TBD |
| PSNR (95% CI) | TBD | TBD | TBD |

## Limitations

- Single stain and batch: H&E from one protocol; stain and donor effects are confounded. Generalisation to other
  stains, scanners or sites is untested.
- Five donors: few independent units; no significance claims.
- MRI-to-histology alignment error is not quantified here; the source README gives no registration error figure
  (UNVERIFIED).
- Pixelwise L1, SSIM and PSNR do not measure histological or diagnostic fidelity. Generated images can look plausible
  and be wrong; do not interpret them as tissue.
- Retrospective multi-dataset evaluation only.

## Intended use and out-of-scope use

Intended: methods research and reproducibility checks on synthetic data.
Out of scope: clinical decision support, patient care, any claim of clinical validity.
