"""The child process of `tests/test_survey_reading.py` (Q-234): F-13's reading call (`extended/survey_reading.py`, the
`survey_runner.DesignRunner` methods), the baselines' stop sources (`survey_runner.arm_stops`) and the stop-column check
(`extended/stop_columns.py`) on synthetic bars only (`tests/survey_parts_world.py` through `tests/survey_runner_child.py`'s
toy world), the vendored tree on its path, never the bar store. Prints one JSON line last.

    python tests/survey_reading_child.py stops          # every baseline's declared stops; planted disagreements refuse
    python tests/survey_reading_child.py reading        # the reading call's units, keys, book and its controls
    python tests/survey_reading_child.py e2e            # survey.read_all (the screen), promote, the inert check
    python tests/survey_reading_child.py stop-columns   # the stop-column check on the toy route and its plants
    python tests/survey_reading_child.py residue-control   # Q-276 (r-2): the residue filter's positive control
    python tests/survey_reading_child.py retained       # Q-264 round 9 (2): an arm keeps its keys only, values same

**The synthetic world** (`world`): the toy bars, calendar and day kinds of `survey_runner_child`, a stop band wide
enough for every toy stop (the route's own stood in at the caps, Q-264: `survey_route_world.band_at_caps`), no news
window, the major-news floor's calendar as `survey_parts.load_news` reads it (the vendored BLS and FOMC files and
BEA's landed calendar, declared since F-16's build, Q-297b fix round 1; Q-246's follow-up), the toy fee, and the
four baselines stood in by toy design jobs (each its
own S3: their engines and causal thresholds are the real baseline path's, their schedules the toy route's). Its coin
field is the tests' role's (`survey_seeds`' `survey_topstep_tests`, part SV-T). **The designs** are declared here, before
any run: `PASS_A` (London and NY AM), `PASS_B` (London alone), `PASS_C` (NY AM alone) -- each passing the real gate's
table keys on the toy -- and `GATED`, the runner child's toy design, whose unresolved share lies above D-212's line, so
the screen drops it; `INERT` is `PASS_A` with one purchase a month fewer (A11: the toy never buys nineteen a month) and
`MOVED` `PASS_A` with another evaluation risk (S3).

**The sizes** (the reading call reads them from the protocol, E-326 (3)): the screen at seeds `SCREEN_SEEDS`, every
`SCREEN_STRIDE`-th start; the deciding reading at `DECIDING_SEEDS`, every `DECIDING_STRIDE`-th start -- a stride the
declared deciding size never takes (it reads every start), chosen here only to keep the race light; the engine's door
reads no start (a `Reading` carries the seeds, blocks and horizon), so the promotion's code path is the declared one.
"""
from __future__ import annotations

import copy
import dataclasses
import json
import math
import sys
import tempfile
import tracemalloc
from pathlib import Path
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parent.parent
for p in (str(ROOT), str(ROOT / "tests")):
    if p not in sys.path:
        sys.path.insert(0, p)

import survey_runner_child as RC  # noqa: E402  (puts the vendored tree on the path)

import numpy as np  # noqa: E402

from extended import search_space as SS  # noqa: E402
from extended import survey as SV  # noqa: E402
from extended import survey_parts as SP  # noqa: E402
from extended import survey_reading as RD  # noqa: E402
from extended import survey_route as SR  # noqa: E402
from extended import survey_runner as RN  # noqa: E402
from extended import survey_screen as SCR  # noqa: E402
from extended import walker as WK  # noqa: E402

import survey_route_world as RW  # noqa: E402

SCREEN_SEEDS = (6, 7)
SCREEN_STRIDE = 32
DECIDING_SEEDS = (0, 1)
DECIDING_STRIDE = 64
REREAD_SEEDS = (8, 9, 10, 11, 12)
BASE_S3 = {"naive_coin": 900.0, "p14": 1000.0, "p15": 1100.0, "p16": 1200.0}
PARAMS = {"rl3": {"kind": RN.RL3_KIND, "cutoff": WK.slot(14, 30)}}

_S1 = RW.s1_loaded()
_S1.__enter__()                      # S1's stand-in for the whole child (the route's space reads S1)
_BAND = RW.band_at_caps()
_BAND.__enter__()                    # Q-264: the route's band stood in as the world's (wide) gate band is


def toy(sp, *, london=True, ny_am=True, **over) -> dict:
    """A toy design passing the real gate's table keys (the module docstring)."""
    d = RC.toy_design(sp, S2=1.0, **over)
    d = RW.with_slot(sp, d, "ny_am.0", T1="rl3", T4=None, T5=SS.TICKET, first=30, last=120, S1=0.15)
    d = RW.with_slot(sp, d, "london.0", T1="p14", T4=5, T5="market", first=0, last=60, S1=0.25)
    off = ["ny_pm.0"] + ([] if london else ["london.0"]) + ([] if ny_am else ["ny_am.0"])
    for sl in off:
        d = sp.repair({**d, f"{sl}.on": SS.OFF}, [f"{sl}.on"])
    why = sp.check(d)
    if why is not None:
        raise AssertionError(f"a toy design is refused by the space: {why}")
    return d


def designs(sp) -> dict[str, dict]:
    return {"PASS_A": toy(sp), "PASS_B": toy(sp, ny_am=False), "PASS_C": toy(sp, london=False),
            "GATED": RC.toy_design(sp), "INERT": toy(sp, A11=19), "MOVED": toy(sp, S3=1200.0)}


_W: dict = {}


def world(**over) -> RD.World:
    if "world" not in _W:
        sp, rsp = RC.toy_space()
        w = RC.world()
        base = RC.base()
        jobs = {}
        for name, s3 in BASE_S3.items():
            p = RC.prepared(sp, rsp, b=base, S3=s3)
            jobs[name] = RD.BaselineJob(name, p.dates, p.blocks, p.args, p.facts)
        _W.update(sp=sp, rsp=rsp, world=RD.World(
            hist=w["hist"], cal=w["cal"], day_kinds=w["kinds"], news_windows=RC.NO_NEWS,
            fee_for_stop=lambda s: RW.FEE, tick_value=RW.TICK_VALUE, market_entry_ticks=RW.ENTRY_TICKS,
            band=(1.0, 1.0e4), base=base, baselines=jobs, data={}, coin_role=RD.TESTS_ROLE, synthetic=True,
            news=SP.load_news()))
    return dataclasses.replace(_W["world"], **over) if over else _W["world"]


