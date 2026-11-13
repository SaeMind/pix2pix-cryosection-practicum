# One-epoch test of the 3D model on a rented GPU (plan only; nothing was run in the cloud)

Written 2026-11-13. Retrospective multi-dataset evaluation, descriptive. Purpose: check that the 3D Pix2Pix generator (transposed-convolution variant, which MPS cannot run) trains for one epoch on a CUDA GPU, measure step time and memory, and time the data pipeline. It produces no reported result and scores no test slice. Status of every item below: **UNVERIFIED until run**.

## Preconditions (not yet met)
1. `scripts/dataset3d_train.py` (3D trainer; random train-block patches from `mpbench3d.patch_sampler.PatchSampler`, 64 x 48 x 64, 500 patches per epoch, no test data) does **not exist**. Write it, then hash it with the 3D modules before any run (`LOCK_HASHES.txt`, "declared before 3D training"). `cloud/run_one_epoch.sh` stops with exit 4 after the benchmark if it is missing.
2. Choose the provider and instance (a single GPU with at least 16 GB; the MPS benchmark peaked at about 3 GB for 128^3, base 32, so memory is not the limit). Account creation and payment are the user's step.

## Steps
1. **Rent** one GPU instance with SSH, Ubuntu, NVIDIA driver and CUDA 12.x (check `nvidia-smi`); note the hourly price.
2. **Push code and data** (from this repository, locally). Only the training donor's R2* and thionin of the fold are sent (fold A: 12-2017, 2 files, 123 MB; fold B: 15-2017, 121 MB), never the test donor's thionin and never the blockface-space files:
   ```bash
   bash cloud/run_one_epoch.sh push USER@HOST A
   ```
   which runs, for fold A, `rsync -avP ~/practicum_data/ahead/mni_122017/Ahead_brain_122017_MRI-quantitative-R2star-mni2009b.nii.gz USER@HOST:~/p3d/data/ahead/mni_122017/` and the same for `Ahead_brain_122017_thionin-mni2009b.nii.gz` (sizes 60,995,331 and 61,954,384 bytes), plus only the matching lines of `SHA256SUMS.txt`, plus `mpbench`, `mpbench3d`, `models`, `scripts`, `tests`, `configs`, `splits`, `cloud`, `LOCK_HASHES.txt` and the protocol files (no `runs/`, `outputs/` or checkpoints).
3. **Run** on the instance:
   ```bash
   ssh USER@HOST 'cd ~/p3d && bash cloud/run_one_epoch.sh run A'
   ```
   It (a) builds a venv and installs torch 2.4.0 / torchvision 0.19.0 from the CUDA wheel index and the other packages pinned from `cloud/requirements_pinned.txt` (the `pip freeze` of `pix2pix_env`, 56 lines; the Mac torch pin is replaced by the CUDA wheel); (b) verifies the data checksums with `sha256sum -c`; (c) checks that the 3D files match `LOCK_HASHES.txt` and runs `tests/test_models3d.py`; (d) runs the random-tensor benchmark on CUDA for both `up=transpose` and `up=resize` (patch edges 32-128, base 16 and 32); (e) runs the one-epoch trainer when it exists.
4. **Copy back** `outputs/3d/benchmark_cuda_*.json` and the run's `history.csv` (not a checkpoint), then **terminate the instance** and confirm in the provider console that nothing is still billed.
5. Record the result in a new file by explicit path; do not edit hashed files.

## Expected runtime (planning numbers; none measured on a GPU)
| phase | expected | basis |
|---|---|---|
| instance start, SSH, `nvidia-smi` | 3-10 min | UNVERIFIED |
| data push (123 MB) | 1-5 min | link speed, UNVERIFIED |
| environment install | 5-15 min | UNVERIFIED |
| tests + CUDA benchmark (two variants, 10 configurations each, 3 timed steps) | 3-8 min | the MPS benchmark took 54 s for 10 configurations |
| one epoch, N = 500 patches of 64 x 48 x 64 | N x s_step_cuda (**blank until the CUDA benchmark gives s_step_cuda**) | not measured; MPS gave about 0.23-0.32 s/step by voxel scaling |
| copy back and teardown | 2-5 min | UNVERIFIED |

## Cost estimate (fill in the blanks)
```
price_per_hour (USD/h)        = ______  (provider, instance, region, on-demand or spot; read from the provider page on the day)
t_setup_h  = (start + push + install + tests/benchmark) / 60   = ______ h   (planning range above: about 0.2-0.6 h)
t_epoch_h  = N_patches x s_step_cuda / 3600                    = ______ h   (N_patches = 500; s_step_cuda from the benchmark)
t_buffer_h = idle time before the instance is terminated        = ______ h   (set 0.25 h as a margin)
storage / egress fees (USD)    = ______  (often 0 for 130 MB; check the provider)
cost_USD = price_per_hour x (t_setup_h + t_epoch_h + t_buffer_h) + storage_and_egress
```
Set a billing alert or a hard stop at the amount you approve before renting; this plan does not authorize any spending.
