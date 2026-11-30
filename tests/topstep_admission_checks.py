"""Q-237 step (b) (E-319 (2)(b), E-320 (3)): the admission checks of the vectorised Topstep path
(`extended/topstep_fast.py`) against TB (`extended/three_way_baseline.py`, outcome "race") on synthetic Topstep jobs.
Its own process (both paths import the vendored engine); prints one JSON line, read by
`tests/test_topstep_admission.py`. No bar, no result.

    python tests/topstep_admission_checks.py fixtures [kernel]   # the branch fixtures and the logic mutants
    python tests/topstep_admission_checks.py coverage            # the coverage table against the vendored signatures
    python tests/topstep_admission_checks.py audit               # the standing sampled TB audit and its mutant

**TB's branch counts** are read from TB's side only: its records (`topstep_audit.tb_lane`, `derived_branches`), its
race log, and counters installed in this process around TB's own objects -- `three_way_baseline.RaceOver` replaced by
a subclass that reads each vendored draw's report (`last_trade`, its `stats`) after the call, and the vendored
`CombineAccount.trade_day` / `FundedAccount.trade_day` wrapped to read each account's state before and after its
session. Nothing vendored is edited and nothing the engine decides is changed: every wrapper calls the original and
only reads. Each count is compared with the fast path's own counter of the same branch (`TB_EQUAL`).
"""
from __future__ import annotations

import dataclasses
import inspect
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
from extended import topstep_audit as TA  # noqa: E402
from extended import topstep_coverage as COV  # noqa: E402
from extended import topstep_fast as TF2  # noqa: E402

EPS = 1e-6
ARMS = {"twin": J.ArmSpec(twin=True), "plant": J.ArmSpec(plant_eps=0.05), "worse": J.ArmSpec(worse_ticks=1),
        "missed": J.ArmSpec(missed_q=0.1)}

# ------------------------------------------------------------------------------------------------ TB's counters

CTR: dict = {}


def _add(name: str, k: int = 1) -> None:
    if k:
        CTR[name] = CTR.get(name, 0) + int(k)


