"""Dataset #2 Pix2Pix smoke test: a few epochs on train, validation scored on val only. No test slice is opened; no checkpoint is saved.
Hyper-parameters are read (not modified) from configs/nextbrain_fold5_he.json; the training step is the one in run_lopo.py.
usage: nice -n 19 .venv/bin/python scripts/dataset2_smoke_train.py --epochs 3 --out qc/dataset2_smoke.json"""
import argparse, json, random, sys, time
from pathlib import Path
import numpy as np
import torch, torch.nn as nn
from torch.optim.lr_scheduler import LambdaLR
sys.path.insert(0, str(Path(__file__).resolve().parent)); sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from dataset2_common import METS, d2, load_split, open_volumes, slice_metrics
from models import networks


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--data-dir", default="~/practicum_data/ds003590/data"); ap.add_argument("--config", default="configs/nextbrain_fold5_he.json")
    ap.add_argument("--epochs", type=int, default=3); ap.add_argument("--out", required=True); ap.add_argument("--repo-root", default="."); ap.add_argument("--device", default=None)
    a = ap.parse_args(); cfg = json.load(open(a.config)); doc = d2.load_frozen_split(repo_root=a.repo_root); vols = open_volumes(a.data_dir, doc)
    tr_ids, TA, TB = load_split(vols, doc, "train"); va_ids, VA, VB = load_split(vols, doc, "val"); assert not set(tr_ids) & set(va_ids)
    random.seed(cfg["seed"]); np.random.seed(cfg["seed"]); torch.manual_seed(cfg["seed"])
    dev = torch.device(a.device) if a.device else torch.device("cuda" if torch.cuda.is_available() else "mps" if torch.backends.mps.is_available() else "cpu")
    G = networks.init_net(networks.define_G(1, 3, cfg["ngf"], cfg["netG"], cfg["norm"], cfg["use_dropout"]), "normal", 0.02).to(dev)
    D = networks.init_net(networks.define_D(4, cfg["ndf"], cfg["netD"], cfg["n_layers_D"], cfg["norm"]), "normal", 0.02).to(dev)
    gan = networks.GANLoss(cfg["gan_mode"]).to(dev); l1 = nn.L1Loss()
    oG = torch.optim.Adam(G.parameters(), lr=cfg["lr"], betas=(cfg["beta1"], cfg["beta2"])); oD = torch.optim.Adam(D.parameters(), lr=cfg["lr"], betas=(cfg["beta1"], cfg["beta2"]))
    lam = lambda ep: 1.0 - max(0, ep + 1 - cfg["epochs_const"]) / float(cfg["epochs_decay"] + 1)
    sG, sD = LambdaLR(oG, lam), LambdaLR(oD, lam)
    to_t = lambda A, B: (torch.from_numpy(A)[None, None].float().div(127.5).sub(1).to(dev), torch.from_numpy(B).permute(2, 0, 1)[None].float().div(127.5).sub(1).to(dev))

    @torch.no_grad()
    def score_val():
        G.eval(); per = {m: [] for m in (*METS, "L1_full")}
        for A, B in zip(VA, VB):
            pr = ((G(torch.from_numpy(A)[None, None].float().div(127.5).sub(1).to(dev))[0] + 1) / 2).clamp(0, 1).permute(1, 2, 0).cpu().numpy().astype(np.float32)
            for mn, x in zip((*METS, "L1_full"), slice_metrics(pr, B.astype(np.float32) / 255.0, B.max(axis=2) > 0)): per[mn].append(x)
        G.train(); return {m: float(np.mean(v)) for m, v in per.items()}

    rows = []; G.train(); D.train()
    print(f"device {dev}; train {len(tr_ids)} val {len(va_ids)}; epochs {a.epochs}", flush=True)
    for ep in range(a.epochs):
        t0 = time.time(); order = torch.randperm(len(tr_ids), generator=torch.Generator().manual_seed(cfg["seed"] + ep)).tolist(); sl = torch.zeros((), device=dev)
        for i in order:
            A, B = to_t(TA[i], TB[i]); fake = G(A)
            for p in D.parameters(): p.requires_grad = True
            oD.zero_grad(); lD = 0.5 * (gan(D(torch.cat([A, fake.detach()], 1)), False) + gan(D(torch.cat([A, B], 1)), True)); lD.backward(); oD.step()
            for p in D.parameters(): p.requires_grad = False
            oG.zero_grad(); l1v = l1(fake, B); lG = gan(D(torch.cat([A, fake], 1)), True) + l1v * cfg["lambda_L1"]; lG.backward(); oG.step(); sl = sl + l1v.detach()
        sG.step(); sD.step()
        if dev.type == "mps": torch.mps.synchronize()
        train_sec = time.time() - t0; v = score_val()
        rows.append({"epoch": ep + 1, "train_seconds": round(train_sec, 1), "epoch_seconds_incl_val": round(time.time() - t0, 1), "train_L1_all_pixels": float(sl) / len(order), **{f"val_{k}": x for k, x in v.items()}})
        print(rows[-1], flush=True)
    res = {"purpose": "pipeline smoke test only (3 epochs); not a result", "device": str(dev), "n_train": len(tr_ids), "n_val": len(va_ids), "config": a.config, "seed": cfg["seed"], "t2w_hi_train_only": vols.t2w_hi,
           "epochs": rows, "mean_train_seconds_per_epoch": float(np.mean([r["train_seconds"] for r in rows])), "mean_seconds_per_epoch_incl_val": float(np.mean([r["epoch_seconds_incl_val"] for r in rows])),
           "test_split_opened": False, "checkpoint_saved": False}
    Path(a.out).write_text(json.dumps(res, indent=1)); print("mean train s/epoch", res["mean_train_seconds_per_epoch"], "| incl. val", res["mean_seconds_per_epoch_incl_val"])


if __name__ == "__main__":
    main()
