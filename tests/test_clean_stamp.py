"""Q-239 (E-329 (4)): the stricter clean-run check accepts only the checkout `scripts/run_clean.py` made.

`extended.clean_stamp.problem` (not yet behind `extended.results.clean_run_problem`, which W42-R1's and W42-R2's pins
froze) on throwaway repositories: the refusing
cases -- a hand-made clone under the runs folder given the marker (and run_clean's stamp copied into it), a linked
worktree made by hand with no stamp, a stamp naming another commit, another run, another checkout or another run id,
a dirty tree (a tracked file changed, a stray file outside `results/`, an append-only file deleted) -- and the accepted
ones (the stamped checkout clean, or holding only its own `results/` outputs and appended ledger lines). The real
run_clean checkout is the positive control in `tests/test_run_clean.py` (the check read inside the command, and the
same checkout's code changed refused). Light: git and the standard library only.
"""
from __future__ import annotations

import importlib.util
import json
import shutil
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
TESTS = ROOT / "tests"
for _p in (str(ROOT), str(TESTS)):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import clean_checkout as CC  # noqa: E402
from extended import clean_stamp as CS  # noqa: E402

FILES = {"code.py": b"x = 1\n", "results/read_ledger.jsonl": b'{"a": 1}\n', "results/old.csv": b"a\n1\n"}


@pytest.fixture()
def runs(tmp_path) -> Path:
    return tmp_path / "stage2-extended-runs"


def test_the_stamped_checkout_is_a_clean_run(runs):
    wt = CC.make(runs, "ok", FILES)
    assert CS.problem(wt, runs, CC.env_for("ok")) is None
    rec = CS.read_stamp(wt)
    assert rec["name"] == "ok" and rec["commit"] == CC.git(wt, "rev-parse", "HEAD") and rec["run_id"] == "ok@test"
    assert Path(rec["git_dir"]).parent.name == "worktrees", "the stamp lives in the worktree's private git directory"
    assert CC.git(wt, "status", "--porcelain", "--untracked-files=all") == "", "the stamp never dirties the tree"


def test_the_marker_alone_or_naming_another_tree_is_refused(runs):
    wt = CC.make(runs, "ok", FILES)
    assert "not set" in CS.problem(wt, runs, {})
    assert "not the clean checkout" in CS.problem(wt, runs, CC.env_for("other"))
    assert "not the clean checkout" in CS.problem(wt, runs / "elsewhere", CC.env_for("ok"))


def test_a_hand_made_clone_under_the_runs_folder_with_a_copied_marker_is_refused(runs):
    real = CC.make(runs, "real", FILES)
    base = runs.parent / "real.base"
    clone = runs / "clone"
    CC.git(runs, "clone", "-q", str(base), str(clone))
    # the marker and run id copied, and run_clean's stamp copied too (as from the real run, renamed for the clone)
    rec = dict(CS.read_stamp(real), name="clone", checkout=str(clone.resolve()),
               git_dir=str((clone / ".git").resolve()), commit=CC.git(clone, "rev-parse", "HEAD"), run_id="clone@test")
    (clone / ".git" / CS.STAMP_NAME).write_text(json.dumps(rec), encoding="utf-8")
    why = CS.problem(clone, runs, CC.env_for("clone"))
    assert why is not None and "not a linked worktree" in why, why
    with pytest.raises(SystemExit, match="not a linked worktree"):
        CS.write_stamp(clone, name="clone", run_id="clone@test")         # run_clean itself never stamps a clone
    # a bare copy of the real checkout's files (its .git file pointing at the real worktree's git directory) is not the
    # real checkout either: its path is not the stamp's
    copy = runs / "copy"
    shutil.copytree(real, copy)
    why = CS.problem(copy, runs, CC.env_for("copy"))
    assert why is not None, "a copied tree passed"


def test_a_worktree_made_by_hand_without_the_stamp_is_refused(runs):
    wt = CC.make(runs, "hand", FILES, stamp=False)
    why = CS.problem(wt, runs, CC.env_for("hand"))
    assert why is not None and "no run_clean stamp" in why, why


