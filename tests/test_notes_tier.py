"""The quick notes check (scripts/notes_tier.py): it runs every test that could read a changed note, and falls back to the
whole records tier whenever its list is missing, was measured on other code, or the commit is not only notes."""
from __future__ import annotations

import importlib.util
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

pytestmark = pytest.mark.records
ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("notes_tier", ROOT / "scripts" / "notes_tier.py")
N = importlib.util.module_from_spec(spec)
spec.loader.exec_module(N)


def trace(tmp: Path, *lines: str) -> dict:
    (tmp / "t.1").write_text("\n".join(lines) + "\n", encoding="utf-8")
    return N.read_trace(tmp)


def ran(node: str, out: str = "passed") -> str:
    return "\n".join(f"{node}\ttime\t{ph} 0.5 {out if ph == 'call' else 'passed'} {node}" for ph in ("setup", "call", "teardown"))


def test_what_a_test_read_decides_when_it_runs(tmp_path):
    t = trace(tmp_path, ran("t.py::a"), "t.py::a\topen\tdecisions.md r", ran("t.py::b"), "t.py::b\topen\tdocs\\plans\\x.md r",
              ran("t.py::c"), f"t.py::c\tlist\t{ROOT}", ran("t.py::d"), ran("u.py::e"), "MODULE u.py\topen\tprogress.md r")
    pick = lambda *c: set(N.select(t, list(c)))  # noqa: E731
    assert pick(("M", "DECISIONS.md")) == {"t.py::a"}
    assert pick(("M", "docs/plans/x.md")) == {"t.py::b"}
    assert pick(("M", "PROGRESS.md")) == {"u.py::e"}                       # read while the file was loaded: all its tests
    assert pick(("A", "docs/new.md")) == {"t.py::c"}                       # a new file changes what a listing shows
    assert pick(("M", "DECISIONS.md"), ("M", "PROGRESS.md")) == {"t.py::a", "u.py::e"}


@pytest.mark.parametrize("line", ["git\tstatus", "git\tstatus --porcelain -v", "git\tls-files -s -z", "git\tls-files --stage", "git\tshow master:docs/a.md",
                                  "git\tcat-file --batch", "git\tshow HEAD:docs/", "git\tshow HEAD", "git\tshow HEAD:DECISIONS.md", "git\tgrep -l x", "git\tlog -1",
                                  "git\tcat-file blob HEAD:docs/a.md", "child\tbash -c 'cat DECISIONS.md'", "pystart\tscripts/x.py",
                                  "list\tcopytree C:/x"])
def test_a_reading_that_cannot_be_seen_always_runs(tmp_path, line):
    t = trace(tmp_path, ran("t.py::a"), f"t.py::a\t{line}", ran("t.py::b"))
    assert N.select(t, [("M", "STATUS.md")]) == ["t.py::a"]


@pytest.mark.parametrize("line", ["git\tshow 5e6da6e8c99e6cf2284af19781c2116549cb28e4:extended/wave42.py", "git\tcat-file -e f454d8d^{commit}",
                                  "git\tcheck-ignore -q results/a.csv", "child\tcmd /c mklink /J a b",
                                  "git\tshow HEAD:config/w42_r2_pin.json"])
def test_a_fixed_reading_does_not(tmp_path, line):
    assert N.select(trace(tmp_path, ran("t.py::a"), f"t.py::a\t{line}"), [("M", "STATUS.md")]) == []


@pytest.mark.parametrize("line", ["status --porcelain", "status --porcelain -z --untracked-files=all",
                                  "ls-files -z --cached --others --exclude-standard", "ls-files -co --exclude-standard"])
def test_names_alone_matter_only_when_a_file_is_added(tmp_path, line):
    t = trace(tmp_path, ran("t.py::a"), f"t.py::a\tgit\t{line}")
    assert N.select(t, [("M", "STATUS.md")]) == [] and N.select(t, [("A", "docs/new.md")]) == ["t.py::a"]


def test_another_branchs_code_matters_only_when_a_branch_has_moved(tmp_path):
    t = trace(tmp_path, ran("t.py::a"), "t.py::a\tgit\tshow refs/heads/wt/wt-x:scripts/a.py")
    assert N.select(t, [("M", "STATUS.md")], moved=False) == [] and N.select(t, [("M", "STATUS.md")], moved=True) == ["t.py::a"]


