"""Q-237 (E-319 (2)(b); E-323 (3) B-1, m-1, m-3, m-7, m-8): the vectorised Topstep path's lane-for-lane comparison with
TB, **the standing sampled TB audit** every run on the fast path carries, and **the run-time guard** that refuses the
fast path and its kernel outside it.

    from extended import topstep_audit as TA
    with TA.Audit("<a declared spec of extended/topstep_seeds.py>") as au:
        out = au.run(blocks, args, facts, start, seed_indices, horizon, seed=..., part=..., history=..., ...)
    # the exit closes the audit: refused (AuditRefused) if fewer lanes were audited than the spec declares

**The guard (B-1).** `extended.topstep_fast.simulate` and the kernel's entry points (`extended.topstep_kernel`'s
`make`, `uniforms`, `walk`, `walk_ib`) refuse (`GuardRefused`) unless they are called
- by `Audit.run` of an open `Audit` (entered by `with`), or
- under one of the **named exemptions**, exactly: `pytest` (the process runs under pytest, or is a child pytest started:
  its `PYTEST_CURRENT_TEST`), `identity` (the process's main file is `scripts/topstep_fast_identity.py`, which compares
  every lane it runs with TB), and `bench` (the main file is `scripts/topstep_fast_bench.py`, admitted **only on
  synthetic fixtures**: the coin field the tests' issued role in the tests' part, and no module that builds a job from
  bars imported in the process, `BAR_BUILDERS`; any other job refused).
The kernel is admitted inside an admitted fast-path call, or under pytest. A planted defect (`logic_mutant`,
`kernel_mutant`, a mutant ledger `rules`) is refused outside pytest, an `Audit` included. `tests/test_topstep_audit_scan.py`'s
static scan is the second line.

**The audit** (`Audit.run`): the fast path runs every lane; a share of the lanes, chosen by a uniform of the spec's role
(`three_way_keys.seed_key(seed, "plant", part, history, plant = start, replicate = seed index)`, the form of H4's
audit sample, `extended/h4_audit.sample_uniform`), is re-run on TB (`extended/three_way_baseline.simulate`, outcome
"race", the same keywords) and compared at tolerance zero (`first_difference`); any difference refuses the run
(`AuditRefused`, naming the lane and the branch of its first difference -- its values only under a tests spec). The
role, its part, the share and the least lane count are a declared spec's (`extended/topstep_seeds.py`, m-8): never typed
at the call; the tests' specs only under pytest.

**The comparison** (`tb_lane`, `first_difference`; m-1): TB's own objects' fields, each **compared**, or **inert at a
value** (checked: a covered job leaves it there), or **not emitted** (the fast path produces nothing in its place; its
reason given) -- `LOCKSTEP_FIELDS`, `CAMPAIGN_FIELDS`, `COMBINE_FIELDS`, `FUNDED_FIELDS` and the race log's keys
`LOG_KEYS`. A field or a log key in none of them refuses (`AuditRefused`), so a field added to a vendored class is never
skipped silently. **The fast path emits no sizing or risk totals** (`trades_sized`, `realised_risk_total`, ...): they
are listed, never compared, and nothing may read them from this path without an identity of their own.
"""
from __future__ import annotations

import contextlib
import dataclasses
import math
import os
import sys
import time
from contextvars import ContextVar
from pathlib import Path
from typing import Any, Mapping, Sequence

import numpy as np

from extended import three_way_journey as J

TASK = "Q-237"
ROOT = Path(__file__).resolve().parent.parent


class AuditRefused(RuntimeError):
    """The fast path differs from TB on an audited lane, the run audited fewer lanes than its spec declares, or the
    comparison met a field it does not classify."""


class GuardRefused(AuditRefused):
    """The fast path or its kernel called outside an open `Audit` and every named exemption (B-1)."""


# ------------------------------------------------------------------------------------------------ the guard (B-1)

