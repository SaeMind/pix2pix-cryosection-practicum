#!/usr/bin/env python3
"""NextBrain fold 3 (Case 3 / P58-16 held out), MRI -> H&E Pix2Pix, 1,000 epochs, best-validation checkpointing.  Cloud-GPU copy of the TRAIN mode of
scripts/train_nextbrain_fold.py: same splits (splits/nextbrain_fold3.json), same exclusions (P85-18/28 = Case 4 block 28, EX9-19/48 = Case 5 block 48; removed
from train and validation at run time, the split file is untouched), same model, loss, optimiser, batch size, seed, preprocessing and validation metric.
The ONLY change is the schedule length: 500 constant + 500 linear-decay epochs (the 100-epoch run used 50 + 50), see SETUP.md.  Not a pre-registered run; exploratory.

The test split is never loaded (asserted before any file is opened).  Logs train and validation L1 every epoch to <out_dir>/history.csv.
usage (from anywhere):  python train_fold3_1000ep.py --repo /path/to/clone --root /path/to/NextBrain --out_dir /workspace/out_fold3_1000ep
Needs from the repo clone (read-only): models/networks.py, splits/nextbrain_fold3.json, outputs/nextbrain_metadata/nextbrain_all_cases.csv.  Resumes automatically from <out_dir>/ckpt_latest.pt."""
import argparse, csv, hashlib, json, os, random, sys, time
from pathlib import Path
import numpy as np
import torch, torch.nn as nn
from PIL import Image
from torch.optim.lr_scheduler import LambdaLR

HERE = Path(__file__).resolve().parent
ap = argparse.ArgumentParser()
ap.add_argument("--repo", default=str(HERE.parents[1]), help="repository clone (default: two levels above this file)")
ap.add_argument("--root", required=True, help="directory containing Case1..Case5 (only the files listed by make_file_list.py are needed)")
ap.add_argument("--config", default=str(HERE / "config_fold3_1000ep.json"))
ap.add_argument("--out_dir", default="out_fold3_1000ep")
ap.add_argument("--ckpt_every", type=int, default=1, help="write ckpt_latest.pt every N epochs (1 = as in the 100-epoch run; best checkpoint is always written when validation improves)")
ap.add_argument("--smoke_iters", type=int, default=0, help="debug only: use this many train records, 32 val records, 1 epoch of that length")
a = ap.parse_args()

repo = Path(a.repo).resolve(); sys.path.insert(0, str(repo))
from models import networks  # noqa: E402  (upstream pix2pix networks, unchanged)

cfg = json.load(open(a.config)); root = Path(a.root).expanduser()
assert cfg["fold"] == 3 and cfg["splits"] == "splits/nextbrain_fold3.json"
S = json.load(open(repo / cfg["splits"]))
split_sha = hashlib.sha256((repo / cfg["splits"]).read_bytes()).hexdigest()
test_ids = {r["id"] for r in S["test"]}; test_subjects = {r["subject"] for r in S["test"]}
excl = set(cfg["exclude_blocks"]); assert excl == {"P85-18/28", "EX9-19/48"}
keep = lambda recs: [r for r in recs if f"{r['subject']}/{r['block']}" not in excl]
train, val = keep(S["train"]), keep(S["val"])
meta = {f"{r['case_id']}/{r['block']}/{r['slice']}": r for r in csv.DictReader(open(repo / cfg["metadata"]))}
N = cfg["image_size"]; E = cfg["epochs_const"] + cfg["epochs_decay"]
for r in train + val:   # test isolation, asserted before any file is opened
    assert r["id"] not in test_ids and r["subject"] not in test_subjects, f"test-case record in train/val: {r['id']}"
if a.smoke_iters: train, val, E = train[:a.smoke_iters], val[:32], 1


