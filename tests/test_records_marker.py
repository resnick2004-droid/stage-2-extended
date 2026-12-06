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


def _ex_world(tmp_path, monkeypatch):
    monkeypatch.setattr(RS, "ROOT", tmp_path)
    monkeypatch.setattr(RS, "TESTS", tmp_path / "tests")
    p = _module(tmp_path, "test_ex.py", EX_BODY)
    _module(tmp_path, "test_other.py", "def test_c():\n    pass\n")
    RS._parse.cache_clear()
    measured, ex = tmp_path / "measured.txt", tmp_path / "exempt.txt"
    measured.write_text("# none\n", encoding="utf-8")
    ex.write_text("# an old header\ntests/test_kept.py\tabc\tkept as it was\n", encoding="utf-8")
    run = {"tests.test_ex::test_a": "passed", "tests.test_ex::test_b": "passed", "tests.test_other::test_c": "passed"}
    return p, measured, ex, run


def test_the_writer_exempts_only_on_an_unchanged_three_kind_measurement_and_computes_the_digest(tmp_path, monkeypatch):
    p, measured, ex, run = _ex_world(tmp_path, monkeypatch)
    runs = {k: dict(run) for k in RS.EXEMPT_KINDS}
    done = RS.write_exemptions({"tests/test_ex.py": "its DECISIONS.md is a tmp tree's"}, runs, dict(run), ex, measured)
    RS._parse.cache_clear()
    assert not RS.has_marker(p)                                            # the marker is taken off ...
    assert done == [f"tests/test_ex.py\t{RS.digest(p)}\tits DECISIONS.md is a tmp tree's"]   # ... then the digest
    assert RS.exempt(ex) == {"tests/test_ex.py": (RS.digest(p), "its DECISIONS.md is a tmp tree's"),
                             "tests/test_kept.py": ("abc", "kept as it was")}
    assert RS.missing(tmp_path / "tests", measured, ex) == []                # the exemption holds in the guard
    compile(p.read_text(encoding="utf-8"), str(p), "exec")


@pytest.mark.parametrize("case,why", [
    ("measured", "measured: never exempt"),
    ("changed_rewrite", "changed under the measurement: tests.test_ex::test_b"),
    ("failed_in_all", "changed under the measurement: tests.test_ex::test_a"),
    ("skipped_in_row", "changed under the measurement: tests.test_ex::test_a"),
    ("absent_from_row", "the row run did not run it"),
    ("absent_from_clean", "the clean run did not run it"),
    ("two_kinds", "the measurement must hold the three kinds"),
    ("not_named", "the scan does not name it"),
    ("no_reason", "no reason given"),
])
def test_the_writer_refuses_and_writes_nothing(tmp_path, monkeypatch, case, why):
    p, measured, ex, run = _ex_world(tmp_path, monkeypatch)
    runs = {k: dict(run) for k in RS.EXEMPT_KINDS}
    clean, rel, reason = dict(run), "tests/test_ex.py", "a reason"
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
    elif case == "absent_from_row":
        runs["row"] = {t: k for t, k in run.items() if not t.startswith("tests.test_ex::")}
    elif case == "absent_from_clean":
        clean = {t: k for t, k in run.items() if not t.startswith("tests.test_ex::")}
    elif case == "two_kinds":
        del runs["rewrite"]
    elif case == "not_named":
        rel = "tests/test_other.py"
    elif case == "no_reason":
        reason = "  "
    before, src = ex.read_bytes(), p.read_bytes()
    with pytest.raises(ValueError, match="no exemption written") as e:
        RS.write_exemptions({rel: reason}, runs, clean, ex, measured)
    assert why in str(e.value), str(e.value)
    assert ex.read_bytes() == before and p.read_bytes() == src             # nothing written, the marker kept


def test_one_refusal_writes_no_line_for_the_others(tmp_path, monkeypatch):
    p, measured, ex, run = _ex_world(tmp_path, monkeypatch)
    runs = {k: dict(run) for k in RS.EXEMPT_KINDS}
    before = ex.read_bytes()
    with pytest.raises(ValueError):
        RS.write_exemptions({"tests/test_ex.py": "ok", "tests/test_gone.py": "no such"}, runs, dict(run), ex, measured)
    assert ex.read_bytes() == before and RS.has_marker(p)


@pytest.mark.parametrize("before,after", [
    ("import pytest\n\npytestmark = pytest.mark.records  # Q-240\n\nX = 1\n", "import pytest\n\n\nX = 1\n"),
    ("import pytest\npytestmark = [pytest.mark.slow, pytest.mark.records]\n", "import pytest\npytestmark = [pytest.mark.slow]\n"),
    ("import pytest\npytestmark = (pytest.mark.records, pytest.mark.heavy)\n",
     "import pytest\npytestmark = [pytest.mark.heavy]\n"),
])
def test_remove_marker_takes_off_only_the_records_mark(tmp_path, before, after):
    for nl in ("\n", "\r\n"):
        p = tmp_path / "test_r.py"
        p.write_bytes(before.replace("\n", nl).encode())                     # bytes: the line ending as given
        RS._parse.cache_clear()
        assert RS.remove_marker(p)
        assert p.read_bytes() == after.replace("\n", nl).encode()
        RS._parse.cache_clear()
        assert not RS.has_marker(p) and not RS.remove_marker(p)            # once only


def test_the_cli_writes_through_the_checks(tmp_path, monkeypatch, capsys):
    p, measured, ex, run = _ex_world(tmp_path, monkeypatch)
    monkeypatch.setattr(RS, "EXEMPT", ex)
    monkeypatch.setattr(RS, "MEASURED", measured)
    tsv = {}
    for k in RS.EXEMPT_KINDS + ("clean",):
        tsv[k] = tmp_path / f"{k}.tsv"
        tsv[k].write_text("".join(f"{t}\t{o}\n" for t, o in run.items()), encoding="utf-8")
    entries = tmp_path / "entries.tsv"
    entries.write_text("# module TAB why\ntests/test_ex.py\tits DECISIONS.md is a tmp tree's\n", encoding="utf-8")
    args = ["--exempt", str(entries)] + [x for k in tsv for x in (f"--{k}", str(tsv[k]))]
    assert RS.main(args) == 0 and "exempt tests/test_ex.py" in capsys.readouterr().out
    assert RS.exempt(ex)["tests/test_ex.py"][0] == RS.digest(p)
    tsv["rewrite"].write_text("tests.test_ex::test_a\terror\ntests.test_ex::test_b\tpassed\n", encoding="utf-8")
    entries.write_text("tests/test_ex.py\tagain\n", encoding="utf-8")
    before = ex.read_bytes()
    assert RS.main(args) == 1 and "REFUSED" in capsys.readouterr().out
    assert ex.read_bytes() == before


def test_q270s_measured_module_stays_marked_and_no_exemption_names_a_measured_module():
    """Q-270's re-measure: test_mac_packages.py reads docs/OPERATOR_SETUP.md (it failed under the decoy and the
    rewrite), so it is measured; and no exemption line names a measured module."""
    assert "tests/test_mac_packages.py" in RS.measured()
    assert RS.has_marker(ROOT / "tests" / "test_mac_packages.py")
    assert not set(RS.exempt()) & set(RS.measured())
