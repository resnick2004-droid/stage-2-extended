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

from extended import h3d_rules as RU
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
#: n-12: a closed list -- every unit of the draft holding a held-out or confirmation date contains exactly one of these,
#: and each is used; a new date statement fails until it is reviewed and added
DATE_STATEMENTS = (
    "| never read | any bar or outcome of the held-out years (2024-01-02 to 2026-07-16); the confirmation window (NQ from "
    "2026-07-17) |",
    "are read by no part: the runner refuses a plan holding a session from 2024-01-02",
    "**The confirmation window:** NQ from 2026-07-17, never read.",
)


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


def seed_rows(t: str) -> list[tuple[str, str, frozenset]]:
    """(the seed cell, the role, the parts) of each row of section 15's table: the seed named by its role, never its
    value (the seed-block guard's declared uses are H3's text and its seed module only)."""
    out = []
    for cells in _rows(_between(t, SEED_MARKS)):
        if len(cells) == 4:
            out.append((cells[0], cells[1].strip("`"), frozenset(p.strip() for p in cells[3].split(","))))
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
        if role not in S.ROLES or seed != f"H3's `{role}` seed":
            out.append(f"the row {seed!r} does not name {role}'s seed by its role")
        used = {u.part for u in D.USES if u.role == role}
        if parts != used:
            out.append(f"{role}: the block's parts {sorted(parts)} are not its uses' {sorted(used)}")
    for lit in re.findall(r"(?<![\d.])(20\d{6})(?![\d.])", t):
        out.append(f"the literal {lit} in the draft (a seed value is written only in H3's declared uses)")
    return out


def test_the_seed_block_is_h3s_by_role_and_h3d_seeds_by_use(text: str) -> None:
    assert seed_problems(text) == []


def test_the_seed_check_fails_on_a_seed_value_anywhere(text: str) -> None:
    lit = str(S.ROLES["h3d_coins"])
    planted = text.replace("## 16. The run order", f"Seed {lit} here.\n\n## 16. The run order", 1)
    assert any(lit in p for p in seed_problems(planted))
    planted = text.replace("| H3's `h3d_coins` seed |", f"| {lit} |", 1)
    assert planted != text and any(lit in p for p in seed_problems(planted))


def test_the_seed_check_fails_on_a_wrong_role_or_part(text: str) -> None:
    planted = text.replace("| H3's `h3d_coins` seed | `h3d_coins` |", "| H3's `h3d_coins` seed | `h3d_histories` |", 1)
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


def test_check_binds_a_key_to_its_named_stream() -> None:
    """N-4: `check(stream, ...)` returns the stream's use for a key inside it and refuses one outside it."""
    assert D.check("smaller-J (H3-D)", "h3d3_plants", "plant", "D3",
                   {"history": 0, "plant": 0, "replicate": 0}).name == "smaller-J (H3-D)"
    assert D.check("P4 regime signs", "h3d3_plants", "plant", "D3", {"history": 3, "plant": 1, "replicate": 0})
    with pytest.raises(D.H3DSeedRefused):
        D.check("P4 regime signs", "h3d3_plants", "plant", "D3", {"history": 0, "plant": 0, "replicate": 0})
    with pytest.raises(D.H3DSeedRefused):
        D.check("D3 S1 arms coin", "h3d_coins", "coin", "D2", {"history": 0, "seed_index": 0})
    with pytest.raises(D.H3DSeedRefused):
        D.check("no such stream", "h3d_coins", "coin", "D3", {"history": 0, "seed_index": 0})
    with pytest.raises(D.H3DSeedRefused):
        D.seed("tests")


def test_a_p3_pool_keyed_in_d3s_range_refuses() -> None:
    """N-4's planted control (E-316 (3)(d)): P3's bisection pool keyed at D3 history r (not P3_POOL_BASE + r) and D3's
    arms keyed in the pool's range each refuse, though every such key lies in some declared stream."""
    inside_arms = {"history": 3, "seed_index": 0}
    assert D.check("D3 S1 arms coin", "h3d_coins", "coin", "D3", inside_arms)
    with pytest.raises(D.H3DSeedRefused, match="D3 S1 arms coin"):
        D.check("P3 pool coin", "h3d_coins", "coin", "D3", inside_arms)
    in_pool = {"history": D.P3_POOL_BASE + 3, "seed_index": 0}
    assert D.check("P3 pool coin", "h3d_coins", "coin", "D3", in_pool)
    with pytest.raises(D.H3DSeedRefused, match="P3 pool coin"):
        D.check("D3 S1 arms coin", "h3d_coins", "coin", "D3", in_pool)


