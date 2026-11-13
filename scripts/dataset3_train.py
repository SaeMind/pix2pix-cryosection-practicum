"""Dataset #3 Pix2Pix training for one fold and one seed (R2* -> thionin, 1 input / 1 output channel; discriminator input 2 channels). Mirrors scripts/dataset2_train.py.
Train slices of the fold's training donor only; the validation block is scored every epoch (masked L1 / SSIM / PSNR) for the best-validation checkpoint. Saves ckpt_best.pt (lowest masked val L1)
and ckpt_final.pt (epoch 100; the PRIMARY checkpoint), history.csv and a TRAINING_DONE sentinel. This script contains no evaluation call: it never loads the test donor's thionin, never reads the test
inputs and never scores a test slice (Dataset3Fold.arrays('train'/'val') only). A RUN_STARTED sentinel is written first; an output directory that already holds anything is refused
(a partial run is never overwritten or resumed). Hyper-parameters come from configs/dataset3_pix2pix_1ch.json.
usage: nice -n 19 pix2pix_env/bin/python scripts/dataset3_train.py --fold A --seed 20261115 --out runs/dataset3_foldA_seed20261115
check: ... --fold A --seed 1 --epochs 1 --no-checkpoint --out <scratch dir>   (writes no checkpoint; protocol seeds refused with --no-checkpoint)"""
import argparse, hashlib, json, random, sys, time
from pathlib import Path
import numpy as np
import torch, torch.nn as nn
from torch.optim.lr_scheduler import LambdaLR
sys.path.insert(0, str(Path(__file__).resolve().parent)); sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from dataset3_common import METS, Dataset3Fold, slice_metrics
from models import networks

