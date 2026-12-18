"""Q-306 (E-422 (5), rulings (a)-(f)): the state solve's adapter, its input interface and its run scripts.

The adapter's checks run in child processes (`tests/state_solve_synthetic.py`, one section each: the vendored tree goes
on the child's path, never the runner's); the input interface's in this process (`extended/state_solve_inputs.py`
imports no engine; Q-306b's regime scale, E-433, is Q-304's `combined_conventions`, also engine-free); the scripts as
the lead runs them, on a synthetic input file in a temporary folder. The full-space identity is marked `heavy` (the
lead runs it under `run.lock`). No bar, no atlas, no walk, no outcome, no randomness.
"""
from __future__ import annotations

import dataclasses
import json
import os
import subprocess
import sys
import types
from pathlib import Path

import numpy as np
import pandas as pd
import pytest
import yaml

from extended import combined_conventions as CC
from extended import s1_range as S1R
from extended import state_solve_inputs as SI

ROOT = Path(__file__).resolve().parent.parent
HELPER = ROOT / "tests" / "state_solve_synthetic.py"
IDENTITY = ROOT / "tests" / "state_solve_identity.py"
ENV = {**os.environ, "OMP_NUM_THREADS": "1", "OPENBLAS_NUM_THREADS": "1", "MKL_NUM_THREADS": "1"}



def section(name: str, timeout: int = 600) -> dict:
    p = subprocess.run([sys.executable, str(HELPER), str(ROOT), name], capture_output=True, text=True, cwd=ROOT,
                       env=ENV, timeout=timeout)
    assert p.returncode == 0, p.stderr[-3000:]
    return json.loads(p.stdout.strip().splitlines()[-1])


# ------------------------------------------------------------------------------------------------ the adapter


def test_small_state_twin_of_the_identity():
    """Every override neutralised: the adapter's tables equal the vendored classes' (policies, payout choices, value
    arrays, forward figures) cell by cell at two edges and three (rent, tie-break) pairs, and through Stage 2's own
    `solve_rent` (rounds, lambda*) and `export_policy`; a different rent compares unequal (control)."""
    r = section("twin")
    assert r["problems"] == []
    assert r["lambda_star_equal"] and r["rent_rounds"] >= 2


def test_net_ev_is_minus_the_costs_under_lottery_rounding():
    """Gross zero and net exactly -(p cost_target + (1 - p) cost_stop) at every state and rung each action trades,
    both tables, A14 off and elected, unequal exit costs, room-cut sizes off the grid; the brief's clip departs by
    exactly the moved mass; nearest-point rounding fails the same check (control); float32 within a cent. The compact
    day and forward steps equal a dense recomputation from the landings (control: swapped weights differ);
    `BracketOutcomes` equals the vendored zero-edge `Outcomes` where the room exceeds the stop."""
    r = section("ev")
    assert r["problems"] == []
    for k in ("lottery_combine", "lottery_funded", "lottery_elected_combine", "lottery_elected_funded"):
        assert r[k]["states_checked"] > 0 and r[k]["worst_dev"] < 1e-9
    assert r["control_nearest_combine"]["worst_dev"] > 1.0
    assert r["outcomes"]["outcomes_worst"] < 1e-12
    for k in ("step_lottery_combine", "step_lottery_funded", "step_lottery_elected_combine",
              "step_lottery_elected_funded", "step_float32_combine", "step_float32_funded"):
        assert r[k]["actions"] > 0 and r[k]["step_worst"] < 1e-9 and r[k]["push_worst"] < 1e-12
        assert r[k]["step_control"] > 1e-6


def test_no_offered_stop_reaches_the_room_and_a_planted_one_is_refused():
    """Ruling (a): independently of the table's own check, no offered (state, rung) has its whole micros' stop plus
    stop-side cost at or past the room (A14 off: the cushion; elected: the nearer of it and the day's limit); the cap
    binds somewhere; a planted offer of a too-large ask is refused (`RoomCapViolation`)."""
    r = section("room")
    assert r["problems"] == []
    assert r["planted_combine"] == "refused" and r["planted_funded"] == "refused"
    for k in ("off_combine", "off_funded", "elected_combine", "elected_funded"):
        assert r[k]["violations"] == 0 and r[k]["offered"] > 0 and r[k]["refused"] > 0


def test_no_combine_day_exceeds_the_allowance():
    """Ruling (b): every Combine win at most (0.55 - m) x target net of costs (the pass day at most that share of the
    balance it passes at), m from the config; the allowance exit is exercised; a negative margin fails (control)."""
    r = section("allowance")
    assert r["problems"] == []
    assert r["allowance_exits"] > 0


def test_the_payout_set_is_none_half_max():
    """Ruling (d): at an eligible close the options are exactly none, half and max (the base's request and its half,
    at least the minimum), the balance after a request B - q in expectation; `lock` holds every first request until
    the floor locks; the fixed modes offer one option."""
    r = section("payout")
    assert r["problems"] == []
    assert set(r["codes_used"]) <= {0, 1, 2} and r["half_states"] > 0 and r["max_states"] > 0


def test_zero_edge_oracles_on_this_model():
    """Fees and costs off, zero edge: P(pass) at most Stage 2's 0.327131 and expected gross payouts at most $2,000 at
    the named settings (120 sessions, a $1,000 funded cap, the tiny menus); a planted edge breaks the P(pass) ceiling
    (control); the brief's clip (`floor_point: alive`) breaks it too -- the diagnosed defect, kept on record."""
    r = section("oracle")
    assert r["problems"] == []
    assert r["max_p_pass_zero_edge_no_fees_no_costs"] <= 0.327131 + 1e-6
    assert r["alive_clip"]["max_p_pass_zero_edge_no_fees_no_costs"] > 0.327131


def test_five_choice_readout_export_and_comparisons():
    """The note's 2.5 at named states on a tiny solve (each of the five choices; the first funded trade's and the
    low-room Combine's action values, abandon and the room-sized trades among them); the export through the vendored
    `export_policy` validates; the comparison rows (four archetypes, close it, elig, lock) with purchases per 21
    sessions (finite wherever the cycle holds a slot, NaN where the account is abandoned at once); the current design
    never abandons, close it does."""
    r = section("readout")
    assert r["problems"] == []
    assert r["readout_rows"] > 0 and "collect" in r["export_sources"]
    assert r["close_it_abandons"] > 0.0 == r["table_abandons"]


