"""Q-240: every test whose result can depend on a records file carries the `records` marker, so a records-only commit
(which runs only `-m "records and not slow and not heavy"`, scripts/pre-commit's records tier) runs it.

- **The guard** (`test_every_test_module_that_reads_a_record_carries_the_marker`): the static scan
  (`scripts/records_scan.py`) re-run over every test module, and the measured list (`tests/records_marker_measured.txt`,
  Q-240's mutation measurement), together; a module named by either without the marker fails here, naming it.
- **The scan can fail** (positive controls on planted modules): a records file's name, a docs/ path, a Markdown glob, a
  git listing, a recursive walk or a records reader of the package (`extended.trace`, `extended.report`,
  `scripts/trace_check.py`, `scripts/build_report.py`; the red team's B-1 (4)) is caught, in the module or in a tests/
  helper it imports; a planted unmarked reader is named missing, and marking it clears it.
- **The rewrite control** (B-1 (2)): a tolerant reader of a number already on the page passes the decoy and the valid
  row and fails only under the rewrite mutation (existing digits altered, a row deleted).
- **The decoy control**: a module that reads DECISIONS.md under a computed name is missed by the scan, yet the
  measurement's decoy (`scripts/records_measure.py`) turns its passing test into a failing one -- the reason the
  measured list exists beside the scan.
- **Exemptions** (`tests/records_marker_exempt.txt`): a module the scan names but the measurement showed unchanged is
  let off only while its digest (the module, its tests/ helpers and the package code they use, m-3) is the one
  measured and it is not in the measured
  list; an edit to it or a helper voids the exemption, and a stale or impossible line fails the guard.
- **The marker** is registered, and `has_marker` reads a module-level `pytestmark` alone or in a list, never a mark on
  one function.
"""
from __future__ import annotations

import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import records_measure as RM  # noqa: E402
import records_scan as RS  # noqa: E402

pytestmark = pytest.mark.records  # Q-240: reads a records file (scripts/records_scan.py)

sys.path.pop(0)


def test_every_test_module_that_reads_a_record_carries_the_marker():
    miss = RS.missing()
    assert miss == [], ("these test modules read a records file (scan or measurement) and lack "
                        f"`pytestmark = pytest.mark.records` (python scripts/records_scan.py --fix): {miss}")


def test_every_exemption_still_holds():
    probs = RS.exempt_problems()
    assert probs == [], f"exemptions that no longer hold (tests/records_marker_exempt.txt): {probs}"


def test_an_exemption_holds_only_while_the_module_and_its_helpers_are_unchanged(tmp_path, monkeypatch):
    monkeypatch.setattr(RS, "ROOT", tmp_path)
    monkeypatch.setattr(RS, "TESTS", tmp_path / "tests")
    helper = _module(tmp_path, "ex_helper.py", "WHERE = 'docs'\n")
    p = _module(tmp_path, "test_ex.py", "import ex_helper\n\n\ndef test_a():\n    assert ex_helper.WHERE\n")
    other = _module(tmp_path, "test_other.py", "def test_a():\n    open('STATUS.md')\n")
    tests, measured, ex = tmp_path / "tests", tmp_path / "measured.txt", tmp_path / "exempt.txt"
    measured.write_text("# none\n", encoding="utf-8")
    ex.write_text(f"# header\ntests/test_ex.py\t{RS.digest(p)}\tmeasured unchanged\n", encoding="utf-8")
    RS._parse.cache_clear()
    assert RS.missing(tests, measured, ex) == ["tests/test_other.py"]          # the exemption holds
    assert RS.exempt_problems(tests, measured, ex) == []
    helper.write_text("WHERE = 'docs/reviews'\n", encoding="utf-8")         # a helper changes: the digest moves
    RS._parse.cache_clear()
    assert RS.missing(tests, measured, ex) == ["tests/test_ex.py", "tests/test_other.py"]
    assert [x.split(":")[0] for x in RS.exempt_problems(tests, measured, ex)] == ["tests/test_ex.py"]
    ex.write_text(f"tests/test_ex.py\t{RS.digest(p)}\tre-measured\n", encoding="utf-8")
    measured.write_text("tests/test_ex.py\n", encoding="utf-8")              # measured: never exempt
    assert RS.missing(tests, measured, ex) == ["tests/test_ex.py", "tests/test_other.py"]
    assert "measured, never exempt" in RS.exempt_problems(tests, measured, ex)[0]
    measured.write_text("# none\n", encoding="utf-8")
    p.write_text("def test_a():\n    pass\n", encoding="utf-8")              # the scan no longer names it
    RS._parse.cache_clear()
    ex.write_text(f"tests/test_ex.py\t{RS.digest(p)}\tstale\ntests/test_gone.py\tx\tgone\n", encoding="utf-8")
    RS._parse.cache_clear()
    probs = RS.exempt_problems(tests, measured, ex)
    assert "no longer names it" in probs[0] and "no such module" in probs[1]
    assert other.is_file()


def test_the_measured_list_names_existing_test_modules_once_each_in_order():
    rows = RS.measured()
    assert rows, "the measured list is empty"
    assert rows == sorted(set(rows)), "the measured list is not sorted and unique"
    for rel in rows:
        assert rel.startswith("tests/test_") and rel.endswith(".py") and (ROOT / rel).is_file(), rel


def test_the_marker_is_registered_and_selects_the_marked_modules():
    text = (ROOT / "pyproject.toml").read_text(encoding="utf-8")
    assert '"records: ' in text, "the `records` marker is not registered in pyproject.toml"
    marked = [p for p in RS.test_modules() if RS.has_marker(p)]
    assert len(marked) >= len(RS.required()), "fewer modules marked than required"


def _module(tmp: Path, name: str, body: str) -> Path:
    tests = tmp / "tests"
    tests.mkdir(exist_ok=True)
    p = tests / name
    p.write_text(body, encoding="utf-8")
    return p


@pytest.mark.parametrize("body,why", [
    ('from pathlib import Path\nROOT = Path(".")\ndef test_a():\n    (ROOT / "DECISIONS.md").read_text()\n',
     "DECISIONS.md"),
    ('def test_a():\n    open("TASK_QUEUE.md")\n', "TASK_QUEUE.md"),
    ('def test_a():\n    open("STATUS.md")\n', "STATUS.md"),
    ('def test_a():\n    open("PROGRESS.md")\n', "PROGRESS.md"),
    ('def test_a():\n    open("config/mac_assignments.json")\n', "mac_assignments"),
    ('from pathlib import Path\ndef test_a():\n    (Path(".") / "docs" / "x.md").read_text()\n', "a docs/ path"),
    ('def test_a():\n    open("docs/reviews/x.md")\n', "a docs/ path"),
    ('from pathlib import Path\ndef test_a():\n    list(Path(".").glob("x/*.md"))\n', "a Markdown glob"),
    ('import subprocess\ndef test_a():\n    subprocess.run(["git", "ls-files"])\n', "git ls-files"),
    ('import subprocess\ndef test_a():\n    subprocess.check_output(["git", "grep", "-l", "x"])\n', "git grep"),
    ('from pathlib import Path\ndef test_a():\n    list(Path(".").rglob("x"))\n', ".rglob"),
    ('import os\ndef test_a():\n    list(os.walk("."))\n', ".walk"),
    # the red team's B-1 (4): a records reader of the package, imported or named (the trace check's own test's forms)
    ('import extended.trace as T\ndef test_a():\n    T\n', "a records reader: extended.trace"),
    ('from extended import report\ndef test_a():\n    report\n', "a records reader: extended.report"),
    ('from extended.report import build\ndef test_a():\n    build\n', "a records reader: extended.report"),
    ('from pathlib import Path\ndef test_a():\n    Path("scripts") / "trace_check.py"\n', "a records reader: trace_check"),
    ('CODE = f"import extended.trace as T\\nT.run({1})"\ndef test_a():\n    CODE\n', "a records reader: extended.trace"),
    ('import build_report\ndef test_a():\n    build_report\n', "a records reader: build_report"),
])
def test_the_scan_catches_each_kind_of_read(tmp_path, body, why):
    p = _module(tmp_path, "test_planted.py", body)
    found = set().union(*RS.reasons(p).values()) if RS.reasons(p) else set()
    assert why in found, (why, found)


