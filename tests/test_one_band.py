"""Q-264 (1), the lead's ruling: one stop band for the route and the gate.

* the band is the Combine's NQ row of Stage 2's `stop_band.csv` (`narrow_ticks` to `wide_ticks`), read again here apart
  from `lever_space.stop_band`; the route's limits are the caps with that band beside them and their intersection;
* `survey_route.stop_on` stands a day aside below and above the band on the **rounded** stop, both edges inside, after
  the caps' own (unrounded) reasons; caps without a band refuse; a passed copy of the limits off them refuses;
* on the synthetic world a route whose k reach stops outside the band trades none of them: its table's `stop_band` key
  against the band is 0 and its stand-aside counts carry both band reasons -- **structurally 0**; the positive
  control, the route with the band widened away (the caps alone, as before Q-264), trades them and the key is above 0;
* the playbook's stop rule is the route's on every day (the band included); the causal threshold is the least stop the
  route can issue (the band's floor); a real world whose band is not the route's is refused.
"""
from __future__ import annotations

import csv
import sys
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from extended import lever_space as LS  # noqa: E402
from extended import survey_playbook as PBW  # noqa: E402
from extended import survey_route as SR  # noqa: E402
from extended import survey_screen as SCR  # noqa: E402
from extended import triggers as T  # noqa: E402
from extended import walker as W  # noqa: E402

import survey_route_world as RW  # noqa: E402


def _band_apart() -> tuple[int, int]:
    with open(ROOT / "vendor" / "stage2" / "results" / "stop_band.csv", encoding="utf-8", newline="") as fh:
        rows = [r for r in csv.DictReader(fh) if r["market"] == "NQ" and r["state"] == "combine"]
    assert len(rows) == 1
    return int(float(rows[0]["narrow_ticks"])), int(float(rows[0]["wide_ticks"]))


def test_the_band_and_the_limits():
    lo, hi = _band_apart()
    b = LS.stop_band()
    assert (b["lo_ticks"], b["hi_ticks"]) == (lo, hi) and len(b["sha256"]) == 64
    caps, lim = LS.stop_caps(), SR.limits()
    assert all(lim[k] == caps[k] for k in caps)
    assert (lim["band_lo_ticks"], lim["band_hi_ticks"]) == (lo, hi)
    assert (lim["lo_ticks"], lim["hi_ticks"]) == (max(caps["floor_ticks"], lo), min(caps["cap_ticks"], hi))
    assert caps["floor_ticks"] < lo <= hi < caps["cap_ticks"], "the band lies inside the caps (the ruling's case)"


def test_the_stop_stands_aside_outside_the_band_on_the_rounded_stop():
    lim = SR.limits()
    lo, hi, tick = lim["band_lo_ticks"], lim["band_hi_ticks"], W.TICK
    k = 1.0
    assert SR.stop_on(k, float("nan"), lim) == (None, "no_trail")
    assert SR.stop_on(k, (lim["floor_ticks"] - 1) * tick, lim) == (None, "below_floor")
    assert SR.stop_on(k, (lim["cap_ticks"] + 1) * tick, lim) == (None, "above_cap")
    assert SR.stop_on(k, (lo - 1) * tick, lim) == (None, "below_band")
    assert SR.stop_on(k, lo * tick, lim) == (lo, "")                       # the floor itself: inside
    assert SR.stop_on(k, (lo - 0.5) * tick, lim) == (lo, "")               # rounds half up onto the floor: inside
    assert SR.stop_on(k, (lo - 0.5 - 1e-6) * tick, lim) == (None, "below_band")
    assert SR.stop_on(k, hi * tick, lim) == (hi, "")
    assert SR.stop_on(k, (hi + 0.5) * tick, lim) == (None, "above_band")   # rounds to hi + 1
    with pytest.raises(SR.RouteRefused, match="no stop band"):
        SR.stop_on(k, lo * tick, LS.stop_caps())
    with pytest.raises(SR.RouteRefused):
        SR.check_caps(dict(lim, band_lo_ticks=lo - 1))
    assert SR.check_caps(None)["lo_ticks"] == lo and set(SR.STAND_ASIDE) >= {"below_band", "above_band"}


def _design(sp):
    d = RW.base_point(sp)
    d = RW.with_slot(sp, d, "london.0", T1="p14", T4=5, T5="market", first=0, last=300, S1=0.45, S2=2.0)
    d = RW.with_slot(sp, d, "ny_am.0", T1="p14", T4=3, T5="limit", first=30, last=120, S1=0.25, S2=1.0)
    d = RW.with_slot(sp, d, "ny_pm.0", T1="p14", T4=2, T5="market", first=0, last=120, S1=0.05, S2=2.5)
    for name in sp.names():
        d.setdefault(name, None)
    return d


