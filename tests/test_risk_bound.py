"""Q-264 round 4 (the lead's ruling): S3 and S4 drawn after the stops, each under the risk the design's own stops carry.

* `resolution_range.StopReference` on the synthetic world (`tests/survey_route_world.py`): its stops are
  `survey_route.stop_on`'s at the caps alone, day for day (the rounding rule); s_ref is the exact lower median of the
  per-day smallest stop among the on components, over the days with a stop, recomputed apart; it refuses a day after
  the search years (2024-01-02) and one of the confirmation window, and reads no day from 2024-01-02 on;
* `risk_caps`: S3 the Combine row's cap_micros, S4 the least of the funded rows', a micro's tick value -- read apart
  from `stop_band.csv`;
* on the five-slot synthetic space under the round-3 hand region and the world's stop reference: S3 and S4 come last
  and read every slot's on/off and k; every unit point, the cube's corners and many Sobol points decode under the risk
  bound and the guard `risk_bound` never fires (the class `risk_room` counts the designs whose bound falls below the
  low end); a mutant without the bound trips the guard; a hand-built design above its bound is refused under
  `risk_bound`; the Sampler is deterministic at its seed and its ledger holds no `risk_bound` or `resolution` row.
"""
from __future__ import annotations

import csv
import dataclasses
import math
import sys
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parent.parent
for _p in (ROOT, ROOT / "tests", ROOT / "identity"):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

from extended import design_trades as DT  # noqa: E402
from extended import lever_space as LS  # noqa: E402
from extended import resolution_range as RES  # noqa: E402
from extended import search_space as SS  # noqa: E402
from extended import survey_parts as SP  # noqa: E402
from extended import survey_route as SR  # noqa: E402
from extended import triggers as T  # noqa: E402

import survey_route_world as RW  # noqa: E402
import test_resolved_draw as TD  # noqa: E402

EPS = 1e-9


@pytest.fixture(scope="module")
def world():
    b = RW.bars()
    hist = T.History.from_bars(b)
    cal = RW.fake_sources(b)
    kw = RW.build_kw(hist, cal)
    trail = SR.trailing(hist, day_kinds=kw["day_kinds"], cal=cal)
    return {"hist": hist, "trail": trail, "ref": RES.StopReference(hist.days, trail)}


def test_the_stops_are_the_routes_own_rule_day_for_day(world):
    ref, trail = world["ref"], world["trail"]
    caps = dict(LS.stop_caps(), band_lo_ticks=LS.stop_caps()["floor_ticks"], band_hi_ticks=LS.stop_caps()["cap_ticks"])
    seen = 0
    for sess, s1 in (("evening", "evening"), ("asia", "asia"), ("london", "london"), ("ny_am", "ny"), ("ny_pm", "ny")):
        for k in (0.05, 0.13, 0.27, 0.5, 1.1, 2.3, 4.0):
            got = ref.stops(sess, k)
            want = [SR.stop_on(k, float(x), caps)[0] for x in trail[s1]]
            assert [None if math.isnan(g) else int(g) for g in got] == want, (sess, k)
            seen += sum(x is not None for x in want)
    assert seen > 0
    assert ref.stops("ny_am", 0.27) is ref.stops("ny_pm", 0.27)           # cached by (session, k): ny_am and ny_pm share ny


def test_s_ref_is_the_exact_lower_median_of_the_days_smallest_stop(world):
    ref, trail = world["ref"], world["trail"]
    caps = dict(LS.stop_caps(), band_lo_ticks=LS.stop_caps()["floor_ticks"], band_hi_ticks=LS.stop_caps()["cap_ticks"])
    for comps in ((("ny_am", 0.3),), (("ny_am", 0.3), ("evening", 2.0)), (("london", 1.2), ("asia", 1.5), ("ny_pm", 0.2)),
                  (("ny_am", 0.3), ("ny_pm", 0.45))):
        per_day = []
        for i in range(len(ref.days)):
            st = [SR.stop_on(k, float(trail["ny" if s.startswith("ny") else s][i]), caps)[0] for s, k in comps]
            st = [x for x in st if x is not None]
            if st:
                per_day.append(min(st))
        assert per_day, comps
        v = sorted(per_day)
        want = v[math.ceil(len(v) / 2) - 1]                                 # the lower median (inverted CDF at 1/2)
        assert ref.s_ref(comps) == want and ref.s_ref(tuple(reversed(comps))) == want, comps
    assert ref.s_ref(()) is None
    assert ref.s_ref((("london", 0.01),)) is None                            # no day with a stop inside the caps


