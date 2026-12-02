"""Q-238 (E-326 (3), E-330): the synthetic fixtures of F-13's design options on the vectorised Topstep path
(`extended/topstep_fast.py` with `levers` and `min_rpc`), each compared lane for lane at tolerance zero with F-13's
replay (`extended/survey_replay.simulate`: TB with RD-03's lever path and the declared out-of-room threshold). No bar,
no result: every job is `tests/topstep_fast_fixture.py`'s (its trades drawn from the tests' issued seed and Q-237's
fixed variant words), its options moved to F-13's shape and its lever options set as F-13's runner sets them
(`survey_replay.levers_of`, the record's fee and window).

Imported only by processes that have put the vendored engine on the path (`extended.use_vendored_stage2()`).

**F-13's shape** (`extended/survey_runner.py`'s `job_args` and `BaseJob`): the Combine room-capped and both legs'
stand-aside, `able` routing with the strict rule at 5 minutes holding each position to its exit at its account's R,
the need-aware exits, the joint cap lifted, D-501's budget at RD-05's month, three Combines and five seats -- and the
causal out-of-room threshold (`CAUSAL`, below the fixture's least stop, so it differs from D-318's log minimum).

**The session dates** (`DATES`): the fixture's 300 sessions as the first 300 weekdays from 2020-01-02 (inside the
search years; no holiday), the run's calendar exactly those dates -- a reactivation's window is read on them in
calendar days, as the replay reads it.
"""
from __future__ import annotations

from datetime import date, timedelta
from typing import Any

import topstep_fast_fixture as FX

#: the causal threshold the fixtures declare (a micro's risk: the fixture's least stop, 40 ticks at 0.5, is 20.0)
CAUSAL = 12.5
VENDORED = "vendored"


def _weekdays(n: int, first: date = date(2020, 1, 2)) -> tuple[str, ...]:
    out, d = [], first
    while len(out) < n:
        if d.weekday() < 5:
            out.append(d.isoformat())
        d += timedelta(days=1)
    return tuple(out)


DATES = _weekdays(FX.N_DAYS)
CALENDAR = frozenset(date.fromisoformat(d) for d in DATES)

#: F-13's shape on the fixture's job (`topstep_fast_fixture.job`'s keywords)
F13_SHAPE: dict[str, Any] = dict(
    params=dict(need_aware_exits=True, consistency_cap_exits=False),
    sizing=dict(room_cap=("combine",), stand_aside=(("combine", 0.0, 22.5), ("funded", 0.0, 22.5))),
    draws=dict(route_able=True, one_at_a_time=5.0, hold_to_own_exit=True),
    path=dict(max_total_accounts=None, purchase_budget=(20, 21), max_concurrent_combines=3, max_concurrent_accounts=5))


def _shape(**over) -> dict:
    """F-13's shape with `over` merged one level down (`path`, `draws`, `params`, `sizing`, `rules`, `proto`)."""
    out = {k: dict(v) for k, v in F13_SHAPE.items()}
    for k, v in over.items():
        if isinstance(v, dict) and k in out:
            out[k].update(v)
        else:
            out[k] = v
    return out


_FUNDED_LOSSES = dict(rules=dict(xfa_mll_start=-700.0))

