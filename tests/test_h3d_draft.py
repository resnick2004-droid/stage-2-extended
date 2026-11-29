"""Q-235: H3-D's declaration draft (`prereg/DRAFT_H3_three_way_deciding.md`, text 2) and its seed-use module
(`extended/h3d_seeds.py`), their form checks -- on the draft's text, on H3's pinned head, on the seed modules and on
W42's output keys (no engine run, no bar, no result file; fast). Modelled on `tests/test_f13_draft.py`'s form checks.
Each check has a planted control (the red team's first read and the lead's rulings, E-314).

- **the inputs table** -- every H3-D input H3's pinned head lists (`prereg/H3_three_way.md` l.10-15, at its E-279 pin)
  is a row of section 20, in H3's order, each with a source, a fixing point and its state;
- **the one blank and the run-time reads** -- the only placeholder is B-9 (a commit); every run-time read R-1 to R-9
  is in the reads table, and every W42-R2 output key it names exists in `extended/wave42.py` or `wave42_r2.py` (B-1 to
  B-5, m-11);
- **the seed block and the uses** -- section 15's table equal to `three_way_seeds`' roles and to `h3d_seeds.USES`' roles
  and parts; no seed literal elsewhere; the uses disjoint, inside `three_way_seeds.ROLE_USE`, `check` refusing outside
  them; P3's pools apart from D3's arms; F-13's block disjoint once it lands (B-7);
- **the deciding rules** -- J' declared, the stop's floors met, the lax control's deciding levels those the plan prints
  at 0.99 or more, the deciding set of 13 named, W42-R2's headroom named and the replaced form never used (B-2 to B-4);
- **the arms and the pipeline** -- every arm list's count, and the pipeline's structure declared (B-5, B-6);
- **the order** -- n_min and the gate's quantile and minimum stated by value as H3-D's own; F-13 named by its pinning
  row, never by a hash (B-8);
- **the dependence statement** -- E-312 (2)'s words;
- **the counts** -- every product and sum equal to its number;
- **Appendix A** -- equal to `docs/plans/scripts/three_way/h3d_plan.py`'s output line for line;
- **no held-out read** -- a held-out or confirmation date only in a never-read, refusal or dates-only statement (m-11).

This file holds no literal of H3's block: the seeds are read from the seed module.
"""
from __future__ import annotations

import hashlib
import importlib.util
import math
import re
from pathlib import Path

import pytest

from extended import h3d_seeds as D
from extended import three_way_seeds as S

ROOT = Path(__file__).resolve().parent.parent
DRAFT = ROOT / "prereg" / "DRAFT_H3_three_way_deciding.md"
H3 = ROOT / "prereg" / "H3_three_way.md"
PLAN = ROOT / "docs" / "plans" / "scripts" / "three_way" / "h3d_plan.py"
W42 = (ROOT / "extended" / "wave42.py", ROOT / "extended" / "wave42_r2.py")
#: H3's LF sha256 as pinned at E-279 (its row; `tests/test_declarations_fixed.py` holds the pin itself)
H3_PIN = "98c5bb94a4f3d0a921c47e683999db0577c65c78c360003ef25072238f5bc2fc"
PIN_NAME = "prereg/H3_three_way_deciding.md"
INPUTS = ("<!-- h3d-inputs: begin -->", "<!-- h3d-inputs: end -->")
READS = ("<!-- h3d-reads: begin -->", "<!-- h3d-reads: end -->")
SEED_MARKS = ("<!-- h3d-seeds: begin -->", "<!-- h3d-seeds: end -->")
DEPENDENCE = ("<!-- e312-dependence: begin -->", "<!-- e312-dependence: end -->")
APPENDIX = ("<!-- h3d_plan: begin -->\n```text\n", "\n```\n<!-- h3d_plan: end -->")
DECIDING = ("h3d_histories", "h3d_coins", "h3d2_history_null", "h3d3_plants")
E312_WORDS = "never a product of their probabilities, never two agreeing classes quoted as two independent confirmations"
HELD_FIRST = "2024-01-02"
#: m-11: a held-out date only beside one of these phrases (no bare "never")
UNREAD = re.compile(r"never read|refus|read by no part|no bar|dates only|any bar or outcome|not on disk")


