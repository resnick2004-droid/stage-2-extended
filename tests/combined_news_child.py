"""The child process of `tests/test_combined_news.py` (Q-297b part 3): the news rule, M3 and the flatten stress on the
reading call's toy world (`tests/survey_reading_child.py`'s: synthetic bars, the toy baselines, the tests' coin role
and part), the vendored tree on its path, never the bar store. Prints one JSON line last.

    python tests/combined_news_child.py m3       # a planted major-release calendar: caught without M3, none with it
    python tests/combined_news_child.py stress   # the hold rule and the flatten stress on the toy route; item 8's hook

**The planted violation** (the head's item 7): the toy design and a toy baseline at the space's largest evaluation
risk (so most trades are sized at the account state's full maximum), read once with M3 off on the floor's real
calendar to find their full-size positions; the planted calendar puts a release minute inside each of the first
`PLANT` of them (a `survey_parts.NewsCalendar` covering the toy year on the floor's own sources). Without M3 the
refusing count is positive on both arms and `survey.news_check` / `news_check_baselines` refuse as conduct tier 1; with
the job's `m3` key on that calendar every such trade stands aside and both counts are zero.
"""
from __future__ import annotations

import dataclasses
import json
import sys
from datetime import date
from pathlib import Path
from types import SimpleNamespace as NS

ROOT = Path(__file__).resolve().parent.parent
for p in (str(ROOT), str(ROOT / "tests")):
    if p not in sys.path:
        sys.path.insert(0, p)

import survey_reading_child as C  # noqa: E402  (the toy world; the vendored tree on the path)

from extended import combined_news as CN  # noqa: E402
from extended import survey as SV  # noqa: E402
from extended import survey_parts as SP  # noqa: E402
from extended import survey_reading as RD  # noqa: E402
from extended import survey_runner as RN  # noqa: E402
from extended import triggers as T  # noqa: E402
from extended import walker as W  # noqa: E402

PLANT = 40
BIG_S3 = 2000.0


def _full_intervals(reps_rows) -> list[tuple[int, int]]:
    return [(int(r["entry_ts"]), int(r["exit_ts"])) for r in reps_rows if r["contracts_me"] >= r["max_me"]
            and int(r["exit_ts"]) - int(r["entry_ts"]) >= 120]


def _design_rows(prep, pr, w) -> list[dict]:
    seed, part = w.coin()
    rows = []
    for st in RD.starts_of(prep.dates, pr):
        run = RN.run_unit(prep, st.index, list(pr.seeds), st.horizon, seed=seed, part=part, history=0,
                          calendar=RD.calendar_set(prep.dates))
        for u in RD.unit_rows(run.records, st, pr.seeds, name="design", arm=RN.POINT, blocks=prep.blocks,
                              facts=prep.facts, latency=0.0, lag=0):
            rows += RD.news_log(u, st, prep.dates, prep.args["draws"]["sizing"])
    return rows


def _stood_aside(prep, pr, w) -> int:
    seed, part = w.coin()
    n = 0
    for st in RD.starts_of(prep.dates, pr):
        run = RN.run_unit(prep, st.index, list(pr.seeds), st.horizon, seed=seed, part=part, history=0,
                          calendar=RD.calendar_set(prep.dates))
        for path in run.records.paths:
            n += int(CN.m3_count(path) or 0)
    return n


def _calendar(intervals, dates) -> SP.NewsCalendar:
    mins = sorted({a + 60 for a, _ in intervals[:PLANT]})
    span = ((date.fromisoformat(dates[0]), date.fromisoformat(dates[-1])),)
    return SP.NewsCalendar(tuple(mins), {s: span for s in SP.news_sources()})


