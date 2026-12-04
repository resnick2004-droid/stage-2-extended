"""Q-247 item 3 (E-339 (4)): the zero-edge ceiling prune's bound (`extended/survey_prune.py`) on synthetic tables only.

* **the window and the reach**: a start's trades are counted on its first W + 1 sessions, clipped at the calendar's
  end; the reach is that count times S2 x S3;
* **designs that must not be pruned**: one complete start within reach; a reach exactly at the target less the margin;
  a ceiling at or above one (vacuous); no start complete at W; short starts only among the incomplete ones;
* **the positive control**: every complete start short, the ceiling below one -- pruned, with its reason;
* **the property** (seeded, the survey build's tests' role): on random tables, whenever the bound prunes, an account
  walking forward from any complete start and booking **every** trade of the window at the bound's own most, S2 x S3,
  reaches the target within W on no start -- so no engine whose trades obey the bound's premises can be paid there;
  and when it does not prune, some complete start's most is at least the target less the margin;
* **refusals**: a calendar out of order, a trade off the calendar, a window, a non-positive S2 x S3, a floor's
  direction, a report whose starts are not increasing.
"""
from __future__ import annotations

import numpy as np
import pytest

from extended import survey_prune as PR

TEST_ID = 247                                   # this file's `test` key id under the tests' role
CAL = tuple(f"2021-{m:02d}-{d:02d}" for m in range(1, 13) for d in range(1, 29))     # 336 increasing dates


def rng(replicate: int) -> np.random.Generator:
    from extended import survey_seeds as SVS

    return np.random.default_rng(SVS.seed_key(SVS.issue("survey_topstep_tests"), "test", test=TEST_ID,
                                              replicate=int(replicate)))


def test_the_window_counts_the_first_w_plus_one_sessions_clipped_at_the_end():
    trades = [CAL[i] for i in (0, 5, 10, 10, 11, 330, 335)]
    rep = PR.reach_report(trades, CAL, [0, 1, 330], per_trade=100.0, target=3000.0, window=10)
    assert rep.starts == (CAL[0], CAL[1], CAL[330])
    assert rep.trades == (4, 4, 2)                # [0, 10]: 0, 5, 10, 10; [1, 11]: 5, 10, 10, 11; [330, 335]: 330, 335
    assert rep.reach == (400.0, 400.0, 200.0)
    assert PR.reach_report(trades, CAL, [0], per_trade=100.0, target=3000.0, window=4).trades == (1,)   # [0, 4]


def test_must_not_prune_one_complete_start_within_reach():
    rep = PR.ReachReport(126, 3000.0, 100.0, (CAL[0], CAL[1], CAL[2]), (5, 30, 2))
    assert PR.prune_reason(rep, 0.5, [300, 300, 300]) is None


def test_must_not_prune_a_reach_exactly_at_the_line():
    line = 3000.0 - PR.MARGIN
    rep = PR.ReachReport(126, 3000.0, line / 10.0, (CAL[0],), (10,))
    assert rep.reach[0] == line and PR.prune_reason(rep, 0.5, [200]) is None
    below = PR.ReachReport(126, 3000.0, line / 10.0, (CAL[0],), (9,))
    assert PR.prune_reason(below, 0.5, [200]) is not None


def test_must_not_prune_under_a_vacuous_ceiling_or_without_a_complete_start():
    rep = PR.ReachReport(126, 3000.0, 100.0, (CAL[0], CAL[1]), (0, 0))
    assert PR.prune_reason(rep, 1.0, [300, 300]) is None             # a ceiling at one prunes nothing
    assert PR.prune_reason(rep, 1.5, [300, 300]) is None
    assert PR.prune_reason(rep, 0.5, [125, 10]) is None              # no start complete at W
    mixed = PR.ReachReport(126, 3000.0, 100.0, (CAL[0], CAL[1]), (0, 40))
    assert PR.prune_reason(mixed, 0.5, [125, 300]) is None           # the short start incomplete, the complete reaches


def test_the_positive_control_every_complete_start_short_is_pruned():
    rep = PR.ReachReport(126, 3000.0, 100.0, (CAL[0], CAL[1], CAL[2]), (3, 29, 100))
    why = PR.prune_reason(rep, 0.5, [300, 200, 50])                  # the third is incomplete: not read by E_W
    assert why is not None and "no pass is possible within 126 sessions" in why and "29" in why and CAL[1] in why


