"""Q-306d round 2: the walker's table mode, run by `tests/test_table_mode.py`, one section a process (the vendored tree
goes on this process's `sys.path`). Synthetic bars only (the survey tests' toy worlds); no bar store, no result file.

    python tests/table_mode_child.py <section>          # prints one JSON line last

Sections:
* `noop` -- the no-table paths' outputs as sha256 digests of their full records (every array's bytes, every log row,
  every report key; `canon`): `route` the survey route's race on `tests/survey_route_child.py`'s toy job
  (`survey_route.route_simulate`, the baseline mode); `runner` the survey runner's unit on
  `tests/survey_runner_child.py`'s toy design (`survey_runner.prepare`, `run_unit`: the levers' path the checkpoint
  takes); `door` B-I3's door (`identity/combined_baseline_runner_identity.py run_arm`: `survey_reading.baseline_arm` at
  `VENDORED_D318`) and H4-B's way beside it (`tests/combined_runner_identity_child.py h4_way`); `screen` the screen's
  path (`survey_screen.route_report` on the screen's own route table, its trades hash, and the runner's table hash). The
  test runs this section in this tree and in the base commit's tree (`git archive`) and holds every digest equal: with
  no table installed, nothing the walker writes changes.
* `walker` -- the table mode on the survey runner's toy design (`checkpoint_table.install` with a synthetic table of
  every action kind: a dollar ask, the room-sized ask, abandon, no trade, collect, at three R): every booked trade read
  at its leaf's R (the path's ledger: the race's R against the decision's), a dollar ask sized as the engine sizes it,
  a room-sized ask sized as the solve sizes it (`table_room_n` recomputed from the trade's facts: its stop, its costs
  a micro, its room), a collect trade at the solve's whole-tick target (`table_collect` recomputed from the facts:
  its target, the bracket whose kind it races by, p, the booked outcome), every log record at an R of the grid; with
  counts of each so a vacuous pass shows, and the trades where the solve's room sizing bites (fewer micros than the
  engine's floor(room / rpc)).
"""
from __future__ import annotations

import dataclasses
import hashlib
import json
import math
import re
import sys
import traceback
from datetime import date
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
for _p in (str(ROOT), str(ROOT / "tests"), str(ROOT / "identity")):
    if _p not in sys.path:
        sys.path.insert(0, _p)

from extended import use_vendored_stage2  # noqa: E402

use_vendored_stage2()
import numpy as np  # noqa: E402

_ADDR = re.compile(r" at 0x[0-9A-Fa-f]+")


def canon(x, depth: int = 0):
    """A JSON-able canonical form: arrays by dtype, shape and bytes' sha256; floats by repr; mappings by sorted key;
    dataclasses by their fields; any other object by its type's name only (never its address or private state)."""
    if depth > 40:
        return "<deep>"
    if x is None or isinstance(x, (bool, str)):
        return x
    if isinstance(x, (int, np.integer)) and not isinstance(x, bool):
        return int(x)
    if isinstance(x, (float, np.floating)):
        return repr(float(x))
    if isinstance(x, np.bool_):
        return bool(x)
    if isinstance(x, np.ndarray):
        if x.dtype == object:
            return ["ndarray-obj", list(x.shape), [canon(v, depth + 1) for v in x.ravel().tolist()]]
        a = np.ascontiguousarray(x)
        return ["ndarray", str(a.dtype), list(a.shape), hashlib.sha256(a.tobytes()).hexdigest()]
    if isinstance(x, dict):
        return [[repr(k), canon(v, depth + 1)] for k, v in sorted(x.items(), key=lambda kv: repr(kv[0]))]
    if isinstance(x, (list, tuple)):
        return [canon(v, depth + 1) for v in x]
    if isinstance(x, (set, frozenset)):
        return sorted(repr(canon(v, depth + 1)) for v in x)
    if dataclasses.is_dataclass(x) and not isinstance(x, type):
        return [type(x).__qualname__] + [[f.name, canon(getattr(x, f.name), depth + 1)]
                                          for f in dataclasses.fields(x)]
    if hasattr(x, "to_dict") and hasattr(x, "columns"):           # a DataFrame
        import pandas as pd

        return ["frame", list(map(str, x.columns)),
                hashlib.sha256(pd.util.hash_pandas_object(x, index=True).to_numpy().tobytes()).hexdigest()]
    return ["obj", type(x).__qualname__]


def digest(x) -> str:
    return hashlib.sha256(json.dumps(canon(x), sort_keys=True).encode("utf-8")).hexdigest()


# ------------------------------------------------------------------------------------------------ noop


