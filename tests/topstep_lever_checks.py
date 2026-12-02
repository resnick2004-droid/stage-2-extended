"""Q-238 (E-326 (3), E-330): the admission checks of the vectorised Topstep path widened to F-13's design options --
its own process (both paths import the vendored engine); prints one JSON line, read by `tests/test_topstep_levers.py`.
No bar, no result; every job synthetic.

    python tests/topstep_lever_checks.py fixtures [kernel]  # the lever fixtures, their logic and option mutants
    python tests/topstep_lever_checks.py refusals           # the options outside the widened path, each by name
    python tests/topstep_lever_checks.py audit              # the standing audit on F-13's replay, and its mutant
    python tests/topstep_lever_checks.py runner             # F-13's stage-1 evaluator switch on the toy designs
    python tests/topstep_lever_checks.py cents              # the vectorised cents against Python's round

**The reference** is F-13's replay (`extended/survey_replay.simulate`: TB with RD-03's lever path and the declared
out-of-room threshold), with TB's counters (`tests/topstep_admission_checks.py`'s `install`, reading only) and the
lever path's own counters (its `published` counts: `levers_path.LeverState`), each compared with the fast path's own
counter of the same branch (`LEVER_PAIRS`).
"""
from __future__ import annotations

import dataclasses
import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tests"))

if __name__ == "__main__":
    # E-328 m2-1: the pytest exemption needs pytest loaded as well as its variable; this helper runs as a child of a
    # pytest test (its variable inherited), so it loads pytest -- only as that main
    import pytest  # noqa: E402, F401

from extended import use_vendored_stage2  # noqa: E402

use_vendored_stage2()

import numpy as np  # noqa: E402

import topstep_admission_checks as AC  # noqa: E402
import topstep_fast_fixture as FX  # noqa: E402
import topstep_lever_fixture as LX  # noqa: E402
from extended import survey_replay as SRP  # noqa: E402
from extended import three_way_journey as J  # noqa: E402
from extended import topstep_audit as TA  # noqa: E402
from extended import topstep_fast as TF2  # noqa: E402

#: (the lever path's counter, summed over lanes; the fast path's counters summed)
LEVER_PAIRS: tuple = (
    ("reactivations", ("reactivation",)),
    ("reactivations_second", ("reactivation second or later",)),
    ("eligible_losses", ("reactivation: an eligible loss",)),
    ("reactivations_lapsed", ("reactivation lapsed",)),
    ("reactivations_refused_limit", ("reactivation refused: limit (accounts)",)),
    ("reactivations_refused_cash", ("reactivation refused: cash (accounts)",)),
    ("reactivations_refused_seat", ("reactivation refused: seat (accounts)",)),
    ("house_triggered", ("house money triggered",)),
    ("house_rebills_withheld", ("house money withholds a rebill",)),
    ("house_activations_withheld", ("house money withholds an activation",)),
    ("house_purchase_days_withheld", ("house money withholds a purchase day",)),
)


def _arm(spec) -> J.ArmSpec:
    return J.ArmSpec() if spec["arm"] is None else AC.ARMS[spec["arm"]]


def run_ref(blocks, args, facts, spec) -> tuple[list, dict, float]:
    """F-13's replay on the fixture's lanes: their summaries, the branch counts (TB's counters, its records, its log
    and the lever path's counters) and its seconds."""
    AC.install()
    AC.CTR.clear()
    pub: list = []
    t0 = time.perf_counter()
    rec = SRP.simulate(blocks, args, facts, spec["start"], list(range(spec["lanes"])), spec["horizon"],
                       levers=spec["levers"], min_rpc=spec["min_rpc"], seed=FX.SEED, part=FX.PART, history=0,
                       block_sessions=len(blocks), dates=spec["dates"], calendar=spec["calendar"], outcome="race",
                       keep_paths=True, log=True, arm=_arm(spec), published=pub)
    sec = time.perf_counter() - t0
    lanes = [TA.tb_lane(p, lg) for p, lg in zip(rec.paths, rec.logs)]
    counts = dict(AC.CTR)
    for p in rec.paths:
        pp = p.path
        counts["payout arrived"] = counts.get("payout arrived", 0) + (
            0 if pp.days_to_first_payout is None else 1 + len(pp.payout_gaps))
        counts["ruin"] = counts.get("ruin", 0) + int(pp.ruined)
        counts["rebill"] = counts.get("rebill", 0) + sum(int(c.subscriptions_paid) - 1 for c in p.combines)
        if p.purchase_budget:
            counts["purchase refused: the budget alone"] = (counts.get("purchase refused: the budget alone", 0)
                                                            + int(p.purchase_budget["purchase_days_blocked"]))
    for g in pub:
        for k, _ in LEVER_PAIRS:
            counts[k] = counts.get(k, 0) + int((g or {}).get(k, 0) or 0)
    counts.update(AC.derived_branches(lanes))
    counts["lanes with a hold queue past eight"] = sum(int(ln["path"]["peak_queue_length"] > 8) for ln in lanes)
    return lanes, counts, sec


