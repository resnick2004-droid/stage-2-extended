"""Q-293 part 2: the quarantine of frozen-study tests (`scripts/quarantine.py`, `tests/quarantine.txt`).

What it holds:

- **the list holds** (`refusals` on this tree is empty): every quarantined module exists, has one reason, carries no
  `records` marker, is no guard or preflight target, names no never-quarantined class or live item, imports no live
  code, and is imported or named by no file that is not quarantined;
- **each refusal can fail** (planted lists against this tree's own modules): a records-marked module, a reader, a
  guard, a live item's module, a module of live code (its subject, the package code it imports, holds code a live
  item uses: `live_code`), a module another test imports, a module whose reach lists a folder with no tie (a file tie waives only
  its own file's listing), a malformed line, a tie of a module not quarantined or of a file not in the tree;
- **the selection** (`select`, on a throwaway repository): a quarantined module is left out when the diff touches no
  file of its reach, and runs when the diff -- staged, unstaged or untracked -- touches its own file, a helper it
  imports, package code it imports (transitively) or names as a script, a file its code names (a declaration), a
  declared tie (a glob; a file tie on a code file of its reach), a script it runs by name and that script's imports,
  a glob its code names (for a file added later),
  conftest.py or pyproject.toml, the quarantine's own files, or anything under vendor/; a file touched but unchanged
  runs nothing; with no HEAD everything runs; **the daily full run**: given the verdict log, everything runs when no
  verdict of the last 24 hours left none out;
- **the runner** (`scripts/fasttier_xdist.py --ignore-file`): the file is read strictly, and every pytest command of a
  run carries the same `--ignore=<module>` arguments;
- **the hook** passes the selection (and its verdict log) to the fast tier and runs everything under
  `S2X_FASTTIER_FULL=1` or when the selection cannot decide (each rule shown to fail with a mutant); its verdict's pass
  line says how many modules were left out, or none; a records commit never runs the selection
  (tests/test_records_tier.py).
"""
from __future__ import annotations

import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
SCRIPTS = ROOT / "scripts"
sys.path.insert(0, str(SCRIPTS))
import fasttier_xdist as FX  # noqa: E402
import quarantine as Q  # noqa: E402
import records_scan as RS  # noqa: E402

sys.path.pop(0)


# ------------------------------------------------------------------------------------------------ the list

def test_the_quarantine_list_holds():
    assert Q.refusals(ROOT) == []


def test_the_list_names_modules_each_with_a_reason():
    q = Q.quarantined(ROOT)
    assert q, "the quarantine list is empty"
    for m, why in q.items():
        assert (ROOT / m).is_file() and len(why.split()) >= 4, (m, why)


def _planted(tmp: Path, monkeypatch, lines: list[str], ties: list[str] = ()) -> list[str]:
    qf, tf = tmp / "q.txt", tmp / "t.txt"
    qf.write_text("# planted\n" + "".join(f"{x}\n" for x in lines), encoding="utf-8")
    tf.write_text("".join(f"{x}\n" for x in ties), encoding="utf-8")
    monkeypatch.setattr(Q, "QUARANTINE", str(qf))
    monkeypatch.setattr(Q, "TIES", str(tf))
    return Q.refusals(ROOT)


@pytest.mark.parametrize("module,why", [
    ("tests/test_records_marker.py", "records marker"),
    ("tests/test_reader.py", "never-quarantined class (reader)"),
    ("tests/test_declarations_fixed.py", "guard of the draft tier"),
    ("tests/test_vendor_integrity.py", "never-quarantined class (vendor)"),
    ("tests/test_identity_tokens.py", "never-quarantined class (identity)"),
    ("tests/test_h4_build.py", "live item (h4)"),
    ("tests/test_supply_probe.py", "live item (supply)"),
    ("tests/test_calendar_releases.py", "live item (calendar)"),
    ("tests/test_git_hook_verdicts.py", "imported or named by a file that is not quarantined"),
    ("tests/test_nothing_here.py", "no such module"),
])
def test_each_refusal_can_fail(tmp_path, monkeypatch, module, why):
    if module != "tests/test_nothing_here.py" and not (ROOT / module).is_file():
        pytest.skip(f"{module} is not in this tree")
    probs = _planted(tmp_path, monkeypatch, [f"{module}\ta planted line for the check"])
    assert any(why in p for p in probs), probs