def load(rec):
    assert rec["id"] not in test_ids and rec["subject"] not in test_subjects, f"test-case record requested: {rec['id']}"
    m = meta[rec["id"]]; cd = root / f"Case{m['case_number']}"
    he = Image.open(cd / m[f"path_{cfg['target']}"]).convert("RGB"); mri = Image.open(cd / m["path_MRI"]).convert("L")
    mri = mri.resize(he.size, Image.BILINEAR)                   # MRI -> target grid
    s = N / max(he.size); nw, nh = round(he.size[0] * s), round(he.size[1] * s)
    y0, x0 = (N - nh) // 2, (N - nw) // 2
    A = np.zeros((N, N), np.uint8); B = np.zeros((N, N, 3), np.uint8)
    A[y0:y0 + nh, x0:x0 + nw] = np.asarray(mri.resize((nw, nh), Image.BILINEAR))
    B[y0:y0 + nh, x0:x0 + nw] = np.asarray(he.resize((nw, nh), Image.BILINEAR))
    return A, B


random.seed(cfg["seed"]); np.random.seed(cfg["seed"]); torch.manual_seed(cfg["seed"])
dev = torch.device("cuda" if torch.cuda.is_available() else "mps" if torch.backends.mps.is_available() else "cpu")
G = networks.init_net(networks.define_G(1, 3, cfg["ngf"], cfg["netG"], cfg["norm"], cfg["use_dropout"]), "normal", 0.02).to(dev)
D = networks.init_net(networks.define_D(4, cfg["ndf"], cfg["netD"], cfg["n_layers_D"], cfg["norm"]), "normal", 0.02).to(dev)
gan = networks.GANLoss(cfg["gan_mode"]).to(dev); l1 = nn.L1Loss()
oG = torch.optim.Adam(G.parameters(), lr=cfg["lr"], betas=(cfg["beta1"], cfg["beta2"])); oD = torch.optim.Adam(D.parameters(), lr=cfg["lr"], betas=(cfg["beta1"], cfg["beta2"]))
T = lambda A, B: (torch.from_numpy(A)[None, None].float().div(127.5).sub(1).to(dev), torch.from_numpy(B).permute(2, 0, 1)[None].float().div(127.5).sub(1).to(dev))

od = Path(a.out_dir); od.mkdir(parents=True, exist_ok=True); LATEST, BEST = od / "ckpt_latest.pt", od / "ckpt_best.pt"
lam = lambda ep: 1.0 - max(0, ep + 1 - cfg["epochs_const"]) / float(cfg["epochs_decay"] + 1)   # upstream 'linear' policy, 0-based epoch
sG, sD = LambdaLR(oG, lam), LambdaLR(oD, lam)
t0 = time.time(); TA = np.stack([load(r)[0] for r in train]); TB = np.stack([load(r)[1] for r in train])
VA = np.stack([load(r)[0] for r in val]); VB = np.stack([load(r)[1] for r in val])
print(f"preloaded train {len(train)} val {len(val)} in {time.time() - t0:.0f}s; device {dev}; torch {torch.__version__}; excluded {sorted(excl)}; epochs {E} "
      f"({cfg['epochs_const']} const + {cfg['epochs_decay']} decay); split sha256 {split_sha[:16]}", flush=True)
json.dump(dict(device=str(dev), torch=torch.__version__, split_sha256=split_sha, n_train=len(train), n_val=len(val), excluded=sorted(excl), epochs=E, cfg=cfg,
               networks_sha256=hashlib.sha256((repo / "models/networks.py").read_bytes()).hexdigest()), open(od / "run_info.json", "w"), indent=1)

hist, best_val, best_ep, start = [], float("inf"), 0, 0
if LATEST.exists():   # resume (e.g. after a preempted instance)
    ck = torch.load(LATEST, map_location="cpu", weights_only=False)
    G.load_state_dict(ck["G"]); D.load_state_dict(ck["D"]); oG.load_state_dict(ck["oG"]); oD.load_state_dict(ck["oD"]); sG.load_state_dict(ck["sG"]); sD.load_state_dict(ck["sD"])
    hist, best_val, best_ep, start = ck["hist"], ck["best_val"], ck["best_ep"], ck["epoch"]
    torch.set_rng_state(ck["rng_cpu"])
    if dev.type == "cuda" and ck.get("rng_cuda") is not None: torch.cuda.set_rng_state(ck["rng_cuda"])
    print(f"RESUMED from {LATEST} after epoch {start}; best val {best_val:.4f} at epoch {best_ep}", flush=True)


