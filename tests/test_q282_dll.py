"""Q-282 (E-372 (7), E-384 (1)): Topstep's daily loss limit election on the survey's path (`extended/dll_election.py`,
`extended/survey_replay.py`, `extended/survey_runner.py`), after Q-203c's carried minors (E-402 (2);
`docs/reviews/Q203C_BUILD_REDTEAM_2026-12-10.md` m-1, m-2, m-3, m-5, m-6).

In this process, on synthetic inputs only (no engine, no bar): the election's terms from the verified entry and the
ledger (each quote held; a changed term, amount or cap refused); A14's levels; the job keys in the design; the elected
draw on fake accounts -- a trade sized to zero where the day's room binds ends the day, where the floor's binds it does
not (a mutant that never ends the day killed), the router's question at the session's room; the race log's phase check
naming the net-zero cause (m-5); the screen refusing a per-phase table (m-2).

In a child process (`tests/q282_child.py`, the vendored tree on its path, synthetic bars only): the election off is
master byte for byte (the Q-203c digests); the engine's limit on elected accounts (a day at the limit stops, the account
trades on); on the toy under the election every barrier, room, cap and size read against oracles stated apart from the
module; per-phase w, A17 and A12 compose with it; a mutant per rule killed; and the carried minors end to end.
"""
from __future__ import annotations

import json
import math
import subprocess
import sys
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pytest
import yaml

from extended import dll_election as DE
from extended import levers_terms as LT
from extended import survey_parts as SP
from extended import survey_route as SR
from extended import survey_screen as SCR

ROOT = Path(__file__).resolve().parent.parent
CHILD = ROOT / "tests" / "q282_child.py"
PH = {"evaluation": 1.5, "funded_open": 3.0, "funded_after": 1.0}


def _child(arg: str) -> dict:
    r = subprocess.run([sys.executable, str(CHILD), arg], cwd=ROOT, capture_output=True, text=True, timeout=1500)
    out = json.loads(r.stdout.strip().splitlines()[-1])
    assert (r.returncode == 0) == bool(out["ok"]), r.stderr[-1500:]
    return out


def _ledger(key: str):
    doc = yaml.safe_load((ROOT / "vendor" / "stage2" / "config" / "rules.yaml").read_text(encoding="utf-8"))
    for section in doc.values():
        if isinstance(section, dict) and key in section:
            assert section[key]["status"] == "verified", key
            return section[key]["value"]
    raise KeyError(key)


def _terms():
    value = LT.record_value(DE.RULE_KEY)
    quote = str(LT.record_entry(DE.RULE_KEY)["quote"])
    return value, quote, float(_ledger(DE.AMOUNT_KEY)), float(_ledger("xfa_std_cap")), float(_ledger("xfa_cons_cap"))


# ------------------------------------------------------------------------------------------------ the terms


def test_the_election_is_read_from_the_verified_entry_and_the_ledger():
    value, quote, amount, std, cons = _terms()
    e = DE.check_terms(value, quote, amount=amount, std_cap=std, cons_cap=cons)
    assert e.dll == amount and e.std_cap == DE.DOUBLES * std and e.cons_cap == DE.DOUBLES * cons
    assert e.cap("standard") == e.std_cap and e.cap("consistency") == e.cons_cap
    assert DE.RULE_KEY in e.source and DE.AMOUNT_KEY in e.source


@pytest.mark.parametrize("change, why", [
    ("term", "lacks the terms"),
    ("amount", "quoted 50K limit"),
    ("engine_cap", "the engine's is"),
    ("not_double", "is not double"),
    ("no_row", "quotes no 50K"),
])
def test_a_changed_term_amount_or_cap_is_refused(change, why):
    value, quote, amount, std, cons = _terms()
    if change == "term":
        value = str(value).replace("doubles_both_payout_caps", "raises_both_payout_caps")
    elif change == "amount":
        amount += 1.0
    elif change == "engine_cap":
        std += 1.0
    elif change == "not_double":
        quote = quote.replace('"$50K | Standard | $2,000 | $4,000"', '"$50K | Standard | $2,000 | $3,000"')
        assert '"$50K | Standard | $2,000 | $3,000"' in quote          # the planted change took
    elif change == "no_row":
        quote = quote.replace("$50K | Consistency", "$50K | Other")
    with pytest.raises(DE.ElectionRefused, match=why):
        DE.check_terms(value, quote, amount=amount, std_cap=std, cons_cap=cons)


def test_a14_reads_its_levels():
    assert DE.level(None) == DE.BASE == "none" and DE.level(("elected",)) == DE.ELECTED
    with pytest.raises(DE.ElectionRefused, match="A14 is one of"):
        DE.level("on")