def _route_race():
    """`tests/survey_route_child.py check_race`'s run: the one-component toy route through `route_simulate`."""
    import importlib.util

    import score_fv3_grid as gf
    import zero_edge_decomposition as zd

    import survey_route_world as RW
    from extended import search_space as SS
    from extended import survey_route as SR
    from extended import triggers as T
    from propedge.campaign.risk_policy import RiskPolicy

    spec = importlib.util.spec_from_file_location("early_look_for_table_noop", ROOT / "scripts" / "early_look.py")
    el = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = el
    spec.loader.exec_module(el)
    bars = RW.bars()
    hist = T.History.from_bars(bars)
    cal = RW.fake_sources(bars)
    sp = RW.space()
    w = 1.5
    d = RW.with_slot(sp, RW.base_point(sp), "ny_am.0", T1="rl3", T4=None, T5=SS.TICKET, first=30, last=120,
                     S1=0.2, S2=w)
    rt = SR.route(sp, d, side_rules=RW.SIDE_RULES, source_params={"rl3": RW.RL3_PARAMS})
    one = SR.build(rt, hist, **RW.build_kw(hist, cal))
    days = list(hist.days)
    keys = [1.0, w]
    blocks, _ = gf.gate_blocks(zd.pad(one.trades, keys), days, RW.TICK_VALUE, keys, require_sides=True,
                               require_exits=True)
    facts = SR.facts(one, days, tick_value=RW.TICK_VALUE)
    args = el.toy_args()
    proto = dataclasses.replace(args["draws"]["protocol"], combine_rr=w, funded_rr=w)
    args["draws"]["protocol"] = proto
    args["path"]["risk_policy"] = RiskPolicy.from_protocol(proto, with_rr=True)
    first = min(facts)[0]
    start, horizon = max(0, first - 1), len(days) - max(0, first - 1)
    run = dict(seed=RW.SEED_ROUTE_COINS, part=0, history=0, block_sessions=len(days), dates=days,
               calendar=frozenset(date.fromisoformat(x) for x in days))
    rec, acct = SR.route_simulate(one, list(blocks), args, facts, start, (0, 1, 2), horizon, **run)
    return {"table": [one.trades, one.aux, one.counts, one.rr_grid], "facts": facts, "rec": rec, "acct": acct}


def _runner_unit():
    import survey_runner_child as RC

    sp, rsp = RC.toy_space()
    prep = RC.prepared(sp, rsp)
    run, start = RC.unit(prep)
    return {"table": [prep.table.trades, prep.table.aux, prep.table.rr_grid], "facts": prep.facts,
            "report": prep.policy_report, "rec": run.records, "acct": run.accounting, "taken": run.taken,
            "start": start}


def _door():
    import combined_baseline_runner_identity as IDN
    import combined_runner_identity_child as CRI

    w, job, pr, starts = CRI.toy()
    seeds = tuple(int(c) for c in pr.seeds)
    return {"run_arm": IDN.run_arm(job, starts, seeds, world=w), "h4_way": CRI.h4_way(job, starts, seeds, world=w)}


def _screen():
    import survey_route_world as RW
    import survey_runner_child as RC
    from extended import survey_parts as SP
    from extended import survey_route as SR
    from extended import survey_screen as SCR

    sp, rsp = RC.toy_space()
    w = RC.world()
    d = RC.toy_design(sp)
    rt = SR.route(rsp, SP.expand(rsp, d), side_rules=RW.SIDE_RULES, source_params={"rl3": RW.RL3_PARAMS})
    table = SR.build(rt, w["hist"], cal=w["cal"], day_kinds=w["kinds"], news_windows=RC.NO_NEWS,
                     fee_for_stop=lambda s: RW.FEE, tick_value=RW.TICK_VALUE, market_entry_ticks=RW.ENTRY_TICKS)
    stops = table.aux["stop_ticks"].astype(float)
    band = (float(stops.min()), float(stops.max()))
    rep = SCR.route_report(table, ((str(RW.START), str(table.trades["date"].astype(str).max())),), band=band)
    prep = RC.prepared(sp, rsp)
    return {"keys": dict(rep.keys), "screen_hash": rep.trades_hash, "runner_hash": SCR.table_hash(prep.table),
            "route": [rt.design_id, dict(rt.provenance)]}


def section_noop() -> dict:
    out = {}
    for name, fn in (("route", _route_race), ("runner", _runner_unit), ("door", _door), ("screen", _screen)):
        out[name] = digest(fn())
    return {"ok": True, "digests": out}


# ------------------------------------------------------------------------------------------------ walker


SENTINEL = 100000.0         # the solve's room-sized ask (`config/state_solve_v1.yaml`, held equal by the test)
TABLE_ID = "q306d_toy_table"


