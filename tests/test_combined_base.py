"""Q-297b fix round 1 (the red team's B-2 and m-8): the combined survey's base design built in code
(`extended/combined_base.py`) -- `grid.fixed` held key for key to section 3's values and to the code that reads them,
the base built on F-13's five-slot space (the synthetic S1 reading, `survey_route_world.s1_loaded`) and a hand-built
region shaped like the real map's, S1's stops by section 3's arithmetic written out here, every cell's design admitted
by the route's space, and planted bases (T4 = 3, a dropped session, another stop, another lever) refused, each named.
No bar, no outcome, no result file.
"""
from __future__ import annotations

import copy
import re
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
for p in (str(ROOT), str(ROOT / "tests")):
    if p not in sys.path:
        sys.path.insert(0, p)

from extended import combined_base as CBS  # noqa: E402
from extended import combined_space as CSP  # noqa: E402
from extended import combined_survey as CV  # noqa: E402
from extended import resolution_range as RES  # noqa: E402
from extended import search_space as SS  # noqa: E402
from extended import survey_parts as SP  # noqa: E402

import survey_route_world as RW  # noqa: E402

DRAFT = ROOT / "prereg" / "DRAFT_F-XX_combined_survey.md"
#: the hand region's shapes: each session's k*(w) as a fraction of its box at the five grid w (None: no feasible k)
SHAPES = {"evening": (0.6, 0.5, 0.4, 0.3, None), "asia": (0.3, 0.2, None, None, None),
          "london": (0.9, None, None, None, None), "ny_am": (0.9, 0.8, 0.7, 0.6, 0.5), "ny_pm": (None,) * 5}


@pytest.fixture(scope="module")
def spec():
    return CV.load_spec(DRAFT.read_bytes())


@pytest.fixture(scope="module")
def world():
    with RW.s1_loaded():
        sp = CBS.survey_space()
        s2 = sp.dim("S2")
        ws = RES.w_grid(float(s2.lo), float(s2.hi))
        boxes, envs = {}, {}
        for sl in sp.slots:
            d1 = sp.dim(SS.slot_dim(sl.name, "S1"))
            lo, hi = float(d1.lo), float(d1.hi)
            boxes[sl.session] = (lo, hi)
            envs[sl.session] = tuple(None if f is None else lo + f * (hi - lo) for f in SHAPES[sl.session])
        region = RES.Region(boxes, tuple(ws), envs)
        yield {"sp": sp, "region": region, "ws": tuple(ws)}


def _fixed(spec):
    return copy.deepcopy(dict(spec.raw["grid"]["fixed"]))


# ------------------------------------------------------------------------------------------------ m-8: grid.fixed


def test_grid_fixed_holds_every_key_at_section_3s_value(spec):
    fx = _fixed(spec)
    assert CBS.check_fixed(fx) == [] and CBS.code_problems() == []
    assert set(fx) == set(CBS.DECLARED_FIXED)
    for k, v in (("T4", 3), ("A11", 19), ("T5", "limit"), ("A6", True), ("T2", ["evening", "asia", "london", "ny_am"]),
                 ("S5", "MNQ"), ("A9", "exp_30"), ("band", "design")):
        bad = dict(fx, **{k: v})
        got = CBS.check_fixed(bad)
        assert got and any(k in x for x in got), (k, got)
        assert any(k in x for x in CV.spec_problems({**spec.raw, "grid": {**spec.raw["grid"], "fixed": bad}})), k
    dropped = {k: v for k, v in fx.items() if k != "A18"}
    assert any("missing ['A18']" in x for x in CBS.check_fixed(dropped))
    assert any("extra ['A13']" in x for x in CBS.check_fixed(dict(fx, A13=0)))


def test_the_declared_values_are_section_3s_prose():
    text = DRAFT.read_text(encoding="utf-8")
    rows = {m.group(1): m.group(0) for m in re.finditer(r"^  \| (\w+(?:, \w+)?) \|.*$", text, re.M)}
    want = {"T1": "**fixed at `p14` in the grid", "T2": "all five: `evening`, `asia`, `london`, `ny_am`, `ny_pm`",
            "T4": "**fixed at 5**", "T5": "`market` for `p14`",
            "A3": "| fixed | `cap` -- one trade an account a session", "A4": "| fixed | `standard`",   # Q-304 #7
            "A5": "| fixed | `standard`", "A6, A7": "five each inside the shared cap", "A8": "| fixed | `off`",
            "A9": "`exp_none` deciding", "A10": "| fixed | `replace`", "A11": "| fixed | 20", "A12": "| fixed | zero",
            "A18": "| fixed | `elig`", "S5": "held at `mixed` | `mixed`"}
    for lever, phrase in want.items():
        assert phrase in rows[lever], (lever, phrase)
    d = CBS.DECLARED_FIXED
    assert (d["T1"], list(d["T2"]), d["T4"], d["T5"], d["A3"], d["A4"], d["A5"], d["A6"], d["A7"], d["A8"], d["A9"],
            d["A10"], d["A11"], d["A12"], d["A18"], d["S5"]) == \
        ("p14", ["evening", "asia", "london", "ny_am", "ny_pm"], 5, "market", "cap", "standard", "standard", 5, 5,
         "off", "exp_none", "replace", 20, 0, "elig", "mixed")
    s1 = rows["S1"]
    assert "k_s at the unit coordinate 3/6" in s1 and "w_ref,s = min(3, w_max,s): 3 the largest w any archetype" in s1
    assert CBS.S1_COORD == 3 / 6
    assert CBS.W_REF_TOP == max(max(w) for w in CSP.archetypes().values()) == 3.0
    assert "a session with no feasible k at any w is held off" in s1