def run_fast(blocks, args, facts, spec, kernel="numpy", logic_mutant=None, **over):
    t0 = time.perf_counter()
    kw = dict(levers=spec["levers"], min_rpc=spec["min_rpc"])
    kw.update(over)
    r = TF2.simulate(blocks, args, facts, spec["start"], range(spec["lanes"]), spec["horizon"], seed=FX.SEED,
                     part=FX.PART, history=0, log=True, arm=_arm(spec), kernel=kernel, logic_mutant=logic_mutant,
                     block_sessions=len(blocks), dates=spec["dates"], calendar=spec["calendar"], **kw)
    return r, time.perf_counter() - t0


def merged(fired: dict) -> dict:
    """The fast path's counters read as Q-237's pairs read them on a lever job: a rebill house money withholds abandons
    its Combine (the reference's records count it with the rebill abandons), and a reactivation is a funded account
    made (the records count it with the activations)."""
    out = dict(fired)
    out["combine abandoned at a rebill"] = (int(out.get("combine abandoned at a rebill", 0))
                                            + int(out.get("house money withholds a rebill", 0)))
    out["activation"] = int(out.get("activation", 0)) + int(out.get("reactivation", 0))
    return out


def lever_pairs(ref_counts: dict, fired: dict) -> dict:
    return {k: (int(ref_counts.get(k, 0)), sum(int(fired.get(x, 0)) for x in fast))
            for k, fast in LEVER_PAIRS}


#: each new logic mutant's fixtures; killed when some lane differs from the reference, with no exception raised
MUTANT_FIXTURES: dict[str, tuple[str, ...]] = {
    "house_trigger_before_arrivals": ("house_stop", "house_zero"),
    "house_zero_as_stop": ("house_zero",),
    "house_rebill_ignored": ("house_stop",),
    "house_activation_ignored": ("house_zero",),
    "house_purchase_ignored": ("house_stop", "house_zero"),
    "reactivation_window_sessions": ("react_cash",),
    "reactivation_limit_ignored": ("react_one",),
    "reactivation_fee_free": ("react_one",),
    "reactivation_paid_eligible": ("react_one", "react_two"),
    "reactivation_seat_not_kept": ("react_seat", "react_no_seat"),
    "causal_threshold_log": ("f13_off",),
}


def _levers_with(**kw):
    def f(spec):
        return {"levers": dataclasses.replace(spec["levers"], **kw)}
    return f


#: option-level mutants: the fast path reads one changed option, the reference the true job
OPTION_MUTANTS: dict[str, tuple] = {
    "the causal threshold +5": (lambda spec: {"min_rpc": float(spec["min_rpc"]) + 5.0}, ("f13_off",)),
    "the causal threshold read as D-318's log minimum": (lambda spec: {"min_rpc": SRP.VENDORED_D318}, ("f13_off",)),
    "house money off": (_levers_with(house="off"), ("house_stop", "house_zero")),
    "house money stop for zero": (_levers_with(house="stop"), ("house_zero",)),
    "Back2Funded off": (_levers_with(reactivations=0), ("react_one",)),
    "Back2Funded's fee +100": (lambda spec: {"levers": dataclasses.replace(
        spec["levers"], reactivation_fee=float(spec["levers"].reactivation_fee) + 100.0)}, ("react_cash", "react_one")),
    "Back2Funded's window -10 days": (lambda spec: {"levers": dataclasses.replace(
        spec["levers"], reactivation_window_days=int(spec["levers"].reactivation_window_days) - 10)},
        ("react_cash",)),
}