def test_the_branch_hash_ignores_the_branch_being_committed_to_and_sees_any_other(world):
    r, g, _ = world
    a = N.refs_digest()
    (r / "DECISIONS.md").write_text("b\n", encoding="utf-8"); g("add", "-A"); g("commit", "-qm", "two")
    assert N.refs_digest() == a
    g("branch", "other")
    b = N.refs_digest()
    g("branch", "-f", "other", "HEAD~1")
    assert len({a, b, N.refs_digest()}) == 3
    g("checkout", "-q", "--detach")
    assert N.refs_digest() != a                                            # no branch of its own: every branch counts


def test_a_watched_child_is_seen_and_a_failed_or_skipped_test_always_runs(tmp_path):
    t = trace(tmp_path, ran("t.py::a"), "t.py::a\tpystart\tx.py", "t.py::a\tpyloaded\tx.py", ran("t.py::b", "failed"), ran("t.py::c", "skipped"))
    assert N.select(t, [("M", "STATUS.md")]) == ["t.py::b", "t.py::c"]


@pytest.fixture
def world(tmp_path, monkeypatch):
    r = tmp_path / "r"
    (r / "docs").mkdir(parents=True)
    for f, s in (("code.py", "x = 1\n"), ("DECISIONS.md", "a\n"), ("docs/a.md", "a\n")):
        (r / f).write_text(s, encoding="utf-8", newline="\n")
    shutil.copytree(ROOT / "scripts" / "notes_trace", r / "scripts" / "notes_trace", ignore=shutil.ignore_patterns("__pycache__"))
    (r / ".gitignore").write_text("__pycache__/\n", encoding="utf-8")
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    g = lambda *a: subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@t", "-c", "core.autocrlf=false", *a], cwd=r, env=env,  # noqa: E731
                                  check=True, capture_output=True)
    g("init", "-q"); g("add", "-A"); g("commit", "-qm", "one")
    monkeypatch.setattr(N, "ROOT", r)
    monkeypatch.setattr(N, "HERE", r / "scripts")
    for k in ("GIT_DIR", "GIT_INDEX_FILE", "GIT_WORK_TREE"):
        monkeypatch.delenv(k, raising=False)
    whole = []
    monkeypatch.setattr(N, "whole_tier", lambda o: whole.append(1) or 0)
    return r, g, whole


def listed(digest: str, tests: dict, notes: dict | None = None) -> None:
    """A list as `--measure` leaves it; `notes`: the notes' texts then (now, when left out)."""
    N.store().mkdir(exist_ok=True)
    (N.store() / f"{digest}.json").write_text(json.dumps({"refs": N.refs_digest(), "notes": N.notes_of(N.tree()) if notes is None else notes,
                                                          "tests": tests}), encoding="utf-8")


def test_a_note_added_after_the_measurement_and_edited_later_is_still_checked(world, tmp_path):
    """The review's B1: the first commit's new reading joins the list, so the second commit finds it."""
    r, g, whole = world
    (r / "test_x.py").write_text("""from pathlib import Path
R = Path(__file__).parent
def test_scan(): assert not any("BAD" in p.read_text(encoding="utf-8") for p in (R / "docs").glob("*.md"))
def test_decisions(): assert (R / "DECISIONS.md").read_text(encoding="utf-8")
""", encoding="utf-8", newline="\n")
    g("add", "-A"); g("commit", "-qm", "two")
    none = {"always": "", "refs": False, "s": 0}
    listed(N.code_digest(), {"test_x.py::test_scan": {"files": ["docs/a.md"], "lists": True, **none},
                             "test_x.py::test_decisions": {"files": ["decisions.md"], "lists": False, **none}})
    run = lambda: N.main(["--run", "--work", str(tmp_path / "w")])  # noqa: E731
    kept = lambda: json.loads((N.store() / f"{N.code_digest()}.json").read_text(encoding="utf-8"))  # noqa: E731
    (r / "docs" / "new.md").write_text("fine\n", encoding="utf-8", newline="\n"); g("add", "-A")
    assert run() == 0 and kept()["tests"]["test_x.py::test_scan"]["files"] == ["docs/a.md", "docs/new.md"]
    assert kept()["tests"]["test_x.py::test_decisions"]["s"] == 0          # not run: its old reading stands
    g("commit", "-qm", "three")
    before = kept()
    (r / "docs" / "new.md").write_text("BAD\n", encoding="utf-8", newline="\n"); g("add", "-A")
    assert run() == 1 and kept() == before and whole == []                 # a failure refreshes nothing
    (r / "docs" / "new.md").write_text("good\n", encoding="utf-8", newline="\n"); g("add", "-A")
    assert run() == 0


