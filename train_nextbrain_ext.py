#!/usr/bin/env python3
"""train_nextbrain_ext.py: constant-LR continuation of ONE finished NextBrain fold (EXTENSION_PLAN.md). Unlocked, exploratory, post hoc. NOT LAUNCHED by whoever wrote it.
usage (from the repo root; do not launch while fold 5 trains or is being scored):
  nice -n 19 pix2pix_env/bin/python train_nextbrain_ext.py --config configs/nextbrain_fold1_he.json --root ~/Data/NextBrain --start_ckpt outputs/nextbrain_fold1_he/ckpt_latest.pt

Derived from the `--mode train` branch of scripts/train_nextbrain_fold.py (which is not edited). Differences, all deliberate:
  * Starts from the epoch-100 full state (G, D, Adam moments, CPU/MPS RNG). The optimizer lr stored there is exactly 0.0 (LambdaLR factor 1 - 51/51), so lr is SET to --lr (default cfg lr 2e-4) after loading. No scheduler: lr is constant. The stored schedulers are not restored.
  * Output only to a NEW directory whose name ends in `_ext` (default outputs/nextbrain_fold<k>_he_ext); never the original directory; the start checkpoint is only read, hashed before and after.
  * G-only snapshots ckpt_ep<N>.pt and a row in EXT_RECORD.csv every --record_every epochs (200, 300, ... with start 100); the stopping rule of EXTENSION_PLAN.md section 5 is applied at each record:
    continue only if (best validation L1 before the block) - (minimum validation L1 in the block) > sd20_reference, where sd20_reference = SD (ddof 1) of the last 20 validation L1 values of the original run (frozen at launch).
    Always stop at --max_epoch (default 1000). Stops happen only at record epochs, so the final checkpoint is always ckpt_ep<N>.pt.
  * EXT_START.json freezes: start checkpoint sha256, sd20_reference, original best, lr, git HEAD and the sha256 of score_ext.py (the scorer refuses to run if its own hash differs).
  * Resume: if <out_dir>/ckpt_latest.pt exists the run resumes from it (same state as the original resume, plus the rule bookkeeping).
Test records are never loaded (asserted before any file is opened). Debug-only flags: --smoke_iters, --synthetic_npz (arrays TA, TB, VA, VB; used by tests/test_train_ext.py; no real data), --device."""
import argparse, csv, hashlib, json, math, os, random, subprocess, sys, time
from pathlib import Path
import numpy as np

REPO = Path(__file__).resolve().parent
RECORD_COLS = ["epoch", "val_L1_at_epoch", "mean_val_L1_last20", "best_val_L1_in_block", "best_epoch_in_block", "best_val_L1_so_far", "improvement_vs_previous_best", "sd20_reference", "rule_decision", "snapshot_file", "snapshot_sha256", "utc"]


def refuse(msg):
    sys.stderr.write("REFUSED: " + msg + "\n"); sys.exit(2)


def utc(): return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def sha256_file(p, chunk=1 << 22):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(chunk), b""): h.update(b)
    return h.hexdigest()


def read_history(path):
    """-> (epochs, val_L1) taking only the epoch and val_L1 fields by position; a repeated epoch keeps the last row."""
    by = {}
    with open(path, newline="") as f:
        rd = csv.reader(f); h = next(rd); ie, iv = h.index("epoch"), h.index("val_L1")
        for r in rd:
            if r: by[int(r[ie])] = float(r[iv])
    ep = sorted(by); return ep, [by[e] for e in ep]


def sd20_reference(path, start_epoch, n=20):
    ep, v = read_history(path)
    if ep[-1] != start_epoch: raise ValueError(f"{path}: last epoch {ep[-1]} != start epoch {start_epoch}")
    last = v[-n:]
    if len(last) < 2: raise ValueError("need at least 2 epochs for an SD")
    m = sum(last) / len(last); return math.sqrt(sum((x - m) ** 2 for x in last) / (len(last) - 1)), m


def rule_decision(best_before, block_min, sd20, epoch, max_epoch):
    """-> (decision, improvement). stop_max_epoch at max_epoch; otherwise continue only if improvement > sd20 (strictly)."""
    imp = best_before - block_min
    if epoch >= max_epoch: return "stop_max_epoch", imp
    return ("continue" if imp > sd20 else "stop_rule"), imp