@pytest.mark.parametrize("body", [
    'from pathlib import Path\nROOT = Path(".")\nPLAN = ROOT / "docs" / "plans" / "scripts" / "x.py"\n',
    'PLAN = "docs/research/dates.csv"\n',
    "import ast\ndef test_a():\n    list(ast.walk(ast.parse('x')))\n",
    "def test_a(walker):\n    walker.walk(1, 2)\n",
    "from extended import h3a_report\nimport extended.fasttier_report\ndef test_a():\n    h3a_report\n",
])
def test_the_scan_names_no_record_where_none_is_read(tmp_path, body):
    """A docs/ path to a plan's script or a table is no record; `ast.walk` and a walker's `.walk` walk no files."""
    assert RS.reasons(_module(tmp_path, "test_clean.py", body)) == {}


def test_a_docs_path_to_a_directory_or_a_note_is_still_a_record(tmp_path):
    for body in ('from pathlib import Path\nD = Path(".") / "docs" / "reviews"\n',
                 'from pathlib import Path\nN = Path(".") / "docs" / "plans" / "THE_PLAN.md"\n'):
        RS._parse.cache_clear()
        assert "a docs/ path" in set().union(*RS.reasons(_module(tmp_path, "test_d.py", body)).values())


def test_the_scan_ignores_a_name_in_a_docstring_or_a_comment(tmp_path):
    p = _module(tmp_path, "test_quiet.py",
                '"""Reads nothing; DECISIONS.md is named in this docstring only."""\n'
                "# and docs/x.md in a comment\n"
                "def test_a():\n    \"\"\"TASK_QUEUE.md, docs/ and *.md in a function's docstring.\"\"\"\n"
                "    assert 1 + 1 == 2\n")
    assert RS.reasons(p) == {}


def test_the_scan_follows_a_tests_helper_import(tmp_path, monkeypatch):
    _module(tmp_path, "planted_helper.py", 'def read(root):\n    return (root / "DECISIONS.md").read_text()\n')
    p = _module(tmp_path, "test_via_helper.py", "import planted_helper\ndef test_a():\n    planted_helper\n")
    monkeypatch.setattr(RS, "TESTS", tmp_path / "tests")
    monkeypatch.setattr(RS, "ROOT", tmp_path)
    assert "tests/planted_helper.py" in RS.reasons(p)


def test_a_planted_unmarked_reader_is_named_missing_and_marking_it_clears_it(tmp_path, monkeypatch):
    monkeypatch.setattr(RS, "ROOT", tmp_path)
    monkeypatch.setattr(RS, "TESTS", tmp_path / "tests")
    reader = _module(tmp_path, "test_reader.py",
                     '"""A reader."""\nfrom pathlib import Path\n\n\ndef test_a():\n'
                     '    assert Path("DECISIONS.md").name\n')
    quiet = _module(tmp_path, "test_quiet.py", "def test_a():\n    pass\n")
    listed = _module(tmp_path, "test_listed.py", "import os\n\n\ndef test_a():\n    pass\n")
    measured = tmp_path / "measured.txt"
    measured.write_text("# measured\ntests/test_listed.py\n", encoding="utf-8")
    assert RS.missing(tmp_path / "tests", measured) == ["tests/test_listed.py", "tests/test_reader.py"]
    RS._parse.cache_clear()
    assert RS.add_marker(reader) and RS.add_marker(listed)
    assert not RS.add_marker(reader)                                       # once only
    RS._parse.cache_clear()
    assert RS.missing(tmp_path / "tests", measured) == []
    assert not RS.has_marker(quiet)
    for p in (reader, listed):                                             # the marked modules still compile
        compile(p.read_text(encoding="utf-8"), str(p), "exec")
    assert "import pytest" in listed.read_text(encoding="utf-8")


@pytest.mark.parametrize("before,after", [
    ("import pytest\npytestmark = pytest.mark.slow\n", "pytestmark = [pytest.mark.slow, pytest.mark.records]"),
    ("import pytest\npytestmark = [pytest.mark.slow, pytest.mark.heavy]\n",
     "pytestmark = [pytest.mark.slow, pytest.mark.heavy, pytest.mark.records]"),
    ("import pytest\npytestmark = (pytest.mark.slow,)\n", "pytestmark = [pytest.mark.slow, pytest.mark.records]"),
])
def test_add_marker_extends_an_existing_pytestmark(tmp_path, before, after):
    p = _module(tmp_path, "test_m.py", before + "\n\ndef test_a():\n    pass\n")
    RS._parse.cache_clear()
    assert RS.add_marker(p)
    assert after in p.read_text(encoding="utf-8")
    RS._parse.cache_clear()
    assert RS.has_marker(p)


@pytest.mark.parametrize("body,marked", [
    ("import pytest\npytestmark = pytest.mark.records\n", True),
    ("import pytest\npytestmark = [pytest.mark.slow, pytest.mark.records]\n", True),
    ("import pytest\n\n\n@pytest.mark.records\ndef test_a():\n    pass\n", False),
    ("import pytest\npytestmark = pytest.mark.slow\n", False),
    ("import pytest\nrecords = pytest.mark.records\n", False),
])
def test_has_marker_reads_only_a_module_level_pytestmark(tmp_path, body, marked):
    p = _module(tmp_path, "test_h.py", body)
    RS._parse.cache_clear()
    assert RS.has_marker(p) is marked


DECOY_MODULE = '''from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
NAME = "".join(["DECI", "SIONS"]) + ".md"            # a computed name: the static scan cannot see it


def test_the_log_parses():
    text = (ROOT / NAME).read_text(encoding="utf-8")
    rows = [ln for ln in text.splitlines() if ln.startswith("| E-")]
    assert rows and all(ln.count("|") == 5 for ln in rows)
'''


def test_the_decoy_control_a_test_the_scan_misses_is_caught_by_the_measurement(tmp_path):
    """The scan misses a module reading DECISIONS.md under a computed name; the measurement's decoy turns its test from
    a pass into a failure, so `records_measure.changed` names it -- the measured list catches what the scan cannot."""
    (tmp_path / "DECISIONS.md").write_text("| id | date | decision | basis |\n|---|---|---|---|\n"
                                           "| E-1 | 2026-12-03 | a row | x |\n", encoding="utf-8")
    mod = _module(tmp_path, "test_decoy_control.py", DECOY_MODULE)
    assert RS.reasons(mod) == {}, "the planted module is meant to be invisible to the scan"

    def run(tag: str) -> dict[str, str]:
        junit = tmp_path / f"{tag}.xml"
        subprocess.run([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", "-o", "addopts=",
                        f"--junitxml={junit}", str(mod)], cwd=tmp_path, capture_output=True, text=True, timeout=300)
        return RM.outcomes(junit)

    clean = run("clean")
    assert set(clean.values()) == {"passed"}, clean
    log = tmp_path / "DECISIONS.md"
    log.write_bytes(RM.mutate_md(log.read_bytes(), "decoy", "DECISIONS.md"))
    decoy = run("decoy")
    assert set(decoy.values()) == {"failed"}, decoy
    assert list(RM.changed([decoy], clean)) == ["tests/test_decoy_control.py"]