def test_a_module_of_live_code_is_refused(tmp_path, monkeypatch):
    """A module whose subject (the package code it imports itself) includes code a live item uses is refused, whatever
    its name: on this tree, one importing a live item's own file and one importing only shared code a live item
    reaches (the walker, the features, a bound)."""
    live = Q.live_code(ROOT)
    assert {"extended/walker.py", "extended/features.py", "extended/survey.py"} <= live
    entry, reached = None, None
    for p in RS.test_modules():
        if any(n in p.name for n in Q.NEVER_NAMES + Q.LIVE_NAMES) or RS.has_marker(p):
            continue
        rel = p.relative_to(ROOT).as_posix()
        sub = Q.subject(rel, ROOT)
        own = any(Q.fnmatch.fnmatchcase(r, g) for r in sub for g in Q.LIVE_CODE)
        if entry is None and own:
            entry = rel
        elif reached is None and not own and set(sub) & live:
            reached = rel
    if entry is None or reached is None:
        pytest.skip(f"this tree lacks an unmarked, neutrally named module of each kind ({entry}, {reached})")
    for found in (entry, reached):
        probs = _planted(tmp_path, monkeypatch, [f"{found}\ta planted line for the check"])
        assert any(x.startswith(f"{found}: it tests live code") for x in probs), (found, probs)


def test_f14s_trigger_screen_is_live_code():
    """F-14 (pinned, E-381..E-386; its trigger-screen build merged at master b115878) is live: its own code
    (`extended/ts_*.py`, `scripts/ts_screen.py`) is in LIVE_CODE by name, so no module testing it can be quarantined."""
    for rel in ("extended/ts_screen.py", "extended/ts_sources.py", "extended/ts_runner.py", "scripts/ts_screen.py"):
        assert any(Q.fnmatch.fnmatchcase(rel, g) for g in Q.LIVE_CODE), rel
    live = Q.live_code(ROOT)
    present = {r for r in ("extended/ts_screen.py", "scripts/ts_screen.py") if (ROOT / r).is_file()}
    assert present <= live, present - live


def test_a_script_run_by_name_is_in_the_reach_and_the_subject(toy):
    """A test that runs tests/x_synthetic.py in a child process reaches that script and what it imports (a change to
    either runs it); the script's imports are not the test's subject."""
    (toy / "tests" / "x_synthetic.py").write_text("from extended import other\n", encoding="utf-8", newline="\n")
    p = toy / "tests" / "test_frozen.py"
    p.write_text(p.read_text(encoding="utf-8") + "CHILD = 'x_synthetic.py'\n", encoding="utf-8", newline="\n")
    _git(toy, "add", "-A")
    _git(toy, "commit", "-q", "--no-verify", "-m", "a child script")
    Q._tracked.cache_clear()
    RS._parse.cache_clear()
    assert {"tests/x_synthetic.py", "extended/other.py"} <= set(Q.full_reach("tests/test_frozen.py", toy))
    assert "extended/other.py" not in Q.subject("tests/test_frozen.py", toy)        # run, not its subject
    (toy / "extended" / "other.py").write_text("Z = 3\n", encoding="utf-8", newline="\n")
    out, ran = Q.select(toy)
    assert out == [] and ran == {"tests/test_frozen.py": ["extended/other.py"]}, (out, ran)


