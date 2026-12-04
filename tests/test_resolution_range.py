"""Q-263 goal (4): the feasible-range rule (`extended/resolution_range.py`) on synthetic data only.

* the map's counts are the route's own: on the synthetic world (`tests/survey_route_world.py`), for one component at
  two k and both of S2's ends, `session_counts` gives per year exactly the trades and the flattened trades of
  `survey_route.build`'s table at that w (its `flat`), and the share is the gate's `survey_screen.unresolved_key`;
* the share is monotone in w on the same stops (a farther target never resolves a trade the nearer one left open);
* the k grid is geometric with both ends; the ceiling is the largest k whose share and every smaller k's is at or
  below the line, none when the least is above it, a gap breaking the run; the narrowed space lowers only S1's high
  ends, holds a session without a ceiling off, and `inside` reads it.
"""
from __future__ import annotations

import sys
from pathlib import Path

import dataclasses
import math

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from extended import lever_space as LS  # noqa: E402
from extended import resolution_range as RES  # noqa: E402
from extended import search_space as SS  # noqa: E402
from extended import survey_route as SR  # noqa: E402
from extended import survey_screen as SCR  # noqa: E402
from extended import triggers as T  # noqa: E402

import survey_route_world as RW  # noqa: E402


@pytest.fixture(scope="module")
def world():
    b = RW.bars()
    hist = T.History.from_bars(b)
    cal = RW.fake_sources(b)
    kw = RW.build_kw(hist, cal)
    trail = SR.trailing(hist, day_kinds=kw["day_kinds"], cal=cal)
    return {"hist": hist, "cal": cal, "kw": kw, "trail": trail, "sp": RW.space()}


def _route(sp, k, w):
    d = RW.base_point(sp)
    d = RW.with_slot(sp, d, "london.0", T1="p14", T4=5, T5="market", first=0, last=300, S1=k, S2=w)
    for name in sp.names():
        d.setdefault(name, None)
    with RW.s1_loaded():
        return SR.route(sp, d, side_rules=RW.SIDE_RULES, source_params={"rl3": RW.RL3_PARAMS})


def test_the_maps_counts_are_the_routes_own(world):
    hist, kw, trail = world["hist"], world["kw"], world["trail"]
    ws = (1.0, 3.0)
    seen_flat = 0
    for k in (0.7, 1.4):
        got = RES.session_counts(_route(world["sp"], k, ws[0]), hist, trail=trail, ws=ws, **kw)
        for w in ws:
            out = SR.build(_route(world["sp"], k, w), hist, trail=trail, **kw)
            t = out.trades
            years = sorted(set(t["date"].astype(str).str[:4]))
            want = {y: [int((t["date"].astype(str).str[:4] == y).sum()),
                        int(t.loc[t["date"].astype(str).str[:4] == y, "flat"].sum())] for y in years}
            assert got[w] == want, (k, w)
            seen_flat += sum(v[1] for v in want.values())
            assert RES.unresolved_share(got[w], years) == pytest.approx(
                SCR.unresolved_key(t["date"].astype(str).tolist(), t["flat"].to_numpy(bool), years), abs=0)
        for y in got[ws[0]]:
            assert got[ws[0]][y][0] == got[ws[1]][y][0] and got[ws[0]][y][1] <= got[ws[1]][y][1]
    assert seen_flat > 0, "no flattened trade: the check would be vacuous"


def test_the_grid_and_the_ceiling():
    g = RES.k_grid(0.5, 8.0, 5)
    assert g[0] == 0.5 and g[-1] == 8.0 and np.allclose(np.diff(np.log(g)), np.log(2.0))
    with pytest.raises(RES.RangeRefused):
        RES.k_grid(1.0, 1.0)
    assert RES.k_ceiling([(1.0, 0.01), (2.0, 0.05), (3.0, 0.06), (4.0, 0.01)], 0.05) == 2.0
    assert RES.k_ceiling([(1.0, 0.2), (2.0, 0.0)], 0.05) is None
    assert RES.k_ceiling([(1.0, 0.0), (2.0, None), (3.0, 0.0)], 0.05) == 1.0
    assert RES.unresolved_share({"2020": [10, 1], "2021": [10, 0]}, ("2020", "2021")) == pytest.approx(0.1)
    assert RES.unresolved_share({}, ("2020",)) is None


