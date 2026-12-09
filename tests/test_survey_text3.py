"""Q-290 (F-13 text 3's head item 14): the real path on its own protocol (block to 2021-12-31), the 2022-2023 real-path
and resolution figures deferred out of every report and the journal, the gate's resolution key split at source, the
lift against R-10's zero-edge law (P(win) = P(net > 0)), the round's ledger gate, and section 11's breakdown and the
map's order -- refusing tests (i) to (ix), each with a planted control that fails it. Synthetic inputs only (no bar,
no result); seeds from the survey block's tests role."""
from __future__ import annotations

import math
from types import SimpleNamespace

import numpy as np
import pytest

from extended import search_space as SS
from extended import survey_reading as RD
from extended import survey_screen as SCR
from extended import survey_seeds as SVS
from extended import survey_text3 as T3

DESIGN_BLOCK = (("2020-01-02", "2023-12-29"),)


def _rng(stream: int) -> np.random.Generator:
    key = SVS.seed_key(SVS.issue("survey_topstep_tests"), "plant", part=SVS.PARTS["SV-T"], history=0, plant=stream,
                       replicate=0)
    return np.random.default_rng(np.random.SeedSequence([int(k) for k in key]))


def _design(stride: int = 5, offset: int = 0) -> SS.Protocol:
    return SS.Protocol("composite", DESIGN_BLOCK, (1, 2), 0, start_stride=stride, start_offset=offset)


# ------------------------------------------------------------------------------------------------ (i) the protocol


def test_i_the_real_protocol_is_the_design_arms_cut_at_2021():
    p = _design(5, 3)
    r = T3.real_protocol(p)
    assert r.blocks == ((T3.REAL_FIRST, T3.REAL_LAST),) and r.starts == (5, 3) and r.seeds == p.seeds
    assert r.measure == p.measure and r.horizon == p.horizon
    T3.check_real_protocol(r)
    with pytest.raises(T3.Text3Refused, match="its own protocol"):       # planted: the design arm's protocol
        T3.check_real_protocol(p)


def test_i_real_output_refuses_the_design_protocol_before_touching_the_runner():
    with pytest.raises(T3.Text3Refused, match="its own protocol"):
        RD.real_output(object(), {}, _design(), "h")
    # the control: the real protocol passes the check and reaches the runner (which this bare object lacks)
    with pytest.raises(AttributeError, match="world"):
        RD.real_output(object(), {}, T3.real_protocol(_design()), "h")


def test_i_the_design_runner_hands_the_real_protocol(monkeypatch):
    from extended import survey_runner as RUN

    seen = []
    monkeypatch.setattr(RD, "real_output", lambda runner, schedule, protocol, h: seen.append(protocol) or {})
    RUN.DesignRunner.real_path(object(), {}, _design(), "h")
    assert seen and seen[0].blocks == ((T3.REAL_FIRST, T3.REAL_LAST),) and seen[0].starts == (5, 0)


# ------------------------------------------------------------------------------------------------ (ii), (iii)


DATES = ["2021-12-29", "2021-12-30", "2021-12-31", "2022-01-03", "2022-01-04"]


def test_ii_the_facts_are_restricted_before_the_build():
    facts = {(0, 0): "a", (2, 1): "b", (3, 0): "c", (4, 2): "d"}
    got = T3.real_facts(facts, DATES)
    assert set(got) == {(0, 0), (2, 1)}
    T3.check_real_facts(got, DATES)
    with pytest.raises(T3.Text3Refused, match="after 2021-12-31, first on 2022-01-03"):
        T3.check_real_facts(facts, DATES)


def test_ii_iii_the_reading_call_refuses_a_planted_late_fact_and_a_late_horizon(monkeypatch):
    prep = SimpleNamespace(facts={(0, 0): "a", (3, 0): "c"}, dates=DATES)
    ok = [RD.Start(0, DATES[0], 3)]
    with pytest.raises(AttributeError):                  # the control: both checks pass, the coin is reached
        RD.real_arms(prep, ok, (1,), world=None)
    late = [RD.Start(0, DATES[0], 4)]                    # reads to 2022-01-03
    with pytest.raises(T3.Text3Refused, match="reads to 2022-01-03"):
        RD.real_arms(prep, late, (1,), world=None)
    monkeypatch.setattr(T3, "real_facts", lambda facts, dates: dict(facts))      # planted: no restriction
    with pytest.raises(T3.Text3Refused, match="facts hold 1 trade"):
        RD.real_arms(prep, ok, (1,), world=None)


