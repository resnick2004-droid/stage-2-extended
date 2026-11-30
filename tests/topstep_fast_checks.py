"""Q-237 step (a): the vectorised prototype (`extended/topstep_fast.py`) against TB (`extended/three_way_baseline.py`,
outcome "race") lane for lane on the synthetic Topstep fixtures (`tests/topstep_fast_fixture.py`). Its own process
(both import the vendored engine); prints one JSON line, read by `tests/test_topstep_fast.py` and by
`scripts/topstep_fast_bench.py`. No bar, no result.

Compared per lane at tolerance zero (floats equal, NaN equal to NaN): the cash series and the trades of every day;
the path's totals (`topstep_fast.PATH_FIELDS`); every Combine's record (purchase, resolution, pass and fail days, days,
trades, balance, floor, subscriptions, out of room, abandoned); every funded account's (activation, end, breach,
days, trades, balance, floor, payouts -- their days and cash --, gross, cash, abandoned, its Combine, the secured
balance); and every trade the race booked or refused (block day, trade, account, room, P&L, law, exit). A lane that
differs is attributed to the branch of its first difference.

    python tests/topstep_fast_checks.py compare <variant> <start> <horizon> <lanes>
    python tests/topstep_fast_checks.py mutants
"""
from __future__ import annotations

import dataclasses
import json
import math
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tests"))

from extended import use_vendored_stage2  # noqa: E402

use_vendored_stage2()

import numpy as np  # noqa: E402

import topstep_fast_fixture as FX  # noqa: E402
from extended import three_way_baseline as TB  # noqa: E402
from extended import three_way_journey as J  # noqa: E402
from extended import topstep_fast as TF2  # noqa: E402

C_FIELDS = tuple(k for k in TF2._C_FIELDS)
F_FIELDS = tuple(k for k in TF2._F_FIELDS if k != "credited")
LAW_OF = {"race": "race", "walk": "walk", "move": "move", "fill_fail": "fill_fail", "day_end": "day_end",
          "missed": "missed"}


def _num(v):
    if isinstance(v, (bool, np.bool_)):
        return bool(v)
    if isinstance(v, (int, np.integer)):
        return int(v)
    if isinstance(v, (float, np.floating)):
        return float(v)
    return v


def tb_lane(path, rows) -> dict:
    """TB's lane in the fast path's summary form (`topstep_fast.simulate`'s `lanes[j]`)."""
    p = path.path
    tot = {k: _num(getattr(p, k)) for k in TF2.PATH_FIELDS}
    combs = [{k: _num(getattr(c, k)) for k in C_FIELDS} for c in path.combines]
    funds = []
    for a in path.funded:
        d = {k: _num(getattr(a, k)) for k in F_FIELDS}
        d["payout_days"] = tuple(int(x) for x in a.payout_days)
        d["payout_cash"] = tuple(float(x) for x in a.payout_cash)
        funds.append(d)
    trades = sorted((int(r["i"]), int(r["j"]), 0 if r["acct"][0] == "combine" else 1, int(r["acct"][1]),
                     float(r["room"]), float(r["out"]), str(r["law"]), int(r.get("exit", 0) or 0)) for r in rows)
    return {"cash": np.asarray(p.cash_series, float), "trades_by_day": np.asarray(p.trades_by_day, np.int64),
            "path": tot, "combines": combs, "funded": funds, "trades": trades}


def _eq(a, b) -> bool:
    if isinstance(a, float) or isinstance(b, float):
        if a is None or b is None:
            return a is b
        fa, fb = float(a), float(b)
        return (math.isnan(fa) and math.isnan(fb)) or fa == fb
    if isinstance(a, tuple) and isinstance(b, tuple):
        return len(a) == len(b) and all(_eq(x, y) for x, y in zip(a, b))
    return a == b