#: the named exemptions, exactly (the lead's ruling on B-1's open point, E-323)
EXEMPTIONS = ("pytest", "identity", "bench")
IDENTITY_SCRIPT = "scripts/topstep_fast_identity.py"
BENCH_SCRIPT = "scripts/topstep_fast_bench.py"
#: modules that build a job from bars (the registered jobs' builders and the search cut): the bench is refused in a
#: process that has imported any of them
BAR_BUILDERS = ("h4_rebaseline", "customer_slices", "customer_journey", "user_journey", "rc_dev_test",
                "rc150_dev_test", "rc_screen", "atlas_a3", "a3_brk30", "a3_brk30_cb20", "a3_compliance",
                "score_fv3_grid", "zero_edge_decomposition", "extended.search_cut", "propedge.research.atlas_walk")

_RUN: ContextVar = ContextVar("q237_audit_run", default=None)      # the open Audit whose `run` is calling the path
_FAST: ContextVar = ContextVar("q237_fast_body", default=False)    # inside an admitted fast-path call


def _main_file() -> str | None:
    m = sys.modules.get("__main__")
    f = getattr(m, "__file__", None)
    return None if f is None else str(f)


def exemption_of(main_file: str | None, env: Mapping[str, str]) -> str | None:
    """The named exemption a process with this main file and environment runs under, or None."""
    if env.get("PYTEST_CURRENT_TEST"):
        return "pytest"
    if main_file:
        try:
            p = Path(main_file).resolve()
        except OSError:
            return None
        if p == (ROOT / IDENTITY_SCRIPT).resolve():
            return "identity"
        if p == (ROOT / BENCH_SCRIPT).resolve():
            return "bench"
    return None


def exemption() -> str | None:
    return exemption_of(_main_file(), os.environ)


def bench_admits(seed: Any, part: Any, modules: Mapping[str, Any]) -> str | None:
    """None when the bench's job is synthetic (the coin field the tests' issued role in the tests' part, no bar
    builder imported); else the reason it is refused."""
    from extended import three_way_seeds as S

    if not (S.is_issued(seed) and getattr(seed, "role", None) == "tests"):
        return "the bench reads the tests' issued role only (a synthetic fixture's coin field)"
    if part is None or int(part) != int(S.PARTS["tests"]):
        return "the bench reads the tests' part only"
    loaded = sorted(m for m in BAR_BUILDERS if m in modules)
    if loaded:
        return f"a module that builds a job from bars is imported ({loaded})"
    return None


def admit_fast(*, seed: Any, part: Any, logic_mutant: Any = None, kernel_mutant: Any = 0,
               rules_override: Any = None) -> str:
    """`topstep_fast.simulate`'s admission, before it reads anything: 'audit' (an open Audit's run), or the exemption's
    name; refused (`GuardRefused`) otherwise."""
    ex = exemption()
    if (logic_mutant is not None or int(kernel_mutant or 0) != 0 or rules_override is not None) and ex != "pytest":
        raise GuardRefused("REFUSED (E-323 B-1): a planted defect (logic_mutant, kernel_mutant or a mutant ledger) runs "
                           "only under pytest, the identity's positive controls")
    au = _RUN.get()
    if au is not None and au.is_open:
        return "audit"
    if ex in ("pytest", "identity"):
        return ex
    if ex == "bench":
        why = bench_admits(seed, part, sys.modules)
        if why is None:
            return "bench"
        raise GuardRefused(f"REFUSED (E-323 B-1): the bench's exemption is limited to synthetic fixtures: {why}")
    raise GuardRefused("REFUSED (E-323 B-1): the vectorised Topstep path runs only inside an open "
                       "extended.topstep_audit.Audit (`with Audit(spec) as au: au.run(...)`), or under a named "
                       f"exemption {EXEMPTIONS}")


@contextlib.contextmanager
def _fast_body():
    """Marks an admitted fast-path call, so its body (`topstep_fast._simulate`) and its kernel calls are admitted. Used
    by `topstep_fast.simulate` only, after `admit_fast` (the scan refuses this private name anywhere else)."""
    tok = _FAST.set(True)
    try:
        yield
    finally:
        _FAST.reset(tok)


