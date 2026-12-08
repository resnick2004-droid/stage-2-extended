"""Q-203b (the lead's ruling, 2026-12-07; E-261, Q-203): A15 (routing) and A17 (the state rule) wired into the survey's
executor -- `survey_runner.routing_rule` (A15's levels onto the vendored D-568 rules) and `survey_replay.StateSizedDraw`
(A17's `lever_space.state_risk` on every account's draw).

In this process, on synthetic draws only (no engine, no bar): A15's map is the ruling's, refused off it and for
`closest_to_target` on the Consistency path; A17's terms are the verified rules'; the wrapper applies the state rule's
risk in the call (the cushion at the trade) and in `can_take` (the router's state), restores the leg's risk after,
refuses what it cannot stand behind; and each planted mutant of the wrapper fails these checks.

In a child process (`tests/q203b_child.py`, the vendored tree on its path, synthetic bars only): the bases add nothing
to the job; each A15 level's offer order on synthetic accounts through the vendored router, and a mutant map killed for
every level; each A17 rule's size on every booked trade of the toy job against the rule recomputed from the ledger; the
conduct guards (one position at a time, no copied trade) still hold under every level and rule.
"""
from __future__ import annotations

import inspect
import json
import math
import subprocess
import sys
import types
from pathlib import Path

import numpy as np
import pytest

from extended import lever_space as LS
from extended import survey_replay as SRP
from extended import survey_runner as RN

ROOT = Path(__file__).resolve().parent.parent
CHILD = ROOT / "tests" / "q203b_child.py"
TV = 0.5                                    # a synthetic micro's dollars a tick (the fakes' own unit, no rule)


def _child(arg: str) -> dict:
    r = subprocess.run([sys.executable, str(CHILD), arg], cwd=ROOT, capture_output=True, text=True, timeout=1500)
    out = json.loads(r.stdout.strip().splitlines()[-1])
    assert (r.returncode == 0) == bool(out["ok"]), r.stderr[-1500:]
    return out


# ------------------------------------------------------------------------------------------------ A15: the map


def test_a15_levels_are_the_rulings_and_map_onto_the_vendored_rules():
    assert RN.ROUTING == {"longest_waiting": None, "round_robin": "fixed_order", "closest_to_target": "closest_to_goal",
                          "most_room": "most_room", "funded_first": "funded_first",
                          "evaluation_first": "combine_first"}
    assert RN.ROUTING_BASE == RN.HELD_CELLS["A15"] == LS.held_value("A15")
    for level, rule in RN.ROUTING.items():
        assert RN.routing_rule(level, a5="standard") == rule
        assert RN.routing_rule((level,), a5="standard") == rule            # a fixed lever's one cell
        assert RN.routing_level(rule) == level
        assert level in RN.ROUTING_TEXT
    for dropped in ("by_component", "value_map", "random", "fixed_order"):
        with pytest.raises(RN.RunnerRefused, match="A15 is one of"):
            RN.routing_rule(dropped, a5="standard")


def test_closest_to_target_on_the_consistency_path_is_refused_by_name():
    with pytest.raises(RN.RunnerRefused, match="closest_to_target.*consistency"):
        RN.routing_rule("closest_to_target", a5="consistency")
    for level in set(RN.ROUTING) - {"closest_to_target"}:
        assert RN.routing_rule(level, a5="consistency") == RN.ROUTING[level]


def test_the_held_rows_stay_held_in_the_space():
    """The lead's ruling: `DECLARED` and `HELD_UNTIL_WIRED` unchanged in this commit (the full-scope family
    re-declares them)."""
    assert set(LS.HELD_UNTIL_WIRED) == {"A15", "A17"}
    assert LS.declared("rotations") == ("longest_waiting", "round_robin", "by_component")
    assert RN.WIRED == ("A15", "A17") and all(k in RN.HELD_CELLS for k in RN.WIRED)


# ------------------------------------------------------------------------------------------------ A17: the terms