def test_the_narrowed_space_lowers_only_s1s_high_ends_and_holds_a_session_off(world):
    sp = world["sp"]
    k = {s.session: sp.dim(SS.slot_dim(s.name, "S1")) for s in sp.slots}
    ceil = {"london": (k["london"].lo + k["london"].hi) / 2, "ny_am": None, "ny_pm": k["ny_pm"].hi * 2}
    nar = RES.narrowed(sp, ceil)
    assert nar.dim("london.0.S1").hi == ceil["london"] and nar.dim("london.0.S1").lo == k["london"].lo
    assert nar.dim("ny_pm.0.S1").hi == k["ny_pm"].hi                     # never raised
    assert nar.dim("ny_am.0.on").values == (SS.OFF,)
    assert [d.name for d in nar.dims] == [d.name for d in sp.dims]
    assert all(a == b for a, b in zip(nar.dims, sp.dims) if a.lever not in ("S1", "T2") and a.name != "ny_am.0.on")
    d = RW.base_point(sp)
    d = RW.with_slot(sp, d, "london.0", T1="p14", T4=5, T5="market", first=0, last=300, S1=ceil["london"], S2=1.0)
    assert RES.inside(sp, nar, d)
    d["london.0.S1"] = ceil["london"] * 1.01
    assert not RES.inside(sp, nar, d)
    d["london.0.S1"] = k["london"].lo
    d = RW.with_slot(sp, d, "ny_am.0", T1="p14", T4=5, T5="market", first=30, last=60, S1=0.1, S2=1.0)
    assert not RES.inside(sp, nar, d)
    with pytest.raises(RES.RangeRefused):
        RES.narrowed(sp, {"london": k["london"].lo / 2})


# ------------------------------------------------------------------------------------------------ Q-264: the joint rule
#
# The joint region (`resolution_range`'s Q-264 block): the w grid, the caps' k range by `s1_range`'s own rule, its
# identity with the file (round 2: the box the file's range, the map read at the caps alone), the monotone envelope and k*(w) read from the grid w above, the result's round trip, and the
# space it narrows -- S1's box lowered, a session without a feasible k held off, a draw above k*(w) refused at sampling
# under the class `resolution` and counted, the old sample's kept share; end to end on the synthetic world.

from extended import s1_range as S1R  # noqa: E402
from extended import survey_parts as SP  # noqa: E402
from extended import survey_seeds as SVS  # noqa: E402

Q264_SLOTS = {"london": 1, "ny_am": 1, "ny_pm": 1}
Q264_SOURCES = {"london": ["p14"], "ny_am": ["p14"], "ny_pm": ["p14"]}
Q264_SIDE = {"p14": "with_breakout", "rl3": "fade"}
#: the synthetic world's line: its random-walk bars resolve far less than NQ's, so the gate's real line (0.05) leaves no
#: feasible k there and every check below would be vacuous; the rule's arithmetic is the same at any line
Q264_LINE = 0.8


def test_the_w_grid_and_the_envelope():
    assert RES.W_POINTS >= 5 and RES.w_grid(1.0, 3.0) == (1.0, 1.5, 2.0, 2.5, 3.0)
    with pytest.raises(RES.RangeRefused):
        RES.w_grid(3.0, 1.0)
    assert RES.envelope([2.0, 2.5, 1.0, 1.5, None, 3.0]) == (2.0, 2.0, 1.0, 1.0, None, None)
    assert RES.envelope([None, 1.0]) == (None, None)


def test_k_star_is_the_envelope_at_the_grid_w_above():
    r = RES.Region({"a": (0.1, 2.0), "b": None, "c": (0.1, 1.0)}, (1.0, 2.0, 3.0),
                   {"a": (1.5, 1.2, 0.9), "b": (None, None, None), "c": (None, None, None)})
    assert [r.ceiling("a", w) for w in (1.0, 1.0001, 1.9, 2.0, 2.5, 3.0)] == [1.5, 1.2, 1.2, 1.2, 0.9, 0.9]
    assert r.ceiling("a", 0.99) is None and r.ceiling("a", 3.01) is None and r.ceiling("b", 1.0) is None
    ks = [r.ceiling("a", w) for w in np.linspace(1.0, 3.0, 41)]
    assert all(x >= y for x, y in zip(ks, ks[1:])), "k*(w) is monotone non-increasing"
    assert r.feasible("a") and not r.feasible("b") and not r.feasible("c")
    with pytest.raises(RES.RangeRefused):                          # an envelope that is not monotone is refused
        RES.Region({"a": (0.1, 2.0)}, (1.0, 2.0), {"a": (1.0, 1.5)})