TOLERANT_MODULE = '''from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
NAME = "".join(["DECI", "SIONS"]) + ".md"            # a computed name: the static scan cannot see it


def test_the_traced_number_is_still_on_the_page():
    text = (ROOT / NAME).read_text(encoding="utf-8", errors="replace")      # tolerant, as the vendored trace reads
    assert "| 41.7 |" in text
'''


def test_the_rewrite_control_a_tolerant_reader_is_caught_only_by_the_rewrite(tmp_path):
    """The red team's B-1 (2): a reader that tolerates bad bytes and checks a number already on the page passes the
    decoy and the valid row (they insert and append), and fails only when existing content is rewritten -- the reason
    for the third mutation kind."""
    log = tmp_path / "DECISIONS.md"
    original = b"| id | date | value | basis |\n|---|---|---|---|\n| E-1 | 2026-12-03 | 41.7 | x |\n"
    mod = _module(tmp_path, "test_tolerant_control.py", TOLERANT_MODULE)
    assert RS.reasons(mod) == {}, "the planted module is meant to be invisible to the scan"

    def run(tag: str, kind: str | None) -> dict[str, str]:
        log.write_bytes(original if kind is None else RM.mutate_md(original, kind, "DECISIONS.md"))
        junit = tmp_path / f"{tag}.xml"
        subprocess.run([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", "-o", "addopts=",
                        f"--junitxml={junit}", str(mod)], cwd=tmp_path, capture_output=True, text=True, timeout=300)
        return RM.outcomes(junit)

    clean = run("clean", None)
    assert set(clean.values()) == {"passed"}, clean
    assert RM.changed([run("decoy", "decoy"), run("row", "row")], clean) == {}      # insert and append miss it
    rewrite = run("rewrite", "rewrite")
    assert set(rewrite.values()) == {"failed"}, rewrite
    assert list(RM.changed([rewrite], clean)) == ["tests/test_tolerant_control.py"]


def test_the_rewrite_mutation_alters_existing_content_and_adds_nothing():
    lf = b"# t 2026\n\n| id | v |\n|---|---|\n| E-1 | 19 |\n| E-2 | 90 |\n\ntext 5\n"
    w = RM.mutate_md(lf, "rewrite", "DECISIONS.md")
    assert w == b"# t 3137\n\n| id | v |\n|---|---|\n| E-2 | 20 |\n\ntext 6\n"   # digits rotated, the last row gone
    crlf = RM.mutate_md(lf.replace(b"\n", b"\r\n"), "rewrite", "STATUS.md")
    assert crlf == w.replace(b"\n", b"\r\n")
    assert RM.mutate_md(b"one 1\n\ntwo 2\n", "rewrite", "docs/a.md") == b"one 2\n\n"       # no table: a paragraph
    import json
    m = json.loads(RM.mutate_mac(b'{"version": 1, "runs": [{"name": "r9", "on": true, "x": 2.5}]}', "rewrite"))
    assert m == {"version": 2, "runs": [{"name": "r0", "on": True, "x": 2.5}]}


def test_an_exemption_digest_covers_the_package_code_the_test_drives(tmp_path, monkeypatch):
    """m-3: an exempt module's digest covers the package modules it imports or runs by file, so an edit to the script
    it drives voids the exemption."""
    monkeypatch.setattr(RS, "ROOT", tmp_path)
    monkeypatch.setattr(RS, "TESTS", tmp_path / "tests")
    (tmp_path / "scripts").mkdir()
    (tmp_path / "extended").mkdir()
    script = tmp_path / "scripts" / "driven.py"
    script.write_text("print(1)\n", encoding="utf-8")
    lib = tmp_path / "extended" / "lib.py"
    lib.write_text("X = 1\n", encoding="utf-8")
    p = _module(tmp_path, "test_drives.py", 'from pathlib import Path\nfrom extended import lib\n\n\n'
                'def test_a():\n    assert (Path("scripts") / "driven.py") and lib.X\n')
    RS._parse.cache_clear()
    assert {q.name for q in RS.code_imports(p)} == {"driven.py", "lib.py"}
    d0 = RS.digest(p)
    script.write_text("print(2)\n", encoding="utf-8")
    d1 = RS.digest(p)
    lib.write_text("X = 2\n", encoding="utf-8")
    assert len({d0, d1, RS.digest(p)}) == 3


def test_the_measurement_mutations_are_well_formed():
    """The decoy breaks UTF-8 and adds a malformed row; the valid row keeps the file's line endings and its form."""
    lf = b"# t\n| E-1 | 2026-12-03 | a | b |\n"
    crlf = lf.replace(b"\n", b"\r\n")
    d = RM.mutate_md(lf, "decoy", "DECISIONS.md")
    with pytest.raises(UnicodeDecodeError):
        d.decode("utf-8")
    assert d.endswith(b"| E-0 | not a date | a decoy row of the wrong form\n")
    r = RM.mutate_md(crlf, "row", "DECISIONS.md").decode("utf-8")
    assert r.endswith("| Q-240's brief. |\r\n") and "\n" not in r.replace("\r\n", "")
    assert r.splitlines()[-1].count("|") == 5
    q = RM.mutate_md(b"| Q-1 | x |\n", "row", "TASK_QUEUE.md").decode("utf-8")
    assert q.splitlines()[-1].startswith("| Q-299 |")
    m = RM.mutate_mac(b'{"version": 1, "runs": [{"name": "a", "task": "Q-1"}]}', "row")
    import json
    assert [x["name"] for x in json.loads(m)["runs"]] == ["a", "q240-probe"]
    with pytest.raises(ValueError):
        json.loads(RM.mutate_mac(b"{}", "decoy"))
    assert RM.is_record("docs/a/b.md") and RM.is_record("DECISIONS.md") and RM.is_record("config/mac_assignments.json")
    assert not RM.is_record("docs/a.py") and not RM.is_record("prereg/F-1.md") and not RM.is_record("x/docs/a.md")


# ------------------------------------------------------------------------------- Q-270: the exemption writer

EX_BODY = ('"""A planted module the scan names (a DECISIONS.md in a temporary tree)."""\nimport pytest\n\n'
           'pytestmark = pytest.mark.records  # Q-240: reads a records file (scripts/records_scan.py)\n\n\n'
           'def test_a(tmp_path):\n    (tmp_path / "DECISIONS.md").write_text("x")\n\n\n'
           'def test_b():\n    assert 1\n')
EX_IDS = {"tests/test_ex.py": ["tests.test_ex::test_a", "tests.test_ex::test_b"]}


def _g(root: Path, *args: str) -> str:
    env = {k: v for k, v in __import__("os").environ.items() if not k.startswith("GIT_")}
    return subprocess.run(["git", "-C", str(root), *args], capture_output=True, text=True, check=True, env=env).stdout


