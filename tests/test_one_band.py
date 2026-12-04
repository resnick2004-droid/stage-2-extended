"""Q-264, the lead's rulings: one stop band for the route and the gate -- round 2, at the design's own risks.

* the band is D-212 (1)'s arithmetic (Stage 2's `stop_band.py` `band_rows`): per state, the narrow edge max(the
  state's cost-drag floor, ceil(risk / (cap_micros x tick value))) and the wide edge floor(risk / tick value); at each
  state's own risk in Stage 2's file it reproduces that row exactly (the Combine's at its risk, each funded tier's at
  its own), read apart from `lever_space` here; both edges are monotone in the risk;
* the design's band is the intersection over its states (the evaluation at S3, both funded tiers at S4), read from the
  route's firm levers; it may be empty; a missing or non-positive risk refuses;
* `survey_route.stop_on` stands a day aside below and above the band on the **rounded** stop, both edges inside, after
  the caps' own reasons; limits without a band refuse; a passed copy of a route's limits off them refuses;
* on the synthetic world a route whose k reach stops outside its design's band trades none of them: its table carries
  the band, its `stop_band` key against it is 0 and its stand-aside counts carry the band's reason -- **structurally
  0**; the positive control, the same route at the caps alone (`survey_route.at_caps`), trades them and the key is
  above 0;
* the playbook's stop rule is the route's on every day; the causal threshold is the least stop the route can issue
  (its band's floor); the reading's gate band is the table's own, a table without one refused.
"""
from __future__ import annotations

import csv
import math
import sys
from pathlib import Path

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

#: the tests' design risk (S3 = S4): its band's narrow edge the funded tier below the threshold's (above the caps'
#: floor), its wide edge far above the toys' stops -- so the toys' London and NY AM stops straddle the narrow edge
RISK = 600.0


def _rows_apart() -> dict[str, dict[str, str]]:
    with open(ROOT / "vendor" / "stage2" / "results" / "stop_band.csv", encoding="utf-8", newline="") as fh:
        rows = [r for r in csv.DictReader(fh) if r["market"] == "NQ"]
    return {r["state"]: r for r in rows}


def _apart(r, risk: float) -> tuple[int, int]:
    tv, cap = float(r["tick_value"]), int(float(r["cap_micros"]))
    return max(int(float(r["cost_drag_floor_ticks"])), math.ceil(risk / (cap * tv))), math.floor(risk / tv)


def test_each_row_of_the_file_is_the_arithmetic_at_its_own_risk():
    apart = _rows_apart()
    got = LS.stop_band_rows()
    assert [s for s, _ in LS.STOP_BAND_STATES] == list(got["rows"]) and len(got["sha256"]) == 64
    for state, _ in LS.STOP_BAND_STATES:
        r = apart[state]
        want = (int(float(r["narrow_ticks"])), int(float(r["wide_ticks"])))
        assert LS.band_at_risk(got["rows"][state], float(r["risk"])) == want == _apart(r, float(r["risk"])), state
    comb = apart["combine"]                                       # the Combine row at its own risk (the H4 band)
    b = LS.stop_band()
    assert (b["lo_ticks"], b["hi_ticks"]) == (int(float(comb["narrow_ticks"])), int(float(comb["wide_ticks"])))
    d = LS.design_band(float(comb["risk"]), float(apart["funded_at_or_above_2000"]["risk"]))
    assert tuple(d["states"]["combine"]) == (b["lo_ticks"], b["hi_ticks"])


def test_the_band_is_monotone_in_the_risk_and_the_design_band_is_the_intersection():
    rows = LS.stop_band_rows()["rows"]
    caps = LS.stop_caps()
    risks = np.linspace(caps["floor_ticks"] * caps["tick_value_mnq"], caps["room"], 97)
    for state, row in rows.items():
        b = [LS.band_at_risk(row, float(x)) for x in risks]
        assert all(a[0] <= c[0] and a[1] <= c[1] for a, c in zip(b, b[1:])), state
        assert all(x == _apart(row, float(r)) for x, r in zip(b, risks))
    for s3 in risks[::8]:
        for s4 in risks[::8]:
            d = LS.design_band(float(s3), float(s4))
            st = {s: LS.band_at_risk(rows[s], float(s3 if lever == "S3" else s4)) for s, lever in LS.STOP_BAND_STATES}
            assert (d["lo_ticks"], d["hi_ticks"]) == (max(v[0] for v in st.values()), min(v[1] for v in st.values()))
    empty = LS.design_band(float(risks[4]), float(risks[-1]))     # a small evaluation risk, a large funded one
    assert empty["lo_ticks"] > empty["hi_ticks"]
    for bad in (0.0, -1.0, float("nan")):
        with pytest.raises(LS.LeverRefused):
            LS.design_band(bad, RISK)


def _design(sp, **over):
    d = RW.base_point(sp)
    d.update({"S3": RISK, "S4": RISK, **over})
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
    return {"hist": hist, "cal": cal, "rt": rt, "sp": sp}


