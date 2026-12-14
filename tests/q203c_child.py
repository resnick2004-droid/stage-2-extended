"""The child process of `tests/test_q203c_phase_w.py` (Q-203c): per-phase reward-to-risk -- a w for the evaluation, the
funded account's opening trade and the funded trades after it -- through the survey's route and runner, on synthetic
bars only (`tests/survey_parts_world.py`, through `tests/survey_runner_child.py`'s toy job), the vendored tree on its
path, never the bar store. Prints one JSON line last.

    python tests/q203c_child.py digest      # the one-w default: the toy's records digested, equal to master's pin
    python tests/q203c_child.py probes      # the policy check's probe states and the funded start balance, listed
    python tests/q203c_child.py one-w       # one w for all phases is the master path, object for object
    python tests/q203c_child.py phases      # every booked trade read at its own phase's w, from the ledger; the
                                            # accounts cross every boundary; the race log's check agrees
    python tests/q203c_child.py mutants     # a mutant per change, each killed
    python tests/q203c_child.py conduct     # one position at a time and no copied trade under per-phase w; the
                                            # refusals (A3 not one, the fast evaluator, the playbook, the policies)
    python tests/q203c_child.py router-holds-wrapper   # Q-203b m-5: the vendored router asks A17's wrapper's can_take
"""
from __future__ import annotations

import dataclasses
import hashlib
import json
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
for p in (str(ROOT), str(ROOT / "tests")):
    if p not in sys.path:
        sys.path.insert(0, p)

from extended import use_vendored_stage2  # noqa: E402

use_vendored_stage2()

import numpy as np  # noqa: E402

import survey_route_world as RW  # noqa: E402
import survey_runner_child as RC  # noqa: E402   (its toy job, its band at the caps)
from extended import survey_route as SR  # noqa: E402
from extended import survey_runner as RN  # noqa: E402

#: the toy's records digested at master 12ae7b2, before Q-203c (`digest`): the toy design as `survey_runner_child`
#: builds it (A3 `all`), and the same with A3 `one` -- the one-w default must reproduce both byte for byte
MASTER_DIGESTS = {"all": "d59f787f57714e5ea53af0f73a680932422b9e86ce41a2d4a0905252399c948b",
                  "one": "ae6b9a5b16ce99248b3175740aab48bd452edebe7a4da599019bcaf69ff0c8b9"}
#: the phases' w in the tests: Stage 1's map (evaluation about 1.5R, the funded opening 3R, then 1R)
PHASES = {"evaluation": 1.5, "funded_open": 3.0, "funded_after": 1.0}


def _jsonable(x):
    if isinstance(x, np.ndarray):
        return {"dtype": str(x.dtype), "shape": list(x.shape), "sha256": hashlib.sha256(
            np.ascontiguousarray(x).tobytes()).hexdigest()}
    if isinstance(x, float):
        return repr(x)
    if isinstance(x, (np.floating,)):
        return repr(float(x))
    if isinstance(x, (np.integer,)):
        return int(x)
    if isinstance(x, dict):
        return {str(k): _jsonable(v) for k, v in sorted(x.items(), key=lambda kv: str(kv[0]))}
    if isinstance(x, (list, tuple)):
        return [_jsonable(v) for v in x]
    return x if isinstance(x, (int, str, bool)) or x is None else repr(x)


def records_digest(run) -> str:
    """One sha256 over the unit's records: every field of the records but the paths (arrays by their bytes), the race
    logs record by record, the taken-trade log and the route's accounting."""
    rec = run.records
    body = {f.name: _jsonable(getattr(rec, f.name)) for f in dataclasses.fields(rec) if f.name != "paths"}
    body["taken"] = _jsonable(run.taken)
    body["accounting"] = _jsonable(run.accounting)
    return hashlib.sha256(json.dumps(body, sort_keys=True).encode("utf-8")).hexdigest()


def digest() -> dict:
    sp, rsp = RC.toy_space()
    b = RC.base()
    got = {}
    for a3 in ("all", "one"):
        prep = RC.prepared(sp, rsp, b, A3=a3)
        run, _ = RC.unit(prep)
        got[a3] = records_digest(run)
    pinned = all(v is not None for v in MASTER_DIGESTS.values())
    problems = [f"A3 {k}: the records digest {got[k]}, master's {MASTER_DIGESTS[k]}" for k in got
                if pinned and got[k] != MASTER_DIGESTS[k]]
    return {"ok": pinned and not problems, "problems": problems, "digests": got}