def toy_table():
    """Every action kind of the solved tables, at three R: the evaluation abandoned low, room-sized at 2R between, a
    dollar ask at 3R near its start; the funded account no trade near its floor, a dollar ask at 1R, another at 2R,
    collect higher up; the paid phase a dollar ask at 1R. (A funded room-sized leaf is refused until tested: m-4.)"""
    from propedge.campaign.risk_policy import Leaf, Phase, RiskPolicy, Tiers

    combine = Tiers(on="balance", tiers=((-1e9, Leaf("combine abandon", 0.0, None, 0, True)),
                                         (-1400.0, Leaf("combine room 2R", SENTINEL, 2.0, 1)),
                                         (-300.0, Leaf("combine $700 3R", 700.0, 3.0, 1))))
    funded = Tiers(on="balance", tiers=((-1e9, Leaf("funded none", 250.0, 1.0, 0)),
                                        (-1700.0, Leaf("funded $400 1R", 400.0, 1.0, 1)),
                                        (-600.0, Leaf("funded $300 2R", 300.0, 2.0, 1)),
                                        (300.0, Leaf("funded collect $300", 300.0, None, 1, False, "collect"))))
    return RiskPolicy(id=TABLE_ID, root=Phase(combine=combine, funded=funded,
                                             paid=Leaf("paid $250 1R", 250.0, 1.0, 1)))


def toy_inputs() -> dict:
    """A state solve input dict (`state_solve_inputs.load_inputs`' form) for the toy: two rungs (stops 20 and 60 ticks
    at scale 1), each tier's cost a micro in cents unlike the engine's toy fee (so the solve's and the engine's costs
    differ and the test sees which one sized)."""
    from extended import state_solve_inputs as SI

    tiers = [n for n, _ in SI.tiers_of(__import__("extended.checkpoint_table", fromlist=["x"])._config())]
    cents = {n: (240.0 + 10 * i, 265.0 + 10 * i) for i, n in enumerate(tiers)}
    rrs = (1.0, 1.5, 2.0, 2.5, 3.0)
    return {"stop_ticks": (20, 60), "tick_scales": (1.0, 1.0), "shares": (0.5, 0.5), "rrs": rrs,
            "availability": tuple(tuple((r, 1.0) for r in rrs) for _ in range(2)), "cost_cents": cents}


