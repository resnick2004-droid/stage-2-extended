"""Q-235: H3-D's declaration draft (`prereg/DRAFT_H3_three_way_deciding.md`), its form checks -- on its own text, on
H3's pinned head and on the seed module (no engine run, no bar, no result file; fast). Modelled on
`tests/test_f13_draft.py`'s form checks.

- **the inputs table** -- every H3-D input H3's pinned head lists (`prereg/H3_three_way.md` l.10-15, at its E-279 pin)
  is a row of section 20's table, in H3's order, each with a source and an earliest point; planted controls;
- **the blanks** -- every `<...>` in the draft is a named blank (`**blank B-n**`) with a name and a source, every blank
  is named in the inputs table, and no id is missing or doubled; planted controls;
- **the seed block** -- section 15's table between its markers: every seed equal to its role's in
  `extended/three_way_seeds.py`, every part within the role's declared parts (`ROLE_USE`), H3's four deciding roles all
  present, no seed of H3's block written anywhere else in the draft, and no other eight-digit dated literal; planted
  controls;
- **the dependence statement** (E-312 (2)) -- present between its markers, citing Q-233's finding;
- **the counts** -- every product and sum written with its number equals it;
- **no held-out read** -- a held-out or confirmation date only in a never-read or refusal sentence; no judged-block read;
- **the draft's status** -- the name a draft's, the pin's name the grammar reads.

This file holds no literal of H3's block: the seeds are read from the seed module.
"""
from __future__ import annotations

import hashlib
import math
import re
from pathlib import Path

import pytest

from extended import three_way_seeds as SEEDS

ROOT = Path(__file__).resolve().parent.parent
DRAFT = ROOT / "prereg" / "DRAFT_H3_three_way_deciding.md"
H3 = ROOT / "prereg" / "H3_three_way.md"
#: H3's LF sha256 as pinned at E-279 (its row; `tests/test_declarations_fixed.py` holds the pin itself)
H3_PIN = "98c5bb94a4f3d0a921c47e683999db0577c65c78c360003ef25072238f5bc2fc"
PIN_NAME = "prereg/H3_three_way_deciding.md"
INPUTS = ("<!-- h3d-inputs: begin -->", "<!-- h3d-inputs: end -->")
SEED_MARKS = ("<!-- h3d-seeds: begin -->", "<!-- h3d-seeds: end -->")
DEPENDENCE = ("<!-- e312-dependence: begin -->", "<!-- e312-dependence: end -->")
#: H3's deciding roles (H3 section 15), which this text must give their draws
DECIDING = ("h3d_histories", "h3d_coins", "h3d2_history_null", "h3d3_plants")
HELD_FIRST, CONFIRM = "2024-01-02", "2026-07-17"
UNREAD = re.compile(r"never read|refus|read by no part|not H3-D's|nothing reads|reads? no|never|2024 onwards")


def _lf(p: Path) -> str:
    return p.read_bytes().decode("utf-8").replace("\r\n", "\n")


def _flat(s: str) -> str:
    return " ".join(s.split())


def _between(t: str, marks: tuple[str, str]) -> str:
    i, j = t.index(marks[0]), t.index(marks[1])
    assert i < j
    return t[i + len(marks[0]):j]


@pytest.fixture(scope="module")
def text() -> str:
    return _lf(DRAFT)


@pytest.fixture(scope="module")
def h3() -> str:
    return _lf(H3)


# --------------------------------------------------------------------------- the inputs table


def h3_inputs(h3_text: str) -> list[str]:
    """The H3-D inputs H3's head lists, in order: the text between 'every H3-D input -- ' and ' -- is that text's', its
    one parenthesis (the family level's rule) removed, split at the top-level commas."""
    head = _flat("\n".join(h3_text.split("\n")[9:15]))          # l.10-15
    m = re.search(r"every H3-D input -- (.*?) -- is that text's", head)
    assert m, "H3's head no longer lists H3-D's inputs at l.10-15"
    body = re.sub(r"\s*\(\*\*.*?\*\*\)", "", m.group(1))
    return [x.strip() for x in body.split(", ")]