def _ex_world(tmp_path, monkeypatch):
    """A throwaway repository (ROOT) holding the planted module at one commit, its four-run measurement at that commit
    all passing, and an exemption file with one old line."""
    monkeypatch.setattr(RS, "ROOT", tmp_path)
    monkeypatch.setattr(RS, "TESTS", tmp_path / "tests")
    p = _module(tmp_path, "test_ex.py", EX_BODY)
    _module(tmp_path, "test_other.py", "def test_c():\n    pass\n")
    _g(tmp_path, "init", "-q", "-b", "main")
    _g(tmp_path, "config", "user.email", "t@example.invalid")
    _g(tmp_path, "config", "user.name", "t")
    _g(tmp_path, "add", "tests")
    _g(tmp_path, "commit", "-q", "--no-verify", "-m", "measured")
    commit = _g(tmp_path, "rev-parse", "HEAD").strip()
    RS._parse.cache_clear()
    RS._at_commit.cache_clear()
    measured, ex = tmp_path / "measured.txt", tmp_path / "exempt.txt"
    measured.write_text("# none\n", encoding="utf-8")
    ex.write_text("# an old header\ntests/test_kept.py\tabc\tkept as it was\n", encoding="utf-8")
    run = {"tests.test_ex::test_a": "passed", "tests.test_ex::test_b": "passed", "tests.test_other::test_c": "passed"}
    man = {k: {"kind": k, "commit": commit, "status_before": ""} for k in RS.MEASUREMENT_RUNS}
    return p, measured, ex, run, man


def _write(entries, runs, clean, ex, measured, man, collected=None):
    return RS.write_exemptions(entries, runs, clean, ex, measured, manifests=man,
                               collected={k: list(v) for k, v in EX_IDS.items()} if collected is None else collected)


def test_the_writer_exempts_only_on_an_unchanged_three_kind_measurement_and_computes_the_digest(tmp_path, monkeypatch):
    p, measured, ex, run, man = _ex_world(tmp_path, monkeypatch)
    runs = {k: dict(run) for k in RS.EXEMPT_KINDS}
    done = _write({"tests/test_ex.py": "its DECISIONS.md is a tmp tree's"}, runs, dict(run), ex, measured, man)
    RS._parse.cache_clear()
    assert not RS.has_marker(p)                                            # the marker is taken off ...
    assert done == [f"tests/test_ex.py\t{RS.digest(p)}\tits DECISIONS.md is a tmp tree's"]   # ... then the digest
    assert RS.exempt(ex) == {"tests/test_ex.py": (RS.digest(p), "its DECISIONS.md is a tmp tree's"),
                             "tests/test_kept.py": ("abc", "kept as it was")}
    assert RS.missing(tmp_path / "tests", measured, ex) == []                # the exemption holds in the guard
    compile(p.read_text(encoding="utf-8"), str(p), "exec")
    # rewritten from the same measurement with the marker already off: the marker line is the one edit allowed
    RS._at_commit.cache_clear()
    assert _write({"tests/test_ex.py": "again"}, runs, dict(run), ex, measured, man)


def test_b1_a_module_edited_after_its_measurement_is_refused_from_the_old_outcome_files(tmp_path, monkeypatch):
    """The red team's B-1: the guard voids an exemption when the module changes; rerunning the writer on the old
    outcome files must not restore it. The edit (a read of this tree's log) is refused, committed or not; so is a new
    helper the module imports that the measured commit did not hold, and a measurement whose runs are at two
    commits."""
    p, measured, ex, run, man = _ex_world(tmp_path, monkeypatch)
    runs = {k: dict(run) for k in RS.EXEMPT_KINDS}
    _write({"tests/test_ex.py": "measured unchanged"}, runs, dict(run), ex, measured, man)
    assert RS.missing(tmp_path / "tests", measured, ex) == []
    p.write_text(p.read_text(encoding="utf-8") + '\n\ndef test_c():\n    assert open("DECISIONS.md").read()\n',
                 encoding="utf-8")
    RS._parse.cache_clear()
    assert RS.missing(tmp_path / "tests", measured, ex) == ["tests/test_ex.py"]   # the guard sees the edit
    before = ex.read_bytes()
    with pytest.raises(ValueError, match="tests/test_ex.py changed since the measured commit"):
        _write({"tests/test_ex.py": "rerun on the old files"}, runs, dict(run), ex, measured, man)
    _g(tmp_path, "add", "tests")
    _g(tmp_path, "commit", "-q", "--no-verify", "-m", "edited")                 # committed: still not what was measured
    RS._at_commit.cache_clear()
    with pytest.raises(ValueError, match="changed since the measured commit"):
        _write({"tests/test_ex.py": "rerun on the old files"}, runs, dict(run), ex, measured, man)
    assert ex.read_bytes() == before
    assert RS.missing(tmp_path / "tests", measured, ex) == ["tests/test_ex.py"]   # the guard still names it


def test_b1_a_helper_added_after_the_measurement_and_runs_at_two_commits_are_refused(tmp_path, monkeypatch):
    p, measured, ex, run, man = _ex_world(tmp_path, monkeypatch)
    runs = {k: dict(run) for k in RS.EXEMPT_KINDS}
    _module(tmp_path, "ex_helper.py", "X = 1\n")                              # untracked, imported only now
    p.write_text("import ex_helper\n" + p.read_text(encoding="utf-8"), encoding="utf-8")
    RS._parse.cache_clear()
    with pytest.raises(ValueError, match="tests/ex_helper.py is not in the measured commit"):
        _write({"tests/test_ex.py": "x"}, runs, dict(run), ex, measured, man)
    p.write_text(EX_BODY, encoding="utf-8")
    RS._parse.cache_clear()
    two = {**man, "rewrite": {**man["rewrite"], "commit": "0" * 40}}
    with pytest.raises(ValueError, match="the four runs' commits differ"):
        _write({"tests/test_ex.py": "x"}, runs, dict(run), ex, measured, two)
    dirty = {**man, "row": {**man["row"], "status_before": " M tests/test_ex.py\n"}}
    with pytest.raises(ValueError, match="was changed in the tree when the measurement ran"):
        _write({"tests/test_ex.py": "x"}, runs, dict(run), ex, measured, dirty)


@pytest.mark.parametrize("case,why", [
    ("measured", "measured: never exempt"),
    ("changed_rewrite", "changed under the measurement: tests.test_ex::test_b"),
    ("failed_in_all", "changed under the measurement: tests.test_ex::test_a"),
    ("skipped_in_row", "changed under the measurement: tests.test_ex::test_a"),
    ("skipped_in_all_kinds", "changed under the measurement: tests.test_ex::test_a"),        # m-1: the clean compare
    ("absent_from_row", "the row run did not run it"),
    ("absent_from_clean", "collected now but not in the clean run: tests.test_ex::test_a, tests.test_ex::test_b"),
    ("collected_new_test", "collected now but not in the clean run: tests.test_ex::test_new"),
    ("not_collected", "its tests were not collected now"),
    ("two_kinds", "the measurement must hold the three kinds"),
    ("no_manifests", "no manifests: the runs are tied to no commit"),
    ("manifest_kind", "the row run's manifest is of kind 'decoy'"),
    ("manifest_no_commit", "the clean run's manifest names no commit"),
    ("three_manifests", "the measurement must hold the four runs"),
    ("not_named", "the scan does not name it"),
    ("no_reason", "no reason given"),
])
def test_the_writer_refuses_and_writes_nothing(tmp_path, monkeypatch, case, why):
    p, measured, ex, run, man = _ex_world(tmp_path, monkeypatch)
    runs = {k: dict(run) for k in RS.EXEMPT_KINDS}
    clean, rel, reason = dict(run), "tests/test_ex.py", "a reason"
    collected = {k: list(v) for k, v in EX_IDS.items()}
    if case == "measured":
        measured.write_text("tests/test_ex.py\n", encoding="utf-8")
    elif case == "changed_rewrite":
        runs["rewrite"]["tests.test_ex::test_b"] = "failed"
    elif case == "failed_in_all":
        for k in runs:
            runs[k]["tests.test_ex::test_a"] = "failed"
        clean["tests.test_ex::test_a"] = "failed"                          # failing alike in every run still refuses
    elif case == "skipped_in_row":
        runs["row"]["tests.test_ex::test_a"] = "skipped"
    elif case == "skipped_in_all_kinds":
        for k in runs:                                                     # the kinds agree; only the clean run differs
            runs[k]["tests.test_ex::test_a"] = "skipped"
    elif case == "absent_from_row":
        runs["row"] = {t: k for t, k in run.items() if not t.startswith("tests.test_ex::")}
    elif case == "absent_from_clean":
        clean = {t: k for t, k in run.items() if not t.startswith("tests.test_ex::")}
    elif case == "collected_new_test":
        collected["tests/test_ex.py"].append("tests.test_ex::test_new")
    elif case == "not_collected":
        collected = {}
    elif case == "two_kinds":
        del runs["rewrite"]
    elif case == "no_manifests":
        man = None
    elif case == "manifest_kind":
        man["row"] = {**man["row"], "kind": "decoy"}
    elif case == "manifest_no_commit":
        man["clean"] = {**man["clean"], "commit": ""}
    elif case == "three_manifests":
        del man["clean"]
    elif case == "not_named":
        rel = "tests/test_other.py"
    elif case == "no_reason":
        reason = "  "
    before, src = ex.read_bytes(), p.read_bytes()
    with pytest.raises(ValueError, match="no exemption written") as e:
        RS.write_exemptions({rel: reason}, runs, clean, ex, measured, manifests=man, collected=collected)
    assert why in str(e.value), str(e.value)
    assert ex.read_bytes() == before and p.read_bytes() == src             # nothing written, the marker kept


