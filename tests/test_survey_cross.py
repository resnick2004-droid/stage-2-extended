"""Q-234, E-317 (2)'s cross tests, refusing before any use: every admitted pair of an inventory or pricing lever (A7,
A8, A4, and by E-321 m-6 A5, A6, A11 and A18 -- the vendored path's own arguments) with house money (A10) or Back2Funded
(A12 -- the lever path's options) on RD-03's toy campaigns (the child `tests/survey_cross_child.py`):

* (a) synthetic crossed cases built to trigger each pair (house money triggered or a reactivation made, and the
  crossed lever acting: A7's bound reached, an evaluation bought while a pass waits under banking, the naf prices
  paid): the lever path's `house_fees_not_ahead`, `house_closes_not_ahead` and `fees_by_kind_problem` stay zero, and
  the cash and `total_fees` are debited together (U1's check: the bankroll less the last cash, plus the payouts, is
  the fees), and under `house_stop` nothing is bought after the trigger (`house_purchases_after_trigger`, m-5);
* (b) with house money and Back2Funded off, the crossed design equals the vendored path at the same arguments, path for
  path (every field);
* (c) planted mutants fail: a reactivation fee not in the total, house money never triggering, an activation debited
  from the cash only, the purchase loop's house check removed (m-5), the inventory dropped under house money, banking
  inverted. The controls (m-4): A8 off buys nothing while a pass waits; A4 standard fails the naf-price check; the
  space refuses A10 with A12 and the loader A4 naf with A12 above zero.
"""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CHILD = ROOT / "tests" / "survey_cross_child.py"


def _child(arg: str) -> dict:
    r = subprocess.run([sys.executable, str(CHILD), arg], cwd=ROOT, capture_output=True, text=True, timeout=1500)
    out = json.loads(r.stdout.strip().splitlines()[-1])
    assert (r.returncode == 0) == bool(out["ok"]), r.stderr[-1500:]
    return out


def test_each_admitted_pair_crossed_keeps_the_counters_clean_and_equals_the_vendored_path_with_the_levers_off():
    out = _child("cross")
    assert out["ok"], out["problems"]
    assert len(out["pairs"]) == 26 and all(n == 3 for n in out["pairs"].values())
    assert out["identity_cases"] == 21


def test_each_planted_mutant_fails_the_cross_tests():
    out = _child("cross-mutants")
    assert out["ok"], out["mutants"]
    assert len(out["mutants"]) == 6 and all(v["killed"] for v in out["mutants"].values())