@pytest.mark.parametrize("lines,ties,why", [
    (["tests/test_x.py"], [], "is not `<tests/test_x.py> TAB <reason>`"),
    (["tests/test_x.py\t"], [], "is not `<tests/test_x.py> TAB <reason>`"),
    (["notes/x.md\ta reason"], [], "is not `<tests/test_x.py> TAB <reason>`"),
    (["tests/test_walker_t13.py\ta reason", "tests/test_walker_t13.py\ttwice"], [], "listed twice"),
    ([], ["tests/test_walker_t13.py\tresults/*.csv"], "which is not quarantined"),
    ([], ["tests/test_walker_t13.py\t/abs/path"], "relative path or glob"),
])
def test_a_malformed_list_is_refused(tmp_path, monkeypatch, lines, ties, why):
    probs = _planted(tmp_path, monkeypatch, lines, ties)
    assert any(why in p for p in probs), probs


# ------------------------------------------------------------------------------------------------ the selection

def _git(r: Path, *args: str) -> str:
    p = subprocess.run(["git", *args], cwd=r, capture_output=True, text=True, timeout=120, env=Q._env(None))
    assert p.returncode == 0, p.stdout + p.stderr
    return p.stdout


TOY = {
    "conftest.py": "",
    "pyproject.toml": "[tool.pytest.ini_options]\n",
    "extended/__init__.py": "",
    "extended/frozen.py": "from extended import deep\nX = deep.Y\n",
    "extended/deep.py": "Y = 1\n",
    "extended/other.py": "Z = 1\n",
    "scripts/frozen_runner.py": "print('run')\n",
    "tests/frozen_helper.py": "H = 1\n",
    "tests/test_frozen.py": ("import frozen_helper\nfrom extended import frozen\nDECL = 'prereg/F-99_frozen.md'\n"
                             "RUNNER = 'scripts/frozen_runner.py'\n\ndef test_a():\n    assert frozen.X\n"),
    "tests/test_live.py": "def test_b():\n    pass\n",
    "tests/quarantine.txt": "tests/test_frozen.py\ta frozen toy study (F-99, pinned)\n",
    "tests/quarantine_ties.txt": "tests/test_frozen.py\tresults/f99_*.csv\n",
    "prereg/F-99_frozen.md": "# F-99\n",
    "prereg/F-98_other.md": "# F-98\n",
    "results/f99_a.csv": "a\n1\n",
    "results/other.csv": "a\n1\n",
    "vendor/v.txt": "v\n",
}


@pytest.fixture()
def toy(tmp_path, monkeypatch):
    r = tmp_path / "toy"
    for rel, text in TOY.items():
        p = r / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text, encoding="utf-8", newline="\n")
    _git(r, "init", "-q", "-b", "main")
    for k, v in (("user.name", "t"), ("user.email", "t@t"), ("core.autocrlf", "false"), ("commit.gpgsign", "false")):
        _git(r, "config", k, v)
    _git(r, "add", "-A")
    _git(r, "commit", "-q", "--no-verify", "-m", "init")
    monkeypatch.setattr(RS, "ROOT", r)
    monkeypatch.setattr(RS, "TESTS", r / "tests")
    RS._parse.cache_clear()
    Q._tracked.cache_clear()
    yield r
    RS._parse.cache_clear()
    Q._tracked.cache_clear()


def test_an_untouched_reach_leaves_the_module_out(toy):
    assert Q.select(toy) == (["tests/test_frozen.py"], {})
    (toy / "extended" / "other.py").write_text("Z = 2\n", encoding="utf-8")       # outside its reach
    (toy / "prereg" / "F-98_other.md").write_text("# F-98 changed\n", encoding="utf-8")
    (toy / "results" / "other.csv").write_text("a\n2\n", encoding="utf-8")
    (toy / "tests" / "test_live.py").write_text("def test_b():\n    assert 1\n", encoding="utf-8")
    (toy / "notes").mkdir()
    (toy / "notes" / "new.md").write_text("# new\n", encoding="utf-8")                  # untracked, outside
    out, ran = Q.select(toy)
    assert out == ["tests/test_frozen.py"] and ran == {}