def test_the_absorbing_no_trade_rule_replaces_only_absorbing_bands():
    """Q-306f (`state_solve.absorbing_project`): on a toy table the absorbing no-trade band becomes the best non-skip
    action under the vendored tie-break ($250 1R within $5 of $500 2R; without a tolerance $500 2R), its give-up the
    no-trade value less its; a band whose no trade leaves it and a band where a payout falls due stay no-trade
    untouched; an absorbing band with no legal action stays no-trade, counted; a band whose no trade settles one state
    onto another inside it is absorbing (the walk never leaves it) and replaced; a band one of whose states leaves it
    is kept, counted (mixed), its absorbing states' visited mass counted. m-23: an action offered but trading at no
    rung (the toy's alias, worth no trade's value at the smallest risk) is never chosen -- counted as trading it would
    be (the control). m-20: the give-up against no trade and against the state's own best, losses and gains apart, and
    a Combine band whose mode is worth less than abandon at a state counted with its mass. On a tiny solve: without
    the key the export is the vendored one to the byte, the vendored `project` restored after; with it only no-trade
    bands change, every one replaced held only absorbing states, and the no-trade leaves are the bands left
    (`tests/state_solve_synthetic.py absorbing`)."""
    r = section("absorbing")
    assert r["problems"] == []
    assert r["tol_5.0"]["leaf"] == [250.0, 1.0] and r["tol_None"]["leaf"] == [500.0, 2.0]
    for k in ("tol_5.0", "tol_None"):
        assert {x: r[k][x] for x in ("replaced", "kept_no_legal", "not_absorbing")} == {
            "replaced": 1, "kept_no_legal": 1, "not_absorbing": 2}
    assert r["mixed"] == {"replaced": 0, "mixed": 1, "kept_no_legal": 1, "not_absorbing": 1, "absorbing_mass_kept": 6.0}
    assert r["replaced"] > 0 and r["fresh_funded"]["rule"][1] != 0
    for k in ("tol_5.0", "tol_None"):
        assert r[k]["alias_if_counted"] == [100.0, 1.0]           # the control: counted as trading, the alias wins
    assert r["tol_5.0"]["parts"] == {"vs_skip_loss": 2.0, "vs_skip_gain": 0.0, "vs_best_loss": 1.5, "vs_best_gain": 0.0}
    assert r["tol_None"]["parts"] == {"vs_skip_loss": 0.5, "vs_skip_gain": 0.0, "vs_best_loss": 0.0, "vs_best_gain": 0.0}
    ac = r["abandon_case"]
    assert ac["worse_than_abandon_states"] == 1 and ac["worse_than_abandon_mass"] == 3.0
    # state 1: abandon 9.8 against the $500 2R's 7.0; state 3 (its own band; abandon its one legal action there, worth
    # 0.0) is replaced by abandon, giving up no trade's 10.0 -- the largest against no trade
    assert abs(ac["vs_best_loss_max"] - 2.8) < 1e-12 and ac["vs_skip_loss_max"] == 10.0


def test_the_v1b_config_is_v1_with_the_rule_and_the_off_tables_only():
    """Q-306f: config/state_solve_v1b.yaml is config/state_solve_v1.yaml with exactly two settings changed --
    `export.absorbing_no_trade: best_action` and `a14: ["off"]` -- and v1 carries no rule key."""
    v1 = yaml.safe_load((ROOT / "config" / "state_solve_v1.yaml").read_text(encoding="utf-8"))
    v1b = yaml.safe_load((ROOT / "config" / "state_solve_v1b.yaml").read_text(encoding="utf-8"))
    assert "absorbing_no_trade" not in v1["export"]
    assert v1b["export"] == {**v1["export"], "absorbing_no_trade": "best_action"} and v1b["a14"] == ["off"]
    assert {k: v for k, v in v1b.items() if k not in ("export", "a14")} == {
        k: v for k, v in v1.items() if k not in ("export", "a14")}


def test_the_v1c_config_is_v1b_with_the_close_key_only():
    """E-448: config/state_solve_v1c.yaml is config/state_solve_v1b.yaml with exactly one setting added --
    `export.kept_no_legal: close` -- and v1b carries no close key."""
    v1b = yaml.safe_load((ROOT / "config" / "state_solve_v1b.yaml").read_text(encoding="utf-8"))
    v1c = yaml.safe_load((ROOT / "config" / "state_solve_v1c.yaml").read_text(encoding="utf-8"))
    assert "kept_no_legal" not in v1b["export"]
    assert v1c["export"] == {**v1b["export"], "kept_no_legal": "close"}
    assert {k: v for k, v in v1c.items() if k != "export"} == {k: v for k, v in v1b.items() if k != "export"}


def test_the_close_exports_the_no_legal_funded_bands_as_abandon():
    """E-448 (`state_solve.absorbing_project(close_no_legal=True)`, `tests/state_solve_synthetic.py close`): the toy's
    funded absorbing band with no legal action becomes the abandon cell, counted `closed`, out of the no-trade set;
    the close off, or the Combine's projection, keeps it no-trade; on the tiny solve the key absent (None) is v1b's
    export to the byte, the close changes only the closed bands (to abandon), each counted once, the Combine
    untouched; the close without the rule, or an unknown value, refuses."""
    r = section("close")
    assert r["problems"] == []
    assert r["toy"] == {"leaf": [-1.0, 0.0], "closed": 1, "kept_no_legal": 1}
    assert r["refused"] == {"close_without_rule": True, "bad_value": True}
    assert r["closed"]["combine"] == 0 and r["abandon_growth"] == r["changed_cells"] == sum(r["closed"].values())


def test_convergence_checks_policy_agreement():
    """E-427's convergence checks' measure: a table against itself agrees on all its visited mass (both phases, the
    payout choice too); the $25-grid table maps every visited $50 state exactly; a different rent disagrees (control);
    a state off the check table's grid is refused."""
    r = section("agree")
    assert r["problems"] == []
    assert r["self"]["combine"]["agree_share"] == 1.0 and r["self"]["funded"]["agree_share"] == 1.0
    assert r["planted_off_grid"] == "refused"
    assert min(x["agree_share"] for x in r["control_rent"].values()) < 1.0