def test_iii_sessions_left_counted_to_the_real_blocks_end():
    cal = ["2021-12-28"] + DATES
    got = T3.real_sessions_left(cal, ["2021-12-28", "2021-12-30", "2021-12-31"])
    assert got.tolist() == [4, 2, 1]
    with pytest.raises(T3.Text3Refused, match="not a calendar session"):
        T3.real_sessions_left(cal, ["2022-01-03"])
    assert T3.real_starts(["2021-12-30", "2022-01-03"]) == ("2021-12-30",)


# ------------------------------------------------------------------------------------------------ (iv)


def test_iv_the_baselines_real_path_refuses_until_built_and_reads_the_real_protocol():
    with pytest.raises(T3.Text3Refused, match="not built"):
        T3.baseline_real_output(object(), T3.real_protocol(_design()))
    runner = SimpleNamespace(baseline_real_arms=lambda p: ("read", p.blocks))
    assert T3.baseline_real_output(runner, T3.real_protocol(_design())) == ("read", ((T3.REAL_FIRST, T3.REAL_LAST),))
    with pytest.raises(T3.Text3Refused, match="its own protocol"):     # planted: the design arm's protocol
        T3.baseline_real_output(runner, _design())


# ------------------------------------------------------------------------------------------------ (v), (v')


@pytest.mark.parametrize("row, match", [
    ({"id": "x", "unresolved_share": 0.1}, "raw"),
    ({"id": "x", "unresolved_2022": 0.1}, "deferred year"),
    ({"id": "x", "as_traded_2023": 1.0}, "deferred year"),
    ({"year": "2022", "as_traded": 1.0}, "dated"),
    ({"group": "2023", "unresolved_pooled": 0.2}, "dated"),
    ({"date": "2022-03-01", "real_composite": 0.4}, "dated"),
    ({"id": "x", "reason": "unresolved: 2022's share 0.3 above the line"}, "reason"),
    ({"id": "x", "nested": [{"year": "2023", "win_rate": 0.5}]}, "dated"),
])
def test_v_a_deferred_figure_or_the_raw_key_in_a_report_refuses(row, match):
    with pytest.raises(T3.Text3Refused, match=match):
        T3.scan_report([{"id": "ok"}, row], "the map")


def test_v_the_scan_passes_the_allowed_rows():
    rows = [{"year": "2021", "as_traded": 1.0, "unresolved_pooled": 0.1},
            {"year": "2022", "composite": 0.3, "as_traded": None},                 # zero-edge for 2022: allowed
            {"id": "a", "unresolved_2020": 0.1, "unresolved_2021": None, "unresolved_years_ok": True},
            {"id": "b", "reason": "unresolved: the pooled share or a search year's share above D-212's line 0.05"}]
    assert T3.scan_report(rows, "the map") == 4


def test_v_the_journal_is_scanned_as_a_report():
    ok = [("design_run", {"keys": {"unresolved_pooled": 0.1}}), {"composite": 0.2}]
    assert T3.scan_journal(ok) == 2
    out = SimpleNamespace(arms={"off": {"unresolved_share": 0.2}}, starts=["2020-01-02"])
    with pytest.raises(T3.Text3Refused, match="raw"):
        T3.scan_journal([("design_run", out)])
    late = SimpleNamespace(keys={"as_traded": 1.0}, starts=["2022-01-03"])
    with pytest.raises(T3.Text3Refused, match="dated"):               # the start's year reaches the nested keys
        T3.scan_journal([("real_path", late)])
    assert T3.scan_journal([("real_path", SimpleNamespace(keys={"as_traded": 1.0}, starts=["2021-01-04"]))]) == 1