def fixtures(kernel: str = "numpy") -> dict:
    out: dict = {"kernel": kernel, "fixtures": {}, "mutants": {}, "option_mutants": {}}
    cache: dict = {}
    for name in LX.LEVER_FIXTURES:
        blocks, args, facts, spec = LX.lever_job(name)
        ref_lanes, ref_counts, ref_s = run_ref(blocks, args, facts, spec)
        fast, fast_s = run_fast(blocks, args, facts, spec, kernel)
        n, by, ex = AC.diff_lanes(fast.lanes, ref_lanes)
        fd = AC.derived_branches(fast.lanes)
        pairs = AC.count_pairs(ref_counts, merged(fast.branches), fd)
        pairs.update({f"lever: {k}": v for k, v in lever_pairs(ref_counts, fast.branches).items()})
        cache[name] = (blocks, args, facts, spec, ref_lanes)
        out["fixtures"][name] = {
            "lanes": spec["lanes"], "horizon": spec["horizon"], "diff_lanes": n, "diff_by_branch": by, "examples": ex,
            "must_fire": {b: int(ref_counts.get(b, 0)) for b in spec["fire"]},
            "count_pairs": {k: list(v) for k, v in pairs.items()}, "derived_equal": fd == AC.derived_branches(ref_lanes),
            "fired_fast": dict(sorted(fast.branches.items())), "ref_s": round(ref_s, 3), "fast_s": round(fast_s, 3)}
    for m, names in MUTANT_FIXTURES.items():
        rec = {"fixtures": {}, "error": None}
        for name in names:
            blocks, args, facts, spec, ref_lanes = cache[name]
            try:
                fast, _ = run_fast(blocks, args, facts, spec, kernel, logic_mutant=m)
            except Exception as e:                           # noqa: BLE001 -- a crash is recorded, never a kill
                rec["error"] = f"{name}: {type(e).__name__}: {e}"[:300]
                break
            rec["fixtures"][name] = AC.diff_lanes(fast.lanes, ref_lanes)[0]
        out["mutants"][m] = rec
    for m, (mk, names) in OPTION_MUTANTS.items():
        rec = {"fixtures": {}, "error": None}
        for name in names:
            blocks, args, facts, spec, ref_lanes = cache[name]
            try:
                fast, _ = run_fast(blocks, args, facts, spec, kernel, **mk(spec))
            except Exception as e:                           # noqa: BLE001
                rec["error"] = f"{name}: {type(e).__name__}: {e}"[:300]
                break
            rec["fixtures"][name] = AC.diff_lanes(fast.lanes, ref_lanes)[0]
        out["option_mutants"][m] = rec
    return out


# ------------------------------------------------------------------------------------------------ the refusals


def _try(fn, key: str | None) -> str:
    try:
        fn()
    except TF2.Refused as e:
        return "refused-by-name" if key is None or key in str(e) else f"refused-other: {e}"[:200]
    except Exception as e:                                   # noqa: BLE001
        return f"error: {type(e).__name__}: {e}"[:200]
    return "ran"