def require_body() -> None:
    """`topstep_fast._simulate`'s first line: refused unless `simulate` admitted the call (B-1: the private body is no
    way around the admission)."""
    if not _FAST.get():
        raise GuardRefused("REFUSED (E-323 B-1): topstep_fast._simulate runs only inside topstep_fast.simulate's "
                           "admitted call")


def admit_kernel(what: str) -> None:
    """The kernel's entry points: admitted inside an admitted fast-path call, or under pytest."""
    if _FAST.get() or exemption() == "pytest":
        return
    raise GuardRefused(f"REFUSED (E-323 B-1): the compiled kernel's {what} runs only inside an admitted fast-path call "
                       "(an open Audit's run, or a named exemption), or under pytest")


# ------------------------------------------------------------------------------------------------ the fields (m-1)

COMPARED, INERT, NOT_EMITTED, REFUSED_KEY = "compared", "inert", "not emitted", "refused"
_SIZING = ("the sizing and risk totals: the fast path emits none (its counters count the same events in the admission "
           "fixtures); nothing may read them from this path without an identity of their own (P4's realised / "
           "intended-capped risk, the gate's at-cap share)")
_RTP_TRIG = "RTP trigger 1's measure: not emitted; read by nothing under the covered options (the RTP refused)"

#: `LockstepPath`: field -> (status, the fast lane's key / the inert value / the reason)
LOCKSTEP_FIELDS: dict[str, tuple[str, Any]] = {
    "path": (COMPARED, "path"), "combines": (COMPARED, "combines"), "funded": (COMPARED, "funded"),
    "breaches_per_day": (NOT_EMITTED, _RTP_TRIG),
    "trades": (NOT_EMITTED, "the vendored per-trade ledger (record_trades): the race's own log is compared row for row "
                            "in its place (the log's booked P&L replaces the vendored draw's)"),
    "conduct": (NOT_EMITTED, "D-145's state and pattern measures: tier 3 at 0 % and the RTP off (refused otherwise)"),
    "account_days": (NOT_EMITTED, "record_days' rows (an inert record switch)"),
    "campaign_days": (NOT_EMITTED, "record_days' rows (an inert record switch)"),
    "household": (INERT, {}), "focused_trader": (INERT, {}), "wallet_stop": (INERT, {}),
    "pause_after_funded": (INERT, {}), "seat_ramp": (INERT, {}),
    "purchase_budget": (NOT_EMITTED, "D-501's counters: the purchases it refused are compared as a branch count by the "
                                     "admission fixtures; the dict is not emitted"),
}
#: `CampaignPath`
CAMPAIGN_FIELDS: dict[str, tuple[str, Any]] = {
    **{k: (COMPARED, k) for k in ("final_cash", "initial_bankroll", "ruined", "ruin_day", "max_drawdown",
                                  "max_drawdown_frac", "attempts_started", "accounts_funded", "accounts_ever_paid",
                                  "days_to_first_payout", "payout_gaps", "total_fees", "total_payouts",
                                  "peak_queue_length", "passes_forfeited", "combines_abandoned",
                                  "passes_on_hold_at_end", "combines_out_of_room", "combines_abandoned_by_policy",
                                  "funded_abandoned")},
    "cash_series": (COMPARED, "cash"), "active_funded_series": (COMPARED, "active_funded"),
    "trades_by_day": (COMPARED, "trades_by_day"),
    "same_day_multi_breach_days": (NOT_EMITTED, _RTP_TRIG), "max_breaches_in_one_day": (NOT_EMITTED, _RTP_TRIG),
    **{k: (NOT_EMITTED, _SIZING) for k in ("trades_sized", "trades_at_tier_cap", "trades_unsized",
                                           "trades_stood_aside", "trades_need_exits", "trades_room_capped",
                                           "intended_risk_total", "intended_capped_risk_total",
                                           "realised_risk_total")},
    "funded_flips": (INERT, 0), "funded_flips_won": (INERT, 0),
}
_C_COMPARED = ("index", "purchase_day", "resolved_on", "passed", "failed", "unresolved", "abandoned", "pass_day",
               "fail_day", "days", "trades", "balance", "floor", "subscriptions_paid", "out_of_room",
               "abandoned_by_policy")