def _refused(fn, exc, text: str) -> bool:
    try:
        fn()
    except exc as e:
        return text in str(e)
    return False


def phase_prep(sp, rsp, b=None, phase_w=None, **over):
    """The toy design's prepared job with a per-phase w (A3 `one` unless overridden)."""
    w = RC.world()
    over.setdefault("A3", "one")
    job = RN.design_job(RC.toy_design(sp, **over), rsp, base=b or RC.base(), side_rules=RW.SIDE_RULES,
                        source_params={"rl3": RW.RL3_PARAMS}, phase_w=PHASES if phase_w is None else phase_w)
    return RN.prepare(job, w["hist"], cal=w["cal"], day_kinds=w["kinds"], news_windows=RC.NO_NEWS,
                      fee_for_stop=lambda s: RW.FEE, tick_value=RW.TICK_VALUE, market_entry_ticks=RW.ENTRY_TICKS)


def _rows(run) -> list[dict]:
    """Every booked trade of every lane, in the engine's booking order (the paths' per-trade ledgers)."""
    return [dict(r, lane=lane) for lane, p in enumerate(run.records.paths) for r in (getattr(p, "trades", None) or [])]


def expected_rr(rows: list[dict], ph: dict) -> list[float]:
    """The oracle, stated apart from the module: an evaluation trade at the evaluation's w; a funded account's first
    booked trade (per lane, per account index) at the opening's; every later one at the after's."""
    seen: dict = {}
    out = []
    for r in rows:
        if r["kind"] == "combine":
            out.append(ph["evaluation"])
            continue
        k = (r["lane"], int(r["index"]))
        out.append(ph["funded_open"] if k not in seen else ph["funded_after"])
        seen[k] = True
    return out


def oracle_problems(rows: list[dict], ph: dict) -> list[str]:
    bad = []
    for r, want in zip(rows, expected_rr(rows, ph)):
        for col in ("rr", "policy_rr", "race_R"):
            got = r.get(col)
            if got is None or abs(float(got) - want) > 1e-12:
                bad.append(f"lane {r['lane']} {r['kind']} {r['index']} day {r['day']}: {col} {got!r}, its phase's {want}")
    return bad


def crossings(rows: list[dict]) -> dict:
    """How the toy's accounts cross the phases: evaluation trades, funded accounts with an opening trade, and those
    with a trade after it, and lanes where an evaluation's trades precede its funded account's opening."""
    n_c = sum(1 for r in rows if r["kind"] == "combine")
    per: dict = {}
    for r in rows:
        if r["kind"] == "funded":
            per[(r["lane"], int(r["index"]))] = per.get((r["lane"], int(r["index"])), 0) + 1
    lanes_c = {r["lane"] for r in rows if r["kind"] == "combine"}
    return {"evaluation_trades": n_c, "funded_opened": len(per), "funded_with_after": sum(1 for v in per.values()
                                                                                        if v >= 2),
            "funded_trades": sum(per.values()), "lanes_crossing": len({k[0] for k in per} & lanes_c)}


# ------------------------------------------------------------------------------------------------ one w


