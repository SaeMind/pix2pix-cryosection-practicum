"""Pre-score verification of score_fold.py (locked in PROTOCOL_FOLD5.md / LOCK_HASHES.txt).

Nothing here touches real fold 5 data: every test builds a throw-away git repository under tmp_path, copies the real score_fold.py bytes into it, and exercises the guards there.
score_fold.py runs argparse and the guards at import time, so it cannot be imported as a module. The tests therefore exec only the part of the file that precedes the
`ap = argparse...` line (imports, constants, refuse/sha/git/guards) into a namespace whose __file__ points at the temp repo; score_fold.py itself is never edited.
Run:  python3 -m pytest tests/test_score_guards.py   (needs only pytest; the end-to-end test calls pix2pix_env/bin/python in a subprocess)."""
import ast, builtins, csv, hashlib, json, os, re, shutil, subprocess, sys, textwrap
from pathlib import Path
from unittest import mock

import pytest

REAL = Path(__file__).resolve().parent.parent
SCRIPT = REAL / "score_fold.py"
MARK = 'ap = argparse.ArgumentParser(); ap.add_argument("--checkpoint"'
OD = "outputs/nextbrain_fold5_he"
LOCKED = ["PROTOCOL_FOLD5.md", "splits/nextbrain_fold5.json", "score_fold.py", "folds1-4_sha256.txt", "configs/nextbrain_fold5_he.json", "scripts/eval_nextbrain_test_fold.py"]
GITENV = {**os.environ, "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@t", "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@t", "GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_SYSTEM": os.devnull}
ENV_PY = REAL / "pix2pix_env/bin/python"


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def git(repo, *a):
    return subprocess.run(["git", "-C", str(repo), *a], check=True, capture_output=True, text=True, env=GITENV).stdout.strip()


def write_lock(repo, commit):
    (repo / "LOCK_HASHES.txt").write_text("\n".join([f"# protocol_commit: {commit}"] + [f"{sha(repo / p)}  {p}" for p in LOCKED]) + "\n")


def commit_lock(repo, commit, msg="lock"):
    write_lock(repo, commit); git(repo, "add", "LOCK_HASHES.txt"); git(repo, "commit", "-q", "-m", msg)


BUILDER = textwrap.dedent('''
    import sys, json, csv, numpy as np, torch
    from pathlib import Path
    from PIL import Image
    repo, data, real = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
    sys.path.insert(0, str(repo))
    from models import networks
    rng = np.random.RandomState(0); train, test, meta = [], [], []
    def add(subject, num, block, k, bucket):
        sl = f"slice_{k:02d}"; d = data / f"Case{num}"; (d / "he").mkdir(parents=True, exist_ok=True); (d / "mri").mkdir(exist_ok=True)
        Image.fromarray(rng.randint(0, 256, (40, 48, 3), dtype=np.uint8)).save(d / "he" / f"{block}_{sl}.png")
        Image.fromarray(rng.randint(1, 256, (40, 46), dtype=np.uint8), "L").save(d / "mri" / f"{block}_{sl}.png")
        meta.append(dict(case_id=subject, block=block, slice=sl, case_number=num, path_HE=f"he/{block}_{sl}.png", path_MRI=f"mri/{block}_{sl}.png"))
        bucket.append(dict(id=f"{subject}/{block}/{sl}", subject=subject, block=block, slice=sl))
    for b in ("01", "02", "03"):
        for k in range(4): add("P57-16", 1, b, k, train)
    for k in range(2): add("P85-18", 4, "28", k, train)          # flagged block: must be dropped from the baseline fit
    for b in ("46", "47", "48", "49"):
        for k in range(5): add("EX9-19", 5, b, k, test)          # 20 test slices; block 48 is the flagged one
    (repo / "splits").mkdir(exist_ok=True); json.dump(dict(train=train, val=[], test=test), open(repo / "splits/nextbrain_fold5.json", "w"))
    (repo / "outputs/nextbrain_metadata").mkdir(parents=True, exist_ok=True)
    with open(repo / "outputs/nextbrain_metadata/nextbrain_all_cases.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(meta[0])); w.writeheader(); w.writerows(meta)
    cfg = json.load(open(real / "configs/nextbrain_fold5_he.json")); cfg["ngf"] = 4; cfg["ndf"] = 4
    json.dump(cfg, open(repo / "configs/nextbrain_fold5_he.json", "w"))
    torch.manual_seed(0); G = networks.define_G(1, 3, 4, cfg["netG"], cfg["norm"], cfg["use_dropout"])
    od = repo / "outputs/nextbrain_fold5_he"; od.mkdir(parents=True, exist_ok=True)
    torch.save({"G": G.state_dict(), "epoch": 17, "val_L1": 0.1}, od / "ckpt_best.pt")
''')