def section_walker() -> dict:
    import survey_route_world as RW
    import survey_runner_child as RC
    from extended import checkpoint_table as CT
    from extended import survey_route as SR
    from extended import survey_runner as RN
    from extended import three_way_baseline as TB

    probs: list[str] = []
    sp, rsp = RC.toy_space()
    w = RC.world()
    job = RN.design_job(RC.toy_design(sp), rsp, base=RC.base(), side_rules=RW.SIDE_RULES,
                        source_params={"rl3": RW.RL3_PARAMS})
    from extended import state_solve as SS

    pol = toy_table()
    cfg = CT._config()
    spec = SS.spec_from_inputs(toy_inputs(), cfg)          # B-1: the solve's costs, as the solve builds them
    mode = CT.table_mode(pol, TABLE_ID, CT.costs_from_spec(spec, cfg, "toy inputs"))
    tj = CT.install(job, TABLE_ID, pol, mode)
    if tj.args[TB.TABLE_KEY] is not mode:
        probs.append("the installed job does not carry the mode")
    tiers = [n for n, _ in __import__("extended.state_solve_inputs", fromlist=["x"]).tiers_of(cfg)]
    by_tier = {n: row for n, row in zip(tiers, (spec.combine_costs,) + tuple(spec.funded_costs))}

    def rung_of(rpc: float) -> int:                        # the trade's rung: its dollars at the stop a micro nearest
        key = rpc / float(spec.tick_value)
        gaps = [abs(key - st * sc) for st, sc in zip(spec.stop_ticks, spec.tick_scales)]
        return gaps.index(min(gaps))
    prep = RN.prepare(tj, w["hist"], cal=w["cal"], day_kinds=w["kinds"], news_windows=RC.NO_NEWS,
                      fee_for_stop=lambda s: RW.FEE, tick_value=RW.TICK_VALUE, market_entry_ticks=RW.ENTRY_TICKS)
    grid = tuple(prep.table.table_rs)
    if grid != (1.0, 1.5, 2.0, 3.0):
        probs.append(f"the table's grid {grid}")
    if SR.masked_problems(prep.table):
        probs.append(f"masked: {SR.masked_problems(prep.table)[:3]}")
    if tj.route.design_id == job.route.design_id or SR.TABLE_PROV_KEY not in tj.route.provenance:
        probs.append("the table route's id or provenance does not name the table")
    sizing = prep.args["draws"]["sizing"]
    fee1_sched = None if sizing.fee_schedule is None else float(sizing.fee_dollars(1))
    worse = float(RN.ARMS[RN.POINT].worse_ticks)
    run, start = RC.unit(prep)
    rec, acct = run.records, run.accounting
    counts = {"booked": 0, "dollar": 0, "room_sized": 0, "collect": 0, "room_bites": 0, "collect_out": 0,
              "room_unsized": 0, "log_records": 0, "room_cost_differs": 0, "collect_cost_differs": 0}
    collect_laws: dict[str, int] = {}
    by_leaf: dict[str, int] = {}

    def costs(f, n, fee):
        d = n * f.tick_value
        x = worse * d
        return d, f.e_ticks * d + fee + x, f.xt_ticks * d + x, f.xs_ticks * d + x, f.xf_ticks * d + x


    for lane, (lg, path) in enumerate(zip(rec.logs, rec.paths)):
        for r in lg:
            counts["log_records"] += 1
            law = r.get("law")
            if law == TB.TABLE_COLLECT_OUT:
                counts["collect_out"] += 1
                continue
            if law == TB.TABLE_ROOM_UNSIZED:
                counts["room_unsized"] += 1
                continue
            if r.get("R") is None or float(r["R"]) not in grid:
                probs.append(f"lane {lane} record {r.get('i')},{r.get('j')} at R {r.get('R')!r} off the grid")
            f = prep.facts[(int(r["i"]), int(r["j"]))]
            if r.get("collect"):
                collect_laws[str(law)] = collect_laws.get(str(law), 0) + 1
                n = int(round(float(r["d"]) / f.tick_value))
                d, e, xt, xs, xf = costs(f, n, float(r["fee"]))
                k = rung_of(float(f.stop_ticks) * f.tick_value)
                tier = str(r.get("table_tier"))
                if tier not in by_tier or tier == "combine" or int(r.get("table_rung", -1)) != k + 1:
                    probs.append(f"collect ({r['i']},{r['j']}): rung/tier {r.get('table_rung')}/{tier}, the solve's "
                                 f"rung {k + 1}")
                    continue
                ct = n * by_tier[tier][k].target_side             # the solve's target side: the solve's Cost
                if abs(float(r["collect_ct"]) - ct) > 1e-9 or abs(float(r["collect_ct_engine"]) - (e + xt)) > 1e-9:
                    probs.append(f"collect ({r['i']},{r['j']}): costs {r['collect_ct']}/{r['collect_ct_engine']}, "
                                 f"the solve's {ct} and the engine's {e + xt}")
                g_solve = max(math.ceil((float(r["need"]) + ct) / d - 1e-9), 1)
                cb = TB.table_collect(float(r["need"]), d, e, xt, xs, xf, float(r["room"]), int(f.stop_ticks),
                                      mode.r_max, ct)
                want_R = min(R for R in mode.rs if TB.target_ticks(R, f.stop_ticks) >= cb["g"])
                counts["collect_cost_differs"] += int(abs(ct - (e + xt)) > 1e-9)
                if cb["g"] != g_solve:
                    probs.append(f"collect ({r['i']},{r['j']}): the bracket's g {cb['g']}, the solve's {g_solve}")
                if float(r["G"]) != float(cb["g"]) or float(r["R"]) != want_R:
                    probs.append(f"collect ({r['i']},{r['j']}): G {r['G']} R {r['R']}, the solve's g {cb['g']} at "
                                 f"R {want_R}")
                if law == "race":
                    if abs(float(r["p"]) - float(cb["p"])) > 1e-12 or not (
                            abs(float(r["out"]) - float(cb["win"])) <= 1e-9 or
                            abs(float(r["out"]) - float(cb["loss"])) <= 1e-9):
                        probs.append(f"collect ({r['i']},{r['j']}): p {r['p']} out {r['out']}, the solve's {cb}")
                    if not float(r["out"]) >= -float(r["room"]) - 1e-9:
                        probs.append(f"collect ({r['i']},{r['j']}): booked past the floor")
                    if float(r["out"]) > 0 and (abs(float(r["out"]) - (-e + cb["g"] * d - xt)) > 1e-9
                                                or cb["g"] * d < float(r["need"]) + ct - 1e-9):
                        probs.append(f"collect ({r['i']},{r['j']}): a win not g d less the engine's costs, or a "
                                     "target short of the shortfall at the solve's cost")
        booked = [r for r in lg if math.isfinite(float(r.get("out", math.nan)))]
        trades = list(getattr(path, "trades", None) or [])
        if len(booked) != len(trades):
            probs.append(f"lane {lane}: {len(booked)} booked race rows, {len(trades)} ledger trades")
            continue
        for r, t in zip(booked, trades):
            counts["booked"] += 1
            leaf = str(t.get("regime", "")).split(" / ")[-1]
            by_leaf[leaf] = by_leaf.get(leaf, 0) + 1
            src = t.get("policy_source")
            prr, prisk = t.get("policy_rr"), float(t.get("policy_risk"))
            if (str(t["kind"]), int(t["index"])) != tuple(r.get("acct") or ()):
                probs.append(f"lane {lane}: a ledger trade is not its race row's account")
                continue
            f = prep.facts[(int(r["i"]), int(r["j"]))]
            n = int(t["contracts"])
            rpc = float(t["risk_per_contract"])
            if src == "collect":
                counts["collect"] += 1
                if not r.get("collect"):
                    probs.append(f"{leaf}: a collect decision raced as a strategy trade")
                cap = t.get("cap_micros")
                tier = str(r.get("table_tier"))
                if cap is None or next((c for n_, c in zip(tiers, [spec.combine_cap] + [c for _, c in spec.funded_caps])
                                        if n_ == tier), None) != int(cap):
                    probs.append(f"{leaf}: the tier {tier} is not the draw's cap {cap}")
            elif prr is None or abs(float(t["race_R"]) - float(prr)) > 1e-12:
                probs.append(f"{leaf}: raced at R {t.get('race_R')}, the leaf's {prr}")
            room = float(t["room"])
            cap = t.get("cap_micros")
            if abs(prisk - SENTINEL) <= 1e-9 * SENTINEL:
                counts["room_sized"] += 1
                eng = min(int(cap) if cap is not None else 10 ** 9, int(math.floor(SENTINEL / rpc)))
                if sizing.room_capped(str(t["kind"])):
                    eng = min(eng, int(math.floor(max(room, 0.0) / rpc + 1e-9)))
                k = rung_of(rpc)
                unit = spec.combine_costs[k].stop_side             # the solve's stop side: its Cost, never the fee
                want = min(eng, int(SS.n_room(np.array([room]), rpc + unit)[0]))
                if n != want or int(t.get("contracts_engine", -1)) != eng:
                    probs.append(f"{leaf}: {n} micros (engine {t.get('contracts_engine')}), the solve's {want} "
                                 f"(engine's {eng})")
                if abs(float(r.get("table_unit_cost", math.nan)) - unit) > 1e-12 or int(r.get("table_rung", -1)) != \
                        k + 1 or str(r.get("table_tier")) != "combine":
                    probs.append(f"{leaf}: the logged cost {r.get('table_unit_cost')} at rung {r.get('table_rung')} "
                                 f"{r.get('table_tier')}, the solve's {unit} at rung {k + 1}")
                counts["room_bites"] += int(want < eng)
                counts["room_cost_differs"] += int(abs(float(r.get("table_unit_cost_engine", unit)) - unit) > 1e-9)
            else:
                counts["dollar"] += int(src != "collect")
                want = min(int(cap) if cap is not None else 10 ** 9, int(math.floor(prisk / rpc)))
                if sizing.room_capped(str(t["kind"])):
                    want = min(want, int(math.floor(max(room, 0.0) / rpc + 1e-9)))
                if n != want:
                    probs.append(f"{leaf}: {n} micros, the engine's floor sizing {want}")
    recon = acct["reconciled"]
    report = prep.policy_report
    if sorted(report.get("collect", [])) != ["funded collect $300"]:
        probs.append(f"the policy report's collect leaves {report.get('collect')}")
    for k in ("booked", "dollar", "room_sized", "collect"):
        if counts[k] <= 0:
            probs.append(f"vacuous: no {k} trade")
    # no table: the same design job refuses the table's policy (the walker's own one-w check), unchanged
    nt = dataclasses.replace(job, args={**job.args, "path": {**job.args["path"], "risk_policy": pol}})
    try:
        RN.prepare(nt, w["hist"], cal=w["cal"], day_kinds=w["kinds"], news_windows=RC.NO_NEWS,
                   fee_for_stop=lambda s: RW.FEE, tick_value=RW.TICK_VALUE, market_entry_ticks=RW.ENTRY_TICKS)
        probs.append("without the table mode the walker admitted the table")
        no_table = "admitted"
    except SR.RouteRefused as e:
        no_table = str(e)[:120]
    # a route under the table with a job missing its race mode, and the reverse: refused
    halves = {}
    for name, a in (("route_only", {k: v for k, v in prep.args.items() if k != TB.TABLE_KEY}),):
        try:
            SR.route_simulate(prep.table, prep.blocks, a, prep.facts, start, [0], 5, dates=list(prep.dates),
                              levers=prep.job.levers, seed=RC.coin_seed(), part=RC.SVS.PARTS["SV-T"], history=0,
                              block_sessions=len(prep.dates), min_rpc=float(prep.job.min_rpc))
            halves[name] = "admitted"
        except SR.RouteRefused as e:
            halves[name] = "refused" if "come together" in str(e) else str(e)[:120]
    if halves != {"route_only": "refused"}:
        probs.append(f"the halves: {halves}")
    return {"ok": not probs, "problems": probs[:20], "counts": counts, "by_leaf": dict(sorted(by_leaf.items())),
            "collect_laws": dict(sorted(collect_laws.items())),
            "grid": list(grid), "reconciled": recon, "no_table": no_table, "halves": halves,
            "mode": {"sentinel": mode.sentinel, "r_max": mode.r_max}}