def runner(w: RD.World | None = None) -> RN.DesignRunner:
    return SP.make_runner(coin_role="survey_topstep_coins", side_rules=RN.SIDE_RULES, source_params=PARAMS) \
        if w is None else RN.DesignRunner(coin_role="survey_topstep_coins", side_rules=RN.SIDE_RULES,
                                          source_params=PARAMS, world=w)


def block(w: RD.World) -> tuple[str, str]:
    return w.dates[0], w.dates[-1]


def protocol(w: RD.World, seeds, stride: int, offset: int = 0) -> SS.Protocol:
    return SS.Protocol("composite", (block(w),), tuple(seeds), 0, start_stride=int(stride), start_offset=int(offset))


# ------------------------------------------------------------------------------------------------ stops


def stops() -> dict:
    """Every baseline's declared stops and threshold; each planted disagreement refuses, an unknown arm refuses."""
    import pfa_screen as PS
    import rc150_dev_test as R150
    import rc_dev_test as D

    from extended import h4_coin_source as CS
    from propedge.research import resolved_coin as rc

    problems = []
    got = {a: list(RN.arm_stops(a)) for a in SV.BASELINES}
    want = {"p14": sorted(int(x) for x in rc.RUNGS), "p15": [int(D.P15.stop_ticks)], "p16": [int(R150.SPEC.stop_ticks)],
            "naive_coin": [int(CS.P16_STOP_TICKS)]}
    if got != want:
        problems.append(f"the declared stops {got} are not the declarations' {want}")
    tv = RN.micro_tick_value()
    rpc = {a: RN.arm_min_rpc(a, tv) for a in SV.BASELINES}
    if any(rpc[a] != min(want[a]) * tv for a in SV.BASELINES):
        problems.append(f"a threshold is not the least declared stop times a micro's tick value: {rpc}")
    refused = {}
    try:
        RN.arm_min_rpc("p17", tv)
        refused["unknown"] = False
    except RN.RunnerRefused:
        refused["unknown"] = True
    plants = {
        "p15-spec": (D, "P15", dataclasses.replace(D.P15, stop_ticks=int(D.P15.stop_ticks) + 50), "p15"),
        "p15-cell": (D, "CELL", "rc_s999_all", "p15"),
        "p16-stop": (R150, "STOP", int(R150.STOP) + 10, "p16"),
        "p16-pfa": (PS, "P16_STOP_TICKS", int(PS.P16_STOP_TICKS) - 10, "p16"),
        "naive-build": (CS, "P16_STOP_TICKS", int(CS.P16_STOP_TICKS) - 50, "naive_coin"),
        "naive-follows-p16": (R150, "STOP", int(R150.STOP) + 10, "naive_coin"),
    }
    for name, (mod, attr, val, arm) in plants.items():
        old = getattr(mod, attr)
        setattr(mod, attr, val)
        try:
            RN.arm_stops(arm)
            refused[name] = False
        except RN.RunnerRefused:
            refused[name] = True
        finally:
            setattr(mod, attr, old)
    if not all(refused.values()):
        problems.append(f"a planted disagreement is admitted: {refused}")
    return {"ok": not problems, "problems": problems, "stops": got, "rpc": rpc, "refused": refused}


# ------------------------------------------------------------------------------------------------ the reading call


