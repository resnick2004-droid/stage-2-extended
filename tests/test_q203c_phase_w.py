"""Q-203c (E-374 (6); the Q-203b red team's m-1, m-3, m-5): per-phase reward-to-risk -- a w for the evaluation, the
funded account's opening trade and the funded trades after it -- through `extended/survey_route.py` and
`extended/survey_runner.py`.

In this process, on synthetic inputs only (no engine, no bar): `PhaseW` and `phase_w_of` (one w for all phases is the
one-w rule, None; the evaluation's w is S2; every w positive), and the race log's phase check `check_phase_rr` on
synthetic logs -- the opening's w until the account books a trade (a missed one books nothing), the after's on every
later one, the evaluation's on every evaluation, each account its own -- each planted wrong log refused.

In a child process (`tests/q203c_child.py`, the vendored tree on its path, synthetic bars only): the one-w default
reproduces master's records byte for byte (a digest pinned at 12ae7b2); one w for all phases is the one-w job, route
and table object for object; under a per-phase w every booked trade of the toy -- evaluations, funded openings and the
trades after them, accounts crossing every boundary -- is read at its phase's w, by an oracle from the ledger; a mutant
per change killed; the conduct guards and the refusals hold; the vendored router asks A17's wrapper (m-5).
"""
from __future__ import annotations

import json
import math
import subprocess
import sys
from pathlib import Path

import pytest

from extended import survey_route as SR

ROOT = Path(__file__).resolve().parent.parent
CHILD = ROOT / "tests" / "q203c_child.py"
PH = {"evaluation": 1.5, "funded_open": 3.0, "funded_after": 1.0}     # Stage 1's map, as the tests' phases


def _child(arg: str) -> dict:
    r = subprocess.run([sys.executable, str(CHILD), arg], cwd=ROOT, capture_output=True, text=True, timeout=1500)
    out = json.loads(r.stdout.strip().splitlines()[-1])
    assert (r.returncode == 0) == bool(out["ok"]), r.stderr[-1500:]
    return out


# ------------------------------------------------------------------------------------------------ PhaseW


def test_phase_w_reads_each_phase():
    pw = SR.PhaseW(**PH)
    assert pw.ws == (1.0, 1.5, 3.0) and not pw.one
    assert pw.allowed("combine") == (1.5,) and pw.allowed("funded") == (1.0, 3.0)
    assert pw.of("combine", 0) == pw.of("combine", 7) == 1.5
    assert pw.of("funded", 0) == 3.0 and pw.of("funded", 1) == pw.of("funded", 9) == 1.0
    assert pw.as_dict() == PH
    with pytest.raises(SR.RouteRefused, match="no phase"):
        pw.of("paid", 0)
    with pytest.raises(SR.RouteRefused, match="no phase"):
        pw.allowed("xfa")


@pytest.mark.parametrize("bad", [0.0, -1.0, float("nan"), float("inf"), True, "3"])
def test_every_phase_w_is_positive_and_finite(bad):
    with pytest.raises(SR.RouteRefused, match="positive and finite"):
        SR.PhaseW(1.5, bad, 1.0)


def test_one_w_for_all_phases_is_the_one_w_rule():
    assert SR.phase_w_of(None, 1.5) is None
    assert SR.phase_w_of({k: 1.5 for k in PH}, 1.5) is None
    assert SR.phase_w_of(SR.PhaseW(2.0, 2.0, 2.0), 2.0) is None
    got = SR.phase_w_of(PH, 1.5)
    assert isinstance(got, SR.PhaseW) and got.as_dict() == PH
    assert SR.phase_w_of(got, 1.5) is got


def test_the_evaluation_w_is_s2_and_the_phases_are_named():
    with pytest.raises(SR.RouteRefused, match="S2"):
        SR.phase_w_of(PH, 2.0)
    with pytest.raises(SR.RouteRefused, match="S2"):
        SR.phase_w_of({k: 2.0 for k in PH}, 1.5)                 # one w, but not the design's S2
    with pytest.raises(SR.RouteRefused, match="exactly the phases"):
        SR.phase_w_of({"evaluation": 1.5, "funded_open": 3.0}, 1.5)
    with pytest.raises(SR.RouteRefused, match="exactly the phases"):
        SR.phase_w_of({**PH, "paid": 1.0}, 1.5)
    with pytest.raises(SR.RouteRefused, match="a PhaseW or a mapping"):
        SR.phase_w_of((1.5, 3.0, 1.0), 1.5)


# ------------------------------------------------------------------------------------------------ the log's check


OWN = {(i, 0): 1.5 for i in range(20)}
C0, F0, F1 = ("combine", 0), ("funded", 0), ("funded", 1)


def rec(i: int, acct, R: float, out: float = 10.0) -> dict:
    return {"i": i, "j": 0, "acct": acct, "R": R, "out": out, "law": "race" if math.isfinite(out) else "missed"}