def test_the_pipelines_layout() -> None:
    """N-1: a world's two histories at distinct words, the pass line's coins disjoint from the search stages', the
    reduced form's normals a declared stream."""
    st = D.STREAMS
    sh, hh = st["pipeline search histories"].ranges["history"], st["pipeline held-out histories"].ranges["history"]
    assert sh[1] <= hh[0] and hh[1] - hh[0] == sh[1] - sh[0] == D.PIPE_R
    sc, pc = st["pipeline search coin"], st["pipeline pass line coin"]
    assert sc.ranges["seed_index"][1] <= pc.ranges["seed_index"][0]
    assert sc.ranges["history"] == sh and pc.ranges["history"] == hh
    assert pc.ranges["seed_index"][1] - pc.ranges["seed_index"][0] == D.J
    assert D.PIPE_STRIDE * D.PIPE_CELLS_MAX == sc.ranges["seed_index"][1]
    assert st["pipeline reduced-form normals"].ranges["plant"] == (D.PIPE_NORMAL_PLANT, D.PIPE_NORMAL_PLANT + 1)
    with pytest.raises(D.H3DSeedRefused):
        D.check("pipeline pass line coin", "h3d_coins", "coin", "D3", {"history": hh[0], "seed_index": 0})


def test_d2s_pool_and_full_j_ranges_are_disjoint() -> None:
    """n-11."""
    for c in D.CLASSES:
        pool, full = D.STREAMS[f"D2 {c} pool coin"], D.STREAMS[f"D2 {c} full-J coin"]
        assert pool.ranges["seed_index"][1] <= full.ranges["seed_index"][0]


def test_p3s_pools_share_no_coin_key_with_d3s_arms() -> None:
    """B-7: the pool of history r is keyed at P3_POOL_BASE + r, outside every arm's and the pipeline's history words."""
    pool = next(u for u in D.USES if u.name == "P3 pool coin")
    for u in D.USES:
        if u is not pool and (u.role, u.kind, u.part) == (pool.role, pool.kind, pool.part):
            lo, hi = u.ranges["history"]
            assert hi <= pool.ranges["history"][0] or lo >= pool.ranges["history"][1], u.name
    assert pool.ranges["history"] == (D.P3_POOL_BASE, D.P3_POOL_BASE + D.FULLJ_HIST[1])


def test_the_f13_disjointness_check_flags_a_planted_collision() -> None:
    """n-7's planted control: a block holding one of H3's seeds (or H4's) is flagged; one holding none is not."""
    assert D.block_collisions([S.ROLES["h3d_coins"], 1]) == [S.ROLES["h3d_coins"]]
    assert D.block_collisions(list(S.H4_BLOCK)[:1]) == sorted(list(S.H4_BLOCK)[:1])
    assert D.block_collisions([1, 2, 3]) == []


def test_the_runner_refuses_without_f13s_module() -> None:
    """n-7: the run-time refusal -- F-13's module must exist (H3-D runs after F-13's pin)."""
    with pytest.raises(D.H3DSeedRefused, match="absent"):
        D.refuse_unless_f13_disjoint("extended.no_such_survey_seeds_module")


def test_the_seeds_are_disjoint_from_f13s_block_once_it_lands() -> None:
    if importlib.util.find_spec("extended.survey_seeds") is None:
        pytest.skip("extended/survey_seeds.py (F-13's block) is not on master yet: the check runs once it lands")
    import extended.survey_seeds as F                                      # noqa: PLC0415
    assert D.block_collisions(F.BLOCK) == []
    D.refuse_unless_f13_disjoint()


# --------------------------------------------------------------------------- the deciding rules


