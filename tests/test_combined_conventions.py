"""Q-304 (E-422 (4); the operator's review of the second checkpoint exports, items #6-#13 and #18): the combined
family's account conventions (`extended/combined_conventions.py`) and M3 passing the signal on
(`extended/combined_news.py`), each against a control, on synthetic data only -- the engine-backed checks in a child
process (`tests/combined_conventions_child.py`: the vendored tree on its path, never the bar store)."""
from __future__ import annotations

import json
import os
import re
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from extended import combined_conventions as CC  # noqa: E402

DRAFT = ROOT / "prereg" / "DRAFT_F-XX_combined_survey.md"


def _child(section: str) -> dict:
    env = {**os.environ, "OMP_NUM_THREADS": "1", "OPENBLAS_NUM_THREADS": "1", "MKL_NUM_THREADS": "1"}
    r = subprocess.run([sys.executable, str(ROOT / "tests" / "combined_conventions_child.py"), section], cwd=ROOT,
                       capture_output=True, text=True, timeout=1500, env=env)
    lines = [x for x in r.stdout.splitlines() if x.startswith("{")]
    assert lines, f"no output: {r.stdout[-2000:]} {r.stderr[-4000:]}"
    out = json.loads(lines[-1])
    assert r.returncode == 0 and out.get("ok"), out
    return out


def test_m3_passes_the_signal_to_the_next_able_account():
    """#6: on the vendored router, account A (longest waiting, at its full size before a release) is not able: the
    trade goes to B, A keeps its stamp and gets no trade index (no hold, no day spent), the router counts one pass-over
    and M3 one stand-aside passed on, both published; without M3, A takes it. The election over M3 registers itself."""
    _child("router")


def test_the_consistency_cap_with_its_margin():
    """#7 over scripted journeys: no best day at or above 0.55 x the target (none above (0.55 - m) x), the target never
    lifted, no pass on $3,000.00, every need pass at the target plus the margin; the planted uncapped runs lift it; the
    race is told the need's kind (`pass`, `consistency`)."""
    out = _child("margin")
    c = out["counts"]
    assert c["passes"] > 0 and c["need_passes"] > 0 and c["lifted_uncapped"] > 0
    assert c["kinds"]["pass"] > 0 and c["kinds"]["consistency"] > 0


def test_the_crumb_the_request_window_and_the_sizing_gate():
    """#9: a funded account whose room is under one micro at the cost floor ends at the close as out of room (closed by
    the trader, not breached), one with room does not; #12: at 4-5 PM CT the session after a request counts toward the
    next cycle, at the vendored default it does not; #18: `check_sizing` admits the room-capped variant only on a job
    carrying the conventions with it on."""
    out = _child("accounts")
    assert out["gate"]["variant_conv"] == "ok" and out["gate"]["variant_bare"] == "refused"


def test_the_toy_journey_under_the_conventions_against_planted_runs():
    """#8, #9, #18 across a synthetic journey (four lanes): no trade's dollars at the stop over its room in any phase
    (the planted run without the funded room cap has some); no fill failure and no funded trade routed under the
    crumb's room, the crumbs counted out of room (the planted run without the crumb's end fails some at the fill);
    every need-cut target and floor-cut level at whole ticks, no cut target under the cost floor, the need met exactly
    or by under one tick (the planted run without #8 places fractional levels)."""
    c = _child("journey")["counts"]
    assert c["planted_over_room"] > 0 and c["planted_crumb_fill_fail"] > 0 and c["planted_fractional"] > 0
    assert sum(c["out_of_room"]) > 0 and c["need_cut"] > 0 and c["scaled"] > 0 and c["floor_cut"] > 0
    assert c["phases"].get("funded", 0) > 0 and c["phases"].get("paid", 0) > 0 and c["phases"].get("combine", 0) > 0


def test_the_seat_frees_the_same_evening_behind_its_switch():
    """#10, one funded seat: under `same_evening` a funded ending is followed that evening by a waiting pass whose
    account trades the next session; under the declared fallback `next_session` no seat frees the same evening."""
    c = _child("seat")["counts"]
    assert c["same_evening"]["traded_next_session"] > 0 and c["next_session"]["same_evening"] == 0


def test_holiday_half_days_keep_their_early_sessions():
    """#11 on the toy route with a synthetic early close (12:15 CT): without the half-days the date is void; with them
    its sessions ending before 12:00 trade, the later one does not, every walk ends by 12:00 (the hold rule's too) and
    an order live after it is refused; no other date changes; a data defect stays void; the verified list is the
    calendar's "(as scheduled)" closes of the search years."""
    c = _child("halfday")["counts"]
    assert c["half_rows"] > 0 and c["late_sessions"] and c["verified_half_days"] > 0


def test_the_regime_scale_is_built():
    """#13: s_d = 1 on the reference quarter's level, 2 at half of it; the level at day d reads nothing after d; a 2020
    funded opening capped at the unscaled level reaches its ask at the scaled one; the fee in R falls; a read past
    2023-12-29, a history without the reference quarter and the regime without the whole-tick placement are
    refused."""
    _child("regime")


def test_the_regime_scale_on_the_toy_journey():
    """#13 on (E-429): at s = 1 on every day the journey is the unscaled one row for row; at s = 2 every trade sized on
    twice the risk a micro and the fee in R lower; D-318's least micro and #9's crumb room read at the session's scale
    (a room between 1x and 3x out only at 3x; the test before its session refused); A17 runs under the scale; a
    regime job without its scale, a scale without the regime and a scale twice are refused."""
    c = _child("scaled")["counts"]
    assert c["fee_r"][1] < c["fee_r"][0] and c["a17_trades"] > 0