def test_the_routes_limits_are_its_designs_band(world):
    import dataclasses

    rt = world["rt"]
    lim, caps, d = SR.limits(rt), LS.stop_caps(), LS.design_band(RISK, RISK)
    assert SR.risks(rt) == (RISK, RISK)
    assert all(lim[k] == caps[k] for k in caps)
    assert (lim["band_lo_ticks"], lim["band_hi_ticks"]) == (d["lo_ticks"], d["hi_ticks"])
    assert (lim["lo_ticks"], lim["hi_ticks"]) == (max(caps["floor_ticks"], d["lo_ticks"]),
                                                  min(caps["cap_ticks"], d["hi_ticks"]))
    assert caps["floor_ticks"] < d["lo_ticks"] <= d["hi_ticks"] < caps["cap_ticks"], "the test's band inside the caps"
    at = SR.limits(SR.at_caps(rt))
    assert (at["band_lo_ticks"], at["band_hi_ticks"]) == (caps["floor_ticks"], caps["cap_ticks"])
    with RW.s1_loaded():                                          # another risk, another band
        other = SR.route(world["sp"], _design(world["sp"], S4=2.5 * RISK), side_rules=RW.SIDE_RULES,
                         source_params={"rl3": RW.RL3_PARAMS})
    assert SR.limits(other)["band_lo_ticks"] > lim["band_lo_ticks"]
    gone = dataclasses.replace(rt, firm_levers={k: v for k, v in rt.firm_levers.items() if k != "S4"})
    with pytest.raises(SR.RouteRefused, match="S4"):
        SR.limits(gone)


def test_the_stop_stands_aside_outside_the_band_on_the_rounded_stop(world):
    lim = SR.limits(world["rt"])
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
        SR.check_caps(dict(lim, band_lo_ticks=lo - 1), world["rt"])
    assert SR.check_caps(None, world["rt"])["lo_ticks"] == lo and set(SR.STAND_ASIDE) >= {"below_band", "above_band"}


def _keys(out, band):
    years = sorted(set(out.trades["date"].astype(str).str[:4]))
    return SCR.route_table_keys(out, years=tuple(years), band=band)


def test_the_stop_band_key_is_structurally_zero_and_the_control_fires(world):
    lim = SR.limits(world["rt"])
    band = (float(lim["band_lo_ticks"]), float(lim["band_hi_ticks"]))
    out = SR.build(world["rt"], world["hist"], **RW.build_kw(world["hist"], world["cal"]))
    assert len(out.trades) > 0 and out.band == band
    st = out.aux["stop_ticks"].to_numpy(float)
    assert ((st >= band[0]) & (st <= band[1])).all()
    assert _keys(out, out.band)["stop_band"] == 0
    aside = {r: sum(c["stand_aside"][r] for c in out.counts.values() if isinstance(c, dict) and "stand_aside" in c)
             for r in SR.STAND_ASIDE}
    assert aside["below_band"] > 0, aside                         # the band is what stood those days aside
    # the positive control: the same route at the caps alone (as before Q-264), read against the design's band
    old = SR.build(SR.at_caps(world["rt"]), world["hist"], **RW.build_kw(world["hist"], world["cal"]))
    assert len(old.trades) > len(out.trades) and old.band != band
    assert _keys(old, band)["stop_band"] > 0


def test_the_playbooks_stop_rule_is_the_routes(world):
    rt = world["rt"]
    lim = SR.limits(rt)
    trail = SR.trailing(world["hist"], day_kinds=RW.build_kw(world["hist"], world["cal"])["day_kinds"],
                        cal=world["cal"])
    want = SR.stops(rt, trail)
    seen = set()
    for sl in rt.slots:
        rule = PBW.StopRule(float(sl.k), sl.s1_session, int(lim["floor_ticks"]), int(lim["cap_ticks"]), float(W.TICK),
                            int(lim["band_lo_ticks"]), int(lim["band_hi_ticks"]))
        got = [rule.stop(float(x)) for x in trail[sl.s1_session]]
        assert got == list(want[sl.name]), sl.name
        seen |= {why for _, why in got}
    assert {"below_band", ""} <= seen


def test_the_causal_threshold_is_the_least_stop_the_route_issues(world):
    from extended import survey_runner as RN

    got = RN.causal_min_rpc(world["rt"], 0.5)
    assert float(got) == SR.limits(world["rt"])["lo_ticks"] * 0.5 and RN.is_declared_threshold(got)
    assert float(RN.causal_min_rpc(SR.at_caps(world["rt"]), 0.5)) == LS.stop_caps()["floor_ticks"] * 0.5


def test_the_readings_gate_band_is_the_tables_own(world):
    from types import SimpleNamespace

    from extended import survey_reading as RD

    import dataclasses

    rt = world["rt"]
    out = SR.build(rt, world["hist"], **RW.build_kw(world["hist"], world["cal"]))
    lim = SR.limits(rt)
    assert RD.table_band(out, rt) == (float(lim["band_lo_ticks"]), float(lim["band_hi_ticks"])) and not out.at_caps
    with pytest.raises(RD.ReadingRefused, match="no stop band"):
        RD.table_band(SimpleNamespace(trades=out.trades, aux=out.aux, band=None), rt)
    # the red team's m-3: the band recomputed apart at the route's own S3 and S4
    shifted = dataclasses.replace(out, band=(out.band[0] + 1.0, out.band[1]))
    with pytest.raises(RD.ReadingRefused, match="design_band"):
        RD.table_band(shifted, rt)
    with RW.s1_loaded():
        other = SR.route(world["sp"], dict(_design(world["sp"]), S4=2.0 * RISK), side_rules=RW.SIDE_RULES,
                         source_params={"rl3": RW.RL3_PARAMS})
    assert LS.design_band(*SR.risks(other))["lo_ticks"] != out.band[0]      # the funded tier's floor moves with S4
    with pytest.raises(RD.ReadingRefused, match="design_band"):
        RD.table_band(out, other)                              # a table read against another design's risks
    capped = SR.build(SR.at_caps(rt), world["hist"], **RW.build_kw(world["hist"], world["cal"]))
    assert capped.at_caps
    with pytest.raises(RD.ReadingRefused, match="caps alone"):
        RD.table_band(capped, rt)
    with pytest.raises(RD.ReadingRefused, match="caps alone"):
        RD.table_band(dataclasses.replace(capped, at_caps=False), SR.at_caps(rt))