@pytest.mark.heavy
@pytest.mark.slow
def test_identity_v12_noclose_policy_sha256():
    """HEAVY (Stage 2's full state space; the lead runs it under run.lock): every override neutralised, the adapter
    through Stage 2's D-501 re-solve reproduces `state_policy_v12_noclose_policies.json`'s sha256 and its rent."""
    p = subprocess.run([sys.executable, str(IDENTITY), str(ROOT)], capture_output=True, text=True, cwd=ROOT, env=ENV,
                       timeout=3600)
    assert p.returncode == 0, p.stderr[-3000:]
    r = json.loads(p.stdout.strip().splitlines()[-1])
    assert r["problems"] == [], r
    assert r["sha256"] == r["stored_sha256"] and r["cells"] > 0


# ------------------------------------------------------------------------------------------------ the inputs


def write_signals(path: Path, rows: list[dict], extra: dict | None = None) -> Path:
    df = pd.DataFrame(rows)
    for k, v in (extra or {}).items():
        df[k] = v
    df.to_csv(path, index=False)
    return path


def sig_rows(days: list[str]) -> list[dict]:
    out = []
    for i, d in enumerate(days):
        for j, s in enumerate(("asia", "london", "ny_am")):
            out.append({"date": d, "session": s, "component": "p14", "alert_ct": f"0{j + 1}:00", "entry_ct": f"0{j + 1}:05",
                        "stop_ticks": 50 + 10 * ((i + j) % 7), "news_day": False,
                        "m3_release_after_entry": (i + j) % 5 == 0})
    return out


DAYS = [f"2021-03-{d:02d}" for d in range(1, 29)]


def test_signal_list_allowlist(tmp_path):
    """The signal list is read through its allowlist: a requested `side` or `r_net` column is refused, a file carrying
    an outcome column (`r_net_*`, `result_*`, `exit_ct_*`, `j*`) is refused whole, and `side` in the file (as the
    checkpoint's) is never parsed."""
    p = write_signals(tmp_path / "s.csv", sig_rows(DAYS[:5]), {"side": "long"})
    df = SI.read_signals(p)
    assert list(df.columns) == list(SI.SIGNAL_ALLOWLIST) and "side" not in df.columns
    for bad in (["date", "side"], ["date", "r_net_1"]):
        with pytest.raises(SI.ColumnRefused):
            SI.read_signals(p, columns=bad)
    for col in ("r_net_3", "result_2", "exit_ct_1", "j1"):
        q = write_signals(tmp_path / f"{col}.csv", sig_rows(DAYS[:5]), {col: 0.5})
        with pytest.raises(SI.ColumnRefused):
            SI.read_signals(q)


def test_a_planted_heldout_row_is_refused(tmp_path):
    """A 2024-01-02 row in the signal list, in the stop reference, or as the input file's manifest span is refused;
    the confirmation window and dates before 2020-01-02 too; 2023-12-29 is read."""
    rows = sig_rows(DAYS[:5])
    ok = write_signals(tmp_path / "ok.csv", rows + [{**rows[0], "date": "2023-12-29"}])
    SI.read_signals(ok)
    bad = write_signals(tmp_path / "bad.csv", rows + [{**rows[0], "date": "2024-01-02"}])
    with pytest.raises(SI.HeldOutRow):
        SI.read_signals(bad)
    ref = tmp_path / "ref.csv"
    pd.DataFrame({"session": ["asia", "asia"], "day": ["2023-12-28", "2024-01-02"], "trail_ticks": [1.0, 2.0]}).to_csv(
        ref, index=False)
    with pytest.raises(SI.HeldOutRow):
        SI.read_stop_reference(ref)
    late = write_signals(tmp_path / "late.csv", rows + [{**rows[0], "date": "2026-07-17"}])
    with pytest.raises(SI.R.ConfirmationWindowRefused):
        SI.read_signals(late)
    f = tmp_path / "in.csv"
    pd.DataFrame(columns=list(SI.INPUT_COLUMNS)).to_csv(f, index=False)
    Path(str(f) + ".manifest.json").write_text(json.dumps({"parameters": {"span_first": "2020-01-02",
                                                                          "span_last": "2024-01-02"}}), encoding="utf-8")
    with pytest.raises(SI.HeldOutRow):
        SI.check_manifest_span(f)


def test_normaliser_door():
    """Ruling (f), E-433: the door reads Q-304's regime scale only -- no scale and no scaler is refused, a config
    normaliser blank or other than `combined_conventions:regime_scale` is refused (the solve writes none of its own);
    a synthetic scaler's scales pass through; a non-positive one is refused; a row whose date the scale lacks is
    refused by Q-304's `scale_for`."""
    df = pd.DataFrame(sig_rows(DAYS[:3]))
    with pytest.raises(SI.InputRefused):
        SI.normalise_stops(df)
    for bad in ("", "extended.no_such_module:scale", "extended.combined_conventions:world_scale"):
        with pytest.raises(SI.InputRefused):
            SI.q304_normaliser(bad)
    assert SI.q304_normaliser(SI.NORMALISER) is CC.regime_scale
    out = SI.normalise_stops(df, scaler=lambda r: np.full(len(r), 1.5))
    assert np.array_equal(out, np.full(len(df), 1.5))
    with pytest.raises(SI.InputRefused):
        SI.normalise_stops(df, scaler=lambda r: -np.ones(len(r)))
    with pytest.raises(CC.ConventionRefused):
        SI.normalise_stops(df, {DAYS[0]: 1.0})


def tiny_map() -> pd.DataFrame:
    rows = []
    for s in ("asia", "london", "ny_am"):
        for w in (1.0, 2.0, 3.0):
            for k in (0.5, 1.0, 2.0):
                rows.append({"section": "grid", "session": s, "w": w, "k": k,
                             "share": 0.01 if (w <= 2.0 or s != "ny_am") else 0.2})
    return pd.DataFrame(rows)