def test_the_log_check_reads_each_record_at_its_phase():
    log = [rec(0, C0, 1.5), rec(1, C0, 1.5, -5.0), rec(2, F0, 3.0), rec(3, F1, 3.0, -2.0), rec(4, F0, 1.0),
           rec(5, F1, 1.0), rec(6, F0, 1.0)]
    n = SR.check_phase_rr(log, OWN, SR.PhaseW(**PH))
    assert n == {"evaluation": 2, "funded_open": 2, "funded_after": 3, "booked": 7}


def test_a_trade_that_books_nothing_leaves_the_opening_next():
    """A missed or day-ended record (its `out` NaN) books nothing: the account's next trade is still its opening."""
    pw = SR.PhaseW(**PH)
    n = SR.check_phase_rr([rec(2, F0, 3.0, float("nan")), rec(3, F0, 3.0), rec(4, F0, 1.0)], OWN, pw)
    assert n == {"evaluation": 0, "funded_open": 2, "funded_after": 1, "booked": 2}
    with pytest.raises(SR.RouteRefused, match="funded_open"):    # a mutant that counted the missed one as booked
        SR.check_phase_rr([rec(2, F0, 3.0, float("nan")), rec(3, F0, 1.0)], OWN, pw)


@pytest.mark.parametrize("log, why", [
    ([rec(2, F0, 3.0), rec(3, F0, 3.0)], "funded_after"),          # the opening's w on the second funded trade
    ([rec(2, F0, 1.5)], "funded_open"),                           # the evaluation's w after the pass
    ([rec(2, F0, 1.0)], "funded_open"),                           # the after's w on the opening
    ([rec(0, C0, 3.0)], "evaluation"),                            # an evaluation at a funded w
    ([rec(2, F0, 3.0), rec(3, F1, 1.0)], "funded_open"),          # one account's opening read as another's
    ([{**rec(2, F0, 3.0), "R": None}], "funded_open"),            # no R
])
def test_each_wrong_log_is_refused(log, why):
    with pytest.raises(SR.RouteRefused, match=why):
        SR.check_phase_rr(log, OWN, SR.PhaseW(**PH))


def test_a_record_outside_the_route_or_without_an_account_is_refused():
    pw = SR.PhaseW(**PH)
    with pytest.raises(SR.RouteRefused, match="not one of the route's"):
        SR.check_phase_rr([rec(99, C0, 1.5)], OWN, pw)
    with pytest.raises(SR.RouteRefused, match="names no account"):
        SR.check_phase_rr([rec(1, None, 1.5)], OWN, pw)
    with pytest.raises(SR.RouteRefused, match="names no account"):
        SR.check_phase_rr([rec(1, ("paid", 0), 1.0)], OWN, pw)


def test_the_probe_states_cover_every_phase_and_the_start_exactly():
    """The policy check's probes (`probe_states`) ask the opening's w only at exactly the funded start balance, on a
    first session and a later one; a float's step, a cent or dollars off it, and every paid state, the after's."""
    out = _child("probes")
    start, probes = out["start"], out["probes"]
    assert start == 0.0
    opens = [(ph, b, d) for w, ph, b, d in probes if w == "funded_open"]
    assert sorted(opens) == [("funded", 0.0, 0), ("funded", 0.0, 3)]
    assert {w for w, ph, *_ in probes if ph == "paid"} == {"funded_after"}
    assert {w for w, ph, *_ in probes if ph == "combine"} == {"evaluation"}
    off = {b for w, ph, b, _ in probes if ph == "funded" and w == "funded_after"}
    assert {math.nextafter(0.0, -1.0), math.nextafter(0.0, 1.0), -0.01, 0.01} <= off


# ------------------------------------------------------------------------------------------------ the engine (child)


def test_the_one_w_default_reproduces_master_byte_for_byte():
    out = _child("digest")
    assert out["ok"], out


def test_one_w_for_all_phases_is_the_one_w_job_route_and_table():
    out = _child("one-w")
    assert out["ok"], out


def test_every_booked_trade_is_read_at_its_phases_w():
    out = _child("phases")
    assert out["ok"], out
    cx = out["crossings"]
    assert cx["evaluation_trades"] > 0 and cx["funded_opened"] > 0 and cx["funded_with_after"] > 0


def test_a_mutant_per_change_is_killed():
    out = _child("mutants")
    assert out["ok"], out
    assert len(out["killed"]) == 7 and all(out["killed"].values())


def test_the_conduct_guards_and_the_refusals_hold_under_per_phase_w():
    out = _child("conduct")
    assert out["ok"], out


def test_the_vendored_router_asks_the_a17_wrapper():
    """The Q-203b red team's m-5, end to end."""
    out = _child("router-holds-wrapper")
    assert out["ok"], out
    assert out["real"]["direct"] == 0 and out["real"]["wrapper"] > 0 and out["mutant"]["direct"] > 0