class CountingRace(TB.RaceOver):
    """TB's RaceOver, unchanged, with its vendored draw's report read after each call."""

    def __call__(self, n, day, slot, cushion, **kw):
        inner = object.__getattribute__(self, "_inner")
        st = object.__getattribute__(self, "_state")
        stats = inner.stats
        before = (stats.no_outcome, stats.unsized, stats.stood_aside)
        ended = bool(st[2])
        out = super().__call__(n, day, slot, cushion, **kw)
        kind = inner.kind
        _add(f"{kind} no outcome at R", stats.no_outcome - before[0])
        _add(f"{kind} unsized", stats.unsized - before[1])
        _add(f"{kind} stood aside", stats.stood_aside - before[2])
        lt = inner.last_trade
        if lt and not lt.get("stood_aside") and lt.get("realised_risk") and int(lt.get("contracts") or 0) >= 1:
            _add(f"{kind} room capped", bool(lt.get("room_capped")))
            _add(f"{kind} sized at the tier's cap", bool(lt.get("at_cap")))
            if kind == "funded":
                rule = inner.rule
                first = int(math.floor(rule.headroom_frac * int(rule.ladder.minis[0]) * int(rule.ladder.micros_per_mini)))
                _add("funded sized above the first tier", int(lt["cap_micros"]) > first)
            if ended:
                _add(f"{kind} after the day ended (RaceOver)")
            elif "fee" in lt and lt["fee"] is not None:
                _add("fee at size with a mini", int(lt["contracts"]) // 10 > 0)
        v = float(np.asarray(out)[0])
        if math.isfinite(v) and v < -float(np.asarray(cushion)[0]):
            _add(f"{kind} liquidated at the floor")
        return out


def install() -> None:
    from propedge.campaign import lockstep as LS

    TB.RaceOver = CountingRace
    if getattr(LS.CombineAccount.trade_day, "_q237", False):
        return
    c_orig, f_orig = LS.CombineAccount.trade_day, LS.FundedAccount.trade_day

    def c_day(self, rules, policy, rel_day, calendar_day, *a, **kw):
        F0, failed0, passed0 = self.F, self.failed, self.passed
        out = c_orig(self, rules, policy, rel_day, calendar_day, *a, **kw)
        if self.failed and not failed0 and not self.out_of_room:
            _add("combine breach")
        if not self.failed:
            if rules.combine_mll_lock_at is not None:
                _add("combine floor at its lock", max(F0, self.B - rules.mll) > rules.combine_mll_lock_at)
            if self.passed and not passed0:
                _add("combine pass")
                _add("combine pass at a raised target (consistency)", self.last_target > rules.profit_target + EPS)
        return out

    def f_day(self, rules, policy, cap, rel_day, calendar_day, *a, **kw):
        F0, closed0, req0, ended0 = self.F, self.closed, self.request_day_next, self.ended_on
        net = f_orig(self, rules, policy, cap, rel_day, calendar_day, *a, **kw)
        if self.closed and not closed0 and not self.abandoned:
            _add("funded breach")
        if self.closed:
            return net
        b_close = self.B + (self.last_request if net is not None else 0.0)
        _add("funded floor at its lock", max(F0, b_close - rules.mll) > rules.xfa_lock_at)
        _add("funded request day excluded", req0)
        _add("funded winning day", (not req0) and self.last_day_pnl >= rules.std_winning_day_min - EPS)
        _add("funded horizon end", ended0 is None and self.ended_on == calendar_day)
        _add("funded consistency share blocks the payout", self.last_cons_blocked)
        if policy.payout_path == "standard" and rules.require_profit_since_payout:
            _add("funded standard eligibility held by no profit since the payout",
                 self.win_days >= rules.std_winning_days and self.paid_once and not self.since_pay > EPS
                 and net is None)
        if self.last_eligible:
            _add("funded payout at its cap", rules.payout_max_frac_of_balance * b_close > cap)
            request = policy.payout_frac * min(rules.payout_max_frac_of_balance * b_close, cap)
            if policy.keep_balance > 0:
                _add("funded request held to the keep balance", max(b_close - policy.keep_balance, 0.0) < request)
            _add("funded eligible, request under the minimum", net is None)
        _add("funded payout", net is not None)
        return net

    c_day._q237 = True
    f_day._q237 = True
    LS.CombineAccount.trade_day = c_day
    LS.FundedAccount.trade_day = f_day


def derived_branches(lane_list: list) -> dict:
    """The branches countable from a lane's summary alone, the same function for both paths."""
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
        add("ruined lanes", p["ruined"])
    return dict(sorted(out.items()))


#: (TB's count, the fast path's counters summed): every branch whose count is compared
_SAME = ("combine no outcome at R", "funded no outcome at R", "combine unsized", "funded unsized",
         "combine stood aside", "funded stood aside", "combine room capped", "funded room capped",
         "combine sized at the tier's cap", "funded sized at the tier's cap", "funded sized above the first tier",
         "combine after the day ended (RaceOver)", "funded after the day ended (RaceOver)", "fee at size with a mini",
         "combine liquidated at the floor", "funded liquidated at the floor", "combine breach", "combine pass",
         "combine pass at a raised target (consistency)", "combine floor at its lock", "funded breach",
         "funded floor at its lock", "funded request day excluded", "funded winning day", "funded horizon end",
         "funded consistency share blocks the payout",
         "funded standard eligibility held by no profit since the payout", "funded payout at its cap",
         "funded request held to the keep balance", "funded eligible, request under the minimum", "funded payout",
         "payout arrived", "purchase refused: the budget alone")
TB_EQUAL: tuple = tuple((k, (k,)) for k in _SAME) + (
    ("combine out of room", ("combine out of room (session start)", "combine out of room (close)")),
    ("combine abandoned by the policy", ("combine abandoned by the policy (session start)",
                                         "combine abandoned by the policy (close)")),
    ("funded abandoned by the policy", ("funded abandoned by the policy (session start)",
                                        "funded abandoned by the policy (close)")),
    ("combine abandoned at a rebill", ("combine abandoned at a rebill",)),
    ("combine unresolved", ("combine unresolved (max days)",)),
    ("combine rebills", ("rebill",)),
    ("combine purchased", ("purchase",)),
    ("funded activated", ("activation",)),
    ("ruined lanes", ("ruin",)),
    ("ruin", ("ruin",)),
    ("rebill", ("rebill",)),
)


def run_tb(blocks, args, facts, spec) -> tuple[list, dict, float]:
    """TB's lanes for a fixture, their summaries, TB's branch counts (records, log and counters) and its seconds."""
    install()
    CTR.clear()
    arm = J.ArmSpec() if spec["arm"] is None else ARMS[spec["arm"]]
    t0 = time.perf_counter()
    rec = TB.simulate(blocks, args, facts, spec["start"], list(range(spec["lanes"])), spec["horizon"], seed=FX.SEED,
                      part=FX.PART, history=0, block_sessions=len(blocks), outcome="race", keep_paths=True, log=True,
                      arm=arm)
    sec = time.perf_counter() - t0
    lanes = [TA.tb_lane(p, lg) for p, lg in zip(rec.paths, rec.logs)]
    counts = dict(CTR)
    for p in rec.paths:
        pp = p.path
        counts["payout arrived"] = counts.get("payout arrived", 0) + (
            0 if pp.days_to_first_payout is None else 1 + len(pp.payout_gaps))
        counts["ruin"] = counts.get("ruin", 0) + int(pp.ruined)
        counts["rebill"] = counts.get("rebill", 0) + sum(int(c.subscriptions_paid) - 1 for c in p.combines)
        if p.purchase_budget:
            counts["purchase refused: the budget alone"] = (counts.get("purchase refused: the budget alone", 0)
                                                            + int(p.purchase_budget["purchase_days_blocked"]))
    counts.update(derived_branches(lanes))
    return lanes, counts, sec


def run_fast(blocks, args, facts, spec, kernel="numpy", logic_mutant=None):
    arm = J.ArmSpec() if spec["arm"] is None else ARMS[spec["arm"]]
    t0 = time.perf_counter()
    r = TF2.simulate(blocks, args, facts, spec["start"], range(spec["lanes"]), spec["horizon"], seed=FX.SEED,
                     part=FX.PART, history=0, log=True, arm=arm, kernel=kernel, logic_mutant=logic_mutant)
    return r, time.perf_counter() - t0


def diff_lanes(fast_lanes, tb_lanes) -> tuple[int, dict, list]:
    by, ex, n = {}, [], 0
    for j, (m, t) in enumerate(zip(fast_lanes, tb_lanes)):
        d = TA.first_difference(m, t)
        if d is not None:
            n += 1
            by[d[0]] = by.get(d[0], 0) + 1
            if len(ex) < 3:
                ex.append({"lane": j, "branch": d[0], "detail": d[1]})
    return n, by, ex


def count_pairs(tb_counts: dict, fired: dict, fast_derived: dict) -> dict:
    """{TB's name: (TB's count, the fast path's)} for every compared branch."""
    out = {}
    for tbn, fastn in TB_EQUAL:
        fv = sum(int(fired.get(k, 0)) for k in fastn)
        if tbn in ("combine out of room", "combine abandoned by the policy", "funded abandoned by the policy",
                   "combine abandoned at a rebill", "combine unresolved", "combine rebills", "combine purchased",
                   "funded activated", "ruined lanes"):
            out[f"{tbn} [derived]"] = (int(tb_counts.get(tbn, 0)), int(fast_derived.get(tbn, 0)))
        out[tbn] = (int(tb_counts.get(tbn, 0)), fv)
    return out


#: each logic mutant's fixtures (the branches its defect touches); a mutant is killed when some lane of one of them
#: differs from TB, with no exception raised
MUTANT_FIXTURES: dict[str, tuple[str, ...]] = {
    "pass_strict": ("no_need_exits", "base", "need_aware_only"),
    "floor_not_trailing": ("base", "combine_lock_off"),
    "combine_lock_ignored": ("combine_lock_binds",),
    "consistency_target_flat": ("consistency_raised_target",),
    "funded_lock_ignored": ("funded_lock",),
    "payout_floor_soft": ("base", "profit_since_off"),
    "winning_day_any_gain": ("base", "request_day_excluded", "profit_since_off"),
    "request_day_counted": ("request_day_excluded", "consistency_after_5pm", "base"),
    "consistency_share_ignored": ("consistency_blocked",),
    "payout_cap_ignored": ("payout_cap",),
    "keep_balance_ignored": ("keep_balance",),
    "lag_short": ("base", "lag_long"),
    "rebill_late": ("rebill",),
    "activation_free": ("base",),
    "seat_same_evening": ("funded_breach", "buy_while_queued", "base"),
    "queue_ignored": ("hold_queue", "activation_unaffordable"),
    "total_cap_no_queue": ("total_cap_with_queue", "hold_queue"),
    "budget_window_short": ("budget_binds",),
    "need_ignored": ("base", "need_aware_only"),
    "allowance_ignored": ("consistency_cap_only", "base"),
    "stand_aside_ignored": ("stand_aside_share",),
    "close_policy_skipped": ("policy_abandon_combine", "policy_table", "base"),
    "room_cap_ignored": ("room_cap_combine", "room_cap_out_of_room"),
    "oor_close_skipped": ("room_cap_combine", "room_cap_out_of_room"),
    "router_tie_reversed": ("base", "no_strict_hold"),
    "strict_gap_ignored": ("base", "strict_gap_wide"),
    "fee_log": ("base",),
    "clip_off": ("fill_failure", "base"),
    "funded_horizon_late": ("funded_horizon",),
    "tier_previous": ("ladder_tiers",),
    "race_p_stop": ("fill_failure", "base"),
    "breakeven_as_stop": ("base",),
    "fill_floor_room": ("fill_failure",),
    "ruin_no_queue": ("activation_unaffordable",),
}


def fixtures(kernel: str = "numpy") -> dict:
    out: dict = {"kernel": kernel, "fixtures": {}, "mutants": {}}
    cache: dict = {}
    for name in FX.BRANCH_FIXTURES:
        blocks, args, facts, spec = FX.branch_job(name)
        tb_lanes, tb_counts, tb_s = run_tb(blocks, args, facts, spec)
        fast, fast_s = run_fast(blocks, args, facts, spec, kernel)
        n, by, ex = diff_lanes(fast.lanes, tb_lanes)
        fd = derived_branches(fast.lanes)
        pairs = count_pairs(tb_counts, fast.branches, fd)
        cache[name] = (blocks, args, facts, spec, tb_lanes)
        out["fixtures"][name] = {
            "lanes": spec["lanes"], "horizon": spec["horizon"], "diff_lanes": n, "diff_by_branch": by, "examples": ex,
            "must_fire": {b: int(tb_counts.get(b, 0)) for b in spec["fire"]},
            "count_pairs": {k: list(v) for k, v in pairs.items()},
            "derived_equal": fd == derived_branches(tb_lanes),
            "fired_fast": dict(sorted(fast.branches.items())),
            "lane_trades": fast.lane_trades, "tb_s": round(tb_s, 3), "fast_s": round(fast_s, 3)}
    for m, names in MUTANT_FIXTURES.items():
        rec = {"fixtures": {}, "error": None}
        for name in names:
            blocks, args, facts, spec, tb_lanes = cache[name]
            try:
                fast, _ = run_fast(blocks, args, facts, spec, kernel, logic_mutant=m)
            except Exception as e:                           # noqa: BLE001 -- a crash is recorded, never a kill
                rec["error"] = f"{name}: {type(e).__name__}: {e}"[:300]
                break
            rec["fixtures"][name] = diff_lanes(fast.lanes, tb_lanes)[0]
        out["mutants"][m] = rec
    # the second rung of one alert: without the strict rule both paths refuse, or both run and agree
    blocks, args, facts = FX.job("base", draws=dict(one_at_a_time=None, hold_to_own_exit=True))
    spec = {**FX.FIXTURE_DEFAULTS, "fire": ()}
    res = {}
    try:
        run_tb(blocks, args, facts, spec)
        res["tb"] = "ran"
    except ValueError as e:
        res["tb"] = "refused: " + ("second rung" if "second rung" in str(e) else str(e)[:120])
    try:
        run_fast(blocks, args, facts, spec)
        res["fast"] = "ran"
    except TF2.Refused as e:
        res["fast"] = "refused: " + ("second rung" if "second rung" in str(e) else str(e)[:120])
    out["second_rung"] = res
    return out


# ------------------------------------------------------------------------------------------------ the coverage


def _option_names() -> dict:
    """Every option of the vendored signatures and dataclasses a job can reach, by the table's prefixes."""
    from propedge.campaign.lockstep import ConductModel, simulate_lockstep_path
    from propedge.campaign.protocols import Protocol
    from propedge.campaign.risk_policy import Leaf
    from propedge.campaign.shared_days import SharedDayDraws
    from propedge.campaign.sizing import SizingRule
    from propsim import Policy, Rules

    def fields(c):
        return [f.name for f in dataclasses.fields(c)]

    params = set()
    import re

    for mod in ("lockstep", "shared_days", "sizing", "risk_policy", "router"):
        p = ROOT / "vendor" / "stage2" / "propedge" / "campaign" / f"{mod}.py"
        if p.exists():
            params |= set(re.findall(r'params", None\) or \{\}\)\.get\("([a-z_]+)"', p.read_text(encoding="utf-8")))
    return {
        "tb": [k for k in inspect.signature(TB.simulate).parameters],
        "draws": [k for k in inspect.signature(SharedDayDraws.__init__).parameters],
        "path": [k for k in inspect.signature(simulate_lockstep_path).parameters],
        "protocol": fields(Protocol), "params": sorted(params), "policy": fields(Policy),
        "sizing": fields(SizingRule), "rules": fields(Rules), "conduct": fields(ConductModel), "leaf": fields(Leaf),
        "arm": fields(J.ArmSpec), "facts": fields(TB.TradeFacts), "args": ["draws", "path", "seed"],
    }


def _builder_options() -> dict:
    """What the registered jobs' builder (`customer_slices.engine_args`, every optional argument set) hands TB."""
    from propedge.campaign.lockstep import ConductModel  # noqa: F401
    from propedge.contract.adapter import rules_from_ledger

    import customer_slices as cs

    blocks, args, _ = FX.job("base")
    rules = rules_from_ledger()
    kw = {"protocol": args["draws"]["protocol"], "sizing": args["draws"]["sizing"], "rules": rules,
          "bankroll": 1e6, "accounts": 5, "combines": 2, "total_accounts": 5, "rtp": False, "seed": 1,
          "routing": "able", "one_at_a_time": 5.0, "hold_to_own_exit": True, "routing_rule": "longest_waiting",
          "wallet_stop": 100.0, "pause_after_funded": 1, "seat_ramp": 1, "settlement": "mae"}
    out = cs.engine_args(kw, "point", blocks, risk_policy=args["path"]["risk_policy"], purchase_budget=(20, 21))
    return {"args": sorted(out), "draws": sorted(out["draws"]), "path": sorted(out["path"])}


def coverage() -> dict:
    names = _option_names()
    missing = {k: [n for n in v if f"{k}.{n}" not in COV.COVERAGE] for k, v in names.items()}
    missing = {k: v for k, v in missing.items() if v}
    built = _builder_options()
    b_missing = [f"{k}.{n}" for k, v in built.items() if k != "args" for n in v if f"{k}.{n}" not in COV.COVERAGE]
    b_missing += [f"args.{n}" for n in built["args"] if f"args.{n}" not in COV.COVERAGE]
    # each refused option refuses by name (its row's key in the message)
    refused = {}
    blocks, args, facts = FX.job("base")
    trials = {
        "tb.budget": dict(tb=dict(budget=1000.0)), "tb.guard": dict(tb=dict(guard=object())),
        "tb.outcome": dict(tb=dict(outcome="as_walked")),
        "draws.markets": dict(draws=dict(markets=2)), "draws.flip": dict(draws=dict(flip=object())),
        "draws.cross_account": dict(draws=dict(cross_account=True)),
        "draws.routing_rule": dict(draws=dict(routing_rule="random")), "draws.mean_block": dict(draws=dict(mean_block=5.0)),
        "path.reinvest": dict(path=dict(reinvest=False)), "path.max_attempts": dict(path=dict(max_attempts=3)),
        "path.activation_timing": dict(path=dict(activation_timing="on_pass")),
        "path.reset_failed_combines": dict(path=dict(reset_failed_combines=True)),
        "path.wallet": dict(path=dict(wallet=object())), "path.flip_draw_factory": dict(path=dict(flip_draw_factory=len)),
        "path.flip": dict(path=dict(flip=object())), "path.funded_account_cls": dict(path=dict(funded_account_cls=object)),
        "path.household_closure": dict(path=dict(household_closure=True)),
        "path.focused_trader": dict(path=dict(focused_trader=object())),
        "path.combine_account_cls": dict(path=dict(combine_account_cls=object)),
        "path.wallet_stop": dict(path=dict(wallet_stop=100.0)), "path.pause_after_funded": dict(path=dict(pause_after_funded=1)),
        "path.seat_ramp": dict(path=dict(seat_ramp=1)),
        "params.seat_frees": dict(params=dict(seat_frees="same_evening")),
        "params.xfa_second_trade": dict(params=dict(xfa_second_trade=True)),
        "params.xfa_collect_from": dict(params=dict(xfa_collect_from=500.0)),
        "policy.stop_day_on_win": dict(policy_leg="stop_day_on_win"), "policy.stop_day_on_loss": dict(policy_leg="stop_day_on_loss"),
        "conduct.rtp": dict(conduct=dict(rtp=True)), "conduct.enforcement_p": dict(conduct=dict(enforcement_p=0.25)),
        "leaf.source": dict(leaf_source="flip"),
        "arm.enforcement_q": dict(arm=J.ArmSpec(enforcement_q=0.1)), "arm.reading": dict(arm=J.ArmSpec(reading="as_walked")),
    }
    unknown = {"path.no_such_option": dict(path=dict(no_such_option=1)),
               "params.no_such_param": dict(params=dict(no_such_param=1)),
               "args.no_such_key": dict(args=dict(no_such_key=1))}
    for key, t in {**trials, **unknown}.items():
        refused[key] = _try_refusal(blocks, args, facts, key, t)
    # the inert values are admitted: the base job with every refused option at its inert value
    inert_ok = _try_refusal(blocks, args, facts, None, dict(path=dict(reinvest=True, max_attempts=None, wallet=None,
                                                                      household_closure=False, purchase_budget=(20, 21)),
                                                       draws=dict(markets=None, cross_account=False)))
    rows = {k: list(v) for k, v in COV.COVERAGE.items()}
    return {"missing": missing, "builder_missing": b_missing, "builder": built, "refused": refused,
            "inert_admitted": inert_ok, "rows": rows,
            "statuses": {s: sum(1 for v in COV.COVERAGE.values() if v[0] == s) for s in COV.STATUSES}}


def _try_refusal(blocks, args, facts, key, t) -> str:
    """'refused-by-name', 'refused-other: ...', 'ran' or 'error: ...'."""
    a = {"draws": dict(args["draws"]), "path": dict(args["path"]), "seed": args["seed"], **t.get("args", {})}
    a["draws"].update(t.get("draws", {}))
    a["path"].update(t.get("path", {}))
    proto = a["draws"]["protocol"]
    if "params" in t:
        proto = dataclasses.replace(proto, params={**proto.params, **t["params"]})
    if "policy_leg" in t:
        # a protocol whose funded leg stops the day: Protocol has no such field, so its policy method is replaced
        base_fp = proto.funded_policy

        class _P(type(proto)):
            def funded_policy(self, _k=t["policy_leg"]):
                return dataclasses.replace(base_fp(), **{_k: True})

        proto = _P(**{f.name: getattr(proto, f.name) for f in dataclasses.fields(proto)})
    a["draws"]["protocol"] = proto
    if "conduct" in t:
        from propedge.campaign.lockstep import ConductModel

        a["path"]["conduct"] = ConductModel(**{"rtp": False, "enforcement_p": 0.0, **t["conduct"]})
    if "leaf_source" in t:
        from propedge.campaign.risk_policy import Leaf, Phase, RiskPolicy

        a["path"]["risk_policy"] = RiskPolicy(id="q237_flip", root=Phase(
            combine=Leaf("c", 1200.0, 1.5), funded=Leaf("f", 600.0, 2.0, source=t["leaf_source"])), description="")
    kw = dict(t.get("tb", {}))
    arm = t.get("arm", J.ArmSpec())
    try:
        TF2.simulate(blocks, a, facts, 0, range(2), 5, seed=FX.SEED, part=FX.PART, history=0, arm=arm, **kw)
    except TF2.Refused as e:
        if key is None:
            return f"refused-other: {e}"[:200]
        return "refused-by-name" if key in str(e) else f"refused-other: {e}"[:200]
    except Exception as e:                                 # noqa: BLE001
        return f"error: {type(e).__name__}: {e}"[:200]
    return "ran"


# ------------------------------------------------------------------------------------------------ the audit


def audit() -> dict:
    from extended import three_way_seeds as S

    blocks, args, facts, spec = FX.branch_job("base")
    out = {}
    au = TA.Audit(sample_seed=S.issue("tests"), sample_part=FX.PART, share=0.5, min_lanes=2)
    au.run(blocks, args, facts, 0, range(8), 63, seed=FX.SEED, part=FX.PART, history=0, kernel="numpy")
    au.run(blocks, args, facts, 3, range(8, 14), 63, seed=FX.SEED, part=FX.PART, history=0, kernel="numpy")
    out["clean"] = au.close()
    out["clean_units"] = len(au.units)
    for m in ("activation_free", "fee_log", "pass_strict"):
        au = TA.Audit(sample_seed=S.issue("tests"), sample_part=FX.PART, share=0.5, min_lanes=1)
        try:
            au.run(blocks, args, facts, 0, range(8), 63, seed=FX.SEED, part=FX.PART, history=0, kernel="numpy",
                   logic_mutant=m)
            au.close()
            out[f"mutant {m}"] = "passed"
        except TA.AuditRefused as e:
            out[f"mutant {m}"] = "refused" if "differs from TB" in str(e) else f"refused-other: {e}"[:200]
    try:
        TA.Audit(sample_seed=int(FX.SEED), sample_part=FX.PART, share=0.5)
        out["literal seed"] = "admitted"
    except TA.AuditRefused:
        out["literal seed"] = "refused"
    au = TA.Audit(sample_seed=S.issue("tests"), sample_part=FX.PART, share=1e-9, min_lanes=1)
    au.run(blocks, args, facts, 0, range(4), 21, seed=FX.SEED, part=FX.PART, history=0, kernel="numpy")
    try:
        au.close()
        out["too few audited"] = "admitted"
    except TA.AuditRefused:
        out["too few audited"] = "refused"
    return out


def main(argv: list[str]) -> None:
    mode = argv[1] if len(argv) > 1 else "fixtures"
    if mode == "fixtures":
        res = fixtures(argv[2] if len(argv) > 2 else "numpy")
    elif mode == "coverage":
        res = coverage()
    elif mode == "audit":
        res = audit()
    else:
        raise SystemExit(f"unknown mode {mode!r}")
    print(json.dumps(res, default=str))


if __name__ == "__main__":
    main(sys.argv)
