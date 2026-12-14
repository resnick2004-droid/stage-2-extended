"""Q-297b item 11 (E-413): the combined survey's seed module, `extended/combined_seeds.py` -- section 12's block under
roles and part ids of its own, as `extended/survey_seeds.py` registers F-13's (E-313 (1)).

* **The block is section 12's, row for row:** the module's ten seeds, in role order, equal the declaration's table
  rows read from its text (`section_12_rows`), each row's role text naming the role the module gives it; a planted
  swap of two roles is found.
* **Roles:** every role drawn by nothing (SEED-0, SEED-2, SEED-4, SEED-5, the reserved eighth, the spare) refuses at
  `issue`; the issued roles draw only their kinds in their parts; a literal of the block (an int, not issued) cannot
  draw; a mutant that drops the provenance check admits one (killed).
* **Disjoint:** no role, seed or part id shared with `three_way_seeds` (H3's, H4's) or `survey_seeds` (F-13's); none
  in a three-way block; each planted collision refuses, and a mutant blind to part ids misses one (killed).
* **The sizes:** deciding 0-15, re-read 16-79, screen 80-95, disjoint; the plateau the re-read's first 16; the
  pre-gate reading keyed as the deciding size; a planted overlap is found.

This file holds no literal of the block and builds none by arithmetic (it reads the module's table and the text).
"""
from __future__ import annotations

import inspect
import textwrap

import pytest

from extended import combined_seeds as CSS
from extended import survey_seeds as SVS
from extended import three_way_keys as K
from extended import three_way_seeds as H3S

U = dict(history=0, seed_index=0, start=0, underlying=1, moment=0, draw_kind=K.RACE)
#: section 12's row text each role must carry (its SEED name or its words)
ROW_TEXT = {"combined_tests": "the unit tests of this family's build", "combined_grid": "`SEED-0`",
            "combined_coins": "`SEED-1`", "combined_surrogate": "`SEED-2`", "combined_plateau": "`SEED-3`",
            "combined_heldout": "`SEED-4`", "combined_reserved_5": "`SEED-5`",
            "combined_identity": "the real-bar identities and heavy checks", "combined_reserved_8": "reserved",
            "combined_spare_9": "spare"}
DRAWN_BY_NOTHING = ("combined_grid", "combined_surrogate", "combined_heldout", "combined_reserved_5",
                    "combined_reserved_8", "combined_spare_9")


def _edit(fn_name: str, old: str, new: str):
    src = textwrap.dedent(inspect.getsource(getattr(CSS, fn_name)))
    assert src.count(old) == 1, (fn_name, old)
    ns: dict = {}
    exec(compile("from __future__ import annotations\n" + src.replace(old, new), CSS.__file__, "exec"), CSS.__dict__,
         ns)
    return ns[fn_name]


def _row_problems(rows, roles) -> list[str]:
    out = []
    if [s for s, _ in rows] != [roles[r] for r in CSS.ROLE_ORDER]:
        out.append("the seeds are not section 12's rows in order")
    for (_, text), role in zip(rows, CSS.ROLE_ORDER):
        if ROW_TEXT[role] not in text:
            out.append(f"{role}: section 12's row reads {text[:60]!r}")
    return out


def test_the_block_is_section_12s_rows_in_order():
    rows = CSS.section_12_rows()
    assert len(rows) == 10 and _row_problems(rows, CSS.ROLES) == []
    vals = [CSS.ROLES[r] for r in CSS.ROLE_ORDER]
    assert vals == list(range(vals[0], vals[0] + 10)) and set(CSS.STATUS) == set(CSS.ROLES)
    swapped = dict(CSS.ROLES)
    swapped["combined_coins"], swapped["combined_grid"] = swapped["combined_grid"], swapped["combined_coins"]
    assert _row_problems(rows, swapped)                                      # a planted swap is found
    bad = list(rows)
    bad[2] = (bad[2][0], "the surrogate")                                    # a planted row text is found
    assert _row_problems(bad, CSS.ROLES)


def test_roles_drawn_by_nothing_refuse_and_the_rest_issue():
    for role in DRAWN_BY_NOTHING:
        assert CSS.drawn_by_nothing(role)
        with pytest.raises(CSS.ProvenanceRefused, match="drawn by nothing"):
            CSS.issue(role)
    for role in ("combined_tests", "combined_coins", "combined_identity", "combined_plateau"):
        s = CSS.issue(role)
        assert int(s) == CSS.ROLES[role] and s.role == role and CSS.is_issued(s)
    for role in ("survey_topstep_coins", "h4b_coins", "nope"):
        with pytest.raises(CSS.ProvenanceRefused):
            CSS.issue(role)
    with pytest.raises(CSS.ProvenanceRefused, match="made only by"):
        CSS.CombinedSeed(CSS.ROLES["combined_coins"], "combined_coins")


