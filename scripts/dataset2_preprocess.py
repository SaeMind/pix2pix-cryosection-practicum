"""Dataset #2 preprocessing: resample T2w onto each histology slice (through both affines), put the pair on the 256x256 harness grid, write PNGs and a QC table.
Reads the frozen split (hash-checked against LOCK_DATASET2.txt). Raw archives and volumes are only read. This is preprocessing, not scoring.

Development sample (train only, no test slice is opened):
    nice -n 19 .venv/bin/python scripts/dataset2_preprocess.py --sample 5 --out-dir ~/practicum_data/ds003590/processed_sample --qc-md qc/dataset2_sample_qc.md
Full preprocessing (all splits; the test PNGs are written but nothing is scored):
    nice -n 19 .venv/bin/python scripts/dataset2_preprocess.py --splits train val test --include-test --out-dir ~/practicum_data/ds003590/processed --qc-md qc/dataset2_full_qc.md
"""
import argparse, csv, json, logging, sys, time
from pathlib import Path
import numpy as np
from PIL import Image
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from mpbench import dataset2_io as io
from mpbench.adapters import dataset2 as d2

MIN_MRI_PX = 500      # a slice whose resampled T2w has fewer positive pixels is excluded (reason: mri_empty_after_resample)
MIN_FOV = 0.99        # fraction of the histology slice inside the T2w grid