def validate():
    G.eval(); out = []
    with torch.no_grad():
        for i in range(0, len(VA), 16):
            A = torch.from_numpy(VA[i:i + 16])[:, None].float().div(127.5).sub(1).to(dev); B = torch.from_numpy(VB[i:i + 16]).permute(0, 3, 1, 2).float().div(127.5).sub(1).to(dev)
            m = (A > -1).float()   # MRI > 0 on the uint8 grid
            d = (((G(A) + 1) / 2 - (B + 1) / 2).abs() * m).sum((1, 2, 3)) / (3 * m.sum((1, 2, 3)))
            out += d.cpu().tolist()
    G.train(); return float(np.mean(out))


def write_history():
    tmp = od / "history.csv.tmp"
    with open(tmp, "w") as f:
        f.write("epoch,lr,G,D,train_L1,val_L1,seconds,best\n")
        for x in hist: f.write(f"{x['epoch']},{x['lr']:.6g},{x['G']:.5f},{x['D']:.5f},{x['train_L1']:.5f},{x['val_L1']:.5f},{x['seconds']:.1f},{int(x['best'])}\n")
    os.replace(tmp, od / "history.csv")


G.train(); D.train()
for ep in range(start, E):
    te0 = time.time(); order = torch.randperm(len(train), generator=torch.Generator().manual_seed(cfg["seed"] + ep)).tolist()
    sg = sd = sl = torch.zeros((), device=dev)
    for i in order:
        A, B = T(TA[i], TB[i]); fake = G(A)
        for p in D.parameters(): p.requires_grad = True
        oD.zero_grad(); lD = 0.5 * (gan(D(torch.cat([A, fake.detach()], 1)), False) + gan(D(torch.cat([A, B], 1)), True)); lD.backward(); oD.step()
        for p in D.parameters(): p.requires_grad = False
        oG.zero_grad(); l1v = l1(fake, B); lG = gan(D(torch.cat([A, fake], 1)), True) + l1v * cfg["lambda_L1"]; lG.backward(); oG.step()
        sg = sg + lG.detach(); sd = sd + lD.detach(); sl = sl + l1v.detach()
    n_ = len(order); lr_now = oG.param_groups[0]["lr"]; sG.step(); sD.step()
    v = validate(); improved = v < best_val
    if improved:
        best_val, best_ep = v, ep + 1
        torch.save({"G": G.state_dict(), "epoch": ep + 1, "val_L1": v, "cfg": cfg}, str(BEST) + ".tmp"); os.replace(str(BEST) + ".tmp", BEST)
    h = dict(epoch=ep + 1, lr=lr_now, G=float(sg) / n_, D=float(sd) / n_, train_L1=float(sl) / n_, val_L1=v, seconds=time.time() - te0, best=improved); hist.append(h)
    write_history()
    if (ep + 1) % a.ckpt_every == 0 or ep + 1 == E:
        ck = dict(G=G.state_dict(), D=D.state_dict(), oG=oG.state_dict(), oD=oD.state_dict(), sG=sG.state_dict(), sD=sD.state_dict(), hist=hist, best_val=best_val, best_ep=best_ep,
                  epoch=ep + 1, rng_cpu=torch.get_rng_state(), rng_cuda=(torch.cuda.get_rng_state() if dev.type == "cuda" else None))
        torch.save(ck, str(LATEST) + ".tmp"); os.replace(str(LATEST) + ".tmp", LATEST)
    print(f"epoch {ep + 1:4d}/{E} lr {lr_now:.2e} G {h['G']:.4f} D {h['D']:.4f} train_L1 {h['train_L1']:.4f} val_L1 {v:.4f} best {best_val:.4f}@{best_ep} sec {h['seconds']:.0f}{' *' if improved else ''}", flush=True)
(od / "TRAINING_DONE").write_text(f"epochs {E}; best validation L1 {best_val:.6f} at epoch {best_ep}\n")
print(f"DONE: best val {best_val:.4f} at epoch {best_ep}", flush=True)
