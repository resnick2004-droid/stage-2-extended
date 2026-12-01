"""Q-236: extended/records_trace.py -- the observer of which tests read a record (the T0 tier's records set).

Each check runs in a child process on a synthetic tree holding a copy of the module (an audit hook cannot be removed
from the process that adds it, so this process never starts one): every kind of read the module claims to see is made
there, and the trace must name it, with its owner and the module that made it; reads outside the tree, of non-records
and by inert git commands must not appear; a positive control for each kind (a planted read the trace must catch).
"""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import textwrap
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
LIMIT = 300


@pytest.fixture()
def tree(tmp_path) -> Path:
    t = tmp_path / "tree"
    (t / "extended" / "records_trace_site").mkdir(parents=True)
    shutil.copyfile(ROOT / "extended" / "records_trace.py", t / "extended" / "records_trace.py")
    shutil.copyfile(ROOT / "extended" / "records_trace_site" / "sitecustomize.py",
                    t / "extended" / "records_trace_site" / "sitecustomize.py")
    (t / "extended" / "__init__.py").write_text("", encoding="utf-8")
    for rel in ("DECISIONS.md", "STATUS.md", "docs/plans/p.md", "docs/data.json", "prereg/F-01_x.md", "notes.md",
                "extended/data.csv"):
        (t / rel).parent.mkdir(parents=True, exist_ok=True)
        (t / rel).write_text("x\n", encoding="utf-8")
    subprocess.run(["git", "init", "-q", str(t)], check=True, capture_output=True, timeout=LIMIT)
    return t


def run_traced(tree: Path, body: str, tmp_path: Path) -> list[dict]:
    """Run `body` in a child that started the trace (owner "t::one"), with the tree as its working directory."""
    folder = tmp_path / "trace"
    script = tree / "extended" / "reader_mod.py"
    script.write_text(textwrap.dedent(body), encoding="utf-8")
    driver = textwrap.dedent(f'''\
        import sys
        sys.path.insert(0, {str(tree)!r})
        from extended import records_trace as T
        t = T.start()
        T._ACTIVE = True
        T._set_owner("t::one")
        from extended import reader_mod
        reader_mod.go()
        ''')
    env = {k: v for k, v in os.environ.items() if not k.startswith(("S2X_", "GIT_"))}
    env.pop("PYTHONPATH", None)
    env["S2X_RECORDS_TRACE"] = str(folder)
    p = subprocess.run([sys.executable, "-c", driver], cwd=tree, capture_output=True, text=True, timeout=LIMIT, env=env)
    assert p.returncode == 0, p.stdout + p.stderr
    out = []
    for f in sorted(folder.glob("trace-*.jsonl")):
        out += [json.loads(ln) for ln in f.read_text(encoding="utf-8").splitlines()]
    return out


def kinds(hits: list[dict], owner: str = "t::one") -> set[tuple[str, str]]:
    return {(h["kind"], h["what"].replace("\\", "/")) for h in hits if h["owner"] == owner}


def test_opens_listings_and_existence_checks_of_records_are_seen_and_nothing_else(tree, tmp_path):
    hits = run_traced(tree, '''\
        import glob, os
        from pathlib import Path
        def go():
            Path("DECISIONS.md").read_text()
            open("prereg/F-01_x.md").read()
            os.listdir("docs")
            list(Path("prereg").iterdir())
            os.path.isfile("STATUS.md")
            Path("docs/plans/p.md").exists()
            glob.glob("docs/**/*.md", recursive=True)
            Path("notes.md").read_text()                 # not a record
            Path("docs/data.json").read_text()           # data under docs/: not a record
            Path("extended/data.csv").read_text()
            os.listdir("extended")
        ''', tmp_path)
    k = kinds(hits)
    assert ("open", "DECISIONS.md") in k and ("open", "prereg/F-01_x.md") in k
    assert ("list", "docs") in k and ("list", "prereg") in k
    assert ("stat", "STATUS.md") in k and ("stat", "docs/plans/p.md") in k
    assert any(kind == "list" and w.startswith("docs") for kind, w in k if kind == "list")
    seen = {w for _, w in k}
    assert not seen & {"notes.md", "docs/data.json", "extended/data.csv", "extended"}, k
    assert all(h["where"] == "extended/reader_mod.py" for h in hits if h["owner"] == "t::one"), hits