def one_w() -> dict:
    """One w for all phases (or none given) is the one-w job, route and table, object for object."""
    from extended import survey_route as SRm

    sp, rsp = RC.toy_space()
    b = RC.base()
    problems: list[str] = []
    w = RC.world()
    s2 = float(RC.TOY["S2"])
    for a3 in ("all", "one"):
        d = RC.toy_design(sp, A3=a3)
        j0 = RN.design_job(d, rsp, base=b, side_rules=RW.SIDE_RULES, source_params={"rl3": RW.RL3_PARAMS})
        for label, pw in (("mapping", {k: s2 for k in PHASES}), ("PhaseW", SRm.PhaseW(s2, s2, s2))):
            j1 = RN.design_job(d, rsp, base=b, side_rules=RW.SIDE_RULES, source_params={"rl3": RW.RL3_PARAMS},
                               phase_w=pw)
            if j1.route != j0.route or j1.route.design_id != j0.route.design_id or j1.route.phase_w is not None:
                problems.append(f"A3 {a3} {label}: the route differs from the one-w route")
            if j1.args != j0.args or j1.provenance != j0.provenance or j1.levers != j0.levers \
                    or j1.min_rpc != j0.min_rpc:
                problems.append(f"A3 {a3} {label}: the job differs from the one-w job")
            kw = dict(cal=w["cal"], day_kinds=w["kinds"], news_windows=RC.NO_NEWS, fee_for_stop=lambda s: RW.FEE,
                      tick_value=RW.TICK_VALUE, market_entry_ticks=RW.ENTRY_TICKS)
            t0, t1 = SR.build(j0.route, w["hist"], **kw), SR.build(j1.route, w["hist"], **kw)
            if not (t0.trades.equals(t1.trades) and t0.aux.equals(t1.aux) and t0.rr_grid == t1.rr_grid
                    and t0.counts == t1.counts and t1.phase_w is None):
                problems.append(f"A3 {a3} {label}: the table differs from the one-w table")
        p1 = RN.prepare(RN.design_job(d, rsp, base=b, side_rules=RW.SIDE_RULES,
                                      source_params={"rl3": RW.RL3_PARAMS}, phase_w={k: s2 for k in PHASES}),
                        w["hist"], **dict(cal=w["cal"], day_kinds=w["kinds"], news_windows=RC.NO_NEWS,
                                          fee_for_stop=lambda s: RW.FEE, tick_value=RW.TICK_VALUE,
                                          market_entry_ticks=RW.ENTRY_TICKS))
        run, _ = RC.unit(p1)
        got = records_digest(run)
        if got != MASTER_DIGESTS[a3]:
            problems.append(f"A3 {a3}: one w for all phases digests to {got}, master's {MASTER_DIGESTS[a3]}")
    refusals = {
        "evaluation w not S2": _refused(lambda: RN.design_job(
            RC.toy_design(sp), rsp, base=b, side_rules=RW.SIDE_RULES, source_params={"rl3": RW.RL3_PARAMS},
            phase_w={k: 2.0 for k in PHASES}), SRm.RouteRefused, "S2"),
        "a phase missing": _refused(lambda: RN.design_job(
            RC.toy_design(sp), rsp, base=b, side_rules=RW.SIDE_RULES, source_params={"rl3": RW.RL3_PARAMS},
            phase_w={"evaluation": s2, "funded_open": 3.0}), SRm.RouteRefused, "exactly the phases"),
        "a w at zero": _refused(lambda: SRm.PhaseW(s2, 0.0, 1.0), SRm.RouteRefused, "positive"),
    }
    problems += [f"not refused: {k}" for k, v in refusals.items() if not v]
    return {"ok": not problems, "problems": problems, "refusals": refusals}


# ------------------------------------------------------------------------------------------------ phases


