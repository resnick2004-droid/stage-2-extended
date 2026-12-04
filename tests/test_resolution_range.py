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

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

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
    for k in (0.3, 1.4):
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