def test_git_in_the_tree_is_a_read_unless_inert_and_git_elsewhere_is_not(tree, tmp_path):
    other = tmp_path / "other"
    other.mkdir()
    subprocess.run(["git", "init", "-q", str(other)], check=True, capture_output=True, timeout=LIMIT)
    hits = run_traced(tree, f'''\
        import subprocess
        def go():
            subprocess.run(["git", "status", "--short"], capture_output=True)
            subprocess.run(["git", "rev-parse", "--show-toplevel"], capture_output=True)
            subprocess.run(["git", "--version"], capture_output=True)
            subprocess.run(["git", "log", "-1"], cwd={str(other)!r}, capture_output=True)
            elsewhere = ["git", "-C", {str(other)!r}, "grep", "x"]    # an empty temporary repository
            subprocess.run(elsewhere, capture_output=True, timeout=60)
        ''', tmp_path)
    gits = [w for kind, w in kinds(hits) if kind == "git"]
    assert len(gits) == 1 and gits[0].startswith("git status"), gits


def test_a_python_child_carries_the_trace_and_an_isolated_one_is_counted_as_a_read(tree, tmp_path):
    hits = run_traced(tree, '''\
        import subprocess, sys
        def go():
            subprocess.run([sys.executable, "-c", "open('DECISIONS.md').read()"], check=True)
            subprocess.run([sys.executable, "-I", "-c", "print(1)"], check=True, capture_output=True)
            subprocess.run([sys.executable, "-c", "print(1)"], check=True, capture_output=True,
                           env={"SYSTEMROOT": __import__("os").environ.get("SYSTEMROOT", "")})
        ''', tmp_path)
    k = kinds(hits)
    child = [h for h in hits if h["kind"] == "open" and h["what"] == "DECISIONS.md"]
    parent = {h["pid"] for h in hits if h["kind"] == "child-untraced"}
    assert child and child[0]["owner"] == "t::one" and child[0]["pid"] not in parent, hits   # read in the child
    untraced = [w for kind, w in k if kind == "child-untraced"]
    assert len(untraced) == 2, k                                   # -I, and an environment without the trace


def test_a_shell_child_in_the_tree_is_counted_as_a_read(tree, tmp_path):
    hits = run_traced(tree, '''\
        import subprocess
        def go():
            subprocess.run(["cmd", "/c", "type", "DECISIONS.md"] if __import__("os").name == "nt"
                           else ["sh", "-c", "cat DECISIONS.md"], capture_output=True)
        ''', tmp_path)
    assert any(kind == "child-shell" for kind, _ in kinds(hits)), hits


def test_without_the_variable_nothing_is_started(tmp_path):
    env = {k: v for k, v in os.environ.items() if not k.startswith("S2X_")}
    code = "import sys; sys.path.insert(0, %r); from extended import records_trace as T; print(T.start())" % str(ROOT)
    p = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, timeout=LIMIT, env=env)
    assert p.returncode == 0 and p.stdout.strip() == "None", p.stdout + p.stderr


def test_the_conftest_loads_the_plugin_only_under_the_variable():
    text = (ROOT / "conftest.py").read_text(encoding="utf-8")
    assert 'if os.environ.get("S2X_RECORDS_TRACE"):\n    pytest_plugins = ("extended.records_trace",)' in text


def test_the_windows_command_line_is_split_into_words():
    sys.path.insert(0, str(ROOT))
    from extended import records_trace as T
    assert T._split('git "-C" "C:\\a b" status') == ["git", "-C", "C:\\a b", "status"]
    assert T._split("python -I -c print(1)") == ["python", "-I", "-c", "print(1)"]