def test_a_test_that_a_note_creates_runs_and_one_it_removes_is_dropped(world, tmp_path, monkeypatch):
    """The review's B3: one test for each row of DECISIONS.md, as tests/test_decl_lint.py has."""
    r, g, whole = world
    monkeypatch.setattr(N, "MEASURED", "not slow")
    (r / "test_x.py").write_text("""import pytest
from pathlib import Path
@pytest.mark.parametrize("row", (Path(__file__).parent / "DECISIONS.md").read_text(encoding="utf-8").split())
def test_row(row): assert row != "BAD"
""", encoding="utf-8", newline="\n")
    (r / "test_y.py").write_text("def test_other(): pass\n", encoding="utf-8", newline="\n")
    g("add", "-A"); g("commit", "-qm", "two")
    t = {"files": ["decisions.md"], "lists": False, "refs": False, "always": "", "load": True, "s": 0}
    listed(N.code_digest(), {"test_x.py::test_row[a]": t, "test_y.py::test_other": {**t, "files": [], "load": False}})
    names = lambda: set(json.loads((N.store() / f"{N.code_digest()}.json").read_text(encoding="utf-8"))["tests"])  # noqa: E731
    def commit(text):
        (r / "DECISIONS.md").write_text(text, encoding="utf-8", newline="\n"); g("add", "-A")
        return N.main(["--run", "--work", str(tmp_path / "w")])
    assert commit("a\nBAD\n") == 1 and names() == {"test_x.py::test_row[a]", "test_y.py::test_other"}
    assert commit("a\nb\n") == 0 and names() == {"test_x.py::test_row[a]", "test_x.py::test_row[b]", "test_y.py::test_other"}
    assert commit("b\n") == 0 and names() == {"test_x.py::test_row[b]", "test_y.py::test_other"} and whole == []


def test_a_note_that_changed_while_the_tests_ran_counts_as_new(world):
    r, g, _ = world
    before = N.notes_of(N.tree())
    (r / "DECISIONS.md").write_text("b\n", encoding="utf-8", newline="\n")
    assert N.settled(before) == {"docs/a.md": before["docs/a.md"]}


def test_a_file_that_reads_a_note_while_it_is_loaded_is_known(tmp_path):
    t = trace(tmp_path, ran("t.py::a"), "t.py::a\topen\tdecisions.md r", ran("u.py::e"), "MODULE u.py\topen\tdecisions.md r", ran("v.py::e"),
              "MODULE v.py\topen\tcode.py r")
    assert [t[k]["load"] for k in ("t.py::a", "u.py::e", "v.py::e")] == [False, True, False]


def test_a_note_changed_by_an_earlier_commit_counts_as_changed_until_it_is_checked(world, tmp_path):
    r, g, whole = world
    (r / "test_x.py").write_text("def test_a(): assert False\ndef test_b(): pass\n", encoding="utf-8", newline="\n")
    g("add", "-A"); g("commit", "-qm", "two")
    (r / "DECISIONS.md").write_text("b\n", encoding="utf-8", newline="\n"); g("add", "-A")
    none = {"always": "", "lists": False, "refs": False, "s": 0}
    listed(N.code_digest(), {"test_x.py::test_a": {"files": ["docs/a.md"], **none}, "test_x.py::test_b": {"files": ["decisions.md"], **none}},
           {**N.notes_of(N.tree()), "docs/a.md": "0" * 40})
    assert N.main(["--run", "--work", str(tmp_path / "w")]) == 1 and whole == []


@pytest.mark.parametrize("rc,ids,ok", [(0, {"t.py::a"}, True), (1, {"t.py::a"}, True), (3, {"t.py::a"}, False), (0, {"t.py::a", "t.py::b"}, False)])
def test_a_measurement_that_stopped_early_is_never_saved(world, monkeypatch, rc, ids, ok):
    """The review's B2."""
    from types import SimpleNamespace as NS
    real = subprocess.run
    def fake(a, **k):
        if "pytest" not in a:
            return real(a, **k)
        Path(k["env"]["S2X_NOTES_TRACE"] + ".1").write_text(ran("t.py::a") + "\n", encoding="utf-8")
        return NS(returncode=rc)
    monkeypatch.setattr(N, "collected", lambda: ids)
    monkeypatch.setattr(N.subprocess, "run", fake)
    if ok:
        assert N.main(["--measure"]) == 0 and len(list(N.store().glob("*.json"))) == 1
    else:
        with pytest.raises(SystemExit, match="not whole"):
            N.main(["--measure"])
        assert not list(N.store().glob("*.json"))


