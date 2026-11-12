"""Dataset #2 constant-lr extension of ONE finished run (PROTOCOL_DATASET2_ADDENDUM2.md). EXPLORATORY: the test split was already scored for the 100-epoch checkpoints.
Resumes seed 20261111 from ckpt_final.pt (epoch 100) and trains at a constant lr (default: the config lr) to --max-epoch. Validation L1 every epoch; G snapshot every --record-every epochs.
Never loads, scores or references the test split. Writes only to a NEW directory; the start checkpoint is read and hashed (before and after), never modified.
LIMITATION, stated in the addendum: ckpt_final.pt holds only G (no D, no Adam moments, no RNG), so this is NOT an exact continuation: D is freshly initialised and both Adam optimisers restart.
dataset2_train.py keeps all logic inside main() and is hashed, so nothing can be imported from it; the training step and validation below mirror it line for line, and the shared helpers come from dataset2_common.
usage: caffeinate -dimsu .venv/bin/python scripts/dataset2_train_ext.py --start runs/dataset2_seed20261111/ckpt_final.pt --out runs/dataset2_seed20261111_ext"""
import argparse, hashlib, json, random, sys, time
from pathlib import Path
import numpy as np
import torch, torch.nn as nn
sys.path.insert(0, str(Path(__file__).resolve().parent)); sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from dataset2_common import METS, d2, load_split, open_volumes, slice_metrics
from models import networks

sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()


