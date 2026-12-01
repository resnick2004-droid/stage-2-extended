"""Q-234 item 8 (E-313): the Topstep survey's seed block in its own module, `extended/survey_seeds.py`. Every role
issued, role-checked and refused as H3's and H4's are; its roles, seeds and part ids disjoint from
`three_way_seeds`' (a planted collision refuses); the spec block's seeds checked against the roles. This file holds
no literal of the block (it reads the module's table), and no seed is built by arithmetic here.
"""
from __future__ import annotations

import copy
import inspect
import textwrap

import pytest

from extended import survey_seeds as SVS
from extended import three_way_keys as K
from extended import three_way_seeds as H3S

ROLES = SVS.ROLES
U = dict(history=0, seed_index=0, start=0, underlying=1, moment=0, draw_kind=K.RACE)


def _spec() -> dict:
    return {
        "survey": {"seed": ROLES["survey_topstep_sample"]},
        "baselines": {"seed": ROLES["survey_topstep_coins"]},
        "rounds": {"seed": ROLES["survey_topstep_fit"]},
        "plateau": {"seed": ROLES["survey_topstep_plateau"]},
        "protocol": {"seeds": list(SVS.index_range("deciding"))},
        "finalists": {"reread_seeds": list(SVS.index_range("reread"))},
        "screen": {"seeds": list(SVS.index_range("screen"))},
        "parts": {"runner": {"params": {"coin_role": "survey_topstep_coins"}}},
    }


def _edit(fn_name: str, old: str, new: str):
    src = textwrap.dedent(inspect.getsource(getattr(SVS, fn_name)))
    assert src.count(old) == 1, (fn_name, old)
    ns: dict = {}
    exec(compile("from __future__ import annotations\n" + src.replace(old, new), SVS.__file__, "exec"), SVS.__dict__,
         ns)
    return ns[fn_name]


def test_the_block_is_ten_consecutive_seeds_in_section_12s_order():
    vals = sorted(ROLES.values())
    assert len(vals) == 10 and vals == list(range(vals[0], vals[0] + 10))
    order = ["survey_topstep_tests", "survey_topstep_sample", "survey_topstep_coins", "survey_topstep_fit",
             "survey_topstep_plateau", "survey_topstep_heldout"]
    assert [ROLES[r] for r in order] == vals[:6] and set(SVS.STATUS) == set(ROLES)


def test_disjoint_from_three_way_seeds_and_a_planted_collision_refuses():
    assert SVS.collisions() == []
    assert not (SVS.BLOCK & H3S.BLOCK) and not (SVS.BLOCK & H3S.H4_BLOCK)
    assert not (set(SVS.PARTS.values()) & set(H3S.PARTS.values())) and not (set(SVS.PARTS) & set(H3S.PARTS))
    assert not any(H3S.in_block(s) for s in SVS.BLOCK)
    plants = [({**H3S.ROLES, "survey_topstep_fit": 1}, None),                       # a role name
              ({**H3S.ROLES, "x": ROLES["survey_topstep_coins"]}, None),            # a seed
              (None, {**H3S.PARTS, "X": SVS.PARTS["SV-C"]}),                        # a part id
              (None, {**H3S.PARTS, "SV-T": 99})]                                    # a part name
    for roles, parts in plants:
        assert SVS.collisions(roles, parts)
        with pytest.raises(SVS.ProvenanceRefused, match="E-313"):
            SVS.check_disjoint(roles, parts)
    m = _edit("collisions", '    out += [f"part id {i}" for i in set(PARTS.values()) & set(other_parts.values())]\n',
              "\n")
    assert m(None, {**H3S.PARTS, "X": SVS.PARTS["SV-C"]}) == []                    # the mutant misses it: killed


