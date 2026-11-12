from pathlib import Path
import json
import pytest
from mpbench import iter_pairs, read_fold, read_metadata
from mpbench._synthetic import make_dataset, make_split, N_SLICES, BLOCKS, SUBJECTS
from mpbench.adapters import nextbrain
from mpbench.loader import main as loader_main


@pytest.fixture(scope="module")
def synth(tmp_path_factory):
    out = tmp_path_factory.mktemp("synth"); csv_path = make_dataset(out)
    fold_path = out / "fold.json"; fold_path.write_text(json.dumps(make_split(csv_path, "clean")))
    return out, csv_path, fold_path


def test_records_are_relative_and_complete(synth):
    out, csv_path, _ = synth; recs = read_metadata(csv_path)
    assert len(recs) == len(SUBJECTS) * len(BLOCKS) * N_SLICES * 2   # HE and LFB per slice
    for r in recs:
        r.validate()
        assert not Path(r.target_path).is_absolute() and all(not Path(p).is_absolute() for p in r.input_paths.values())
        assert r.registration_status == "unverified" and r.verified_pair is False and r.input_size == (40, 32)


def test_iter_pairs_resolves_under_root(synth):
    out, csv_path, _ = synth; recs = read_metadata(csv_path)
    pairs = list(iter_pairs(recs, out / "data", stain="HE"))
    assert len(pairs) == len(recs) // 2
    assert all(p.target_file.is_file() and p.input_files["MRI"].is_file() for p in pairs)


def test_fold_split_iteration(synth):
    out, csv_path, fold_path = synth; recs = read_metadata(csv_path); fold = read_fold(fold_path)
    n = {s: len(list(iter_pairs(recs, out / "data", fold, s, "HE"))) for s in ("train", "val", "test")}
    assert n == {"train": 12, "val": 6, "test": 9}
    assert {p.record.subject_id for p in iter_pairs(recs, out / "data", fold, "test", "HE")} == {"S3"}


def test_missing_file_is_reported(synth, tmp_path):
    out, csv_path, _ = synth; recs = read_metadata(csv_path)
    with pytest.raises(FileNotFoundError):
        list(iter_pairs(recs, tmp_path))   # an empty root


def test_manifest_from_nextbrain_layout_is_rejected_as_unverified(synth):
    from mpbench import SchemaError
    _, csv_path, _ = synth
    with pytest.raises(SchemaError, match="unverified"):
        nextbrain.manifest_from_csv(csv_path).validate()


def test_cli(synth, capsys):
    out, csv_path, fold_path = synth
    assert loader_main(["--meta", str(csv_path), "--root", str(out / "data"), "--fold", str(fold_path), "--split", "test", "--stain", "HE", "--check-exists"]) == 0
    assert "9 pairs" in capsys.readouterr().out
