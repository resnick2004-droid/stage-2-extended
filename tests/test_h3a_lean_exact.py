"""Synthetic unit tests for E-305 in `scripts/h3a_run.py`: A2's exact program in batches, its outcomes unchanged.

The lean program (`_lean_session`, `_LeanMerge`, `expect_lean`, `exact_centres_lean`) must give the old program's
states and moments **bit for bit**: every check compares bytes (`tobytes()`, dtype and shape), never a tolerance.
The cases: several trades a day, R-10 walks, a profit level, first payouts at a busy day's close, the daily loss stop,
fill failures, a worse fill and a planted edge; batches from one state to the whole day. The mutants (a key that drops
a field, a key that drops the payout bit, a payout mass that reads earlier payouts, a join before the trades branch,
and two errors of order) each fail these checks.

**Seeds:** the S1 cases draw from the tests' seed in the tests' part (`three_way_seeds.issue("tests")`); the busy
schedule is written out, no draw. Never reads bars or writes `results/`.
"""
from __future__ import annotations

import functools
import sys
import types
from pathlib import Path

import numpy as np
import pytest

from extended import three_way_h3a as H
from extended import three_way_journey as J
from extended import three_way_runner as R
from extended import three_way_s1 as S1
from extended import three_way_seeds as S
from scripts import h3a_run as HR

ROOT = Path(__file__).resolve().parent.parent
TP = S.PARTS["tests"]
ROLES = ("tests", "tests")
BUDGET = 100.0
#: a toy account with a daily loss limit, a tight floor and fast payouts (every value the tests')
DAY_RULES = J.ToyRules(combine_fee=10.0, billing=5, target=120.0, mll=90.0, dll=70.0, activation_fee=10.0,
                       funded_mll=90.0, win_day=20.0, payout_days=1, payout_share=0.5, payout_cap=500.0, split=1.0,
                       payout_lag=1)
TINY_X = S1.S1Params(n_sessions=75, vol_mean=6.0, phi=0.9, vol_sd=0.15, regime_amp=0.0, rate=0.3, rate_beta=1.0,
                     hold_mean=30.0, hold_stop=40.0, time_limit=90.0)
SESSIONS = 4


def _busy_day(s: int) -> list[J.Trade]:
    """Three or four trades a session: a race, an R-10 walk (the flatten), a profit level, and on odd sessions a
    second walk (the max hold) at a finer lattice."""
    c = dict(tick_value=5.0, entry_cost=1.0, x_target=1.0, x_stop=1.0, x_flat=1.0)
    day = [J.Trade(session=s, decision=95, entry=100, exit=120, exit_reason="target", g=7, l=6, **c),
           J.Trade(session=s, decision=195, entry=200, exit=260, exit_reason="flatten", g=9, l=7, walk_step=2,
                   walk_n=5, **c),
           J.Trade(session=s, decision=295, entry=300, exit=330, exit_reason="profit_level", g=12, l=5, level=25.0,
                   **c)]
    if s % 2:
        day.append(J.Trade(session=s, decision=395, entry=400, exit=470, exit_reason="max_hold", g=6, l=9,
                           walk_step=1, walk_n=4, **c))
    return day


BUSY = J.Schedule("busy", tuple(t for s in range(SESSIONS) for t in _busy_day(s)))


def _same(a: J.Lanes, b: J.Lanes) -> str | None:
    """The first field in which two state sets differ in any byte (dtype, shape or value), or None."""
    for f in J.Lanes.__dataclass_fields__:
        x, y = getattr(a, f), getattr(b, f)
        if x is None or y is None:
            if not (x is None and y is None):
                return f
            continue
        x, y = np.asarray(x), np.asarray(y)
        if x.dtype != y.dtype or x.shape != y.shape or x.tobytes() != y.tobytes():
            return f
    return None


def _old_step(L, trades, k, rules, arm, budget, merge, pay):
    """The old program's session: the build's `_session` (unedited), the payout mass read before the merge, then the
    merge -- as `exact_moments(..., lean=False)` and `three_way_journey.expect` run it."""
    A = J._session(L.take(np.arange(len(L))), trades, k, rules, arm, budget, None, dp=True)
    A.day = A.dead = A.stopped = None
    p = float(A.w[np.asarray(A.first_pay) == k].sum()) if pay else 0.0
    return merge(A, rules, budget), p, len(A)