def test_each_issued_role_carries_its_role_and_the_rest_refuse():
    for role in ("survey_topstep_tests", "survey_topstep_sample", "survey_topstep_coins", "survey_topstep_fit",
                 "survey_topstep_plateau"):
        s = SVS.issue(role)
        assert int(s) == ROLES[role] and s.role == role and SVS.is_issued(s)
    for role in ("survey_topstep_heldout", "survey_topstep_spare_6", "survey_topstep_spare_9", "h4b_coins"):
        with pytest.raises(SVS.ProvenanceRefused):
            SVS.issue(role)
    with pytest.raises(SVS.ProvenanceRefused, match="made only by"):
        SVS.SurveySeed(ROLES["survey_topstep_coins"], "survey_topstep_coins")


def test_a_literal_of_the_block_cannot_draw_and_the_roles_draw_only_their_kinds_and_parts():
    raw = int(SVS.issue("survey_topstep_coins"))
    with pytest.raises(SVS.ProvenanceRefused, match="not issued"):
        SVS.seed_key(raw, "coin", part=SVS.PARTS["SV-C"], **U)
    key = SVS.seed_key(SVS.issue("survey_topstep_coins"), "coin", part=SVS.PARTS["SV-C"], **U)
    assert list(key) == list(K.seed_key(raw, "coin", part=SVS.PARTS["SV-C"], **U))    # H3's builder, unchanged
    with pytest.raises(SVS.ProvenanceRefused, match="m-9"):
        SVS.seed_key(SVS.issue("survey_topstep_coins"), "coin", part=SVS.PARTS["SV-T"], **U)
    with pytest.raises(SVS.ProvenanceRefused, match="m-9"):
        SVS.seed_key(SVS.issue("survey_topstep_coins"), "history", part=SVS.PARTS["SV-C"], history=0)
    with pytest.raises(SVS.ProvenanceRefused, match="m-9"):
        SVS.seed_key(SVS.issue("survey_topstep_tests"), "coin", part=SVS.PARTS["SV-C"], **U)
    SVS.seed_key(SVS.issue("survey_topstep_tests"), "coin", part=SVS.PARTS["SV-T"], **U)
    for role in ("survey_topstep_sample", "survey_topstep_fit", "survey_topstep_plateau"):
        with pytest.raises(SVS.ProvenanceRefused, match="m-9"):
            SVS.seed_key(SVS.issue(role), "coin", part=SVS.PARTS["SV-T"], **U)
    m = _edit("seed_key", "    if int(seed) in BLOCK:", "    if False:")
    m(raw, "coin", part=SVS.PARTS["SV-C"], **U)                                    # the mutant admits a literal


def test_the_three_index_ranges_are_disjoint_and_the_declared_sizes():
    d, r, sc = (set(SVS.index_range(k)) for k in ("deciding", "reread", "screen"))
    assert (len(d), len(r), len(sc)) == (16, 64, 4) and not (d & r) and not (d & sc) and not (r & sc)
    with pytest.raises(SVS.ProvenanceRefused):
        SVS.index_range("whole")


def test_the_spec_seeds_are_the_roles_and_a_planted_defect_refuses():
    assert SVS.check_spec_seeds(_spec())["rounds.seed"] == ROLES["survey_topstep_fit"]
    plants = []
    a = _spec(); a["rounds"]["seed"] = ROLES["survey_topstep_plateau"]; plants.append(a)
    b = _spec(); b["survey"]["seed"] = ROLES["survey_topstep_heldout"]; plants.append(b)
    c = _spec(); c["parts"]["runner"]["params"]["coin_role"] = "h4b_coins"; plants.append(c)
    d = _spec(); d["screen"]["seeds"] = d["screen"]["seeds"][:-1] + [84]; plants.append(d)       # off its range
    o = _spec(); o["screen"]["seeds"] = o["screen"]["seeds"][:-1] + [15]; plants.append(o)       # an overlap
    e = _spec(); e["baselines"]["seed"] = True; plants.append(e)
    for p in plants:
        with pytest.raises(SVS.ProvenanceRefused):
            SVS.check_spec_seeds(copy.deepcopy(p))
    for old, new, plant in (("got != ROLES[role]", "got != got", a), ("if coin_role != COIN_ROLE:", "if False:", c),
                            ("tuple(got) != index_range(size)", "False", d)):
        _edit("check_spec_seeds", old, new)(copy.deepcopy(plant))           # each mutant admits its defect: killed