def reading() -> dict:
    """The reading call on the toy world: the protocol's own starts and seeds, every key, the gate's keys from the
    runner's own table, the real path deferred and equal to the eager one, the baselines independent of the design,
    a unit's net cash recomputed from the race's own records; and the controls."""
    w = world()
    sp = _W["sp"]
    ds = designs(sp)
    rn = runner(w)
    sched = SP.make_schedule()
    problems: list[str] = []
    pr = protocol(w, DECIDING_SEEDS, DECIDING_STRIDE, offset=1)
    out = rn.design_run(sched(ds["PASS_A"]), pr)
    want_starts = tuple(w.dates[1::DECIDING_STRIDE])
    if out.starts != want_starts or out.seeds != DECIDING_SEEDS:
        problems.append(f"the reading's starts {out.starts} or seeds {out.seeds} are not the protocol's")
    arm = out.arms[SV.DESIGN_ARM]
    shape = (len(want_starts), len(DECIDING_SEEDS))
    keys = set(RD.required_keys()) | set(SP.GATE_KEYS)
    if set(arm) != keys or any(np.asarray(v).shape != shape for v in arm.values()):
        problems.append(f"the design's arm is not every key at {shape}: {sorted(arm)}")
    rep = rn.table_keys(sched(ds["PASS_A"]), pr)
    if rep.trades_hash != out.trades_hash:
        problems.append("S-I1: the screen's table and the runner's own differ on the toy")
    if SCR.table_problems(rep, arm, SCR.TABLE_KEYS):
        problems.append("S-I2: the runner's table keys differ from the screen's")
    if not isinstance(out.real_path, SCR.Deferred):
        problems.append("design_run's real path is not deferred")
    full = rn(sched(ds["PASS_A"]), pr)
    same = all(np.array_equal(np.asarray(full.arms[SV.DESIGN_ARM][k]), np.asarray(arm[k]), equal_nan=True) for k in arm)
    lazy = out.real_path.thunk()
    same_real = all(np.array_equal(np.asarray(full.real_path[r][k]), np.asarray(lazy[r][k]), equal_nan=True)
                    for r in (SV.AS_TRADED, SV.REFLECTED) for k in RD.required_keys())
    starts, base = rn.baseline_arms(pr)
    same_base = starts == out.starts and all(np.array_equal(np.asarray(full.arms[b][k]), np.asarray(base[b][k]),
                                                            equal_nan=True) for b in SV.BASELINES for k in base[b])
    if not (same and same_real and same_base):
        problems.append(f"the split readings differ from the reference call (design {same}, real {same_real}, "
                        f"baselines {same_base})")
    # a deferred real path holds the schedule only: evicted from the kept preparations, it rebuilds the same table and
    # reads the same path; a rebuilt table that differs refuses (the planted control)
    for k in ("PASS_B", "PASS_C", "MOVED", "INERT"):
        RD.prepared(rn, sched(ds[k]))
    key = RD.design_id(sched(ds["PASS_A"]))
    evicted = key not in rn._prepared._by
    again = out.real_path.thunk()
    same_again = all(np.array_equal(np.asarray(again[r][k]), np.asarray(lazy[r][k]), equal_nan=True)
                     for r in (SV.AS_TRADED, SV.REFLECTED) for k in RD.required_keys())
    rn._prepared._by[key] = RD.prepared(rn, sched(ds["PASS_B"]))
    try:
        out.real_path.thunk()
        swapped = False
    except RD.ReadingRefused:
        swapped = True
    rn._prepared._by.pop(key)
    if not (evicted and same_again and swapped):
        problems.append(f"the deferred real path: evicted {evicted}, rebuilt equal {same_again}, a swapped table "
                        f"refused {swapped}")
    other = rn(sched(ds["PASS_B"]), pr)
    if not all(np.array_equal(np.asarray(other.arms[b][k]), np.asarray(base[b][k]), equal_nan=True)
               for b in SV.BASELINES for k in base[b]):
        problems.append("the baselines move with the design")
    if np.array_equal(np.asarray(other.arms[SV.DESIGN_ARM]["net_month_1"]), np.asarray(arm["net_month_1"])):
        problems.append("two designs read one journey (the arm does not move with the design)")
    # a unit's net cash at one month, from the race's own records (not the measures' function)
    prep = RD.prepared(rn, sched(ds["PASS_A"]))
    st = RD.starts_of(prep.dates, pr)[0]
    seed, part = w.coin()
    run = RN.run_unit(prep, st.index, list(DECIDING_SEEDS), st.horizon, seed=seed, part=part, history=0,
                      calendar=RD.calendar_set(prep.dates))
    month = 21
    if not np.allclose(run.records.rel[:, month], np.asarray(arm["net_month_1"])[0], rtol=0, atol=1e-9):
        problems.append("net_month_1 is not the race's relative cash at session 21")
    # Q-246 (B-1): each unit's share and booked count, from which the gate pools the reading's share
    rr, nb = np.asarray(arm["realised_risk"]), np.asarray(arm["realised_booked"])
    if not ((nb == np.round(nb)).all() and (nb > 0).any() and (np.abs(rr * nb - np.round(rr * nb)) < 1e-9).all()):
        problems.append("the realised share x booked count is not a whole count of trades within on every unit")
    pooled = SP.realised_pooled(*SP.realised_start_counts(rr, nb))
    if not (0.9 <= pooled[0] <= 1.0 and pooled[1] >= 0.0):
        problems.append(f"the toy's pooled realised share {pooled}")
    news = news_floor(w, rn, sched(ds["PASS_A"]), pr, out, problems)
    # the gate's realised risk and the book: computed, and each control fails
    share = float(np.min(arm["realised_risk"]))
    planted = [{"contracts": 3, "realised_risk": 50.0, "intended_capped_risk": 100.0},
               {"contracts": 2, "realised_risk": 100.0, "intended_capped_risk": 100.0},
               {"contracts": 0, "realised_risk": 0.0, "intended_capped_risk": 100.0}]
    planted_share = RD.realised_share(planted)
    try:
        RD.realised_share([{"contracts": 1}])
        no_figure = False
    except RD.ReadingRefused:
        no_figure = True
    n_pos = sum(len(v) for v in out.positions.values())
    SV.book_check(out)
    path, ps = next((k, v) for k, v in out.positions.items() if v)
    q = ps[0]
    bad = dataclasses.replace(out, positions={path: [q, dataclasses.replace(q, account="other", side=-q.side,
                                                                              ref="planted")]})
    try:
        SV.book_check(bad)
        book_caught = False
    except SV._Refused as e:
        book_caught = e.cls == "tier1"
    # the protocol and the world refuse what F-13's reading never takes
    refusals = {}
    for name, fn in {
        "horizon": lambda: RD.starts_of(w.dates, SS.Protocol("composite", (block(w),), (0,), 5)),
        "two-blocks": lambda: RD.starts_of(w.dates, SS.Protocol("composite", ((w.dates[0], w.dates[10]),
                                                                            (w.dates[20], w.dates[-1])), (0,), 0)),
        "no-protocol": lambda: rn(sched(ds["PASS_A"]), None),
        "real-role": lambda: runner(world(synthetic=False)),
        "coins-on-synthetic": lambda: runner(world(coin_role="survey_topstep_coins")),
        "baseline-missing": lambda: runner(world(baselines={k: v for k, v in w.baselines.items() if k != "p16"})),
        "baseline-off-dates": lambda: runner(world(baselines={**w.baselines, "p16": dataclasses.replace(
            w.baselines["p16"], dates=w.baselines["p16"].dates[1:])})),
        "route-as-baseline": lambda: RD.baseline_arm(prep, RD.starts_of(w.dates, pr)[:1], (0,), world=w),
        "tick-value": lambda: runner(world(tick_value=w.tick_value / 2)),                       # m-9
    }.items():
        try:
            fn()
            refusals[name] = False
        except (RN.RunnerRefused, SS.OffProtocol):
            refusals[name] = True
    if not all(refusals.values()):
        problems.append(f"a refusal is missing: {refusals}")
    if not (0.9 <= share <= 1.0 and planted_share == 0.5 and no_figure and n_pos > 0 and book_caught):
        problems.append(f"the realised share {share}, the planted share {planted_share}, the figure refusal "
                        f"{no_figure}, positions {n_pos} or the planted overlap {book_caught}")
    return {"ok": not problems, "problems": problems, "starts": list(out.starts), "shape": list(shape),
            "table": dict(rep.keys), "realised_min": share, "positions": n_pos, "refusals": refusals,
            "latency": RD.design_latency(prep), "news": news}


def _bls_day_in(dates) -> str:
    bls = {r["date"] for r in SP._csv_rows(SP_BLS())[1]}
    return next(d for d in dates if d in bls)