def first_difference(mine: dict, theirs: dict) -> tuple[str, str] | None:
    """(the branch, a description) of the first difference, or None: the trades first (in block-day order), then the
    accounts, the path's totals, the cash."""
    tm, tt = mine.get("trades", []), theirs["trades"]
    for a, b in zip(tm, tt):
        if not all(_eq(x, y) for x, y in zip(a, b)):
            return f"trade law {b[6]}" + (f" exit {b[7]}" if b[6] in ("race", "walk", "move") else ""), \
                f"mine {a} theirs {b}"
    if len(tm) != len(tt):
        k = min(len(tm), len(tt))
        nxt = (tt[k] if len(tt) > k else tm[k])
        return "trade set (routing or sizing)", f"mine {len(tm)} rows theirs {len(tt)}; next {nxt}"
    for what, fields in (("combines", C_FIELDS), ("funded", F_FIELDS + ("payout_days", "payout_cash"))):
        if len(mine[what]) != len(theirs[what]):
            return f"{what} count", f"mine {len(mine[what])} theirs {len(theirs[what])}"
        for x, y in zip(mine[what], theirs[what]):
            for k in fields:
                if not _eq(x[k], y[k]):
                    return f"{what}.{k}", f"index {y['index']}: mine {x[k]} theirs {y[k]}"
    for k in TF2.PATH_FIELDS:
        if not _eq(mine["path"][k], theirs["path"][k]):
            return f"path.{k}", f"mine {mine['path'][k]} theirs {theirs['path'][k]}"
    if not np.array_equal(mine["trades_by_day"], theirs["trades_by_day"]):
        return "trades_by_day", ""
    a, b = mine["cash"], theirs["cash"]
    if a.shape != b.shape or not np.array_equal(a, b):
        k = int(np.flatnonzero(a != b)[0]) if a.shape == b.shape else -1
        return "cash", f"day {k}: mine {a[k] if k >= 0 else a.shape} theirs {b[k] if k >= 0 else b.shape}"
    return None


def derived_branches(lane_list: list) -> dict:
    """The branches countable from a lane's summary alone, the same for both paths: trades by law and exit, and the
    accounts' terminal states and events."""
    out: dict = {}

    def add(k, v=1):
        if v:
            out[k] = out.get(k, 0) + int(v)

    for ln in lane_list:
        for r in ln["trades"]:
            add(f"trade {r[6]}" + (f" exit {r[7]}" if r[6] in ("race", "walk", "move") else ""))
        for c in ln["combines"]:
            add("combine purchased")
            add("combine passed", c["passed"])
            add("combine breached", c["failed"] and not c["out_of_room"])
            add("combine out of room", c["out_of_room"])
            add("combine abandoned by the policy", c["abandoned_by_policy"])
            add("combine abandoned at a rebill", c["abandoned"] and not c["abandoned_by_policy"])
            add("combine unresolved", c["unresolved"])
            add("combine rebills", c["subscriptions_paid"] - 1)
            add("combine still running at the end", c["resolved_on"] is None)
        for f in ln["funded"]:
            add("funded activated")
            add("funded breached", f["closed"] and not f["abandoned"])
            add("funded abandoned by the policy", f["abandoned"])
            add("funded payouts", f["n_payouts"])
            add("funded live at the end", f["ended_on"] is None)
        p = ln["path"]
        add("lanes with a pass waiting (peak queue > 0)", p["peak_queue_length"] > 0)
        add("passes on hold at the end", p["passes_on_hold_at_end"])
        add("payouts arrived (lanes with a first)", p["days_to_first_payout"] is not None)
        add("ruined lanes", p["ruined"])
    return dict(sorted(out.items()))


def run_tb(blocks, args, facts, start, lanes, horizon, chunk=32, arm=None):
    """TB's lanes (seed indices 0 .. lanes - 1) in chunks, each lane's path summarised and dropped. (summaries, s)."""
    out, sec = [], 0.0
    for a in range(0, lanes, chunk):
        ids = list(range(a, min(lanes, a + chunk)))
        t0 = time.perf_counter()
        rec = TB.simulate(blocks, args, facts, start, ids, horizon, seed=FX.SEED, part=FX.PART, history=0,
                          block_sessions=len(blocks), outcome="race", keep_paths=True, log=True,
                          arm=J.ArmSpec() if arm is None else arm)
        sec += time.perf_counter() - t0
        out.extend(tb_lane(p, lg) for p, lg in zip(rec.paths, rec.logs))
    return out, sec