@pytest.mark.parametrize("rel", ["tests/test_frozen.py", "tests/frozen_helper.py", "extended/frozen.py",
                                 "extended/deep.py", "scripts/frozen_runner.py", "prereg/F-99_frozen.md",
                                 "results/f99_a.csv", "conftest.py", "pyproject.toml", "tests/quarantine.txt",
                                 "tests/quarantine_ties.txt", "vendor/v.txt", "extended/__init__.py"])
@pytest.mark.parametrize("how", ["unstaged", "staged"])
def test_a_touched_reach_runs_the_module(toy, rel, how):
    p = toy / rel
    p.write_text(p.read_text(encoding="utf-8") + "\n# changed\n", encoding="utf-8")
    if how == "staged":
        _git(toy, "add", rel)
    out, ran = Q.select(toy)
    assert out == [] and ran == {"tests/test_frozen.py": [rel]}, (out, ran)


@pytest.mark.parametrize("rel", ["results/f99_new.csv", "vendor/new.txt", "extended/deep2.py"])
def test_an_untracked_file_in_its_reach_runs_the_module(toy, rel):
    if rel == "extended/deep2.py":
        (toy / "extended" / "deep.py").write_text("from extended import deep2\nY = 1\n", encoding="utf-8")
    (toy / rel).write_text("x = 1\n", encoding="utf-8")
    out, ran = Q.select(toy)
    assert out == [] and rel in ran["tests/test_frozen.py"], (out, ran)


def test_the_index_it_is_given_is_read(toy, tmp_path):
    alt = tmp_path / "alt-index"
    env = Q._env(str(alt))
    subprocess.run(["git", "read-tree", "HEAD"], cwd=toy, env=env, check=True, timeout=120)
    (toy / "extended" / "deep.py").write_text("Y = 2\n", encoding="utf-8")
    subprocess.run(["git", "add", "extended/deep.py"], cwd=toy, env=env, check=True, timeout=120)
    (toy / "extended" / "deep.py").write_text("Y = 1\n", encoding="utf-8", newline="\n")  # back to HEAD's bytes
    assert Q.select(toy)[0] == ["tests/test_frozen.py"]                            # the default index: untouched
    out, ran = Q.select(toy, str(alt))
    assert out == [] and "extended/deep.py" in ran["tests/test_frozen.py"]


def test_with_no_head_everything_runs(tmp_path, monkeypatch):
    r = tmp_path / "fresh"
    (r / "tests").mkdir(parents=True)
    (r / "tests" / "quarantine.txt").write_text("tests/test_frozen.py\ta frozen toy study\n", encoding="utf-8")
    (r / "tests" / "test_frozen.py").write_text("def test_a():\n    pass\n", encoding="utf-8")
    _git(r, "init", "-q", "-b", "main")
    monkeypatch.setattr(RS, "ROOT", r)
    monkeypatch.setattr(RS, "TESTS", r / "tests")
    out, ran = Q.select(r)
    assert out == [] and list(ran) == ["tests/test_frozen.py"]


def test_the_select_command_writes_the_modules_left_out(tmp_path):
    out = tmp_path / "left-out.txt"
    p = subprocess.run([sys.executable, str(SCRIPTS / "quarantine.py"), "--select", "--root", str(ROOT), "--out",
                        str(out)], capture_output=True, text=True, timeout=600, env=Q._env(None), cwd=ROOT)
    assert p.returncode == 0, p.stdout + p.stderr
    left = [ln for ln in out.read_text(encoding="utf-8").splitlines() if ln]
    assert set(left) <= set(Q.quarantined(ROOT))
    assert FX.read_ignore(out) == tuple(sorted(left))


@pytest.mark.parametrize("const,new", [("prereg/F-9*_frozen.md", "prereg/F-97_frozen.md"),
                                       ("F-9*_frozen.md", "prereg/F-96_frozen.md")],
                         ids=["glob-with-folder", "bare-glob"])