def _compare(mod, sch, rules, arm, sessions, limit, paid: bool, start: int = 0, L0: J.Lanes | None = None):
    """Each close of `sch` from `start` (from the states `L0`, else a fresh account): the lean session (of module
    `mod`: the runner or a mutant) against the old program from the same states; the first difference as (close,
    what), or None. The old program's states carry on."""
    key, merge = (mod._paid_key, HR._merge_paid) if paid else (J._state_key, J._merge)
    L = J.fresh(1, rules) if L0 is None else L0
    laws: dict = {}
    for k in range(1, sessions + 1):
        trades = sch.by_session.get(start + k - 1, ())
        A, pa, _ = _old_step(L, trades, k, rules, arm, BUDGET, merge, paid)
        try:
            B, pb, npre = mod._lean_session(L, trades, k, rules, arm, BUDGET, key, laws, limit,
                                            pay_close=k if paid else None)
        except Exception as exc:                            # a mutant may refuse instead: that is a failure seen
            return k, f"raised {type(exc).__name__}"
        bad = _same(A, B)
        if bad:
            return k, bad
        if np.float64(pa).tobytes() != np.float64(pb).tobytes():
            return k, "pay"
        L = A
    return None


def _coverage(sch, rules, arm, sessions):
    """What the old program met on the case: day stops, fill failures, first payouts at a close of a day of several
    trades, R-10 walks, and the most states before a merge."""
    seen = {"stopped": 0, "ffail": 0.0, "pay_busy_close": 0.0, "walks": 0, "pre": 0}
    L = J.fresh(1, rules)
    for k in range(1, sessions + 1):
        trades = sch.by_session.get(k - 1, ())
        A = L.take(np.arange(len(L)))
        A.day, A.dead, A.stopped = np.zeros(len(A)), np.zeros(len(A), bool), np.zeros(len(A), bool)
        for t in trades:
            A = J._trade_dp(A, t, rules, arm)
        seen["stopped"] += int(A.stopped.sum())
        seen["ffail"] += float(np.asarray(A.ffail, float).sum())
        seen["walks"] += sum(t.law == "walk" for t in trades)
        A = J._close(A, k, rules, arm, BUDGET, None, True)
        A.day = A.dead = A.stopped = None
        seen["pre"] = max(seen["pre"], len(A))
        if len(trades) >= 3:
            seen["pay_busy_close"] += float(A.w[np.asarray(A.first_pay) == k].sum())
        L = HR._merge_paid(A, rules, BUDGET)
    return seen


def test_the_busy_case_meets_every_corner() -> None:
    """The case the equalities are read on is not empty: days stopped by the daily loss limit, accounts failed at the
    fill, first payouts at the close of a day of three or more trades, R-10 walks, and many states a day."""
    seen = _coverage(BUSY, DAY_RULES, J.ArmSpec(), SESSIONS)
    assert seen["stopped"] > 0 and seen["ffail"] > 0 and seen["pay_busy_close"] > 0 and seen["walks"] >= SESSIONS
    assert seen["pre"] > 10000


@pytest.mark.parametrize("paid", [True, False], ids=["paid_key", "build_key"])
@pytest.mark.parametrize("limit", [97, 4099, HR.EXACT_BATCH])
def test_each_lean_close_is_the_old_programs_bit_for_bit(paid, limit) -> None:
    """Every close of the busy case, by both keys (`_merge_paid`'s and the build's `_merge`'s), at batches far smaller
    than the day and at the declared batch: the same states, field by field and byte for byte, and the same payout
    mass."""
    assert _compare(HR, BUSY, DAY_RULES, J.ArmSpec(), SESSIONS, limit, paid) is None


@pytest.mark.parametrize("arm", [J.ArmSpec(worse_ticks=1), J.ArmSpec(plant_eps=0.03)], ids=["worse_fill", "plant"])
def test_the_arms_branch_alike(arm) -> None:
    assert _compare(HR, BUSY, DAY_RULES, arm, SESSIONS - 1, 211, True) is None


