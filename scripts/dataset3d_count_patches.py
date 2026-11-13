import sys, json, numpy as np
sys.path.insert(0, "."); from mpbench import dataset3_io as io
D = "~/practicum_data/ahead"; sp = json.load(open("splits/dataset3_split.json"))
def runs(l):
    l = sorted(l); out = []; s = p = None
    for x in l:
        if s is None: s = p = x
        elif x == p + 1: p = x
        else: out.append((s, p)); s = p = x
    out.append((s, p)); return out
res = {}
for donor, con, fold in (("122017", "thionin", "A"), ("122017", "r2star", "A"), ("152017", "r2star", "B")):
    v = io.Dataset3Volume(D, donor, con); vol = np.moveaxis(v._by_k, 0, 1)   # back to raw axes (394,466,378); axis 1 = coronal
    m = io.tissue_mask(vol); tr = runs(sp["folds"][fold]["train_slices"]); out = {"shape": list(vol.shape), "tissue_voxels": int(m.sum()), "fraction_of_grid": float(m.mean()), "train_runs_axis1": tr, "train_run_len": [b - a + 1 for a, b in tr]}
    def count(p, ext=None):
        px, py, pz = (p, p, p) if ext is None else ext; c = {"n_grid": 0, "frac>=0.5": 0, "frac>=0.01": 0, "frac==1": 0}
        for x in range(0, vol.shape[0] - px + 1, px):
            for z in range(0, vol.shape[2] - pz + 1, pz):
                for y0 in range(0, vol.shape[1] - py + 1, py):
                    c["n_grid"] += 1; f = m[x:x+px, y0:y0+py, z:z+pz].mean(); c["frac>=0.5"] += f >= 0.5; c["frac>=0.01"] += f >= 0.01; c["frac==1"] += f == 1.0
        return {k: int(v) for k, v in c.items()}
    out["whole_volume_nonoverlapping"] = {str(p): count(p) for p in (64, 96)}
    # patches whose axis-1 window lies entirely inside one train run (grid on x,z; window starts at each run start)
    def count_train(px, py, pz):
        c = {"n_grid": 0, "frac>=0.5": 0, "frac>=0.01": 0, "frac==1": 0}
        for a, b in tr:
            n = (b - a + 1) // py
            for k in range(n):
                y0 = a + k * py
                for x in range(0, vol.shape[0] - px + 1, px):
                    for z in range(0, vol.shape[2] - pz + 1, pz):
                        c["n_grid"] += 1; f = m[x:x+px, y0:y0+py, z:z+pz].mean(); c["frac>=0.5"] += f >= 0.5; c["frac>=0.01"] += f >= 0.01; c["frac==1"] += f == 1.0
        return {k: int(v) for k, v in c.items()}
    out["train_runs_only"] = {"64^3": count_train(64, 64, 64), "96^3": count_train(96, 96, 96), "64x48x64 (axis1 = 48)": count_train(64, 48, 64), "96x48x96 (axis1 = 48)": count_train(96, 48, 96)}
    res[f"{donor}_{con}"] = out; print(donor, con, json.dumps(out), flush=True)
json.dump(res, open("outputs/dataset3/count3d_patches.json", "w"), indent=1)
