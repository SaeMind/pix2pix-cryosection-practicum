import json, subprocess, sys
from pathlib import Path
import pytest
from mpbench._synthetic import make_dataset, make_split

AUDIT = Path(__file__).resolve().parents[1] / "scripts" / "leakage_audit.py"


@pytest.fixture(scope="module")
def csv_path(tmp_path_factory):
    return make_dataset(tmp_path_factory.mktemp("audit"))


def run(tmp_path, csv_path, kind):
    p = tmp_path / f"{kind}.json"; p.write_text(json.dumps(make_split(csv_path, kind)))
    return subprocess.run([sys.executable, str(AUDIT), "--split", str(p), "--mode", "subject"], capture_output=True, text=True)


def test_clean_split_passes(tmp_path, csv_path):
    r = run(tmp_path, csv_path, "clean"); assert r.returncode == 0, r.stdout + r.stderr; assert "PASS" in r.stdout


def test_train_test_subject_overlap_fails(tmp_path, csv_path):
    r = run(tmp_path, csv_path, "subject_overlap"); assert r.returncode == 1; assert "subject overlap train/test" in r.stdout


def test_validation_block_present_in_training_fails(tmp_path, csv_path):
    r = run(tmp_path, csv_path, "val_block_in_train"); assert r.returncode == 1; assert "validation block present in train" in r.stdout