def v1b_table(config: str = "state_solve_v1b.yaml"):
    """Q-306f: a table exported under config/state_solve_v1b.yaml's rule -- a tiny solve (`state_solve.run_cell`, the
    synthetic rungs and menus of `tests/state_solve_synthetic.py`'s `tiny_problem`, sixty sessions, a $3,000 funded
    cap, rent 5: at a $1,000 cap the fresh Combine abandons and nothing trades) exported with
    `export.absorbing_no_trade: best_action` -- its rule's counts, and the class the rule gave the no-trade band an
    engine state falls in (`classify`: the vendored projection's key arithmetic, `state_policy.project` near :1231-1236
    and `export_policy`'s extras near :1342-1347; "trades" for a band the export trades in). `config`: v1c's
    (E-448, `export.kept_no_legal: close`) for the same solve under the close; the control drops both keys. No
    randomness."""
    from extended import state_solve as SS
    from propedge.campaign.payout_method import rules_for_method

    cfg = SS.config(ROOT / "config" / config)
    cfg["horizon_days"] = 60
    cfg["funded"]["balance_cap"] = 3000.0
    cfg["combine_menu"]["risks"] = [500, 1500, 3000]
    cfg["combine_menu"]["rrs"] = [1.0, 2.0, 3.0]
    cfg["funded_menu"]["risks"] = [250, 2000]
    cfg["funded_menu"]["rrs"] = [1.0, 3.0]
    cfg["float32"] = False
    c = SS.Cost(1.37, 1.87)
    ladder = ((0.0, 20), (1500.0, 30), (2000.0, 50))
    av = (((1.0, 0.8), (1.5, 0.75), (2.0, 0.7), (2.5, 0.65), (3.0, 0.6)),
          ((1.0, 0.9), (1.5, 0.8), (2.0, 0.75), (2.5, 0.6), (3.0, 0.5)))
    spec = SS.RungSpec(stop_ticks=(61, 147), shares=(0.4, 0.6), tick_value=0.5, combine_cap=50, funded_caps=ladder,
                       rrs=(1.0, 1.5, 2.0, 2.5, 3.0), combine_costs=(c, c),
                       funded_costs=tuple((c, SS.Cost(c.target_side * 0.5, c.stop_side * 0.5)) for _ in ladder),
                       availability=av)
    prob = SS.problem(cfg, rules_for_method("aeropay"), spec)
    objs = SS.run_cell(prob, 5.0, tie_break=True)
    pol, info, _, _ = SS.export(prob, objs, CT_TID)
    tally = info["absorbing"]
    f = objs[0]
    ex = cfg["export"]
    bal, cush, ver = float(ex["balance_band"]), float(ex["cushion_band"]), int(ex["version"])

    def classify(st: dict) -> str:
        from propedge.campaign import state_policy as sp

        ph, B, C = st["phase"], float(st["balance"]), float(st["cushion"])
        bb = math.floor(B / bal) * bal
        if ph == "funded" and ver >= 9 and B > 1e-9 and bb == 0.0:
            bb = sp.START_SPLIT
        key = [float(bb), float(min(math.floor(C / cush) * cush, f.rules.mll))]
        if ph != "combine" and ver >= 7:
            key += [float(st["request_day"]), float(min(int(st["win_days"]), f.nW - 1))]
            if ph == "paid":
                key.append(float(sp.line_gap_band(np.array([float(st["line_gap"])]))[0]))
        return tally[ph]["classes"].get(tuple(key), "trades")

    cfg0 = {**cfg, "export": {k: v for k, v in ex.items() if k not in ("absorbing_no_trade", "kept_no_legal")}}
    vendored, _, _, _ = SS.export(dataclasses.replace(prob, cfg=cfg0), objs, CT_TID)   # the control: no rule
    return pol, tally, classify, vendored


