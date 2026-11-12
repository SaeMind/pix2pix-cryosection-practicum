"""Map outputs/nextbrain_metadata/nextbrain_all_cases.csv onto the benchmark schema.

One record per (complete non-empty triplet, target stain); the input is the MRI, the target is the H&E or LFB image.
Paths are made relative to the dataset root by prefixing "Case{case_number}/" (the CSV paths are relative to each Case directory).
Source licence, URL and version are not in the metadata CSV and are recorded as "UNVERIFIED". The registration status is
"unverified" for every pair (alignment between MRI and histology has not been verified), so manifest validation rejects this
dataset until pairs are verified; this is intended.
"""
from __future__ import annotations
import csv
from ..schema import DatasetManifest, PairRecord

DATASET_ID = "nextbrain"
STAINS = ("HE", "LFB")


def _size(text: str) -> tuple:
    w, h = text.lower().split("x"); return int(w), int(h)


def records_from_csv(csv_path, stains=STAINS) -> list:
    out = []
    with open(csv_path, newline="") as f:
        for r in csv.DictReader(f):
            if r["complete_nonempty_triplet"] != "True": continue
            flags = []
            if r.get("sizes_match_MRI_HE_LFB") != "True": flags.append("size_mismatch")
            if r.get("visual_qc_status") not in (None, "", "PASS"): flags.append(f"visual_qc:{r.get('visual_qc_status')}")
            for stain in stains:
                out.append(PairRecord(
                    dataset_id=DATASET_ID, subject_id=r["case_id"], block_id=r["block"], slice_index=int(r["slice"].split("_")[1]),
                    input_paths={"MRI": f"Case{r['case_number']}/{r['path_MRI']}"}, target_path=f"Case{r['case_number']}/{r[f'path_{stain}']}", target_stain=stain,
                    input_size=_size(r["size_MRI"]), target_size=_size(r[f"size_{stain}"]),
                    registration_status="unverified", verified_pair=False, flags=tuple(flags),
                    license="UNVERIFIED", source_url="UNVERIFIED", source_version="UNVERIFIED"))
    return out


def manifest_from_csv(csv_path, stains=STAINS) -> DatasetManifest:
    recs = records_from_csv(csv_path, stains)
    return DatasetManifest(dataset_id=DATASET_ID, pair_count_listed=len(recs), pair_count_verified=sum(r.verified_pair for r in recs), records=recs)
