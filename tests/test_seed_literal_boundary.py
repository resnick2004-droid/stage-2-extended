"""Q-218 (E-290 (7)): the seed scans exclude a match only when it is part of a decimal number (`extended/seed_literal.py`).

`tests/test_family_o_runner.py::test_t11` matched a family seed's digits inside a decimal value of H4-B's result files.
Every whole-tree seed scan that reads data files now confirms each candidate on its text with `extended.seed_literal`:
a match is excluded only when a digit is adjacent, `digit.` is immediately before it or `.digit` immediately after.

* **The helper**, on each family's own seeds: the positive controls (a seed followed by a sentence's full stop, a comma,
  a quote, a bracket or the end of a line; preceded by `=`, a space, `:` or `-`) match; the negative controls
  (`0.<seed>1`, `3<seed>.5`, and the word-bounded scans' own decimal false positives `0.<seed>` and `<seed>.5`) do not;
  the word-bounded form keeps the old word boundary; a streamed file gives the whole text's answer at every chunk edge.
* **Each changed scan**, run on a planted tree (a temporary git repository; the scans' code unchanged but for the
  folder it is pointed at): one file per control, each holding the scan's own seed -- built by that file's or its
  family's seed-derivation helper, never typed here. Every positive file is reported, no negative file is.

`tests/seed_scan_mutants.py` reverts each scan to its old matching (and over-excludes the full stop in the helper);
each mutant fails a test here.
"""
from __future__ import annotations

import importlib.util
import io
import subprocess
import sys
from pathlib import Path

import pytest

from extended import git_env as GIT_ENV
from extended import seed_literal as SL

pytestmark = pytest.mark.records  # Q-240: reads a records file (scripts/records_scan.py)

ROOT = Path(__file__).resolve().parent.parent
TESTS = ROOT / "tests"

#: the positive controls: each must be reported. `{s}` is the seed; a name ending `_eof` is written without a newline
POSITIVE = {
    "full_stop": "the seed is {s}. Then more",
    "full_stop_eol": "the seed is {s}.",
    "full_stop_eof": "the seed is {s}.",
    "comma": "seeds {s}, and more",
    "dquote": 'the seed "{s}" here',
    "squote": "the seed '{s}' here",
    "paren": "a seed ({s}) here",
    "bracket": "seeds [{s}] here",
    "brace": '{"seed": {s}}',
    "eol": "the seed {s}",
    "eof": "the seed {s}",
    "equals": "SEED={s}",
    "space": "seed {s} here",
    "colon": "seed:{s}",
    "dash": "a range -{s} here",
    "word_stop_before": "see v.{s} here",
}
#: the negative controls: each is part of a decimal number and must not be reported
NEGATIVE = {
    "frac_digit_after": "x = 0.{s}1",
    "int_then_frac": "x = 3{s}.5",
    "frac_end": "x = 0.{s}",
    "frac_end_comma": "1.5,0.{s},2",
    "int_part": "x = {s}.5",
    "digit_before": "x = 1{s}",
    "digit_after": "x = {s}7",
}


def _line(shape: str, seed: int) -> str:
    return shape.replace("{s}", str(seed))