def test_the_box_is_the_caps_range_after_its_identity():
    rng = np.random.default_rng(int(SVS.issue("survey_topstep_tests")))
    pop = {s: rng.uniform(20.0, 120.0, 400) for s in S1R.SESSIONS}
    caps = LS.stop_caps()
    lo_t, hi_t = int(caps["floor_ticks"]), int(caps["cap_ticks"])
    files = {s: (lambda r: (r["k_lo"], r["k_hi"]))(S1R.k_range(*S1R.k_bounds(T_, lo_t, hi_t), 0.95))
             for s, T_ in pop.items()}
    got = RES.caps_ranges(pop, caps=caps, file_ranges=files, share=0.95)
    for s in pop:
        assert got[s] == files[s] and RES.box(files[s], got[s]) == files[s]     # round 2: the box is the file's range
    with pytest.raises(RES.RangeRefused, match="populations differ"):
        RES.caps_ranges({s: T_[:200] for s, T_ in pop.items()}, caps=caps, file_ranges=files, share=0.95)
    assert RES.box((0.1, 0.2), (0.3, 0.4)) is None


@pytest.fixture(scope="module")
def q264(world):
    hist, kw, trail = world["hist"], world["kw"], world["trail"]
    with RW.s1_loaded():
        sp = SP.make_space(slots=Q264_SLOTS, sources=Q264_SOURCES, held=SP.HELD, design_wide=["S2"])
        rsp = SP.route_space(Q264_SLOTS)
    import screen_identity as SI                                              # the probe's own draw

    seed = int(SVS.issue("survey_topstep_tests"))
    base = SI.sample_designs(sp, 1, seed)[0]

    def route_of(d):
        with RW.s1_loaded():
            return SP.route_point(sp, rsp, d, side_rules=Q264_SIDE, source_params={"rl3": RW.RL3_PARAMS})

    pop = RES.population_trails(hist, day_kinds=kw["day_kinds"], cal=world["cal"], trail=trail)
    files = {s: (lambda r: (r["k_lo"], r["k_hi"]))(S1R.k_range(*S1R.k_bounds(T_, 45, 4000), 0.95))
             for s, T_ in pop.items()}
    frame, region = RES.compute_map(sp, route_of=route_of, base=base, hist=hist, trail=trail, file_ranges=files,
                                    share=0.95, line=Q264_LINE, years=("2021",), **kw)
    return {"sp": sp, "rsp": rsp, "frame": frame, "region": region, "seed": seed, "route_of": route_of}


sys.path.insert(0, str(ROOT / "identity"))


def test_the_map_end_to_end_on_the_synthetic_world(q264, world):
    f, region = q264["frame"], q264["region"]
    assert list(f.columns) == list(RES.COLUMNS) and set(f["section"]) == set(RES.SECTIONS)
    g = f[f["section"] == "grid"]
    assert set(g["session"]) <= set(Q264_SLOTS) and len(g) > 0
    assert sorted(set(g["w"])) == list(RES.w_grid(1.0, 3.0))
    for s in Q264_SLOTS:                                            # the grid's k inside the box, its ends included
        bx = region.boxes[s]
        if bx is None:
            continue
        ks = sorted(set(g.loc[g["session"] == s, "k"]))
        assert len(ks) == RES.MAP_K_POINTS and math.isclose(ks[0], bx[0]) and math.isclose(ks[-1], bx[1])
        for k in ks:                                                # the share grows with w at each k
            sh = g[(g["session"] == s) & (g["k"] == k)].sort_values("w")["share"].tolist()
            sh = [x for x in sh if x is not None and not (isinstance(x, float) and math.isnan(x))]
            assert all(a <= b + 1e-15 for a, b in zip(sh, sh[1:])), (s, k, sh)
    again = RES.region_of(f, Q264_LINE)
    assert again == region
    bad = f.copy()
    i = bad.index[(bad["section"] == "ceiling") & bad["envelope"].notna()]
    if len(i):
        bad.loc[i[0], "envelope"] = float(bad.loc[i[0], "envelope"]) * 1.5
        with pytest.raises(RES.RangeRefused):
            RES.region_of(bad, Q264_LINE)
    assert any(region.feasible(s) for s in Q264_SLOTS), "no feasible session: the space checks below are vacuous"


def test_the_share_between_grid_ws_is_at_most_the_grid_w_above(q264, world):
    """The exactness argument behind k*(w) read from the grid w above, on the synthetic world's table."""
    hist, kw, trail = world["hist"], world["kw"], world["trail"]
    region = q264["region"]
    s = next(x for x in Q264_SLOTS if region.feasible(x))
    k = region.boxes[s][1]
    import screen_identity as SI

    base = SI.sample_designs(q264["sp"], 1, q264["seed"])[0]
    rt = SR.at_caps(q264["route_of"](RES.reference_design(q264["sp"], base, s, k, 1.0)))     # as the map reads it
    c = RES.session_counts(rt, hist, trail=trail, ws=(1.0, 1.25, 1.5, 2.75, 3.0), **kw)
    assert sum(v[0] for v in c[3.0].values()) > 0
    for lo, hi in ((1.25, 1.5), (2.75, 3.0)):
        for y in c[hi]:
            assert c[lo][y][0] == c[hi][y][0] and c[lo][y][1] <= c[hi][y][1]


