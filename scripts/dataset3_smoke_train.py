"""Dataset #3 Pix2Pix loader smoke test (NOT a protocol run): a few epochs on the fold's train slices, validation block scored each epoch. No test slice is opened (the test donor's thionin
is never loaded and the test inputs are not read); no checkpoint is saved. Hyper-parameters are read, not modified, from configs/nextbrain_fold5_he.json (as Dataset #2); the only change is
1 input / 1 output channel (define_G(1, 1)) and a 2-channel discriminator input (define_D(2)). The seed is a smoke seed, not a protocol seed (20261115-20261117).
usage: nice -n 19 pix2pix_env/bin/python scripts/dataset3_smoke_train.py --fold A --seed 1 --epochs 3 --out qc/dataset3_smoke_foldA.json"""
import argparse, json, random, sys, time
from pathlib import Path
import numpy as np
import torch, torch.nn as nn
from torch.optim.lr_scheduler import LambdaLR
sys.path.insert(0, str(Path(__file__).resolve().parent)); sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from dataset3_common import METS, Dataset3Fold, slice_metrics
from models import networks


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--data-dir", default="~/practicum_data/ahead"); ap.add_argument("--config", default="configs/nextbrain_fold5_he.json"); ap.add_argument("--fold", default="A", choices=["A", "B"])
    ap.add_argument("--seed", type=int, required=True); ap.add_argument("--epochs", type=int, default=3); ap.add_argument("--out", required=True); ap.add_argument("--repo-root", default="."); ap.add_argument("--device", default=None)
    a = ap.parse_args()
    if a.seed in (20261115, 20261116, 20261117): sys.exit("protocol seeds are not allowed in the smoke test")
    cfg = json.load(open(a.config)); F = Dataset3Fold(a.fold, data_dir=a.data_dir, repo_root=a.repo_root)
    tr_ids, TA, TB = F.arrays("train"); va_ids, VA, VB = F.arrays("val"); assert not set(tr_ids) & set(va_ids)
    random.seed(a.seed); np.random.seed(a.seed); torch.manual_seed(a.seed)
    dev = torch.device(a.device) if a.device else torch.device("cuda" if torch.cuda.is_available() else "mps" if torch.backends.mps.is_available() else "cpu")
    G = networks.init_net(networks.define_G(1, 1, cfg["ngf"], cfg["netG"], cfg["norm"], cfg["use_dropout"]), "normal", 0.02).to(dev)
    D = networks.init_net(networks.define_D(2, cfg["ndf"], cfg["netD"], cfg["n_layers_D"], cfg["norm"]), "normal", 0.02).to(dev)
    gan = networks.GANLoss(cfg["gan_mode"]).to(dev); l1 = nn.L1Loss()
    oG = torch.optim.Adam(G.parameters(), lr=cfg["lr"], betas=(cfg["beta1"], cfg["beta2"])); oD = torch.optim.Adam(D.parameters(), lr=cfg["lr"], betas=(cfg["beta1"], cfg["beta2"]))
    lam = lambda ep: 1.0 - max(0, ep + 1 - cfg["epochs_const"]) / float(cfg["epochs_decay"] + 1)
    sG, sD = LambdaLR(oG, lam), LambdaLR(oD, lam)
    if a.epochs != cfg["epochs_const"] + cfg["epochs_decay"]: print(f"note: --epochs {a.epochs} != {cfg['epochs_const'] + cfg['epochs_decay']}; lr schedule truncated, not rescaled", flush=True)
    to_t = lambda X: torch.from_numpy(X)[None, None].float().div(127.5).sub(1).to(dev)

    @torch.no_grad()
    def score_val():
        G.eval(); per = {m: [] for m in (*METS, "L1_full")}
        for A, B in zip(VA, VB):
            pr = ((G(to_t(A))[0, 0] + 1) / 2).clamp(0, 1).cpu().numpy().astype(np.float32)
            for mn, x in zip((*METS, "L1_full"), slice_metrics(pr, B.astype(np.float32) / 255.0, B > 0)): per[mn].append(x)
        G.train(); return {m: float(np.mean(v)) for m, v in per.items()}

    rows = []; G.train(); D.train()
    print(f"fold {a.fold}; train donor {F.train_donor}; device {dev}; train {len(tr_ids)} val {len(va_ids)}; epochs {a.epochs}; seed {a.seed}", flush=True)
    for ep in range(a.epochs):
        t0 = time.time(); order = torch.randperm(len(tr_ids), generator=torch.Generator().manual_seed(a.seed + ep)).tolist(); sl = torch.zeros((), device=dev)
        for i in order:
            A, B = to_t(TA[i]), to_t(TB[i]); fake = G(A)
            for p in D.parameters(): p.requires_grad = True
            oD.zero_grad(); lD = 0.5 * (gan(D(torch.cat([A, fake.detach()], 1)), False) + gan(D(torch.cat([A, B], 1)), True)); lD.backward(); oD.step()
            for p in D.parameters(): p.requires_grad = False
            oG.zero_grad(); l1v = l1(fake, B); lG = gan(D(torch.cat([A, fake], 1)), True) + l1v * cfg["lambda_L1"]; lG.backward(); oG.step(); sl = sl + l1v.detach()
        sG.step(); sD.step()
        if dev.type == "mps": torch.mps.synchronize()
        train_sec = time.time() - t0; t1 = time.time(); v = score_val(); val_sec = time.time() - t1
        rows.append({"epoch": ep + 1, "train_seconds": round(train_sec, 1), "val_seconds": round(val_sec, 1), "train_L1_all_pixels": float(sl) / len(order), **{f"val_{k}": x for k, x in v.items()}})
        print(rows[-1], flush=True)
    res = {"purpose": "loader and pipeline smoke test only (not a protocol run, not a result)", "fold": a.fold, "device": str(dev), "n_train": len(tr_ids), "n_val": len(va_ids), "config": a.config, "seed": a.seed, "epochs": rows,
           "mean_train_seconds_per_epoch": float(np.mean([r["train_seconds"] for r in rows])), "mean_val_seconds_per_epoch": float(np.mean([r["val_seconds"] for r in rows])),
           "test_split_opened": False, "test_donor_thionin_loaded": False, "checkpoint_saved": False}
    Path(a.out).write_text(json.dumps(res, indent=1)); print("mean train s/epoch", res["mean_train_seconds_per_epoch"], "| mean val s/epoch", res["mean_val_seconds_per_epoch"])


if __name__ == "__main__":
    main()