def m3() -> dict:
    w0 = C.world()
    sp = C._W["sp"]
    rn = C.runner(w0)
    sched = SP.make_schedule()
    d = C.toy(sp, S3=BIG_S3)
    pr = C.protocol(w0, C.DECIDING_SEEDS, C.DECIDING_STRIDE, offset=1)
    problems: list[str] = []
    prep = RD.prepared(rn, sched(d))
    full = _full_intervals(_design_rows(prep, pr, w0))
    if len(full) < 2:
        return {"ok": False, "problems": [f"the toy design books {len(full)} full-size positions"]}
    cal = _calendar(full, prep.dates)
    spec = CN.M3Spec.of(cal)
    w = C.world(news=cal)
    starts, seeds = RD.starts_of(prep.dates, pr), tuple(pr.seeds)
    ctx = NS(spec=NS(parts={"runner": {"id": "survey_world:make_runner"}}))
    # the design's arm: M3 removed, then on
    _, _, off = RD.design_arm(prep, starts, seeds, world=w, protocol=pr)
    caught_d = False
    try:
        SV.news_check(ctx, NS(news=off))
    except SV._Refused as e:
        caught_d = e.cls == "tier1"
    on_prep = dataclasses.replace(prep, args=CN.with_keys(prep.args, m3=spec))
    _, _, on = RD.design_arm(on_prep, starts, seeds, world=w, protocol=pr)
    SV.news_check(ctx, NS(news=on))
    if int(on.get(CN.M3_COUNT, -1)) <= 0 or CN.M3_COUNT in off:
        problems.append(f"the design's report of M3's stand-asides: on {on.get(CN.M3_COUNT)}, off {off.get(CN.M3_COUNT)}")
    design = {"off": int(off["violations"]), "on": int(on["violations"]), "caught": caught_d,
              "stood_aside": _stood_aside(on_prep, pr, w), "checked_off": int(off["checked"]),
              "checked_on": int(on["checked"])}
    # a baseline's arm: a toy baseline at the same risk, M3 removed, then on (the job's named key)
    bp = RN.prepare(rn.job(sched(d), w.base), w.hist, cal=w.cal, day_kinds=w.day_kinds, news_windows=w.news_windows,
                    fee_for_stop=w.fee_for_stop, tick_value=w.tick_value, market_entry_ticks=w.market_entry_ticks)
    reg = RD.BaselineJob("p16", bp.dates, bp.blocks, bp.args, bp.facts)
    sv = RD.BaselineJob("p16", bp.dates, bp.blocks, CN.with_keys(bp.args, m3=spec), bp.facts)
    rep_off: dict = {}
    RD.baseline_arm(reg, starts, seeds, world=w, news_out=rep_off)
    caught_b = False
    try:
        SV.news_check_baselines(ctx, {"p16": rep_off}, names=("p16",))
    except SV._Refused as e:
        caught_b = e.cls == "tier1"
    rep_on: dict = {}
    RD.baseline_arm(sv, starts, seeds, world=w, news_out=rep_on)
    SV.news_check_baselines(ctx, {"p16": rep_on}, names=("p16",))
    missing = False
    try:
        SV.news_check_baselines(NS(spec=NS(parts={"runner": {"id": SV.TOPSTEP_RUNNER}})), {"p16": rep_on},
                                names=("p16", "p14"))
    except SV.SurveyRefused:
        missing = True
    seed, part = w.coin()
    n_b = 0
    for st in starts:
        from extended import survey_replay as SRP

        rec = SRP.simulate(sv.blocks, sv.args, sv.facts, st.index, list(seeds), st.horizon, levers=SRP.levers_of({}),
                           dates=list(sv.dates), min_rpc=RN.arm_min_rpc("p16", w.tick_value), seed=seed, part=part,
                           history=0, block_sessions=len(sv.dates), calendar=RD.calendar_set(sv.dates),
                           keep_paths=True, log=True)
        for path in rec.paths:
            n_b += int(CN.m3_count(path) or 0)
    diff = CN.check_job_diff(reg.args, sv.args, admitted=((CN.M3_KEY,),))
    if int(rep_on.get(CN.M3_COUNT, -1)) != n_b or CN.M3_COUNT in rep_off:
        problems.append(f"the baseline's report of M3's stand-asides: {rep_on.get(CN.M3_COUNT)} against {n_b}")
    baseline = {"off": int(rep_off["violations"]), "on": int(rep_on["violations"]), "caught": caught_b,
                "stood_aside": n_b, "missing_refused": missing, "job_diff": [list(k) for k in diff]}
    if not (caught_d and caught_b and missing):
        problems.append(f"a refusal was not raised: design {caught_d}, baseline {caught_b}, missing {missing}")
    if design["off"] == 0 or baseline["off"] == 0 or design["on"] or baseline["on"]:
        problems.append(f"the counts: design {design}, baseline {baseline}")
    if not design["stood_aside"] or not baseline["stood_aside"]:
        problems.append("M3 stood nothing aside")
    return {"ok": not problems, "problems": problems, "design": design, "baseline": baseline, "plant": len(cal.minutes)}