def block_record(hist, epoch, record_every, orig_best_val, sd20, max_epoch):
    """hist: list of dicts with epoch, val_L1 (extension epochs only). Returns the EXT_RECORD fields for the block (epoch-record_every, epoch]."""
    blk = [h for h in hist if epoch - record_every < h["epoch"] <= epoch]; assert blk and blk[-1]["epoch"] == epoch, "block does not end at the record epoch"
    mn = min(blk, key=lambda h: (h["val_L1"], h["epoch"])); before = [h["val_L1"] for h in hist if h["epoch"] <= epoch - record_every]
    best_before = min([orig_best_val] + before); dec, imp = rule_decision(best_before, mn["val_L1"], sd20, epoch, max_epoch)
    last20 = [h["val_L1"] for h in blk][-20:]
    return dict(epoch=epoch, val_L1_at_epoch=blk[-1]["val_L1"], mean_val_L1_last20=sum(last20) / len(last20), best_val_L1_in_block=mn["val_L1"], best_epoch_in_block=mn["epoch"],
                best_val_L1_so_far=min(best_before, mn["val_L1"]), improvement_vs_previous_best=imp, sd20_reference=sd20, rule_decision=dec)


def parse(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0]); ap.add_argument("--config", required=True); ap.add_argument("--root"); ap.add_argument("--start_ckpt", required=True)
    ap.add_argument("--out_dir"); ap.add_argument("--orig_history"); ap.add_argument("--start_epoch", type=int, default=100); ap.add_argument("--max_epoch", type=int, default=1000)
    ap.add_argument("--record_every", type=int, default=100); ap.add_argument("--lr", type=float); ap.add_argument("--device", default="auto", choices=["auto", "cpu"])
    ap.add_argument("--smoke_iters", type=int, default=0); ap.add_argument("--synthetic_npz"); return ap.parse_args(argv)