def news_floor(w: RD.World, rn, schedule, pr, out, problems: list[str]) -> dict:
    """Q-246 (the lead's follow-up): the major-news floor on the reading call. The run reports a count over every
    booked trade of every path (each ledger row joined to its interval, both ways); a planted maximum-size trade open
    across a BLS release minute, built from a real ledger row of the run, is a violation and the survey's `news_check`
    refuses it as conduct tier 1; the same trade at a non-release minute, below the maximum, or on a day with no release
    passes; a Topstep run without a count, or on other calendars, refuses as a defect."""
    from types import SimpleNamespace as NS

    rep = out.news
    if not isinstance(rep, dict) or rep.get("calendars") != sorted(SP.news_sources()) or rep.get("violations") != 0:
        problems.append(f"the reading's major-news count: {rep}")
        return {"report": rep}
    prep = RD.prepared(rn, schedule)
    sizing = prep.args["draws"]["sizing"]
    seed, part = w.coin()
    lag = int(prep.args["path"]["payout_lag_days"])
    booked = joined = 0
    template = None
    for st in RD.starts_of(prep.dates, pr):
        run = RN.run_unit(prep, st.index, list(pr.seeds), st.horizon, seed=seed, part=part, history=0,
                          calendar=RD.calendar_set(prep.dates))
        for u in RD.unit_rows(run.records, st, pr.seeds, name="design", arm=RN.POINT, blocks=prep.blocks,
                              facts=prep.facts, latency=0.0, lag=lag):
            led = {(st.index + int(t["historical_day"]), int(t["trade_index"])) for t in u["_trades"]
                   if t.get("contracts")}
            iv = {(int(r["i"]), int(r["j"])) for r in u["_rows"]}
            booked += sum(1 for t in u["_trades"] if t.get("contracts"))
            joined += len(led & iv)
            if led != iv:
                problems.append(f"the ledger's booked trades and the race's intervals differ at {st.date}: "
                                f"{sorted(led ^ iv)[:3]}")
            template = template or next((t for t in u["_trades"] if t.get("contracts")), None)
    if booked != rep["checked"] or joined != booked or template is None:
        problems.append(f"the count checked {rep['checked']} trades, the ledgers book {booked}, {joined} joined")
        return {"report": rep}
    day = _bls_day_in(prep.dates)
    i = list(prep.dates).index(day)
    st0 = RD.Start(i, day, 1)
    cap = int(template["cap_micros"])

    def lane(fill, exit_, n=cap):
        return {"_rows": [{"i": i, "j": 0, "fill_bar": float(fill), "exit_bar_at_R": float(exit_)}],
                "_trades": [{**template, "historical_day": 0, "trade_index": 0, "contracts": n}]}

    def count(lg, at=st0):
        r = SP.news_report(w.news)
        SP.news_add(r, RD.news_log(lg, at, prep.dates, sizing), w.news, "planted")
        return r

    planted = count(lane(WK.slot(7, 20), WK.slot(7, 45)))         # 08:20 to 08:45 ET across the 08:30 release
    clean = {"non-release minute": count(lane(WK.slot(9, 0), WK.slot(9, 30))),
             "below the maximum": count(lane(WK.slot(7, 20), WK.slot(7, 45), n=cap - 1)) if cap > 1 else None,
             "closed at the minute": count(lane(WK.slot(7, 0), WK.slot(7, 30)))}
    other = next(k for k, d in enumerate(prep.dates) if d != day and d not in {r["date"] for r in
                                                                                  SP._csv_rows(SP_BLS())[1]})
    clean["no release that day"] = count(lane(WK.slot(7, 20), WK.slot(7, 45)) | {"_rows": [
        {"i": other, "j": 0, "fill_bar": float(WK.slot(7, 20)), "exit_bar_at_R": float(WK.slot(7, 45))}]},
        RD.Start(other, prep.dates[other], 1))
    # the toy's runner stands for a tests' runner (the deciding Topstep checks of BEA's state are the unit tests'):
    # the violation refuses as tier 1; a Topstep run refuses with no count, and before BEA is declared at all (m-2)
    ctx = NS(spec=NS(parts={"runner": {"id": "survey_world:make_runner"}}))
    top = NS(spec=NS(parts={"runner": {"id": SV.TOPSTEP_RUNNER}}))
    caught = {}
    try:
        SV.news_check(ctx, dataclasses.replace(out, news=planted))
        caught["violation"] = False
    except SV._Refused as e:
        caught["violation"] = e.cls == "tier1" and e.reason.startswith("major news")
    for name, bad in {"no count": None, "BEA undeclared": rep}.items():
        declared0 = SP.BEA_DECLARED
        if name == "BEA undeclared":                     # BEA landed with F-16's build (Q-297b fix round 1): the
            SP.BEA_DECLARED = False                      # undeclared state planted, its refusal still read
        try:
            SV.news_check(top, dataclasses.replace(out, news=bad))
            caught[name] = False
        except SV.SurveyRefused:
            caught[name] = True
        finally:
            SP.BEA_DECLARED = declared0
    try:                                                 # and at the declared state the same report reads
        SV.news_check(top, dataclasses.replace(out, news=rep))
        caught["BEA declared reads"] = SP.BEA_DECLARED is True and sorted(rep["calendars"]) == \
            sorted(SP.news_sources())
    except SV.SurveyRefused:
        caught["BEA declared reads"] = False
    # m-3: a full-size fill at the open of the bar stamped 07:30 CT is in the market at the release instant
    caught["open of the release bar"] = count(lane(WK.bar_of(7, 30), WK.slot(7, 45)))["violations"] == 1
    # m-4: the stress arms counted through the same door (`DesignRunner.stress_news`), every booked trade
    arms = rn.stress_news(schedule, pr)
    caught["stress arms"] = set(arms) == {a for a in RN.ARMS if a != RN.POINT} and all(
        a["checked"] > 0 and a["violations"] == 0 and a["calendars"] == rep["calendars"] for a in arms.values())
    SV.news_check_arms(ctx, arms)
    try:
        RD.news_log({"_rows": [], "_trades": [{**template, "historical_day": 0, "trade_index": 0}]}, st0, prep.dates,
                    sizing)
        caught["no interval"] = False
    except RD.ReadingRefused:
        caught["no interval"] = True
    SV.news_check(ctx, out)                                       # the real run's count passes
    for name, c in clean.items():
        if c is not None and c["violations"] != 0:
            problems.append(f"a clean plant was counted a violation: {name}")
    if planted["violations"] != 1 or not all(caught.values()):
        problems.append(f"the planted violation {planted} or a refusal {caught}")
    return {"report": rep, "booked": booked, "planted": planted["violations"], "caught": caught,
            "stress_checked": {a: r["checked"] for a, r in arms.items()},
            "clean": {k: (None if c is None else c["violations"]) for k, c in clean.items()}}


def SP_BLS() -> Path:
    from extended import VENDOR_STAGE2

    return VENDOR_STAGE2 / SP.BLS_FILES[0]


# ------------------------------------------------------------------------------------------------ end to end


class _Cal:
    def __init__(self, dates):
        self.dates = tuple(dates)
        self._at = {d: i for i, d in enumerate(self.dates)}

    def sessions_left(self, d) -> int:
        return len(self.dates) - self._at[str(d)]