def test_build_and_load_inputs(tmp_path):
    """The builder's rows meet the interface: the fixed columns, K rungs a setting whose shares sum to one, the
    availability the day supply times the resolved share (a session whose w is unresolved lowers it), the M3
    stand-asides dropped; the loader round-trips them, refuses a hash other than the config's and a changed column."""
    cfg = yaml.safe_load((ROOT / "config" / "state_solve_v1.yaml").read_text(encoding="utf-8"))
    sig = {1: pd.DataFrame(sig_rows(DAYS))[list(SI.SIGNAL_ALLOWLIST)],
           2: pd.DataFrame(sig_rows(DAYS[:20]))[list(SI.SIGNAL_ALLOWLIST)]}
    sk = {1: {"asia": 0.7, "london": 0.7, "ny_am": 0.7}, 2: {"asia": 1.5, "london": 1.5, "ny_am": 1.5}}
    rows = SI.build_inputs(sig, DAYS, tiny_map(), sk, K=3, rrs=[1.0, 2.0, 3.0], line=0.05, band=(45.0, 3000.0),
                           supply_cap=5, tiers=SI.tiers_of(cfg), cost_cents=lambda s, c, x: 100.0 + s / 10 + c / 100,
                           scaler=lambda r: np.ones(len(r)))
    assert tuple(rows.columns) == SI.INPUT_COLUMNS
    for s in (1, 2):
        d = rows[rows["dial_setting"] == s]
        assert sorted(d["rung"].unique()) == [1, 2, 3]
        assert abs(d.drop_duplicates("rung")["share"].sum() - 1.0) < 1e-12
        a1 = d[d["R"] == 1.0]["availability"].iloc[0]
        a3 = d[d["R"] == 3.0]["availability"]
        assert 0 < a1 <= 1 and (a3 <= a1 + 1e-12).all() and (a3 < a1 - 1e-12).any()
    f = tmp_path / "state_solve_inputs.csv"
    rows.to_csv(f, index=False)
    Path(str(f) + ".manifest.json").write_text(json.dumps({"parameters": {"span_first": DAYS[0],
                                                                          "span_last": DAYS[-1]}}), encoding="utf-8")
    sha = SI.sha256_file(f)
    raw = SI.load_inputs(f, 1, cfg, expected_sha256=sha)
    assert len(raw["stop_ticks"]) == 3 and set(raw["cost_cents"]) == {t for t, _ in SI.tiers_of(cfg)}
    with pytest.raises(SI.InputRefused):
        SI.load_inputs(f, 1, cfg, expected_sha256="0" * 64)
    with pytest.raises(SI.InputRefused):
        SI.load_inputs(f, 1, cfg, expected_sha256="")
    g = tmp_path / "renamed.csv"
    rows.rename(columns={"availability": "avail"}).to_csv(g, index=False)
    Path(str(g) + ".manifest.json").write_text(Path(str(f) + ".manifest.json").read_text(), encoding="utf-8")
    with pytest.raises(SI.InputRefused):
        SI.load_inputs(g, 1, cfg)


# ------------------------------------------------------------------------------------------------ Q-306b: the scale

#: a synthetic stop reference's days: 2021's first quarter (the signal days' level) and Q-304's reference quarter
D21 = [str(x.date()) for x in pd.date_range("2021-01-01", "2021-03-31")]
DREF = [str(x.date()) for x in pd.date_range("2023-10-02", "2023-12-29")]


def stop_reference(level: float, days: list[str] | None = None, ref_level: float = 100.0) -> pd.DataFrame:
    """Every S1 session's trail measure at `level` in 2021 and `ref_level` later (s = ref_level / level in 2021)."""
    days = D21 + DREF if days is None else days
    return pd.DataFrame([{"session": s, "day": d, "trail_ticks": level if d < "2022" else ref_level}
                         for s in S1R.SESSIONS for d in days])


def scaled_cost(stop: int, cap: int, x: float) -> float:
    """A synthetic cost a micro in cents: a fee (stop and cap dependent, scale-free) and one tick's slippage at the
    scaled tick (50 cents at s = 1)."""
    return 62.0 + stop / 10 + cap / 100 + 50.0 * x


SK = {1: {"asia": 0.7, "london": 0.7, "ny_am": 0.7}, 2: {"asia": 1.5, "london": 1.5, "ny_am": 1.5}}


def signals() -> dict[int, pd.DataFrame]:
    return {1: pd.DataFrame(sig_rows(DAYS))[list(SI.SIGNAL_ALLOWLIST)],
            2: pd.DataFrame(sig_rows(DAYS[:20]))[list(SI.SIGNAL_ALLOWLIST)]}


def build_at(cfg: dict, scale=None, scaler=None, sig=None) -> pd.DataFrame:
    return SI.build_inputs(signals() if sig is None else sig, DAYS, tiny_map(), SK, K=3, rrs=[1.0, 2.0, 3.0],
                           line=0.05, band=(45.0, 3000.0), supply_cap=5, tiers=SI.tiers_of(cfg),
                           cost_cents=scaled_cost, scale=scale, scaler=scaler)


def unscaled_reference(cfg: dict) -> pd.DataFrame:
    """Q-306's merged build, written out independently: the band and the rungs on the stops' own ticks, the costs at
    the unscaled tick (the pre-Q-306b input file's rows, without `tick_scale`)."""
    rows = []
    for setting, sig in sorted(signals().items()):
        take = sig[~sig["m3_release_after_entry"].astype(bool)]
        take = take[(take["stop_ticks"] >= 45.0) & (take["stop_ticks"] <= 3000.0)]
        take = take.sort_values(["date", "session", "alert_ct"], kind="stable").drop_duplicates(["date", "session"])
        a = SI.day_supply(take, DAYS, 5)
        st = take["stop_ticks"].to_numpy(float)
        order = np.argsort(st, kind="stable")
        n = len(st)
        cuts = [round(j * n / 3) for j in range(4)]
        for j in range(3):
            idx = order[cuts[j]:cuts[j + 1]]
            stop = max(1, int(round(float(np.median(st[idx])))))
            members = take["session"].to_numpy()[idx]
            for rr in (1.0, 2.0, 3.0):
                ok = np.array([SI.resolves(tiny_map(), s, rr, SK[setting][str(s)], 0.05) for s in members])
                for tier, cap in SI.tiers_of(cfg):
                    rows.append({"dial_setting": setting, "rung": j + 1, "stop_ticks": stop, "share": len(idx) / n,
                                 "R": rr, "availability": a * float(ok.mean()), "contracts_cap_tier": tier,
                                 "cost_per_contract_cents": scaled_cost(stop, cap, 1.0)})
    return pd.DataFrame(rows)


