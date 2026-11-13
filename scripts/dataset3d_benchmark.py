"""MPS (or CUDA/CPU) memory and speed benchmark for the 3D Pix2Pix networks on RANDOM tensors (no data read, nothing trained for a result): one generator-plus-discriminator training step
(D step on fake and real, G step with GAN + 100 * L1), batch 1, 1-channel patches. Each configuration runs in its own subprocess (clean memory counters, a hard time limit); a configuration that raises an out-of-memory
error or exceeds the time limit is recorded and larger patch edges of the same base-channel setting are skipped. Peak = max of torch.mps.driver_allocated_memory() sampled after the generator forward, the D backward and the G
backward (GB); seconds/step = mean of 3 timed steps after 1 warm-up step.
usage: nice -n 19 pix2pix_env/bin/python -I scripts/dataset3d_benchmark.py --all --out outputs/3d/benchmark.json --budget-min 10     |     ... --one --edge 64 --base 16 --device mps"""
import argparse, json, subprocess, sys, time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT))


def one(a):
    import torch
    from mpbench3d.models3d import PatchGAN3D, UNet3DGenerator, count_params
    dev = torch.device(a.device); torch.manual_seed(0); E = a.edge; shape = (1, 1, E, E, E)
    G = UNet3DGenerator(1, 1, a.base, a.depth, up=a.up).to(dev); D = PatchGAN3D(2, a.ndf, 3).to(dev); oG = torch.optim.Adam(G.parameters(), 2e-4, betas=(0.5, 0.999)); oD = torch.optim.Adam(D.parameters(), 2e-4, betas=(0.5, 0.999))
    bce = torch.nn.MSELoss() if a.gan == "lsgan" else torch.nn.BCEWithLogitsLoss(); l1 = torch.nn.L1Loss(); A = torch.rand(shape, device=dev) * 2 - 1; B = torch.rand(shape, device=dev) * 2 - 1
    mem = (lambda: torch.mps.driver_allocated_memory() / 1e9) if dev.type == "mps" else ((lambda: torch.cuda.max_memory_allocated() / 1e9) if dev.type == "cuda" else (lambda: 0.0)); sync = {"mps": torch.mps.synchronize, "cuda": torch.cuda.synchronize}.get(dev.type, lambda: None)
    peak = 0.0; times = []
    for i in range(1 + a.steps):
        sync(); t0 = time.time(); fake = G(A); peak = max(peak, mem())
        pf = D(torch.cat([A, fake.detach()], 1)); pr = D(torch.cat([A, B], 1)); oD.zero_grad(); lD = 0.5 * (bce(pf, torch.zeros_like(pf)) + bce(pr, torch.ones_like(pr))); lD.backward(); oD.step(); peak = max(peak, mem())
        pg = D(torch.cat([A, fake], 1)); oG.zero_grad(); lG = bce(pg, torch.ones_like(pg)) + 100 * l1(fake, B); lG.backward(); oG.step(); sync(); peak = max(peak, mem())
        if i > 0: times.append(time.time() - t0)
    print(json.dumps({"edge": E, "base": a.base, "depth": a.depth, "ndf": a.ndf, "up": a.up, "device": a.device, "status": "ok", "peak_driver_allocated_GB": round(peak, 3), "sec_per_step": round(sum(times) / len(times), 3), "steps_timed": len(times), "params_G": count_params(G), "params_D": count_params(D), "torch": torch.__version__}))


def run_all(a):
    t_start = time.time(); res = []; failed = {}
    for base in a.bases:
        for edge in a.edges:
            if base in failed: res.append({"edge": edge, "base": base, "status": f"skipped (edge {failed[base]} failed for this base)"}); continue
            left = a.budget_min * 60 - (time.time() - t_start)
            if left < 20: res.append({"edge": edge, "base": base, "status": "skipped (benchmark time budget used)"}); continue
            cmd = [sys.executable, "-I", "-W", "ignore", str(Path(__file__)), "--one", "--edge", str(edge), "--base", str(base), "--depth", str(a.depth), "--ndf", str(a.ndf), "--device", a.device, "--steps", str(a.steps), "--gan", a.gan, "--up", a.up]
            try:
                p = subprocess.run(cmd, capture_output=True, text=True, timeout=min(a.per_config_s, left)); line = [l for l in p.stdout.splitlines() if l.startswith("{")]
                if p.returncode == 0 and line: r = json.loads(line[-1])
                else:
                    err = (p.stderr or "")[-400:]; oom = "out of memory" in err.lower() or "OOM" in err or "invalid buffer size" in err.lower()
                    r = {"edge": edge, "base": base, "status": "out_of_memory" if oom else "error", "detail": err.strip().splitlines()[-1][:300] if err.strip() else f"exit {p.returncode}"}; failed[base] = edge
            except subprocess.TimeoutExpired: r = {"edge": edge, "base": base, "status": f"timeout (> {int(min(a.per_config_s, left))} s)"}; failed[base] = edge
            r["wall_s"] = round(time.time() - t_start, 1); res.append(r); print(json.dumps(r), flush=True)
    Path(a.out).parent.mkdir(parents=True, exist_ok=True); Path(a.out).write_text(json.dumps({"device": a.device, "gan": a.gan, "up": a.up, "depth": a.depth, "ndf": a.ndf, "results": res, "total_s": round(time.time() - t_start, 1)}, indent=1))


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--all", action="store_true"); ap.add_argument("--one", action="store_true"); ap.add_argument("--edge", type=int, default=32); ap.add_argument("--base", type=int, default=16); ap.add_argument("--depth", type=int, default=4); ap.add_argument("--ndf", type=int, default=32)
    ap.add_argument("--device", default="mps"); ap.add_argument("--steps", type=int, default=3); ap.add_argument("--gan", default="vanilla"); ap.add_argument("--up", default="resize"); ap.add_argument("--out", default="outputs/3d/benchmark.json"); ap.add_argument("--budget-min", type=float, default=10); ap.add_argument("--per-config-s", type=float, default=120)
    ap.add_argument("--edges", type=int, nargs="+", default=[32, 48, 64, 96, 128]); ap.add_argument("--bases", type=int, nargs="+", default=[16, 32]); a = ap.parse_args()
    one(a) if a.one else run_all(a)