def test_j_prime_and_the_floors(plan_out: str) -> None:
    """B-3; N-2: D3's and the full-J check's replicates are histories, one seed set each."""
    assert D.J_PRIME == 100 and D.D1_N_MIN >= 200
    assert D.D1_R_CLASS * ((D.D1_M // 2) // D.J_PRIME) >= D.D1_N_MIN
    assert D.D3_R_CLASS >= D.D3_N_MIN and D.PIPE_R >= D.PIPE_N_MIN and D.FULLJ_R >= D.FULLJ_N_MIN
    for c in D.CLASSES:
        arms = D.STREAMS[f"D3 {c} arms coin"]
        assert arms.ranges["seed_index"] == (0, D.J) and arms.ranges["history"][1] - arms.ranges["history"][0] == \
            D.D3_R_CLASS
    assert D.STREAMS["full-J coin"].ranges["seed_index"] == (0, D.J)


def test_the_power_line_rule_is_one_sided_095_with_no_split() -> None:
    """N-3 (E-316 (3)(a)): one-sided 0.95, no Bonferroni; E-015 at its point estimate."""
    assert RU.POWER_CONF == 0.95
    c = RU.smallest_passing(D.D3_R_CLASS)
    assert RU.power_line_passes(c, D.D3_R_CLASS) and not RU.power_line_passes(c - 1, D.D3_R_CLASS)
    n = D.D3_R_CLASS
    assert RU.e015_passes(round(RU.PI * n), n) and not RU.e015_passes(round(RU.PI * n) - 1, n)
    assert RU.pass_prob(n, c, RU.PI) <= 1 - RU.POWER_CONF + 1e-12      # a line at exactly pi* passes at most 0.05


def test_the_planted_control_of_varying_power_fails_at_the_declared_rate() -> None:
    """N-2's planted control (E-316 (3)(b)): power varying by history with its average below pi* passes the
    history-replicate rule with at most 0.05, for the declared law and a grid of two-point laws; the same line pooled
    as 20 seed sets on each of 10 histories passes more often (the control tells the two apart)."""
    n, c = D.D3_R_CLASS, RU.smallest_passing(D.D3_R_CLASS)
    law = RU.CONTROL_LAW
    assert RU.law_mean(law) < RU.PI
    assert RU.pass_prob(n, c, RU.law_mean(law)) <= 1 - RU.POWER_CONF
    assert RU.clustered_pass_prob(10, 20, law, RU.smallest_passing(10 * 20)) > 1 - RU.POWER_CONF
    for hi in (0.9, 0.95, 0.99):
        for lo in (0.3, 0.5, 0.6):
            m = 0.5 * (hi + lo)
            if m < RU.PI:
                assert RU.pass_prob(n, c, m) <= 1 - RU.POWER_CONF


def test_the_lax_controls_deciding_levels_are_those_the_plan_prints_at_099(text: str, plan_out: str) -> None:
    probs = {}
    for lv, p in re.findall(r"level=(\S+)\s+smallest.*?flagged with probability (\S+)", plan_out):
        probs.setdefault(float(lv), []).append(float(p))
    deciding = sorted(lv for lv, ps in probs.items() if min(ps) >= 0.99)
    assert deciding == [0.01, 0.05]
    assert "(0.05 and 0.01), beside at 0.001" in _flat(text)


def test_the_deciding_set_and_the_headroom(text: str) -> None:
    flat = _flat(text)
    assert "**Each power line passes when the one-sided Clopper-Pearson lower bound of its rate at 0.95 is at least" in flat
    assert "with no split**" in flat and "**at delta\\* itself**" in flat and "1 - 0.05 / 13" not in flat
    assert "decided **at its point estimate**" in flat and "**The history is the replicate**" in flat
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
    assert "**0.05**" in g and "**21**" in g and "H3-D's own" in g and "F-13 l.762" not in g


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
                   "**the outcome of a world**", "**the deciding rule**", "**The reduced form, declared now, and its",
                   "the pipeline is never dropped", "**Two histories a world, from distinct keys:**", "**The embargo:**",
                   "a seed range disjoint from every search-stage coin**", "`PIPE_JOURNEY_MAX_HOURS`",
                   "**F-13's code at the build commit its pinning row names**", "**The power is reported per stage"):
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
    planted = text.replace("11 + 2 = **13 deciding rates**", "11 + 2 = **14 deciding rates**", 1)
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
    used = set()
    for unit in _units(t):
        if any(d >= HELD_FIRST for d in re.findall(r"\b(20\d\d-\d\d-\d\d)\b", unit)):
            hit = [x for x in DATE_STATEMENTS if x in _flat(unit)]
            if len(hit) != 1:
                out.append(unit[:120])
            used.update(hit)
    out += [f"a declared date statement no longer in the text: {x[:60]}" for x in DATE_STATEMENTS if x not in used]
    return out


def test_no_held_out_or_confirmation_read(text: str) -> None:
    assert held_out_problems(text) == []


def test_the_held_out_check_fails_on_a_plain_read(text: str) -> None:
    planted = text.replace("## 16. The run order", "D2 reads the sessions from 2024-01-02.\n\n## 16. The run order", 1)
    assert held_out_problems(planted)
    planted = text.replace("## 16. The run order", "Never mind: D2 is never read from 2024-01-02 on, except its bars."
                           "\n\n## 16. The run order", 1)
    assert held_out_problems(planted), "a never-read sentence that reads is caught (n-12)"


def test_the_search_years_bound_every_read(text: str) -> None:
    flat = _flat(text)
    assert "the search years only (2020-01-02 to 2023-12-29)" in flat
    assert "NQ from 2026-07-17, never read" in flat
    assert "**the session calendar's dates only**" in flat


# --------------------------------------------------------------------------- the draft's status


def test_the_draft_status_and_its_pin_name(text: str) -> None:
    assert DRAFT.name.startswith("DRAFT_") and "a draft" in text.split("\n")[2] and "text 3" in text.split("\n")[2]
    assert PIN_NAME in _flat(text)
    from tests.test_declarations_fixed import PIN
    assert PIN.fullmatch(f"`{PIN_NAME}` sha256 `{'0' * 64}`")


def test_the_family_level_is_fixed_at_the_k_current(text: str) -> None:
    row = next(line for line in text.split("\n") if line.startswith("| the family level |"))
    assert "**k = 13**" in row and "re-declared under a new row" in row and "never adjusted at run time" in row


def test_e314_is_cited_by_its_rulings_items(text: str) -> None:
    """n-1: E-314's rulings are (3)(a) to (i); no bare (1), (2), (6), (7) or (9)."""
    assert not re.search(r"E-314 \((?:1|2|5|6|7|8|9)\)", text)
    assert "E-314 (3)(d)" in text and "E-314 (3)(b)" in text


def test_the_plan_prints_the_gates_joint_pass_and_the_control(plan_out: str) -> None:
    """N-3: the joint pass probability and the false-fail budget at declared true powers; the effective power."""
    assert "The gate's joint pass probability" in plan_out and "total false-fail budget" in plan_out
    assert "the effective power demanded beside pi*" in plan_out and "The planted control (N-2)" in plan_out
    assert "The pipeline's layout (N-1)" in plan_out


def _joint_rule_holds(n: int, margin: float) -> bool:
    tgt = RU.PI + margin
    return all(RU.joint_pass_prob(m, tgt) >= RU.SIZE_PROB for m in range(n, RU.SIZE_HOLD * n + 1))


def test_d3s_size_is_the_joint_rules_and_minimal() -> None:
    """E-316 (3)(f) as amended: D3's histories a class (and the pipeline's worlds) are the least size from the floor at
    which all 11 power lines pass together with probability at least 0.8 at pi* + 0.03, held to twice it; one size
    less fails the rule; the bound itself is unchanged."""
    n = D.D3_R_CLASS
    assert RU.GATE_POWER_LINES == 11 and n == RU.least_histories() and D.PIPE_R == n
    assert n >= D.D3_N_MIN == RU.SIZE_FLOOR == 200
    assert _joint_rule_holds(n, RU.SIZE_MARGIN)
    assert n - 1 < RU.SIZE_FLOOR or not _joint_rule_holds(n - 1, RU.SIZE_MARGIN)
    assert RU.line_pass_prob(n, RU.PI + RU.SIZE_MARGIN) ** 11 == pytest.approx(RU.joint_pass_prob(n, RU.PI + 0.03))
    assert RU.POWER_CONF == 0.95 and (RU.SIZE_MARGIN, RU.SIZE_PROB) == (0.03, 0.8)


def test_the_fallback_is_declared_by_the_same_rule() -> None:
    """The fallback margin 0.05, declared now, sized by the same joint rule; the budget the lead's 96 hours."""
    nf = D.D3_R_CLASS_FALLBACK
    assert RU.SIZE_MARGIN_FALLBACK == 0.05 and nf == RU.least_histories(margin=0.05)
    assert _joint_rule_holds(nf, 0.05) and (nf - 1 < RU.SIZE_FLOOR or not _joint_rule_holds(nf - 1, 0.05))
    assert nf <= D.D3_R_CLASS and D.D3_BUDGET_HOURS == 96
    # the fallback reads each class's first nf histories of the declared range: inside the declared streams
    for c in D.CLASSES:
        lo, hi = D.STREAMS[f"D3 {c} arms coin"].ranges["history"]
        assert lo + nf <= hi


def test_the_size_rule_refuses_a_loosened_target() -> None:
    """A planted control: at a margin of zero no size meets the rule (a line at exactly pi* passes the bound with at
    most 0.05), so `least_histories` refuses rather than return a size."""
    with pytest.raises(ValueError):
        RU.least_histories(margin=0.0, cap=400)


def test_section_10_states_the_size_rule_and_the_line_count(text: str) -> None:
    sec10 = _flat(text[text.index("\n## 10. "):text.index("\n## 11. ")])
    assert "**D3's histories a class are a searched size (E-316 (3)(f), as amended):**" in sec10
    assert "**The size is set by the joint pass, not by one line:**" in sec10
    assert "Harris's inequality; the FKG inequality on a product measure" in sec10
    assert "**The fallback, declared now:**" in sec10 and "**chosen by price alone, before any D3 outcome**" in sec10
    assert "**the rule is never loosened to fit**" in sec10 and "`D3_BUDGET_HOURS`" in sec10
    assert "**The pipeline's worlds are sized by the joint rule, not by the reduced form's threshold:**" in sec10
    assert "**Why 11 lines where text 2 had 13:**" in sec10