def _route_counts(rt, ctx_of) -> dict:
    t, ax = rt.trades, rt.aux
    flattened = int((ax["time_limit"].astype(int) < int(T.JOURNEY.walk_end)).sum()) if len(ax) else 0
    inside = 0
    for p in range(len(t)):
        ctx = ctx_of(str(t["date"].iloc[p]))
        inside += any(x.contains(int(t["entry_t"].iloc[p]) - 1) for x in ctx.all_windows())
    return {"trades": int(len(t)), "flattened": flattened, "inside": inside}


def stress() -> dict:
    from extended import survey_route as SR

    w = C.world()
    sp = C._W["sp"]
    rn = C.runner(w)
    sched = SP.make_schedule()
    d = C.toy(sp)
    problems: list[str] = []
    out: dict = {}
    job = rn.job(sched(d), w.base)
    for mode in (CN.HOLD, CN.FLATTEN):
        rule = CN.NewsRule.load(mode)
        wins = rule.for_days(w.dates)
        rt = SR.build(job.route, w.hist, cal=w.cal, day_kinds=w.day_kinds, news_windows=wins,
                      fee_for_stop=w.fee_for_stop, tick_value=w.tick_value, market_entry_ticks=w.market_entry_ticks)
        ctxs = {dd: rule.apply(T.DayContext(i, dd)) for i, dd in enumerate(w.dates)}
        out[mode] = _route_counts(rt, lambda dd: ctxs[dd])
        out[mode]["refused"] = {k: sum(c["refused"].get(k, 0) for c in rt.counts.values())
                                for k in ("news", "closed", "fomc", "bls")}
    pr = C.protocol(w, C.DECIDING_SEEDS, C.DECIDING_STRIDE, offset=1)
    st = CN.flatten_stress(rn, sched(d), pr, CN.NewsRule.load(CN.FLATTEN))
    out.update(arm=st["arm"], deciding=st["deciding"], keys=sorted(st["values"])[:3], news=st["news"])
    if out[CN.HOLD]["trades"] == 0:
        problems.append("the toy route books no trade under the hold rule")
    import combined_resolution_map as CRM  # noqa: E402  (scripts/ on the path below)
    import f13_resolution_map as M  # noqa: E402

    blob = M.__file__
    names0 = (M.NAME, M.STOPS_NAME)
    try:
        CRM.install(M, rule=CN.NewsRule.load(CN.FLATTEN))
        problems.append("the map wrapper took the flatten stress's rule")
    except CN.NewsRuleRefused:
        pass
    rule = CRM.install(M)
    env = {"world": w, "runner": rn}
    M.load(env)
    mw = env["world"]
    out["map"] = type(mw.news_windows).__name__
    out["map_names"] = [M.NAME, M.STOPS_NAME]
    if mw.news_windows.news_rule is not rule or rn.world is not mw:
        problems.append("the map's world is not under the rule")
    M.load(env)
    if env["world"] is not mw:
        problems.append("the map's world moved on a second load")
    if (M.NAME, M.STOPS_NAME) == names0 or set(names0) & {M.NAME, M.STOPS_NAME}:
        problems.append("the map wrapper writes under F-13's names")
    rt = SR.build(job.route, mw.hist, cal=mw.cal, day_kinds=mw.day_kinds, news_windows=mw.news_windows,
                  fee_for_stop=mw.fee_for_stop, tick_value=mw.tick_value, market_entry_ticks=mw.market_entry_ticks)
    out["map_trades"] = _route_counts(rt, lambda dd: ctxs[dd])["trades"]
    if out["map_trades"] != out[CN.HOLD]["trades"]:
        problems.append("the map's route under the rule differs from the hold rule's route")
    out["map_file"] = Path(blob).name
    return {"ok": not problems, "problems": problems, **out}


SECTIONS = {"m3": m3, "stress": stress}


def main(argv: list[str]) -> int:
    sys.path.insert(0, str(ROOT / "scripts"))
    if len(argv) != 1 or argv[0] not in SECTIONS:
        raise SystemExit(f"usage: combined_news_child.py {' | '.join(SECTIONS)}")
    out = SECTIONS[argv[0]]()
    print(json.dumps(out, sort_keys=True, default=str))
    return 0 if out["ok"] else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