def test_a_glob_its_code_names_runs_it_for_a_file_added_later(toy, const, new):
    """A glob constant is kept as a pattern (a bare one widened to any folder), so a new file it would list runs the
    module -- not only the files tracked when the triggers were read."""
    p = toy / "tests" / "test_frozen.py"
    p.write_text(p.read_text(encoding="utf-8") + f"GLOB = {const!r}\n", encoding="utf-8")
    _git(toy, "commit", "-q", "--no-verify", "-am", "a glob")
    RS._parse.cache_clear()
    Q._tracked.cache_clear()
    assert Q.select(toy)[0] == ["tests/test_frozen.py"]
    (toy / new).write_text("# new\n", encoding="utf-8")                                  # untracked, matches
    out, ran = Q.select(toy)
    assert out == [] and ran == {"tests/test_frozen.py": [new]}, (out, ran)


def _verdicts(tmp: Path, *rows: tuple[str, str]) -> Path:
    f = tmp / "fasttier-verdicts.log"
    f.write_text("".join(f"{'a' * 40}\t{when}\t/r\t{summary}\n" for when, summary in rows), encoding="utf-8")
    return f


def test_the_last_full_run_is_the_newest_verdict_with_none_left_out(tmp_path):
    f = _verdicts(tmp_path, ("2026-12-01T00:00:00Z", "9 passed [quarantine: none left out]"),
                  ("2026-12-03T00:00:00Z", "9 passed [quarantine: none left out]"),
                  ("2026-12-04T00:00:00Z", "9 passed [quarantine: 3 left out]"),
                  ("2026-12-05T00:00:00Z", "tier=records base=x 9 passed [quarantine: none left out]"),
                  ("2026-12-06T00:00:00Z", "9 passed"), ("garbage", "9 passed [quarantine: none left out]"))
    assert Q.last_full_run(f) == Q.datetime(2026, 12, 3, tzinfo=Q.timezone.utc)
    assert Q.last_full_run(tmp_path / "none.log") is None and Q.last_full_run(None) is None


@pytest.mark.parametrize("rows,hours_later,left_out", [
    ([], 1, False),                                                                    # never a full run
    ([("2026-12-09T00:00:00Z", "9 passed [quarantine: none left out]")], 23, True),
    ([("2026-12-09T00:00:00Z", "9 passed [quarantine: none left out]")], 25, False),  # stale: the daily full run
    ([("2026-12-09T00:00:00Z", "9 passed [quarantine: 1 left out]")], 1, False),
], ids=["never", "fresh", "stale", "only-partial"])
def test_the_daily_full_run(toy, tmp_path, rows, hours_later, left_out):
    f = _verdicts(tmp_path, *rows)
    now = Q.datetime(2026, 12, 9, tzinfo=Q.timezone.utc) + Q.timedelta(hours=hours_later)
    out, ran = Q.select(toy, verdicts=f, now=now)
    assert (out == ["tests/test_frozen.py"]) == left_out, (out, ran)
    if not left_out:
        assert "the daily full run" in ran["tests/test_frozen.py"][0]
    assert Q.select(toy, now=now)[0] == ["tests/test_frozen.py"]                       # no log given: no rule


def test_a_reach_that_lists_a_folder_needs_a_tie(toy):
    deep = toy / "extended" / "deep.py"
    deep.write_text("from pathlib import Path\nY = sorted(Path('results').glob('*'))\n", encoding="utf-8")
    RS._parse.cache_clear()
    assert Q.listings("tests/test_frozen.py", toy) == ["extended/deep.py: .glob"]
    for src in ("import os\nY = os.listdir('.')\n", "import os\nY = list(os.walk('.'))\n",
                "Y = ['git', 'ls-files']\n", "from pathlib import Path\nY = list(Path('.').rglob('*.py'))\n",
                "from pathlib import Path\nY = list(Path('.').iterdir())\n", "import os\nY = list(os.scandir('.'))\n"):
        deep.write_text(src, encoding="utf-8")
        RS._parse.cache_clear()
        assert len(Q.listings("tests/test_frozen.py", toy)) == 1, src
    deep.write_text("import ast\nY = list(ast.walk(ast.parse('1')))\n", encoding="utf-8")
    RS._parse.cache_clear()
    assert Q.listings("tests/test_frozen.py", toy) == []                                  # ast.walk lists nothing