def test_a17_terms_are_the_verified_rules():
    goal, mll, f0 = (float(LS.rule(k)) for k in ("combine_profit_target", "combine_mll", "xfa_mll_start"))
    from extended import modes_rules as MR
    from extended import modes_terms as M

    for a4 in SRP.A4_CONFIG:
        for a5, mode in SRP.A5_MODE.items():
            s = SRP.state_sizing("floor", a4=a4, a5=a5, tick_value=TV)
            assert s.terms["combine"] == SRP.StateTerms(goal, mll)
            assert s.terms["funded"] == SRP.StateTerms(MR.b_star(M.funded_terms(mode))["b_star"], -f0)
    assert SRP.state_sizing("none", a4="standard", a5="standard", tick_value=TV) is None
    assert SRP.state_sizing(("none",), a4="standard", a5="standard", tick_value=TV) is None
    with pytest.raises(SRP.ReplayRefused, match="A17 is one of"):
        SRP.state_sizing("half", a4="standard", a5="standard", tick_value=TV)
    with pytest.raises(SRP.ReplayRefused, match="other than"):
        SRP.StateSizing("none", TV, {"combine": SRP.StateTerms(1, 1), "funded": SRP.StateTerms(1, 1)})
    bad = types.SimpleNamespace(profit_target=goal + 1, mll=mll, xfa_mll_start=f0)
    with pytest.raises(SRP.ReplayRefused, match="are not the modes'"):
        SRP.state_sizing("floor", a4="standard", a5="standard", tick_value=TV, rules=bad)
    with pytest.raises(SRP.ReplayRefused, match="is a StateSizing"):
        SRP.check_state_sizing({"rule": "floor"})


# ------------------------------------------------------------------------------------------------ A17: the wrapper


class FakeRouter:
    def __init__(self, j: int = 0):
        self.registered: dict = {}
        self.j = j

    def register(self, key, draw):
        self.registered[key] = draw

    def trade_index(self, key, t, slot):
        return self.j if slot == 0 else None


class FakeDraw:
    """A `TierSizedDraw`'s surface the wrapper reads: its kind, the log's risk a micro, the table, the router, the
    state's R and its target risk; each call and `can_take` records the target risk it saw."""

    def __init__(self, kind: str, stop_ticks: int, *, rr: float | None = 2.0, base: float = 400.0, router=None,
                 report_j: int | None = None):
        self.kind, self._rr, self.target_risk = kind, rr, float(base)
        self._rpc = [np.array([stop_ticks * TV, (stop_ticks + 3) * TV])]
        self._pnl = [np.array([1.0, 1.0])]
        self.table = types.SimpleNamespace(historical_day=lambda t: 0)
        self.relative_days, self.start_day = False, 0
        self.router, self.key = router, (kind, 0)
        if router is not None:
            router.register(self.key, self)
        self.seen: list = []
        self.last_trade = None
        self.report_j = report_j

    def begin_session(self, balance, floor):
        self.seen.append(("begin", balance, floor))

    def __call__(self, n, day, slot, cushion, **kw):
        self.seen.append(("call", self.target_risk, kw))
        j = slot if self.router is None else self.router.trade_index(self.key, day, slot)
        self.last_trade = {"historical_day": 0, "trade_index": j if self.report_j is None else self.report_j}
        return np.array([0.0])

    def can_take(self, h, j, balance, floor):
        self.seen.append(("can_take", self.target_risk))
        return True


def _floor_rule(r, room, start):
    return r * max(0.0, min(1.0, room / start))


def _target_rule(r, to_goal, stop, rr):
    win = math.floor(rr * stop + 1e-9) * TV
    return r if to_goal <= 0 else min(r, math.ceil(to_goal / win - 1e-9) * stop * TV)


def _one(r, stop):
    return min(stop * TV, r)


def _expected(rule, kind, r, *, balance, room, stop, rr, terms):
    t = terms[kind]
    out = r
    if rule in ("floor", "floor_target"):
        out = min(out, _floor_rule(r, room, t.start_room))
    if rule in ("target", "floor_target"):
        out = min(out, _target_rule(r, t.goal - balance, stop, rr))
    return max(out, _one(r, stop))


CASES = [  # (kind, floor at the session, cushion at the trade, stop ticks, R)
    ("combine", -2000.0, 900.0, 40, 2.0), ("combine", -1500.0, 2400.0, 25, 1.5), ("combine", -2000.0, 4980.0, 40, 3.0),
    ("funded", -2000.0, 600.0, 60, 1.0), ("funded", 0.0, 3990.0, 30, 2.5), ("funded", -2000.0, 1.0, 50, 2.0),
    # the target rule binding strictly between one micro and the leg's risk (what is left to the goal a few wins)
    ("combine", -2000.0, 4800.0, 40, 2.0), ("funded", -2000.0, 5700.0, 30, 2.5),
]


def _terms() -> dict:
    """The Standard paths' terms stated apart from the module: the verified rules, and b* by `modes_rules`."""
    from extended import modes_rules as MR
    from extended import modes_terms as M

    goal, mll, f0 = (float(LS.rule(k)) for k in ("combine_profit_target", "combine_mll", "xfa_mll_start"))
    return {"combine": SRP.StateTerms(goal, mll),
            "funded": SRP.StateTerms(float(MR.b_star(M.funded_terms("TS/std"))["b_star"]), -f0)}