def refusals() -> dict:
    """Each option outside the widened path refuses by name; the room cap's role gate reads the threshold's kind."""
    from extended import levers_path as LP
    from extended import payout_policy as PP
    from extended import survey_seeds as SVS

    blocks, args, facts, spec = LX.lever_job("f13_off")
    base = dict(spec)
    base["lanes"], base["horizon"] = 2, 5

    def go(args_over=None, seed=FX.SEED, **kw):
        a = args if args_over is None else args_over
        call = {"levers": base["levers"], "min_rpc": base["min_rpc"], "dates": base["dates"],
                "calendar": base["calendar"], **kw}

        def f():
            TF2.simulate(blocks, a, facts, 0, range(base["lanes"]), base["horizon"], seed=seed, part=FX.PART,
                         history=0, block_sessions=len(blocks), **call)
        return f

    lv = spec["levers"]
    out = {}
    out["levers.expiry"] = _try(go(levers=dataclasses.replace(lv, house="stop", expiry="30", expiry_days=30,
                                                              expiry_sessions=21)), "levers.expiry")
    for k, v in (("max_concurrent_combines", 3), ("stop_buying_when_queued", False), ("subscription", 99.0),
                 ("activation", 99.0)):
        out[f"levers.{k}"] = _try(go(levers=dataclasses.replace(lv, **{k: v})), f"levers.{k}")
    out["levers.lift_joint_cap"] = _try(go(levers=dataclasses.replace(lv, lift_joint_cap=True)),
                                        "levers.lift_joint_cap")
    out["min_rpc without levers"] = _try(go(levers=None), "min_rpc is read on F-13's lever path only")
    out["levers without min_rpc"] = _try(go(min_rpc=None), "min_rpc is the declared threshold")
    out["min_rpc a label"] = _try(go(min_rpc="log"), "min_rpc is the declared threshold")
    out["min_rpc not positive"] = _try(go(min_rpc=-1.0), "a positive risk a micro")
    react = SRP.levers_of({"A12": 1})
    out["reactivation without dates"] = _try(go(levers=react, dates=None, calendar=None), "needs its dates")
    out["levers not a Levers"] = _try(go(levers={"house": "stop"}), "must be an extended.levers_path.Levers")
    lock = {**args, "path": {**args["path"], "funded_account_cls": PP.cell_class("lock")}}
    out["A18 lock (path.funded_account_cls)"] = _try(go(args_over=lock), "path.funded_account_cls")
    # the room cap's coin-role gate (E-323 m-5; the red team's m-6, m-7): F-13's own coin role -- and the survey's
    # tests role beside it -- runs under a causal threshold from a declared rule (`survey_runner.CausalThreshold`),
    # and is refused under D-318's log minimum and under a bare number, one computed from the window's log included
    from extended import survey_runner as RN

    declared = RN.arm_min_rpc("p14", FX.TICK)
    log_min = min(float(np.min(np.asarray(b.risk_per_contract, float))) for b in blocks if len(np.asarray(b.pnl)))
    out["declared threshold's type"] = type(declared).__name__
    for tag, role in (("", SVS.COIN_ROLE), (" (tests role)", "survey_topstep_tests")):
        coin = SVS.issue(role)
        out[f"room cap, another role, causal{tag}"] = _try(go(seed=coin, min_rpc=declared), None)
        out[f"room cap, another role, log minimum{tag}"] = _try(go(seed=coin, min_rpc=SRP.VENDORED_D318), "E-323 m-5")
        out[f"room cap, another role, a bare number{tag}"] = _try(go(seed=coin, min_rpc=12.5), "E-323 m-5")
        out[f"room cap, another role, the log's least stop{tag}"] = _try(go(seed=coin, min_rpc=log_min), "E-323 m-5")
    try:
        RN.CausalThreshold(12.5, "typed by hand")
        out["a CausalThreshold made by hand"] = "admitted"
    except RN.RunnerRefused:
        out["a CausalThreshold made by hand"] = "refused"
    out["counters off ran"] = _try(go(levers=LP.Levers()), None)
    out["coverage"] = coverage()
    out["evaluator"] = evaluator_switch()
    return out


def coverage() -> dict:
    """Every `Levers` field a row of the coverage table; the refused lever rows; the causal-threshold reading."""
    from extended import levers_path as LP
    from extended import survey_runner as RN
    from extended import topstep_coverage as COV

    names = [f.name for f in dataclasses.fields(LP.Levers)]
    return {"levers_missing": [k for k in names if f"levers.{k}" not in COV.COVERAGE],
            "tb_rows": {"tb.levers", "tb.min_rpc"} <= set(COV.COVERAGE),
            "levers_refused_rows": sorted(k for k, v in COV.COVERAGE.items()
                                          if k.startswith("levers.") and v[0] == COV.REFUSED),
            "causal_threshold": [COV.causal_threshold({"levers": LP.Levers(),
                                                        "min_rpc": RN.arm_min_rpc("p14", FX.TICK)}),
                                 COV.causal_threshold({"levers": LP.Levers(), "min_rpc": 12.5}),
                                 COV.causal_threshold({"levers": LP.Levers(), "min_rpc": SRP.VENDORED_D318}),
                                 COV.causal_threshold({"levers": None, "min_rpc": 12.5}),
                                 COV.causal_threshold({"levers": LP.Levers(), "min_rpc": True})]}


def evaluator_switch() -> dict:
    """The evaluator switch's refusals before anything runs (`survey_fast.run_units`)."""
    from extended import survey_fast as SF
    from extended import survey_runner as RN

    def t(**kw) -> str:
        try:
            SF.run_units(None, [], seed=0, part=0, history=0, **kw)
        except RN.RunnerRefused:
            return "refused"
        except Exception as e:                               # noqa: BLE001
            return f"error: {type(e).__name__}: {e}"[:200]
        return "ran"

    return {"default": RN.DEFAULT_EVALUATOR, "evaluators": list(RN.EVALUATORS),
            "unknown evaluator": t(evaluator="no_such"),
            "replay with an audit spec": t(evaluator="replay", audit_spec="tests"),
            "fast without an audit spec": t(evaluator="fast"),
            "fast with another keyword": t(evaluator="fast", audit_spec="tests", outcome="race")}