def context(tmp: Path, *, savings: bool = True):
    """A survey context on the toy world (the module docstring): W42-R2's fixture objective (`survey_world`), the real
    gate, the schedule builder and the reading call, the ledger's survey role holding every declared design."""
    import survey_world as SW

    W42, _ = SW.load_w42()
    SW.w42_root(tmp)
    old = SV.ROOT
    SV.ROOT = tmp
    try:
        obj = SV.load_objective(W42)
    finally:
        SV.ROOT = old
    # the fixture's objective is set on `survey_world`'s latent scale, not the toy's dollars: its do-nothing floor and
    # its `not_paid_within_B` bound are opened here so the promotion reads its cells (each floor still read, beside)
    obj = dataclasses.replace(obj, floor=-1.0e9, limits=tuple(
        {**x, "bound": math.inf if x["direction"] == "<=" else -math.inf} if x["name"] == SV.NOT_PAID else x
        for x in obj.limits))
    w = world()
    sp = _W["sp"]
    ds = designs(sp)
    E = SV.Engine.default()
    names = tuple(lim.name for lim in W42.LIMITS)
    decl = SS.Protocol("composite", (block(w),), DECIDING_SEEDS, 0)
    screen = SS.Screen(SCREEN_SEEDS, SCREEN_STRIDE, 0, ("survey",), 2)
    sha = SS.protocol_sha256(decl, REREAD_SEEDS, names, screen)
    led = E.SS.CellLedger()
    from extended import survey_seeds as SVS

    pen = led.begin("survey", SVS.issue("survey_topstep_tests"), protocol=decl, reread_seeds=REREAD_SEEDS,
                    measures=names, declaration_sha256=sha, screen=screen)
    for d in ds.values():
        pen.record(sp, d, refusal=None)
    pen.close()
    spec = SV.Spec(raw={}, prereg_id="F-99", survey_n=len(ds), method="sobol", survey_seed=0, max_proposals=64,
                   rounds=0, round_seed=0, round_kw={}, measure="composite", blocks=(block(w),), seeds=DECIDING_SEEDS,
                   horizon=0, protocol_sha256=sha, baselines=SV.BASELINES, baseline_seed=0, candidates=1,
                   reread_seeds=REREAD_SEEDS, z=2.0, no_harm_margin=1.0e9, margin_row="fixture", values_row="fixture",
                   plateau_rule={}, plateau_seed=0, plateau_box_seed=None, parts={"runner": {"data": {}}},
                   screen={"seeds": SCREEN_SEEDS, "start_stride": SCREEN_STRIDE, "start_offset": 0,
                           "roles": ("survey",), "promote": 2})
    ctx = SV.Context(spec=spec, E=E, W=W42, obj=obj, calendar=w.dates, cal=_Cal(w.dates), space=sp,
                     gate=SP.make_gate(pair_cap=0.05), gate_keys=SP.GATE_KEYS, build_schedule=SP.make_schedule(),
                     runner=runner(w), playbook=lambda d: "", ledger=led,
                     protocol=protocol(w, DECIDING_SEEDS, DECIDING_STRIDE), limits=(), sha=sha)
    SV.check_engine_rereads(ctx)
    SV.record_baselines(ctx)                      # the baselines as cells of their own role, as `run_survey` does
    return ctx, ds


def e2e() -> dict:
    """`survey.read_all` at the screen (savings on: the gate's table first, the split run, the baselines once, the real
    path lazy), `survey.promote` to the deciding size, and E-324 (3)'s inert check (`survey.same_journey`) on the
    reading call's own journeys."""
    problems: list[str] = []
    with tempfile.TemporaryDirectory(prefix="q234-e2e-") as tmp:
        ctx, ds = context(Path(tmp))
        if not (SV.SAVINGS and SV.saves(ctx, "table") and SV.saves(ctx, "split")):
            problems.append("the reading call does not offer the screen's savings")
        if ctx.ledger.size != SV.SCREEN:
            problems.append("the ledger is not at the screen's size")
        read = [ds[k] for k in ("PASS_A", "PASS_B", "PASS_C", "GATED")]
        SV.read_all(ctx, read, "survey")
        st = ctx.stats.as_dict()
        ids = {k: ctx.E.SS.design_id(v) for k, v in ds.items()}
        dropped = {x["id"]: x["reason"] for x in st["dropped"]}
        screened = {r.id for r in ctx.screen_readings}
        if set(dropped) != {ids["GATED"]} or not dropped[ids["GATED"]].startswith("unresolved_share"):
            problems.append(f"the screen did not drop exactly the gated design on its table: {dropped}")
        if screened != {ids["PASS_A"], ids["PASS_B"], ids["PASS_C"]}:
            problems.append(f"the screened cells are not the three passing designs: {len(screened)}")
        if (st["table_reports"], st["design_runs"], st["baseline_runs"], st["baseline_reused"], st["real_deferred"],
                st["real_computed"]) != (4, 3, 1, 2, 3, 0):
            problems.append(f"the savings' counts at the screen: {st}")
        screen_starts = ctx.size_starts.get((SCREEN_STRIDE, 0))
        if screen_starts != tuple(ctx.calendar[::SCREEN_STRIDE]):
            problems.append("the screen read other starts than its stride's")
        for r in ctx.screen_readings:
            if tuple(r.seeds) != SCREEN_SEEDS:
                problems.append(f"a screen reading on the seeds {r.seeds}")
        promoted_error = None
        try:
            SV.promote(ctx)
        except SV.SurveyRefused as e:
            promoted_error = str(e)
        st2 = ctx.stats.as_dict()
        deciding = [r for r in ctx.readings]
        if promoted_error is not None:
            problems.append(f"the promotion refused: {promoted_error}")
        want = sorted(ctx.screen_readings, key=lambda r: (float(r.value), r.id))[:2]
        if [p["id"] for p in ctx.promoted] != [r.id for r in want] or len(deciding) != 2 or \
                any(tuple(r.seeds) != DECIDING_SEEDS for r in deciding) or \
                [r.id for r in deciding] != [r.id for r in want]:
            problems.append(f"the promotion's deciding readings: {[r.id for r in deciding]} for {ctx.promoted}")
        if ctx.ledger.size != SV.DECIDING or st2["baseline_runs"] != 2 or st2["design_runs"] != 5:
            problems.append(f"the deciding size's runs: {st2}")
        if ctx.size_starts.get((DECIDING_STRIDE, 0)) != tuple(ctx.calendar[::DECIDING_STRIDE]):
            problems.append("the deciding reading read other starts than its stride's")
        if ctx.floored or st2["real_computed"] != 3:
            problems.append(f"every screened cell's floors were read, its real path run once: {st2['real_computed']}")
        # E-324 (3): the inert check on the reading call's own journeys, on a re-read protocol
        rr = protocol(world(), REREAD_SEEDS, DECIDING_STRIDE)
        for k in ("PASS_A", "INERT", "MOVED"):
            SV.read_design(ctx, ds[k], rr, "reread")
        inert = SV.same_journey(ctx, ds["INERT"], ds["PASS_A"], rr)
        moved = SV.same_journey(ctx, ds["MOVED"], ds["PASS_A"], rr)
        try:
            SV.same_journey(ctx, ds["PASS_B"], ds["PASS_A"], rr)
            unread = False
        except SV.SurveyRefused:
            unread = True
        if not (inert and not moved and unread):
            problems.append(f"the inert check: inert {inert}, moved {moved}, an unread neighbour refused {unread}")
        # S-I1 and S-I2 on the reading call's own output: a planted table refuses the run
        out = ctx.memo[SV.memo_key(ctx, ds["PASS_A"], rr)]["out"]
        rep = SV.table_report(ctx, ds["PASS_A"], rr)
        caught = {}
        for name, plant in {"hash": dataclasses.replace(rep, trades_hash="0" * 64),
                            "unit": dataclasses.replace(rep, keys={**rep.keys, "supply": rep.keys["supply"] + 1})
                            }.items():
            try:
                SV._check_table(ctx, out, plant)
                caught[name] = False
            except SV.SurveyRefused:
                caught[name] = True
        SV._check_table(ctx, out, rep)
        for name, bad_out in {"no-hash": dataclasses.replace(out, trades_hash=None),            # m-3
                              "horizons": dataclasses.replace(out, horizons=tuple(h + 1 for h in out.horizons))
                              }.items():                                                     # m-8
            try:
                SV._check_table(ctx, bad_out, rep) if name == "no-hash" else SV.check_horizons(
                    ctx, bad_out, SV.sessions_left(ctx, bad_out.starts))
                caught[name] = False
            except SV.SurveyRefused:
                caught[name] = True
        SV.check_horizons(ctx, out, SV.sessions_left(ctx, out.starts))
        if out.horizons is None or not all(caught.values()):
            problems.append(f"a planted table or horizon is admitted: {caught}")
    return {"ok": not problems, "problems": problems, "stats": st, "promoted": ctx.promoted, "floored": ctx.floored,
            "promotion_refused": promoted_error, "deciding_readings": len(ctx.readings), "inert": inert,
            "moved": moved, "caught": caught}