_F_COMPARED = ("index", "activation_day", "ended_on", "closed", "days", "trades", "balance", "floor", "n_payouts",
               "first_payout_day", "payout_days", "payout_cash", "gross_paid", "cash", "abandoned", "combine_index",
               "combine_purchase_day", "peak_before_payout", "balance_at_first_payout")
COMBINE_FIELDS: dict[str, tuple[str, Any]] = {
    **{k: (COMPARED, k) for k in _C_COMPARED},
    "sizing": (NOT_EMITTED, _SIZING), "resets": (INERT, 0), "reset_days": (INERT, ()), "dll": (INERT, None),
    "rtp": (INERT, False), "household_closed": (INERT, False), "ftp_closed": (INERT, False),
}
FUNDED_FIELDS: dict[str, tuple[str, Any]] = {
    **{k: (COMPARED, k) for k in _F_COMPARED},
    "sizing": (NOT_EMITTED, _SIZING), "denied": (INERT, 0), "dll": (INERT, None), "consistency_forced": (INERT, False),
    "flips": (INERT, 0), "flips_won": (INERT, 0), "second_trades": (INERT, 0), "second_qualified": (INERT, 0),
    "collect_trades": (INERT, 0), "collect_qualified": (INERT, 0), "household_closed": (INERT, False),
    "ftp_closed": (INERT, False), "ftp_denied": (INERT, 0),
}
_DERIVED = "an intermediate of the race's law, derived from the compared fields and the trade's facts"
#: `three_way_baseline.RaceOver`'s log rows: key -> (status, reason)
LOG_KEYS: dict[str, tuple[str, str]] = {
    **{k: (COMPARED, "the row's identity or its booked outcome") for k in ("i", "j", "acct", "room", "out", "law",
                                                                          "exit", "R", "fee")},
    "lane": (NOT_EMITTED, "the lane: the row's position"),
    "kind": (NOT_EMITTED, "the trade's historical kind at R (a fact)"),
    **{k: (NOT_EMITTED, _DERIVED) for k in ("G", "d", "need", "L", "L_ticks", "p", "need_hit", "move_x", "move_moved",
                                           "move_G2", "move_down2", "s1", "n1", "s2", "n2", "s", "n")},
    **{k: (NOT_EMITTED, "the vendored draw's own reading, replaced by the race (beside, never booked)")
       for k in ("hist_pnl", "hist_rr_used", "hist_at_need")},
    "side": (REFUSED_KEY, "the as-walked reading (refused)"), "gross_ticks": (REFUSED_KEY, "the as-walked reading (refused)"),
}


def _num(v):
    if isinstance(v, (bool, np.bool_)):
        return bool(v)
    if isinstance(v, (int, np.integer)):
        return int(v)
    if isinstance(v, (float, np.floating)):
        return float(v)
    if isinstance(v, tuple):
        return tuple(_num(x) for x in v)
    return v


def _classified(obj: Any, table: Mapping[str, tuple[str, Any]], what: str) -> dict[str, Any]:
    """The compared fields of a vendored dataclass instance, keyed as the fast lane keys them; every other field
    checked against the table (an inert value held, a not-emitted field listed); an unlisted field refused."""
    names = [f.name for f in dataclasses.fields(obj)]
    unlisted = [k for k in names if k not in table]
    if unlisted:
        raise AuditRefused(f"REFUSED (m-1): {what}'s fields {unlisted} are in no row of topstep_audit's field tables "
                           "(compared, inert or not emitted)")
    missing = [k for k in table if k not in names]
    if missing:
        raise AuditRefused(f"REFUSED (m-1): topstep_audit's {what} table names fields the class does not hold: {missing}")
    out = {}
    for k in names:
        st, v = table[k]
        x = getattr(obj, k)
        if st == COMPARED:
            out[v] = x
        elif st == INERT:
            ok = (x is None) if v is None else (_num(x) == v if not isinstance(v, dict) else (dict(x) == v))
            if not ok:
                raise AuditRefused(f"REFUSED (m-1): {what}.{k} is {x!r}, not its inert value {v!r} (an option the fast "
                                   "path does not cover reached TB)")
    return out