@pytest.fixture(scope="module")
def world():
    b = RW.bars()
    hist = T.History.from_bars(b)
    cal = RW.fake_sources(b)
    sp = RW.space()
    with RW.s1_loaded():
        rt = SR.route(sp, _design(sp), side_rules=RW.SIDE_RULES, source_params={"rl3": RW.RL3_PARAMS})
    return {"hist": hist, "cal": cal, "rt": rt}


def _keys(out, band):
    years = sorted(set(out.trades["date"].astype(str).str[:4]))
    return SCR.route_table_keys(out, years=tuple(years), band=band)


def test_the_stop_band_key_is_structurally_zero_and_the_control_fires(world, monkeypatch):
    lim = SR.limits()
    band = (float(lim["band_lo_ticks"]), float(lim["band_hi_ticks"]))
    out = SR.build(world["rt"], world["hist"], **RW.build_kw(world["hist"], world["cal"]))
    assert len(out.trades) > 0
    st = out.aux["stop_ticks"].to_numpy(float)
    assert ((st >= band[0]) & (st <= band[1])).all()
    assert _keys(out, band)["stop_band"] == 0
    aside = {r: sum(c["stand_aside"][r] for c in out.counts.values() if isinstance(c, dict) and "stand_aside" in c)
             for r in SR.STAND_ASIDE}
    assert aside["below_band"] > 0, aside                         # the band is what stood those days aside
    # the positive control: the route before Q-264 (the band widened away to the caps), against the same gate band
    monkeypatch.setattr(LS, "stop_band", lambda: {"lo_ticks": int(lim["floor_ticks"]), "hi_ticks": int(lim["cap_ticks"]),
                                                  "source": "control", "sha256": "0" * 64})
    old = SR.build(world["rt"], world["hist"], **RW.build_kw(world["hist"], world["cal"]))
    assert len(old.trades) > len(out.trades)
    assert _keys(old, band)["stop_band"] > 0


def test_the_playbooks_stop_rule_is_the_routes(world):
    lim = SR.limits()
    trail = SR.trailing(world["hist"], day_kinds=RW.build_kw(world["hist"], world["cal"])["day_kinds"],
                        cal=world["cal"])
    want = SR.stops(world["rt"], trail)
    seen = set()
    for sl in world["rt"].slots:
        rule = PBW.StopRule(float(sl.k), sl.s1_session, int(lim["floor_ticks"]), int(lim["cap_ticks"]), float(W.TICK),
                            int(lim["band_lo_ticks"]), int(lim["band_hi_ticks"]))
        got = [rule.stop(float(x)) for x in trail[sl.s1_session]]
        assert got == list(want[sl.name]), sl.name
        seen |= {why for _, why in got}
    assert {"below_band", ""} <= seen


def test_the_causal_threshold_is_the_least_stop_the_route_issues(world):
    from extended import survey_runner as RN

    got = RN.causal_min_rpc(world["rt"], 0.5)
    assert float(got) == SR.limits()["lo_ticks"] * 0.5 and RN.is_declared_threshold(got)


def test_a_real_world_off_the_routes_band_is_refused():
    from extended import survey as SV
    from extended import survey_reading as RD
    from extended import survey_seeds as SVS

    lim = SR.limits()
    days = ("2020-01-02",)
    w = RD.World(hist=SimpleNamespace(days=days), cal=None, day_kinds={}, news_windows=lambda i: (),
                 fee_for_stop=lambda s: 0.0, tick_value=0.5, market_entry_ticks=1.0,
                 band=(float(lim["floor_ticks"]), float(lim["band_hi_ticks"])), base=None,
                 baselines={n: SimpleNamespace(name=n, dates=days) for n in SV.BASELINES}, data={},
                 coin_role=SVS.COIN_ROLE, synthetic=False)
    with pytest.raises(RD.ReadingRefused, match="Q-264"):
        RD.check_world(w, SVS.COIN_ROLE)
    import dataclasses

    same = dataclasses.replace(w, band=(float(lim["band_lo_ticks"]), float(lim["band_hi_ticks"])))
    with pytest.raises(RD.ReadingRefused) as e:                     # refused later, for its missing news calendar
        RD.check_world(same, SVS.COIN_ROLE)
    assert "Q-264" not in str(e.value) and np.isfinite(lim["lo_ticks"])