def test_a_file_tie_runs_every_module_whose_reach_holds_the_file(toy):
    """A tie keyed by a code file (what that file lists) joins the triggers of each quarantined module reaching it."""
    (toy / "tests" / "quarantine_ties.txt").write_text(
        "tests/test_frozen.py\tresults/f99_*.csv\nextended/deep.py\tdata/*.parquet\n", encoding="utf-8", newline="\n")
    _git(toy, "commit", "-q", "--no-verify", "-am", "a file tie")
    assert Q.select(toy)[0] == ["tests/test_frozen.py"]
    (toy / "data").mkdir()
    (toy / "data" / "x.parquet").write_text("x\n", encoding="utf-8")
    out, ran = Q.select(toy)
    assert out == [] and ran == {"tests/test_frozen.py": ["data/x.parquet"]}, (out, ran)


def test_a_file_tie_waives_only_its_own_files_listing(tmp_path, monkeypatch):
    """On this tree: a file tie on the one file that lists waives that listing; a tie on a missing file is refused."""
    found = None
    for p in RS.test_modules():
        rel = p.relative_to(ROOT).as_posix()
        if any(n in p.name for n in Q.NEVER_NAMES + Q.LIVE_NAMES) or RS.has_marker(p):
            continue
        files = {x.split(": ", 1)[0] for x in Q.listings(rel, ROOT)}
        if len(files) == 1:
            found = (rel, files.pop())
            break
    if found is None:
        pytest.skip("no unmarked module whose reach lists in exactly one file")
    rel, f = found
    line = [f"{rel}\ta planted line for the check"]
    assert not any("lists a folder" in x for x in _planted(tmp_path, monkeypatch, line, [f"{f}\tresults/*"]))
    probs = _planted(tmp_path, monkeypatch, line, ["extended/no_such_file.py\tresults/*"])
    assert any("lists a folder" in x for x in probs) and any("no file of this tree" in x for x in probs), probs


def test_the_listing_refusal_can_fail(tmp_path, monkeypatch):
    """On this tree: a module whose reach lists a folder is refused without a tie, and that refusal is gone with one."""
    found = None
    for p in RS.test_modules():
        rel = p.relative_to(ROOT).as_posix()
        if any(n in p.name for n in Q.NEVER_NAMES + Q.LIVE_NAMES) or RS.has_marker(p):
            continue
        if Q.listings(rel, ROOT):
            found = rel
            break
    if found is None:
        pytest.skip("no unmarked module whose reach lists a folder in this tree")
    line = [f"{found}\ta planted line for the check"]
    assert any("lists a folder or scans the tree" in x for x in _planted(tmp_path, monkeypatch, line)), found
    assert not any("lists a folder" in x for x in _planted(tmp_path, monkeypatch, line, [f"{found}\tresults/*"]))


# ------------------------------------------------------------------------------------------------ the runner

def test_the_runner_reads_the_ignore_file_strictly(tmp_path):
    f = tmp_path / "i.txt"
    f.write_text("tests/test_b.py\n\ntests/test_a.py\ntests/test_a.py\n", encoding="utf-8")
    assert FX.read_ignore(f) == ("tests/test_a.py", "tests/test_b.py")
    assert FX.read_ignore(None) == ()
    for bad in ("tests/sub/test_a.py", "-x", "tests/test_a.py --deselect y", "conftest.py"):
        f.write_text(bad + "\n", encoding="utf-8")
        with pytest.raises(ValueError):
            FX.read_ignore(f)


def test_every_command_of_a_run_carries_the_same_ignores(tmp_path):
    ign = ("tests/test_a.py", "tests/test_b.py")
    want = ["--ignore=tests/test_a.py", "--ignore=tests/test_b.py"]
    cmds = [FX.serial_command("not slow", "py", ign), FX.collect_command("not slow", tmp_path / "c.json", "py", ign),
            FX.parallel_command("not slow", 2, tmp_path / "p.json", "py", ign),
            FX.rerun_command("not slow", tmp_path / "r.txt", tmp_path / "r.json", "py", ign)]
    for c in cmds:
        assert [x for x in c if x.startswith("--ignore")] == want, c
    assert FX.serial_command("not slow", "py") == ["py", *FX.BASE, "-m", "not slow"]    # unchanged without one