def test_one_refusal_writes_no_line_for_the_others(tmp_path, monkeypatch):
    p, measured, ex, run, man = _ex_world(tmp_path, monkeypatch)
    runs = {k: dict(run) for k in RS.EXEMPT_KINDS}
    before = ex.read_bytes()
    with pytest.raises(ValueError):
        _write({"tests/test_ex.py": "ok", "tests/test_gone.py": "no such"}, runs, dict(run), ex, measured, man)
    assert ex.read_bytes() == before and RS.has_marker(p)


def test_m2_every_marker_comes_off_before_any_digest_when_one_entry_is_anothers_helper(tmp_path, monkeypatch):
    """m-2: `test_ex` (written first) imports `test_ex2`; both lines must hold once written, so the helper's marker
    must be off before the importer's digest is taken."""
    p, measured, ex, run, man = _ex_world(tmp_path, monkeypatch)
    q = _module(tmp_path, "test_ex2.py", EX_BODY)
    p.write_text("import test_ex2\n" + EX_BODY, encoding="utf-8")
    _g(tmp_path, "add", "tests")
    _g(tmp_path, "commit", "-q", "--no-verify", "-m", "two")
    c = _g(tmp_path, "rev-parse", "HEAD").strip()
    man = {k: {**v, "commit": c} for k, v in man.items()}
    RS._parse.cache_clear()
    RS._at_commit.cache_clear()
    run2 = {**run, "tests.test_ex2::test_a": "passed", "tests.test_ex2::test_b": "passed"}
    runs = {k: dict(run2) for k in RS.EXEMPT_KINDS}
    ids = {**EX_IDS, "tests/test_ex2.py": ["tests.test_ex2::test_a", "tests.test_ex2::test_b"]}
    RS.write_exemptions({"tests/test_ex.py": "a", "tests/test_ex2.py": "b"}, runs, dict(run2), ex, measured,
                        manifests=man, collected=ids)
    RS._parse.cache_clear()
    probs = [x for x in RS.exempt_problems(tmp_path / "tests", measured, ex) if not x.startswith("tests/test_kept")]
    assert probs == [] and not RS.has_marker(q) and not RS.has_marker(p)
    assert RS.missing(tmp_path / "tests", measured, ex) == []


def test_a_records_reader_in_the_reach_refuses(tmp_path, monkeypatch):
    """m-5: an exempt module may not reach a records reader of the package, even past the digest's direct imports."""
    p, measured, ex, run, man = _ex_world(tmp_path, monkeypatch)
    (tmp_path / "extended").mkdir()
    (tmp_path / "extended" / "mid.py").write_text("from extended import report\n", encoding="utf-8")
    (tmp_path / "extended" / "report.py").write_text("X = 1\n", encoding="utf-8")
    p.write_text("from extended import mid\n" + EX_BODY, encoding="utf-8")
    _g(tmp_path, "add", "tests", "extended")
    _g(tmp_path, "commit", "-q", "--no-verify", "-m", "reach")
    c = _g(tmp_path, "rev-parse", "HEAD").strip()
    man = {k: {**v, "commit": c} for k, v in man.items()}
    RS._parse.cache_clear()
    assert "extended/report.py" not in RS.digest_files(p) and "extended/report.py" in RS.reach(p)
    with pytest.raises(ValueError, match="reaches a records reader of the package: extended/report.py"):
        _write({"tests/test_ex.py": "x"}, {k: dict(run) for k in RS.EXEMPT_KINDS}, dict(run), ex, measured, man)


@pytest.mark.parametrize("before,after", [
    ("import pytest\n\npytestmark = pytest.mark.records  # Q-240\n\nX = 1\n", "import pytest\n\n\nX = 1\n"),
    ("import pytest\npytestmark = [pytest.mark.slow, pytest.mark.records]\n", "import pytest\npytestmark = [pytest.mark.slow]\n"),
    ("import pytest\npytestmark = (pytest.mark.records, pytest.mark.heavy)\n",
     "import pytest\npytestmark = [pytest.mark.heavy]\n"),
    ("import pytest\npytestmark: list = [pytest.mark.records, pytest.mark.slow]\n",          # m-3: the annotated form
     "import pytest\npytestmark: list = [pytest.mark.slow]\n"),
    ("import pytest\npytestmark: object = pytest.mark.records\nX = 1\n", "import pytest\nX = 1\n"),
])
def test_remove_marker_takes_off_only_the_records_mark(tmp_path, before, after):
    for nl in ("\n", "\r\n"):
        p = tmp_path / "test_r.py"
        p.write_bytes(before.replace("\n", nl).encode())                     # bytes: the line ending as given
        RS._parse.cache_clear()
        assert RS.has_marker(p) and RS.remove_marker(p)
        assert p.read_bytes() == after.replace("\n", nl).encode()
        RS._parse.cache_clear()
        assert not RS.has_marker(p) and not RS.remove_marker(p)            # once only


def _bound_folder(m: Path, run: dict, man: dict) -> None:
    """A measurement folder whose four outcome files are bound to their manifests (m2-1), as
    `records_measure.py outcomes --manifest` leaves them."""
    import hashlib
    import json
    m.mkdir(exist_ok=True)
    for k in RS.MEASUREMENT_RUNS:
        tsv = m / f"{k}.tsv"
        tsv.write_text("".join(f"{t}\t{o}\n" for t, o in run.items()), encoding="utf-8")
        bound = {**man[k], "started": 1000.0, "junit_start": 1001.0,
                 "outcomes_sha256": hashlib.sha256(tsv.read_bytes()).hexdigest()}
        (m / f"{k}.manifest.json").write_text(json.dumps(bound), encoding="utf-8")