CT_TID = "state_solve_a14_off_set1"


def section_checkpoint_v1b() -> dict:
    """Q-306f: the checkpoint's own path (as `section_checkpoint`) under a table exported by the v1b rule
    (`v1b_table`): no account held to the journey's end at a no-trade leaf (`table_idle`) except at a band the rule
    kept for want of a legal action (`kept_no_legal`, the rule's one counted exception; each held account's band
    classed and returned), the five-account cap held (`zombies`), every trade matched; and the control, the same
    table exported without the rule, holds at least one account to the end at a band the rule replaces (not
    vacuous)."""
    pol, tally, classify, vendored = v1b_table()
    ctl = section_checkpoint(vendored)                         # the control: the same table exported without the rule
    ctl_held = [dict(h, cls=classify(h["state"])) for x in ctl.get("table_match", {}).values()
                for h in x.get("idle", {}).get("held", [])]
    got = section_checkpoint(pol)
    got["control_held"] = [{"account": h["account"], "sessions": h["sessions"], "class": h["cls"]} for h in ctl_held]
    if not any(h["cls"] == "replaced" for h in ctl_held):
        got["problems"].append(f"the control (no rule) holds no account at a band the rule replaces: {ctl_held} "
                               "(the check is vacuous)")
    got["absorbing"] = {k: {x: v[x] for x in ("no_trade_bands", "replaced", "kept_no_legal", "mixed",
                                               "not_absorbing")} for k, v in tally.items()}
    for jn, x in got.get("table_match", {}).items():
        for h in x.get("idle", {}).get("held", []):          # each account held to the end at a no-trade leaf
            h["class"] = classify(h["state"])
            if h["class"] != "kept_no_legal":                  # the rule's one counted exception (no legal action)
                got["problems"].append(f"{jn}: {h['account']} held to the end at a no-trade leaf of a band classed "
                                       f"{h['class']} under the v1b rule ({h['sessions']} sessions)")
    got["ok"] = not got["problems"]
    return got