def run(a):
    import torch, torch.nn as nn
    sys.path.insert(0, str(REPO)); os.chdir(REPO)
    from models import networks
    cfg = json.load(open(a.config)); fold = cfg["fold"]; start_ck = Path(a.start_ckpt)
    od = Path(a.out_dir or f"outputs/nextbrain_fold{fold}_he_ext"); orig_dir = start_ck.resolve().parent
    if not od.name.endswith("_ext"): refuse(f"out_dir name must end in '_ext': {od}")
    if od.resolve() == orig_dir: refuse("out_dir is the directory of the start checkpoint")
    if not start_ck.is_file(): refuse(f"start checkpoint not found: {start_ck}")
    lr = a.lr if a.lr is not None else cfg["lr"]; resume = (od / "ckpt_latest.pt").exists()
    if (od / "EXT_DONE.txt").exists(): refuse(f"{od}/EXT_DONE.txt exists: this extension already finished")
    if resume and not (od / "EXT_START.json").is_file(): refuse(f"{od} has a ckpt_latest.pt but no EXT_START.json: not a directory this script created; will not resume from it")
    if not resume and od.exists() and any(od.iterdir()): refuse(f"{od} is not empty and has no ckpt_latest.pt to resume from")
    if a.record_every < 1 or a.max_epoch <= a.start_epoch: refuse("bad --record_every / --max_epoch")
    if a.start_epoch % a.record_every or a.max_epoch % a.record_every: refuse("--start_epoch and --max_epoch must be multiples of --record_every (blocks must align)")
    score_py = REPO / "score_ext.py"
    if not resume and not score_py.is_file(): refuse("score_ext.py must exist before launch (its hash is frozen in EXT_START.json)")
    random.seed(cfg["seed"]); np.random.seed(cfg["seed"]); torch.manual_seed(cfg["seed"])
    dev = torch.device("cpu") if a.device == "cpu" else torch.device("cuda" if torch.cuda.is_available() else "mps" if torch.backends.mps.is_available() else "cpu")
    # ---- data (test isolation asserted before any file is opened)
    if a.synthetic_npz:
        z = np.load(a.synthetic_npz); TA, TB, VA, VB = z["TA"], z["TB"], z["VA"], z["VB"]; excl = set()
        print("SYNTHETIC DATA (test only)", flush=True)
    else:
        from PIL import Image
        root = Path(a.root or cfg["data_root"]).expanduser(); S = json.load(open(cfg["splits"])); test_ids = {r["id"] for r in S["test"]}; test_subjects = {r["subject"] for r in S["test"]}
        excl = set(cfg["exclude_blocks"]); keep = lambda recs: [r for r in recs if f"{r['subject']}/{r['block']}" not in excl]; train, val = keep(S["train"]), keep(S["val"])
        meta = {f"{r['case_id']}/{r['block']}/{r['slice']}": r for r in csv.DictReader(open(cfg["metadata"]))}; N = cfg["image_size"]
        for r in train + val: assert r["id"] not in test_ids and r["subject"] not in test_subjects, f"test-case record in train/val: {r['id']}"

        def load(rec):   # copy of load() in scripts/train_nextbrain_fold.py
            assert rec["id"] not in test_ids and rec["subject"] not in test_subjects, f"test-case record requested: {rec['id']}"
            m = meta[rec["id"]]; cd = root / f"Case{m['case_number']}"
            he = Image.open(cd / m[f"path_{cfg['target']}"]).convert("RGB"); mri = Image.open(cd / m["path_MRI"]).convert("L"); mri = mri.resize(he.size, Image.BILINEAR)
            s = N / max(he.size); nw, nh = round(he.size[0] * s), round(he.size[1] * s); y0, x0 = (N - nh) // 2, (N - nw) // 2
            A = np.zeros((N, N), np.uint8); B = np.zeros((N, N, 3), np.uint8)
            A[y0:y0 + nh, x0:x0 + nw] = np.asarray(mri.resize((nw, nh), Image.BILINEAR)); B[y0:y0 + nh, x0:x0 + nw] = np.asarray(he.resize((nw, nh), Image.BILINEAR))
            return A, B
        t0 = time.time(); TA = np.stack([load(r)[0] for r in train]); TB = np.stack([load(r)[1] for r in train]); VA = np.stack([load(r)[0] for r in val]); VB = np.stack([load(r)[1] for r in val])
        print(f"preloaded train {len(train)} val {len(val)} in {time.time() - t0:.0f}s; excluded {sorted(excl)}", flush=True)
    if a.smoke_iters: VA, VB = VA[:32], VB[:32]
    # ---- models and optimizers
    G = networks.init_net(networks.define_G(1, 3, cfg["ngf"], cfg["netG"], cfg["norm"], cfg["use_dropout"]), "normal", 0.02).to(dev)
    D = networks.init_net(networks.define_D(4, cfg["ndf"], cfg["netD"], cfg["n_layers_D"], cfg["norm"]), "normal", 0.02).to(dev)
    gan = networks.GANLoss(cfg["gan_mode"]).to(dev); l1 = nn.L1Loss()
    oG = torch.optim.Adam(G.parameters(), lr=lr, betas=(cfg["beta1"], cfg["beta2"])); oD = torch.optim.Adam(D.parameters(), lr=lr, betas=(cfg["beta1"], cfg["beta2"]))
    T = lambda A, B: (torch.from_numpy(A)[None, None].float().div(127.5).sub(1).to(dev), torch.from_numpy(B).permute(2, 0, 1)[None].float().div(127.5).sub(1).to(dev))
    set_lr = lambda: [g.__setitem__("lr", lr) for o in (oG, oD) for g in o.param_groups]

    def restore_rng(ck):
        torch.set_rng_state(ck["rng_cpu"])
        try: torch.mps.set_rng_state(ck["rng_mps"]) if dev.type == "mps" and ck.get("rng_mps") is not None else None
        except Exception as e: print("warning: MPS RNG state not restored:", e, flush=True)

    od.mkdir(parents=True, exist_ok=True)
    if not resume:
        sha0 = sha256_file(start_ck); ck = torch.load(start_ck, map_location="cpu", weights_only=False)
        if ck["epoch"] != a.start_epoch: refuse(f"start checkpoint epoch {ck['epoch']} != --start_epoch {a.start_epoch}")
        hp = Path(a.orig_history or orig_dir / "history.csv"); sd20, m20 = sd20_reference(hp, a.start_epoch); hv = min(read_history(hp)[1])
        if abs(hv - ck["best_val"]) > 2e-5: refuse(f"history.csv minimum {hv} != checkpoint best_val {ck['best_val']}")
        G.load_state_dict(ck["G"]); D.load_state_dict(ck["D"]); oG.load_state_dict(ck["oG"]); oD.load_state_dict(ck["oD"]); stored_lr = oG.param_groups[0]["lr"]; set_lr(); restore_rng(ck)
        head = subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True, cwd=REPO).stdout.strip()
        meta_start = dict(fold=fold, created_utc=utc(), git_head=head, config=str(a.config), config_sha256=sha256_file(a.config), start_ckpt=str(start_ck), start_ckpt_sha256=sha0, start_epoch=a.start_epoch,
                          stored_optimizer_lr_in_start_ckpt=stored_lr, lr_set_to=lr, orig_best_val=float(ck["best_val"]), orig_best_epoch=int(ck["best_ep"]), sd20_reference=sd20, mean20_original=m20,
                          max_epoch=a.max_epoch, record_every=a.record_every, score_ext_sha256=sha256_file(score_py), synthetic=bool(a.synthetic_npz))
        (od / "EXT_START.json").write_text(json.dumps(meta_start, indent=1))
        with open(od / "EXT_RECORD.csv", "w", newline="") as f:
            f.write(f"# EXPLORATORY (post hoc) constant-LR continuation of fold {fold}; start checkpoint {start_ck} sha256 {sha0}\n# sd20_reference {sd20!r} (SD, ddof 1, last 20 validation L1 values of the original run); original best {ck['best_val']!r} at epoch {ck['best_ep']}\n")
            csv.writer(f).writerow(RECORD_COLS)
        hist, ext_best_val, ext_best_ep, start = [], float("inf"), 0, a.start_epoch
    else:
        ms = json.load(open(od / "EXT_START.json")); sd20, orig_best_val_ = ms["sd20_reference"], ms["orig_best_val"]
        if sha256_file(start_ck) != ms["start_ckpt_sha256"]: refuse("start checkpoint hash differs from EXT_START.json")
        ck = torch.load(od / "ckpt_latest.pt", map_location="cpu", weights_only=False)
        G.load_state_dict(ck["G"]); D.load_state_dict(ck["D"]); oG.load_state_dict(ck["oG"]); oD.load_state_dict(ck["oD"]); set_lr(); restore_rng(ck)
        hist, ext_best_val, ext_best_ep, start = ck["hist"], ck["ext_best_val"], ck["ext_best_ep"], ck["epoch"]
        print(f"RESUMED extension from {od / 'ckpt_latest.pt'} after epoch {start}", flush=True)
    ms = json.load(open(od / "EXT_START.json")); sd20 = ms["sd20_reference"]; orig_best_val = ms["orig_best_val"]; sha0 = ms["start_ckpt_sha256"]

    def validate():
        G.eval(); out = []
        with torch.no_grad():
            for i in range(0, len(VA), 16):
                A = torch.from_numpy(VA[i:i + 16])[:, None].float().div(127.5).sub(1).to(dev); B = torch.from_numpy(VB[i:i + 16]).permute(0, 3, 1, 2).float().div(127.5).sub(1).to(dev)
                m = (A > -1).float(); d = (((G(A) + 1) / 2 - (B + 1) / 2).abs() * m).sum((1, 2, 3)) / (3 * m.sum((1, 2, 3))); out += d.cpu().tolist()
        G.train(); return float(np.mean(out))

    def atomic_save(obj, path):
        torch.save(obj, str(path) + ".tmp"); os.replace(str(path) + ".tmp", path)

    def curve(ep):
        try:
            import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
        except ImportError: return
        fig, ax = plt.subplots(figsize=(6, 4)); ax.plot([h["epoch"] for h in hist], [h["val_L1"] for h in hist], label="validation masked L1 (eval mode)")
        ax.axhline(orig_best_val, color="gray", ls=":", lw=1); ax.text(hist[-1]["epoch"], orig_best_val, "original best", fontsize=7, ha="right", va="bottom")
        ax.set_xlabel("epoch"); ax.set_ylabel("L1 [0,1]"); ax.set_title(f"fold {fold} constant-LR extension (exploratory), through epoch {ep}"); ax.legend(fontsize=7); fig.tight_layout(); fig.savefig(od / f"val_curve_epoch{ep:04d}.png", dpi=120); plt.close(fig)

    G.train(); D.train(); reason = None
    for ep in range(start, a.max_epoch):
        te0 = time.time(); order = torch.randperm(len(TA), generator=torch.Generator().manual_seed(cfg["seed"] + ep)).tolist()
        if a.smoke_iters: order = order[:a.smoke_iters]
        sg = sd_ = sl = torch.zeros((), device=dev)
        for i in order:
            A, B = T(TA[i], TB[i]); fake = G(A)
            for p in D.parameters(): p.requires_grad = True
            oD.zero_grad(); lD = 0.5 * (gan(D(torch.cat([A, fake.detach()], 1)), False) + gan(D(torch.cat([A, B], 1)), True)); lD.backward(); oD.step()
            for p in D.parameters(): p.requires_grad = False
            oG.zero_grad(); l1v = l1(fake, B); lG = gan(D(torch.cat([A, fake], 1)), True) + l1v * cfg["lambda_L1"]; lG.backward(); oG.step()
            sg = sg + lG.detach(); sd_ = sd_ + lD.detach(); sl = sl + l1v.detach()
        n_ = len(order); lr_now = oG.param_groups[0]["lr"]; v = validate(); improved = v < ext_best_val; E = ep + 1
        if improved:
            ext_best_val, ext_best_ep = v, E; atomic_save({"G": G.state_dict(), "epoch": E, "val_L1": v, "cfg": cfg}, od / "ckpt_best.pt")
        h = dict(epoch=E, lr=lr_now, G=float(sg) / n_, D=float(sd_) / n_, train_L1=float(sl) / n_, val_L1=v, seconds=time.time() - te0, best=improved); hist.append(h)
        rec = None
        if E % a.record_every == 0:
            snap = od / f"ckpt_ep{E}.pt"; atomic_save({"G": G.state_dict(), "epoch": E, "val_L1": v, "cfg": cfg}, snap)
            rec = block_record(hist, E, a.record_every, orig_best_val, sd20, a.max_epoch); rec.update(snapshot_file=snap.name, snapshot_sha256=sha256_file(snap), utc=utc())
            with open(od / "EXT_RECORD.csv", "a", newline="") as f: csv.DictWriter(f, fieldnames=RECORD_COLS).writerow(rec)
        ckl = dict(G=G.state_dict(), D=D.state_dict(), oG=oG.state_dict(), oD=oD.state_dict(), hist=hist, ext_best_val=ext_best_val, ext_best_ep=ext_best_ep, epoch=E, rng_cpu=torch.get_rng_state(),
                   rng_mps=(torch.mps.get_rng_state() if dev.type == "mps" else None)); atomic_save(ckl, od / "ckpt_latest.pt")
        with open(od / "history.csv", "w") as f:
            f.write("epoch,lr,G,D,train_L1,val_L1,seconds,best\n"); [f.write(f"{x['epoch']},{x['lr']:.6g},{x['G']:.5f},{x['D']:.5f},{x['train_L1']:.5f},{x['val_L1']:.5f},{x['seconds']:.1f},{int(x['best'])}\n") for x in hist]
        print(f"epoch {E:4d}/{a.max_epoch} lr {lr_now:.2e} G {h['G']:.4f} D {h['D']:.4f} L1 {h['train_L1']:.4f} val_L1 {v:.4f} ext-best {ext_best_val:.4f}@{ext_best_ep} sec {h['seconds']:.0f}{' *' if improved else ''}", flush=True)
        if rec:
            curve(E); print(f"RECORD epoch {E}: block best {rec['best_val_L1_in_block']:.5f}, improvement {rec['improvement_vs_previous_best']:+.5f} vs sd20 {sd20:.5f} -> {rec['rule_decision']}", flush=True)
            if rec["rule_decision"] != "continue": reason = {"stop_rule": "rule", "stop_max_epoch": "epoch_max"}[rec["rule_decision"]]; break
    sha1 = sha256_file(start_ck); unchanged = sha1 == sha0; final_epoch = hist[-1]["epoch"]
    (od / "EXT_DONE.txt").write_text(f"reason: {reason or 'epoch_max'}\nfinal_epoch: {final_epoch}\nfinal_checkpoint: ckpt_ep{final_epoch}.pt\next_best_val_L1: {ext_best_val:.6f}\next_best_epoch: {ext_best_ep}\n"
                                     f"start_ckpt_sha256_before: {sha0}\nstart_ckpt_sha256_after: {sha1}\nstart_ckpt_unchanged: {unchanged}\nfinished_utc: {utc()}\n")
    print(f"DONE: reason {reason or 'epoch_max'}, final epoch {final_epoch}, extension best val {ext_best_val:.4f} at epoch {ext_best_ep}; start checkpoint unchanged: {unchanged}", flush=True)
    return 0 if unchanged else 4


if __name__ == "__main__":
    sys.exit(run(parse()))