def _lf(p: Path) -> str:
    return p.read_bytes().decode("utf-8").replace("\r\n", "\n")


def _flat(s: str) -> str:
    return " ".join(s.split())


def _between(t: str, marks: tuple[str, str]) -> str:
    i, j = t.index(marks[0]), t.index(marks[1])
    assert i < j
    return t[i + len(marks[0]):j]


def _rows(block: str) -> list[list[str]]:
    out = []
    for line in block.strip().split("\n"):
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if cells and not set(cells[0]) <= set("-: "):
            out.append(cells)
    return out[1:]                                          # the header row dropped


@pytest.fixture(scope="module")
def text() -> str:
    return _lf(DRAFT)


@pytest.fixture(scope="module")
def h3() -> str:
    return _lf(H3)


@pytest.fixture(scope="module")
def plan_out() -> str:
    spec = importlib.util.spec_from_file_location("h3d_plan_for_test", PLAN)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.report()


# --------------------------------------------------------------------------- the inputs table


def h3_inputs(h3_text: str) -> list[str]:
    """The H3-D inputs H3's head lists, in order (l.10-15), its one parenthesis removed, split at top-level commas."""
    head = _flat("\n".join(h3_text.split("\n")[9:15]))
    m = re.search(r"every H3-D input -- (.*?) -- is that text's", head)
    assert m, "H3's head no longer lists H3-D's inputs at l.10-15"
    body = re.sub(r"\s*\(\*\*.*?\*\*\)", "", m.group(1))
    return [x.strip() for x in body.split(", ")]


def inputs_problems(t: str, h3_text: str) -> list[str]:
    want = h3_inputs(h3_text)
    rows = _rows(_between(t, INPUTS))
    firsts = [r[0] for r in rows]
    out = [f"H3's input {x!r} has no row" for x in want if x not in firsts]
    got = [x for x in firsts if x in want]
    if not out and got != want:
        out.append(f"the rows are not in H3's order: {got}")
    out += [f"row {r[0]!r} lacks a source, a fixing point or its state" for r in rows if len(r) != 4 or not all(r)]
    return out


def _in_block(t: str, marks: tuple[str, str], old: str, new: str) -> str:
    tab = _between(t, marks)
    assert old in tab, old
    return t.replace(tab, tab.replace(old, new, 1), 1)


def _line(t: str, marks: tuple[str, str], first: str) -> str:
    return next(x for x in _between(t, marks).split("\n") if x.startswith(f"| {first} |"))


def test_h3_is_its_pinned_text(h3: str) -> None:
    assert hashlib.sha256(h3.encode("utf-8")).hexdigest() == H3_PIN


def test_h3s_head_lists_nine_inputs(h3: str) -> None:
    got = h3_inputs(h3)
    assert got[0] == "the family level" and got[-1] == "H3-D's parts' sizes" and len(got) == 9, got


def test_the_inputs_table_is_complete_against_h3s_head(text: str, h3: str) -> None:
    assert inputs_problems(text, h3) == []


def test_the_inputs_check_fails_on_a_dropped_row(text: str, h3: str) -> None:
    planted = _in_block(text, INPUTS, _line(text, INPUTS, "n_min") + "\n", "")
    assert any("n_min" in p for p in inputs_problems(planted, h3))


def test_the_inputs_check_fails_on_a_row_without_its_source(text: str, h3: str) -> None:
    row = _line(text, INPUTS, "delta\\*")
    cells = row.split("|")
    planted = _in_block(text, INPUTS, row, "|".join(cells[:2] + [" "] + cells[3:]))
    assert any("delta" in p for p in inputs_problems(planted, h3))


# --------------------------------------------------------------------------- the blank and the run-time reads


BLANK = re.compile(r"<\.\.\.> \(\*\*blank (B-\d+)\*\*, ([^:;,]+?)(?::|;|,) ?([^)]*)\)")


def blank_problems(t: str) -> list[str]:
    flat = _flat(t)
    found = BLANK.findall(flat)
    out = []
    if flat.count("<...>") != len(found):
        out.append("a placeholder without a named blank and its source")
    if sorted(b for b, _, _ in found) != ["B-9"]:
        out.append(f"the blanks are not B-9 alone (a commit, filled before the pin): {[b for b, _, _ in found]}")
    if "blank B-9" not in _flat(_between(t, INPUTS)):
        out.append("B-9 is not in the inputs table")
    return out