def test_v_prime_the_split_at_source_and_the_gate_on_it():
    r = _rng(1)
    years = ("2020", "2021", "2022", "2023")
    dates = [f"{y}-06-0{1 + i % 5}" for y in years for i in range(40)]
    flat = r.random(len(dates)) < 0.05
    flat[120:125] = True                                  # 2023 alone above the line: the bit fails, no 2023 figure
    line = 0.1
    s = SCR.unresolved_split(dates, flat, years, line)
    assert set(s) == set(T3.SPLIT_KEYS)
    assert s["unresolved_pooled"] == pytest.approx(flat.mean())
    assert s["unresolved_2020"] == pytest.approx(flat[:40].mean())
    shares = [flat[i * 40:(i + 1) * 40].mean() for i in range(4)]
    assert s["unresolved_years_ok"] is bool(max([flat.mean()] + shares) <= line) is False
    T3.scan_report([s], "the gate")
    why = T3.gate_unresolved(s, line)
    assert (why is None) is s["unresolved_years_ok"] and (why is None or not any(y in why for y in years))
    with pytest.raises(T3.Text3Refused, match="exactly"):                # planted: the raw share beside the split
        T3.gate_unresolved({**s, "unresolved_share": 0.2}, line)
    with pytest.raises(T3.Text3Refused, match="exactly"):
        T3.split_view({**s, "unresolved_2022": 0.2})
    none = SCR.unresolved_split(["2020-01-02"], [False], years, line)
    assert none["unresolved_2021"] is None


# ------------------------------------------------------------------------------------------------ (viii) the lift


def _simulate_walk(t: T3.TradeLaw, n_paths: int, rng: np.random.Generator) -> tuple[np.ndarray, np.ndarray]:
    """The stopped driftless walk at step 1 (integer barriers): each path's net (floored at -c) and target flag."""
    from extended import three_way_redraw as RW

    n = RW.walk_steps(float(t.sigma), float(t.T), 1)
    x = np.zeros(n_paths)
    alive = np.ones(n_paths, dtype=bool)
    gross = np.zeros(n_paths)
    cost = np.zeros(n_paths)
    hit_t = np.zeros(n_paths, dtype=bool)
    for _ in range(n):
        x = np.where(alive, x + np.where(rng.random(n_paths) < 0.5, 1.0, -1.0), x)
        up = alive & (x >= t.g)
        dn = alive & (x <= -t.l)
        gross[up], cost[up], hit_t[up] = t.g, t.x_target, True
        gross[dn], cost[dn] = -t.l, t.x_stop
        alive &= ~(up | dn)
    gross[alive], cost[alive] = x[alive], t.x_flat
    net = np.maximum(-t.entry + gross - cost, -t.c)
    return net, hit_t


def test_viii_the_zero_edge_law_matches_a_simulated_walk_and_p_target_is_refused():
    t = T3.TradeLaw(l=4, g=6, c=100.0, entry=0.5, x_target=0.25, x_stop=0.25, x_flat=0.25, law="walk", sigma=1.0,
                    T=30.0)
    exp, p_win = T3.zero_edge(t)
    net, hit = _simulate_walk(t, 200_000, _rng(2))
    se_e, se_p = net.std() / math.sqrt(net.size), math.sqrt(p_win * (1 - p_win) / net.size)
    assert abs(exp - net.mean()) < 4 * se_e
    assert abs(p_win - np.mean(net > 0)) < 4 * se_p
    _, p_tgt = T3.zero_edge(t, p_win_rule="target")                     # planted: P(target) alone
    assert abs(p_tgt - np.mean(hit)) < 4 * se_p                         # it is P(target) ...
    assert abs(p_tgt - np.mean(net > 0)) > 10 * se_p                    # ... and not the declared P(net > 0)


def test_viii_the_race_is_race_nets_oracle_and_the_lift_pairs_on_the_fill():
    from extended import three_way_redraw as RW

    t = T3.TradeLaw(l=8, g=12, c=6.0, entry=0.5, x_target=0.25, x_stop=0.5, x_flat=0.5, law="race")
    exp, p = T3.zero_edge(t)
    _, net, _ = RW.race_net(8, 12, 6.0, 0.5, 0.25, 0.5)
    assert exp == pytest.approx(float(net), abs=1e-6)
    assert p == pytest.approx(5.0 / 17.0, abs=1e-6)                       # L = min(8, 6 - 0.5 - 0.5) = 5
    row = T3.trade_lift(t, 11.25)
    assert row["lift_r"] == pytest.approx((11.25 - exp) / 8) and row["lift_win"] == pytest.approx(1 - p)
    s = T3.summary([row, T3.trade_lift(t, -6.0)], target=[True, False])
    assert s["trades"] == 2 and s["win_rate"] == 0.5 and s["target_share"] == 0.5
    assert s["realised_rr"] == pytest.approx(11.25 / 6.0)
    with pytest.raises(T3.Text3Refused, match="no race"):
        T3.zero_edge(T3.TradeLaw(l=8, g=12, c=0.5, entry=0.5, x_target=0, x_stop=0.5, x_flat=0, law="race"))