def make_repo(tmp_path, e2e=False):
    repo = tmp_path / "repo"; repo.mkdir()
    git(repo, "init", "-q", "-b", "main")
    (repo / ".gitignore").write_text("splits/\noutputs/\nruns/\n__pycache__/\n*.pyc\n")
    for d in ("scripts", "configs", "models", "util", "data", "options"):
        (repo / d).mkdir(exist_ok=True)
    if e2e:
        for d in ("models", "util", "data", "options"):
            shutil.rmtree(repo / d); shutil.copytree(REAL / d, repo / d, ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
    else:
        for d in ("models", "util", "data", "options"): (repo / d / "x.py").write_text("# stub\n")
    (repo / "scripts/eval_nextbrain_test_fold.py").write_text("# reference scorer stub\n")
    (repo / "configs/nextbrain_fold5_he.json").write_text("{}\n")
    (repo / "train.py").write_text("# train\n"); (repo / "test.py").write_text("# test\n")
    (repo / "PROTOCOL_FOLD5.md").write_text("# protocol\n"); (repo / "folds1-4_sha256.txt").write_text("0" * 64 + "  x\n")
    (repo / "score_fold.py").write_bytes(SCRIPT.read_bytes())          # the real, locked bytes
    (repo / "splits").mkdir(exist_ok=True); (repo / "splits/nextbrain_fold5.json").write_text("{}\n")
    od = repo / OD; od.mkdir(parents=True); (od / "ckpt_best.pt").write_bytes(b"b"); (od / "ckpt_final_ep100.pt").write_bytes(b"f")
    (repo / "runs/fold5").mkdir(parents=True); (repo / "runs/fold5/TRAINING_DONE").write_text("done\n")
    data = tmp_path / "data"
    if e2e:
        subprocess.run([str(ENV_PY), "-c", BUILDER, str(repo), str(data), str(REAL)], check=True, cwd=str(tmp_path))
    git(repo, "add", "-A"); git(repo, "commit", "-q", "-m", "protocol")
    pc = git(repo, "rev-parse", "HEAD"); commit_lock(repo, pc)
    return repo, pc, data


class Watch:
    """Spies on everything that would open a test image or write a results file."""
    def __init__(self, monkeypatch):
        self.hits, self.mocks = [], {}
        real_open = builtins.open
        def spy(file, *a, **k):
            if re.search(r"\.(jpe?g|png|tiff?|bmp)$|score_(best|final)\.json$", str(file), re.I): self.hits.append(str(file))
            return real_open(file, *a, **k)
        monkeypatch.setattr(builtins, "open", spy)
        self.mocks["json.dump"] = mock.Mock(); monkeypatch.setattr(json, "dump", self.mocks["json.dump"])
        try:
            import PIL.Image
            self.mocks["PIL.Image.open"] = mock.Mock(); monkeypatch.setattr(PIL.Image, "open", self.mocks["PIL.Image.open"])
        except ImportError:
            pass

    def inject(self, ns):   # names the script uses after the guards; none of them may be reached
        for n in ("load", "metrics", "boot", "paired", "desc"): self.mocks[n] = ns[n] = mock.Mock()

    def assert_untouched(self, repo):
        assert self.hits == [], f"test-image/results file opened: {self.hits}"
        for name, m in self.mocks.items(): assert m.call_count == 0, f"{name} was called"
        assert not list((repo / OD).glob("score_*.json")), "a results file exists"


@pytest.fixture
def env(tmp_path, monkeypatch):
    repo, pc, _ = make_repo(tmp_path)
    monkeypatch.chdir(repo)     # restores the real cwd after the test (the exec'd prefix calls os.chdir(REPO))
    src = (repo / "score_fold.py").read_text(); assert MARK in src, "score_fold.py layout changed"
    ns = {"__file__": str(repo / "score_fold.py"), "__name__": "score_fold_guards"}
    exec(compile(src.split(MARK)[0], str(repo / "score_fold.py"), "exec"), ns)
    w = Watch(monkeypatch); w.inject(ns)
    return type("Env", (), dict(repo=repo, pc=pc, ns=ns, watch=w))


def refuses(e, ckpt, needle):
    with pytest.raises(SystemExit) as x: e.ns["guards"](ckpt, OD)
    msg = str(x.value.code); assert msg.startswith("REFUSED") and needle in msg, msg
    e.watch.assert_untouched(e.repo)


def test_a_modified_scoped_tracked_file_refuses(env):
    (env.repo / "train.py").write_text("# train\n# edited after lock\n")      # tracked, in scope, not itself hash-locked
    refuses(env, "best", "not clean")
    assert not (env.repo / OD / ".scored_best").exists()


def test_a2_untracked_file_in_scope_refuses(env):
    (env.repo / "scripts/new_tool.py").write_text("print(1)\n")
    refuses(env, "best", "not clean")


def test_b_missing_training_done_refuses(env):
    (env.repo / "runs/fold5/TRAINING_DONE").unlink()
    refuses(env, "best", "TRAINING_DONE")
    assert not (env.repo / OD / ".scored_best").exists()


def test_c_existing_scored_best_refuses(env):
    (env.repo / OD / ".scored_best").write_text("earlier\n")
    refuses(env, "best", "already been scored")


def test_c2_scored_best_does_not_block_final(env):
    (env.repo / OD / ".scored_best").write_text("earlier\n")
    assert env.ns["guards"]("final", OD)[0] == env.pc


def test_d_existing_scored_final_refuses(env):
    (env.repo / OD / ".scored_final").write_text("earlier\n")
    refuses(env, "final", "already been scored")


def test_e_hash_mismatch_in_lock_refuses(env):
    (env.repo / "PROTOCOL_FOLD5.md").write_text("# protocol, edited\n")
    git(env.repo, "add", "PROTOCOL_FOLD5.md"); git(env.repo, "commit", "-q", "-m", "edit protocol")   # tree is clean: the hash is the only reason to refuse
    refuses(env, "best", "does not verify")


def test_f_protocol_commit_not_ancestor_refuses(env):
    empty = git(env.repo, "hash-object", "-t", "tree", "-w", os.devnull)
    orphan = git(env.repo, "commit-tree", empty, "-m", "unrelated")
    assert subprocess.run(["git", "-C", str(env.repo), "merge-base", "--is-ancestor", orphan, "HEAD"]).returncode != 0
    commit_lock(env.repo, orphan, "lock to unrelated commit")
    refuses(env, "best", "not an ancestor")


def test_f2_protocol_differs_from_its_commit_refuses(env):
    (env.repo / "PROTOCOL_FOLD5.md").write_text("# protocol, amended without a new commit-line\n")
    git(env.repo, "add", "PROTOCOL_FOLD5.md"); git(env.repo, "commit", "-q", "-m", "amend")
    commit_lock(env.repo, env.pc, "re-hash lock but keep old protocol commit")             # hashes verify, tree clean, ancestor OK
    refuses(env, "best", "differs from its version at the protocol commit")


def test_g_all_guards_satisfied_returns_ok_and_marks_sentinel(env):
    commit, head, ck, lock_sha = env.ns["guards"]("best", OD)
    assert commit == env.pc and head == git(env.repo, "rev-parse", "HEAD") and ck.name == "ckpt_best.pt" and lock_sha == sha(env.repo / "LOCK_HASHES.txt")
    assert (env.repo / OD / ".scored_best").read_text().startswith("20")
    env.watch.assert_untouched(env.repo)
    refuses(env, "best", "already been scored")                                            # second attempt on the same checkpoint
    assert not (env.repo / OD / ".scored_final").exists()


def test_whole_script_refusal_never_reaches_imports_or_sentinel(tmp_path):
    repo, _, _ = make_repo(tmp_path); (repo / "runs/fold5/TRAINING_DONE").unlink()
    r = subprocess.run([sys.executable, "score_fold.py", "--checkpoint", "best", "--root", str(tmp_path / "nonexistent")], cwd=repo, capture_output=True, text=True)
    assert r.returncode != 0 and "REFUSED" in r.stderr and "Traceback" not in r.stderr, r.stderr
    assert not (repo / OD / ".scored_best").exists() and not list((repo / OD).glob("score_*.json"))


def test_static_all_guards_precede_first_test_image_open():
    tree = ast.parse(SCRIPT.read_text()); lines = SCRIPT.read_text().splitlines()
    guard_calls = [n.lineno for n in ast.walk(tree) if isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id == "guards"]
    load_calls = [n.lineno for n in ast.walk(tree) if isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id == "load"]
    load_def = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == "load")
    image_opens = [n.lineno for n in ast.walk(tree) if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and n.func.attr == "open" and getattr(n.func.value, "id", "") == "Image"]
    assert guard_calls and load_calls and image_opens
    assert all(load_def.lineno <= i <= load_def.end_lineno for i in image_opens), "Image.open used outside load()"
    assert max(guard_calls) < min(load_calls), f"guards at {guard_calls}, first load() call at {min(load_calls)}"
    heavy = [i + 1 for i, l in enumerate(lines) if re.match(r"(import|from) (numpy|torch|scipy|PIL|skimage)", l)]
    assert min(heavy) > max(guard_calls), "heavy imports precede the guards"