def test_the_cli_writes_through_the_checks(tmp_path, monkeypatch, capsys):
    p, measured, ex, run, man = _ex_world(tmp_path, monkeypatch)
    monkeypatch.setattr(RS, "EXEMPT", ex)
    monkeypatch.setattr(RS, "MEASURED", measured)
    monkeypatch.setattr(RS, "collect_ids", lambda rels: {r: list(EX_IDS.get(r, [])) for r in rels})
    m = tmp_path / "measurement"
    _bound_folder(m, run, man)
    entries = tmp_path / "entries.tsv"
    entries.write_text("# module TAB why\ntests/test_ex.py\tits DECISIONS.md is a tmp tree's\n", encoding="utf-8")
    args = ["--exempt", str(entries), "--measurement", str(m)]
    assert RS.main(args) == 0
    out = capsys.readouterr().out
    assert "exempt tests/test_ex.py" in out                                     # m2-3: the provenance printed
    assert f"certified from the measurement {m.resolve()} at commit {man['clean']['commit']}" in out
    assert RS.exempt(ex)["tests/test_ex.py"][0] == RS.digest(p)
    (m / "rewrite.tsv").write_text("tests.test_ex::test_a\terror\ntests.test_ex::test_b\tpassed\n", encoding="utf-8")
    entries.write_text("tests/test_ex.py\tagain\n", encoding="utf-8")
    before = ex.read_bytes()
    assert RS.main(args) == 1 and "rewrite.tsv is not the outcome file" in capsys.readouterr().out
    (m / "clean.manifest.json").unlink()
    assert RS.main(args) == 1 and "lacks clean.manifest.json" in capsys.readouterr().out
    assert ex.read_bytes() == before


@pytest.mark.parametrize("case,why", [
    ("unbound", "row.manifest.json is bound to no outcome file"),
    ("sha", "decoy.tsv is not the outcome file decoy.manifest.json was bound to"),
    ("old_report", "clean.manifest.json: its report did not start after its run did"),
    ("no_start", "rewrite.manifest.json: its report did not start after its run did"),
])
def test_m2_1_an_outcome_file_not_bound_to_its_manifest_is_refused(tmp_path, monkeypatch, case, why):
    import json
    p, measured, ex, run, man = _ex_world(tmp_path, monkeypatch)
    m = tmp_path / "measurement"
    _bound_folder(m, run, man)
    if case == "unbound":
        j = json.loads((m / "row.manifest.json").read_text(encoding="utf-8"))
        del j["outcomes_sha256"]
        (m / "row.manifest.json").write_text(json.dumps(j), encoding="utf-8")
    elif case == "sha":
        (m / "decoy.tsv").write_text("tests.test_ex::test_a\tpassed\n", encoding="utf-8")
    elif case == "old_report":
        j = json.loads((m / "clean.manifest.json").read_text(encoding="utf-8"))
        j["junit_start"] = j["started"] - 1
        (m / "clean.manifest.json").write_text(json.dumps(j), encoding="utf-8")
    elif case == "no_start":
        j = json.loads((m / "rewrite.manifest.json").read_text(encoding="utf-8"))
        del j["started"]
        (m / "rewrite.manifest.json").write_text(json.dumps(j), encoding="utf-8")
    with pytest.raises(ValueError, match="no exemption written") as e:
        RS.load_measurement(m)
    assert why in str(e.value), str(e.value)


def _junit(path: Path) -> None:
    """A one-test junit report whose testsuite started now (pytest's own form, local time with its offset), a moment
    after the manifest was stamped -- as a real run starts seconds after its stamp (the clock's microsecond rounding
    would otherwise let a report made in the same tick read as earlier)."""
    import time
    from datetime import datetime
    time.sleep(0.05)
    ts = datetime.now().astimezone().isoformat()
    path.write_text(f'<testsuites><testsuite name="pytest" timestamp="{ts}" tests="1">'
                    '<testcase classname="tests.test_ex" name="test_a" time="0.1"/></testsuite></testsuites>',
                    encoding="utf-8")


def test_m2_1_a_reused_folder_with_fresh_manifests_over_old_outcome_files_is_refused(tmp_path):
    """The red team's stale_demo: a measurement folder is reused at a later commit -- fresh manifests, the old
    reports and outcome files left (a re-measure killed before its report was written). `stamp` and `apply` refuse
    the folder; a hand-written fresh manifest is bound to nothing; and binding the old report to a fresh manifest is
    refused, its report having started before the run."""
    import json
    t = tmp_path / "t"
    (t / "docs").mkdir(parents=True)
    (t / "docs" / "a.md").write_text("# a\n", encoding="utf-8")
    _g(t.parent, "init", "-q", "-b", "main", str(t))
    _g(t, "config", "user.email", "t@example.invalid")
    _g(t, "config", "user.name", "t")
    _g(t, "add", "docs")
    _g(t, "commit", "-q", "--no-verify", "-m", "c1")
    m = tmp_path / "measurement"
    m.mkdir()
    RM.stamp(t, m / "clean.manifest.json")                       # the first measurement's clean run ...
    _junit(m / "clean.xml")                                      # ... and its report, written after it started
    assert RM.main(["outcomes", str(m / "clean.xml"), str(m / "clean.tsv"), "--manifest",
                    str(m / "clean.manifest.json")]) == 0
    first = json.loads((m / "clean.manifest.json").read_text(encoding="utf-8"))
    assert first["outcomes_sha256"] and first["junit_start"] >= first["started"]
    with pytest.raises(SystemExit, match="already bound"):       # a manifest is bound once
        RM.bind(m / "clean.manifest.json", m / "clean.xml", m / "clean.tsv")
    (tmp_path / "hand.manifest.json").write_text(json.dumps({"kind": "clean", "commit": first["commit"]}),
                                                 encoding="utf-8")
    with pytest.raises(SystemExit, match="records no start"):    # a manifest written by hand, not by stamp or apply
        RM.bind(tmp_path / "hand.manifest.json", m / "clean.xml", m / "clean.tsv")
    with pytest.raises(SystemExit, match="one folder serves one measurement"):
        RM.stamp(t, m / "clean.manifest.json")                   # the folder reused: refused
    (m / "clean.manifest.json").unlink()                         # a fresh manifest by hand, the old files kept
    with pytest.raises(SystemExit, match="one folder serves one measurement"):
        RM.stamp(t, m / "clean.manifest.json")                   # the old report and outcome file still refuse it
    (m / "clean.tsv").unlink()
    (m / "clean.xml").rename(tmp_path / "old.xml")
    RM.stamp(t, m / "clean.manifest.json")                       # a fresh run's manifest, now ...
    (tmp_path / "old.xml").rename(m / "clean.xml")               # ... and the old report put back as if it were its
    with pytest.raises(SystemExit, match="started before its manifest's run"):
        RM.main(["outcomes", str(m / "clean.xml"), str(m / "clean.tsv"), "--manifest",
                 str(m / "clean.manifest.json")])
    with pytest.raises(SystemExit, match="one folder serves one measurement"):
        RM.main(["outcomes", str(m / "clean.xml"), str(m / "clean.tsv"), "--manifest",
                 str(m / "clean.manifest.json")])                # its outcome file was written: not again