@pytest.mark.parametrize("limit", [1, 2, 5])
def test_batches_of_one_state_change_nothing(limit) -> None:
    """At a batch of one state every branch is its own batch: the order is carried by the labels alone."""
    assert _compare(HR, BUSY, DAY_RULES, J.ArmSpec(), 2, limit, True) is None
    assert _compare(HR, BUSY, DAY_RULES, J.ArmSpec(), 2, limit, False) is None


def _s1_case(h: int):
    hist = S1.generate(S.issue("tests"), TP, h, TINY_X)
    return {spec.name: S1.schedule(spec, hist) for spec in H.A2_PAIR}


@pytest.mark.parametrize("h", [0, 1, 2, 3])
def test_a2s_toy_settings_close_alike(h) -> None:
    """A2's own account (`TOY_RULES_EXACT`) on S1 toys of A2's schedules, R-10's walks among them, small batches."""
    for sch in _s1_case(h).values():
        for limit in (7, 333):
            assert _compare(HR, sch, H.TOY_RULES_EXACT, J.ArmSpec(), 30, limit, True) is None, (h, sch.name, limit)


def _hex(d: dict) -> dict:
    return {k: (np.float64(v).tobytes() if isinstance(v, float) else v) for k, v in d.items()}


def test_exact_moments_and_the_builds_expect_are_unchanged() -> None:
    """The entry points: `exact_moments` (P_B, paid_by_63, sessions_saved_to_payout, total) against the old program,
    `expect_lean` against `three_way_journey.expect` (every return, `states` too) and `exact_centres_lean` against
    `three_way_runner.exact_centres`, byte for byte, on the busy case and on A2's toys."""
    for start in (0, 1):
        kw = dict(block_sessions=SESSIONS + 1, budget=BUDGET)
        for limit in (53, HR.EXACT_BATCH):
            new = HR.exact_moments(BUSY, DAY_RULES, start, SESSIONS - start, limit=limit, **kw)
            old = HR.exact_moments(BUSY, DAY_RULES, start, SESSIONS - start, lean=False, **kw)
            assert set(new) == set(HR.DIM_NAMES) | {"total"} and _hex(new) == _hex(old)
            assert _hex(HR.expect_lean(BUSY, DAY_RULES, start, SESSIONS - start, limit=limit, **kw)) == \
                _hex(J.expect(BUSY, DAY_RULES, start, SESSIONS - start, **kw))
    plan = R.Plan(seed=S.issue("tests"), part=TP, history=0, starts=(0, 3, 9), seed_indices=range(4), horizon=H.HORIZON,
                  block_sessions=TINY_X.n_sessions, budget=H.BUDGET)
    for h in (0, 2):
        sch = _s1_case(h)
        f, b = sch[H.A2_PAIR[0].name], sch[H.A2_PAIR[1].name]
        for s in plan.starts:
            kw = dict(block_sessions=TINY_X.n_sessions, budget=H.BUDGET)
            assert _hex(HR.exact_moments(b, H.TOY_RULES_EXACT, s, H.HORIZON, limit=61, **kw)) == \
                _hex(HR.exact_moments(b, H.TOY_RULES_EXACT, s, H.HORIZON, lean=False, **kw))
        new = HR.exact_centres_lean(f, b, H.TOY_RULES_EXACT, plan)
        old = R.exact_centres(f, b, H.TOY_RULES_EXACT, plan)
        assert new.dtype == old.dtype and new.tobytes() == old.tobytes()