def phases() -> dict:
    sp, rsp = RC.toy_space()
    b = RC.base()
    problems: list[str] = []
    prep = phase_prep(sp, rsp, b)
    t = prep.table
    pw = t.phase_w
    if pw is None or pw.as_dict() != PHASES or tuple(t.rr_grid) != tuple(sorted(set(PHASES.values()))):
        problems.append(f"the table's phases {pw} and grid {t.rr_grid}")
    for R in sorted(set(PHASES.values())):
        for pre in SR.TRADE_R_PREFIXES:
            if t.trades[f"{pre}{R:g}"].isna().any():
                problems.append(f"a row lacks {pre}{R:g}: every row carries every phase's w")
    if any(set(f.kinds) != set(PHASES.values()) for f in prep.facts.values()):
        problems.append("a trade's facts lack a kind at a phase's w")
    if prep.job.route.design_id == RN.design_job(RC.toy_design(sp, A3="one"), rsp, base=b, side_rules=RW.SIDE_RULES,
                                                 source_params={"rl3": RW.RL3_PARAMS}).route.design_id:
        problems.append("the per-phase design shares the one-w design's id")
    leaves = [(lf.name, lf.rr, lf.max_trades) for lf, _ in SR._policy_leaves(prep.args["path"]["risk_policy"])]
    run, _ = RC.unit(prep)
    rows = _rows(run)
    problems += oracle_problems(rows, PHASES)[:10]
    cx = crossings(rows)
    if not (cx["evaluation_trades"] and cx["funded_opened"] and cx["funded_with_after"] and cx["lanes_crossing"]):
        problems.append(f"the toy does not cross every phase boundary: {cx}")
    logged = run.accounting["logged"]
    tot = {k: sum(int(x[k]) for x in logged) for k in ("evaluation", "funded_open", "funded_after", "booked")}
    if not (tot["evaluation"] and tot["funded_open"] and tot["funded_after"]) or tot["booked"] != len(rows):
        problems.append(f"the race log's check counts {tot}, the ledger {len(rows)} booked")
    # one trade an account a session (the opening is one trade)
    per_day: dict = {}
    for r in rows:
        k = (r["lane"], r["kind"], int(r["index"]), int(r["day"]))
        per_day[k] = per_day.get(k, 0) + 1
    if any(v > 1 for v in per_day.values()):
        problems.append("an account booked two trades in one session")
    return {"ok": not problems, "problems": problems, "crossings": cx, "log_counts": tot, "leaves": leaves,
            "booked": len(rows)}


# ------------------------------------------------------------------------------------------------ mutants


def _policy(proto, *, combine_rr, funded, paid):
    from propedge.campaign.risk_policy import Leaf, Phase, RiskPolicy

    return RiskPolicy(id="mutant", root=Phase(combine=Leaf("combine base", proto.combine_risk, combine_rr,
                                                           max_trades=1), funded=funded, paid=paid))