# ------------------------------------------------------------------------------------------------ stop columns


def stop_columns() -> dict:
    """The stop-column check on the toy route against Q-171's own trailing range of the same bars, and its plants."""
    import pandas as pd

    from extended import s1_range as S1R
    from extended import stop_columns as SCOL

    import survey_parts_world as PW

    w = world()
    sp, rsp = _W["sp"], _W["rsp"]
    bars = PW.bars(long=True)
    trail = SCOL.reference_trail(S1R.day_table(bars, fomc=(), bls=(), src=w.cal))
    d = toy(sp)
    rt = SR.route(rsp, SP.expand(rsp, d), side_rules=RW.SIDE_RULES, source_params={"rl3": RW.RL3_PARAMS})
    tab = SR.build(rt, w.hist, cal=w.cal, day_kinds=w.day_kinds, news_windows=RC.NO_NEWS,
                   fee_for_stop=lambda s: RW.FEE, tick_value=RW.TICK_VALUE, market_entry_ticks=RW.ENTRY_TICKS)
    dates = list(w.dates)
    facts = SR.facts(tab, dates, tick_value=RW.TICK_VALUE)
    problems = []
    clean = SCOL.route_problems(rt, tab, trail, facts=facts, dates=dates)
    if clean:
        problems.append(f"the toy route's stop column fails the rule: {clean}")
    caught = {}
    one = copy.deepcopy(tab)
    one.aux.loc[one.aux.index[3], "stop_ticks"] += 1
    caught["aux-stop"] = bool(SCOL.route_problems(rt, one, trail))
    both = copy.deepcopy(tab)
    both.aux.loc[both.aux.index[3], "stop_ticks"] += 1
    both.trades.loc[both.trades.index[3], "stop_ticks"] += 1
    caught["both-columns"] = bool(SCOL.route_problems(rt, both, trail))
    caught["facts"] = bool(SCOL.route_problems(rt, tab, trail, facts={**facts, min(facts): dataclasses.replace(
        facts[min(facts)], stop_ticks=facts[min(facts)].stop_ticks + 1)}, dates=dates))
    look = {s: dict(zip(list(v), list(v.values())[1:] + [float("nan")])) for s, v in trail.items()}
    caught["look-ahead"] = bool(SCOL.route_problems(rt, tab, look))       # the trailing range read a day early
    day = str(tab.trades["date"].iloc[0])
    aside = {s: {**v, day: float("nan")} for s, v in trail.items()}
    caught["stand-aside"] = bool(SCOL.route_problems(rt, tab, aside))
    late = copy.deepcopy(tab)
    late.trades["date"] = late.trades["date"].astype(str).str.replace("2021-", "2024-", regex=False)
    late.aux["date"] = late.trades["date"]
    caught["held-out-date"] = any("outside the search years" in x for x in SCOL.route_problems(rt, late, trail))
    if not all(caught.values()):
        problems.append(f"a planted stop column is admitted: {caught}")
    # a baseline's column through the real rule (`arm_stops`): the toy's own stops are off every baseline's rule
    t = pd.DataFrame({"date": ["2021-01-04", "2021-01-05"], "stop_ticks": [100.0, 100.0], "S": [100, 100]})
    p15 = SCOL.baseline_problems("p15", t)
    p16 = SCOL.baseline_problems("p16", t)
    if p15 or not p16:
        problems.append(f"the baselines' rules read wrongly: p15 {p15}, p16 {p16}")
    # the heavy check's declared edge designs (`identity/stop_column_check.py`, imported, never run here)
    import importlib.util

    spec = importlib.util.spec_from_file_location("stop_column_check_light", ROOT / "identity" / "stop_column_check.py")
    chk = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(chk)
    edges = chk.edge_variants(sp, d)
    for name, end in (("s1_lo", "lo"), ("s1_hi", "hi")):
        e = edges[name]
        s1 = {k: e[k] for k in e if k.endswith(".S1") and e[k] is not None}
        want = {k: float(getattr(sp.dim(k), end)) for k in s1}
        if sp.check(e) is not None or s1 != want or not s1:
            problems.append(f"the edge design {name} is not every on slot's S1 at its {end}: {s1}")
    return {"ok": not problems, "problems": problems, "rows": int(len(tab.trades)), "caught": caught}


# ------------------------------------------------------------------------------------------------ Q-264 round 9 (2)