def test_at_scale_one_the_inputs_equal_the_unscaled_build():
    """E-433: where Q-304's scale is one on every day (the 2021 level the reference quarter's), the input rows are the
    unscaled build's -- every column of Q-306's merged rule, written out independently -- with `tick_scale` one."""
    cfg = yaml.safe_load((ROOT / "config" / "state_solve_v1.yaml").read_text(encoding="utf-8"))
    by_date = SI.regime_by_date(stop_reference(100.0), cfg["inputs"]["normaliser"])
    assert set(by_date.values()) == {1.0}
    rows = build_at(cfg, scale=by_date)
    assert tuple(rows.columns) == SI.INPUT_COLUMNS and (rows["tick_scale"] == 1.0).all()
    want = unscaled_reference(cfg)
    pd.testing.assert_frame_equal(rows.drop(columns="tick_scale").reset_index(drop=True), want, check_dtype=False,
                                  check_exact=True)


def test_a_planted_scale_two_doubles_the_risk_a_micro_not_the_ticks(tmp_path):
    """E-433, against Q-304's scaling (the tick value, not the distance): at s = 2 on every signal day the rungs, their
    stops in ticks, shares and availability are the s = 1 build's, `tick_scale` is 2, the cost a micro adds exactly one
    more tick's slippage at the doubled tick (the fee unchanged), and the loaded rungs' risk a micro (stop x tick value
    x tick_scale) is Q-304's `scale_blocks` on the unscaled risk. The rungs split on the stops' dollars at the scale:
    two stops' order reverses where their scales do."""
    cfg = yaml.safe_load((ROOT / "config" / "state_solve_v1.yaml").read_text(encoding="utf-8"))
    tv = float(cfg["rungs"]["tick_value"])
    one = SI.regime_by_date(stop_reference(100.0))
    two = SI.regime_by_date(stop_reference(50.0))
    assert {two[d] for d in DAYS} == {2.0}
    r1, r2 = build_at(cfg, scale=one), build_at(cfg, scale=two)
    same = ["dial_setting", "rung", "stop_ticks", "share", "R", "availability", "contracts_cap_tier"]
    pd.testing.assert_frame_equal(r1[same], r2[same], check_exact=True)
    assert (r2["tick_scale"] == 2.0).all()
    assert np.allclose(r2["cost_per_contract_cents"] - r1["cost_per_contract_cents"], 50.0, rtol=0, atol=1e-9)
    raws = []
    for name, rows in (("one", r1), ("two", r2)):
        f = tmp_path / f"{name}.csv"
        rows.to_csv(f, index=False)
        Path(str(f) + ".manifest.json").write_text(json.dumps({"parameters": {"span_first": D21[0],
                                                                              "span_last": DREF[-1]}}), encoding="utf-8")
        raws.append(SI.load_inputs(f, 1, cfg))
    a, b = raws
    assert a["stop_ticks"] == b["stop_ticks"] and b["tick_scales"] == (2.0,) * 3 and a["tick_scales"] == (1.0,) * 3

    @dataclasses.dataclass(frozen=True)
    class Blk:
        risk_per_contract: object

    rpc1 = np.array([s * tv * x for s, x in zip(a["stop_ticks"], a["tick_scales"])])
    rpc2 = np.array([s * tv * x for s, x in zip(b["stop_ticks"], b["tick_scales"])])
    assert np.array_equal(rpc2, CC.scale_blocks([Blk(rpc1)], [2.0])[0].risk_per_contract)
    # the split is on the dollars at the scale: the wider stop at a quarter of the scale ranks first
    rg = SI.quantile_rungs(np.array([100.0, 100.0, 50.0, 50.0]), 2, np.array([0.5, 0.5, 2.0, 2.0]))
    assert [(r["stop_ticks"], r["tick_scale"]) for r in rg] == [(100, 0.5), (50, 2.0)]
    assert [(r["stop_ticks"], r["tick_scale"]) for r in SI.quantile_rungs(np.array([100.0, 100.0, 50.0, 50.0]), 2)] \
        == [(50, 1.0), (100, 1.0)]


def test_the_solve_reads_the_scaled_rungs():
    """E-433 through the solve (a child, the vendored tree on its path): the builder's real cost function at planted
    s = 1 and s = 2, loaded into the solve's spec -- at s = 1 the unscaled spec, at s = 2 the risk a micro and dollars a
    tick doubled as Q-304's blocks and facts are, the ticks unchanged, the fee unchanged, the slippages doubled; the
    tables at s = 2 size half the micros at a fixed ask and keep the exactness and the room cap."""
    out = section("scale")
    assert out["problems"] == [], out["problems"]
    assert out["ev_combine"]["states_checked"] > 0 and out["ev_funded"]["states_checked"] > 0


def test_the_builder_reads_the_worlds_scale_and_records_the_files():
    """E-433's ruling on B (a child: the builder script imports the vendored tree): on a stub world (s = 2 in 2021) and
    a stub stop reference file (s = 1), `scripts/state_solve_inputs.py` builds every rung at the world's scale and its
    manifest's `regime_check` records the difference (all days compared, some differing, the largest relative gap 1);
    a file that agrees records none; a world without the reference quarter and a synthetic world are refused with
    nothing written."""
    out = section("builder")
    assert out["problems"] == [], out["problems"]
    assert out["differs"]["regime_check"]["days_differ"] > 0 and out["agrees"]["regime_check"]["days_differ"] == 0
    assert out["no_reference_quarter"] == "refused" and out["synthetic"] == "refused"