def test_a_literal_cannot_draw_and_each_role_draws_only_its_kinds_and_parts():
    raw = int(CSS.issue("combined_coins"))
    with pytest.raises(CSS.ProvenanceRefused, match="not issued"):
        CSS.seed_key(raw, "coin", part=CSS.PARTS["CS-C"], **U)
    key = CSS.seed_key(CSS.issue("combined_coins"), "coin", part=CSS.PARTS["CS-C"], **U)
    assert list(key) == list(K.seed_key(raw, "coin", part=CSS.PARTS["CS-C"], **U))
    for role, kind, part in (("combined_coins", "coin", "CS-T"), ("combined_coins", "history", "CS-C"),
                             ("combined_tests", "coin", "CS-C"), ("combined_identity", "coin", "CS-C"),
                             ("combined_plateau", "coin", "CS-T")):
        with pytest.raises(CSS.ProvenanceRefused):
            fields = dict(history=0) if kind == "history" else U
            CSS.seed_key(CSS.issue(role), kind, part=CSS.PARTS[part], **fields)
    CSS.seed_key(CSS.issue("combined_tests"), "coin", part=CSS.PARTS["CS-T"], **U)
    CSS.seed_key(CSS.issue("combined_identity"), "coin", part=CSS.PARTS["CS-I"], **U)
    assert CSS.coin() == (CSS.ROLES["combined_coins"], CSS.PARTS["CS-C"])
    assert CSS.coin(CSS.IDENTITY_ROLE)[1] == CSS.PARTS["CS-I"] and CSS.coin(CSS.TESTS_ROLE)[1] == CSS.PARTS["CS-T"]
    with pytest.raises(CSS.ProvenanceRefused):
        CSS.coin(CSS.PLATEAU_ROLE)
    m = _edit("seed_key", "    if int(seed) in BLOCK:", "    if False:")
    m(raw, "coin", part=CSS.PARTS["CS-C"], **U)                             # the mutant admits a literal: killed


def test_disjoint_from_every_other_seed_module_and_planted_collisions_refuse():
    assert CSS.collisions() == []
    for other in (H3S.BLOCK, H3S.H4_BLOCK, SVS.BLOCK):
        assert not (CSS.BLOCK & other)
    assert not any(H3S.in_block(s) for s in CSS.BLOCK)
    assert not (set(CSS.PARTS.values()) & (set(H3S.PARTS.values()) | set(SVS.PARTS.values())))
    plants = [({**SVS.ROLES, "combined_coins": 1}, None),                     # a role name
              ({**SVS.ROLES, "x": CSS.ROLES["combined_coins"]}, None),          # a seed
              (None, {**H3S.PARTS, "X": CSS.PARTS["CS-C"]}),                     # a part id
              (None, {**SVS.PARTS, "CS-T": 99})]                                 # a part name
    for roles, parts in plants:
        assert CSS.collisions(roles, parts)
        with pytest.raises(CSS.ProvenanceRefused, match="collides"):
            CSS.check_disjoint(roles, parts)
    m = _edit("collisions", '    out += [f"part id {i}" for i in set(PARTS.values()) & set(parts.values())]\n', "\n")
    assert m(None, {**H3S.PARTS, "X": CSS.PARTS["CS-C"]}) == []              # the mutant misses it: killed


def test_the_sizes_are_section_6s_and_disjoint():
    d, r, s = (CSS.index_range(k) for k in ("deciding", "reread", "screen"))
    assert (d[0], d[-1], len(d)) == (0, 15, 16) and (r[0], r[-1], len(r)) == (16, 79, 64)
    assert (s[0], s[-1], len(s)) == (80, 95, 16)
    assert not (set(d) & set(r)) and not (set(d) & set(s)) and not (set(r) & set(s))
    assert CSS.plateau_range() == tuple(range(16, 32)) and CSS.pre_gate_range() == d
    assert CSS.START_STRIDE == {"screen": 10, "deciding": 5, "reread": 5}
    assert CSS.ranges_problems() == []
    assert CSS.ranges_problems({"deciding": (0, 15), "reread": (15, 79)})   # a planted overlap is found
    with pytest.raises(CSS.ProvenanceRefused):
        CSS.index_range("whole")


def test_the_module_writes_no_literal_of_the_block():
    src = inspect.getsource(CSS)
    for s in CSS.BLOCK:
        assert str(s) not in src


def test_part2_ledger_labels_and_the_world_coin():
    """Q-297b part 2: the cell ledger's role labels are the three roles section 12 draws by nothing or by the ledger,
    each the role's own block value, never a key; a world's coin source issues only its declared roles."""
    got = {r: CSS.ledger_label(r) for r in CSS.LEDGER_LABELS}
    assert got == {r: CSS.ROLES[r] for r in CSS.LEDGER_LABELS}
    assert sorted(v % 10 for v in got.values()) == [1, 3, 4]
    for planted in ("combined_coins", "combined_tests", "no_such_role"):          # a drawing role is no label
        with pytest.raises(CSS.ProvenanceRefused):
            CSS.ledger_label(planted)
    with pytest.raises(CSS.ProvenanceRefused):
        CSS.seed_key(got["combined_grid"], "coin", part=CSS.PARTS["CS-C"])       # a label never keys a draw
    seed, part = CSS.world_coin(CSS.TESTS_ROLE, True)
    assert (seed.role, part) == (CSS.TESTS_ROLE, CSS.PARTS["CS-T"])
    assert CSS.world_coin(CSS.COIN_ROLE, False)[1] == CSS.PARTS["CS-C"]
    for role, synthetic in ((CSS.COIN_ROLE, True), (CSS.TESTS_ROLE, False), ("combined_plateau", False)):
        with pytest.raises(CSS.ProvenanceRefused):
            CSS.world_coin(role, synthetic)
