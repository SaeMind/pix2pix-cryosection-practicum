import dataclasses
import pytest
from mpbench import DatasetManifest, PairRecord, SchemaError
from mpbench.adapters import digimouse


def rec(i=0, **kw):
    base = dict(dataset_id="d", subject_id="s", block_id="01", slice_index=i, input_paths={"MRI": f"a/{i}.png"}, target_path=f"b/{i}.png", target_stain="HE",
                input_size=(8, 8), target_size=(8, 8), registration_status="registered_by_us", verified_pair=True, flags=(), license="L", source_url="u", source_version="v")
    base.update(kw); return PairRecord(**base)


def manifest(n=3, listed=None, verified=None, recs=None):
    recs = recs if recs is not None else [rec(i) for i in range(n)]
    return DatasetManifest("d", pair_count_listed=n if listed is None else listed, pair_count_verified=n if verified is None else verified, records=recs)


def test_valid_manifest_passes():
    assert manifest().validate().pair_count_verified == 3


def test_rejects_verified_count_differing_from_listed():
    with pytest.raises(SchemaError, match="differs from listed"):
        manifest(n=3, verified=2).validate()


def test_rejects_dataset_with_unverified_pair():
    recs = [rec(0), rec(1), rec(2, registration_status="unverified", verified_pair=False)]
    with pytest.raises(SchemaError, match="unverified"):
        manifest(n=3, verified=2, recs=recs).validate()
    # even when the counts are made to agree, the unverified pair is rejected
    with pytest.raises(SchemaError, match="unverified"):
        manifest(n=3, verified=3, recs=recs).validate()


def test_rejects_unverified_flag_with_verified_status():
    with pytest.raises(SchemaError):
        rec(0, registration_status="unverified", verified_pair=True).validate()


def test_rejects_absolute_and_parent_paths_and_bad_status():
    for bad in (dict(target_path="/abs/x.png"), dict(input_paths={"MRI": "../x.png"}), dict(registration_status="maybe"), dict(slice_index=-1), dict(input_size=(0, 4))):
        with pytest.raises(SchemaError):
            rec(0, **bad).validate()


def test_unverified_status_is_allowed_on_a_record_but_not_in_a_manifest():
    r = rec(0, registration_status="unverified", verified_pair=False); r.validate()
    with pytest.raises(SchemaError):
        manifest(n=1, verified=0, recs=[r]).validate()


def test_digimouse_adapter_is_frozen():
    with pytest.raises(NotImplementedError, match="frozen"):
        digimouse.records_from_csv("x.csv")


def test_record_is_immutable():
    with pytest.raises(dataclasses.FrozenInstanceError):
        rec(0).slice_index = 5