def table_rows(t: str) -> list[list[str]]:
    rows = []
    for line in _between(t, INPUTS).strip().split("\n"):
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if cells and not set(cells[0]) <= set("-: ") and not cells[0].startswith("input ("):
            rows.append(cells)
    return rows


def inputs_problems(t: str, h3_text: str) -> list[str]:
    want = h3_inputs(h3_text)
    rows = table_rows(t)
    firsts = [r[0] for r in rows]
    out = [f"H3's input {x!r} has no row" for x in want if x not in firsts]
    got = [x for x in firsts if x in want]
    if not out and got != want:
        out.append(f"the rows are not in H3's order: {got}")
    for r in rows:
        if len(r) != 4 or not all(r):
            out.append(f"row {r[0]!r} lacks a source, an earliest point or its state")
    return out


def test_h3_is_its_pinned_text(h3: str) -> None:
    assert hashlib.sha256(h3.encode("utf-8")).hexdigest() == H3_PIN


def test_h3s_head_lists_nine_inputs(h3: str) -> None:
    got = h3_inputs(h3)
    assert got[0] == "the family level" and got[-1] == "H3-D's parts' sizes" and len(got) == 9, got


def test_the_inputs_table_is_complete_against_h3s_head(text: str, h3: str) -> None:
    assert inputs_problems(text, h3) == []


def _in_table(t: str, old: str, new: str) -> str:
    """`t` with `old` replaced by `new` once, inside the inputs table only."""
    tab = _between(t, INPUTS)
    assert old in tab
    return t.replace(tab, tab.replace(old, new, 1), 1)


def _table_line(t: str, first: str) -> str:
    return next(line for line in _between(t, INPUTS).split("\n") if line.startswith(f"| {first} |"))


def test_the_inputs_check_fails_on_a_dropped_row(text: str, h3: str) -> None:
    planted = _in_table(text, _table_line(text, "n_min") + "\n", "")
    assert any("n_min" in p for p in inputs_problems(planted, h3))


def test_the_inputs_check_fails_on_a_row_without_its_source(text: str, h3: str) -> None:
    row = _table_line(text, "delta\\*")
    cells = row.split("|")
    planted = _in_table(text, row, "|".join(cells[:2] + [" "] + cells[3:]))
    assert any("delta" in p for p in inputs_problems(planted, h3))


# --------------------------------------------------------------------------- the blanks


BLANK = re.compile(r"<\.\.\.> \(\*\*blank (B-\d+)\*\*, ([^:;]+?)(?::|;|,) ?([^)]*)\)")


def blank_problems(t: str) -> list[str]:
    flat = _flat(t)
    out = []
    n_bare = flat.count("<...>")
    found = BLANK.findall(flat)
    if len(found) != n_bare:
        out.append(f"{n_bare - len(found)} placeholder(s) without a named blank and its source")
    ids = [b for b, _, _ in found]
    if len(set(ids)) != len(ids):
        out.append(f"a blank id written twice as a placeholder: {ids}")
    nums = sorted(int(b[2:]) for b in set(ids))
    if nums != list(range(1, len(nums) + 1)):
        out.append(f"the blank ids are not B-1 to B-{len(nums)}: {nums}")
    for b, name, src in found:
        if not name.strip() or not src.strip():
            out.append(f"{b} has no name or no source")
    table = _flat(_between(t, INPUTS))
    named = set(re.findall(r"\bB-(\d+)\b", table))
    for lo, hi in re.findall(r"\bB-(\d+) to B-(\d+)\b", table):
        named |= {str(i) for i in range(int(lo), int(hi) + 1)}
    missing = sorted(set(b[2:] for b in ids) - named, key=int)
    if missing:
        out.append(f"blank(s) not in the inputs table: {missing}")
    return out