#: the arms beside the base reading (`three_way_journey.ArmSpec`): the antithetic twin, P3's plant, measure 29's
#: worse fill, measure 28's missed share
ARMS = {"twin": J.ArmSpec(twin=True), "plant": J.ArmSpec(plant_eps=0.05), "worse": J.ArmSpec(worse_ticks=1),
        "missed": J.ArmSpec(missed_q=0.1)}


def compare(variant: str, start: int, horizon: int, lanes: int, *, tb_chunk: int = 32, rules=None,
            arm: str | None = None, kernel: str = "numpy") -> dict:
    blocks, args, facts = FX.job(variant)
    spec = J.ArmSpec() if arm is None else ARMS[arm]
    t0 = time.perf_counter()
    fast = TF2.simulate(blocks, args, facts, start, range(lanes), horizon, seed=FX.SEED, part=FX.PART, history=0,
                        log=True, rules=rules, arm=spec, kernel=kernel)
    fast_s = time.perf_counter() - t0
    theirs, tb_s = run_tb(blocks, args, facts, start, lanes, horizon, tb_chunk, arm=spec)
    by_branch: dict = {}
    examples: list = []
    diff_lanes = 0
    for j, (m, t) in enumerate(zip(fast.lanes, theirs)):
        d = first_difference(m, t)
        if d is not None:
            diff_lanes += 1
            by_branch[d[0]] = by_branch.get(d[0], 0) + 1
            if len(examples) < 6:
                examples.append({"lane": j, "branch": d[0], "detail": d[1]})
    tb_trades = sum(len(t["trades"]) for t in theirs)
    return {"variant": variant, "arm": arm, "kernel": kernel, "start": start, "horizon": horizon, "lanes": lanes,
            "diff_lanes": diff_lanes,
            "diff_by_branch": by_branch, "examples": examples,
            "branches_tb": derived_branches(theirs), "branches_fast": derived_branches(fast.lanes),
            "fired_fast": dict(sorted(fast.branches.items())),
            "tb_seconds": round(tb_s, 3), "fast_seconds": round(fast_s, 3), "fast_inner_seconds": round(fast.seconds, 3),
            "lane_sessions": lanes * horizon, "lane_trades_tb": tb_trades, "lane_trades_fast": fast.lane_trades,
            "timers_fast": {k: round(v, 3) for k, v in fast.timers.items()}}


#: the rule mutants (positive controls): each changes one ledger value the fast path reads; TB runs the true ledger
MUTANTS = {
    "trailing drawdown (mll)": lambda r: dataclasses.replace(r, mll=r.mll + 50.0),
    "profit target": lambda r: dataclasses.replace(r, profit_target=r.profit_target + 100.0),
    "consistency fraction": lambda r: dataclasses.replace(r, consistency_max_day_frac=r.consistency_max_day_frac - 0.05),
    "combine floor lock": lambda r: dataclasses.replace(r, combine_mll_lock_at=None),
    "funded floor start": lambda r: dataclasses.replace(r, xfa_mll_start=r.xfa_mll_start + 100.0),
    "funded floor lock": lambda r: dataclasses.replace(r, xfa_lock_at=r.xfa_lock_at + 100.0),
    "winning days": lambda r: dataclasses.replace(r, std_winning_days=r.std_winning_days + 1),
    "winning-day minimum": lambda r: dataclasses.replace(r, std_winning_day_min=r.std_winning_day_min + 25.0),
    "payout cap": lambda r: dataclasses.replace(r, std_cap=r.std_cap - 500.0),
    "payout share of balance": lambda r: dataclasses.replace(r, payout_max_frac_of_balance=0.4),
    "payout minimum": lambda r: dataclasses.replace(r, payout_min=r.payout_min + 400.0),
    "profit split": lambda r: dataclasses.replace(r, profit_split=r.profit_split - 0.1),
}