def test_the_scale_is_q304s_world_scale(monkeypatch):
    """E-433: the solve's scale is the survey's -- `regime_by_date` on the stop reference (the route's trail measure in
    ticks, gaps blank) equals `combined_conventions.world_scale` on a world whose `survey_route.trailing` gives the same
    measure in points, day for day, exactly (one scale pooled over the S1 sessions); a scale pooled over one session
    differs (control)."""
    from extended import survey_route as SR

    days = D21 + DREF
    vals = {s: np.array([np.nan if (i + j) % 23 == 0 else 40.0 + (i * (j + 3)) % 17 + (30.0 if d > "2022" else 0.0)
                         for i, d in enumerate(days)]) for j, s in enumerate(S1R.SESSIONS)}
    ref = pd.DataFrame([{"session": s, "day": d, "trail_ticks": vals[s][i]} for s in S1R.SESSIONS
                        for i, d in enumerate(days)])
    monkeypatch.setattr(SR, "trailing", lambda hist, **kw: {s: v * 0.25 for s, v in vals.items()})
    world = types.SimpleNamespace(hist=types.SimpleNamespace(days=days), day_kinds={}, cal=None, synthetic=False)
    got, want = SI.regime_by_date(ref), CC.world_scale(world)
    assert got == want and len(set(got.values())) > 10
    one = CC.regime_scale({s: vals[s] for s in S1R.SESSIONS}, [S1R.SESSIONS[-1]], days)
    assert not np.array_equal(np.array([got[d] for d in days]), one)


def test_a_history_without_the_reference_quarter_is_refused(monkeypatch):
    """E-433: a stop reference (a world) holding no day of 2023-10-02 to 2023-12-29 is refused by Q-304's own check,
    as `world_scale` refuses a real world without it -- no synthetic fallback in the solve's path; so is a reference
    missing an S1 session or out of order."""
    from extended import survey_route as SR

    with pytest.raises(CC.ConventionRefused):
        SI.regime_by_date(stop_reference(50.0, days=D21))
    monkeypatch.setattr(SR, "trailing", lambda hist, **kw: {s: np.full(len(D21), 12.5) for s in S1R.SESSIONS})
    with pytest.raises(CC.ConventionRefused):
        CC.world_scale(types.SimpleNamespace(hist=types.SimpleNamespace(days=D21), day_kinds={}, cal=None,
                                             synthetic=False))
    ref = stop_reference(50.0)
    with pytest.raises(SI.InputRefused):
        SI.regime_by_date(ref[ref["session"] != S1R.SESSIONS[0]])
    with pytest.raises(SI.InputRefused):
        SI.regime_by_date(ref.iloc[::-1])


def test_the_2024_refusal_holds_on_the_scale_path(tmp_path):
    """E-433: nothing on the scale path reads 2024-01-02 or later -- a stop reference carrying it is refused by the
    reader and by `regime_by_date` (before Q-304, which refuses it itself), a signal row on it by the builder before any
    scale is taken, and a scale lookup on it by Q-304's `scale_for`."""
    cfg = yaml.safe_load((ROOT / "config" / "state_solve_v1.yaml").read_text(encoding="utf-8"))
    late = stop_reference(50.0, days=D21 + DREF + ["2024-01-02"])
    f = tmp_path / "ref.csv"
    late.to_csv(f, index=False)
    with pytest.raises(SI.HeldOutRow):
        SI.read_stop_reference(f)
    with pytest.raises(SI.HeldOutRow):
        SI.regime_by_date(late)
    with pytest.raises(CC.ConventionRefused):
        CC.regime_scale({s: np.full(len(D21) + 1, 9.0) for s in S1R.SESSIONS}, S1R.SESSIONS, D21 + ["2024-01-02"])
    scale = SI.regime_by_date(stop_reference(50.0))
    sig = signals()
    sig[1] = pd.concat([sig[1], sig[1].iloc[:1].assign(date="2024-01-02")], ignore_index=True)
    with pytest.raises(SI.HeldOutRow):
        build_at(cfg, scale={**scale, "2024-01-02": 2.0}, sig=sig)
    with pytest.raises(CC.ConventionRefused):
        SI.normalise_stops(sig[1].tail(1), {"2024-01-02": 2.0})


# ------------------------------------------------------------------------------------------------ the scripts


def tiny_run_config(tmp_path: Path, input_file: Path, sha: str, k12: tuple[Path, str] | None = None) -> Path:
    cfg = yaml.safe_load((ROOT / "config" / "state_solve_v1.yaml").read_text(encoding="utf-8"))
    cfg["horizon_days"] = 40
    cfg["funded"]["balance_cap"] = 500.0
    cfg["combine_menu"]["risks"] = [500, 1500]
    cfg["combine_menu"]["rrs"] = [1.0, 1.5, 2.0]
    cfg["funded_menu"]["risks"] = [250, 2000]
    cfg["funded_menu"]["rrs"] = [1.0, 3.0]
    cfg["comparisons"]["archetypes"] = {"flat": [1.0, 1.0, 1.0], "table": [1.5, 3.0, 1.0]}
    cfg["float32"] = False
    cfg["rungs"]["K"], cfg["rungs"]["check_K"] = 2, 4               # the synthetic inputs' rung counts
    cfg["inputs"]["file"] = str(input_file)
    cfg["inputs"]["sha256"] = sha
    if k12 is not None:
        cfg["inputs"]["check_k12_file"] = str(k12[0])
        cfg["inputs"]["check_k12_sha256"] = k12[1]
    p = tmp_path / "cfg.yaml"
    p.write_text(yaml.safe_dump(cfg), encoding="utf-8")
    return p


def synthetic_input(tmp_path: Path, rungs=((61, 0.4), (147, 0.6)), name: str = "state_solve_inputs") -> Path:
    cfg = yaml.safe_load((ROOT / "config" / "state_solve_v1.yaml").read_text(encoding="utf-8"))
    rows = []
    for s in (1, 2):
        for k, (stop, share) in enumerate(rungs, start=1):
            for rr in (1.0, 1.5, 2.0, 2.5, 3.0):
                for t, _ in SI.tiers_of(cfg):
                    rows.append({"dial_setting": s, "rung": k, "stop_ticks": stop + 10 * (s - 1), "tick_scale": 1.0,
                                 "share": share,
                                 "R": rr, "availability": 0.9 - 0.1 * rr, "contracts_cap_tier": t,
                                 "cost_per_contract_cents": 137.0})
    f = tmp_path / f"{name}.csv"
    pd.DataFrame(rows, columns=list(SI.INPUT_COLUMNS)).to_csv(f, index=False)
    return f