# ------------------------------------------------------------------------------------------------ (ix) the gate


SHA = "ab" * 32
RUNNER = "cd" * 20


def _decisions(start_cites: str, cited_text: str) -> str:
    return "\n".join([
        "| E-900 | 2026-12-08 | **" + cited_text + "** | basis |",
        f"| E-901 | 2026-12-09 | round-start: F-13 @ {SHA} -- runner {RUNNER} -- the round, after {start_cites} | b |",
    ])


def test_ix_the_round_starts_only_on_a_row_citing_the_ledger_or_the_pin():
    assert T3.check_ledger_gate(_decisions("E-900", "the trigger screen's exposure ledger: entries"), "F-13", SHA) \
        == "E-900"
    assert T3.check_ledger_gate(_decisions("E-900", "`prereg/F-14_trigger_screen.md` pinned"), "F-13", SHA) == "E-900"
    with pytest.raises(T3.Text3Refused, match="cites no row"):         # planted: the cited row records neither
        T3.check_ledger_gate(_decisions("E-900", "a survey note"), "F-13", SHA)
    with pytest.raises(T3.Text3Refused, match="0 times"):              # planted: another declaration's sha
        T3.check_ledger_gate(_decisions("E-900", "the trigger screen's exposure ledger"), "F-13", "ef" * 32)
    twice = _decisions("E-900", "the trigger screen's exposure ledger") + "\n" + \
        f"| E-902 | 2026-12-10 | round-start: F-13 @ {SHA} -- runner {RUNNER} -- again, E-900 | b |"
    with pytest.raises(T3.Text3Refused, match="2 times"):
        T3.check_ledger_gate(twice, "F-13", SHA)


# ------------------------------------------------------------------------------------------------ section 11, 10 (c)


def test_terciles_groups_and_the_breakdown_flag():
    v = [float(x) for x in range(1, 10)]
    cuts = T3.tercile_cuts(v)
    assert cuts == (3.0, 6.0)                            # the inverted empirical CDF at one third and two thirds
    starts = ["2020-01-02", "2020-06-01", "2021-01-04", "2021-06-01", "2022-01-03", "2022-06-01", "2023-01-03",
              "2023-06-01", "2023-09-01"]
    g = T3.groups_of(starts, v, cuts)
    assert g["2020"].tolist() == [True, True] + [False] * 7 and int(g["low"].sum()) == 3
    gr = T3.groups_of(starts, v, cuts, real=True)
    assert set(gr) == {"2020", "2021", "low", "middle", "high"} and int(gr["high"].sum()) == 0
    contrib = np.array([0, 0, 0, 0, 0, 0, 5.0, 0, 0])        # the cell's margin from 2023 alone
    comp = lambda m: float(contrib[m].mean())                 # noqa: E731
    flags = T3.breakdown_flags(comp, {"P-14": lambda m: 0.1}, g)
    assert {f["group"] for f in flags} == {"2023", "high"} and all(f["baseline"] == "P-14" for f in flags)
    even = lambda m: 1.0                                      # noqa: E731  -- the control: an even margin, no flag
    assert T3.breakdown_flags(even, {"P-14": lambda m: 0.1}, g) == []


def test_the_map_orders_by_the_real_path_first():
    rows = [{"id": "a", "real_composite": 0.2, "composite": 0.9}, {"id": "b", "real_composite": 0.5, "composite": 0.1},
            {"id": "c", "real_composite": 0.2, "composite": 0.95}, {"id": "d", "real_composite": 0.2, "composite": 0.9}]
    assert [r["id"] for r in T3.map_order(rows)] == ["b", "c", "a", "d"]
    with pytest.raises(T3.Text3Refused, match="real_composite"):
        T3.map_order([{"id": "a", "composite": 0.1}])