def test_the_one_blank_is_the_build_commit(text: str) -> None:
    assert blank_problems(text) == []


def test_the_blank_check_fails_on_a_stand_in_placeholder(text: str) -> None:
    planted = text.replace("| R-1 | delta\\*, the size that matters | `delta_star.value` |",
                           "| R-1 | delta\\*, the size that matters | <...> |", 1)
    assert planted != text and blank_problems(planted)


def _keys(cell: str) -> list[str]:
    return [k for k in re.findall(r"`([a-z_]+(?:\.[a-z_]+)*)`", cell)]


def w42_source() -> str:
    return "\n".join(_lf(p) for p in W42)


def reads_problems(t: str, src: str) -> list[str]:
    rows = _rows(_between(t, READS))
    ids = [r[0] for r in rows]
    out = [] if ids == [f"R-{i}" for i in range(1, 10)] else [f"the reads are not R-1 to R-9: {ids}"]
    for r in rows:
        if r[0] in ("R-8", "R-9"):
            if "prereg/F-13_topstep_survey.md" not in r[2]:
                out.append(f"{r[0]} does not name F-13 by its path")
            continue
        for key in _keys(r[2]):
            if key.startswith(("wave42", "h3d_seeds")):
                continue
            for part in key.split("."):
                if f'"{part}"' not in src:
                    out.append(f"{r[0]}: the key part {part!r} of `{key}` is no output key of W42-R1 or W42-R2")
    return out


def test_every_run_time_read_names_a_real_output_key(text: str) -> None:
    assert reads_problems(text, w42_source()) == []


def test_the_reads_check_fails_on_an_invented_key(text: str) -> None:
    planted = _in_block(text, READS, "`delta_star.value`", "`delta_star.estimate_typed`")
    assert any("estimate_typed" in p for p in reads_problems(planted, w42_source()))


def test_the_floor_and_planted_reads_are_exact(text: str) -> None:
    """m-11: the floor is a dict, read at its `value`; `planted` is a string parsed to its name."""
    assert "`null_journeys.floor.value`" in _between(text, READS)
    r5 = _flat(_line(text, READS, "R-5"))
    assert "parsed to the name" in r5 and "wave42.BASELINES" in r5


def test_f13_is_named_by_its_row_never_by_a_hash(text: str) -> None:
    """B-8: no sha256 of F-13 is written here; F-13 cites H3-D's."""
    for line in text.split("\n"):
        if "F-13" in line:
            assert not re.search(r"\b[0-9a-f]{64}\b", line), line
            assert "c3412ffb" not in line, line


# --------------------------------------------------------------------------- the seed block and the uses


def seed_rows(t: str) -> list[tuple[int, str, frozenset]]:
    out = []
    for cells in _rows(_between(t, SEED_MARKS)):
        if cells[0].isdigit():
            out.append((int(cells[0]), cells[1].strip("`"), frozenset(p.strip() for p in cells[3].split(","))))
    return out


def seed_problems(t: str) -> list[str]:
    out = []
    rows = seed_rows(t)
    roles = [r for _, r, _ in rows]
    if len(set(roles)) != len(roles):
        out.append("a role written twice in the seed block")
    out += [f"H3's deciding role {d} is missing" for d in DECIDING if d not in roles]
    if set(roles) != set(D.ROLES_USED):
        out.append(f"the block's roles {sorted(roles)} are not h3d_seeds' {sorted(D.ROLES_USED)}")
    for seed, role, parts in rows:
        if S.ROLES.get(role) != seed:
            out.append(f"{seed} is not {role}'s seed in the seed module")
        used = {u.part for u in D.USES if u.role == role}
        if parts != used:
            out.append(f"{role}: the block's parts {sorted(parts)} are not its uses' {sorted(used)}")
    outside = t.replace(_between(t, SEED_MARKS), "")
    for lit in re.findall(r"(?<![\d.])(20\d{6})(?![\d.])", outside):
        out.append(f"the literal {lit} outside the seed block")
    return out


def test_the_seed_block_is_h3s_by_role_and_h3d_seeds_by_use(text: str) -> None:
    assert seed_problems(text) == []