def section_checkpoint(table: Any = None) -> dict:
    """m-8: the table on the checkpoint's own path, end to end, before any heavy run -- the checkpoint's runner
    (`checkpoint_table.table_runner_class`: `CombinedRunner` with Q-304's conventions, M3 and the regime scale, A14 off)
    on the toy world (`survey_reading_child`'s synthetic bars), the toy table installed on the toy design through a
    synthetic state solve result and its input file (`tests/test_checkpoint_table.write_solve`: loaded, hashed and
    costed as the real run does, `checkpoint_table.load` / `table_costs` / `table_mode`), the journeys exported
    (`combined_checkpoint.journey_files`, the table's notes), written with the manifest's table block into a temporary
    Studio folder and audited (`checkpoint_audit.audit_export`): `table_match` exact on every trade."""
    import tempfile

    import combined_part2_child as P2
    import survey_reading_child as RDC
    import test_checkpoint_table as TCT
    from extended import checkpoint_audit as CA
    from extended import checkpoint_seeds as CKS
    from extended import checkpoint_table as CT
    from extended import combined_checkpoint as CK
    from extended import combined_seeds as CSS
    from extended import combined_survey as CV
    from extended import studio_export as SE
    from extended import survey_parts as SP
    from extended import survey_reading as RD
    from extended import survey_runner as RN
    from extended import three_way_baseline as TB

    probs: list[str] = []
    out: dict = {}
    tid = CT.table_id("off", 1)
    pol = dataclasses.replace(toy_table() if table is None else table, id=tid)
    w = RDC.world()
    sp = RDC._W["sp"]
    d = RDC.RW.with_slot(sp, RDC.toy(sp, ny_am=False), "london.0", S1=float(sp.dim("london.0.S1").hi))
    sched = SP.make_schedule()(d)
    rid = CV.cell_id(CK.first_cell(CV.load_spec((ROOT / "prereg" / "DRAFT_F-XX_combined_survey.md").read_bytes())))
    name = CK.export_name(rid)
    with tempfile.TemporaryDirectory(prefix="q306d_m8_") as tmp:
        tmp = Path(tmp)
        csv = TCT.write_solve(tmp / "solve", {tid: pol})
        t = CT.load(csv)
        mode = CT.table_mode(pol, tid, CT.table_costs(t, 1))
        rule, m3 = P2._news()
        rn = CT.table_runner_class()(coin_role=CKS.COIN_ROLE, side_rules=RN.SIDE_RULES, source_params=RDC.PARAMS,
                                     news_rule=rule, m3=m3, rule_bundles=P2._toy_bundles(w), table_id=tid,
                                     table_policy=pol, design=dict(sched["design"]), table_mode=mode)
        rn.world = dataclasses.replace(w, coin_role=CSS.TESTS_ROLE, coin_source=CKS.world_coin)
        prep = RD.prepared(rn, sched)
        CT.check_installed(prep, mode, tid)                    # m-14, at the source
        out["conventions"] = {"regime": prep.args.get(CK.REGIME_KEY) is not None,
                              "q304": prep.args.get(CK.Q304_KEY) is not None,
                              "m3": prep.args.get("m3") is not None}
        if not all(out["conventions"].values()):
            probs.append(f"the checkpoint path's job lacks Q-304's conventions or the regime scale: {out['conventions']}")
        prot = P2._light(rn.world)
        starts = RD.starts_of(rn.world.dates, prot)
        keys = [(int(x.index), int(c)) for x in starts for c in prot.seeds]
        files, journeys = CK.journey_files(rn, sched, CK.draw(keys, name), starts, name, n=2)
        files[CK.EXPORT_MANIFEST] = CK.export_manifest(rid, name, "screen", files, journeys, regime=True,
                                                       conventions=True)
        em = json.loads(files[CK.EXPORT_MANIFEST])
        em[CT.BLOCK_KEY] = CT.manifest_block(t, tid, pol, a14="off", dial=1, verdict=CT.walker_verdict(pol), mode=mode)
        files[CK.EXPORT_MANIFEST] = json.dumps(em, indent=1) + "\n"
        files["README.txt"] = f"Design {rid}; Q-306d m-8 toy export (synthetic bars).\n"
        folder = SE.write_export(tmp / "studio", files)
        a = CA.audit_export(folder, void=None, table=csv)
        tm = {}
        for jn, jj in a["journeys"].items():
            c = next((x for x in jj["checks"] if x["key"] == "table_match"), None)
            if c is None:
                probs.append(f"{jn}: no table_match row")
                continue
            tm[jn] = {"status": c["status"], **{k: c["counts"].get(k) for k in
                                                 ("trades", "matched", "differ", "rescaled_by_8", "unknown_state",
                                                  "by_leaf_kind")}, "examples": c["examples"][:3]}
            if c["counts"]["differ"] or c["counts"]["unknown_state"] or c["status"] == "FAIL":
                probs.append(f"{jn}: table_match {c['status']}: {c['summary']} {c['examples'][:3]}")
            ci = next((x for x in jj["checks"] if x["key"] == "table_idle"), None)   # Q-306e: the non-trades too
            if ci is None or ci["status"] == "FAIL":
                probs.append(f"{jn}: table_idle {None if ci is None else ci['status']}: "
                             f"{None if ci is None else (ci['summary'], ci['examples'][:3])}")
            if ci is not None:                                 # B-2: recorded whatever its status
                tm[jn]["idle"] = {"status": ci["status"], **{k: ci["counts"][k] for k in (
                    "held_at_abandon_leaf", "traded_at_abandon_leaf", "dry_at_trading_leaf", "dry_untraded",
                    "held_to_end_at_no_trade", "abandons_inferred", "untraded_funded", "untraded_by_leaf", "by_reason")},
                    "held": ci["detail"].get("held", []), "dry": ci["detail"].get("dry", [])}
            cz = next(x for x in jj["checks"] if x["key"] == "zombies")             # the live accounts within the cap
            if cz["counts"]["sessions_over_cap"]:
                probs.append(f"{jn}: zombies {cz['summary']}")
            tm[jn]["live_max"], tm[jn]["cap"] = cz["counts"]["live_max"], cz["counts"]["cap"]
        out["table_match"] = tm
        if not tm or not sum(int(x["trades"] or 0) for x in tm.values()):
            probs.append("no trade audited (vacuous)")
        for kind in (("dollar", "room_sized", "collect") if table is None else ()):   # every kind, not vacuous
            if not any((x.get("by_leaf_kind") or {}).get(kind) for x in tm.values()):
                probs.append(f"no {kind} trade on the checkpoint path (vacuous)")
        if TB.TABLE_KEY not in prep.args:
            probs.append("the prepared job carries no table mode")
    return {"ok": not probs, "problems": probs[:20], **out}