def write_manifest(f: Path) -> None:
    """A sidecar written by the vendored writer's own reader's rules (verify_result), through a child."""
    code = ("import sys; from extended.results import write_result; import pandas as pd; "
            "df = pd.read_csv(sys.argv[1]); import os; os.remove(sys.argv[1]); "
            "write_result(df, sys.argv[3], script='tests/test_state_solve.py', seed=None, require_seed=False, "
            "results_dir=sys.argv[2], parameters={'span_first': '2020-01-02', 'span_last': '2023-12-29'})")
    p = subprocess.run([sys.executable, "-c", code, str(f), str(f.parent), f.stem], capture_output=True, text=True, cwd=ROOT,
                       env={**ENV, "PYTHONPATH": str(ROOT)}, timeout=300)
    assert p.returncode == 0, p.stderr[-2000:]


def run_script(args: list[str], timeout: int = 900) -> subprocess.CompletedProcess:
    return subprocess.run([sys.executable, str(ROOT / "scripts" / "state_solve.py"), *args], capture_output=True,
                          text=True, cwd=ROOT, env=ENV, timeout=timeout)


def test_run_script_refuses_an_input_whose_hash_is_not_the_configs(tmp_path):
    """C refuses before solving anything: a blank config hash, and a hash other than the file's."""
    f = synthetic_input(tmp_path)
    write_manifest(f)
    for sha in ("", "0" * 64):
        p = run_script(["--config", str(tiny_run_config(tmp_path, f, sha)), "--results-dir", str(tmp_path)])
        assert p.returncode != 0 and "REFUSED" in (p.stdout + p.stderr)
    assert not (tmp_path / "state_solve.csv").exists()


def test_run_script_end_to_end_on_a_tiny_config(tmp_path):
    """C on a tiny configuration (40 sessions, a $500 funded cap, two archetypes) into a temporary folder: the four
    tables' oracles, rent rounds, dp rows, readout and comparison rows written, the policies file's sha256 the
    manifest's; the probe prints its measurement and writes nothing."""
    f = synthetic_input(tmp_path)
    write_manifest(f)
    cfgp = tiny_run_config(tmp_path, f, SI.sha256_file(f))
    out = tmp_path / "out"
    out.mkdir()
    p = run_script(["--config", str(cfgp), "--probe"])
    assert p.returncode == 0, p.stderr[-3000:]
    probe = json.loads(p.stdout.strip().splitlines()[-1])
    assert probe["funded_states"] > 0 and probe["seconds"] >= 0
    p = run_script(["--config", str(cfgp), "--results-dir", str(out)])
    assert p.returncode == 0, p.stderr[-3000:]
    df = pd.read_csv(out / "state_solve.csv", low_memory=False)
    assert set(df["section"]) >= {"oracle", "rent_round", "dp", "readout", "comparison"}
    dp = df[df["section"] == "dp"]
    assert len(dp) >= 4 and set(dp["table"]) >= {"a14_off_set1", "a14_off_set2", "a14_elected_set1", "a14_elected_set2"}
    man = json.loads((out / "state_solve.csv.manifest.json").read_text(encoding="utf-8"))
    assert man["parameters"]["policies_sha256"] == SI.sha256_file(out / "state_solve_policies.json")
    # Q-306f: without the export rule the dp rows and the manifest carry nothing of it
    assert not [c for c in df.columns if c.startswith("absorbing_")] and "absorbing" not in man["parameters"]
    # a second run into the same folder is refused before solving, and nothing written is touched
    names = ("state_solve.csv", "state_solve.csv.manifest.json", "state_solve_policies.json")
    before = {n: (out / n).read_bytes() for n in names}
    aside = tmp_path / "aside"
    aside.mkdir()
    for n in names[:2]:                                                  # the policies file alone still refuses
        (out / n).rename(aside / n)
    p = run_script(["--config", str(cfgp), "--results-dir", str(out)], timeout=120)
    assert p.returncode != 0 and "REFUSED" in (p.stdout + p.stderr) and "written" not in p.stdout
    for n in names[:2]:
        (aside / n).rename(out / n)
    assert {n: (out / n).read_bytes() for n in names} == before


