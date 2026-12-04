"""Q-264 round 3 (the lead's ruling): the resolved space draws inside the joint region directly, never rejects into it.

* `search_space.Dim`'s dependent bound (`lo_of` / `hi_of`, reading the earlier dimensions named in `bound_on`):
  refused on a categorical, beside `after`, without `bound_on`, reading a later dimension, or giving bounds outside
  the static ones or off the lattice; a unit point decodes inside the dependent bounds, the unit coordinate a fraction
  of the span at that design (`unit_of` inverts it);
* on F-13's five-slot space (the synthetic S1 reading, `survey_route_world.s1_loaded`) narrowed by a hand-built region
  shaped like the real one (one session feasible only at S2's low end at its box's low end, one held off, one
  feasible at every w): every unit point, the cube's corners and many Sobol points decode inside the region -- the
  `resolution` guard never fires on a drawn design -- and the static bounds hold the dependent ones; the Sampler fills
  its batch with no `resolution` refusal in the ledger and is deterministic at a seed; a hand-built design outside the
  region is refused under `resolution`; the order is (a) every slot's on/off, (b) the design's w, (c) each slot's k.
"""
from __future__ import annotations

import dataclasses
import sys
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
if str(ROOT / "identity") not in sys.path:
    sys.path.insert(0, str(ROOT / "identity"))

from extended import resolution_range as RES  # noqa: E402
from extended import search_space as SS  # noqa: E402
from extended import survey_parts as SP  # noqa: E402
from extended import survey_seeds as SVS  # noqa: E402

import survey_route_world as RW  # noqa: E402

SLOTS5 = {"evening": 1, "asia": 1, "london": 1, "ny_am": 1, "ny_pm": 1}
SOURCES5 = {s: ["p14"] for s in SLOTS5}
SEED = int(SVS.issue("survey_topstep_tests"))
EPS = 1e-12


# ------------------------------------------------------------------------------------------------ the dimension


def _toy(hi_of=lambda d: 2.0 + 8.0 * d["a"], **kw):
    a = SS.Dim("a", SS.REAL, lo=0.0, hi=1.0)
    b = SS.Dim("b", SS.REAL, lo=0.0, hi=10.0, hi_of=hi_of, bound_on=("a",), **kw)
    c = SS.Dim("c", SS.INT, lo=0, hi=20, step=2, hi_of=lambda d: 2 * int(round(5 * d["a"])), bound_on=("a",))
    return SS.Space((a, b, c))


def test_a_dependent_bound_is_refused_where_it_cannot_stand():
    with pytest.raises(SS.SpaceRefused, match="categorical"):
        SS.Dim("x", SS.CAT, values=(1, 2), hi_of=lambda d: 1.0, bound_on=("a",))
    with pytest.raises(SS.SpaceRefused, match="after"):
        SS.Dim("x", SS.INT, lo=0, hi=5, step=1, after="a", hi_of=lambda d: 1.0, bound_on=("a",))
    with pytest.raises(SS.SpaceRefused, match="names the dimensions"):
        SS.Dim("x", SS.REAL, lo=0.0, hi=1.0, hi_of=lambda d: 1.0)
    with pytest.raises(SS.SpaceRefused, match="without a dependent bound"):
        SS.Dim("x", SS.REAL, lo=0.0, hi=1.0, bound_on=("a",))
    a = SS.Dim("a", SS.REAL, lo=0.0, hi=1.0)
    b = SS.Dim("b", SS.REAL, lo=0.0, hi=1.0, hi_of=lambda d: d["a"], bound_on=("a",))
    with pytest.raises(SS.SpaceRefused, match="not an earlier dimension"):
        SS.Space((b, a))
    for bad in (lambda d: 11.0, lambda d: -1.0, lambda d: float("nan")):
        with pytest.raises(SS.SpaceRefused):
            _toy(hi_of=bad).decode([0.5, 0.5, 0.5])
    with pytest.raises(SS.SpaceRefused, match="off its lattice"):
        sp = SS.Space((a, SS.Dim("c", SS.INT, lo=0, hi=20, step=2, hi_of=lambda d: 3, bound_on=("a",))))
        sp.decode([0.5, 0.5])