def test_the_seed_check_fails_on_a_literal_outside_the_block(text: str) -> None:
    lit = str(S.ROLES["h3d_coins"])
    planted = text.replace("## 16. The run order", f"Seed {lit} here.\n\n## 16. The run order", 1)
    assert any(lit in p for p in seed_problems(planted))


def test_the_seed_check_fails_on_a_wrong_role_or_part(text: str) -> None:
    a = S.ROLES["h3d_coins"]
    planted = text.replace(f"| {a} | `h3d_coins` |", f"| {a} | `h3d_histories` |", 1)
    assert planted != text and seed_problems(planted)
    planted = re.sub(r"(\| `h3d3_plants` \|[^\n]*\| )D3( \|)", r"\1D2\2", text, count=1)
    assert planted != text and any("parts" in p for p in seed_problems(planted))


def test_h3d_seeds_adds_no_seed_role_or_part() -> None:
    assert D.ROLES_USED <= set(S.ROLES) and "tests" not in D.ROLES_USED and "spare" not in D.ROLES_USED
    assert D.PARTS_USED <= set(S.PARTS)
    assert {"D1", "D2", "D3"} <= D.PARTS_USED
    assert not hasattr(D, "ROLES") and not hasattr(D, "PARTS")


def test_every_use_is_inside_three_way_seeds_role_use() -> None:
    """Each use, at its ranges' first values, passes the frozen module's own check (the role's kinds and parts)."""
    for u in D.USES:
        fields = {f: lo for f, (lo, _) in u.ranges.items()}
        S.check_use(D.seed(u.role), u.kind, S.PARTS[u.part], fields)


def test_the_uses_are_disjoint_and_an_overlap_is_refused() -> None:
    D.validate(D.USES)
    first = next(u for u in D.USES if u.name == "D3 S1 arms coin")
    clash = D.Use("planted clash", first.role, first.kind, first.part,
                  {"history": first.ranges["history"], "seed_index": (first.ranges["seed_index"][1] - 1,
                                                                      first.ranges["seed_index"][1] + 5)})
    with pytest.raises(D.H3DSeedRefused, match="share keys"):
        D.validate(D.USES + (clash,))
    bad = D.Use("planted role", "h3d3_plants", "coin", "D3", {"history": (0, 1)})
    with pytest.raises(D.H3DSeedRefused):
        D.validate(D.USES + (bad,))


def test_check_names_one_use_and_refuses_outside_every_use() -> None:
    assert D.check("h3d3_plants", "plant", "D3", {"history": 0, "plant": 0, "replicate": 0}).name == "smaller-J (H3-D)"
    assert D.check("h3d3_plants", "plant", "D3", {"history": 3, "plant": 1, "replicate": 0}).name == "P4 regime signs"
    for fields in ({"history": 3, "plant": 0, "replicate": 0}, {"history": 0, "plant": 2, "replicate": 0}):
        with pytest.raises(D.H3DSeedRefused):
            D.check("h3d3_plants", "plant", "D3", fields)
    with pytest.raises(D.H3DSeedRefused):
        D.check("h3d_coins", "coin", "D2", {"history": 0, "seed_index": 0})
    with pytest.raises(D.H3DSeedRefused):
        D.seed("tests")


def test_p3s_pools_share_no_coin_key_with_d3s_arms() -> None:
    """B-7: the pool of history r is keyed at P3_POOL_BASE + r, outside every arm's and the pipeline's history words."""
    pool = next(u for u in D.USES if u.name == "P3 pool coin")
    for u in D.USES:
        if u is not pool and (u.role, u.kind, u.part) == (pool.role, pool.kind, pool.part):
            lo, hi = u.ranges["history"]
            assert hi <= pool.ranges["history"][0] or lo >= pool.ranges["history"][1], u.name
    assert pool.ranges["history"] == (D.P3_POOL_BASE, D.P3_POOL_BASE + D.FULLJ_HIST[1])


def test_the_seeds_are_disjoint_from_f13s_block_once_it_lands() -> None:
    if importlib.util.find_spec("extended.survey_seeds") is None:
        pytest.skip("extended/survey_seeds.py (F-13's block) is not on this branch yet: the check runs once it lands")
    import extended.survey_seeds as F                                      # noqa: PLC0415
    theirs = {int(v) for v in vars(F).values() if isinstance(v, int) and not isinstance(v, bool) and v > 10 ** 6}
    assert not theirs & set(S.ROLES.values())