def mutants() -> dict:
    """Each change's mutant, run on the toy: killed by the module's own refusals (the policy check; with it bypassed,
    the accounting's state-R check or the race log's phase check) and by the ledger oracle with every check bypassed."""
    from propedge.campaign.risk_policy import NO_LINE, Leaf, Tiers

    sp, rsp = RC.toy_space()
    b = RC.base()
    prep = phase_prep(sp, rsp, b)
    proto = prep.args["draws"]["protocol"]
    r_f = proto.funded_risk
    op = Leaf("funded opening", r_f, PHASES["funded_open"], max_trades=1)
    af = Leaf("funded after", r_f, PHASES["funded_after"], max_trades=1)
    ev = Leaf("funded at the evaluation's w", r_f, PHASES["evaluation"], max_trades=1)
    pol = {
        # the funded opening's w applied to every funded trade (the second and later too)
        "opening w on every funded trade": _policy(proto, combine_rr=PHASES["evaluation"], funded=op, paid=op),
        # the evaluation's w applied after the pass
        "evaluation w after the pass": _policy(proto, combine_rr=PHASES["evaluation"], funded=ev, paid=ev),
        # the after's w on the opening trade
        "after w on the opening": _policy(proto, combine_rr=PHASES["evaluation"], funded=af, paid=af),
        # the opening read as the account's first session, not its first booked trade
        "opening = first session": _policy(proto, combine_rr=PHASES["evaluation"],
                                           funded=Tiers("days_in_state", ((0.0, op), (1.0, af))), paid=af),
        # the opening's w kept on a paid account at its start balance
        "paid at start reads the opening": _policy(
            proto, combine_rr=PHASES["evaluation"],
            funded=Tiers("balance", ((-NO_LINE, af), (0.0, op), (math.nextafter(0.0, math.inf), af))), paid=None),
    }
    out: dict = {}
    orig = SR.check_policy_reads
    for name, mp in pol.items():
        margs = {**prep.args, "path": {**prep.args["path"], "risk_policy": mp}}
        mprep = dataclasses.replace(prep, args=margs)
        res = {"policy_check": _refused(lambda: SR.check_policy_reads(mp, prep.table), SR.RouteRefused, "Q-203c")}
        SR.check_policy_reads = lambda p, t, **kw: {"reads": ["bypassed"], "flip_exempt": [], "w": None}
        try:
            try:
                RC.unit(mprep)
                res["engine_checks"] = False
            except SR.RouteRefused as e:
                res["engine_checks"] = "Q-203c" in str(e)
            # the ledger oracle with every module check bypassed
            o_allowed, o_phase = SR.PhaseW.allowed, SR.check_phase_rr
            SR.check_phase_rr = lambda lg, own, pw: {"evaluation": 0, "funded_open": 0, "funded_after": 0,
                                                     "booked": 0}
            SR.PhaseW.allowed = lambda self, kind: tuple(self.ws)    # the accounting's state-R check loosened
            try:
                run, _ = RC.unit(mprep)
                rows = _rows(run)
                res["oracle"] = bool(oracle_problems(rows, PHASES))
            finally:
                SR.PhaseW.allowed, SR.check_phase_rr = o_allowed, o_phase
        finally:
            SR.check_policy_reads = orig
        out[name] = res
    # the paid mutant differs from the right policy only on a paid account at exactly its start balance, which the toy
    # need not reach: the policy check is its killer, the engine checks and the oracle are not asked of it
    expect_all = [k for k in pol if k != "paid at start reads the opening"]
    killed = {k: (all(v.values()) if k in expect_all else v["policy_check"]) for k, v in out.items()}
    # the table's mutant: a per-phase table walked at its components' own w only
    t1 = RN.design_job(RC.toy_design(sp, A3="one"), rsp, base=b, side_rules=RW.SIDE_RULES,
                       source_params={"rl3": RW.RL3_PARAMS})
    w = RC.world()
    one = SR.build(t1.route, w["hist"], cal=w["cal"], day_kinds=w["kinds"], news_windows=RC.NO_NEWS,
                   fee_for_stop=lambda s: RW.FEE, tick_value=RW.TICK_VALUE, market_entry_ticks=RW.ENTRY_TICKS)
    masked = dataclasses.replace(one, phase_w=prep.table.phase_w, rr_grid=prep.table.rr_grid)
    killed["table walked at its own w only"] = bool(SR.masked_problems(masked)) and _refused(
        lambda: SR.facts(masked, prep.dates, tick_value=RW.TICK_VALUE), SR.RouteRefused, "masked")
    # the block-times mutant: a phase's exit dropped from the blocks
    blocks = [dataclasses.replace(bk, exit_by_rr={k: v for k, v in bk.exit_by_rr.items() if k != 3.0})
              if bk.exit_by_rr is not None else bk for bk in prep.blocks]
    killed["a phase's exit missing from the blocks"] = bool(RN.check_block_times(prep.table, blocks, prep.dates))
    if RN.check_block_times(prep.table, prep.blocks, prep.dates):
        killed["a phase's exit missing from the blocks"] = False
    return {"ok": all(killed.values()), "killed": killed, "detail": out}


# ------------------------------------------------------------------------------------------------ conduct


def conduct() -> dict:
    """One position at a time and no copied trade under a per-phase w; the refusals."""
    from extended import survey_fast as SF
    from extended import survey_playbook as PBW

    sp, rsp = RC.toy_space()
    b = RC.base()
    problems: list[str] = []
    prep = phase_prep(sp, rsp, b)
    run, _ = RC.unit(prep)
    over = np.asarray(run.records.overlaps)
    if over.size == 0 or over.any():
        problems.append(f"positions held at once {over.tolist()}")
    taken = 0
    for lane, p in enumerate(run.records.paths):
        rows = getattr(p, "trades", None) or []
        keys = [(int(r["historical_day"]), int(r["trade_index"])) for r in rows]
        if len(keys) != len(set(keys)):
            problems.append(f"lane {lane}: one trade taken by two accounts (copied)")
        taken += len(rows)
    refusals = {
        "A3 all": _refused(lambda: phase_prep(sp, rsp, b, A3="all"), RN.RunnerRefused, "A3 'one'"),
        "A3 cap": _refused(lambda: phase_prep(sp, rsp, b, A3="cap"), RN.RunnerRefused, "A3 'one'"),
        "fast evaluator": _refused(lambda: SF.run_units(prep, [(0, (0,), 1)], evaluator="fast", audit_spec="any",
                                                        seed=RC.coin_seed(), part=0, history=0),
                                   RN.RunnerRefused, "Q-203c"),
        "a policy of more trades a session": _refused(
            lambda: SR.check_policy_reads(RN.policy_for(prep.args["draws"]["protocol"], "all"), prep.table),
            SR.RouteRefused, "Q-203c"),
        "the one-w policy on a per-phase table": _refused(
            lambda: SR.check_policy_reads(RN.policy_for(prep.args["draws"]["protocol"], "one"), prep.table),
            SR.RouteRefused, "Q-203c"),
        "a pnl reader": _refused(lambda: SR.refuse_pnl_reader("gate.mean_r", prep.table), SR.RouteRefused,
                                 "pnl channel"),
    }
    problems += [f"not refused: {k}" for k, v in refusals.items() if not v]
    # Q-297b item 2 lifts the playbook's per-phase refusal: the page states the target by phase, read from the job
    pw = prep.job.route.phase_w
    page = PBW.render(PBW.write(prep.job))
    want = (f"x the stop in an evaluation, {pw.funded_open:g} x on a funded account's opening trade and "
            f"{pw.funded_after:g} x on its trades after it")
    if want not in page:
        problems.append("the playbook does not state the target by phase")
    return {"ok": not problems and taken > 0, "problems": problems, "taken": taken, "refusals": refusals}