#: the retained check's sizes (declared here, before any run): two unit counts of each arm, the second the first's
#: double (every `RETAINED_STRIDES[1]`-th start against every `RETAINED_STRIDES[0]`-th), on two seeds; a kept row's
#: bound of growth a unit (KB) and the least growth a unit the old arm (every lane's ledger kept) shows -- the same
#: bounds for the three arms (the red team's m-4: the design's, the real path's and one baseline's)
RETAINED_STRIDES = (64, 32)
RETAINED_SEEDS = (0, 1)
RETAINED_KB_A_UNIT = 2.0
LEDGER_KB_A_UNIT = 20.0
#: the arms measured, in order
RETAINED_ARMS = ("baseline", "design", "real")


#: Q-275 (the isolation defect of E-366's merge), narrowed by Q-276 (r-2): the reading leaves out the allocator residue
#: the note measured and no more -- blocks of the Python allocator's domain (0) whose innermost frame is numpy's
#: `lib/_stride_tricks_impl.py` (`broadcast_arrays`, under the coin keys: numpy's cached dimension blocks, no Python
#: owner, capped by the cache and not by the units; flat in the units within 1.5 KB, measured by numpy line in the
#: Q-275 review). Found by the failure protocol (Q-275's hand-back): after a full collection a few hundred such blocks
#: are still traced and how many varies from process to process, by as much as a kept row's bound over the units
#: between the two sizes. The first form of the filter (Q-275) left out every numpy file, which also hid a per-unit
#: retention made of objects numpy's Python helpers allocate (a reduction's scalar, `np.cumsum`'s array): a scalar
#: kept a unit read at about a quarter of its size. Every other numpy file, every array's data (numpy's own trace
#: domain) and all of this repository's and the engine's allocations are read. The residue's own growth is printed
#: beside the reading (`filtered_out_kb_a_unit`), and `residue_control` plants a per-unit retention of numpy-made
#: scalars and shows it read.
RESIDUE = (tracemalloc.Filter(False, "*/numpy/lib/_stride_tricks_impl.py", domain=0),)
#: the first form's filter (the mutant of `residue_control`: it must read the plant below the bound)
RESIDUE_WIDE = (tracemalloc.Filter(False, "*/numpy/*", domain=0),)


def _traced(residue=RESIDUE) -> int:
    """The bytes traced now, less the allocator residue (`residue`, `RESIDUE` by default)."""
    snap = tracemalloc.take_snapshot().filter_traces(residue) if residue else tracemalloc.take_snapshot()
    return int(sum(t.size for t in snap.traces))


def _held(fn, strip=None) -> tuple:
    """(the traced bytes an arm holds by reference when its first matrices are built, its value, the rows it keeps to
    that moment, the bytes `strip` releases from its value, the bytes `RESIDUE` left out at that moment). `strip(value)` drops what the arm returns by design
    beside its matrices (the design's positions and major-news report, m-4): measured once the arm returns, as the
    traced bytes before and after, both after the collector. Every reading is `_traced`'s: numpy's allocator residue
    left out (`RESIDUE`, Q-275)."""
    import gc

    real, at = RD.matrices, {}

    def seeing(per, keys):
        if "held" not in at:
            gc.collect()                                  # what is held by reference, not cycles awaiting the collector
            at["held"] = _traced() - at["base"]
            at["dropped"] = (_traced(()) - _traced()) - at["base_dropped"]
            at["per"] = [list(lanes) for lanes in per]
        return real(per, keys)

    RD.matrices = seeing
    tracemalloc.start(1)
    try:
        at["base"] = _traced()
        at["base_dropped"] = _traced(()) - at["base"]
        v = fn()
        at["stripped"] = 0
        if strip is not None:
            gc.collect()
            before = _traced()
            v = strip(v)
            gc.collect()
            at["stripped"] = before - _traced()
    finally:
        tracemalloc.stop()
        RD.matrices = real
    return float(at["held"]), v, at["per"], float(at["stripped"]), float(at["dropped"])


def _same(a, b) -> bool:
    """Every arm's matrices equal byte for byte (dtype, shape, bytes), at every level of the mapping."""
    if isinstance(a, dict) or isinstance(b, dict):
        return isinstance(a, dict) and isinstance(b, dict) and set(a) == set(b) and all(_same(a[k], b[k]) for k in a)
    a2, b2 = np.asarray(a), np.asarray(b)
    return a2.dtype == b2.dtype and a2.shape == b2.shape and a2.tobytes() == b2.tobytes()


def _leaves(x) -> list:
    """Every array of an arm's mapping, at every level."""
    if isinstance(x, dict):
        return [a for k in sorted(x) for a in _leaves(x[k])]
    return [np.asarray(x)]


