"""Q-238 (E-326 (3), E-330): F-13's stage-1 screen's **fast evaluator** -- a design's units on Q-237's vectorised Topstep
path widened to F-13's options (`extended/topstep_fast.py` with `levers` and `min_rpc`), run only through the standing
sampled TB audit (`extended/topstep_audit.Audit` under the declared spec the declaration names), whose TB side is F-13's
replay itself (`survey_replay.simulate`). Kept apart from `extended/survey_runner.py` so the runner's import closure (F-13's
deciding files) holds no part of the fast path until a declaration adopts it.

    from extended import survey_fast as SF
    out = SF.run_units(prep, [(start, seed_indices, horizon), ...], evaluator=runner.evaluator,
                       audit_spec=runner.audit_spec, seed=..., part=..., history=..., calendar=...)

`evaluator="replay"` (the default, `survey_runner.DEFAULT_EVALUATOR`) is `survey_runner.run_unit` on each unit. With
`"fast"`, every lane's taken trades are checked at their own w (`survey_route.check_taken_rr`) inside, and the result
(`FastUnits`) carries counts and the audit's summary only: **no journey input** leaves the sealed audit (E-328 (4)(b);
the red team's m-5) -- `lanes` and `records` refuse until a records adapter has passed its own identity.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Mapping, Sequence

from extended import survey_replay as SRP
from extended import survey_route as SR
from extended.survey_runner import (ARMS, DEFAULT_EVALUATOR, EVALUATORS, POINT, Prepared, RunnerRefused, check_sizing,
                                    micro_tick_value, refuse_flip, run_unit)

TASK = "Q-238"


@dataclass(frozen=True)
class FastUnits:
    """The fast evaluator's output for a design's units (Q-238): the units (start, seed indices, horizon), the arm, the
    closed audit's summary, the lanes and trades run, the taken trades checked at their own w, and the fast path's
    branch counts summed (counts only). **No journey input** (E-328 (4)(b); the red team's m-5): neither the lanes'
    cash series nor any account's record leaves the sealed audit -- `lanes` and `records` refuse until a records
    adapter has passed its own identity."""

    units: tuple
    arm: str
    audit: Mapping[str, Any]
    n_lanes: int
    n_trades: int
    taken_checked: int
    branches: Mapping[str, int]

    @property
    def records(self) -> Any:
        raise RunnerRefused("REFUSED (E-328 (4)(b)): no journey reading comes from the fast path until a records adapter "
                            "has passed its own identity against three_way_baseline.simulate's records")

    @property
    def lanes(self) -> Any:
        raise RunnerRefused("REFUSED (E-328 (4)(b), m-5): the fast lanes' cash series and account records stay inside "
                            "the sealed audit until a records adapter has passed its own identity")


def run_units(prep: Prepared, units: Sequence[tuple[int, Sequence[int], int]], *, arm: str = POINT, seed: int,
              part: int, history: int, calendar: Any = None, evaluator: str = DEFAULT_EVALUATOR,
              audit_spec: str | None = None, kernel: str = "numba", **kw: Any) -> Any:
    """A design's units -- (start, seed indices, horizon) each -- on the declared evaluator (the module docstring):
    `replay`, a tuple of `run_unit`'s `UnitRun`; `fast`, one `FastUnits`, through `topstep_audit.Audit(audit_spec)`."""
    if evaluator not in EVALUATORS:
        raise RunnerRefused(f"REFUSED: the evaluator is one of {EVALUATORS}, got {evaluator!r}")
    units = tuple((int(s), tuple(int(c) for c in seeds), int(h)) for s, seeds, h in units)
    if evaluator == "replay":
        if audit_spec is not None:
            raise RunnerRefused("REFUSED: an audit spec is the fast evaluator's (the replay is the reference itself)")
        return tuple(run_unit(prep, s, seeds, h, arm=arm, seed=seed, part=part, history=history, calendar=calendar,
                              **kw) for s, seeds, h in units)
    if arm not in ARMS:
        raise RunnerRefused(f"REFUSED: the arm is one of {sorted(ARMS)}, got {arm!r}")
    if kw:
        raise RunnerRefused(f"REFUSED: the fast evaluator takes no other keyword ({sorted(kw)}): the race's outcome, "
                            "the declared threshold and the lever options are the design's")
    if not isinstance(audit_spec, str):
        raise RunnerRefused("REFUSED (E-319 (2)(b)): the fast evaluator runs only through the standing TB audit under "
                            "a declared audit spec the declaration names")
    check_sizing(prep.args["draws"]["sizing"], micro_tick_value(), prep.args)
    if prep.args.get("state_sizing") is not None or prep.args["draws"].get("routing_rule") is not None:
        raise RunnerRefused("REFUSED (Q-203b): the fast evaluator runs A15 and A17 at their bases only (no routing "
                            "rule, no state rule): the widened path has no identity for them")
    if str(getattr(prep.args["path"].get("risk_policy"), "id", "")).endswith(":s4"):
        raise RunnerRefused("REFUSED (Q-297b item 3): the fast evaluator reads one funded dollar figure; a design with "
                            "the funded dollars by phase (and the registered table's paid leaves) has no identity there")
    if getattr(prep.table, "phase_w", None) is not None:
        raise RunnerRefused("REFUSED (Q-203c): the fast evaluator reads one w a design: a per-phase w has no identity "
                            "on the widened path")
    if getattr(prep.table, "table_rs", None) is not None:
        raise RunnerRefused("REFUSED (Q-306d): the fast evaluator reads one w a design: a solved state table has no "
                            "identity on the widened path")
    if prep.args.get("dll_election") is not None:
        raise RunnerRefused("REFUSED (Q-282): the fast evaluator runs no daily loss limit: the DLL election has no "
                            "identity on the widened path")
    if prep.args.get(SRP.CONV_KEY) is not None:
        raise RunnerRefused("REFUSED (Q-304): the fast evaluator runs the registered account conventions only: the "
                            "combined family's (the margin, placeable levels, the crumb's end, the funded room cap) "
                            "have no identity on the widened path")
    refuse_flip(prep.args["path"]["risk_policy"])
    if prep.policy_report is None:                   # `prepare` checked this very policy against the table (m2-7)
        raise RunnerRefused("REFUSED: the design was not prepared (its policy never checked against the table)")
    own = SR.own_rr(prep.table, prep.dates)
    from extended import topstep_audit as TA

    with TA.Audit(audit_spec) as au:
        for s, seeds, h in units:
            au.run(prep.blocks, prep.args, prep.facts, s, list(seeds), h, seed=int(seed), part=int(part),
                   history=int(history), arm=ARMS[arm], block_sessions=len(prep.dates), dates=list(prep.dates),
                   calendar=calendar, kernel=kernel, levers=prep.job.levers, min_rpc=prep.job.min_rpc)
    outs = au.results
    checked = sum(SR.check_taken_rr([{"i": t[0], "j": t[1], "R": t[8]} for t in ln["trades"]], own)
                  for r in outs for ln in r.lanes)
    branches: dict[str, int] = {}
    for r in outs:
        for k, v in r.branches.items():
            branches[k] = branches.get(k, 0) + int(v)
    return FastUnits(units, arm, dict(au.result), sum(len(r.lanes) for r in outs),
                     sum(len(ln["trades"]) for r in outs for ln in r.lanes), int(checked), dict(sorted(branches.items())))


__all__ = ["TASK", "FastUnits", "run_units"]