def test_a_unit_point_decodes_inside_its_dependent_bounds_and_unit_of_inverts_it():
    sp = _toy()
    pts = np.vstack([np.random.default_rng(SEED).random((512, 3)), np.zeros((1, 3)),
                     np.full((1, 3), np.nextafter(1.0, 0.0))])
    for u in pts:
        d = sp.decode(u)
        assert 0.0 <= d["b"] <= 2.0 + 8.0 * d["a"] + EPS and sp.check(d) is None
        assert d["c"] <= 2 * int(round(5 * d["a"])) and d["c"] % 2 == 0
        assert np.isclose(d["b"], 0.0 + float(u[1]) * (2.0 + 8.0 * d["a"]))   # a fraction of the span at that design
        again = sp.decode(sp.unit_of(d))
        assert again["c"] == d["c"] and np.isclose(again["b"], d["b"]) and np.isclose(again["a"], d["a"])
    assert sp.centre(sp.dim("b"), {"a": 0.5}) == pytest.approx(3.0)
    # the dependent bound is a draw device: `invalid` reads the static bounds (the declared constraint holds the region)
    assert sp.check({"a": 0.0, "b": 9.0, "c": 0}) is None
    assert sp.check({"a": 0.0, "b": 10.5, "c": 0})[0] == "invalid"


# ------------------------------------------------------------------------------------------------ the resolved space


def five_slot_space() -> SS.Space:
    with RW.s1_loaded():
        return SP.make_space(slots=SLOTS5, sources=SOURCES5, held=SP.HELD, design_wide=["S2"])


def hand_region(sp: SS.Space) -> RES.Region:
    """A region shaped like the real map's: a sliver, and one session held off."""
    s2 = sp.dim("S2")
    ws = RES.w_grid(float(s2.lo), float(s2.hi))
    boxes, envs = {}, {}
    shapes = {"evening": (0.6, 0.5, 0.4, 0.3, None), "asia": (0.3, 0.2, None, None, None),
              "london": (0.0, None, None, None, None), "ny_am": (0.9, 0.7, 0.5, 0.3, 0.1),
              "ny_pm": (None,) * 5}                       # the real map's shape: a sliver, and one session held off
    for sl in sp.slots:
        d1 = sp.dim(SS.slot_dim(sl.name, "S1"))
        lo, hi = float(d1.lo), float(d1.hi)
        boxes[sl.session] = (lo, hi)
        envs[sl.session] = tuple(None if f is None else lo + f * (hi - lo) for f in shapes[sl.session])
    return RES.Region(boxes, tuple(ws), envs)


@pytest.fixture(scope="module")
def spaces():
    sp = five_slot_space()
    region = hand_region(sp)
    return {"sp": sp, "nar": RES.resolved_space(sp, region), "region": region}


def _inside(region, design, nar) -> None:
    w = float(design["S2"])
    for sl in nar.slots:
        if design.get(SS.slot_dim(sl.name, "on")) != SS.ON:
            continue
        assert w <= region.w_max(sl.session) + EPS, (sl.session, w)
        c = region.ceiling(sl.session, w)
        lo, hi = region.boxes[sl.session]
        k = float(design[SS.slot_dim(sl.name, "S1")])
        assert c is not None and lo - EPS <= k <= min(hi, c) + EPS, (sl.session, w, k, c)


def test_w_max_is_the_largest_grid_w_with_a_ceiling(spaces):
    r = spaces["region"]
    assert r.w_max("london") == r.ws[0] and r.w_max("asia") == r.ws[1] and r.w_max("ny_am") == r.ws[-1]
    assert r.w_max("ny_pm") is None and r.w_max("nowhere") is None
    for s in ("evening", "asia", "london", "ny_am"):
        assert r.ceiling(s, r.w_max(s)) is not None
        assert r.w_max(s) == r.ws[-1] or r.ceiling(s, r.w_max(s) + 1e-6) is None


def test_the_order_is_sessions_then_w_then_k(spaces):
    sp, nar = spaces["sp"], spaces["nar"]
    names = list(nar.names())
    assert sorted(names) == sorted(sp.names())
    on = [n for n in names if n.endswith(".on")]
    iw = names.index("S2")
    assert on and all(names.index(n) < iw for n in on)
    assert all(names.index(n) > iw for n in names if n.endswith(".S1"))
    rest_new = [n for n in names if not n.endswith(".on")]
    rest_old = [n for n in sp.names() if not n.endswith(".on")]
    assert rest_new == rest_old                                    # every other dimension in its order
    assert nar.dim("ny_pm.0.on").values == (SS.OFF,)               # a session with no feasible w is held off
    assert not any(c.name == "ny_pm.0 resolution" for c in nar.constraints)
    assert nar.dim("S2").bound_on == tuple(f"{s}.0.on" for s in ("evening", "asia", "london", "ny_am"))