def tb_lane(path: Any, rows: Sequence[Mapping[str, Any]]) -> dict:
    """TB's lane (its `LockstepPath` and its race log) in the fast path's summary form (`topstep_fast.simulate`'s
    `lanes[j]`), every field classified (m-1)."""
    lk = _classified(path, LOCKSTEP_FIELDS, "LockstepPath")
    p = _classified(lk["path"], CAMPAIGN_FIELDS, "CampaignPath")
    tot = {k: _num(p[k]) for k in CAMPAIGN_FIELDS if CAMPAIGN_FIELDS[k][0] == COMPARED
           and k not in ("cash_series", "active_funded_series", "trades_by_day")}
    combs = [{k: _num(v) for k, v in _classified(c, COMBINE_FIELDS, "CombineRecord").items()} for c in lk["combines"]]
    funds = [{k: _num(v) for k, v in _classified(a, FUNDED_FIELDS, "FundedRecord").items()} for a in lk["funded"]]
    for d in funds:
        d["payout_days"] = tuple(int(x) for x in d["payout_days"])
        d["payout_cash"] = tuple(float(x) for x in d["payout_cash"])
    for r in rows:
        bad = [k for k in r if LOG_KEYS.get(k, (None,))[0] in (None, REFUSED_KEY)]
        if bad:
            raise AuditRefused(f"REFUSED (m-1): the race log's keys {bad} are unlisted or refused (LOG_KEYS)")
    trades = sorted((int(r["i"]), int(r["j"]), 0 if r["acct"][0] == "combine" else 1, int(r["acct"][1]),
                     float(r["room"]), float(r["out"]), str(r["law"]), int(r.get("exit", 0) or 0), float(r["R"]),
                     float(r["fee"])) for r in rows)
    return {"cash": np.asarray(p["cash"], float), "active_funded": np.asarray(p["active_funded"], np.int64),
            "trades_by_day": np.asarray(p["trades_by_day"], np.int64), "path": tot, "combines": combs,
            "funded": funds, "trades": trades}


def _eq(a, b) -> bool:
    if isinstance(a, float) or isinstance(b, float):
        if a is None or b is None:
            return a is b
        fa, fb = float(a), float(b)
        return (math.isnan(fa) and math.isnan(fb)) or fa == fb
    if isinstance(a, tuple) and isinstance(b, tuple):
        return len(a) == len(b) and all(_eq(x, y) for x, y in zip(a, b))
    return a == b


#: a lane's compared parts, in the order the comparison reads them
LANE_KEYS = ("trades", "combines", "funded", "path", "trades_by_day", "active_funded", "cash")