# ------------------------------------------------------------------------------------------------ the audit


def audit() -> dict:
    """The standing audit with F-13's replay as its TB side: a clean run on a lever fixture passes and audits lanes;
    a lever mutant is refused by it (its difference from F-13's replay)."""
    out = {}
    for name in ("react_one", "house_stop"):
        blocks, args, facts, spec = LX.lever_job(name)
        kw = dict(seed=FX.SEED, part=FX.PART, history=0, kernel="numpy", levers=spec["levers"],
                  min_rpc=spec["min_rpc"], block_sessions=len(blocks), dates=spec["dates"],
                  calendar=spec["calendar"])
        with TA.Audit("tests") as au:
            au.run(blocks, args, facts, 0, range(12), spec["horizon"], **kw)
        out[f"{name} clean"] = au.result
        out[f"{name} results"] = [len(r.lanes) for r in au.results]
        m = "reactivation_fee_free" if name == "react_one" else "house_purchase_ignored"
        try:
            with TA.Audit("tests_min1") as au:
                au.run(blocks, args, facts, 0, range(12), spec["horizon"], logic_mutant=m, **kw)
            out[f"{name} mutant {m}"] = "passed"
        except TA.AuditRefused as e:
            out[f"{name} mutant {m}"] = "refused" if "differs from TB" in str(e) else f"refused-other: {e}"[:200]
    return out


# ------------------------------------------------------------------------------------------------ the runner


def runner() -> dict:
    """F-13's evaluator switch on the toy designs (`tests/survey_runner_child.py`'s synthetic world): the replay the
    default; the fast evaluator through the audit equals the replay evaluator's lanes, every lane, at tolerance zero,
    on the design with every lever off, with A10 and with A12; its records refused; A18's lock refused by name."""
    import survey_runner_child as RC
    from datetime import date

    from extended import survey_fast as SF
    from extended import survey_parts as SP
    from extended import survey_runner as RN
    from extended import survey_seeds as SVS

    out: dict = {"runner_imports_no_fast_path": not any(
        n in (Path(RN.__file__).read_text(encoding="utf-8")) for n in ("import topstep_", "import survey_fast")),
        "default": RN.DEFAULT_EVALUATOR, "evaluators": list(RN.EVALUATORS)}
    sp, rsp = RC.toy_space()
    rn = SP.make_runner(coin_role=SVS.COIN_ROLE, side_rules=RC.RW.SIDE_RULES, source_params={"rl3": RC.RW.RL3_PARAMS})
    out["make_runner default"] = rn.evaluator
    try:
        SP.make_runner(coin_role=SVS.COIN_ROLE, side_rules=RC.RW.SIDE_RULES,
                       source_params={"rl3": RC.RW.RL3_PARAMS}, evaluator="fast")
        out["fast without its audit spec"] = "admitted"
    except RN.RunnerRefused:
        out["fast without its audit spec"] = "refused"
    designs = {"off": {}, "A10 house_stop": {"A10": "house_stop"}, "A10 house_zero": {"A10": "house_zero"},
               "A12 one": {"A12": 1}, "A12 two": {"A12": 2}}
    seeds = tuple(range(6))
    for label, over in designs.items():
        prep = RC.prepared(sp, rsp, b=RC.base(bankroll=6000.0), **over)
        start, horizon = RC.window(prep)
        cal = frozenset(date.fromisoformat(x) for x in prep.dates)
        units = [(start, seeds, horizon), (start + 5, seeds[:3], horizon - 5)]
        common = dict(seed=RC.coin_seed(), part=SVS.PARTS["SV-T"], history=0, calendar=cal)
        rep = SF.run_units(prep, units, **common)
        # the fast evaluator under the tests' share-one spec: every lane compared with F-13's replay by the audit
        # itself (its lanes never leave it, m-5); any difference refuses the run
        try:
            fast = SF.run_units(prep, units, evaluator="fast", audit_spec="tests_all", kernel="numpy", **common)
        except TA.AuditRefused as e:
            out[label] = {"refused": str(e)[:300]}
            continue
        ref = [TA.tb_lane(p, lg) for u in rep for p, lg in zip(u.records.paths, u.records.logs)]
        sealed = {}
        for what in ("records", "lanes"):
            try:
                getattr(fast, what)
                sealed[f"{what}_sealed"] = "admitted"
            except RN.RunnerRefused:
                sealed[f"{what}_sealed"] = "refused"
        # a reactivated account carries its lost account's Combine: funded records past the distinct Combines
        react = sum(len(ln["funded"]) - len({f["combine_index"] for f in ln["funded"]}) for ln in ref)
        out[label] = {"lanes": fast.n_lanes, "audited": fast.audit["audited"], "trades": fast.n_trades,
                      "replay_trades": sum(len(ln["trades"]) for ln in ref), "taken_checked": fast.taken_checked,
                      **sealed, "reactivated_replay": int(react),
                      "reactivated_fast": int(fast.branches.get("reactivation", 0)),
                      "house_triggered_fast": int(fast.branches.get("house money triggered", 0))}
    prep = RC.prepared(sp, rsp, b=RC.base(bankroll=6000.0), A5="standard", A18="lock")
    start, horizon = RC.window(prep)
    try:
        SF.run_units(prep, [(start, seeds, horizon)], evaluator="fast", audit_spec="tests_all", kernel="numpy",
                     seed=RC.coin_seed(), part=SVS.PARTS["SV-T"], history=0,
                     calendar=frozenset(date.fromisoformat(x) for x in prep.dates))
        out["A18 lock on the fast evaluator"] = "ran"
    except TA.AuditRefused as e:
        out["A18 lock on the fast evaluator"] = "audit refused"
    except TF2.Refused as e:
        out["A18 lock on the fast evaluator"] = ("refused-by-name" if "path.funded_account_cls" in str(e)
                                                 else f"refused-other: {e}"[:200])
    return out