def test_every_blank_is_named_with_its_source(text: str) -> None:
    assert blank_problems(text) == []


def test_there_are_blanks_until_the_fills(text: str) -> None:
    assert len(BLANK.findall(_flat(text))) >= 9


def test_the_blank_check_fails_on_a_bare_placeholder(text: str) -> None:
    planted = text.replace("| fixed | **`wave42.TEST_SEEDS`**", "| fixed | <...>", 1)
    assert planted != text
    assert blank_problems(planted)


def test_the_blank_check_fails_on_a_blank_missing_from_the_table(text: str) -> None:
    tab = _between(text, INPUTS)
    planted = text.replace(tab, tab.replace("B-9", "B-x"), 1)
    assert any("not in the inputs table" in p for p in blank_problems(planted))


def test_no_stand_in_value_beside_a_w42_r2_blank(text: str) -> None:
    """A blank copied from W42-R2's output carries no number in its cell (a stand-in), only its key and source."""
    for line in text.split("\n"):
        if "W42-R2's output key" in line and "<...>" in line:
            cell = line.split("<...>", 1)[1].split("|", 1)[0]
            assert not re.search(r"(?<![A-Za-z-])\d+\.\d+", cell), line


# --------------------------------------------------------------------------- the seed block


def block_values() -> dict[int, str]:
    return {v: r for r, v in SEEDS.ROLES.items()}


def seed_rows(t: str) -> list[tuple[int, str, frozenset]]:
    out = []
    for line in _between(t, SEED_MARKS).strip().split("\n"):
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if cells and cells[0].isdigit():
            role = cells[1].strip("`")
            parts = frozenset(p.strip() for p in cells[3].split(","))
            out.append((int(cells[0]), role, parts))
    return out


def seed_problems(t: str) -> list[str]:
    out = []
    rows = seed_rows(t)
    roles = [r for _, r, _ in rows]
    if len(set(roles)) != len(roles):
        out.append("a role written twice in the seed block")
    for d in DECIDING:
        if d not in roles:
            out.append(f"H3's deciding role {d} is missing from the seed block")
    for seed, role, parts in rows:
        if SEEDS.ROLES.get(role) != seed:
            out.append(f"{seed} is not {role}'s seed in the seed module")
            continue
        use = SEEDS.ROLE_USE.get(role)
        if use is None or not parts <= use[1]:
            out.append(f"{role} drawn in parts {sorted(parts)} outside its declared use")
    outside = t.replace(_between(t, SEED_MARKS), "")
    vals = block_values()
    for lit in re.findall(r"(?<![\d.])(20\d{6})(?![\d.])", outside):
        out.append(f"the literal {lit} outside the seed block" + (f" ({vals[int(lit)]})" if int(lit) in vals else ""))
    return out


def test_the_seed_block_is_h3s_by_role(text: str) -> None:
    assert seed_problems(text) == []


def test_the_seed_block_adds_no_seed(text: str) -> None:
    assert {s for s, _, _ in seed_rows(text)} <= set(SEEDS.ROLES.values())
    assert "spare" not in {r for _, r, _ in seed_rows(text)} and "tests" not in {r for _, r, _ in seed_rows(text)}


def test_the_seed_check_fails_on_a_literal_outside_the_block(text: str) -> None:
    lit = str(SEEDS.ROLES["h3d_coins"])
    planted = text.replace("## 16. The run order", f"Seed {lit} here.\n\n## 16. The run order", 1)
    assert any(lit in p for p in seed_problems(planted))


def test_the_seed_check_fails_on_a_wrong_role_or_part(text: str) -> None:
    a = SEEDS.ROLES["h3d_coins"]
    planted = text.replace(f"| {a} | `h3d_coins` |", f"| {a} | `h3d_histories` |", 1)
    assert planted != text and seed_problems(planted)
    planted = re.sub(r"(\| `h3d3_plants` \|[^\n]*\| )D3( \|)", r"\1D2\2", text, count=1)
    assert planted != text and any("outside its declared use" in p for p in seed_problems(planted))