def mutants(variant: str = "base", start: int = 0, horizon: int = 126, lanes: int = 12) -> dict:
    blocks, args, facts = FX.job(variant)
    theirs, _ = run_tb(blocks, args, facts, start, lanes, horizon)
    out = {}
    for name, mk in MUTANTS.items():
        fast = TF2.simulate(blocks, args, facts, start, range(lanes), horizon, seed=FX.SEED, part=FX.PART, history=0,
                            log=True, rules=mk(args["path"]["rules"]))
        out[name] = sum(first_difference(m, t) is not None for m, t in zip(fast.lanes, theirs))
    return {"variant": variant, "lanes": lanes, "horizon": horizon, "caught": out}


def refusals() -> dict:
    """Each option outside the prototype's branches refuses (never runs partly)."""
    from propedge.campaign.lockstep import ConductModel

    blocks, args, facts = FX.job("base")

    def tries(mut) -> bool:
        a = {"draws": dict(args["draws"]), "path": dict(args["path"]), "seed": args["seed"]}
        mut(a)
        try:
            TF2.simulate(blocks, a, facts, 0, range(2), 5, seed=FX.SEED, part=FX.PART, history=0)
        except TF2.Refused:
            return True
        return False

    cases = {
        "resets": lambda a: a["path"].update(reset_failed_combines=True),
        "rtp": lambda a: a["path"].update(conduct=ConductModel(rtp=True, enforcement_p=0.0)),
        "denial": lambda a: a["path"].update(conduct=ConductModel(rtp=False, enforcement_p=0.25)),
        "focused trader": lambda a: a["path"].update(focused_trader=object()),
        "purchase budget": lambda a: a["path"].update(purchase_budget=(3, 20)),
        "wallet stop": lambda a: a["path"].update(wallet_stop=1000.0),
        "account class": lambda a: a["path"].update(combine_account_cls=object),
        "cross-account": lambda a: a["draws"].update(cross_account=True),
        "routing rule": lambda a: a["draws"].update(routing_rule="random"),
        "no policy": lambda a: a["path"].update(risk_policy=None),
        "max attempts": lambda a: a["path"].update(max_attempts=3),
    }
    return {k: tries(f) for k, f in cases.items()}


def kernel_mutants(variant: str = "base", start: int = 0, horizon: int = 63, lanes: int = 12) -> dict:
    """Each defect compiled into the kernel (`topstep_kernel.MUTANTS`) changes some lane's path against TB."""
    from extended import topstep_kernel as KN

    blocks, args, facts = FX.job(variant)
    theirs, _ = run_tb(blocks, args, facts, start, lanes, horizon, arm=J.ArmSpec(twin=True))
    out = {}
    for m, name in KN.MUTANTS.items():
        fast = TF2.simulate(blocks, args, facts, start, range(lanes), horizon, seed=FX.SEED, part=FX.PART, history=0,
                            log=True, arm=J.ArmSpec(twin=True), kernel="numba", kernel_mutant=m)
        out[name] = sum(first_difference(a, b) is not None for a, b in zip(fast.lanes, theirs))
    return {"variant": variant, "lanes": lanes, "horizon": horizon, "differing_lanes": out}


def main(argv: list[str]) -> None:
    mode = argv[1] if len(argv) > 1 else "compare"
    if mode == "compare":
        variant = argv[2] if len(argv) > 2 else "base"
        start, horizon, lanes = (int(x) for x in (argv[3:6] if len(argv) > 5 else (0, 63, 16)))
        arm = argv[6] if len(argv) > 6 and argv[6] != "-" else None
        res = compare(variant, start, horizon, lanes, arm=arm, kernel=(argv[7] if len(argv) > 7 else "numpy"))
    elif mode == "mutants":
        res = mutants()
    elif mode == "refusals":
        res = refusals()
    elif mode == "kernel_mutants":
        res = kernel_mutants()
    else:
        raise SystemExit(f"unknown mode {mode!r}")
    print(json.dumps(res, default=str))


if __name__ == "__main__":
    main(sys.argv)