# ------------------------------------------------------------------------------------------------ the cents


def cents() -> dict:
    """`topstep_fast._cents` (vectorised) against `_cents_py` (Python's round), bit for bit: the sign of zero, the
    half-cents, sums of cent P&Ls with their float residue, large values, NaN and the infinities."""
    rng = np.random.default_rng([int(FX.SEED), FX.FIXTURE_WORD, 110])
    parts = [
        rng.uniform(-6000.0, 60000.0, 200000),
        np.round(rng.uniform(-6000.0, 60000.0, 50000), 2) + 0.005,                     # half-cents, nearly
        (np.arange(-500000, 500000) / 1000.0),                                         # every mil in a range
        np.cumsum(np.round(rng.normal(0.0, 300.0, 100000), 2)),                        # sums of cent P&Ls
        np.array([0.0, -0.0, -0.001, -0.004, -0.005, -0.006, 0.005, 0.015, 0.025, 0.125, -0.125, 1.005, 2.675,
                  1e8, -1e8, 1e8 - 0.005, 1.234567e9, -2.5e12, np.nan, np.inf, -np.inf, 5e-324, -5e-324]),
        rng.uniform(-1.0, 1.0, 100000) * 10.0 ** rng.integers(-6, 9, 100000),
    ]
    x = np.concatenate(parts)
    t0 = time.perf_counter()
    a = TF2._cents(x)
    ta = time.perf_counter() - t0
    t0 = time.perf_counter()
    b = TF2._cents_py(x)
    tb = time.perf_counter() - t0
    same = a.view(np.uint64) == b.view(np.uint64)
    bad = np.flatnonzero(~same)
    shaped = TF2._cents(x[:12].reshape(3, 4))
    return {"n": int(x.size), "differ": int(bad.size), "first": [repr(float(x[i])) for i in bad[:5]],
            "shape_kept": list(shaped.shape) == [3, 4], "vector_s": round(ta, 3), "python_s": round(tb, 3)}


def main(argv: list[str]) -> None:
    mode = argv[1] if len(argv) > 1 else "fixtures"
    if mode == "fixtures":
        res = fixtures(argv[2] if len(argv) > 2 else "numpy")
    elif mode == "refusals":
        res = refusals()
    elif mode == "audit":
        res = audit()
    elif mode == "runner":
        res = runner()
    elif mode == "cents":
        res = cents()
    else:
        raise SystemExit(f"unknown mode {mode!r}")
    print(json.dumps(res, default=str))


if __name__ == "__main__":
    main(sys.argv)