def iou(a, b): return float((a & b).sum() / max((a | b).sum(), 1))


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--data-dir", default="~/practicum_data/ds003590/data"); ap.add_argument("--out-dir", required=True); ap.add_argument("--qc-md"); ap.add_argument("--repo-root", default=".")
    ap.add_argument("--splits", nargs="+", default=["train"], choices=list(d2.SPLITS)); ap.add_argument("--include-test", action="store_true", help="required to touch test slices")
    ap.add_argument("--sample", type=int, default=0, help="use N evenly spaced non-empty slices per requested split instead of all"); ap.add_argument("--scale-step", type=int, default=1)
    a = ap.parse_args(); logging.basicConfig(level=logging.INFO, format="%(message)s")
    if "test" in a.splits and not a.include_test: sys.exit("test slices requested without --include-test; refusing")
    doc = d2.load_frozen_split(repo_root=a.repo_root); out = Path(a.out_dir).expanduser(); out.mkdir(parents=True, exist_ok=True)
    t0 = time.time(); vols = io.Dataset2Volumes(a.data_dir, t2w_hi=1.0, verify=True); g = vols.geometry
    print("geometry:", json.dumps({k: g[k] for k in ("hist_shape", "mri_shape", "hist_zooms", "mri_zooms", "axcodes", "hist_box_inside_mri_box", "relative_rotation_deg")}), flush=True)
    # normalisation from TRAINING slices only
    train_ne = doc["nonempty_slice_indices"]["train"]; assert set(train_ne).isdisjoint(vols.empty)
    hi = io.fit_t2w_scale(vols.hist, vols.mri, train_ne, step=a.scale_step); vols.t2w_hi = hi
    json.dump({"t2w_hi_p99.5_train_only": hi, "fit_on": f"{len(train_ne[::a.scale_step])} train slices", "mapping": "uint8 = clip(t2w/hi,0,1)*255"}, open(out / "normalization.json", "w"), indent=1)
    print(f"T2w scale hi = {hi:.4f} (train slices only; {time.time() - t0:.0f}s)", flush=True)

    # empty-slice log for the requested splits (reason: no brain voxel in the nissl slice)
    rows = []
    for s in a.splits:
        listed = [i for blk in doc["blocks"] if blk["split"] == s for i in range(blk["range"][0], blk["range"][1] + 1)]
        emp = [i for i in listed if i in set(vols.empty)]
        for i in emp: rows.append(dict(split=s, slice=i, status="excluded", reason="empty_nissl_slice", fov="", mri_px="", iou_identity="", iou_flip_ud="", iou_flip_lr="", iou_rot180="", ncc=""))
        print(f"{s}: {len(listed)} grid slices, {len(emp)} empty (excluded, logged), {len(listed) - len(emp)} candidate", flush=True)
        ne = doc["nonempty_slice_indices"][s]; assert sorted(set(listed) - set(emp)) == sorted(ne), f"{s}: frozen non-empty list disagrees with the volume"
        pick = ne if not a.sample else [ne[int(round(x))] for x in np.linspace(0, len(ne) - 1, a.sample)]
        (out / s).mkdir(exist_ok=True); panel = []
        for k in pick:
            try:
                A0 = io.resample_mri_slice(vols.hist, vols.mri, k); B0 = io.histology_slice(vols.hist, k); fov = io.fov_fraction(vols.hist, vols.mri, k)
                nz = int((A0 > 0).sum()); mb = B0.max(axis=2) > 0; ma = A0 > 0
                if nz < MIN_MRI_PX: rows.append(dict(split=s, slice=k, status="excluded", reason="mri_empty_after_resample", fov=f"{fov:.3f}", mri_px=nz, iou_identity="", iou_flip_ud="", iou_flip_lr="", iou_rot180="", ncc="")); continue
                if fov < MIN_FOV: rows.append(dict(split=s, slice=k, status="excluded", reason=f"outside_mri_fov<{MIN_FOV}", fov=f"{fov:.3f}", mri_px=nz, iou_identity="", iou_flip_ud="", iou_flip_lr="", iou_rot180="", ncc="")); continue
                A, B = io.to_harness_grid(io.t2w_to_uint8(A0, hi), B0, 256)
                Image.fromarray(A).save(out / s / f"slice_{k:03d}_T2w.png"); Image.fromarray(B).save(out / s / f"slice_{k:03d}_nissl.png")
                both = ma & mb; ncc = float(np.corrcoef(A0[both], B0.mean(axis=2)[both])[0, 1]) if both.sum() > 10 else float("nan")
                rows.append(dict(split=s, slice=k, status="processed", reason="", fov=f"{fov:.3f}", mri_px=nz, iou_identity=f"{iou(ma, mb):.3f}", iou_flip_ud=f"{iou(ma[::-1], mb):.3f}",
                                 iou_flip_lr=f"{iou(ma[:, ::-1], mb):.3f}", iou_rot180=f"{iou(ma[::-1, ::-1], mb):.3f}", ncc=f"{ncc:.3f}"))
                panel.append(np.concatenate([np.stack([A] * 3, 2), B], 1))
            except Exception as e:   # noqa: BLE001 -- recorded as a failure, never skipped silently
                rows.append(dict(split=s, slice=k, status="failed", reason=repr(e)[:120], fov="", mri_px="", iou_identity="", iou_flip_ud="", iou_flip_lr="", iou_rot180="", ncc=""))
        if panel and a.sample: Image.fromarray(np.concatenate(panel, 0)).save(out / f"panel_{s}.png")
    cols = ["split", "slice", "status", "reason", "fov", "mri_px", "iou_identity", "iou_flip_ud", "iou_flip_lr", "iou_rot180", "ncc"]
    with open(out / "qc.csv", "w", newline="") as f: w = csv.DictWriter(f, cols); w.writeheader(); w.writerows(rows)
    from collections import Counter
    cnt = Counter((r["split"], r["status"], r["reason"]) for r in rows); print("QC counts:", dict(cnt))
    if a.qc_md:
        L = ["# Dataset #2 preprocessing QC", "", f"Frozen split `splits/dataset2_split.json` (hash-checked). Split axis 2 is UNVERIFIED (inferred). T2w scale hi = {hi:.4f} (99.5th percentile of positive resampled T2w over training slices only).",
             f"Geometry (asserted): histology {g['hist_shape']} at {g['hist_zooms'][0]} mm, T2w {g['mri_shape']} at {g['mri_zooms'][0]} mm, axis codes {g['axcodes']} for both, histology world box inside the T2w world box, relative rotation {g['relative_rotation_deg']:.2f} deg.",
             f"Exclusion rules: empty nissl slice; fewer than {MIN_MRI_PX} positive resampled T2w pixels; less than {MIN_FOV:.0%} of the slice inside the T2w grid. A failure is any exception.", "",
             "| split | processed | failed | excluded (reason: n) |", "|---|---|---|---|"]
        for s in a.splits:
            r = [x for x in rows if x["split"] == s]; ex = Counter(x["reason"] for x in r if x["status"] == "excluded")
            L.append(f"| {s} | {sum(x['status'] == 'processed' for x in r)} | {sum(x['status'] == 'failed' for x in r)} | {', '.join(f'{k}: {v}' for k, v in ex.items()) or '0'} |")
        proc = [x for x in rows if x["status"] == "processed"]
        if proc:
            L += ["", "Per processed slice (descriptive; IoU = overlap of T2w>0 with nissl>0 on the histology grid under four orientation hypotheses, ncc = Pearson r of T2w with gray nissl inside both masks). Registration quality is UNVERIFIED.", "",
                  "| split | slice | fov | iou identity | flip ud | flip lr | rot180 | ncc |", "|---|---|---|---|---|---|---|---|"]
            L += [f"| {x['split']} | {x['slice']} | {x['fov']} | {x['iou_identity']} | {x['iou_flip_ud']} | {x['iou_flip_lr']} | {x['iou_rot180']} | {x['ncc']} |" for x in proc]
        Path(a.qc_md).write_text("\n".join(L) + "\n")
    print(f"done in {time.time() - t0:.0f}s; outputs in {out}")


if __name__ == "__main__":
    main()