def test_a_test_that_did_not_finish_always_runs(tmp_path):
    t = trace(tmp_path, "t.py::a\ttime\tsetup 0.1 passed t.py::a", ran("t.py::b"))
    assert t["t.py::a"]["always"] and not t["t.py::b"]["always"]


def test_the_code_hash_ignores_notes_and_sees_every_other_change(world):
    r, g, _ = world
    a = N.code_digest()
    (r / "DECISIONS.md").write_text("b\n", encoding="utf-8")
    (r / "docs" / "new.md").write_text("b\n", encoding="utf-8")
    assert N.code_digest() == a
    (r / "code.py").write_text("x = 2\n", encoding="utf-8")
    b = N.code_digest()
    (r / "extra.txt").write_text("b\n", encoding="utf-8")
    assert len({a, b, N.code_digest()}) == 3


def test_the_whole_tier_runs_without_a_list_for_this_code_or_for_a_commit_that_is_not_only_notes(world):
    r, g, whole = world
    test = {"r.py::a": {"files": ["decisions.md"], "lists": False, "refs": False, "always": "", "s": 0}}
    (r / "DECISIONS.md").write_text("b\n", encoding="utf-8"); g("add", "-A")
    assert N.main(["--run"]) == 0 and whole == [1]                         # no list
    listed(N.code_digest(), {}); assert N.main(["--run"]) == 0 and whole == [1, 1]          # a list that selects nothing
    (r / "code.py").write_text("x = 2\n", encoding="utf-8"); g("add", "-A")
    listed(N.code_digest(), test); assert N.main(["--run"]) == 0 and whole == [1, 1, 1]     # code beside the note
    assert N.main(["--run", "-m", "another selection"]) == 0 and len(whole) == 4


@pytest.mark.parametrize("body,want", [("assert True", 0), ("assert False", 1)])
def test_the_selected_tests_decide(world, tmp_path, body, want):
    r, g, whole = world
    (r / "test_x.py").write_text(f"def test_a():\n    {body}\n\n\ndef test_b():\n    assert False\n", encoding="utf-8")
    g("add", "-A"); g("commit", "-qm", "two")
    (r / "DECISIONS.md").write_text("b\n", encoding="utf-8"); g("add", "-A")
    listed(N.code_digest(), {"test_x.py::test_a": {"files": ["decisions.md"], "lists": False, "refs": False, "always": "", "s": 0},
                             "test_x.py::test_b": {"files": ["status.md"], "lists": False, "refs": False, "always": "", "s": 0}})
    assert N.main(["--run", "--work", str(tmp_path / "w")]) == want and whole == []


def test_the_watcher_sees_a_read_in_the_test_in_its_python_child_and_not_elsewhere(tmp_path):
    """The watcher itself, on three tiny tests of this tree."""
    t = tmp_path / "test_tiny.py"
    t.write_text(f"""import subprocess, sys
from pathlib import Path
R = Path({str(ROOT)!r})
def test_reads(): (R / "STATUS.md").read_text(encoding="utf-8")
def test_child_reads(): subprocess.run([sys.executable, "-c", "open('PROGRESS.md', encoding='utf-8').read()"], cwd=R, check=True)
def test_nothing(): assert 1
""", encoding="utf-8")
    env = dict(os.environ, S2X_NOTES_TRACE=str(tmp_path / "t"), PYTHONPATH=str(ROOT / "scripts" / "notes_trace"), PYTHONDONTWRITEBYTECODE="1")
    env.pop("PYTEST_XDIST_WORKER", None)
    p = subprocess.run([sys.executable, "-m", "pytest", "-q", "-o", "addopts=", "-p", "plugin", "-p", "no:cacheprovider", "--rootdir", str(tmp_path),
                        str(t)], cwd=ROOT, env=env, capture_output=True, text=True)
    assert p.returncode == 0, p.stdout + p.stderr
    got = {k.split("::")[1]: v for k, v in N.read_trace(tmp_path).items()}
    assert got["test_reads"]["files"] == ["status.md"] and got["test_child_reads"]["files"] == ["progress.md"]
    assert not any(got[k]["always"] for k in got) and got["test_nothing"]["files"] == []
