"""Q-234 (E-308, E-313 (2), E-315 (4)): F-13's playbook writer (`extended/survey_playbook.py`), stating the evaluation's
execution, stop and size. **The refusing test** (the child `tests/survey_runner_child.py playbook`, synthetic bars):
the playbook's stop equals `survey_route.stops` per component and day; its contracts equal the firm path's taken-trade
log trade by trade, with each of the three account states present (near the floor, a lower scaling tier, at the
evaluation's ceiling; no daily-loss-limit state); a mutant writer blind to the state, to the room, to the tier or to
the ceiling fails, and so does a stop rounded down. In process: the stop rule's edges and the size lookup's branches,
each against arithmetic written here.
"""
from __future__ import annotations

import json
import math
import subprocess
import sys
from pathlib import Path

import pytest

from extended import survey_playbook as PBW
from extended import survey_route as SR

pytestmark = pytest.mark.records  # Q-240: reads a records file (scripts/records_scan.py)

ROOT = Path(__file__).resolve().parent.parent
CHILD = ROOT / "tests" / "survey_runner_child.py"


def _child(arg: str) -> dict:
    r = subprocess.run([sys.executable, str(CHILD), arg], cwd=ROOT, capture_output=True, text=True, timeout=1500)
    out = json.loads(r.stdout.strip().splitlines()[-1])
    assert (r.returncode == 0) == bool(out["ok"]), r.stderr[-1500:]
    return out


def test_the_playbook_is_the_design_tested_on_the_taken_trade_log_in_three_states():
    out = _child("playbook")
    assert out["ok"], out["problems"]
    assert out["checked"] > 0 and all(out["states"][s] > 0 for s in PBW.STATES)
    assert set(PBW.STATES) == {"near_floor", "lower_tier", "eval_ceiling"}
    c = out["counts"]
    assert c["offers_pass"] > 0 and c["sessions_end"] > 0 and c["booked"] > 0
    assert out["variant_passed_offers"] > 0
    assert out["mutants"] == {k: True for k in ("state_blind", "room_blind", "tier_blind", "ceiling_blind", "never_end",
                                                "end_at_trade_stop", "never_stand_aside", "stop_rounds_down")}
    assert out["page_mutants"] == {k: True for k in ("drop_A11", "drop_A7", "drop_A10", "drop_rl3_cutoff",
                                                     "house_stop_activation", "a7_ceiling", "sitting_unnamed")}


# ------------------------------------------------------------------------------------------------ in process

STOP = PBW.StopRule(k=0.5, session="ny", floor_ticks=45, cap_ticks=400, tick=0.25, band_lo_ticks=45, band_hi_ticks=400)
BAND = PBW.StopRule(k=0.5, session="ny", floor_ticks=45, cap_ticks=400, tick=0.25, band_lo_ticks=82, band_hi_ticks=300)


@pytest.mark.parametrize("trail,want", [
    (float("nan"), (None, "no_trail")),
    (45 * 0.25 / 0.5 - 1e-9, (None, "below_floor")),       # just under the floor, unrounded
    (45 * 0.25 / 0.5, (45, "")),                            # the floor itself: inside (both edges inclusive)
    (400 * 0.25 / 0.5, (400, "")),                          # the cap itself
    (400 * 0.25 / 0.5 + 1e-9, (None, "above_cap")),
    (30.125, (60, "")),                                     # 0.5 x 30.125 = 15.0625 points = 60.25 ticks -> 60
    (30.25, (61, "")),                                      # 15.125 points = 60.5 ticks -> 61 (half up)
])
def test_the_stop_rule(trail, want):
    assert STOP.stop(trail) == want
    assert set(r for _, r in [STOP.stop(x) for x in (float("nan"), 1.0, 1e6)]) <= set(SR.STAND_ASIDE) | {""}


@pytest.mark.parametrize("trail,want", [
    (81.5 * 0.25 / 0.5, (82, "")),                          # 81.5 ticks rounds half up onto the band's floor: inside
    (81.49 * 0.25 / 0.5, (None, "below_band")),             # Q-264 (1): the rounded stop below the band
    (300 * 0.25 / 0.5, (300, "")),
    (300.5 * 0.25 / 0.5, (None, "above_band")),             # rounds to 301
    (50 * 0.25 / 0.5, (None, "below_band")),                # inside the caps, below the band
])
def test_the_stop_rule_stands_aside_outside_the_band(trail, want):
    assert BAND.stop(trail) == want


SIZE = PBW.SizeRule(risk={"combine": 1000.0, "funded": 900.0}, tick_value=0.5, combine_micros=50,
                    tiers=((0.0, 20), (1500.0, 30), (2000.0, 50)), headroom=1.0,
                    stand_aside={"combine": (0.0, 22.5), "funded": (0.0, 22.5)}, room_capped=("combine",),
                    mode="current_tier", floor_rpc=22.5)


def test_the_size_lookup():
    # combine: the plain risk 1000 / (50 x 0.5) = 40 micros, under the ceiling, the room wide
    assert SIZE.contracts("combine", 0.0, 2000.0, 50) == (40, "")
    # the ceiling binds: 1000 / (10 x 0.5) = 200 -> 50; a stop of 10 ticks is under the floor's 45 ticks' dollars
    assert SIZE.contracts("combine", 0.0, 2000.0, 10) == (0, PBW.STOOD_ASIDE)
    assert SIZE.contracts("combine", 0.0, 2000.0, 45) == (min(math.floor(1000 / 22.5), 50), "")
    # the room binds: 300 dollars of room at 25 dollars a micro -> 12
    assert SIZE.contracts("combine", 0.0, 300.0, 50) == (12, "")
    # room left, none bought at this stop: no trade (the account ends only by the causal rule, `ends`)
    assert SIZE.contracts("combine", 0.0, 20.0, 50) == (0, PBW.UNSIZED)
    assert SIZE.ends("combine", 22.4) and not SIZE.ends("combine", 22.5) and not SIZE.ends("funded", 1.0)
    # funded: the tier of the balance at the session's start; the room not capped there
    assert SIZE.contracts("funded", 0.0, 1.0, 45) == (20, "")
    assert SIZE.contracts("funded", 1500.0, 1.0, 45) == (30, "")
    assert SIZE.contracts("funded", 1499.99, 1.0, 45) == (20, "")
    assert SIZE.contracts("funded", 2500.0, 1.0, 45) == (40, "")         # 900 / 22.5 = 40, under the top tier's 50
    with pytest.raises(PBW.PlaybookRefused):
        SIZE.contracts("other", 0.0, 1.0, 45)


def test_the_writer_reads_nothing_and_places_nothing():
    src = (ROOT / "extended" / "survey_playbook.py").read_text(encoding="utf-8")
    for word in ("open(", "subprocess", "socket", "requests", "urllib", "read_csv", "read_bars", "results/"):
        assert word not in src, word