# ------------------------------------------------------------------------------------------------ Q-203b m-5


def router_holds_wrapper() -> dict:
    """The Q-203b red team's m-5, end to end: under A17, every `can_take` the vendored router asks reaches the
    account's `StateSizedDraw` (never the inner draw directly); a mutant that re-registers the inner draw after the
    wrap is caught."""
    import q203b_child as QB
    from extended import survey_replay as SRP
    from propedge.campaign.sizing import TierSizedDraw

    sp, rsp = RC.toy_space()
    b = RC.base()
    counts = {"wrapper": 0, "direct": 0}
    inside = [0]
    o_inner, o_wrap, o_init = TierSizedDraw.can_take, SRP.StateSizedDraw.can_take, SRP.StateSizedDraw.__init__

    def inner_can_take(self, h, j, balance, floor):
        counts["wrapper" if inside[0] else "direct"] += 1
        return o_inner(self, h, j, balance, floor)

    def wrap_can_take(self, h, j, balance, floor):
        inside[0] += 1
        try:
            return o_wrap(self, h, j, balance, floor)
        finally:
            inside[0] -= 1

    def rereg_init(self, inner, spec):
        o_init(self, inner, spec)
        inner.router.register(inner.key, inner)          # the mutant: the inner draw registered again after the wrap

    def one(mutant: bool) -> dict:
        counts.update(wrapper=0, direct=0)
        TierSizedDraw.can_take, SRP.StateSizedDraw.can_take = inner_can_take, wrap_can_take
        if mutant:
            SRP.StateSizedDraw.__init__ = rereg_init
        try:
            RC.unit(QB.prepared_with(sp, rsp, b, a17="floor"))
        finally:
            TierSizedDraw.can_take, SRP.StateSizedDraw.can_take = o_inner, o_wrap
            SRP.StateSizedDraw.__init__ = o_init
        return dict(counts)

    real, mut = one(False), one(True)
    ok = real["wrapper"] > 0 and real["direct"] == 0 and mut["direct"] > 0
    return {"ok": ok, "real": real, "mutant": mut, "mutant_killed": mut["direct"] > 0}


def probes() -> dict:
    """The policy check's probe states, listed (the parent asserts what they cover), and the funded start balance."""
    s = SR.funded_start_balance()
    got = [(w, st["phase"], st["balance"], st["days_in_state"]) for _, st, w in SR.probe_states(s)]
    return {"ok": True, "start": s, "probes": got}


SECTIONS = {"digest": digest, "probes": probes, "one-w": one_w, "phases": phases, "mutants": mutants, "conduct": conduct,
            "router-holds-wrapper": router_holds_wrapper}


def main(argv: list[str]) -> int:
    if len(argv) != 1 or argv[0] not in SECTIONS:
        raise SystemExit(f"usage: q203c_child.py {' | '.join(SECTIONS)}")
    out = SECTIONS[argv[0]]()
    print(json.dumps(out, sort_keys=True, default=str))
    return 0 if out["ok"] else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