def first_difference(mine: dict, theirs: dict, values: bool = True) -> tuple[str, str] | None:
    """(the branch, a description) of the first difference, or None: the trades first (in block-day order), then the
    accounts, the path's totals, the trades a day, the funded accounts held a day, the cash. `values` False: the
    description names where, never a value (m-3)."""
    if set(mine) - {"trades"} != set(theirs) - {"trades"} or not set(LANE_KEYS) - {"trades"} <= set(theirs):
        return "lane keys", f"mine {sorted(mine)} theirs {sorted(theirs)}"
    v = (lambda s: s) if values else (lambda s: "")                     # noqa: E731
    tm, tt = mine.get("trades", []), theirs["trades"]
    for q, (a, b) in enumerate(zip(tm, tt)):
        if len(a) != len(b) or not all(_eq(x, y) for x, y in zip(a, b)):
            return f"trade law {b[6]}" + (f" exit {b[7]}" if b[6] in ("race", "walk", "move") else ""), \
                f"row {q}" + v(f": mine {a} theirs {b}")
    if len(tm) != len(tt):
        k = min(len(tm), len(tt))
        nxt = (tt[k] if len(tt) > k else tm[k])
        return "trade set (routing or sizing)", v(f"mine {len(tm)} rows theirs {len(tt)}; next {nxt}")
    for what, table in (("combines", COMBINE_FIELDS), ("funded", FUNDED_FIELDS)):
        fields = [x for x, (st, _) in table.items() if st == COMPARED]
        if len(mine[what]) != len(theirs[what]):
            return f"{what} count", v(f"mine {len(mine[what])} theirs {len(theirs[what])}")
        for x, y in zip(mine[what], theirs[what]):
            for k in fields:
                if not _eq(x[k], y[k]):
                    return f"{what}.{k}", f"index {y['index']}" + v(f": mine {x[k]} theirs {y[k]}")
    for k in theirs["path"]:
        if k not in mine["path"] or not _eq(mine["path"][k], theirs["path"][k]):
            return f"path.{k}", v(f"mine {mine['path'].get(k)} theirs {theirs['path'][k]}")
    for k in ("trades_by_day", "active_funded", "cash"):
        a, b = np.asarray(mine[k]), np.asarray(theirs[k])
        if a.shape != b.shape or not np.array_equal(a, b):
            d = int(np.flatnonzero(a != b)[0]) if a.shape == b.shape else -1
            return k, (f"day {d}" if d >= 0 else f"shape {a.shape} vs {b.shape}") + v(
                f": mine {a[d]} theirs {b[d]}" if d >= 0 else "")
    return None


def compare_lanes(fast_lanes: Sequence[dict], tb_lanes: Sequence[dict], values: bool = True) -> list:
    """`first_difference` lane by lane, after a length check (m-7): refused when the two lists differ in length."""
    if len(fast_lanes) != len(tb_lanes):
        raise AuditRefused(f"REFUSED (m-7): {len(fast_lanes)} fast lanes against {len(tb_lanes)} TB lanes")
    return [first_difference(m, t, values) for m, t in zip(fast_lanes, tb_lanes)]


# ------------------------------------------------------------------------------------------------ the audit


def sample_uniform(seed: Any, part: int, history: int, start: int, seed_index: int) -> float:
    """The audit sample's uniform for unit (start, seed index): the `plant` key of the spec's role, as H4's audit
    sample draws it (`extended/h4_audit.sample_uniform`)."""
    from extended import three_way_keys as K

    key = K.seed_key(seed, "plant", part=int(part), history=int(history), plant=int(start),
                     replicate=int(seed_index))
    return float(K.uniforms(key, 1)[0])


