#!/usr/bin/env python3
"""2-iteration CPU smoke test of the NextBrain training loop (scripts/train_nextbrain.py, --mode train) on synthetic data.
Run from the repo root: python tests/smoke_train_cpu.py   (needs torch, numpy, pillow). Forces CPU (MPS and CUDA hidden), 1 thread.
No real data is used. The script runs one 'epoch' truncated to 2 iterations (--smoke_iters 2) and a validation pass on 32 synthetic records at most."""
import json, math, os, re, subprocess, sys, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT))
from mpbench._synthetic import make_dataset, make_split

LAUNCH = ("import sys, runpy, torch; torch.set_num_threads(1); torch.backends.mps.is_available = lambda: False; torch.cuda.is_available = lambda: False; "
          "sys.argv = sys.argv[1:]; runpy.run_path(sys.argv[0], run_name='__main__')")


def main() -> int:
    with tempfile.TemporaryDirectory() as td:
        td = Path(td); csv_path = make_dataset(td, size=(40, 32)); split = make_split(csv_path, "clean"); (td / "split.json").write_text(json.dumps(split))
        cfg = dict(name="synthetic", fold=1, target="HE", splits=str(td / "split.json"), all_splits_glob=str(td / "split.json"), metadata=str(csv_path), data_root=None, prereg="n/a", exclude_blocks=[],
                   ngf=8, ndf=8, netG="unet_256", netD="basic", n_layers_D=3, norm="batch", use_dropout=True, gan_mode="vanilla", lambda_L1=100.0, lr=0.0002, beta1=0.5, beta2=0.999,
                   batch_size=1, epochs_const=1, epochs_decay=0, seed=1234, image_size=256, timing_iters=2, warmup_iters=1, out_json=str(td / "t.json"), out_md=str(td / "t.md"))
        (td / "cfg.json").write_text(json.dumps(cfg)); out = td / "run"
        cmd = [sys.executable, "-c", LAUNCH, str(ROOT / "scripts" / "train_nextbrain.py"), "--config", str(td / "cfg.json"), "--root", str(td / "data"), "--mode", "train",
               "--epochs", "1", "--out_dir", str(out), "--smoke_iters", "2"]
        r = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True, env={**os.environ, "OMP_NUM_THREADS": "1"})
        sys.stdout.write(r.stdout[-1500:]); sys.stderr.write(r.stderr[-1500:])
        assert r.returncode == 0, f"training script exited with {r.returncode}"
        assert "device cpu" in r.stdout, "expected the CPU device"
        assert (out / "TRAINING_DONE").exists() and (out / "ckpt_best.pt").exists() and (out / "ckpt_latest.pt").exists()
        m = re.search(r"epoch\s+1/1 .* G ([\d.]+) D ([\d.]+) L1 ([\d.]+) val_L1 ([\d.]+)", r.stdout); assert m, "no epoch line found"
        assert all(math.isfinite(float(v)) for v in m.groups()), m.groups()
    print("SMOKE OK: 2 CPU iterations, finite losses, checkpoints written"); return 0


if __name__ == "__main__":
    raise SystemExit(main())