def check_wrapper(mod) -> list[str]:
    """The wrapper's contract on the fakes (`mod` a survey_replay module, the real one or a mutant): the failures."""
    bad: list[str] = []
    terms = _terms()
    for rule in ("floor", "target", "floor_target"):
        spec = mod.state_sizing(rule, a4="standard", a5="standard", tick_value=TV)
        for kind, floor, cushion, stop, rr in CASES:
            base = 400.0
            inner = FakeDraw(kind, stop, rr=rr, base=base)
            w = spec.wrap(inner)
            w.begin_session(balance=floor + 123.0, floor=floor)        # the session's balance: not the trade's
            w(1, 0, 0, np.array([cushion]), need=7.0)
            want = _expected(rule, kind, base, balance=floor + cushion, room=cushion, stop=stop, rr=rr,
                             terms=terms)
            got = inner.seen[-1]
            if got[0] != "call" or not abs(got[1] - want) <= 1e-9 or got[2] != {"need": 7.0}:
                bad.append(f"{rule} {kind} call: saw {got}, want risk {want}")
            if inner.target_risk != base:
                bad.append(f"{rule} {kind}: the leg's risk not restored ({inner.target_risk})")
            if (inner.last_trade.get("state_rule"), inner.last_trade.get("state_base_risk")) != (rule, base):
                bad.append(f"{rule} {kind}: the trade's record carries no rule or leg risk")
            # the router's question: the state it holds (balance and floor at the session's start)
            bal, fl = floor + cushion / 2.0, floor
            w.can_take(0, 1, bal, fl)
            want = _expected(rule, kind, base, balance=bal, room=bal - fl, stop=stop + 3, rr=rr, terms=terms)
            got = inner.seen[-1]
            if got[0] != "can_take" or not abs(got[1] - want) <= 1e-9:
                bad.append(f"{rule} {kind} can_take: saw {got}, want risk {want}")
            if inner.target_risk != base:
                bad.append(f"{rule} {kind}: the leg's risk not restored after can_take")
    return bad


def test_the_wrapper_sizes_by_the_state_in_the_call_and_in_can_take():
    assert check_wrapper(SRP) == []


def test_the_rule_moves_the_size_on_these_cases():
    """A check that can fail: on the cases the state rules size below the leg's risk somewhere, and differ."""
    sizes = {}
    for rule in ("floor", "target", "floor_target"):
        spec = SRP.state_sizing(rule, a4="standard", a5="standard", tick_value=TV)
        sizes[rule] = [spec.risk(k, 400.0, balance=f + c, room=c, stop_ticks=s, rr=rr) for k, f, c, s, rr in CASES]
    assert any(x < 400.0 for x in sizes["floor"]) and any(x < 400.0 for x in sizes["target"])
    assert sizes["floor"] != sizes["target"]
    assert all(abs(min(a, b) - c) <= 1e-9 for a, b, c in zip(sizes["floor"], sizes["target"], sizes["floor_target"]))


def test_the_wrapper_registers_itself_and_refuses_what_it_cannot_stand_behind():
    spec = SRP.state_sizing("floor", a4="standard", a5="standard", tick_value=TV)
    router = FakeRouter()
    inner = FakeDraw("combine", 40, router=router)
    w = spec.wrap(inner)
    assert router.registered[("combine", 0)] is w and SRP.base_draw(w) is inner and SRP.base_draw(inner) is inner
    with pytest.raises(SRP.ReplayRefused, match="before begin_session"):
        w(1, 0, 0, np.array([100.0]))
    w.begin_session(balance=0.0, floor=-2000.0)
    with pytest.raises(SRP.ReplayRefused, match="second trade"):
        w(1, 0, 0, np.array([100.0]), stretch=True)
    for fn in (w.can_stretch, w.trade_dollars):
        with pytest.raises(SRP.ReplayRefused, match="D-368"):
            fn(0, 0, 0.0, -2000.0)
    assert w(1, 0, 1, np.array([100.0])) is not None and inner.seen[-1][1] == 400.0   # no trade: the leg's risk
    lying = FakeDraw("combine", 40, report_j=1)
    lw = spec.wrap(lying)
    lw.begin_session(balance=0.0, floor=-2000.0)
    with pytest.raises(SRP.ReplayRefused, match="A17 sized"):
        lw(1, 0, 0, np.array([100.0]))
    no_r = spec.wrap(FakeDraw("combine", 40, rr=None))
    no_r.begin_session(balance=0.0, floor=-2000.0)
    with pytest.raises(SRP.ReplayRefused, match="no R"):
        no_r(1, 0, 0, np.array([100.0]))
    odd = FakeDraw("combine", 40)
    odd._rpc = [np.array([40.25 * TV, 1.0])]
    ow = spec.wrap(odd)
    ow.begin_session(balance=0.0, floor=-2000.0)
    with pytest.raises(SRP.ReplayRefused, match="whole ticks"):
        ow(1, 0, 0, np.array([100.0]))
    fixed = FakeDraw("combine", 40)
    fixed._rpc = None
    with pytest.raises(SRP.ReplayRefused, match="fixed risk"):
        spec.wrap(fixed)
    other = FakeDraw("combine", 40)
    other.kind = "flip"
    with pytest.raises(SRP.ReplayRefused, match="combine or funded"):
        spec.wrap(other)