def test_the_job_keys_ride_in_the_design_and_never_reach_the_route():
    """m-1: the per-phase w and A14 are keys of the design dict (the survey's ids and caches key on it), dropped by
    `survey_parts.expand` before the route reads the design."""
    assert SP.DLL_KEY == DE.DESIGN_KEY and SP.JOB_KEYS == (SP.PHASE_W_KEY, SP.DLL_KEY)
    from extended import search_space as SS

    d = {"S2": 1.5, "A3": "one"}
    ids = {SS.design_id(d), SS.design_id({**d, "phase_w": PH}), SS.design_id({**d, "phase_w": {**PH, "funded_open": 2.0}}),
           SS.design_id({**d, "A14": "elected"})}
    assert len(ids) == 4


# ------------------------------------------------------------------------------------------------ the elected draw


class _Inner:
    """A vendored draw's stand-in: sizes `rpc` dollars a micro against the room it is handed; unsized below one."""

    def __init__(self, rpc: float = 10.0, router=None):
        self.rpc, self.calls, self.stats, self.last_trade, self.floors = rpc, 0, SimpleNamespace(unsized=0), None, []
        self.router, self.key, self.kind = router, ("combine", 0), "combine"

    def __call__(self, n, day, slot, cushion, **kw):
        self.calls += 1
        room = float(np.asarray(cushion).ravel()[0])
        if room < self.rpc:
            self.stats.unsized += 1
            self.last_trade = {"room": room, "unsized": True}
            return np.array([math.nan])
        self.last_trade = {"room": room}
        return np.array([-self.rpc])

    def begin_session(self, balance, floor):
        pass

    def can_take(self, h, j, balance, floor):
        self.floors.append(float(floor))
        return True


class _Router:
    def __init__(self):
        self.asked = {}

    def register(self, key, draw):
        self.asked[key] = draw


def _elected(inner, *, B=1500.0, F=0.0, dll=1000.0, cls=DE.ElectedDraw):
    e = DE.Election(dll, 4000.0, 6000.0, "test")
    d = cls(inner, e)
    acct = SimpleNamespace(B=B, F=F, dll=dll, draw=d)
    d.bind_account(acct)
    d.begin_session(balance=B, floor=F)
    return d, acct


def _ends_the_day(cls=DE.ElectedDraw) -> tuple[bool, bool]:
    """(the day's room binds: later calls reach the draw?, the floor's room binds: later calls reach the draw?)."""
    out = []
    for B in (1500.0, 5.0):                                  # cushion 1500 (the day binds at a room of 5) / 5 (floor)
        inner = _Inner()
        d, _ = _elected(inner, B=B, cls=cls)
        d(1, 0, 0, np.array([5.0]))                          # sized to zero
        n = inner.calls
        got = d(1, 0, 1, np.array([500.0 if B > 5 else 5.0]))
        out.append(inner.calls > n)
        if B > 5:
            assert math.isnan(float(got[0])) and inner.last_trade is None and d.day_ends == 1
            d.begin_session(balance=B, floor=0.0)            # the next session trades again
            d(1, 1, 0, np.array([500.0]))
            assert inner.calls == n + 1
    return out[0], out[1]


def test_a_trade_sized_to_zero_against_the_days_room_ends_the_day_not_against_the_floors():
    day_binds_reaches, floor_binds_reaches = _ends_the_day()
    assert day_binds_reaches is False and floor_binds_reaches is True


def test_a_mutant_that_never_ends_the_day_is_killed():
    class Never(DE.ElectedDraw):
        def __call__(self, *a, **k):
            out = super().__call__(*a, **k)
            object.__setattr__(self, "_ended", False)
            return out

    with pytest.raises(AssertionError):
        _ends_the_day(Never)


def test_the_elected_draw_reports_the_binding_barrier_and_refuses_a_misuse():
    inner = _Inner()
    d, acct = _elected(inner, B=1500.0)
    d(1, 0, 0, np.array([1000.0]))
    assert inner.last_trade["dll_day_binds"] is True and inner.last_trade["dll_cushion"] == 1500.0
    acct.B = 800.0
    d(1, 0, 1, np.array([800.0]))
    assert inner.last_trade["dll_day_binds"] is False
    with pytest.raises(DE.ElectionRefused, match="bound already"):
        d.bind_account(SimpleNamespace(B=0.0, F=0.0, dll=1000.0))
    with pytest.raises(DE.ElectionRefused, match="carries the limit"):
        DE.ElectedDraw(_Inner(), DE.Election(1000.0, 4000.0, 6000.0, "t")).bind_account(
            SimpleNamespace(B=0.0, F=0.0, dll=500.0))
    with pytest.raises(DE.ElectionRefused, match="before its account bound it"):
        DE.ElectedDraw(_Inner(), DE.Election(1000.0, 4000.0, 6000.0, "t"))(1, 0, 0, np.array([1.0]))
    with pytest.raises(DE.ElectionRefused, match="second trade"):
        d(1, 0, 2, np.array([1.0]), stretch=True)


