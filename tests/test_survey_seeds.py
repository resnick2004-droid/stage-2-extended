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

pytestmark = pytest.mark.records  # Q-240: reads a records file (scripts/records_scan.py)

ROLES = SVS.ROLES
U = dict(history=0, seed_index=0, start=0, underlying=1, moment=0, draw_kind=K.RACE)


def _spec() -> dict:
    return {
        "survey": {"seed": ROLES["survey_topstep_sample"]},
        "baselines": {"seed": ROLES["survey_topstep_coins"]},
        "rounds": {"seed": ROLES["survey_topstep_fit"]},
        "plateau": {"seed": ROLES["survey_topstep_plateau"], "seeds": list(SVS.plateau_range())},
        "protocol": {"seeds": list(SVS.index_range("deciding"))},
        "finalists": {"reread_seeds": list(SVS.index_range("reread"))},
        "screen": {"seeds": list(SVS.screen_range(SVS.SCREEN_SEED_COUNT[0])), "start_stride": SVS.SCREEN_STRIDE[0]},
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
    d, r = (set(SVS.index_range(k)) for k in ("deciding", "reread"))
    assert (len(d), len(r)) == (16, 64) and not (d & r)
    lo, hi = SVS.SCREEN_SEED_COUNT
    for n in (lo, hi):                                  # E-326 (3): every screen size of the band, its own indices
        sc = set(SVS.screen_range(n))
        assert len(sc) == n and not (d & sc) and not (r & sc) and min(sc) == max(d | r) + 1
    for bad in (lo - 1, hi + 1, True, 16.0):
        with pytest.raises(SVS.ProvenanceRefused, match="E-326"):
            SVS.screen_range(bad)
    for k in ("whole", "screen"):                       # the screen's indices are never a fixed range (E-326 (3))
        with pytest.raises(SVS.ProvenanceRefused):
            SVS.index_range(k)


def test_the_screen_size_is_read_from_the_spec_inside_the_operators_band():
    """E-326 (3): the screen's seed count and start stride are the spec's, each inside its band; a planted size off the
    band refuses, and a mutant that reads a fixed size admits the spec's own size no more (killed)."""
    lo, hi = SVS.SCREEN_SEED_COUNT
    s_lo, s_hi = SVS.SCREEN_STRIDE
    for n, stride in ((lo, s_lo), (hi, s_hi), (lo + 3, s_lo + 2)):
        sc = {"seeds": list(SVS.screen_range(n)), "start_stride": stride}
        assert SVS.check_screen_size(sc) == {"seeds": n, "start_stride": stride}
    plants = [{"seeds": list(SVS.screen_range(lo))[:-1], "start_stride": s_lo},            # too few
              {"seeds": list(SVS.screen_range(lo)) + [max(SVS.screen_range(hi)) + 1] * (hi - lo + 1),
               "start_stride": s_lo},                                                       # too many
              {"seeds": list(SVS.screen_range(lo)), "start_stride": s_lo - 1},              # stride below
              {"seeds": list(SVS.screen_range(lo)), "start_stride": s_hi + 1},              # stride above
              {"seeds": [i + 1 for i in SVS.screen_range(lo)], "start_stride": s_lo},       # off its indices
              {"seeds": list(SVS.screen_range(lo)), "start_stride": True}, None]
    for p in plants:
        with pytest.raises(SVS.ProvenanceRefused):
            SVS.check_screen_size(copy.deepcopy(p))
    m = _edit("check_screen_size", "not lo <= stride <= hi", "False")
    m(copy.deepcopy(plants[2]))                                              # the band dropped: the mutant admits it


def test_the_spec_seeds_are_the_roles_and_a_planted_defect_refuses():
    assert SVS.check_spec_seeds(_spec())["rounds.seed"] == ROLES["survey_topstep_fit"]
    plants = []
    a = _spec(); a["rounds"]["seed"] = ROLES["survey_topstep_plateau"]; plants.append(a)
    b = _spec(); b["survey"]["seed"] = ROLES["survey_topstep_heldout"]; plants.append(b)
    c = _spec(); c["parts"]["runner"]["params"]["coin_role"] = "h4b_coins"; plants.append(c)
    d = _spec(); d["screen"]["seeds"] = d["screen"]["seeds"][:-1] + [d["screen"]["seeds"][-1] + 1]; plants.append(d)
    o = _spec(); o["screen"]["seeds"] = o["screen"]["seeds"][:-1] + [15]; plants.append(o)       # an overlap
    w = _spec(); w["screen"]["start_stride"] = SVS.SCREEN_STRIDE[1] + 1; plants.append(w)        # E-326 (3)
    x = _spec(); x["protocol"]["seeds"] = x["protocol"]["seeds"][1:]                         # one fewer
    plants.append(x)                                                                            # a fixed range left
    e = _spec(); e["baselines"]["seed"] = True; plants.append(e)
    p = _spec(); p["plateau"]["seeds"] = list(SVS.index_range("reread"))[16:32]; plants.append(p)   # Q-247: off its range
    q = _spec(); del q["plateau"]["seeds"]; plants.append(q)                                       # Q-247: undeclared
    for p in plants:
        with pytest.raises(SVS.ProvenanceRefused):
            SVS.check_spec_seeds(copy.deepcopy(p))
    for old, new, plant in (("got != ROLES[role]", "got != got", a), ("if coin_role != COIN_ROLE:", "if False:", c),
                            ("tuple(got) != index_range(size)", "False", x),
                            ("check_screen_size(spec.get(\"screen\"))", "None", w)):
        _edit("check_spec_seeds", old, new)(copy.deepcopy(plant))           # each mutant admits its defect: killed


def test_the_real_bar_identities_draw_their_own_declared_role():
    """The red team's m-5 (E-329): the real-bar identities' role is one of the block's, issued and checked to draw coin
    keys in its own part SV-I only, disjoint from H3's and H4's (`collisions`), and its seed is written nowhere but this
    module (the repository's code and tests scanned for its decimal form, built here from the table, never typed)."""
    from pathlib import Path

    role = SVS.IDENTITY_ROLE
    assert role in ROLES and SVS.STATUS[role].startswith("identity") and role in SVS.ROLE_USE
    seed, part = SVS.identity_coin()
    assert SVS.is_issued(seed) and seed.role == role and part == SVS.PARTS["SV-I"]
    assert len(set(SVS.PARTS.values())) == len(SVS.PARTS) and SVS.collisions() == []
    for other in ("SV-C", "SV-T"):
        with pytest.raises(SVS.ProvenanceRefused, match="m-9"):
            SVS.check_use(seed, "coin", SVS.PARTS[other])
    with pytest.raises(SVS.ProvenanceRefused, match="m-9"):
        SVS.check_use(SVS.issue("survey_topstep_coins"), "coin", part)
    root = Path(__file__).resolve().parent.parent
    text = str(int(ROLES[role]))
    hits = [str(p.relative_to(root)) for d in ("extended", "tests", "scripts", "identity") for p in (root / d).rglob("*.py")
            if text in p.read_text(encoding="utf-8", errors="replace")]
    assert hits == [str(Path("extended") / "survey_seeds.py")], hits


def test_q247_the_plateau_reads_the_first_16_reread_indices_and_the_pilot_its_own_role():
    """Q-247 items 1 and 2: the plateau's indices are the first `PLATEAU_SEED_COUNT` of the re-read range (the deciding
    size's count; fresh: disjoint from the deciding and screen indices); the runtime pilot draws from its own role in
    its own part SV-P, one of the block's ten (a spare taken), checked before any draw, refused in another part."""
    pl, d, r = set(SVS.plateau_range()), set(SVS.index_range("deciding")), SVS.index_range("reread")
    assert SVS.PLATEAU_SEED_COUNT == len(d) == len(pl) and tuple(sorted(pl)) == r[:SVS.PLATEAU_SEED_COUNT]
    assert not pl & d and not pl & set(SVS.screen_range(SVS.SCREEN_SEED_COUNT[0]))
    role = SVS.PILOT_ROLE
    assert role in ROLES and SVS.STATUS[role].startswith("pilot") and "reports no measure" in SVS.STATUS[role]
    seed, part = SVS.pilot_coin()
    assert SVS.is_issued(seed) and seed.role == role and part == SVS.PARTS["SV-P"] and SVS.collisions() == []
    assert len(set(SVS.PARTS.values())) == len(SVS.PARTS)
    for other in ("SV-C", "SV-T", "SV-I"):
        with pytest.raises(SVS.ProvenanceRefused):
            SVS.check_use(seed, "coin", SVS.PARTS[other])
    with pytest.raises(SVS.ProvenanceRefused):
        SVS.check_use(SVS.issue("survey_topstep_coins"), "coin", part)
    assert sum(1 for s in SVS.STATUS.values() if s == "spare, drawn by nothing") == 2      # SEED-6 and one more