# ------------------------------------------------------------------------------------------------ the hook

from hook_file import install_hook  # noqa: E402
from test_git_hook_verdicts import GIT, GIT_SH, LIMIT, clean_env  # noqa: E402

needs_sh = pytest.mark.skipif(GIT_SH is None, reason="git's own sh (git var GIT_SHELL_PATH) not found")
HOOKS = ("pre-commit", "commit-msg", "post-commit")

#: the stub lock logs every argument of the command it is given (the runner's, with or without --ignore-file)
LOGGING_LOCK = r'''import os, sys
with open(os.environ["STUB_LOG"], "a", encoding="utf-8") as f:
    f.write(" ".join(sys.argv[1:]) + "\n")
print("3 passed in 0.01s", flush=True)
tee = os.environ.get("S2X_FASTTIER_TEE")
if tee:
    with open(tee, "a", encoding="utf-8") as f:
        f.write("3 passed in 0.01s\n")
sys.exit(0)
'''

#: the stub selection logs its arguments and writes one module to leave out (or exits STUB_RC_Q)
STUB_SELECT = r'''import os, sys
args = sys.argv[1:]
with open(os.environ["STUB_Q_LOG"], "a", encoding="utf-8") as f:
    f.write(" ".join(args) + "\n")
rc = int(os.environ.get("STUB_RC_Q", "0"))
if rc == 0 or os.environ.get("STUB_WRITE_ANYWAY"):
    with open(args[args.index("--out") + 1], "w", encoding="utf-8") as f:
        f.write("tests/test_frozen.py\n")
sys.exit(rc)
'''


def _hg(r: Path, *args: str, env: dict | None = None, check: bool = True) -> subprocess.CompletedProcess:
    p = subprocess.run([GIT, *args], cwd=r, capture_output=True, text=True, timeout=LIMIT, env=env or clean_env())
    if check:
        assert p.returncode == 0, p.stdout + p.stderr
    return p


def _hook_repo(tmp: Path, mutate: tuple[str, str] | None = None) -> Path:
    r = tmp / "repo"
    (r / "scripts").mkdir(parents=True)
    _hg(tmp, "init", "-q", "-b", "main", str(r))
    for k, v in (("user.name", "t"), ("user.email", "t@t"), ("core.autocrlf", "false"), ("commit.gpgsign", "false")):
        _hg(r, "config", k, v)
    for name in ("vendor_stage2.py", "check_price_levels.py", "hook_preflight.py", "fasttier_xdist.py"):
        (r / "scripts" / name).write_text("raise SystemExit(0)\n", encoding="utf-8")
    (r / "scripts" / "fasttier_lock.py").write_text(LOGGING_LOCK, encoding="utf-8")
    (r / "scripts" / "quarantine.py").write_text(STUB_SELECT, encoding="utf-8")
    (r / "code.py").write_text("X = 1\n", encoding="utf-8")
    _hg(r, "add", "-A")
    _hg(r, "commit", "-q", "-m", "init")                          # no hook is installed yet
    common = Path(_hg(r, "rev-parse", "--path-format=absolute", "--git-common-dir").stdout.strip())
    (common / "hooks").mkdir(exist_ok=True)
    for name in HOOKS:
        text = (SCRIPTS / name).read_text(encoding="utf-8")
        if mutate is not None and name == "pre-commit":
            assert text.count(mutate[0]) == 1, mutate[0]
            text = text.replace(mutate[0], mutate[1])
        install_hook(common / "hooks" / name, data=text.encode("utf-8"))    # Q-266: executable, as git needs off Windows
    return r