def test_a2_history_writes_the_old_programs_records(monkeypatch) -> None:
    """The records: `a2_history` on A2's toys with the lean program and with the old (`exact_moments(lean=False)` and
    the build's `exact_centres`) gives the same rows, premises, centres and fill summaries; so the records file's
    sha256 is unchanged (the runner's own frame, `scripts/h3a_a2_diag.rows_sha256`)."""
    from scripts import h3a_a2_diag as DIAG
    tasks = [DIAG.a2_task(h, part_id=TP, roles=ROLES, M=200, starts=(0, 1), j_prime=20, s1_params=TINY_X, cap_mb=1e9)
             for h in (0, 1)]
    new = [HR.a2_history(t) for t in tasks]
    monkeypatch.setattr(HR, "exact_moments", functools.partial(HR.exact_moments, lean=False))
    monkeypatch.setattr(HR, "exact_centres_lean",
                        lambda f, b, rules, plan, arm=J.ArmSpec(), on_step=None: R.exact_centres(f, b, rules, plan, arm))
    old = [HR.a2_history(t) for t in tasks]
    for a, b in zip(new, old):
        assert a["rows"] == b["rows"] and len(a["rows"]) == 18
        assert [repr(p) for p in a["premise"]] == [repr(p) for p in b["premise"]]
        assert repr(a["beside"]) == repr(b["beside"]) and a["fill"] == b["fill"]
        assert DIAG.rows_sha256(a, 20) == DIAG.rows_sha256(b, 20)


def test_the_lean_session_holds_one_batch_of_states_at_a_time(monkeypatch) -> None:
    """The point of E-305: no batch the merge receives, and no batch a trade branches, exceeds about the batch size
    (a batch is cut when it reaches `limit`, so it holds less than `limit` plus one branch), while the day's pre-merge
    set is many times larger."""
    seen = {"add": 0, "trade": 0}
    add, trade = HR._LeanMerge.add, HR._lean_trade

    def add_w(self, P, i0, labels):
        seen["add"] = max(seen["add"], len(P))
        return add(self, P, i0, labels)

    def trade_w(P, *a):
        seen["trade"] = max(seen["trade"], len(P))
        yield from trade(P, *a)
    monkeypatch.setattr(HR._LeanMerge, "add", add_w)
    monkeypatch.setattr(HR, "_lean_trade", trade_w)
    limit = 500
    L = J.fresh(1, DAY_RULES)
    pre = 0
    for k in range(1, SESSIONS + 1):
        L, _, n = HR._lean_session(L, BUSY.by_session.get(k - 1, ()), k, DAY_RULES, J.ArmSpec(), BUDGET, HR._paid_key,
                                   {}, limit, pay_close=k)
        pre = max(pre, n)
    assert pre > 50 * limit
    assert 0 < seen["add"] < 2 * limit and 0 < seen["trade"] < 2 * limit


def _paid_and_unpaid() -> J.Lanes:
    """Two funded accounts equal in every field the build's key reads, one whose first payout arrived at close 1 and
    one not yet paid (`test_h3a_run`'s B-2 (b) case): the payout bit's and the payout mass's test."""
    L = J.Lanes.concat([J.fresh(1, DAY_RULES), J.fresh(1, DAY_RULES)])
    L.phase = np.array([1, 1])
    L.floor = np.array([-DAY_RULES.funded_mll] * 2)
    L.first_pass = np.array([1, 1])
    L.first_pay = np.array([1, -1])
    L.w = np.array([0.5, 0.5])
    return L


def test_the_payout_case_closes_alike() -> None:
    """The paid and unpaid pair through the busy case's trades: the lean program keeps them as the old one does."""
    for paid in (True, False):
        assert _compare(HR, BUSY, DAY_RULES, J.ArmSpec(), 3, 97, paid, L0=_paid_and_unpaid()) is None


def test_a_denial_ladder_runs_the_old_program() -> None:
    """A payout that can be denied branches at the close; the lean session refuses it and `exact_moments` and
    `expect_lean` run the old program then (A2 never sets it)."""
    arm = J.ArmSpec(enforcement_q=0.2)
    with pytest.raises(ValueError, match="E-305"):
        HR._lean_session(J.fresh(1, DAY_RULES), (), 1, DAY_RULES, arm, BUDGET, HR._paid_key, {}, 10, pay_close=1)
    kw = dict(block_sessions=SESSIONS + 1, budget=BUDGET, arm=arm)
    assert _hex(HR.exact_moments(BUSY, DAY_RULES, 0, 3, **kw)) == _hex(HR.exact_moments(BUSY, DAY_RULES, 0, 3,
                                                                                         lean=False, **kw))
    assert _hex(HR.expect_lean(BUSY, DAY_RULES, 0, 3, **kw)) == _hex(J.expect(BUSY, DAY_RULES, 0, 3, **kw))