def test_the_resolved_space_draws_inside_k_star_and_its_guard_refuses_a_design_outside(q264):
    """Round 3: the map's region on the synthetic world is drawn directly (`tests/test_resolved_draw.py` holds the
    order and the bounds): no draw is refused under `resolution`, and a hand-built design above k*(w) is."""
    sp, region = q264["sp"], q264["region"]
    nar = RES.resolved_space(sp, region)
    assert sorted(d.name for d in nar.dims) == sorted(d.name for d in sp.dims)
    for sl in sp.slots:
        d0, d1 = sp.dim(SS.slot_dim(sl.name, "S1")), nar.dim(SS.slot_dim(sl.name, "S1"))
        if region.feasible(sl.session):
            assert (d1.lo, d1.hi) == region.boxes[sl.session] and d0.lo <= d1.lo <= d1.hi <= d0.hi
            assert any(c.cls == RES.REFUSAL_CLASS and c.name == f"{sl.name} resolution" for c in nar.constraints)
        else:
            assert nar.dim(SS.slot_dim(sl.name, "on")).values == (SS.OFF,)
    assert RES.REFUSAL_CLASS in SS.REFUSAL_CLASSES
    proto = SS.Protocol("composite", (("2021-01-04", "2021-04-30"),), (0,), 0)
    reread = tuple(range(1, 1 + SS.MIN_REREAD_SEEDS))
    led = SS.CellLedger()
    got = SS.Sampler(nar, seed=q264["seed"], method="sobol").survey(
        32, ledger=led, protocol=proto, reread_seeds=reread, declaration_sha256=SS.protocol_sha256(proto, reread))
    assert len(got) == 32
    for d in got:                                                   # every returned design inside the joint region
        for sl in nar.slots:
            if d.get(SS.slot_dim(sl.name, "on")) == SS.ON:
                assert d[SS.slot_dim(sl.name, "S1")] <= region.ceiling(sl.session, d["S2"]) + 1e-12
    by = led.counts()["by_class"]
    assert by.get(RES.REFUSAL_CLASS, 0) == 0, by                     # round 3: drawn inside, never refused into
    s = next(x.name for x in nar.slots if region.feasible(x.session))
    d = dict(got[0])
    on = [x.name for x in nar.slots if d.get(SS.slot_dim(x.name, "on")) == SS.ON]
    sl = next(x for x in nar.slots if x.name == on[0])
    c = region.ceiling(sl.session, d["S2"])
    d[SS.slot_dim(sl.name, "S1")] = min(c * 1.0001, nar.dim(SS.slot_dim(sl.name, "S1")).hi)
    if d[SS.slot_dim(sl.name, "S1")] > c:
        assert nar.check(d)[0] == RES.REFUSAL_CLASS
    import screen_identity as SI

    old = SI.sample_designs(sp, 256, q264["seed"])
    kept, of = RES.kept_share(sp, nar, old)
    assert of == 256 and 0 <= kept < of and s
    # a session with no feasible k at any w is held off, its constraint absent
    held = dict(region.envelopes, ny_pm=(None,) * len(region.ws))
    nar2 = RES.resolved_space(sp, dataclasses.replace(region, envelopes=held))
    assert nar2.dim("ny_pm.0.on").values == (SS.OFF,)
    assert not any(c.name == "ny_pm.0 resolution" for c in nar2.constraints)
    assert nar2.dim("ny_pm.0.S1") == sp.dim("ny_pm.0.S1")


def test_make_space_refuses_a_map_not_cited():
    with RW.s1_loaded():
        with pytest.raises(SP.PartsRefused, match="not cited"):
            SP.make_space(slots=Q264_SLOTS, sources=Q264_SOURCES, held=SP.HELD, design_wide=["S2"],
                          resolution={"result": RES.RESULT, "sha256": "<...> the map's clean run"})
        with pytest.raises(SP.PartsRefused, match="no resolution map"):
            SP.make_space(slots=Q264_SLOTS, sources=Q264_SOURCES, held=SP.HELD, design_wide=["S2"],
                          resolution={"result": "results/absent_map.csv", "sha256": "0" * 64})
        with pytest.raises(SP.PartsRefused):
            SP.make_space(slots=Q264_SLOTS, sources=Q264_SOURCES, held=SP.HELD, design_wide=["S2"],
                          resolution={"result": RES.RESULT})