def test_a_stamp_naming_another_commit_is_refused(runs):
    wt = CC.make(runs, "moved", FILES)
    base = runs.parent / "moved.base"
    (base / "code.py").write_bytes(b"x = 2\n")
    CC.git(base, "commit", "-q", "--no-verify", "-am", "second")
    CC.git(wt, "checkout", "-q", "--detach", CC.git(base, "rev-parse", "HEAD"))        # HEAD moved after the stamp
    why = CS.problem(wt, runs, CC.env_for("moved"))
    assert why is not None and "names the commit" in why, why
    # and a stamp edited to name a commit the checkout is not at
    wt2 = CC.make(runs, "edited", FILES)
    p = CS.stamp_path(wt2)
    rec = json.loads(p.read_text(encoding="utf-8"))
    rec["commit"] = "0" * 40
    p.write_text(json.dumps(rec), encoding="utf-8")
    assert "names the commit" in CS.problem(wt2, runs, CC.env_for("edited"))


def test_another_runs_stamp_or_run_id_is_refused(runs):
    a = CC.make(runs, "a", FILES)
    b = CC.make(runs, "b", FILES, stamp=False)
    shutil.copyfile(CS.stamp_path(a), CS.stamp_path(b))                    # run a's stamp copied into run b's checkout
    why = CS.problem(b, runs, CC.env_for("b", run_id="a@test"))
    assert why is not None and "names the run 'a'" in why and "names the checkout" in why, why
    why = CS.problem(a, runs, CC.env_for("a", run_id="a@another-run"))   # the stamp is another run's of this checkout
    assert why is not None and "run id" in why, why
    assert "run id" in CS.problem(a, runs, {"S2X_CLEAN_RUN": "a"})        # no run id at all
    CS.stamp_path(a).write_text("not json", encoding="utf-8")
    assert "not readable" in CS.problem(a, runs, CC.env_for("a"))


@pytest.mark.parametrize("change, accepted", [
    ("results_output", True),            # the run's own result and manifest, untracked under results/
    ("ledger_appended", True),           # the read ledger appended (Q-97: the writer itself checks the appends)
    ("variants_created", True),          # the variant log created
    ("tracked_code_changed", False),     # the code that runs is not the committed code
    ("stray_file", False),               # an untracked file outside results/
    ("results_file_changed", False),     # a committed result rewritten
    ("ledger_deleted", False),           # an append-only file deleted
    ("tracked_code_deleted", False),
])
def test_the_tree_is_clean_but_for_the_runs_own_writes(runs, change, accepted):
    wt = CC.make(runs, change, FILES)
    if change == "results_output":
        (wt / "results" / "out.csv").write_text("a\n2\n", encoding="utf-8")
        (wt / "results" / "out.csv.manifest.json").write_text("{}", encoding="utf-8")
        (wt / "results" / "sub").mkdir()
        (wt / "results" / "sub" / "x.csv").write_text("a\n", encoding="utf-8")
    elif change == "ledger_appended":
        with (wt / "results" / "read_ledger.jsonl").open("ab") as f:
            f.write(b'{"b": 2}\n')
    elif change == "variants_created":
        (wt / "results" / "variants.jsonl").write_text('{"v": 1}\n', encoding="utf-8")
    elif change == "tracked_code_changed":
        (wt / "code.py").write_bytes(b"x = 99\n")
    elif change == "stray_file":
        (wt / "scratch.txt").write_text("measurement\n", encoding="utf-8")
    elif change == "results_file_changed":
        (wt / "results" / "old.csv").write_text("a\n9\n", encoding="utf-8")
    elif change == "ledger_deleted":
        (wt / "results" / "read_ledger.jsonl").unlink()
    elif change == "tracked_code_deleted":
        (wt / "code.py").unlink()
    why = CS.problem(wt, runs, CC.env_for(change))
    if accepted:
        assert why is None, why
    else:
        assert why is not None and "not clean" in why, why


def test_the_append_only_files_are_run_cleans():
    spec = importlib.util.spec_from_file_location("s2x_run_clean_for_stamp", ROOT / "scripts" / "run_clean.py")
    rc = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(rc)
    assert tuple(rc.APPEND_ONLY) == CS.APPEND_ONLY
    assert rc.CS is CS or rc.CS.__name__ == CS.__name__


def test_the_frozen_guard_still_reads_the_marker_and_path_only():
    """`extended/results.py` is frozen by W42-R1's and W42-R2's pins (`tests/test_w42_freeze_on_disk.py`), so its
    `clean_run_problem` is not edited by Q-245: this records what it still accepts -- the marker and the path only --
    so the day it is wired to `clean_stamp.problem` (the lead's decision, under a successor pin) this test is changed
    with it, on purpose."""
    src = (ROOT / "extended" / "results.py").read_text(encoding="utf-8")
    body = src.split("def clean_run_problem", 1)[1].split("\ndef ", 1)[0]
    assert "root != want" in body and "clean_stamp" not in src