#: name -> the job's keywords, the design's lever cells (`survey_replay.levers_of`), the threshold (`CAUSAL`, a number,
#: or `VENDORED`), the window and lanes, the arm, and the branches that must fire on the reference's side (F-13's
#: replay: its records, its race log and its lever counters)
LEVER_FIXTURES: dict[str, dict[str, Any]] = {
    "f13_off": dict(job=_shape(rules=dict(mll=1000.0)), cells={}, min_rpc=CAUSAL,
                    fire=("combine out of room", "combine passed")),
    "f13_vendored_d318": dict(job=_shape(rules=dict(mll=1000.0)), cells={}, min_rpc=VENDORED,
                              fire=("combine out of room",)),
    "f13_consistency_cap": dict(job=_shape(params=dict(consistency_cap_exits=True)), cells={}, min_rpc=CAUSAL,
                                fire=("combine passed",)),
    "house_stop": dict(job=_shape(path=dict(initial_bankroll=3000.0)), cells={"A10": "house_stop"}, min_rpc=CAUSAL,
                       horizon=252, fire=("house_triggered", "house_purchase_days_withheld",
                                          "house_rebills_withheld")),
    "house_zero": dict(job=_shape(path=dict(initial_bankroll=3000.0, activation=400.0, max_concurrent_accounts=1,
                                            stop_buying_when_queued=False)),
                       cells={"A10": "house_zero"}, min_rpc=CAUSAL, horizon=252, lanes=24,
                       fire=("house_triggered", "house_purchase_days_withheld", "house_activations_withheld")),
    "react_one": dict(job=_shape(**_FUNDED_LOSSES), cells={"A12": 1}, min_rpc=CAUSAL, horizon=252,
                      fire=("reactivations", "eligible_losses", "reactivations_refused_limit")),
    "react_two": dict(job=_shape(**_FUNDED_LOSSES), cells={"A12": 2}, min_rpc=CAUSAL, horizon=252,
                      fire=("reactivations", "reactivations_second")),
    "react_cash": dict(job=_shape(rules=dict(xfa_mll_start=-700.0), proto=dict(funded_risk=900.0),
                                  path=dict(initial_bankroll=700.0)),
                       cells={"A12": 1}, min_rpc=CAUSAL, horizon=299, lanes=48,
                       fire=("reactivations", "reactivations_refused_cash", "reactivations_lapsed")),
    "react_seat": dict(job=_shape(rules=dict(xfa_mll_start=-700.0),
                                  path=dict(max_concurrent_accounts=1, stop_buying_when_queued=False),
                                  params=dict(seat_frees="same_evening")),
                       cells={"A12": 1}, min_rpc=CAUSAL, horizon=252,
                       fire=("reactivations", "eligible_losses")),
    # Q-238 fix round (the red team's m-1): a waiting reactivation refused for want of a seat -- one seat freed the same
    # evening, a pass filling it while the cash cannot pay the reactivation, then a later evening with no seat
    "react_no_seat": dict(job=_shape(rules=dict(xfa_mll_start=-700.0),
                                     path=dict(max_concurrent_accounts=1, stop_buying_when_queued=False,
                                               initial_bankroll=900.0, activation=20.0),
                                     params=dict(seat_frees="same_evening")),
                          cells={"A12": 1}, min_rpc=CAUSAL, horizon=299, lanes=24,
                          fire=("reactivations", "reactivations_refused_seat", "reactivations_refused_cash")),
    "queue_grows": dict(job=_shape(path=dict(max_concurrent_accounts=1, stop_buying_when_queued=False,
                                             max_concurrent_combines=8, purchase_budget=None),
                                   rules=dict(profit_target=800.0, xfa_mll_start=-3000.0),
                                   proto=dict(funded_risk=200.0)),
                        cells={}, min_rpc=CAUSAL, horizon=252, fire=("lanes with a hold queue past eight",)),
    "react_worse": dict(job=_shape(**_FUNDED_LOSSES), cells={"A12": 1}, min_rpc=CAUSAL, horizon=126, arm="worse",
                        fire=("reactivations",)),
    "house_missed": dict(job=_shape(path=dict(initial_bankroll=3000.0)), cells={"A10": "house_stop"},
                         min_rpc=CAUSAL, horizon=252, arm="missed", fire=("house_triggered",)),
}
LEVER_DEFAULTS: dict[str, Any] = dict(variant="base", start=0, horizon=126, lanes=12, arm=None)


def lever_job(name: str) -> tuple[list, dict, dict, dict]:
    """(blocks, args, facts, spec) of one fixture; spec: start, horizon, lanes, arm, fire, `levers` (the design's
    `Levers`, through `survey_replay.levers_of`), `min_rpc`, `dates`, `calendar`."""
    from extended import survey_replay as SRP

    spec = {**LEVER_DEFAULTS, **LEVER_FIXTURES[name]}
    blocks, args, facts = FX.job(spec["variant"], **spec["job"])
    spec["levers"] = SRP.levers_of(dict(spec["cells"]))
    spec["min_rpc"] = SRP.VENDORED_D318 if spec["min_rpc"] == VENDORED else float(spec["min_rpc"])
    spec["dates"], spec["calendar"] = DATES, CALENDAR
    return blocks, args, facts, spec


__all__ = ["CAUSAL", "VENDORED", "DATES", "CALENDAR", "F13_SHAPE", "LEVER_FIXTURES", "LEVER_DEFAULTS", "lever_job"]