def test_the_reference_reads_the_search_years_only(world):
    days, trail = list(world["hist"].days), world["trail"]
    assert max(world["ref"].days) <= "2023-12-29"
    for late in ("2024-01-02", "2026-07-17"):
        with pytest.raises(DT.DesignRefused):
            RES.StopReference(days[:-1] + [late], trail)
    with pytest.raises(RES.RangeRefused):
        RES.StopReference(days, {k: v[:-1] for k, v in trail.items()})


def test_the_risk_caps_are_the_stop_band_rows():
    rows = {}
    with open(LS.ROOT / LS.STOP_BAND_REL, newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if r.get("market") == LS.STOP_BAND_MARKET:
                rows[r["state"]] = r
    got = RES.risk_caps()
    assert got["S3"] == float(rows["combine"]["cap_micros"])
    assert got["S4"] == min(float(rows[s]["cap_micros"]) for s in ("funded_below_2000", "funded_at_or_above_2000"))
    assert got["tick_value"] == float(rows["combine"]["tick_value"]) == LS.stop_caps()["tick_value_mnq"]


@pytest.fixture(scope="module")
def spaces(world):
    sp = TD.five_slot_space()
    region = TD.hand_region(sp)
    return {"sp": sp, "region": region, "nar": RES.resolved_space(sp, region, world["ref"]), "ref": world["ref"]}


def _slots(nar):
    return [(SS.slot_dim(sl.name, "on"), sl.session, SS.slot_dim(sl.name, "S1")) for sl in nar.slots]


def _bounds(spaces, d):
    sp = spaces["sp"]
    static = {x: (float(sp.dim(x).lo), float(sp.dim(x).hi)) for x in RES.RISK_DIMS}
    return RES.risk_bounds(spaces["ref"], _slots(spaces["nar"]), d, static, RES.risk_caps())


def test_s3_and_s4_come_last_and_read_the_stops(spaces):
    sp, nar = spaces["sp"], spaces["nar"]
    names = list(nar.names())
    assert names[-2:] == ["S3", "S4"] and sorted(names) == sorted(sp.names())
    assert [n for n in names if n not in ("S3", "S4")] == [n for n in RES.resolved_space(sp, spaces["region"]).names()
                                                         if n not in ("S3", "S4")]
    for x in ("S3", "S4"):
        d = nar.dim(x)
        assert (d.lo, d.hi) == (sp.dim(x).lo, sp.dim(x).hi) and d.hi_of is not None
        assert set(d.bound_on) == {n for sl in nar.slots for n in (f"{sl.name}.on", f"{sl.name}.S1")}
    with pytest.raises(SP.PartsRefused, match="round 4"):
        with RW.s1_loaded():
            SP.make_space(slots=TD.SLOTS5, sources=TD.SOURCES5, held=SP.HELD, design_wide=["S2"], stops=spaces["ref"])


def _points(d: int, seed: int) -> list[np.ndarray]:
    from scipy.stats import qmc

    rng = np.random.default_rng(seed)
    pts = [np.zeros(d), np.full(d, np.nextafter(1.0, 0.0))]
    pts += [np.where(rng.random(d) < 0.5, 0.0, np.nextafter(1.0, 0.0)) for _ in range(256)]
    return pts + list(qmc.Sobol(d, scramble=True, seed=seed).random_base2(12))


def test_every_drawn_design_is_under_its_risk_bound_and_the_guard_never_fires(spaces):
    nar = spaces["nar"]
    classes: dict[str, int] = {}
    binds = 0
    for u in _points(nar.d, TD.SEED):
        d = nar.decode(u)
        why = nar.check(d)
        cls = why[0] if why else "ok"
        classes[cls] = classes.get(cls, 0) + 1
        assert cls not in (RES.BOUND_CLASS, RES.REFUSAL_CLASS), why
        b = _bounds(spaces, d)
        if cls == "ok":
            assert b is not None
            for x in RES.RISK_DIMS:
                assert nar.dim(x).lo <= d[x] <= b[x] + EPS * max(1.0, b[x]), (x, d[x], b)
            binds += b["S3"] < nar.dim("S3").hi or b["S4"] < nar.dim("S4").hi
    assert classes.get("ok", 0) > 0 and binds > 0, classes                   # not vacuous: the bound binds
    assert classes.get(RES.ROOM_CLASS, 0) > 0, classes                       # and the room is refused, counted


def test_a_mutant_without_the_bound_trips_the_guard(spaces):
    nar = spaces["nar"]
    mut = dataclasses.replace(nar, dims=tuple(dataclasses.replace(d, hi_of=None, bound_on=())
                                              if d.name in RES.RISK_DIMS else d for d in nar.dims))
    fired = sum((mut.check(mut.decode(u)) or ("",))[0] == RES.BOUND_CLASS for u in _points(nar.d, TD.SEED)[:1024])
    assert fired > 0


def test_a_hand_built_design_above_its_bound_is_refused_by_the_guard(spaces):
    import screen_identity as SI

    nar = spaces["nar"]
    got = SI.sample_designs(nar, 64, TD.SEED)
    for x in RES.RISK_DIMS:
        d = next(y for y in got if _bounds(spaces, y)[x] < nar.dim(x).hi * 0.99)
        b = _bounds(spaces, d)[x]
        out = dict(d, **{x: min(b * 1.01, float(nar.dim(x).hi))})
        assert nar.check(out)[0] == RES.BOUND_CLASS, x
        assert nar.check(dict(d, **{x: b}))  is None                          # at the bound itself: admitted


def test_the_draw_is_deterministic_and_never_refused_by_a_guard(spaces):
    nar = spaces["nar"]
    proto = SS.Protocol("composite", (("2021-01-04", "2021-04-30"),), (0,), 0)
    reread = tuple(range(1, 1 + SS.MIN_REREAD_SEEDS))

    def draw(seed, n=128):
        led = SS.CellLedger()
        got = SS.Sampler(nar, seed=seed, method="sobol").survey(
            n, ledger=led, protocol=proto, reread_seeds=reread, declaration_sha256=SS.protocol_sha256(proto, reread))
        return got, led.counts()["by_class"]

    got, by = draw(TD.SEED)
    assert len(got) == 128 and by.get(RES.BOUND_CLASS, 0) == 0 and by.get(RES.REFUSAL_CLASS, 0) == 0, by
    again, _ = draw(TD.SEED)
    assert [SS.design_id(d) for d in got] == [SS.design_id(d) for d in again]
    for d in got:
        b = _bounds(spaces, d)
        assert all(d[x] <= b[x] + EPS * max(1.0, b[x]) for x in RES.RISK_DIMS)


# ------------------------------------------------------------------------------------------------ round 5: the pinned file


def _written(tmp_path, ref, name="f13_stop_reference"):
    from extended import results as XR

    paths = XR.write_result(ref.frame(), name, script=RES.SCRIPT, seed=None, require_seed=False,
                            parameters={"task": "test"}, results_dir=tmp_path, exploratory=False, variant_count=1,
                            description="a test's stop reference")
    return Path(paths[0])


def test_the_file_round_trips_and_its_identity_holds_on_the_world(world, tmp_path):
    ref, hist, trail = world["ref"], world["hist"], world["trail"]
    f = ref.frame()
    assert tuple(f.columns) == RES.STOPS_COLUMNS and len(f) == 4 * len(hist.days)
    p = _written(tmp_path, ref)
    back = RES.StopReference.from_csv(p.read_bytes())
    RES.check_stop_identity(back, hist.days, trail)                          # holds: exact in ticks, blank where NaN
    assert back.days == ref.days
    for x in ref.trail:
        a, b = ref.trail[x], back.trail[x]
        assert np.array_equal(np.isnan(a), np.isnan(b)) and (a[~np.isnan(a)] == b[~np.isnan(b)]).all()
    for comps in ((("ny_am", 0.3),), (("ny_am", 0.3), ("evening", 2.0))):
        assert back.s_ref(comps) == ref.s_ref(comps)
    assert RES.STOPS_RESULT == "results/f13_stop_reference.csv"
    src = (ROOT / "scripts" / "f13_resolution_map.py").read_text(encoding="utf-8")
    assert 'STOPS_NAME = "f13_stop_reference"' in src and '("resolution", "stops")' in src


def test_the_identity_refuses_a_difference(world):
    ref, hist, trail = world["ref"], world["hist"], world["trail"]
    i = int(np.flatnonzero(np.isfinite(trail["ny"]))[3])
    for change in ("value", "blank", "days"):
        t = {k: np.array(v, dtype=float) for k, v in trail.items()}
        days = list(hist.days)
        if change == "value":
            t["ny"][i] += 0.25 / 20                                         # one tick in one of twenty ranges
        elif change == "blank":
            t["asia"][int(np.flatnonzero(np.isfinite(t["asia"]))[0])] = np.nan
        else:
            days = days[:-1]
        with pytest.raises(RES.RangeRefused, match="round 5"):
            RES.check_stop_identity(ref, days, t)


def test_the_file_refuses_a_held_out_day_and_a_bad_shape(world, tmp_path):
    f = world["ref"].frame()
    late = f.copy()
    late.loc[late["day"] == late["day"].iloc[-1], "day"] = "2024-01-02"
    with pytest.raises(DT.DesignRefused):
        RES.StopReference.from_csv(late.to_csv(index=False).encode("utf-8"))
    conf = f.copy()
    conf.loc[conf["day"] == conf["day"].iloc[-1], "day"] = "2026-07-17"
    with pytest.raises(DT.DesignRefused, match="confirmation"):
        RES.StopReference.from_csv(conf.to_csv(index=False).encode("utf-8"))
    with pytest.raises(RES.RangeRefused, match="columns"):
        RES.StopReference.from_csv(f.rename(columns={"trail_ticks": "trail_pts"}).to_csv(index=False).encode())
    with pytest.raises(RES.RangeRefused, match="same distinct days"):
        RES.StopReference.from_csv(f.drop(index=f.index[f["session"] == "ny"][0]).to_csv(index=False).encode())
    neg = f.copy()
    neg.loc[neg["trail_ticks"].notna().idxmax(), "trail_ticks"] = -1.0
    with pytest.raises(RES.RangeRefused, match="not a range"):
        RES.StopReference.from_csv(neg.to_csv(index=False).encode())


def test_the_load_verifies_the_cited_sha_and_the_manifest(world, tmp_path):
    import hashlib
    import json

    p = _written(tmp_path, world["ref"])
    sha = hashlib.sha256(p.read_bytes()).hexdigest()
    with pytest.raises(RES.RangeRefused, match="not cited"):
        RES.StopReference.load(p, sha256="<...> the map's clean run")
    with pytest.raises(RES.RangeRefused, match="no stop reference"):
        RES.StopReference.load(tmp_path / "absent.csv", sha256=sha)
    with pytest.raises(RES.RangeRefused, match="not a clean run's"):           # a test's write is no clean run
        RES.StopReference.load(p, sha256=sha)
    mp = Path(str(p) + ".manifest.json")
    m = json.loads(mp.read_text(encoding="utf-8"))
    m["provenance"] = dict(m.get("provenance") or {}, clean_run={"name": "a test's stand-in"})
    mp.write_text(json.dumps(m), encoding="utf-8")
    got = RES.StopReference.load(p, sha256=sha)                               # the positive control
    RES.check_stop_identity(got, world["hist"].days, world["trail"])
    with pytest.raises(RES.RangeRefused, match="not the cited"):
        RES.StopReference.load(p, sha256="0" * 64)
    with pytest.raises(SP.PartsRefused, match="round 5"):
        SP.load_stops({"result": RES.STOPS_RESULT, "sha256": "<...> the map's clean run"})
    with pytest.raises(SP.PartsRefused, match="round 5"):
        SP.load_stops({"result": RES.STOPS_RESULT})


def test_the_licence_guard_finds_no_level_in_the_file(world):
    from extended import price_levels as PL

    lines = world["ref"].frame().to_csv(index=False).splitlines()
    assert PL.scan_lines(RES.STOPS_RESULT, lines, schema=False) == []
    shifted = world["ref"].frame()
    shifted["trail_ticks"] = shifted["trail_ticks"] * 0 + 15000.0                # the positive control: a level column
    assert PL.scan_lines(RES.STOPS_RESULT, shifted.to_csv(index=False).splitlines(), schema=False)