@pytest.mark.parametrize("close", [False, True], ids=["v1b", "v1c"])
def test_run_script_under_the_v1b_rule_writes_the_off_tables_into_their_own_folder(tmp_path, close):
    """Q-306f: `--config <v1b-like> --results-dir <dir>` on the tiny configuration with v1b's two changes (the export
    rule, A14 off only): it refuses nothing it should not, writes the result and the policies file into that folder
    only (the default results folder untouched), the two A14=off tables only, each dp row carrying the rule's counts
    (`absorbing_*`: m-20's give-up against no trade and against each state's own best, as losses and gains, and the
    Combine's states worse than abandon; m-23's no-rung states), the manifest naming the config by its name only (it
    lies outside the repository: no absolute local path, m-22) and the policies file likewise, the ruling (E-444), the
    rule and the counts per table; a second run into the folder is refused. E-448 (`close`, v1c's
    `export.kept_no_legal: close`): the ruling E-422; E-444; E-448 and the key named, the closed bands counted
    (`absorbing_closed`) and out of the no-trade bands."""
    f = synthetic_input(tmp_path)
    write_manifest(f)
    cfgp = tiny_run_config(tmp_path, f, SI.sha256_file(f))
    cfg = yaml.safe_load(cfgp.read_text(encoding="utf-8"))
    cfg["export"]["absorbing_no_trade"] = "best_action"
    cfg["a14"] = ["off"]
    if close:
        cfg["export"]["kept_no_legal"] = "close"
    cfgp.write_text(yaml.safe_dump(cfg), encoding="utf-8")
    out = tmp_path / "v1b"
    out.mkdir()
    before = sorted(x.name for x in (ROOT / "results").iterdir())
    p = run_script(["--config", str(cfgp), "--results-dir", str(out), "--no-comparisons"])
    assert p.returncode == 0, p.stderr[-3000:]
    assert sorted(x.name for x in out.iterdir()) == ["state_solve.csv", "state_solve.csv.manifest.json",
                                                     "state_solve_policies.json"]
    assert sorted(x.name for x in (ROOT / "results").iterdir()) == before
    df = pd.read_csv(out / "state_solve.csv", low_memory=False)
    dp = df[df["section"] == "dp"]
    main = {"a14_off_set1", "a14_off_set2"}                     # the tiny cap may add its fallback re-solve (the note's 3)
    assert main <= set(dp["table"]) <= main | {f"{x}_cap_fallback" for x in main}
    for c in ("absorbing_no_trade_bands", "absorbing_replaced", "absorbing_kept_no_legal", "absorbing_mixed",
              "absorbing_no_rung_states", "absorbing_worse_than_abandon_states", "absorbing_worse_than_abandon_mass",
              "absorbing_mass_kept", "absorbing_closed"):
        assert c in dp.columns and dp[c].notna().all(), c
    for part in ("vs_skip_loss", "vs_skip_gain", "vs_best_loss", "vs_best_gain"):   # state_solve.GIVE_UP_PARTS
        for c in (f"absorbing_{part}_max", f"absorbing_{part}_mean_visited"):
            assert c in dp.columns and ((dp[c] >= 0) | dp[c].isna()).all(), c
    assert (dp["absorbing_vs_best_gain_max"].fillna(0.0) == 0.0).all()    # the state's own best is never beaten
    assert (dp["absorbing_replaced"] >= 0).all() and (dp["no_trade_bands"] == dp["absorbing_no_trade_bands"]
                                                     - dp["absorbing_replaced"] - dp["absorbing_closed"]).all()
    assert (dp["absorbing_closed"] == 0).all() if not close else (
        dp["absorbing_closed"] <= dp["absorbing_kept_no_legal"]).all()
    man = json.loads((out / "state_solve.csv.manifest.json").read_text(encoding="utf-8"))["parameters"]
    assert man["absorbing_no_trade"] == "best_action" and man["config"] == cfgp.name
    assert man["decision"] == ("E-422; E-444; E-448" if close else "E-422; E-444")
    assert man.get("kept_no_legal") == ("close" if close else None)
    assert man["policies_json"] == f"{out.name}/state_solve_policies.json"
    assert str(tmp_path) not in json.dumps(man) and str(tmp_path).replace("\\", "/") not in json.dumps(man)
    assert sorted(man["absorbing"]) == sorted(dp["policy_id"]) and {f"state_solve_{x}" for x in main} <= set(
        man["absorbing"])
    assert man["policies_sha256"] == SI.sha256_file(out / "state_solve_policies.json")
    assert sorted(json.loads((out / "state_solve_policies.json").read_text(encoding="utf-8"))) == sorted(man["tables"])
    p = run_script(["--config", str(cfgp), "--results-dir", str(out), "--no-comparisons"], timeout=120)
    assert p.returncode != 0 and "REFUSED" in (p.stdout + p.stderr)


def test_run_script_convergence_checks_on_a_tiny_config(tmp_path):
    """`--check grid25` and `--check k12` (E-427) on the tiny configuration: each writes its own result with a manifest
    -- both tables' oracles and rent rounds, one `check` row a phase with the agreement on the main table's visited mass,
    the config's line (0.99) and held = share >= line, and an `all` row holding iff both phases do; `k12` refuses a K = 12
    file whose hash is not the config's, and reads one with check_K rungs; a second run into the same folder is refused."""
    f = synthetic_input(tmp_path)
    write_manifest(f)
    g = synthetic_input(tmp_path, rungs=((61, 0.25), (90, 0.25), (120, 0.25), (147, 0.25)), name="state_solve_inputs_k12")
    write_manifest(g)
    out = tmp_path / "out"
    out.mkdir()
    bad = tiny_run_config(tmp_path, f, SI.sha256_file(f), (g, ""))
    p = run_script(["--config", str(bad), "--check", "k12", "--results-dir", str(out)], timeout=300)
    assert p.returncode != 0 and "REFUSED" in (p.stdout + p.stderr)
    cfgp = tiny_run_config(tmp_path, f, SI.sha256_file(f), (g, SI.sha256_file(g)))
    line = yaml.safe_load(cfgp.read_text(encoding="utf-8"))["grid"]["check_agree_share"]
    for check in ("grid25", "k12"):
        p = run_script(["--config", str(cfgp), "--check", check, "--results-dir", str(out)])
        assert p.returncode == 0, p.stderr[-3000:]
        df = pd.read_csv(out / f"state_solve_check_{check}.csv", low_memory=False)
        assert set(df["section"]) >= {"oracle", "rent_round", "check"}
        ck = df[df["section"] == "check"].set_index("phase")
        assert set(ck.index) == {"combine", "funded", "all"} and (ck["line"] == line).all()
        for ph in ("combine", "funded"):
            assert 0.0 <= ck.loc[ph, "agree_share"] <= 1.0 and ck.loc[ph, "states"] > 0
            assert bool(ck.loc[ph, "held"]) == (ck.loc[ph, "agree_share"] >= line)
        assert bool(ck.loc["all", "held"]) == (bool(ck.loc["combine", "held"]) and bool(ck.loc["funded", "held"]))
        assert ck.loc["combine", "table_check"].endswith("_" + check)
        if check == "grid25":
            assert ck.loc["combine", "states_funded_check"] > ck.loc["combine", "states_funded_main"]
        man = json.loads((out / f"state_solve_check_{check}.csv.manifest.json").read_text(encoding="utf-8"))
        assert man["parameters"]["check"] == check and man["parameters"]["line"] == line
    p = run_script(["--config", str(cfgp), "--check", "grid25", "--results-dir", str(out)], timeout=120)
    assert p.returncode != 0 and "REFUSED" in (p.stdout + p.stderr)


# The guard (nothing vendored or baseline changed) is `tests/test_state_solve_guard.py`: it lists the tree through
# git, so it carries the records marker (scripts/records_scan.py) and this module stays out of the records tier.