#: planted defects of the wrapper (old text -> new), each of which `check_wrapper` must catch
WRAPPER_MUTANTS = {
    "room at the session's start": ("risk = self._risk(h, j, floor + room, room)",
                                    "risk = self._risk(h, j, floor + room, room + 123.0)"),
    "balance at the session's start": ("risk = self._risk(h, j, floor + room, room)",
                                       "risk = self._risk(h, j, floor + 123.0, room)"),
    "can_take unsized": ("        inner.target_risk = risk\n        try:\n            return bool(",
                         "        inner.target_risk = base\n        try:\n            return bool("),
    "the call unsized": ("        inner.target_risk = risk\n        try:\n            out = inner(",
                         "        inner.target_risk = base\n        try:\n            out = inner("),
    "not restored": ("        finally:\n            inner.target_risk = base\n        lt = ",
                     "        finally:\n            pass\n        lt = "),
    "the funded goal the evaluation's": ('"funded": StateTerms(float(MR.b_star(f)["b_star"])',
                                         '"funded": StateTerms(float(t.target)'),
    "the target at R plus one": ("target = int(math.floor(float(rr) * int(stop_ticks) + 1e-9))",
                                 "target = int(math.floor((float(rr) + 1.0) * int(stop_ticks) + 1e-9))"),
    "the stop off by a tick": ("        s = int(round(x))\n", "        s = int(round(x)) + 1\n        x = float(s)\n"),
}


def _mutant(old: str, new: str):
    src = inspect.getsource(SRP)
    assert src.count(old) == 1, old
    name = "survey_replay_q203b_mutant"
    mod = types.ModuleType(name)
    mod.__dict__["__file__"] = SRP.__file__
    sys.modules[name] = mod                                  # the dataclasses resolve their module by name
    try:
        exec(compile(src.replace(old, new), name, "exec"), mod.__dict__)
    finally:
        del sys.modules[name]
    return mod


@pytest.mark.parametrize("name", sorted(WRAPPER_MUTANTS))
def test_each_wrapper_mutant_is_killed(name):
    """Killed by the checks' own comparison, never by a crash (the mutant module builds and runs)."""
    old, new = WRAPPER_MUTANTS[name]
    bad = check_wrapper(_mutant(old, new))
    assert bad, f"the mutant {name!r} passed the wrapper's checks"


def test_the_unchanged_source_passes_through_the_mutant_harness():
    """The harness's control: the module re-executed unchanged passes (so a kill is the planted defect's)."""
    assert check_wrapper(_mutant("TICK_TOL = 1e-9", "TICK_TOL = 1e-9")) == []


# ------------------------------------------------------------------------------------------------ the engine (child)


def test_the_bases_add_nothing_and_every_level_reaches_the_job():
    out = _child("mapping")
    assert out["ok"], out["problems"]
    assert out["levels"] == sorted(RN.ROUTING) and out["rules"] == ["floor", "floor_target", "target"]


def test_each_a15_level_offers_the_trade_in_its_order_and_each_mutant_map_is_killed():
    out = _child("routing")
    assert out["ok"], out["problems"]
    orders = {tuple(tuple(k) for k in v) for v in out["orders"].values()}
    assert len(orders) == len(RN.ROUTING) == len(out["orders"])                  # one distinct order a level
    assert out["mutants_killed"] == len(RN.ROUTING)


def test_each_a17_rule_sizes_every_booked_trade_by_its_state():
    out = _child("state")
    assert out["ok"], out["problems"]
    for rule in ("floor", "target", "floor_target"):
        assert out["checked"][rule] > 0 and out["below_leg"][rule] > 0, (rule, out)
    assert out["control_fails"] > 0                              # the oracle fails the base's own sizes


def test_the_conduct_guards_still_refuse_under_every_level_and_rule():
    out = _child("conduct")
    assert out["ok"], out["problems"]
    assert out["runs"] == len(RN.ROUTING) + 3 and out["taken"] > 0
    assert out["routers"] == {lv: RN.ROUTING[lv] for lv in RN.ROUTING}
    assert out["differ"], "the levels move the taken trades somewhere (a check that can fail)"