# --------------------------------------------------------------------------- the dependence statement


def test_the_dependence_statement_is_in_the_text(text: str) -> None:
    dep = _flat(_between(text, DEPENDENCE))
    assert "share one base arm" in dep and "not independent" in dep and "Q-233" in dep
    sec9 = text[text.index("\n## 9. "):text.index("\n## 10. ")]
    assert DEPENDENCE[0] in sec9 and "E-312 (2)" in sec9


# --------------------------------------------------------------------------- the counts


PRODUCT = re.compile(r"((?:\d+(?: [^=;:,()*]*?)? x )+\d+[^=;:,()*]*?) = \*{0,2}(\d+)\b")
SUM = re.compile(r"((?:\d+ \+ )+\d+) = \*{0,2}(\d+)\b")


def count_problems(t: str) -> list[str]:
    flat = _flat(t[t.index("\n## 8. "):t.index("\n## 9. ")])
    while re.search(r"\([^()]*\)", flat):                        # the parentheses name the factors
        flat = re.sub(r"\([^()]*\)", "", flat)
    out, seen = [], 0
    for expr, n in PRODUCT.findall(flat):
        factors = [int(x) for x in re.findall(r"(?:^|x )(\d+)", expr)]
        seen += 1
        if math.prod(factors) != int(n):
            out.append(f"{expr} = {n}")
    for expr, n in SUM.findall(flat):
        seen += 1
        if sum(int(x) for x in expr.split(" + ")) != int(n):
            out.append(f"{expr} = {n}")
    if seen < 10:
        out.append(f"only {seen} counts found")
    return out


def test_the_counts_are_products_and_numbers(text: str) -> None:
    assert count_problems(text) == []


def test_the_count_check_fails_on_a_wrong_product(text: str) -> None:
    planted = text.replace("3 feasible levels =\n  **12 pooled counts**", "3 feasible levels =\n  **13 pooled counts**", 1)
    assert planted != text
    assert count_problems(planted)


# --------------------------------------------------------------------------- no held-out read


def _units(t: str) -> list[str]:
    """A table row whole, or a sentence of the prose."""
    lines = t.split("\n")
    rows = [line for line in lines if line.startswith("|")]
    prose = "\n".join(line for line in lines if not line.startswith("|"))
    return rows + re.split(r"(?<=[.;])\s+", _flat(prose))


def test_no_held_out_or_confirmation_read(text: str) -> None:
    assert "Judged-block reads:** none." in text
    for sent in _units(text):
        for d in re.findall(r"\b(20\d\d-\d\d-\d\d)\b", sent):
            if d >= HELD_FIRST:
                assert UNREAD.search(sent), f"a held-out or confirmation date outside a never-read sentence: {sent}"


def test_the_search_years_bound_every_read(text: str) -> None:
    flat = _flat(text)
    assert "the search years only (2020-01-02 to 2023-12-29)" in flat
    assert "NQ from 2026-07-17, never read" in flat


# --------------------------------------------------------------------------- the draft's status


def test_the_draft_status_and_its_pin_name(text: str) -> None:
    assert DRAFT.name.startswith("DRAFT_") and "a draft" in text.split("\n")[2]
    assert PIN_NAME in _flat(text)
    from tests.test_declarations_fixed import PIN
    h = "0" * 64
    assert PIN.fullmatch(f"`{PIN_NAME}` sha256 `{h}`")


def test_the_family_level_is_fixed_at_the_k_current(text: str) -> None:
    row = next(line for line in text.split("\n") if line.startswith("| the family level |"))
    assert "**k = 13**" in row and "re-declared under a new row" in row and "never adjusted at run time" in row