# --------------------------------------------------------------------------- the deciding rules


def test_j_prime_and_the_stops_floors(plan_out: str) -> None:
    assert D.J_PRIME == 100 and D.D1_N_MIN >= 200
    assert D.D1_R_CLASS * ((D.D1_M // 2) // D.J_PRIME) >= D.D1_N_MIN
    assert D.D3_R_CLASS * D.D3_REPS >= D.D3_N_MIN and D.PIPE_R >= D.PIPE_N_MIN
    assert D.FULLJ_R * D.FULLJ_REPS >= D.FULLJ_N_MIN


def test_the_lax_controls_deciding_levels_are_those_the_plan_prints_at_099(text: str, plan_out: str) -> None:
    probs = {}
    for lv, p in re.findall(r"level=(\S+)\s+smallest.*?flagged with probability (\S+)", plan_out):
        probs.setdefault(float(lv), []).append(float(p))
    deciding = sorted(lv for lv, ps in probs.items() if min(ps) >= 0.99)
    assert deciding == [0.01, 0.05]
    assert "(0.05 and 0.01), beside at 0.001" in _flat(text)


def test_the_deciding_set_and_the_headroom(text: str) -> None:
    flat = _flat(text)
    assert "Each of the 13 passes when the one-sided Clopper-Pearson lower bound" in flat
    assert "at confidence 1 - 0.05 / 13" in flat and "**at delta\\* itself**" in flat
    assert "`wave42_r2.headroom`" in flat and "E-015's condition simulated" in flat
    sec10 = text[text.index("\n## 10. "):text.index("\n## 11. ")]
    assert "`three_way_stats.headroom_needed`, the single-noise form E-296 replaced, is not used" in _flat(sec10)
    assert "`power.J_needed_within_declared` false fails the gate" in flat


def test_the_deciding_check_fails_when_the_replaced_headroom_decides(text: str) -> None:
    planted = text.replace("is not used", "decides", 1)
    sec10 = planted[planted.index("\n## 10. "):planted.index("\n## 11. ")]
    assert "the single-noise form E-296 replaced, is not used" not in _flat(sec10)


def test_n_min_and_the_gate_are_h3ds_own_by_value(text: str) -> None:
    sec7 = text[text.index("\n## 7. "):text.index("\n## 8. ")]
    rows = {line.split("|")[1].strip(): line for line in sec7.split("\n") if line.startswith("| ")}
    assert "**n_min = 21**" in rows["n_min"] and "H3-D's own" in rows["n_min"]
    g = rows["the gate's quantile and minimum"]
    assert "**0.05**" in g and "**21**" in g and "H3-D's own" in g and "F-13" not in g


# --------------------------------------------------------------------------- the arms and the pipeline


def test_the_arm_lists_count(text: str) -> None:
    flat = _flat(text)
    s1 = 1 + 1 + (len(D.SIZE_MULTIPLES) - 1) + 3 + 3
    s2 = 4 + 1 + (len(D.SIZE_MULTIPLES) - 1) + 3 + 3
    assert f"**D3 on S1**: {s1} arms" in flat and f"**D3 on S2**: {s2} arms" in flat
    assert "**D1**, on the best baseline" in flat and "3 arms" in flat
    assert f"each pooled over its class's {D.D1_R_CLASS} histories" in flat
    assert f"each over its class's {D.D2_R_CLASS} histories" in flat


def test_the_pipeline_structure_is_declared(text: str) -> None:
    flat = _flat(text)
    for phrase in ("**the competitors**", "**the planted design**", "**its plateau neighbours**", "**the stages**",
                   "**the outcome of a world**", "**the deciding rule**", "**A reduced form, declared now**",
                   "the pipeline is never dropped"):
        assert phrase in flat, phrase


# --------------------------------------------------------------------------- the dependence statement


def test_the_dependence_statement_has_e312s_words(text: str) -> None:
    dep = _flat(_between(text, DEPENDENCE))
    assert "share one base arm" in dep and E312_WORDS in dep and "Q-233" in dep and "a build test" in dep
    sec9 = text[text.index("\n## 9. "):text.index("\n## 10. ")]
    assert DEPENDENCE[0] in sec9 and "E-312 (2)" in sec9


def test_the_dependence_check_fails_without_the_words(text: str) -> None:
    planted = text.replace("never a product of\ntheir probabilities", "rarely a product of\ntheir probabilities", 1)
    assert planted != text and E312_WORDS not in _flat(_between(planted, DEPENDENCE))


# --------------------------------------------------------------------------- the counts


PRODUCT = re.compile(r"((?:\d+(?: [^=;:,()*]*?)? x )+\d+[^=;:,()*]*?) = \*{0,2}(\d+)\b")
SUM = re.compile(r"((?:\d+ \+ )+\d+) = \*{0,2}(\d+)\b")


def count_problems(t: str) -> list[str]:
    flat = _flat(t[t.index("\n## 8. "):t.index("\n## 9. ")])
    while re.search(r"\([^()]*\)", flat):                        # the parentheses name the factors
        flat = re.sub(r"\([^()]*\)", "", flat)
    out, seen = [], 0
    for expr, n in PRODUCT.findall(flat):
        seen += 1
        if math.prod(int(x) for x in re.findall(r"(?:^|x )(\d+)", expr)) != int(n):
            out.append(f"{expr} = {n}")
    for expr, n in SUM.findall(flat):
        seen += 1
        if sum(int(x) for x in expr.split(" + ")) != int(n):
            out.append(f"{expr} = {n}")
    if seen < 15:
        out.append(f"only {seen} counts found")
    return out


def test_the_counts_are_products_and_numbers(text: str) -> None:
    assert count_problems(text) == []


def test_the_count_check_fails_on_a_wrong_product(text: str) -> None:
    planted = text.replace("10 + 2 + 1 = **13 power rates**", "10 + 2 + 1 = **14 power rates**", 1)
    assert planted != text and count_problems(planted)


# --------------------------------------------------------------------------- Appendix A


def test_appendix_a_is_the_plan_scripts_output(text: str, plan_out: str) -> None:
    assert _between(text, APPENDIX) == plan_out


def test_the_appendix_check_fails_on_an_edited_figure(text: str, plan_out: str) -> None:
    planted = text.replace("smallest passing count=", "smallest passing count=1", 1)
    assert _between(planted, APPENDIX) != plan_out


# --------------------------------------------------------------------------- no held-out read


def _units(t: str) -> list[str]:
    """A table row whole, or a sentence of the prose."""
    lines = t.split("\n")
    rows = [line for line in lines if line.startswith("|")]
    prose = "\n".join(line for line in lines if not line.startswith("|"))
    return rows + re.split(r"(?<=[.;])\s+", _flat(prose))


def held_out_problems(t: str) -> list[str]:
    out = []
    if "Judged-block reads:** none." not in t:
        out.append("no 'Judged-block reads: none'")
    for unit in _units(t):
        for d in re.findall(r"\b(20\d\d-\d\d-\d\d)\b", unit):
            if d >= HELD_FIRST and not UNREAD.search(unit):
                out.append(unit[:120])
    return out


def test_no_held_out_or_confirmation_read(text: str) -> None:
    assert held_out_problems(text) == []


def test_the_held_out_check_fails_on_a_plain_read(text: str) -> None:
    planted = text.replace("## 16. The run order", "D2 reads the sessions from 2024-01-02.\n\n## 16. The run order", 1)
    assert held_out_problems(planted)


def test_the_search_years_bound_every_read(text: str) -> None:
    flat = _flat(text)
    assert "the search years only (2020-01-02 to 2023-12-29)" in flat
    assert "NQ from 2026-07-17, never read" in flat
    assert "**the session calendar's dates only**" in flat


# --------------------------------------------------------------------------- the draft's status


def test_the_draft_status_and_its_pin_name(text: str) -> None:
    assert DRAFT.name.startswith("DRAFT_") and "a draft" in text.split("\n")[2]
    assert PIN_NAME in _flat(text)
    from tests.test_declarations_fixed import PIN
    assert PIN.fullmatch(f"`{PIN_NAME}` sha256 `{'0' * 64}`")


def test_the_family_level_is_fixed_at_the_k_current(text: str) -> None:
    row = next(line for line in text.split("\n") if line.startswith("| the family level |"))
    assert "**k = 13**" in row and "re-declared under a new row" in row and "never adjusted at run time" in row