def locked_hash(repo, rel):
    for ln in (Path(repo) / "LOCK_HASHES.txt").read_text().splitlines():
        if ln and not ln.startswith("#") and ln.split(None, 1)[1].strip() == rel: return ln.split()[0]
    return None


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--data-dir", default="~/practicum_data/ds003590/data"); ap.add_argument("--config", default="configs/nextbrain_fold5_he.json")
    ap.add_argument("--start", required=True); ap.add_argument("--out", required=True); ap.add_argument("--max-epoch", type=int, default=1000); ap.add_argument("--record-every", type=int, default=100)
    ap.add_argument("--lr", type=float); ap.add_argument("--repo-root", default="."); a = ap.parse_args()
    cfg = json.load(open(a.config)); lr = a.lr if a.lr is not None else cfg["lr"]; out = Path(a.out)
    if out.exists(): sys.exit(f"{out} already exists; refusing to overwrite (a crashed extension is logged, not silently re-run)")
    start = Path(a.start); sha0 = sha(start); lk = locked_hash(a.repo_root, str(start))
    if lk is not None and lk != sha0: sys.exit(f"{start} hash {sha0} differs from LOCK_HASHES.txt {lk}; refusing")
    ck = torch.load(start, map_location="cpu", weights_only=False); seed, e0 = int(ck["seed"]), int(ck["epoch"]); assert e0 < a.max_epoch
    out.mkdir(parents=True)
    doc = d2.load_frozen_split(repo_root=a.repo_root); split_sha = sha(Path(a.repo_root) / "splits/dataset2_split.json"); assert split_sha == ck["split_sha256"], "split differs from the one the start checkpoint was trained on"
    vols = open_volumes(a.data_dir, doc); assert abs(vols.t2w_hi - ck["t2w_hi"]) < 1e-9
    tr_ids, TA, TB = load_split(vols, doc, "train"); va_ids, VA, VB = load_split(vols, doc, "val"); assert not set(tr_ids) & set(va_ids)   # load_split asserts train/val only: the test split is never loaded
    random.seed(seed + 1000); np.random.seed(seed + 1000); torch.manual_seed(seed + 1000)   # fresh D init and dropout stream; the original run's RNG state was not saved
    dev = torch.device("cuda" if torch.cuda.is_available() else "mps" if torch.backends.mps.is_available() else "cpu")
    G = networks.define_G(1, 3, cfg["ngf"], cfg["netG"], cfg["norm"], cfg["use_dropout"]); G.load_state_dict(ck["G"]); G = G.to(dev)
    D = networks.init_net(networks.define_D(4, cfg["ndf"], cfg["netD"], cfg["n_layers_D"], cfg["norm"]), "normal", 0.02).to(dev)
    gan = networks.GANLoss(cfg["gan_mode"]).to(dev); l1 = nn.L1Loss()
    oG = torch.optim.Adam(G.parameters(), lr=lr, betas=(cfg["beta1"], cfg["beta2"])); oD = torch.optim.Adam(D.parameters(), lr=lr, betas=(cfg["beta1"], cfg["beta2"]))
    to_t = lambda A, B: (torch.from_numpy(A)[None, None].float().div(127.5).sub(1).to(dev), torch.from_numpy(B).permute(2, 0, 1)[None].float().div(127.5).sub(1).to(dev))
    meta = dict(seed=seed, cfg=a.config, cfg_sha256=sha(a.config), split_sha256=split_sha, t2w_hi=vols.t2w_hi, start_ckpt=str(start), start_ckpt_sha256=sha0, start_epoch=e0, lr_constant=lr,
                note="extension: D freshly initialised and Adam restarted (only G was saved at epoch 100); exploratory")
    json.dump(dict(**meta, device=str(dev), started_utc=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), max_epoch=a.max_epoch, record_every=a.record_every), open(out / "EXT_START.json", "w"), indent=1)

    @torch.no_grad()
    def score_val():
        G.eval(); per = {m: [] for m in (*METS, "L1_full")}
        for A, B in zip(VA, VB):
            pr = ((G(torch.from_numpy(A)[None, None].float().div(127.5).sub(1).to(dev))[0] + 1) / 2).clamp(0, 1).permute(1, 2, 0).cpu().numpy().astype(np.float32)
            for mn, x in zip((*METS, "L1_full"), slice_metrics(pr, B.astype(np.float32) / 255.0, B.max(axis=2) > 0)): per[mn].append(x)
        G.train(); return {m: float(np.mean(v)) for m, v in per.items()}

    print(f"extension of seed {seed} from epoch {e0} (sha {sha0[:12]}) to {a.max_epoch}; constant lr {lr}; device {dev}; train {len(tr_ids)} val {len(va_ids)}; D fresh, Adam fresh", flush=True)
    hist = open(out / "history_ext.csv", "w"); hist.write("epoch,train_L1_all_pixels,val_L1,val_SSIM,val_PSNR,val_L1_full,lr,seconds\n"); hist.flush(); G.train(); D.train()
    for ep in range(e0, a.max_epoch):
        t0 = time.time(); order = torch.randperm(len(tr_ids), generator=torch.Generator().manual_seed(seed + ep)).tolist(); sl = torch.zeros((), device=dev)
        for i in order:
            A, B = to_t(TA[i], TB[i]); fake = G(A)
            for p in D.parameters(): p.requires_grad = True
            oD.zero_grad(); lD = 0.5 * (gan(D(torch.cat([A, fake.detach()], 1)), False) + gan(D(torch.cat([A, B], 1)), True)); lD.backward(); oD.step()
            for p in D.parameters(): p.requires_grad = False
            oG.zero_grad(); l1v = l1(fake, B); lG = gan(D(torch.cat([A, fake], 1)), True) + l1v * cfg["lambda_L1"]; lG.backward(); oG.step(); sl = sl + l1v.detach()
        done = ep + 1; v = score_val(); sec = time.time() - t0
        hist.write(f"{done},{float(sl) / len(order):.6f},{v['L1']:.6f},{v['SSIM']:.6f},{v['PSNR']:.4f},{v['L1_full']:.6f},{lr:.3e},{sec:.1f}\n"); hist.flush()
        if done % a.record_every == 0: torch.save({"G": G.state_dict(), "epoch": done, "val_L1": v["L1"], **meta}, out / f"ckpt_ep{done}.pt")
        print(f"epoch {done:4d}/{a.max_epoch} sec {sec:.1f} lr {lr:.2e} train_L1 {float(sl) / len(order):.4f} val_L1 {v['L1']:.4f}", flush=True)
    hist.close(); assert sha(start) == sha0, "start checkpoint changed during the run"; (out / "TRAINING_DONE").write_text(time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()) + "\n")


if __name__ == "__main__":
    main()