def test_the_static_bounds_hold_the_dependent_ones(spaces):
    sp, nar, r = spaces["sp"], spaces["nar"], spaces["region"]
    for sl in nar.slots:
        d0, d1 = sp.dim(SS.slot_dim(sl.name, "S1")), nar.dim(SS.slot_dim(sl.name, "S1"))
        if not r.feasible(sl.session):
            assert d1 == d0
            continue
        assert (d1.lo, d1.hi) == r.boxes[sl.session] and d0.lo <= d1.lo <= d1.hi <= d0.hi
        for w in np.linspace(r.ws[0], r.w_max(sl.session), 33):
            lo, hi = d1.bounds({"S2": float(w)})
            assert d1.lo <= lo <= hi <= d1.hi
    w = nar.dim("S2")
    for ons in ({}, {"london.0.on": SS.ON}, {"asia.0.on": SS.ON, "ny_am.0.on": SS.ON}):
        lo, hi = w.bounds(ons)
        assert sp.dim("S2").lo <= lo <= hi <= sp.dim("S2").hi
    assert w.bounds({"london.0.on": SS.ON}) == (r.ws[0], r.ws[0])
    bad = dataclasses.replace(r, envelopes=dict(r.envelopes, ny_am=(0.0001,) * len(r.ws)))   # below the box
    with pytest.raises(SS.SpaceRefused):
        RES.resolved_space(sp, bad).dim("ny_am.0.S1").bounds({"S2": 1.0})


def test_every_drawn_design_is_inside_the_region_and_the_guard_never_fires(spaces):
    nar, r = spaces["nar"], spaces["region"]
    pts = [np.zeros(nar.d), np.full(nar.d, np.nextafter(1.0, 0.0))]
    rng = np.random.default_rng(SEED)
    pts += [np.where(rng.random(nar.d) < 0.5, 0.0, np.nextafter(1.0, 0.0)) for _ in range(256)]   # the cube's corners
    from scipy.stats import qmc

    pts += list(qmc.Sobol(nar.d, scramble=True, seed=SEED).random_base2(12))
    classes: dict[str, int] = {}
    bound = 0
    for u in pts:
        d = nar.decode(u)
        why = nar.check(d)
        classes[why[0] if why else "ok"] = classes.get(why[0] if why else "ok", 0) + 1
        assert why is None or why[0] != RES.REFUSAL_CLASS, why
        _inside(r, d, nar)
        bound += any(d.get(f"{s}.0.on") == SS.ON and d[f"{s}.0.S1"] < r.boxes[s][0] + 1e-9 for s in ("london",))
    assert classes.get("ok", 0) > len(pts) // 4, classes             # not vacuous (the other classes refuse as ever)
    assert bound > 0                                               # the sliver is drawn, not refused


def test_the_sampler_fills_without_a_resolution_refusal_and_is_deterministic(spaces):
    nar, r = spaces["nar"], spaces["region"]
    proto = SS.Protocol("composite", (("2021-01-04", "2021-04-30"),), (0,), 0)
    reread = tuple(range(1, 1 + SS.MIN_REREAD_SEEDS))

    def draw(seed, n=256):
        led = SS.CellLedger()
        got = SS.Sampler(nar, seed=seed, method="sobol").survey(
            n, ledger=led, protocol=proto, reread_seeds=reread, declaration_sha256=SS.protocol_sha256(proto, reread))
        return got, led.counts()

    got, counts = draw(SEED)
    assert len(got) == 256 and counts["by_class"].get(RES.REFUSAL_CLASS, 0) == 0, counts["by_class"]
    for d in got:
        _inside(r, d, nar)
    again, _ = draw(SEED)
    assert [SS.design_id(d) for d in got] == [SS.design_id(d) for d in again]
    other, _ = draw(SEED + 1, 16)
    assert [SS.design_id(d) for d in other] != [SS.design_id(d) for d in got[:16]]
    ws = np.array([d["S2"] for d in got])
    assert (ws > r.ws[1]).any() and (ws == r.ws[0]).any()          # the marginal changes, every part still drawn


def test_a_hand_built_design_outside_the_region_is_refused_by_the_guard(spaces):
    nar, r = spaces["nar"], spaces["region"]
    import screen_identity as SI

    got = SI.sample_designs(nar, 64, SEED)
    d = next(x for x in got if x.get("ny_am.0.on") == SS.ON and x["S2"] < r.ws[-1])
    c = r.ceiling("ny_am", d["S2"])
    out = dict(d, **{"ny_am.0.S1": min(c * 1.05, r.boxes["ny_am"][1])})
    assert out["ny_am.0.S1"] > c and nar.check(out)[0] == RES.REFUSAL_CLASS
    d = next(x for x in got if x.get("london.0.on") == SS.ON)
    out = dict(d, S2=r.ws[1])                                      # above london's w_max, inside S2's static range
    assert nar.check(out)[0] == RES.REFUSAL_CLASS
    assert spaces["sp"].check(out) is None or spaces["sp"].check(out)[0] != RES.REFUSAL_CLASS
