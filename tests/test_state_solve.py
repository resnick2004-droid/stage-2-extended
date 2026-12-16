"""Q-306 (E-422 (5), rulings (a)-(f)): the state solve's adapter, its input interface and its run scripts.

The adapter's checks run in child processes (`tests/state_solve_synthetic.py`, one section each: the vendored tree goes
on the child's path, never the runner's); the input interface's in this process (`extended/state_solve_inputs.py`
imports no engine); the scripts as the lead runs them, on a synthetic input file in a temporary folder. The full-space
identity is marked `heavy` (the lead runs it under `run.lock`). No bar, no atlas, no walk, no outcome, no randomness.
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest
import yaml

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
    """Ruling (f): without Q-304's normaliser the stop scaling raises NotImplementedError("Q-304 not merged"); a
    synthetic identity scaler passes the stops through; a bad scaler is refused."""
    df = pd.DataFrame(sig_rows(DAYS[:3]))
    with pytest.raises(NotImplementedError, match="Q-304 not merged"):
        SI.normalise_stops(df)
    with pytest.raises(NotImplementedError, match="Q-304 not merged"):
        SI.normalise_stops(df, normaliser="extended.no_such_module:scale")
    out = SI.normalise_stops(df, scaler=lambda r: r["stop_ticks"].to_numpy(float))
    assert np.array_equal(out, df["stop_ticks"].to_numpy(float))
    with pytest.raises(SI.InputRefused):
        SI.normalise_stops(df, scaler=lambda r: -r["stop_ticks"].to_numpy(float))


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
                           supply_cap=5, tiers=SI.tiers_of(cfg), cost_cents=lambda s, c: 100.0 + s / 10 + c / 100,
                           scaler=lambda r: r["stop_ticks"].to_numpy(float))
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
                    rows.append({"dial_setting": s, "rung": k, "stop_ticks": stop + 10 * (s - 1), "share": share,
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