def section_checkpoint_v1c() -> dict:
    """E-448: m-8's path under the same tiny solve's table exported by config/state_solve_v1c.yaml (v1b plus
    `export.kept_no_legal: close`): no account held to the journey's end at a no-trade leaf at all, no trade at an
    abandon leaf, the five-account cap held, every trade matched; and the control (no rule) still holds accounts to
    the end (not vacuous)."""
    pol, tally, classify, vendored = v1b_table("state_solve_v1c.yaml")
    ctl = section_checkpoint(vendored)
    got = section_checkpoint(pol)
    got["control_held"] = [{"account": h["account"], "sessions": h["sessions"], "class": classify(h["state"])}
                           for x in ctl.get("table_match", {}).values() for h in x.get("idle", {}).get("held", [])]
    if not got["control_held"]:
        got["problems"].append("the control (no rule) holds no account to the end (the check is vacuous)")
    got["absorbing"] = {k: {x: v[x] for x in ("no_trade_bands", "replaced", "kept_no_legal", "closed", "mixed",
                                               "not_absorbing")} for k, v in tally.items()}
    for jn, x in got.get("table_match", {}).items():
        for h in x.get("idle", {}).get("held", []):
            got["problems"].append(f"{jn}: {h['account']} held to the end at a no-trade leaf of a band classed "
                                   f"{classify(h['state'])} under the v1c close ({h['sessions']} sessions)")
    got["ok"] = not got["problems"]
    return got


SECTIONS = {"noop": section_noop, "walker": section_walker, "checkpoint": section_checkpoint,
            "checkpoint_v1b": section_checkpoint_v1b, "checkpoint_v1c": section_checkpoint_v1c}


def main(argv: list[str]) -> int:
    if len(argv) != 1 or argv[0] not in SECTIONS:
        raise SystemExit(f"usage: table_mode_child.py {' | '.join(SECTIONS)}")
    try:
        out = SECTIONS[argv[0]]()
    except Exception as e:                                        # noqa: BLE001 -- reported, never hidden
        out = {"ok": False, "error": f"{type(e).__name__}: {e}", "trace": traceback.format_exc()[-3000:]}
    print(json.dumps(out, default=str))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