def _load(name: str):
    """A test module of tests/ loaded under a private name (its code unchanged), for its scan helpers."""
    spec = importlib.util.spec_from_file_location(f"_q218_{name}", TESTS / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = mod
    spec.loader.exec_module(mod)
    return mod


def _git(repo: Path, *args: str) -> str:
    hooks = repo.parent / f"{repo.name}_no_hooks"
    hooks.mkdir(exist_ok=True)
    return subprocess.run(["git", "-C", str(repo), "-c", "user.name=t", "-c", "user.email=t@t", "-c",
                           "commit.gpgsign=false", "-c", f"core.hooksPath={hooks}", *args], env=GIT_ENV.clean_env(),
                          capture_output=True, text=True, check=True, timeout=120).stdout


def _plant(base: Path, seed: int, *, git: bool = True, commit: bool = False) -> dict[str, Path]:
    """One file per control under base/plant/ (`pos_<name>.json`, `neg_<name>.json`); a git repository when `git`,
    every file added (and committed when `commit`)."""
    base.mkdir(parents=True, exist_ok=True)
    if git:
        _git(base, "init", "-q", "-b", "main")
    (base / "plant").mkdir()
    files = {}
    for kind, shapes in (("pos", POSITIVE), ("neg", NEGATIVE)):
        for name, shape in shapes.items():
            p = base / "plant" / f"{kind}_{name}.json"
            p.write_bytes((_line(shape, seed) + ("" if name.endswith("_eof") else "\n")).encode("utf-8"))
            files[p.name] = p
    if git:
        _git(base, "add", "-A")
        if commit:
            _git(base, "commit", "-q", "-m", "planted")
    return files


def _names(paths) -> set[str]:
    return {Path(str(p).replace("\\", "/").split(":")[0].split(" (")[0]).name for p in paths}


POS = {f"pos_{n}.json" for n in POSITIVE}
NEG = {f"neg_{n}.json" for n in NEGATIVE}


def _check(found: set[str]) -> None:
    assert found & NEG == set(), f"a decimal's digits reported as a seed: {sorted(found & NEG)}"
    assert POS <= found, f"a seed not reported: {sorted(POS - found)}"


# ------------------------------------------------------------------------------------------------ the helper


@pytest.fixture(scope="module")
def fo_seed() -> int:
    from extended import opening_stats as ST            # family O's own seeds (section 16)
    return int(ST.SEEDS[5])


@pytest.mark.parametrize("word", [False, True])
@pytest.mark.parametrize("name", sorted(POSITIVE))
def test_each_positive_control_matches(fo_seed, name, word):
    core = SL.alternation([fo_seed])
    text = _line(POSITIVE[name], fo_seed) + ("" if name.endswith("_eof") else "\n")
    assert SL.holds(text, core, word=word)
    assert SL.holds(text.encode(), core, word=word)


@pytest.mark.parametrize("word", [False, True])
@pytest.mark.parametrize("name", sorted(NEGATIVE))
def test_each_negative_control_does_not_match(fo_seed, name, word):
    core = SL.alternation([fo_seed])
    text = _line(NEGATIVE[name], fo_seed) + "\n"
    assert not SL.holds(text, core, word=word)
    assert not SL.holds(text.encode(), core, word=word)


def test_the_word_bounded_form_keeps_the_old_word_boundary_and_the_substring_form_does_not(fo_seed):
    core = SL.alternation([fo_seed])
    for text in (f"x{fo_seed}", f"{fo_seed}abc", f"SEED_{fo_seed}"):
        assert not SL.holds(text, core, word=True), text           # git's -w / \b: a word character adjacent
        assert SL.holds(text, core, word=False), text              # a substring scan's match, not a decimal's


def test_a_decimal_beside_a_seed_does_not_hide_it(fo_seed):
    core = SL.alternation([fo_seed])
    for text in (f"0.{fo_seed}1 and {fo_seed}.", f"{fo_seed}.5,{fo_seed}", f"3.{fo_seed} ({fo_seed})"):
        assert SL.holds(text, core) and SL.holds(text, core, word=True), text


@pytest.mark.parametrize("chunk", [3, 5, 8, 9, 13, 64])
def test_a_streamed_file_gives_the_whole_texts_answer_at_every_chunk_edge(fo_seed, chunk):
    core = SL.alternation([fo_seed])
    shapes = [*POSITIVE.values(), *NEGATIVE.values()]
    for shape in shapes:
        for pad in range(0, 24):
            data = (b"#" * pad) + _line(shape, fo_seed).encode() + b"\n"
            for word in (False, True):
                want = SL.holds(data, core, word=word)
                assert SL.stream_holds(io.BytesIO(data), core, word=word, chunk=chunk) is want, (shape, pad, word)


def test_file_holds_and_blob_holds(tmp_path, fo_seed):
    files = _plant(tmp_path / "r", fo_seed, commit=True)
    core = SL.alternation([fo_seed])
    for name, p in files.items():
        want = name in POS
        assert SL.file_holds(p, core) is want, name
        assert SL.blob_holds(tmp_path / "r", "refs/heads/main", f"plant/{name}", core, word=True) is want, name
    assert SL.file_holds(tmp_path / "absent.txt", core) is False
    with pytest.raises(RuntimeError, match="git show"):
        SL.blob_holds(tmp_path / "r", "refs/heads/main", "plant/absent.json", core)


def test_grep_line_holds_reads_the_text_only(fo_seed):
    core = SL.alternation([fo_seed])
    assert SL.grep_line_holds(f"a/{fo_seed}.json:3:x = 0.{fo_seed}", core, word=True) is False   # the path's digits
    assert SL.grep_line_holds(f"a.json:3:seed {fo_seed}.", core, word=True) is True
    assert SL.grep_line_holds(f"refs/heads/m:a.json:3:seed {fo_seed}", core, word=True, fields=3) is True


# ------------------------------------------------------------------------------------------------ each scan


def test_family_o_t11(tmp_path, fo_seed):
    FO = _load("test_family_o_runner")
    _plant(tmp_path / "r", fo_seed)
    _check(_names(FO.t11_strays(tmp_path / "r")))


def test_family_o_t11_untracked(tmp_path, fo_seed):
    FO = _load("test_family_o_runner")
    files = _plant(tmp_path / "r", fo_seed, git=False)
    _git(tmp_path / "r", "init", "-q", "-b", "main")
    assert files
    _check(_names(FO.t11_strays(tmp_path / "r")))


@pytest.mark.parametrize("name", ["test_bon_draft", "test_rd05_draft", "test_rl3_draft", "test_three_way_design"])
def test_the_line_and_working_scans(tmp_path, name):
    M = _load(name)
    seed = M.SEED_BLOCK[3]
    _plant(tmp_path / "r", seed)
    _check(_names(M._git_hits(tmp_path / "r")))
    _check(_names(M._working_hits(tmp_path / "r")))


def test_h4_draft_scans(tmp_path):
    M = _load("test_h4_draft")
    _plant(tmp_path / "r", M.H4_BLOCK[7])
    _check(_names(M._git_hits(tmp_path / "r")))
    _check(_names(M._working_hits(tmp_path / "r")))


def test_h4_draft_file_hit_across_chunks(tmp_path):
    M = _load("test_h4_draft")
    seed = M.H4_BLOCK[7]
    for kind, shapes in (("pos", POSITIVE), ("neg", NEGATIVE)):
        for name, shape in shapes.items():
            for pad in (0, 3, 7, 11):
                p = tmp_path / f"{kind}_{name}_{pad}.txt"
                p.write_bytes(b"#" * pad + _line(shape, seed).encode() + b"\n")
                assert M._file_hit(p, chunk=8) is (kind == "pos"), (name, pad)


def test_breakeven_fidelity_2_scan(tmp_path):
    M = _load("test_breakeven_fidelity_2")
    _plant(tmp_path / "r", M.BR.SEED_BLOCK[2])
    _check(_names(M._tracked_with_block(tmp_path / "r")))


def test_early_look_scan(tmp_path):
    M = _load("test_early_look")
    _plant(tmp_path / "r", M.EL.SEED_BLOCK[1], commit=True)
    got = M._strays(tmp_path / "r")
    work = _names(g for g in got if g.endswith("(working tree)"))
    ref = _names(g for g in got if g.endswith("(refs/heads/main)"))
    _check(work)
    _check(ref)


def test_q126_draft_scan(tmp_path):
    M = _load("test_q126_draft")
    _plant(tmp_path / "r", M.SEEDS[0], commit=True)
    got = M._block_strays(tmp_path / "r")
    work = {Path(g.split(": ", 1)[1]).name for g in got if g.startswith("working tree: ")}
    ref = {Path(g.split(": ", 1)[1]).name for g in got if g.startswith("refs/heads/main: ")}
    _check(work)
    _check(ref)


def test_p14_validation_scan(tmp_path):
    M = _load("test_p14_validation")
    _plant(tmp_path / "r", int(M.SEEDS[1]))
    _check(_names(M._q18_found(tmp_path / "r")))


def test_p14_validation_b_scan(tmp_path):
    M = _load("test_p14_validation_b")
    _plant(tmp_path / "r", int(M.SEED))
    _check(_names(M._q18b_found(tmp_path / "r")))


@pytest.mark.parametrize("name", ["test_pp_draft", "test_rd_firms_draft"])
def test_the_per_seed_occurrence_scans(tmp_path, monkeypatch, name):
    M = _load(name)
    seed = M.SEED_BLOCK[0]
    files = _plant(tmp_path / "r", seed, git=False)
    monkeypatch.setattr(M, "ROOT", tmp_path / "r")
    _check(_names(M._occurrences(seed, list(files.values()))))


@pytest.mark.parametrize("name", ["test_rd_firms_draft", "test_rd03_draft", "test_rd04_draft"])
def test_the_one_pass_occurrence_scans(tmp_path, monkeypatch, name):
    M = _load(name)
    seed = M.SEED_BLOCK[1]
    files = _plant(tmp_path / "r", seed, git=False)
    monkeypatch.setattr(M, "ROOT", tmp_path / "r")
    got = M._occurrences_of((seed, M.SEED_BLOCK[2]), list(files.values()))
    _check(_names(got[seed]))
    assert got[M.SEED_BLOCK[2]] == []


# ------------------------------------------------------------------------------------------------ Q-266: one dialect
#
# The Mac's first parity run: H4's and F-13's `_git_hits` found no planted seed there (and so their scans of this tree
# could not fail), because each handed git `\b(...)\b` under -E: git for Windows reads it with its own GNU regex,
# macOS git with the system's POSIX one, where `\b` is no word boundary. `-w` already bounds the words, in git itself.
# Every pattern these scans give git is plain POSIX ERE -- no backslash escape at all; the old pattern is refused.

#: a GNU or Perl escape POSIX ERE does not define (`\b`, `\w`, `\s`, `\d`, `\<`, `\>`, ...); `\.`-style literals are fine
_GNU_ESCAPE = __import__("re").compile(r"\\[bBwWsSdD<>`']")


def _grep_patterns(mod, repo: Path) -> list[str]:
    seen: list[list[str]] = []

    class _Out:
        stdout = ""

    def record(*args, **kw):
        seen.append(list(args))
        return _Out()

    real = mod._git
    mod._git = record
    try:
        mod._git_hits(repo)
    finally:
        mod._git = real
    return [a[a.index("-IlwE") + 1] for a in seen if a and a[0] == "grep"]


@pytest.mark.parametrize("name", ["test_h4_draft", "test_f13_draft"])
def test_the_git_patterns_are_posix_ere(tmp_path, name):
    M = _load(name)
    pats = _grep_patterns(M, tmp_path)
    assert len(pats) == 1 and pats[0].startswith("(") and "|" in pats[0], pats
    assert not _GNU_ESCAPE.search(pats[0]), pats                       # one dialect on every platform
    assert _GNU_ESCAPE.search(M._BLOCK_RE)                              # the control: the old pattern is caught
    assert pats[0] == M._BLOCK_RE.replace(r"\b", "")                   # the same alternation, unbounded by regex