def _walk_reaches(trade_idx: np.ndarray, start: int, window: int, n_cal: int, per_trade: float, target: float) -> bool:
    """An account from `start` booking every trade of its window at the most S2 x S3 each: whether its gain reaches
    the target by the window's last session (the bound's premises, at their most)."""
    hi = min(start + window, n_cal - 1)
    k = int(((trade_idx >= start) & (trade_idx <= hi)).sum())
    return k * per_trade >= target - 1e-9


def test_the_property_a_pruned_design_cannot_pass_within_w_at_the_bounds_most():
    """Seeded random tables, windows, sizes and ceilings: a prune implies no complete start can reach the target even
    booking every trade of its window at S2 x S3; no prune implies some complete start's most reaches the line."""
    g = rng(1)
    n_cal, pruned, kept = len(CAL), 0, 0
    for _ in range(400):
        window = int(g.integers(5, 60))
        n_tr = int(g.integers(0, 80))
        idx = np.sort(g.integers(0, n_cal, size=n_tr))
        starts = sorted(set(int(x) for x in g.integers(0, n_cal, size=int(g.integers(1, 12)))))
        per = float(g.choice([50.0, 100.0, 250.0, 400.0]))
        target = float(g.choice([1500.0, 3000.0]))
        rep = PR.reach_report([CAL[i] for i in idx], CAL, starts, per_trade=per, target=target, window=window)
        left = [int(n_cal - s) for s in starts]                     # sessions left, the start counted
        bound = float(g.choice([0.3, 0.9, 1.0]))
        why = PR.prune_reason(rep, bound, left)
        complete = [s for s, lf in zip(starts, left) if lf >= window]
        if why is not None:
            pruned += 1
            assert bound < 1.0 and complete
            assert not any(_walk_reaches(idx, s, window, n_cal, per, target) for s in complete)
        else:
            kept += 1
            assert bound >= 1.0 or not complete or any(
                rep.reach[starts.index(s)] >= target - PR.MARGIN for s in complete)
    assert pruned >= 20 and kept >= 20, (pruned, kept)               # both branches exercised


def test_refusals_are_defects_never_prunes():
    with pytest.raises(PR.PruneRefused):
        PR.reach_report([], list(reversed(CAL)), [0], per_trade=1.0, target=1.0, window=5)
    with pytest.raises(PR.PruneRefused):
        PR.reach_report(["2030-01-01"], CAL, [0], per_trade=1.0, target=1.0, window=5)
    for w in (0, -1, 2.5, True):
        with pytest.raises(PR.PruneRefused):
            PR.reach_report([], CAL, [0], per_trade=1.0, target=1.0, window=w)
    with pytest.raises(PR.PruneRefused):
        PR.reach_report([], CAL, [0], per_trade=0.0, target=1.0, window=5)
    with pytest.raises(PR.PruneRefused):
        PR.reach_report([], CAL, [len(CAL)], per_trade=1.0, target=1.0, window=5)
    rep = PR.ReachReport(5, 10.0, 1.0, (CAL[0],), (0,))
    with pytest.raises(PR.PruneRefused):
        PR.prune_reason(rep, 0.5, [10], direction=">=")
    with pytest.raises(PR.PruneRefused):
        PR.prune_reason(rep, 0.5, [10, 10])
    with pytest.raises(PR.PruneRefused):
        PR.check_report(PR.ReachReport(5, 10.0, 1.0, (CAL[1], CAL[0]), (0, 0)), 5)
    with pytest.raises(PR.PruneRefused):
        PR.check_report(rep, 6)
    with pytest.raises(PR.PruneRefused):
        PR.check_report({"starts": ()}, 5)
    PR.check_report(rep, 5)


def test_per_trade_is_s2_times_s3_of_the_design():
    assert PR.per_trade({"S2": 2.0, "S3": 300.0}) == 600.0
    assert PR.per_trade({"S2": [1.5], "S3": (400,)}) == 600.0
    for bad in ({"S2": 0.0, "S3": 300.0}, {"S2": 2.0, "S3": -1.0}):
        with pytest.raises(PR.PruneRefused):
            PR.per_trade(bad)