def test_the_baselines_carry_the_designs_mechanics_and_not_its_policy():
    """E-429 (A)/(B): `Conventions.mechanics()` keeps every mechanic and drops the policy (m, the funded room cap); the
    baseline scope cuts targets to whole ticks without the cost floor's contract scaling (the design scope's control
    scales), some cut under 45 ticks; `mechanics_job` moves a toy baseline's job in the mechanics' keys only (dates,
    blocks and facts' keys -- the coin's -- unchanged; scaled under #13); planted unpaired baselines (the seat's
    fallback, the design's policy, no conventions at all, another scale) are caught."""
    out = _child("mechanics")
    assert all(out["caught"].values()) and all(out["refused"].values())
    assert out["counts"]["cut"] > 0 and out["counts"]["under_floor"] > 0 and out["counts"]["design_scaled"] > 0


def test_a_design_and_its_reread_baselines_are_paired_on_the_combined_runner():
    """E-429 on the toy combined runner: the reader's six re-read baselines (`EngineReader._paired`) each carry the
    mechanics read off a design's prepared job (`pairing_problems` empty: the conventions' mechanics key, M3, the seat,
    the payout timing, the crumb, the regime scale on every shared day); a planted design-only mechanic (the seat's
    fallback on the baselines alone) and the switch off `mechanics` are refused before any arm is read; a real world
    without the reference quarter refuses the scale."""
    out = _child("paired")
    assert all(out["refused"].values()) and len(out["counts"]["baselines"]) == 6
    assert out["counts"]["scale_days"] > 0


def test_whole_targets_round_up_for_a_pass_and_down_for_the_allowance():
    assert CC.whole_target(45.2, "pass") == 46 and CC.whole_target(45.0, "pass") == 45
    assert CC.whole_target(45.8, "consistency") == 45 and CC.whole_target(45.0, "consistency") == 45
    assert CC.whole_target(45.000000000001, None) == 45            # float noise is not a tick
    with pytest.raises(CC.ConventionRefused):
        CC.Conventions(min_target_ticks=45, tick_value=0.5, regime=True, placeable=False)
    with pytest.raises(CC.ConventionRefused):
        CC.Conventions(min_target_ticks=45, tick_value=0.5, scope="mechanics")        # its margin is policy
    with pytest.raises(CC.ConventionRefused):
        CC.Conventions(min_target_ticks=45, tick_value=0.5, scope="baseline")
    with pytest.raises(CC.ConventionRefused):
        CC.Conventions(min_target_ticks=45, tick_value=0.5, payout_timing="after_5pm_ct")


def test_the_registered_baselines_and_the_identities_never_read_the_conventions():
    """E-429: the mechanics reach the re-read baselines only through the reader (`combined_engine`'s `_paired`, the
    switch `BASELINE_CONVENTIONS`); the registered baselines' modules, the pre-gate (which reads the reader's own call)
    and the B-I identities name none of the conventions, the scale or the switch; the identities' door refuses both
    job keys; the replay's duck-typed keys are the module's; the policy and mechanics classes split the fields."""
    import dataclasses

    from extended import survey_reading as RD
    from extended import survey_replay as SRP

    assert SRP.CONV_KEY == CC.KEY and SRP.REGIME_KEY == CC.REGIME_KEY
    assert {CC.KEY, CC.REGIME_KEY} <= set(RD.IDENTITY_OFF_KEYS)
    assert CC.BASELINE_CONVENTIONS == "mechanics"
    fields = {f.name for f in dataclasses.fields(CC.Conventions)}
    assert set(CC.MECHANICS) | set(CC.POLICY) == fields and not set(CC.MECHANICS) & set(CC.POLICY)
    for rel in ("extended/combined_baselines.py", "extended/combined_pregate.py", "scripts/combined_pregate.py",
                "identity/combined_baseline_runner_identity.py", "scripts/h4_rebaseline.py"):
        text = (ROOT / rel).read_text(encoding="utf-8")
        for token in ("combined_conventions", CC.KEY, CC.REGIME_KEY, "HalfDayWindows", "a3_cap_one", "mechanics_job",
                      "BASELINE_CONVENTIONS", "prepared_hook"):
            assert token not in text, (rel, token)


def test_the_draft_states_the_conventions():
    """The draft states the conventions and E-429's split (the mechanics on both arms, the policy the design's), and no
    longer discloses them as a departure."""
    flat = " ".join(DRAFT.read_text(encoding="utf-8").split())
    for phrase in ("**The account conventions (Q-304", "m = 0.005", "rounded **up** to a whole tick",
                   "`seat_frees` `same_evening`", "`REQUEST_4_TO_5PM`", "the room cap on every phase",
                   "13350348", "E-424", "**held off**", "`extended/combined_conventions.py`", "E-429",
                   "**(A) the mechanics**", "**apply to the re-read baseline arms too**", "**(B) the design's policy**",
                   "**the design's fixed values**", "**One world scale for every arm**",
                   "**#11 is built and held off for both arms**", "the reason is pairing (E-430)",
                   "parked for the next family"):
        assert phrase in flat, phrase
    assert "The account conventions on the design arms only" not in flat
    assert re.search(r"\| A3 \| [^|]* \| [^|]* \| fixed \| `cap` -- one trade an account a session", flat), "A3's row"