def test_the_router_asks_at_the_sessions_room():
    """The vendored draw wrapped directly: the router is handed the elected draw, and its question reads the room the
    session starts with -- min(the cushion, the limit)."""
    r = _Router()
    inner = _Inner(router=r)
    d, _ = _elected(inner)
    assert r.asked[inner.key] is d
    d.can_take(0, 0, 1500.0, 0.0)
    d.can_take(0, 0, 800.0, 0.0)
    assert inner.floors == [500.0, 0.0]


# ------------------------------------------------------------------------------------------------ m-5, m-2 (in process)


def test_the_phase_check_names_the_net_zero_cause():
    """m-5: a booked funded trade that nets exactly $0 leaves the balance at the start; the policy asks the opening's w
    again and the log check refuses it loud, naming why."""
    own = {(i, 0): 1.5 for i in range(5)}
    log = [{"i": 1, "j": 0, "acct": ("funded", 0), "R": 3.0, "out": 0.0, "law": "race"},
           {"i": 2, "j": 0, "acct": ("funded", 0), "R": 3.0, "out": 5.0, "law": "race"}]
    with pytest.raises(SR.RouteRefused, match=r"netted exactly \$0.*under half a cent"):
        SR.check_phase_rr(log, own, SR.PhaseW(**PH))
    log[1]["R"] = 1.5                                       # another wrong w: refused, without the cause
    with pytest.raises(SR.RouteRefused) as e:
        SR.check_phase_rr(log, own, SR.PhaseW(**PH))
    assert "netted" not in str(e.value)


def test_the_screen_refuses_a_per_phase_table_by_name():
    """m-2: the screen's keys read every row at the evaluation's w; a per-phase table is refused."""
    t = SimpleNamespace(phase_w=SR.PhaseW(**PH), trades=[], aux=[])
    with pytest.raises(SCR.ScreenRefused, match="Q-203c m-2"):
        SCR.route_table_keys(t, years=("2021",), band=(0.0, 1.0))
    with pytest.raises(SCR.ScreenRefused, match="Q-203c m-2"):
        SCR.route_report(t, (("2021-01-04", "2021-12-31"),), band=(0.0, 1.0))


# ------------------------------------------------------------------------------------------------ the engine (child)


def test_the_election_off_is_master_byte_for_byte():
    out = _child("off")
    assert out["ok"], out


def test_the_engines_limit_on_elected_accounts():
    out = _child("accounts")
    assert out["ok"], out


def test_the_election_on_the_toy_holds_every_oracle():
    out = _child("elected")
    assert out["ok"], out
    c = out["counts"]
    assert c["day_binds"] > 0 and c["limit_days"] > 0 and c["limit_days_continued"] > 0
    assert c["above_base_cap"] > 0 and c["race_day_binding"] > 0 and c["fractional_L"] > 0


def test_a17_under_the_election():
    out = _child("a17")
    assert out["ok"], out
    for rule, c in out["counts"].items():
        assert c["checked"] > 0 and c["funded_cut"] > 0 and c["eval_day_bound"] > 0, rule
    # the cushion-bound case: the floor rules scale the risk by cushion / start (<= the cushion by construction), so
    # only the target rule's size can exceed the cushion and be bound by it -- it must, on the toy
    assert out["counts"]["target"]["eval_cushion_bound"] > 0
    assert out["counts"]["floor"]["eval_cushion_bound"] == 0 and out["counts"]["floor_target"]["eval_cushion_bound"] == 0


def test_per_phase_w_a12_and_the_election_compose():
    out = _child("compose")
    assert out["ok"], out
    assert out["counts"]["reactivations"] > 0 and out["counts"]["day_binds"] > 0


def test_a_mutant_per_rule_is_killed():
    out = _child("mutants")
    assert out["ok"], out
    assert len(out["killed"]) == 7 and all(out["killed"].values())


def test_the_carried_minors_end_to_end():
    out = _child("minors")
    assert out["ok"], out
    assert out["unbooked_openings"] > 0


def test_the_fast_evaluator_and_the_playbook_refuse_the_election():
    out = _child("refusals")
    assert out["ok"], out