def _hook_commit(r: Path, tmp: Path, **kw) -> tuple[subprocess.CompletedProcess, list[str], list[str]]:
    (r / "code.py").write_text("X = 2\n", encoding="utf-8")
    _hg(r, "add", "code.py")
    p = _hg(r, "commit", "-q", "-m", "a code commit", check=False,
            env=clean_env(STUB_LOG=tmp / "stub.log", STUB_Q_LOG=tmp / "q.log", GIT_PUSH_ON_COMMIT="0", **kw))
    read = lambda f: f.read_text(encoding="utf-8").splitlines() if f.exists() else []  # noqa: E731
    return p, read(tmp / "stub.log"), read(tmp / "q.log")


def _last_verdict(tmp: Path) -> list[str]:
    lines = (tmp / "repo" / ".git" / "fasttier-verdicts.log").read_text(encoding="utf-8").splitlines()
    return lines[-1].split("\t")


def _runner_lines(lock: list[str]) -> list[str]:
    return [ln for ln in lock if "fasttier_xdist.py" in ln]


@needs_sh
def test_the_hook_passes_the_selection_to_the_fast_tier(tmp_path):
    p, lock, ql = _hook_commit(_hook_repo(tmp_path), tmp_path)
    assert p.returncode == 0, p.stdout + p.stderr
    assert len(ql) == 1 and ql[0].startswith("--select --index ") and " --out " in ql[0], ql
    assert " --verdicts " in ql[0] and ql[0].split(" --verdicts ")[1].split(" --out ")[0].replace("\\", "/").endswith(
        "/fasttier-verdicts.log"), ql
    full = _runner_lines(lock)
    assert len(full) == 1 and "--ignore-file" in full[0] and "fasttier-quarantine.txt" in full[0], lock
    assert _last_verdict(tmp_path)[3] == "3 passed in 0.01s [quarantine: 1 left out]"


@needs_sh
@pytest.mark.parametrize("kw", [{"S2X_FASTTIER_FULL": "1"}, {"STUB_RC_Q": "2"},
                                {"STUB_RC_Q": "2", "STUB_WRITE_ANYWAY": "1"}],
                         ids=["full", "undecided", "undecided-after-writing"])
def test_an_explicit_full_run_or_an_undecided_selection_runs_everything(tmp_path, kw):
    p, lock, ql = _hook_commit(_hook_repo(tmp_path), tmp_path, **kw)
    assert p.returncode == 0, p.stdout + p.stderr
    full = _runner_lines(lock)
    assert len(full) == 1 and "--ignore-file" not in full[0], lock
    assert (ql == []) == ("S2X_FASTTIER_FULL" in kw)
    assert _last_verdict(tmp_path)[3] == "3 passed in 0.01s [quarantine: none left out]"     # counts as a full run


@needs_sh
@pytest.mark.parametrize("mutant,kw", [
    (('if [ "${S2X_FASTTIER_FULL:-0}" = 1 ]; then', "if false; then"), {"S2X_FASTTIER_FULL": "1"}),
    (('    if [ "$_qrc" -eq 0 ] && [ -f "$QFILE" ]; then', '    if [ -f "$QFILE" ]; then'),
     {"STUB_RC_Q": "2", "STUB_WRITE_ANYWAY": "1"}),
], ids=["full-ignored", "undecided-ignored"])
def test_each_hook_rule_of_the_quarantine_is_caught(tmp_path, mutant, kw):
    """The real hook runs everything in each scenario; with the rule disabled the selection is passed on (a check that
    can fail)."""
    real = tmp_path / "real"
    real.mkdir()
    p, lock, _ = _hook_commit(_hook_repo(real), real, **kw)
    assert p.returncode == 0 and not any("--ignore-file" in ln for ln in _runner_lines(lock)), lock
    mut = tmp_path / "mutant"
    mut.mkdir()
    p, lock, _ = _hook_commit(_hook_repo(mut, mutant), mut, **kw)
    assert p.returncode == 0, p.stdout + p.stderr
    assert any("--ignore-file" in ln for ln in _runner_lines(lock)), f"the mutant SURVIVED: {lock}"