# --------------------------------------------------------------------------------------------- the mutants


def _mutant(name: str, old: str, new: str, monkeypatch) -> types.ModuleType:
    """The runner with one text replaced (found exactly once), loaded as a module of its own."""
    src = (ROOT / "scripts" / "h3a_run.py").read_text(encoding="utf-8")
    assert src.count(old) == 1, name
    mod = types.ModuleType(f"h3a_run_mutant_{name}")
    mod.__file__ = str(ROOT / "scripts" / "h3a_run.py")
    monkeypatch.setitem(sys.modules, mod.__name__, mod)
    exec(compile(src.replace(old, new), mod.__file__, "exec"), mod.__dict__)
    return mod


MUTANTS = {
    # the key drops one field the future reads (the account's phase)
    "key_drops_a_field": ("    return np.column_stack([J._state_key(L, rules, budget), (np.asarray(L.first_pay) > 0)",
                          "    return np.column_stack([J._state_key(L, rules, budget)[:, 1:], (np.asarray(L.first_pay) > 0)"),
    # the key drops the payout bit (the build's key: joins paid and unpaid states)
    "key_drops_the_payout_bit": (
        "    return np.column_stack([J._state_key(L, rules, budget), (np.asarray(L.first_pay) > 0).astype(float)])",
        "    return J._state_key(L, rules, budget)"),
    # the payout mass reads every paid state, not only the first payouts of this close
    "pay_reads_earlier_payouts": ("flag = (np.asarray(P.first_pay) == self.pay_close) if self.pay_close",
                                  "flag = (np.asarray(P.first_pay) > 0) if self.pay_close"),
    # a join before each trade branches (the batch merged by the close's key, which reads no intraday field: `day`,
    # `dead`, `stopped`), from the day's second trade on a join of states whose days differ
    "join_before_branching": (
        "        for P, i0, labels in stream:\n            for lv, code, parent, Q in _lean_trade(",
        "        for P, i0, labels in stream:\n            P = _merge_paid(P, rules, budget)\n"
        "            i0, labels = i0[: len(P)], [(a[: len(P)], c[: len(P)]) for a, c in labels]\n"
        "            for lv, code, parent, Q in _lean_trade("),
    # a join inside the day after a trade's branches, by a key with no intraday field
    "join_after_a_trade_without_intraday_fields": (
        "                yield Q, i0[parent], [(a[parent], c[parent]) for a, c in labels] + [",
        "                Q = _merge_paid(Q, rules, budget)\n                parent = parent[: len(Q)]\n"
        "                yield Q, i0[parent], [(a[parent], c[parent]) for a, c in labels] + ["),
    # the order: i0 made the most significant (the sums added in another order)
    "order_i0_first": ("        perm = np.lexsort(keys)\n", "        perm = np.lexsort(keys[1:] + keys[:1])\n"),
    # the order: a walk's barriers read descending (the representative and the sums in another order)
    "order_barriers_reversed": (
        "            rank[np.array([self.lv[j][float(x)] for x in vals], np.int64)] = np.arange(len(vals), dtype=np.int32)",
        "            rank[np.array([self.lv[j][float(x)] for x in vals], np.int64)] = np.arange(len(vals), dtype=np.int32)[::-1]"),
}


@pytest.mark.parametrize("name", sorted(MUTANTS))
def test_each_mutant_fails_the_bitwise_check(name, monkeypatch) -> None:
    """A positive control a mutant: each is caught by the comparisons above (the busy case and the paid and unpaid
    pair, by both keys), and the runner itself passes them on the same cases."""
    mod = _mutant(name, *MUTANTS[name], monkeypatch)
    got = [_compare(mod, BUSY, DAY_RULES, J.ArmSpec(), SESSIONS, 97, paid) for paid in (True, False)]
    got += [_compare(mod, BUSY, DAY_RULES, J.ArmSpec(), 3, 97, paid, L0=_paid_and_unpaid()) for paid in (True, False)]
    assert any(g is not None for g in got), name
    assert _compare(HR, BUSY, DAY_RULES, J.ArmSpec(), SESSIONS, 97, True) is None