def sig(x):
    if isinstance(x, dict): return {k: sig(v) for k, v in x.items()}
    if isinstance(x, list): return [sig(x[0])] if x else []
    return type(x).__name__


@pytest.mark.skipif(not ENV_PY.exists(), reason="pix2pix_env python not available")
def test_synthetic_end_to_end_schema_and_math(tmp_path):
    repo, pc, data = make_repo(tmp_path, e2e=True)
    run = lambda: subprocess.run([str(ENV_PY), "-W", "ignore", "score_fold.py", "--checkpoint", "best", "--root", str(data)], cwd=repo, capture_output=True, text=True)
    r = run(); assert r.returncode == 0, r.stdout + r.stderr
    assert "PRIMARY (best)" in r.stdout
    res = json.load(open(repo / OD / "score_best.json"))
    # paired math recomputed independently from the stored per-slice values
    ps = res["per_slice"]; d = [a - b for a, b in zip(ps["pix2pix"]["L1"], ps["gray_level_LUT"]["L1"])]; ep = res["primary_endpoint"]["result"]
    assert res["n_test"] == 20 and res["n_test_flagged"] == 5 and ep["n_slices"] == 20 and ep["n_blocks"] == 4
    assert abs(ep["mean_diff"] - sum(d) / 20) < 1e-12 and ep["ci95_block_bootstrap"][0] <= ep["mean_diff"] <= ep["ci95_block_bootstrap"][1]
    ex = res["paired_excluding_block_EX9_19_48"]["L1|gray_level_LUT"]; assert ex["n_slices"] == 15 and ex["n_blocks"] == 3
    assert res["per_slice_ids"][0] == "EX9-19/46/slice_00" and len(res["per_slice_ids"]) == 20
    assert res["checkpoint_sha256"] == sha(repo / OD / "ckpt_best.pt") and res["protocol_commit"] == pc
    # a second run on the same checkpoint is refused
    r2 = run(); assert r2.returncode != 0 and "already been scored" in r2.stderr
    # schema vs folds 1-4
    f4p = REAL / "outputs/nextbrain_fold4_he/results.json"
    if not f4p.exists(): pytest.skip("folds 1-4 results.json not present")
    f4 = json.load(open(f4p))
    assert sig(res["descriptive_whole"]["pix2pix"]) == sig(f4["primary_excl_flagged"]), "per-method summary schema differs from folds 1-4"
    assert sig(res["per_slice_ids"]) == sig(f4["per_slice_ids"])
    assert sig(res["per_slice"]["pix2pix"]) == sig(f4["per_slice"]), "per-slice arrays: same metric keys/types, one nesting level deeper in fold 5"
    # top-level drift versus folds 1-4, characterised so any change is noticed
    assert set(f4) - set(res) == {"target", "best_epoch", "primary_excl_flagged", "secondary_incl_flagged"}
    assert set(res) - set(f4) == {"checkpoint_file", "checkpoint_epoch", "protocol_commit", "head_commit", "lock_hashes_sha256", "scored_utc", "primary_endpoint", "secondary_paired",
                                  "descriptive_whole", "descriptive_excluding_block_EX9_19_48", "paired_excluding_block_EX9_19_48"}
    assert res["checkpoint"] == "best" and f4["checkpoint"] == "ckpt_best.pt"