# ------------------------------------------------------------------------------------------------ B-2: the base


def test_the_base_is_built_as_declared(spec, world):
    sp, region = world["sp"], world["region"]
    fx = _fixed(spec)
    with RW.s1_loaded():
        base = CBS.build_base(fx, region, sp)
    for k in CBS.DESIGN_WIDE_FIXED:
        assert base[k] == fx[k], k
    assert not set(CBS.CELL_DIMS) & set(base)
    for s, shape in SHAPES.items():
        name = f"{s}.0"
        on = base[SS.slot_dim(name, "on")]
        feas = [w for w, f in zip(world["ws"], shape) if f is not None]
        if not feas:
            assert on == SS.OFF and base[SS.slot_dim(name, "S1")] is None, s
            continue
        assert on == SS.ON and (base[SS.slot_dim(name, "T1")], base[SS.slot_dim(name, "T4")],
                                base[SS.slot_dim(name, "T5")]) == ("p14", 5, "market"), s
        lo, hi = region.boxes[s]                         # section 3's S1 row, by hand
        w_ref = min(3.0, max(feas))
        kstar = lo + shape[world["ws"].index(next(w for w in world["ws"] if w >= w_ref))] * (hi - lo)
        assert base[SS.slot_dim(name, "S1")] == pytest.approx(lo + 0.5 * (min(hi, kstar) - lo), rel=1e-12), s
        ref = RES.reference_design(sp, CBS._probe_base(base, sp), s, base[SS.slot_dim(name, "S1")], w_ref)
        assert (base[SS.slot_dim(name, "first")], base[SS.slot_dim(name, "last")]) == \
            (ref[SS.slot_dim(name, "first")], ref[SS.slot_dim(name, "last")]), s
    with RW.s1_loaded():
        assert CBS.check_base(base, fx, region, sp) == []
        build = SP.make_schedule()
        for c in CSP.cells():                            # every cell's design is admitted by the route's space
            sched = build(CSP.design_of(c, base))
            assert sched["slots"] == {"evening": 1, "asia": 1, "london": 1, "ny_am": 1, "ny_pm": 1}
    assert CBS.base_sha256(base) == CBS.base_sha256(dict(reversed(list(base.items()))))
    assert CBS.base_sha256(dict(base, A11=19)) != CBS.base_sha256(base)


def test_a_planted_base_is_refused_and_named(spec, world):
    sp, region = world["sp"], world["region"]
    fx = _fixed(spec)
    with RW.s1_loaded():
        base = CBS.build_base(fx, region, sp)
        plants = {"ny_am.0.T4": dict(base, **{"ny_am.0.T4": 3}),                      # T4 = 3 on a slot
                  "london.0.on": dict(base, **{"london.0.on": SS.OFF}),               # a dropped session
                  "ny_am.0.S1": dict(base, **{"ny_am.0.S1": base["ny_am.0.S1"] * 1.01}),   # another stop
                  "A11": dict(base, A11=19), "A5": dict(base, A5="consistency")}
        for key, b in plants.items():
            got = CBS.check_base(b, fx, region, sp)
            assert got and got[0].startswith(f"{key} = "), (key, got)
        got = CBS.check_base({k: v for k, v in base.items() if k != "A8"}, fx, region, sp)
        assert got == [f"A8 is missing (the declaration's {base['A8']!r})"]
        with pytest.raises(CBS.BaseRefused, match="T4"):
            CBS.build_base(dict(fx, T4=3), region, sp)
        assert CBS.check_base(base, dict(fx, T4=3), region, sp)
        dead = RES.Region(region.boxes, region.ws, {s: (None,) * len(region.ws) for s in region.envelopes})
        with pytest.raises(CBS.BaseRefused, match="no session has a feasible stop"):
            CBS.build_base(fx, dead, sp)


def test_the_map_is_read_only_at_its_cited_sha256(tmp_path, spec):
    with pytest.raises(CBS.BaseRefused, match="sha256 is not cited"):
        CBS.load_region(tmp_path / "none.csv", "")
    with pytest.raises(CBS.BaseRefused, match="no resolution map"):
        CBS.load_region(tmp_path / "none.csv", "0" * 64)
    base, bad = CBS.declared_base(_fixed(spec), tmp_path / "none.csv", "0" * 64)
    assert base is None and bad and "no resolution map" in bad[0]


def test_the_survey_space_is_survey_parts_without_a_risk_bound():
    with RW.s1_loaded():
        sl = CBS.slots()
        ref = SP.make_space(slots=sl, sources={s: ["p14"] for s in sl}, held=SP.HELD, design_wide=list(SP.DESIGN_WIDE))
        got = CBS.survey_space()
        def shown(sp):                                   # each dimension's fields, a function by its name
            return [re.sub(r" at 0x[0-9A-Fa-f]+>", ">", repr(d)) for d in sp.dims]

        assert got.names() == ref.names() and shown(got) == shown(ref)
        assert [s.name for s in got.slots] == [s.name for s in ref.slots]
