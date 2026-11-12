"""Execute only the new in-memory entry point, from an empty temporary cwd."""
import os
from pathlib import Path
import subprocess
import sys


ROOT = Path(__file__).resolve().parents[1]


def test_in_memory_cpu_smoke(tmp_path):
    # Import from the source checkout without using its cwd or experiment scripts.
    # Deny restricted artifact opens as a regression guard before entry-point import.
    launch = r"""
import os, runpy, sys
from pathlib import Path
sys.path.insert(0, sys.argv[1])
def guard(event, args):
    if event != "open" or not isinstance(args[0], (str, bytes, os.PathLike)):
        return
    path = Path(os.fsdecode(args[0])).absolute()
    if any(part.lower() in {"outputs", "nextbrain", "splits", "checkpoints"} for part in path.parts):
        raise RuntimeError("restricted artifact access blocked")
sys.addaudithook(guard)
runpy.run_module("mpbench.synthetic_smoke", run_name="__main__")
"""
    env = dict(os.environ)
    env.pop("PYTHONPATH", None)
    env.update(OMP_NUM_THREADS="1", MKL_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1",
               NUMEXPR_NUM_THREADS="1", CUDA_VISIBLE_DEVICES="", PYTHONDONTWRITEBYTECODE="1")
    result = subprocess.run([sys.executable, "-I", "-B", "-c", launch, str(ROOT)],
                            cwd=tmp_path, env=env, capture_output=True, text=True, timeout=60)
    assert result.returncode == 0, result.stdout + result.stderr
    assert "SYNTHETIC_SMOKE_OK: cpu; one thread; in-memory tensors; no parameter updates" in result.stdout
    assert not list(tmp_path.iterdir()), "smoke entry point wrote files"
