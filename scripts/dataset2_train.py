"""Dataset #2 Pix2Pix training for one seed. Train slices only; validation (val slices) scored every epoch for the best-validation checkpoint.
Saves the best-validation generator and the final-epoch generator. Does not load, score or reference the held-out split.
Hyper-parameters are read unchanged from configs/nextbrain_fold5_he.json; the seed changes initialisation, shuffling and dropout only.
usage: .venv/bin/python scripts/dataset2_train.py --seed 20261111 --out runs/dataset2_seed20261111 [--epochs 100]"""
import argparse, hashlib, json, random, sys, time
from pathlib import Path
import numpy as np
import torch, torch.nn as nn
from torch.optim.lr_scheduler import LambdaLR
sys.path.insert(0, str(Path(__file__).resolve().parent)); sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from dataset2_common import METS, d2, load_split, open_volumes, slice_metrics
from models import networks


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--data-dir", default="~/practicum_data/ds003590/data"); ap.add_argument("--config", default="configs/nextbrain_fold5_he.json")
    ap.add_argument("--seed", type=int, required=True); ap.add_argument("--epochs", type=int, default=100); ap.add_argument("--out", required=True); ap.add_argument("--repo-root", default=".")
    a = ap.parse_args(); cfg = json.load(open(a.config)); cfg_sha = hashlib.sha256(open(a.config, "rb").read()).hexdigest()
    out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    if any((out / f).exists() for f in ("history.csv", "ckpt_best.pt", "ckpt_final.pt")): sys.exit(f"{out} already holds a run; refusing to overwrite")
    doc = d2.load_frozen_split(repo_root=a.repo_root); split_sha = hashlib.sha256(open(Path(a.repo_root) / "splits/dataset2_split.json", "rb").read()).hexdigest()
    vols = open_volumes(a.data_dir, doc); tr_ids, TA, TB = load_split(vols, doc, "train"); va_ids, VA, VB = load_split(vols, doc, "val"); assert not set(tr_ids) & set(va_ids)
    random.seed(a.seed); np.random.seed(a.seed); torch.manual_seed(a.seed)
    dev = torch.device("cuda" if torch.cuda.is_available() else "mps" if torch.backends.mps.is_available() else "cpu")
    G = networks.init_net(networks.define_G(1, 3, cfg["ngf"], cfg["netG"], cfg["norm"], cfg["use_dropout"]), "normal", 0.02).to(dev)
    D = networks.init_net(networks.define_D(4, cfg["ndf"], cfg["netD"], cfg["n_layers_D"], cfg["norm"]), "normal", 0.02).to(dev)
    gan = networks.GANLoss(cfg["gan_mode"]).to(dev); l1 = nn.L1Loss()
    oG = torch.optim.Adam(G.parameters(), lr=cfg["lr"], betas=(cfg["beta1"], cfg["beta2"])); oD = torch.optim.Adam(D.parameters(), lr=cfg["lr"], betas=(cfg["beta1"], cfg["beta2"]))
    lam = lambda ep: 1.0 - max(0, ep + 1 - cfg["epochs_const"]) / float(cfg["epochs_decay"] + 1)
    sG, sD = LambdaLR(oG, lam), LambdaLR(oD, lam)
    if a.epochs != cfg["epochs_const"] + cfg["epochs_decay"]: print(f"note: --epochs {a.epochs} != {cfg['epochs_const'] + cfg['epochs_decay']}; lr schedule truncated, not rescaled", flush=True)
    to_t = lambda A, B: (torch.from_numpy(A)[None, None].float().div(127.5).sub(1).to(dev), torch.from_numpy(B).permute(2, 0, 1)[None].float().div(127.5).sub(1).to(dev))
    meta = dict(seed=a.seed, cfg=a.config, cfg_sha256=cfg_sha, split_sha256=split_sha, t2w_hi=vols.t2w_hi)

    @torch.no_grad()
    def score_val():
        G.eval(); per = {m: [] for m in (*METS, "L1_full")}
        for A, B in zip(VA, VB):
            pr = ((G(torch.from_numpy(A)[None, None].float().div(127.5).sub(1).to(dev))[0] + 1) / 2).clamp(0, 1).permute(1, 2, 0).cpu().numpy().astype(np.float32)
            for mn, x in zip((*METS, "L1_full"), slice_metrics(pr, B.astype(np.float32) / 255.0, B.max(axis=2) > 0)): per[mn].append(x)
        G.train(); return {m: float(np.mean(v)) for m, v in per.items()}

    print(f"seed {a.seed}; device {dev}; train {len(tr_ids)} val {len(va_ids)}; epochs {a.epochs}; cfg sha {cfg_sha[:12]}; split sha {split_sha[:12]}", flush=True)
    hist = open(out / "history.csv", "w"); hist.write("epoch,train_L1_all_pixels,val_L1,val_SSIM,val_PSNR,val_L1_full,lr,seconds\n"); hist.flush()
    best = float("inf"); G.train(); D.train()
    for ep in range(a.epochs):
        t0 = time.time(); order = torch.randperm(len(tr_ids), generator=torch.Generator().manual_seed(a.seed + ep)).tolist(); sl = torch.zeros((), device=dev)
        for i in order:
            A, B = to_t(TA[i], TB[i]); fake = G(A)
            for p in D.parameters(): p.requires_grad = True
            oD.zero_grad(); lD = 0.5 * (gan(D(torch.cat([A, fake.detach()], 1)), False) + gan(D(torch.cat([A, B], 1)), True)); lD.backward(); oD.step()
            for p in D.parameters(): p.requires_grad = False
            oG.zero_grad(); l1v = l1(fake, B); lG = gan(D(torch.cat([A, fake], 1)), True) + l1v * cfg["lambda_L1"]; lG.backward(); oG.step(); sl = sl + l1v.detach()
        lr = oG.param_groups[0]["lr"]; sG.step(); sD.step(); done = ep + 1; v = score_val()
        if v["L1"] < best:
            best = v["L1"]; torch.save({"G": G.state_dict(), "epoch": done, "val_L1": best, **meta}, out / "ckpt_best.pt")
        if done == a.epochs: torch.save({"G": G.state_dict(), "epoch": done, "val_L1": v["L1"], **meta}, out / "ckpt_final.pt")
        sec = time.time() - t0
        hist.write(f"{done},{float(sl) / len(order):.6f},{v['L1']:.6f},{v['SSIM']:.6f},{v['PSNR']:.4f},{v['L1_full']:.6f},{lr:.3e},{sec:.1f}\n"); hist.flush()
        print(f"epoch {done:3d}/{a.epochs} sec {sec:.1f} lr {lr:.2e} train_L1 {float(sl) / len(order):.4f} val_L1 {v['L1']:.4f} (best {best:.4f})", flush=True)
    hist.close()


if __name__ == "__main__":
    main()