def test_m2_2_a_reader_two_imports_away_voids_the_line_in_the_guard_itself(tmp_path, monkeypatch):
    """m2-2: `test_ex` imports `extended/a.py`, which imports `extended/b.py` (outside the direct digest, naming no
    record). Once exempt, an edit making `b.py` read the real log -- or import a records reader of the package --
    must make the guard (`missing`, `exempt_problems`), not only the writer, name the module again."""
    p, measured, ex, run, man = _ex_world(tmp_path, monkeypatch)
    (tmp_path / "extended").mkdir()
    (tmp_path / "extended" / "a.py").write_text("from extended import b\n", encoding="utf-8")
    b = tmp_path / "extended" / "b.py"
    b.write_text("X = 1\n", encoding="utf-8")
    (tmp_path / "extended" / "report.py").write_text("Y = 2\n", encoding="utf-8")
    p.write_text("from extended import a\n" + EX_BODY, encoding="utf-8")
    _g(tmp_path, "add", "tests", "extended")
    _g(tmp_path, "commit", "-q", "--no-verify", "-m", "reach")
    c = _g(tmp_path, "rev-parse", "HEAD").strip()
    man = {k: {**v, "commit": c} for k, v in man.items()}
    RS._parse.cache_clear()
    _write({"tests/test_ex.py": "x"}, {k: dict(run) for k in RS.EXEMPT_KINDS}, dict(run), ex, measured, man)
    RS._parse.cache_clear()
    tests = tmp_path / "tests"
    assert "extended/b.py" not in RS.digest_files(p) and "extended/b.py" in RS.reach(p)
    mine = lambda: [x for x in RS.exempt_problems(tests, measured, ex) if x.startswith("tests/test_ex.py")]  # noqa
    assert RS.missing(tests, measured, ex) == [] and mine() == []
    b.write_text('from pathlib import Path\nTEXT = (Path(".") / "DECISIONS.md").read_text()\n', encoding="utf-8")
    RS._parse.cache_clear()
    assert "extended/b.py" in RS.digest_files(p)                 # the record read joins the digest ...
    assert RS.missing(tests, measured, ex) == ["tests/test_ex.py"]                # ... and the guard names it
    assert len(mine()) == 1 and "changed since" in mine()[0], mine()
    b.write_text("from extended import report\n", encoding="utf-8")  # a named records reader two imports away
    RS._parse.cache_clear()
    assert RS.reached_readers(p) == ["extended/report.py"]
    assert "extended/b.py" in RS.digest_files(p)                 # importing a reader is a record reach by the scan's
    assert RS.missing(tests, measured, ex) == ["tests/test_ex.py"]   # rules: the guard names it (and the reach check
    assert len(mine()) == 1 and "changed since" in mine()[0], mine()  # alone, the next test)


def test_m2_2_a_named_reader_reached_voids_a_line_whose_digest_still_holds(tmp_path, monkeypatch):
    """The guard's own reader check, apart from the digest: a line whose digest is current but whose module reaches
    one of the four named readers is refused by `required` and `exempt_problems`."""
    p, measured, ex, run, man = _ex_world(tmp_path, monkeypatch)
    (tmp_path / "extended").mkdir()
    (tmp_path / "extended" / "a.py").write_text("from extended import report\n", encoding="utf-8")
    (tmp_path / "extended" / "report.py").write_text("Y = 2\n", encoding="utf-8")
    p.write_text("from extended import a\n" + EX_BODY.replace(
        "pytestmark = pytest.mark.records  # Q-240: reads a records file (scripts/records_scan.py)\n", ""),
        encoding="utf-8")
    RS._parse.cache_clear()
    ex.write_text(f"tests/test_ex.py\t{RS.digest(p)}\ta line made by hand for the test\n", encoding="utf-8")
    tests = tmp_path / "tests"
    assert RS.missing(tests, measured, ex) == ["tests/test_ex.py"]
    assert RS.exempt_problems(tests, measured, ex) == [
        "tests/test_ex.py: it reaches a records reader of the package (extended/report.py): mark it and drop the line"]


def test_collect_ids_reads_the_fast_tier_ids_in_the_outcomes_form(tmp_path, monkeypatch):
    monkeypatch.setattr(RS, "ROOT", tmp_path)
    _module(tmp_path, "test_col.py", "import pytest\n\n\nclass TestK:\n    def test_a(self):\n        pass\n\n\n"
            "@pytest.mark.parametrize('x', ['a::b'])\ndef test_p(x):\n    pass\n\n\n"
            "@pytest.mark.slow\ndef test_slow():\n    pass\n")
    (tmp_path / "pytest.ini").write_text("[pytest]\nmarkers =\n    slow: s\n    heavy: h\n", encoding="utf-8")
    got = RS.collect_ids(["tests/test_col.py"])
    assert got == {"tests/test_col.py": ["tests.test_col.TestK::test_a", "tests.test_col::test_p[a::b]"]}


def test_the_stamp_and_apply_manifests_name_head(tmp_path):
    t = tmp_path / "t"
    (t / "docs").mkdir(parents=True)
    (t / "docs" / "a.md").write_text("# a\n\n| x | y |\n|---|---|\n| 1 | 2 |\n", encoding="utf-8")
    _g(t.parent, "init", "-q", "-b", "main", str(t))
    _g(t, "config", "user.email", "t@example.invalid")
    _g(t, "config", "user.name", "t")
    _g(t, "add", "docs")
    _g(t, "commit", "-q", "--no-verify", "-m", "c")
    head = _g(t, "rev-parse", "HEAD").strip()
    s = RM.stamp(t, tmp_path / "clean.manifest.json")
    assert s["kind"] == "clean" and s["commit"] == head and s["status_before"] == ""
    a = RM.apply(t, "row", tmp_path / "row.manifest.json")
    assert a["commit"] == head and a["kind"] == "row"
    with pytest.raises(SystemExit):
        RM.stamp(t, tmp_path / "x.json")                                   # the tree is mutated: refused
    RM.restore(t, tmp_path / "row.manifest.json")
    assert RM.junit_id("tests/test_x.py::K::t[a::b]") == "tests.test_x.K::t[a::b]"


def test_q270s_measured_module_stays_marked_and_no_exemption_names_a_measured_module():
    """Q-270's re-measure: test_mac_packages.py reads docs/OPERATOR_SETUP.md (it failed under the decoy and the
    rewrite), so it is measured; and no exemption line names a measured module."""
    assert "tests/test_mac_packages.py" in RS.measured()
    assert RS.has_marker(ROOT / "tests" / "test_mac_packages.py")
    assert not set(RS.exempt()) & set(RS.measured())


# ------------------------------------------------------------------------------------------------ Q-293: the gated kinds

def _gated(man: dict) -> dict:
    """The measurement's manifests as the gated three (the two gated kinds and the clean run) at the same commit."""
    c = man["clean"]["commit"]
    return {k: {"kind": k, "commit": c, "status_before": ""} for k in RS.GATED_MEASUREMENT_RUNS}


def test_q293_the_writer_exempts_on_an_unchanged_gated_measurement_and_tags_the_line(tmp_path, monkeypatch):
    p, measured, ex, run, man = _ex_world(tmp_path, monkeypatch)
    runs = {k: dict(run) for k in RS.GATED_EXEMPT_KINDS}
    done = _write({"tests/test_ex.py": "unchanged behind the gate"}, runs, dict(run), ex, measured, _gated(man))
    RS._parse.cache_clear()
    assert not RS.has_marker(p)
    assert done == [f"tests/test_ex.py\t{RS.digest(p)}\tgated: unchanged behind the gate"]
    assert RS.missing(tmp_path / "tests", measured, ex) == []
    assert "Q-293" in ex.read_text(encoding="utf-8")                        # the header names the gated lines