def retained() -> dict:
    """Q-264 round 9 (2): an arm keeps of each start's lanes only the keys its matrices read -- every row handed to
    `matrices` holds exactly `required_keys()`, no ledger -- so the memory it holds grows by a kept row a unit, flat
    in the units' trades: each arm (the red team's m-4: one baseline's, the design's -- less its positions and
    major-news report, kept by design and measured apart -- and the real path's) at twice the units holds at most
    `RETAINED_KB_A_UNIT` more a unit, where the old arm (`kept` the identity: every lane's ledger and intervals kept
    to the arm's end, the pilot's `f13-pilot-r8`) holds at least `LEDGER_KB_A_UNIT` more a unit (the positive
    control); and every arm's values -- the design's, the real path's and the four baselines' -- are byte-identical
    with and without the release, every compared array non-empty and counted (m-5)."""
    w = world()
    sp = _W["sp"]
    rn = runner(w)
    sched = SP.make_schedule()(designs(sp)["PASS_A"])
    problems: list[str] = []
    keys = set(RD.required_keys())
    job = w.baselines["p14"]
    prep = RD.prepared(rn, sched)
    calls = {
        "baseline": (lambda starts, pr: RD.baseline_arm(job, starts, RETAINED_SEEDS, world=w), None),
        "design": (lambda starts, pr: RD.design_arm(prep, starts, RETAINED_SEEDS, world=w, protocol=pr),
                   lambda v: (v[0], len(v[1]), None)),       # the positions and the news report released, measured
        "real": (lambda starts, pr: RD.real_arms(prep, starts, RETAINED_SEEDS, world=w), None),
    }
    growth, structure, by_design, dropped = {}, {}, {}, {}
    for arm in RETAINED_ARMS:
        call, strip = calls[arm]
        growth[arm] = {}
        for which in ("new", "old"):
            if which == "old":
                RD.kept = lambda lanes, keys: list(lanes)                 # the mutant: every lane's row kept whole
            try:
                pr0 = protocol(w, RETAINED_SEEDS, RETAINED_STRIDES[0])
                call(RD.starts_of(w.dates, pr0)[:1], pr0)                 # every one-time cache filled, untraced
                held = []
                for stride in RETAINED_STRIDES:
                    pr = protocol(w, RETAINED_SEEDS, stride)
                    starts = RD.starts_of(w.dates, pr)
                    h, _, per, out, dr = _held(lambda: call(starts, pr), strip)
                    held.append((h - out, len(starts) * len(RETAINED_SEEDS)))
                    dropped[f"{arm}:{which}:{stride}"] = dr / 1024.0
                    by_design[f"{arm}:{which}:{stride}"] = out / 1024.0
                    structure[f"{arm}:{which}:{stride}"] = bool(per) and all(
                        set(u) == keys and all(isinstance(v, (int, float, str, np.number)) for v in u.values())
                        for lanes in per for u in lanes)
                (h1, n1), (h2, n2) = held
                growth[arm][which] = (h2 - h1) / 1024.0 / (n2 - n1)
            finally:
                RD.kept = KEPT
        new_ok = all(structure[f"{arm}:new:{s}"] for s in RETAINED_STRIDES)
        if not (growth[arm]["new"] <= RETAINED_KB_A_UNIT and new_ok):
            problems.append(f"the {arm} arm keeps more than its keys a unit: {growth[arm]['new']:.2f} KB a unit, "
                            f"rows of the keys only {structure}")
        if not (growth[arm]["old"] >= LEDGER_KB_A_UNIT
                and not any(structure[f"{arm}:old:{s}"] for s in RETAINED_STRIDES)):
            problems.append(f"the positive control (every ledger kept) is not caught on the {arm} arm: "
                            f"{growth[arm]['old']:.2f} KB a unit")
    if not all(by_design[f"design:{wh}:{s}"] > 0 for wh in ("new", "old") for s in RETAINED_STRIDES):
        problems.append(f"the design's positions and news report were not measured apart: {by_design}")
    # the values: every arm byte-identical with and without the release (one protocol, a fresh runner each)
    pr = protocol(w, RETAINED_SEEDS, RETAINED_STRIDES[0])
    got = {}
    for which in ("new", "old"):
        if which == "old":
            RD.kept = lambda lanes, keys: list(lanes)
        try:
            r = runner(w)
            out = r.design_run(sched, pr)
            got[which] = {"design": out.arms[SV.DESIGN_ARM], "real": dict(r.real_path(sched, pr, out.trades_hash)),
                          "baselines": dict(r.baseline_arms(pr)[1]), "positions": len(out.positions)}
        finally:
            RD.kept = KEPT
    same = {k: _same(got["new"][k], got["old"][k]) for k in ("design", "real", "baselines")}
    if not all(same.values()) or got["new"]["positions"] != got["old"]["positions"]:
        problems.append(f"the values differ with the release: {same}")
    # m-5: nothing compared is empty -- each arm's mapping holds every key it reads, each array at least one cell
    units = len(RD.starts_of(w.dates, pr)) * len(RETAINED_SEEDS)
    counted = {}
    for k in ("design", "real", "baselines"):
        leaves = _leaves(got["new"][k])
        counted[k] = {"arrays": len(leaves), "cells": int(sum(a.size for a in leaves)),
                      "empty": sum(1 for a in leaves if a.size == 0)}
    names = {"design": [got["new"]["design"]], "real": list(got["new"]["real"].values()),
             "baselines": list(got["new"]["baselines"].values())}
    short = {k: [sorted(keys - set(m)) for m in ms if not keys <= set(m)] for k, ms in names.items()}
    if (units < 1 or any(c["arrays"] < 1 or c["empty"] for c in counted.values()) or any(short.values())
            or len(got["new"]["real"]) != 2 or len(got["new"]["baselines"]) != len(w.baselines)):
        problems.append(f"an identity compared nothing: units {units}, counted {counted}, keys missing {short}")
    return {"ok": not problems, "problems": problems, "growth_kb_a_unit": growth, "same": same,
            "structure": structure, "kept_by_design_kb": by_design, "filtered_out_kb": dropped, "counted": counted, "units": units}


RESIDUE_CONTROL_UNITS = (400, 800)         # the planted retention's two unit counts (declared here, before any run)
RESIDUE_CONTROL_SCALARS = 100              # numpy-made scalars the plant keeps a unit


def _planted_growth(residue) -> float:
    """KB a unit the plant (a list of `np.mean` scalars kept a unit, outside any row `per` checks) adds between the two
    unit counts, read with `residue` as the filter."""
    import gc

    a = np.arange(8, dtype=float)
    held = []
    for n in RESIDUE_CONTROL_UNITS:
        gc.collect()
        tracemalloc.start(1)
        try:
            base = _traced(residue)
            keep = [[np.mean(a) for _ in range(RESIDUE_CONTROL_SCALARS)] for _ in range(n)]
            gc.collect()
            held.append((_traced(residue) - base, n))
            del keep
        finally:
            tracemalloc.stop()
    (h1, n1), (h2, n2) = held
    return (h2 - h1) / 1024.0 / (n2 - n1)


def residue_control() -> dict:
    """Q-276 (r-2): the residue filter's own positive control. A per-unit retention of numpy-made scalars
    (`RESIDUE_CONTROL_SCALARS` `np.mean` results a unit) is read above `RETAINED_KB_A_UNIT` under `RESIDUE`, and the
    first form's filter (`RESIDUE_WIDE`, the mutant) reads it below: the control can fail, and the narrowing is what
    makes it read."""
    problems = []
    got = {"narrow": _planted_growth(RESIDUE), "wide": _planted_growth(RESIDUE_WIDE), "none": _planted_growth(())}
    if not got["narrow"] > RETAINED_KB_A_UNIT:
        problems.append(f"the planted per-unit retention of numpy-made scalars is not read: {got}")
    if not got["wide"] < RETAINED_KB_A_UNIT:
        problems.append(f"the wide filter (the mutant) reads the plant: the control cannot fail ({got})")
    if not got["none"] > RETAINED_KB_A_UNIT:
        problems.append(f"the plant is too small to cross the bound unfiltered: {got}")
    return {"ok": not problems, "problems": problems, "growth_kb_a_unit": got}


KEPT = RD.kept

SECTIONS = {"stops": stops, "reading": reading, "e2e": e2e, "stop-columns": stop_columns, "retained": retained, "residue-control": residue_control}


def main(argv: list[str]) -> int:
    if len(argv) != 1 or argv[0] not in SECTIONS:
        raise SystemExit(f"usage: survey_reading_child.py {' | '.join(SECTIONS)}")
    out = SECTIONS[argv[0]]()
    print(json.dumps(out, sort_keys=True, default=str))
    return 0 if out["ok"] else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