now = lambda: time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--data-dir", default="~/practicum_data/ahead"); ap.add_argument("--config", default="configs/dataset3_pix2pix_1ch.json"); ap.add_argument("--fold", required=True, choices=["A", "B"])
    ap.add_argument("--seed", type=int, required=True); ap.add_argument("--epochs", type=int, default=100); ap.add_argument("--out", required=True); ap.add_argument("--repo-root", default="."); ap.add_argument("--device", default=None)
    ap.add_argument("--no-checkpoint", action="store_true", help="smoke check: save nothing but history.csv; protocol seeds are refused")
    a = ap.parse_args(); cfg = json.load(open(a.config)); cfg_sha = hashlib.sha256(open(a.config, "rb").read()).hexdigest(); E_cfg = cfg["epochs_const"] + cfg["epochs_decay"]
    if a.no_checkpoint and a.seed in cfg["protocol_seeds"]: sys.exit("protocol seeds are not allowed with --no-checkpoint")
    if not a.no_checkpoint and (a.seed not in cfg["protocol_seeds"] or a.epochs != E_cfg): sys.exit(f"a protocol run needs a seed in {cfg['protocol_seeds']} and --epochs {E_cfg}")
    out = Path(a.out)
    if out.exists() and any(out.iterdir()): sys.exit(f"{out} already holds files (partial or finished run); refusing to overwrite")
    out.mkdir(parents=True, exist_ok=True)
    if not a.no_checkpoint: (out / "RUN_STARTED").write_text(f"{now()} fold {a.fold} seed {a.seed}\n")
    F = Dataset3Fold(a.fold, data_dir=a.data_dir, repo_root=a.repo_root); split_sha = hashlib.sha256((Path(a.repo_root) / "splits/dataset3_split.json").read_bytes()).hexdigest()
    tr_ids, TA, TB = F.arrays("train"); va_ids, VA, VB = F.arrays("val"); assert not set(tr_ids) & set(va_ids)
    random.seed(a.seed); np.random.seed(a.seed); torch.manual_seed(a.seed)
    dev = torch.device(a.device) if a.device else torch.device("cuda" if torch.cuda.is_available() else "mps" if torch.backends.mps.is_available() else "cpu")
    G = networks.init_net(networks.define_G(cfg["input_nc"], cfg["output_nc"], cfg["ngf"], cfg["netG"], cfg["norm"], cfg["use_dropout"]), "normal", 0.02).to(dev)
    D = networks.init_net(networks.define_D(cfg["d_input_nc"], cfg["ndf"], cfg["netD"], cfg["n_layers_D"], cfg["norm"]), "normal", 0.02).to(dev)
    gan = networks.GANLoss(cfg["gan_mode"]).to(dev); l1 = nn.L1Loss()
    oG = torch.optim.Adam(G.parameters(), lr=cfg["lr"], betas=(cfg["beta1"], cfg["beta2"])); oD = torch.optim.Adam(D.parameters(), lr=cfg["lr"], betas=(cfg["beta1"], cfg["beta2"]))
    lam = lambda ep: 1.0 - max(0, ep + 1 - cfg["epochs_const"]) / float(cfg["epochs_decay"] + 1)
    sG, sD = LambdaLR(oG, lam), LambdaLR(oD, lam)
    if a.epochs != E_cfg: print(f"note: --epochs {a.epochs} != {E_cfg}; lr schedule truncated, not rescaled", flush=True)
    to_t = lambda X: torch.from_numpy(X)[None, None].float().div(127.5).sub(1).to(dev)
    meta = dict(fold=a.fold, seed=a.seed, cfg=a.config, cfg_sha256=cfg_sha, split_sha256=split_sha, train_donor=F.train_donor, r2star_train_donor_p1_p99_5=list(F.r2_train), thionin_high_p99_5=F.t_high)

    @torch.no_grad()
    def score_val():
        G.eval(); per = {m: [] for m in (*METS, "L1_full")}
        for A, B in zip(VA, VB):
            pr = ((G(to_t(A))[0, 0] + 1) / 2).clamp(0, 1).cpu().numpy().astype(np.float32)
            for mn, x in zip((*METS, "L1_full"), slice_metrics(pr, B.astype(np.float32) / 255.0, B > 0)): per[mn].append(x)
        G.train(); return {m: float(np.mean(v)) for m, v in per.items()}

    print(f"{now()} fold {a.fold}; train donor {F.train_donor}; seed {a.seed}; device {dev}; train {len(tr_ids)} val {len(va_ids)}; epochs {a.epochs}; cfg sha {cfg_sha[:12]}; split sha {split_sha[:12]}", flush=True)
    hist = open(out / "history.csv", "w"); hist.write("epoch,train_L1_all_pixels,val_L1,val_SSIM,val_PSNR,val_L1_full,lr,train_seconds,val_seconds\n"); hist.flush()
    best, best_ep = float("inf"), 0; G.train(); D.train()
    for ep in range(a.epochs):
        t0 = time.time(); order = torch.randperm(len(tr_ids), generator=torch.Generator().manual_seed(a.seed + ep)).tolist(); sl = torch.zeros((), device=dev)
        for i in order:
            A, B = to_t(TA[i]), to_t(TB[i]); fake = G(A)
            for p in D.parameters(): p.requires_grad = True
            oD.zero_grad(); lD = 0.5 * (gan(D(torch.cat([A, fake.detach()], 1)), False) + gan(D(torch.cat([A, B], 1)), True)); lD.backward(); oD.step()
            for p in D.parameters(): p.requires_grad = False
            oG.zero_grad(); l1v = l1(fake, B); lG = gan(D(torch.cat([A, fake], 1)), True) + l1v * cfg["lambda_L1"]; lG.backward(); oG.step(); sl = sl + l1v.detach()
        lr = oG.param_groups[0]["lr"]; sG.step(); sD.step()
        if dev.type == "mps": torch.mps.synchronize()
        tsec = time.time() - t0; t1 = time.time(); done = ep + 1; v = score_val(); vsec = time.time() - t1
        if not a.no_checkpoint:
            if v["L1"] < best: best, best_ep = v["L1"], done; torch.save({"G": G.state_dict(), "epoch": done, "val_L1": best, **meta}, out / "ckpt_best.pt")
            if done == a.epochs: torch.save({"G": G.state_dict(), "epoch": done, "val_L1": v["L1"], **meta}, out / "ckpt_final.pt")
        hist.write(f"{done},{float(sl) / len(order):.6f},{v['L1']:.6f},{v['SSIM']:.6f},{v['PSNR']:.4f},{v['L1_full']:.6f},{lr:.3e},{tsec:.1f},{vsec:.1f}\n"); hist.flush()
        print(f"{now()} epoch {done:3d}/{a.epochs} train_sec {tsec:.1f} val_sec {vsec:.1f} lr {lr:.2e} train_L1 {float(sl) / len(order):.4f} val_L1 {v['L1']:.4f}" + (f" (best {best:.4f}@{best_ep})" if not a.no_checkpoint else ""), flush=True)
    hist.close()
    if not a.no_checkpoint: (out / "TRAINING_DONE").write_text(f"{now()} epochs {a.epochs}; best validation L1 {best:.6f} at epoch {best_ep}\n"); print(f"{now()} DONE: best val {best:.4f} at epoch {best_ep}", flush=True)


if __name__ == "__main__":
    main()