class Audit:
    """The standing sampled TB audit of one run on the fast path (E-319 (2)(b)), from a declared spec
    (`extended/topstep_seeds.AUDIT_SPECS`, m-8). Open only inside `with`; the exit closes it and refuses a run that
    audited fewer lanes than the spec declares."""

    def __init__(self, spec: str):
        from extended import three_way_seeds as S
        from extended import topstep_seeds as TS

        self.spec = TS.spec(spec)
        if self.spec.tests_only and exemption() != "pytest":
            raise AuditRefused(f"REFUSED (m-8): the audit spec {self.spec.name!r} is the tests' and runs only under "
                               "pytest")
        self.sample_seed = self.spec.seed()
        if not (TS.is_issued(self.sample_seed) or (S.is_issued(self.sample_seed) and self.spec.role == "tests")):
            raise AuditRefused("REFUSED (m-8): the audit sample's seed is its spec's issued role seed")
        self.sample_part = int(self.spec.part)
        self.share = float(self.spec.share)
        self.min_lanes = int(self.spec.min_lanes)
        self.audited = 0
        self.calls = 0
        self.tb_seconds = 0.0
        self.fast_seconds = 0.0
        self.units: list = []
        self.tb_laws: dict = {}                    # the audited lanes' trades by law, TB's side (the mix, m-3)
        self.tb_lane_sessions = 0
        self.is_open = False
        self.closed = False
        self.result: dict | None = None

    def __enter__(self) -> "Audit":
        if self.closed or self.is_open:
            raise AuditRefused("REFUSED: an Audit is entered once")
        self.is_open = True
        return self

    def __exit__(self, et, ev, tb) -> bool:
        self.is_open = False
        if et is None:
            self.result = self.close()
        else:
            self.closed = True
        return False

    def pick(self, start: int, seed_indices: Sequence[int], history: int) -> list[int]:
        """The positions (into `seed_indices`) of the lanes this start audits."""
        return [k for k, c in enumerate(seed_indices)
                if sample_uniform(self.sample_seed, self.sample_part, history, start, int(c)) < self.share]

    def run(self, blocks: Sequence[Any], args: Mapping[str, Any], facts: Mapping[tuple[int, int], Any], start: int,
            seed_indices: Sequence[int], horizon: int, *, seed: Any, part: int, history: int,
            arm: J.ArmSpec = J.ArmSpec(), block_sessions: int | None = None, dates: Any = None,
            calendar: frozenset | None = None, kernel: str = "numba", logic_mutant: str | None = None) -> Any:
        """The fast path on every lane, then TB on the audited ones, compared; refused on any difference."""
        from extended import three_way_baseline as TB
        from extended import topstep_fast as TF2

        if not self.is_open:
            raise AuditRefused("REFUSED (B-1): Audit.run outside its `with` block (an audit not entered, or closed)")
        self.calls += 1
        ids = [int(c) for c in seed_indices]
        t0 = time.perf_counter()
        tok = _RUN.set(self)
        try:
            fast = TF2.simulate(blocks, args, facts, start, ids, horizon, seed=seed, part=part, history=history,
                                arm=arm, log=True, kernel=kernel, block_sessions=block_sessions, dates=dates,
                                calendar=calendar, logic_mutant=logic_mutant)
        finally:
            _RUN.reset(tok)
        self.fast_seconds += time.perf_counter() - t0
        pick = self.pick(start, ids, history)
        if not pick:
            return fast
        t0 = time.perf_counter()
        rec = TB.simulate(blocks, args, facts, start, [ids[k] for k in pick], horizon, seed=seed, part=part,
                          history=history, block_sessions=len(blocks) if block_sessions is None else block_sessions,
                          dates=dates, arm=arm, outcome="race", keep_paths=True, log=True, calendar=calendar)
        self.tb_seconds += time.perf_counter() - t0
        theirs = [tb_lane(p, lg) for p, lg in zip(rec.paths, rec.logs)]
        mine = [fast.lanes[k] for k in pick]
        values = self.spec.tests_only
        for k, d, t in zip(pick, compare_lanes(mine, theirs, values), theirs):
            self.units.append((int(start), ids[k]))
            if d is not None:
                raise AuditRefused(f"REFUSED (the standing TB audit): start {start}, seed index {ids[k]} differs from "
                                   f"TB at {d[0]}" + (f": {d[1]}" if d[1] else ""))
            self.audited += 1
            self.tb_lane_sessions += int(horizon)
            for r in t["trades"]:
                self.tb_laws[r[6]] = self.tb_laws.get(r[6], 0) + 1
        return fast

    def close(self) -> dict:
        self.is_open = False
        self.closed = True
        if self.audited < self.min_lanes:
            raise AuditRefused(f"REFUSED (the standing TB audit): {self.audited} lanes audited, fewer than the "
                               f"declared {self.min_lanes} (spec {self.spec.name!r})")
        return {"spec": self.spec.name, "audited": self.audited, "calls": self.calls,
                "tb_seconds": round(self.tb_seconds, 3), "fast_seconds": round(self.fast_seconds, 3),
                "tb_laws": dict(sorted(self.tb_laws.items()))}


__all__ = ["TASK", "AuditRefused", "GuardRefused", "EXEMPTIONS", "IDENTITY_SCRIPT", "BENCH_SCRIPT", "BAR_BUILDERS",
           "exemption_of", "exemption", "bench_admits", "admit_fast", "require_body", "admit_kernel", "LOCKSTEP_FIELDS",
           "CAMPAIGN_FIELDS", "COMBINE_FIELDS", "FUNDED_FIELDS", "LOG_KEYS", "tb_lane", "first_difference",
           "compare_lanes", "LANE_KEYS", "sample_uniform", "Audit"]