@pytest.mark.parametrize("case,why", [
    ("changed_gated_row", "changed under the measurement: tests.test_ex::test_b"),
    ("changed_gated_rewrite", "changed under the measurement: tests.test_ex::test_a"),
    ("one_gated_kind", "the measurement must hold the three kinds"),
    ("mixed_kinds", "the measurement must hold the three kinds"),
    ("ungated_manifests", "the outcome files and the manifests are of different measurements"),
    ("gated_commit_differs", "the three runs' commits differ"),
    ("gated_no_clean", "or the gated three"),
    ("always", "always in the records tier"),
])
def test_q293_the_gated_writer_refuses_and_writes_nothing(tmp_path, monkeypatch, case, why):
    p, measured, ex, run, man = _ex_world(tmp_path, monkeypatch)
    runs = {k: dict(run) for k in RS.GATED_EXEMPT_KINDS}
    gman, rel = _gated(man), "tests/test_ex.py"
    if case == "changed_gated_row":
        runs["gated-row"]["tests.test_ex::test_b"] = "failed"
    elif case == "changed_gated_rewrite":
        runs["gated-rewrite"]["tests.test_ex::test_a"] = "skipped"
    elif case == "one_gated_kind":
        del runs["gated-rewrite"]
    elif case == "mixed_kinds":
        runs["row"] = dict(run)
    elif case == "ungated_manifests":
        gman = man
    elif case == "gated_commit_differs":
        gman["gated-row"] = {**gman["gated-row"], "commit": "0" * 40}
    elif case == "gated_no_clean":
        del gman["clean"]
    elif case == "always":
        q = _module(tmp_path, "test_reader_planted.py", EX_BODY)
        _g(tmp_path, "add", "tests")
        _g(tmp_path, "commit", "-q", "--no-verify", "-m", "a reader")
        c = _g(tmp_path, "rev-parse", "HEAD").strip()
        gman = {k: {**v, "commit": c} for k, v in gman.items()}
        RS._parse.cache_clear()
        RS._at_commit.cache_clear()
        rel, p = "tests/test_reader_planted.py", q
        for k in list(runs) + ["clean"]:
            target = runs[k] if k != "clean" else run
            target.update({"tests.test_reader_planted::test_a": "passed", "tests.test_reader_planted::test_b": "passed"})
    before, src = ex.read_bytes(), p.read_bytes()
    collected = {**{k: list(v) for k, v in EX_IDS.items()},
                 "tests/test_reader_planted.py": ["tests.test_reader_planted::test_a",
                                                  "tests.test_reader_planted::test_b"]}
    with pytest.raises(ValueError, match="no exemption written") as e:
        RS.write_exemptions({rel: "a reason"}, runs, dict(run), ex, measured, manifests=gman, collected=collected)
    assert why in str(e.value), str(e.value)
    assert ex.read_bytes() == before and p.read_bytes() == src


def test_q293_the_always_modules_are_required_and_never_exempt(tmp_path, monkeypatch):
    """The reader, the identity tokens, the seed guards and the declarations' pins stay in the records tier whatever a
    measurement says: required with no scan reason, and an exemption line for one is a problem."""
    monkeypatch.setattr(RS, "ROOT", tmp_path)
    monkeypatch.setattr(RS, "TESTS", tmp_path / "tests")
    for name in ("test_reader_x.py", "test_identity_tokens.py", "test_seed_derivation_guard.py",
                 "test_declarations_fixed.py", "test_seed_literal_boundary.py", "test_plain.py"):
        _module(tmp_path, name, "def test_a():\n    assert 1\n")
    RS._parse.cache_clear()
    measured, ex = tmp_path / "measured.txt", tmp_path / "exempt.txt"
    measured.write_text("# none\n", encoding="utf-8")
    ex.write_text(f"tests/test_reader_x.py\t{RS.digest(tmp_path / 'tests' / 'test_reader_x.py')}\tx\n",
                  encoding="utf-8")
    req = RS.required(tmp_path / "tests", measured, ex)
    assert sorted(req) == ["tests/test_declarations_fixed.py", "tests/test_identity_tokens.py",
                           "tests/test_reader_x.py", "tests/test_seed_derivation_guard.py",
                           "tests/test_seed_literal_boundary.py"]
    assert any("always in the records tier" in x for x in RS.exempt_problems(tmp_path / "tests", measured, ex))
    monkeypatch.undo()
    RS._parse.cache_clear()
    assert set(RS.always()) >= {"tests/test_reader.py", "tests/test_reader_heldout.py", "tests/test_identity_tokens.py",
                                "tests/test_declarations_fixed.py", "tests/test_seed_derivation_guard.py"}   # this tree


def _gated_folder(m: Path, run: dict, man: dict) -> None:
    import hashlib
    import json
    m.mkdir(exist_ok=True)
    for k in RS.GATED_MEASUREMENT_RUNS:
        tsv = m / f"{k}.tsv"
        tsv.write_text("".join(f"{t}\t{o}\n" for t, o in run.items()), encoding="utf-8")
        bound = {**man[k], "started": 1000.0, "junit_start": 1001.0,
                 "outcomes_sha256": hashlib.sha256(tsv.read_bytes()).hexdigest()}
        (m / f"{k}.manifest.json").write_text(json.dumps(bound), encoding="utf-8")


def test_q293_a_gated_folder_loads_and_a_folder_of_both_measurements_is_refused(tmp_path, monkeypatch):
    p, measured, ex, run, man = _ex_world(tmp_path, monkeypatch)
    m = tmp_path / "gated"
    _gated_folder(m, run, _gated(man))
    runs, clean, mans = RS.load_measurement(m)
    assert sorted(runs) == sorted(RS.GATED_EXEMPT_KINDS) and clean == run and sorted(mans) == sorted(
        RS.GATED_MEASUREMENT_RUNS)
    (m / "decoy.tsv").write_text("x\tpassed\n", encoding="utf-8")
    with pytest.raises(ValueError, match="both the gated and the ungated"):
        RS.load_measurement(m)


def test_q293_the_plan_sorts_every_marked_module(tmp_path, monkeypatch):
    """`plan`: a module changed under a gated kind goes to the measured list; an unchanged one the scan names is an
    exemption candidate; an unchanged one it does not name is unmarked; a marked module no kind ran is left alone; an
    always module is kept."""
    p, measured, ex, run, man = _ex_world(tmp_path, monkeypatch)
    _module(tmp_path, "test_changes.py", EX_BODY)
    _module(tmp_path, "test_silent.py", "import pytest\npytestmark = pytest.mark.records\n\ndef test_a():\n    pass\n")
    _module(tmp_path, "test_notrun.py", "import pytest\npytestmark = pytest.mark.records\n\ndef test_a():\n    pass\n")
    _module(tmp_path, "test_reader_y.py", EX_BODY)
    RS._parse.cache_clear()
    run2 = {**run, "tests.test_changes::test_a": "passed", "tests.test_silent::test_a": "passed",
            "tests.test_reader_y::test_a": "passed", "tests.test_notrun::test_a": "passed"}
    kinds = {k: {t: o for t, o in run2.items() if "notrun" not in t} for k in RS.GATED_EXEMPT_KINDS}
    kinds["gated-rewrite"]["tests.test_changes::test_a"] = "failed"
    m = tmp_path / "gated"
    m.mkdir()
    import hashlib
    import json
    for k in RS.GATED_MEASUREMENT_RUNS:
        tsv = m / f"{k}.tsv"
        rows = run2 if k == "clean" else kinds[k]
        tsv.write_text("".join(f"{t}\t{o}\n" for t, o in rows.items()), encoding="utf-8")
        bound = {**_gated(man)[k], "started": 1000.0, "junit_start": 1001.0,
                 "outcomes_sha256": hashlib.sha256(tsv.read_bytes()).hexdigest()}
        (m / f"{k}.manifest.json").write_text(json.dumps(bound), encoding="utf-8")
    res = RS.plan(m, tmp_path / "tests")
    assert res == {"changed": ["tests/test_changes.py"], "exempt": ["tests/test_ex.py"],
                   "unmark": ["tests/test_silent.py"], "always": ["tests/test_reader_y.py"],
                   "unrun": ["tests/test_notrun.py"]}, res
