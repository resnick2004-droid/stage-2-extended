"""Q-285 (E-374 (5)): the draft tier's selection (`scripts/draft_tier.py`) and its declared ties (`tests/draft_ties.txt`).

The hook (`scripts/pre-commit`, THE DRAFT TIER, tested by `tests/test_draft_tier.py`) decides that a commit is draft-only;
this script names what it then runs. This module is one of the draft tier's own guards (`draft_tier.GUARDS`), so a
draft-tier commit checks the ties it was decided by. It holds:

- **the ties**: every line of `tests/draft_ties.txt` well formed (`<prereg/DRAFT_*.md> TAB <tests/test_*.py>`, no
  subfolder), declared once, its files present, each test naming its draft; a malformed line refused;
- **the selection** for F-13's draft and its test, on this tree: every guard, every reader test, every preflight target,
  the declared test, and the readers -- with planted controls (modules that name the draft in code are in; a module that
  does not is out) -- each file once, fewer than half the suite's files;
- **the refusals**: a path that is not a draft or a test, a test alone, a draft with no declared test, an untied test;
- **the readers' rule on code, not prose**: the generic draft patterns (a `DRAFT_` glob, format or prefix; a glob,
  listing or walk of prereg/ that can match a draft) hit, a family-id glob and a format-field glob do not, and a
  docstring or comment never counts.

Light: reads the tree's files (the selection walks every test module's imports, about forty seconds, once).
"""
from __future__ import annotations

import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
SCRIPTS = ROOT / "scripts"
sys.path.insert(0, str(SCRIPTS))

import draft_tier as D  # noqa: E402

F13, F13_TEST = "prereg/DRAFT_F-13_topstep_survey.md", "tests/test_f13_draft.py"


def test_every_declared_tie_is_well_formed_present_and_names_its_draft():
    pairs = D.ties(ROOT)
    assert pairs, "no tie declared"
    assert len(set(pairs)) == len(pairs), "a tie declared twice"
    for d, t in pairs:
        assert (ROOT / d).is_file(), f"{d}: no such draft"
        assert (ROOT / t).is_file(), f"{t}: no such test"
        assert Path(d).name in (ROOT / t).read_text(encoding="utf-8"), f"{t} does not name {d}"


@pytest.mark.parametrize("line", ["prereg/F-13_x.md\ttests/test_f13_draft.py", "prereg/DRAFT_x.md tests/test_x.py",
                                  "prereg/DRAFT_x.md\ttests/sub/test_x.py", "prereg/DRAFT_a/b.md\ttests/test_x.py",
                                  "prereg/DRAFT_x.md\ttests/conftest.py", "prereg/DRAFT_x.md\ttests/test_x.py\textra"])
def test_a_malformed_ties_line_is_refused(line):
    with pytest.raises(D.Refused):
        D.read_ties(line + "\n")


@pytest.fixture(scope="module")
def f13_selection() -> list[str]:
    return D.selection([F13, F13_TEST])


def test_the_selection_holds_the_guards_the_preflight_the_tests_and_the_readers(f13_selection):
    import hook_preflight as HP

    sel = f13_selection
    assert len(sel) == len(set(sel))
    for g in D.GUARDS:
        assert g in sel, g
    assert {f"tests/{p.name}" for p in (ROOT / "tests").glob(D.READER_GLOB)} <= set(sel)
    for t in HP.targets(ROOT):
        assert t in sel or t.split("::")[0] in sel, t          # a declared node runs as itself, or with its file
    assert F13_TEST in sel
    # planted controls of the readers' rule: a module naming the draft in code is in, one that does not is out
    assert "tests/test_bypath_loads.py" in sel and "tests/test_q264_round6.py" in sel
    assert "tests/test_walker_mirror.py" not in sel and "tests/test_fasttier_outcomes.py" not in sel


def test_the_selection_is_much_smaller_than_the_suite(f13_selection):
    sel = f13_selection
    assert len(sel) < len(list((ROOT / "tests").glob("test_*.py"))) / 2


@pytest.mark.parametrize("paths,why", [
    ([F13, "code.py"], "neither"), ([F13_TEST], "no draft"), (["prereg/DRAFT_F-02_resting_levels.md"], "no declared"),
    ([F13, "tests/test_walker_mirror.py"], "not a declared test"),
])
def test_the_selection_refuses_what_the_hook_refuses(paths, why):
    with pytest.raises(D.Refused, match=why):
        D.selection(paths)


def test_the_run_refuses_with_exit_4_and_names_why(capsys):
    assert D.run([F13, "code.py"], "not slow and not heavy") == D.EXIT_BAD_ARGS
    assert "REFUSED" in capsys.readouterr().out


@pytest.mark.parametrize("src,hit", [
    ('X = (ROOT / "prereg").glob("*")\n', True),
    ('X = PREREG.glob("DRAFT_*")\n', True),
    ('X = f"prereg/DRAFT_{name}"\n', True),
    ('X = "prereg/" + "DRAFT_" + n\n', True),
    ('X = glob.glob(os.path.join(ROOT, "prereg/*"))\n', True),   # no `.glob("<literal>")`: the template tests read those
    ('X = (ROOT / "prereg").iterdir()\n', True),
    ('X = (ROOT / "prereg").glob("F-*")\n', False),
    ('X = repo.glob(f"prereg/{s}_*")\n', False),
    ('X = (ROOT / "tests").glob("*.py")\n', False),
    ('"""A docstring naming prereg/* and DRAFT_*."""\nX = 1  # a comment: prereg/*\n', False),
])
def test_the_generic_draft_pattern_on_code_not_prose(src, hit):
    assert bool(D.GENERIC.search(D.code_text(src))) is hit


def test_a_name_in_prose_is_not_a_read_and_in_a_constant_is():
    name = Path(F13).name
    assert name not in D.code_text(f'"""Reads {name}."""\n# {name}\nX = 1\n')
    assert name in D.code_text(f'X = "{name}"\n')
    assert D.code_text("def (:\n") == "def (:\n"                              # unparsable: the whole text
