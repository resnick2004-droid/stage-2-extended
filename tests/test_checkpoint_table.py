"""Q-306d: the solved state table as the checkpoint's risk policy (`extended/checkpoint_table.py`,
`scripts/combined_checkpoint.py --table`, the audit's and the mirror's table rows) on synthetic data only: every state
solve result here is written by the test into a temporary folder (`extended.results.write_result`); no bar is read.

What is held:
* **the load**: a result whose manifest passes and whose policies file hashes (line-ending-free) to the manifest's
  `policies_sha256` loads, each policy through the vendored `RiskPolicy.from_dict`; **a wrong hash is refused** (the
  policies file edited after the solve), and so are a CSV that fails its manifest check, a missing policies file, a
  file holding other tables than the manifest names, and a dp row whose conduct flags are not the policy's own;
* **the selection**: the table for the cell's A14 and the dial; **a missing A14 or dial table is refused**;
* **the walker's verdict** (round 2: the walker's table mode, `survey_route.with_table`): a one-R strategy table, a
  table at several R and one with a collect leaf are each executable by the walker's own check in its table mode (the
  round-1 one-R readings kept beside: several R refused there); a table with a flip leaf is refused; the race's
  stretch refusal outside the table mode stays where it is cited;
* **the script**: `--table` holds in the preflight on an executable synthetic table and prints its id; refuses a wrong
  hash, a missing dial table and, before anything, **a planted 2024-01-02 day**; with `--signals-only` refused; **a
  set-2 cell refused** (round 2, item 4: A17's sizing is absorbed by the table, E-422 (5));
  **without `--table` the preflight prints exactly what the script before Q-306d printed** (its source at
  `BASE_COMMIT`, run beside it);
* **the engine executes each action kind as modelled** (`tests/checkpoint_table_child.py`, its own process): dollar
  and room-sized risk, the state's R, collect, abandon, `max_trades` 0, and the payout rule; and **the solve's sizing
  against the engine's** -- the dollar ask's contracts equal at every offered state, the room-sized ask's engine
  contracts at least the solve's, the states where they differ counted (the gap is the engine's room cut, which
  carries no stop-side cost); round 2: **the walker's table-mode room sizing** (`three_way_baseline.table_room_n`
  under the engine's count) **equals the solve's at every offered room-sized state** (0 differ);
* **the payout finding**: the readout's state-weighted shares and the dp row's payouts by kind, read from the file;
  `gap` when the table waits or takes half, `match` when it always takes max;
* **the runner**: `install` swaps the job's risk policy and names the table in its provenance, the job given
  unchanged; the table runner installs it on the cell's design only;
* **the audit**: on the audit tests' toy export under a synthetic table that mirrors its sizing, every trade matches
  (PASS, the share exact); **a planted R and a planted contract count each FAIL**, the matched count down by one; the
  table's conduct flags listed beside the trades that hit them; an export without a table audits as before (no table
  row) and refuses a table given;
* **the mirror**: under the table its risk-policy rows name the table, not `survey_runner.policy_for` /
  `paid_node`, and the paid-table difference is replaced by the table's payout choice.
"""
from __future__ import annotations

import dataclasses
import json
import os
import subprocess
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parent.parent
for _p in (str(ROOT), str(ROOT / "tests")):
    if _p not in sys.path:
        sys.path.insert(0, _p)

from extended import checkpoint_table as CT  # noqa: E402
from extended import results as XR  # noqa: E402  (puts the vendored tree on the path)
from extended import state_solve_inputs as SI  # noqa: E402

from propedge.campaign.risk_policy import Leaf, Phase, RiskPolicy, Tiers  # noqa: E402

CHILD = ROOT / "tests" / "checkpoint_table_child.py"
SCRIPT = ROOT / "scripts" / "combined_checkpoint.py"
#: the commit the script stood at before Q-306d (master at the brief), whose default preflight output is held
BASE_COMMIT = "cba1c06"
CELL = "S3=1000|S2=flat|A14=off|set=1"            # the draft grid's first cell (the toy export's)
SENTINEL = CT.room_sized_sentinel()


def _env():
    env = {k: v for k, v in os.environ.items() if k not in ("PYTEST_CURRENT_TEST", "S2X_CLEAN_RUN")}
    env["OMP_NUM_THREADS"] = "1"
    return env


# ------------------------------------------------------------------------------------------------ synthetic results


def one_r_table(tid: str, funded_open: float = 2000.0, after: float = 250.0, rr: float = 1.0) -> RiskPolicy:
    """A walker-executable table at one R (the audit toy's sizing): the evaluation a $1,000 ask, a funded account
    `funded_open` before its first winning day and `after` from it, the paid phase `after`; abandon far down, no trade
    near the funded floor."""
    combine = Tiers(on="balance", tiers=((-1e9, Leaf("combine abandon", 0.0, None, 0, True)),
                                         (-1990.0, Leaf("combine $1,000 1R", 1000.0, rr, 1))))
    funded = Tiers(on="balance", tiers=((-1e9, Leaf("funded none", after, rr, 0)),
                                        (-1990.0, Tiers(on="win_days", tiers=(
                                            (0.0, Leaf("funded opening", funded_open, rr, 1)),
                                            (1.0, Leaf("funded after", after, rr, 1)))))))
    return RiskPolicy(id=tid, root=Phase(combine=combine, funded=funded, paid=Leaf("paid after", after, rr, 1)))


def multi_r_table(tid: str, collect: bool = False) -> RiskPolicy:
    funded = Tiers(on="balance", tiers=((-1e9, Leaf("funded $250 3R", 250.0, 3.0, 1)),
                                        (0.0, (Leaf("funded collect $250", 250.0, None, 1, False, "collect")
                                               if collect else Leaf("funded $250 1R", 250.0, 1.0, 1)))))
    return RiskPolicy(id=tid, root=Phase(combine=Leaf("combine room 3R", SENTINEL, 3.0, 1), funded=funded))


#: the synthetic input file's rungs (stop ticks, tick scale) and costs a micro in cents (per tier: the Combine's, then
#: the funded ladder's), one setting the same as the other -- distinct numbers so a wrong rung or tier shows
TOY_RUNGS = ((40, 1.0), (90, 0.8))
TOY_CENTS = {"combine": (80.0, 95.0), "funded_0": (30.0, 41.0), "funded_1500": (33.0, 44.0), "funded_2000": (36.0, 47.0)}


def write_inputs(folder: Path) -> Path:
    """A state solve input file (`state_solve_inputs.INPUT_COLUMNS`) in `folder`, both dial settings, with its
    manifest's span in the search years."""
    from extended import state_solve_inputs as SI

    folder.mkdir(parents=True, exist_ok=True)
    rows = []
    for dial in (1, 2):
        for k, (stop, sc) in enumerate(TOY_RUNGS):
            for rr in (1.0, 1.5, 2.0, 2.5, 3.0):
                for tier, cents in TOY_CENTS.items():
                    rows.append({"dial_setting": dial, "rung": k + 1, "stop_ticks": stop, "tick_scale": sc,
                                 "share": 1.0 / len(TOY_RUNGS), "R": rr, "availability": 1.0,
                                 "contracts_cap_tier": tier, "cost_per_contract_cents": cents[k]})
    XR.write_result(pd.DataFrame(rows, columns=list(SI.INPUT_COLUMNS)), "state_solve_inputs",
                    script="tests/test_checkpoint_table.py", seed=None,
                    parameters={"span_first": "2021-01-04", "span_last": "2023-12-29"}, results_dir=folder,
                    exploratory=True, require_seed=False, description="Q-306d synthetic state solve inputs (a test's)")
    return folder / "state_solve_inputs.csv"


def write_solve(folder: Path, policies: dict[str, RiskPolicy], *, readout: list[tuple[float, float, float, float]]
                | None = None, flags: dict[str, str] | None = None) -> Path:
    """A state solve result in `folder`: the policies file beside the CSV, its hash in the manifest; one dp row a
    table (its conduct flags the policy's own unless `flags` plants others), the payout readout rows (`readout`:
    (states, none, half, max) a band) and a control_elig comparison row; the input file beside it (`write_inputs`),
    its hash the manifest's `inputs_sha256` (B-1)."""
    folder.mkdir(parents=True, exist_ok=True)
    inputs = write_inputs(folder)
    pj = folder / "state_solve_policies.json"
    pj.write_bytes((json.dumps({k: p.as_dict() for k, p in policies.items()}, indent=1) + "\n").encode("utf-8"))
    rows = []
    for tid, p in policies.items():
        key = tid[len(CT.PREFIX):]
        fl = (flags or {}).get(tid, "; ".join(p.conduct_flags()))
        rows.append({"section": "dp", "table": key, "conduct_flags": fl, "xfa_payouts_half": 0.0,
                     "xfa_payouts_max": 0.5, "xfa_p_paid": 0.25, "cycle_cash": 100.0, "policy": "dp"})
        for i, (n, a, b, c) in enumerate(readout or [(10.0, 1.0, 0.0, 0.0), (30.0, 0.5, 0.0, 0.5)]):
            rows.append({"section": "readout", "table": key, "choice": CT.READOUT_PAYOUT, "balance_band": 250.0 * i,
                         "states": n, "share:none": a, "share:half": b, "share:max": c})
        rows.append({"section": "comparison", "table": key, "policy": "control_elig", "xfa_p_paid": 0.3,
                     "cycle_cash": 110.0})
    cols = ["section", "table", "policy", "choice", "balance_band", "states", "share:none", "share:half", "share:max",
            "xfa_payouts_half", "xfa_payouts_max", "xfa_p_paid", "cycle_cash", "conduct_flags"]
    XR.write_result(pd.DataFrame(rows, columns=cols), "state_solve", script="tests/test_checkpoint_table.py", seed=None,
                    parameters={"policies_json": "results/state_solve_policies.json",
                                "policies_sha256": SI.sha256_file(pj), "tables": list(policies),
                                "inputs_sha256": SI.sha256_file(inputs)},
                    results_dir=folder, exploratory=True, require_seed=False,
                    description="Q-306d synthetic state solve (a test's; no randomness)")
    return folder / "state_solve.csv"


@pytest.fixture()
def solved(tmp_path):
    tid = CT.table_id("off", 1)
    return write_solve(tmp_path / "solve", {tid: one_r_table(tid)}), tid


# ------------------------------------------------------------------------------------------------ the load


def test_the_table_loads_and_is_selected_by_a14_and_dial(solved):
    csv, tid = solved
    t = CT.load(csv)
    assert t.policies_sha256 == json.loads(Path(str(csv) + ".manifest.json").read_text())["parameters"][
        "policies_sha256"]
    got, pol = CT.select(t, "off", 1)
    assert got == tid == "state_solve_a14_off_set1" and pol.id == tid
    inv = CT.inventory(pol)
    assert inv["combine"]["kinds"] == {"abandon": 1, "dollar": 1} and inv["funded"]["kinds"]["no_trade"] == 1
    assert CT.leaf_kind(Leaf("x", SENTINEL, 3.0, 1), SENTINEL) == "room_sized"
    assert CT.leaf_kind(Leaf("c", 250.0, None, 1, False, "collect"), SENTINEL) == "collect"


def test_the_constants_are_the_solves_and_the_survey_spaces():
    import yaml

    from extended import combined_space as CSP

    cfg = yaml.safe_load((ROOT / "config" / "state_solve_v1.yaml").read_text(encoding="utf-8"))
    assert SENTINEL == float(cfg["room_sized_sentinel"])
    assert tuple(CT.A14_LEVELS) == tuple(CSP.A14_LEVELS)
    # the child's SENTINEL read from its text, never by importing it: the child reads sys.argv at module level, which
    # an xdist worker lacks (the hook's isolation defect at 988d11f; fixed in the merge, E-441)
    import re

    m = re.search(r"^SENTINEL = ([0-9.]+)", (ROOT / "tests" / "checkpoint_table_child.py").read_text(encoding="utf-8"),
                  re.M)
    assert m is not None and float(m.group(1)) == SENTINEL


def test_a_wrong_hash_is_refused(solved):
    csv, _ = solved
    pj = csv.parent / "state_solve_policies.json"
    pj.write_text(pj.read_text(encoding="utf-8").replace('"risk": 250.0', '"risk": 500.0', 1), encoding="utf-8")
    with pytest.raises(CT.TableRefused, match="hashes"):
        CT.load(csv)


def test_a_line_ending_change_alone_is_not_a_change(solved):
    csv, _ = solved
    pj = csv.parent / "state_solve_policies.json"
    raw = pj.read_bytes()
    assert b"\r\n" not in raw
    pj.write_bytes(raw.replace(b"\n", b"\r\n"))
    CT.load(csv)                                              # the LF hash convention (Stage 2 D-503)


@pytest.mark.parametrize("plant", ["csv", "missing", "keys", "flags"])
def test_every_other_mismatch_is_refused(tmp_path, plant):
    tid = CT.table_id("off", 1)
    pols = {tid: one_r_table(tid)}
    if plant == "keys":                                       # the file holds a table the manifest does not name
        csv = write_solve(tmp_path / "s", pols)
        man = json.loads(Path(str(csv) + ".manifest.json").read_text(encoding="utf-8"))
        pj = csv.parent / "state_solve_policies.json"
        d = json.loads(pj.read_text(encoding="utf-8"))
        d["state_solve_a14_off_set2"] = d[tid]
        pj.write_text(json.dumps(d), encoding="utf-8")
        csv2 = write_solve(tmp_path / "t", pols)
        (csv2.parent / "state_solve_policies.json").write_text(json.dumps(d), encoding="utf-8")
        man2 = json.loads(Path(str(csv2) + ".manifest.json").read_text(encoding="utf-8"))
        assert man["parameters"]["tables"] == man2["parameters"]["tables"] == [tid]
        with pytest.raises(CT.TableRefused):
            CT.load(csv2)
        return
    csv = write_solve(tmp_path / "s", pols, flags={tid: "policy 'x', regime 'y': z"} if plant == "flags" else None)
    if plant == "csv":
        csv.write_text(csv.read_text(encoding="utf-8") + "dp,x\n", encoding="utf-8")
    elif plant == "missing":
        (csv.parent / "state_solve_policies.json").unlink()
    with pytest.raises(CT.TableRefused):
        CT.load(csv)


def test_a_missing_a14_or_dial_table_is_refused(solved):
    csv, _ = solved
    t = CT.load(csv)
    for a14, dial in (("elected", 1), ("off", 2)):
        with pytest.raises(CT.TableRefused, match="no solved table"):
            CT.select(t, a14, dial)
    for a14, dial in (("x", 1), ("off", True), ("off", 1.0)):
        with pytest.raises(CT.TableRefused):
            CT.table_id(a14, dial)


# ------------------------------------------------------------------------------------------------ the walker


def flip_table(tid: str) -> RiskPolicy:
    funded = Leaf("funded flip $250 1R", 250.0, 1.0, 1, False, "flip")
    return RiskPolicy(id=tid, root=Phase(combine=Leaf("combine $1,000 1R", 1000.0, 1.0, 1), funded=funded))


def test_the_walker_executes_every_solved_kind_in_its_table_mode_and_refuses_a_flip():
    v = CT.walker_verdict(one_r_table("a"))
    assert v["executable"] and v["mode"] == "table" and v["rr"] == [1.0] and not v["collect"]
    many = CT.walker_verdict(multi_r_table("b"))
    assert many["executable"] and many["rr"] == [1.0, 3.0] and not many["collect"]
    assert {k for k, x in many["one_w"].items() if x != "admitted"} == {"1", "3"}   # round 1's one-R reading
    col = CT.walker_verdict(multi_r_table("c", collect=True))
    assert col["executable"] and col["collect"] and col["collect_leaves"] == 1 and col["rr"] == [3.0]
    fl = CT.walker_verdict(flip_table("d"))
    assert not fl["executable"] and "flip" in fl["refusals"]["table"]
    with pytest.raises(CT.TableRefused, match="cannot execute"):
        CT.check_walker(flip_table("d"), "d")
    src = (ROOT / "extended" / "three_way_baseline.py").read_text(encoding="utf-8")
    assert "the baseline race takes no stretch exit" in src     # outside the table mode the race still refuses it


# ------------------------------------------------------------------------------------------------ the script


def _script(*args: str, cwd: Path = ROOT, script: Path = SCRIPT) -> subprocess.CompletedProcess:
    return subprocess.run([sys.executable, str(script), "--preflight", *args], cwd=str(cwd), env=_env(),
                          capture_output=True, text=True, timeout=600)


def test_the_preflight_holds_on_an_executable_table_and_refuses_the_rest(solved, tmp_path):
    csv, tid = solved
    out, res = str(tmp_path / "studio"), str(tmp_path / "res")
    r = _script("--table", str(csv), "--out", out, "--results-dir", res)
    assert r.returncode == 0, (r.stdout[-2000:], r.stderr[-2000:])
    shown = json.loads(r.stdout.strip().splitlines()[-1])
    assert shown["table"] == tid and shown["policy_id"] == tid and shown["cell"] == CELL
    assert shown["walker"] == "table" and shown["table_rs"] == [1.0]
    r = _script("--table", str(csv), "--cell", "S3=1500|S2=flat|A14=off|set=2", "--out", out, "--results-dir", res)
    assert r.returncode == 2 and "set 1 only" in r.stdout and "E-422 (5)" in r.stdout, r.stdout[-1500:]
    r = _script("--table", str(csv), "--cell", "S3=1500|S2=flat|A14=elected|set=1", "--out", out, "--results-dir",
                res)
    assert r.returncode == 2 and "m-1" in r.stdout and "deferred" in r.stdout, r.stdout[-1500:]
    assert shown["costs"].startswith("state_solve_inputs.csv sha256")
    r = _script("--table", str(csv), "--dial", "2", "--out", out, "--results-dir", res)
    assert r.returncode == 2 and "no solved table" in r.stdout, r.stdout[-1500:]
    r = _script("--table", str(csv), "--last", "2024-01-02", "--out", out, "--results-dir", res)
    assert r.returncode == 2 and "2024-01-02" in r.stdout and "REFUSED" in r.stdout, r.stdout[-1500:]
    r = _script("--table", str(csv), "--signals-only", "--out", out, "--results-dir", res)
    assert r.returncode == 2 and "--signals-only" in r.stdout, r.stdout[-1500:]
    pj = csv.parent / "state_solve_policies.json"
    pj.write_text(pj.read_text(encoding="utf-8") + " ", encoding="utf-8")
    r = _script("--table", str(csv), "--out", out, "--results-dir", res)
    assert r.returncode == 2 and "hashes" in r.stdout, r.stdout[-1500:]
    assert not Path(out).exists() and not Path(res).exists()


def test_the_preflight_refuses_a_table_the_walker_cannot_execute(tmp_path):
    tid = CT.table_id("off", 1)
    csv = write_solve(tmp_path / "s", {tid: flip_table(tid)})
    r = _script("--table", str(csv), "--out", str(tmp_path / "o"), "--results-dir", str(tmp_path / "r"))
    assert r.returncode == 2 and "cannot execute" in r.stdout and "flip" in r.stdout, r.stdout[-1500:]
    csv2 = write_solve(tmp_path / "s2", {tid: multi_r_table(tid, collect=True)})
    r = _script("--table", str(csv2), "--out", str(tmp_path / "o"), "--results-dir", str(tmp_path / "r"))
    assert r.returncode == 0, (r.stdout[-1500:], r.stderr[-1500:])    # round 2: several R and collect execute
    shown = json.loads(r.stdout.strip().splitlines()[-1])
    assert shown["walker"] == "table" and shown["table_rs"] == [3.0]   # the collect leaf asks no R (D-379)


BASE_DRIVER = r'''
import sys
from pathlib import Path
root, src = Path(sys.argv[1]), Path(sys.argv[2])
sys.path.insert(0, str(root))
g = {"__name__": "ck_base", "__file__": str(root / "scripts" / "combined_checkpoint.py")}
exec(compile(src.read_text(encoding="utf-8"), g["__file__"], "exec"), g)
sys.exit(g["main"](sys.argv[3:]))
'''


@pytest.mark.parametrize("extra", [[], ["--dial", "2", "--cell", "S3=1500|S2=flat|A14=elected|set=2"]])
def test_without_table_the_preflight_prints_what_the_script_before_it_printed(tmp_path, extra):
    try:
        src = subprocess.run(["git", "show", f"{BASE_COMMIT}:scripts/combined_checkpoint.py"], cwd=str(ROOT),
                             capture_output=True, text=True, timeout=60, check=True).stdout
    except (subprocess.CalledProcessError, FileNotFoundError, subprocess.TimeoutExpired):
        pytest.skip(f"the script at {BASE_COMMIT} is not in this clone")
    base = tmp_path / "base_script.py"
    base.write_text(src, encoding="utf-8")
    drv = tmp_path / "drv.py"
    drv.write_text(BASE_DRIVER, encoding="utf-8")
    args = ["--preflight", "--out", str(tmp_path / "o"), "--results-dir", str(tmp_path / "r"), *extra]
    old = subprocess.run([sys.executable, str(drv), str(ROOT), str(base), *args], cwd=str(ROOT), env=_env(),
                         capture_output=True, text=True, timeout=600)
    new = subprocess.run([sys.executable, str(SCRIPT), *args], cwd=str(ROOT), env=_env(), capture_output=True,
                         text=True, timeout=600)
    assert old.returncode == new.returncode == 0, (old.stdout[-800:], new.stdout[-800:], new.stderr[-800:])
    assert new.stdout == old.stdout


# ------------------------------------------------------------------------------------------------ the engine


def _child(section: str) -> dict:
    r = subprocess.run([sys.executable, str(CHILD), str(ROOT), section], cwd=str(ROOT), env=_env(),
                       capture_output=True, text=True, timeout=900)
    assert r.stdout.strip(), r.stderr[-3000:]
    return json.loads(r.stdout.strip().splitlines()[-1])


def test_the_engine_executes_each_action_kind_as_the_table_chose():
    got = _child("engine")
    assert got["problems"] == [], got["problems"][:5]
    assert all(v > 0 for v in got["kinds"].values()) and got["combines_abandoned"] > 0
    assert got["decided"].get("funded none", 0) > 0 and got["eligible_closes"] == got["requested_closes"] > 0
    assert got["controls"]["planted_r_caught"] > 0 and got["controls"]["planted_payout_caught"] > 0


def test_the_solves_sizing_against_the_engines():
    got = _child("sizing")
    assert got["problems"] == [], got["problems"][:5]
    for kind in ("combine", "funded"):
        n, differ = got[kind]["compared"]["dollar"]
        assert n > 0 and differ == 0                           # the dollar ask: the engine sizes what the solve did
        assert got[kind]["planted_missed"] == 0                 # the control: a count one higher always differs
    n, differ = got["combine"]["compared"]["room_sized"]
    # the room-sized ask: the engine at least the solve's micros, more where the stop-side cost binds (the gap)
    assert n > 0 and differ == got["combine"]["room_sized_engine_more"] > 0
    # round 2, item 3: the walker's table mode sizes the room-sized ask as the solve does, at every offered state
    wn, wdiffer = got["combine"]["walker_room_sized"]
    assert wn == n and wdiffer == 0 and got["combine"]["walker_planted_missed"] == 0


# ------------------------------------------------------------------------------------------------ the payout


def test_the_payout_finding_is_read_from_the_file(tmp_path):
    tid = CT.table_id("off", 1)
    t = CT.load(write_solve(tmp_path / "g", {tid: one_r_table(tid)},
                            readout=[(10.0, 1.0, 0.0, 0.0), (30.0, 0.5, 0.1, 0.4)]))
    f = CT.payout_finding(t, tid)
    assert f["verdict"] == "gap" and not f["carried"]
    s = f["readout_shares_by_state_count"]
    assert s["none"] == pytest.approx((10 * 1.0 + 30 * 0.5) / 40) and s["half"] == pytest.approx(3 / 40)
    assert f["bands_waiting_beside_max"] == 1 and f["bands_with_half"] == 1 and f["readout_states"] == 40
    assert f["table_payouts_by_mass"] == {"half": 0.0, "max": 0.5} and f["control_elig"]["xfa_p_paid"] == 0.3
    t2 = CT.load(write_solve(tmp_path / "m", {tid: one_r_table(tid)}, readout=[(10.0, 0.0, 0.0, 1.0)]))
    assert CT.payout_finding(t2, tid)["verdict"] == "match"
    assert "lockstep.py" in f["engine_rule"]


# ------------------------------------------------------------------------------------------------ the runner


@dataclasses.dataclass(frozen=True)
class _Job:
    args: dict
    provenance: dict
    route: object = None


def _route():
    from extended import survey_route as SR

    return SR.Route(design_id="toy", slots=(), firm_levers={}, provenance={"T1": "x"}, point_id="p", space=None,
                    design={})


def test_install_swaps_the_policy_and_names_the_table():
    from extended import three_way_baseline as TB

    old = object()
    j = _Job({"path": {"risk_policy": old, "x": 1}, "seed": 3}, {"S4": "by phase", "A1": "a"}, _route())
    pol = multi_r_table("state_solve_a14_off_set1")
    mode = _mode(pol)
    k = CT.install(j, pol.id, pol, mode)
    assert k.args["path"]["risk_policy"] is pol and k.args["path"]["x"] == 1 and k.args["seed"] == 3
    assert j.args["path"]["risk_policy"] is old and TB.TABLE_KEY not in j.args   # the job given unchanged
    assert pol.id in k.provenance[CT.BLOCK_KEY] and k.provenance["S4"].startswith("superseded by")
    # round 2: the route under the table (its R grid, a new design id) and the race's table mode
    assert k.route.table_rs == (1.0, 3.0) and k.route.design_id != "toy" and j.route.table_rs is None
    assert k.args[TB.TABLE_KEY] is mode and mode.sentinel == SENTINEL and mode.table_id == pol.id
    assert mode.rs == (1.0, 3.0) and mode.costs.source.startswith("state_solve_inputs.csv")
    with pytest.raises(CT.TableRefused, match="E-422"):
        CT.install(_Job({**j.args, "state_sizing": object()}, {}, _route()), pol.id, pol, mode)
    # m-1: a job under the DLL election is refused (ElectedDraw refuses the stretch); a mode for another table too
    from extended import dll_election as DE
    from propedge.campaign.lockstep import FundedAccount

    el = _Job({"path": {"risk_policy": old, "funded_account_cls": DE.elected_class(FundedAccount, 1000.0)}}, {},
              _route())
    with pytest.raises(CT.TableRefused, match="m-1"):
        CT.install(el, pol.id, pol, mode)
    with pytest.raises(CT.TableRefused, match="TableMode"):
        CT.install(j, "other", pol, mode)


def _mode(pol):
    """The race mode for `pol` on the synthetic solve's costs (dial 1), its files in a folder removed after."""
    import tempfile

    with tempfile.TemporaryDirectory(prefix="q306d_") as d:
        t = CT.load(write_solve(Path(d) / "solve", {CT.table_id("off", 1): one_r_table(CT.table_id("off", 1))}))
        return CT.table_mode(pol, pol.id, CT.table_costs(t, 1))


def test_the_race_mode_carries_the_solves_costs_and_refuses_the_untested(tmp_path):
    from extended import state_solve as SS
    from extended import state_solve_inputs as SI
    from extended import three_way_baseline as TB

    t = CT.load(write_solve(tmp_path / "s", {CT.table_id("off", 1): one_r_table(CT.table_id("off", 1))}))
    c = CT.table_costs(t, 1)
    cfg = CT._config()
    spec = SS.spec_from_inputs(SI.load_inputs(tmp_path / "s" / "state_solve_inputs.csv", 1, cfg), cfg)
    assert c.stop_ticks == tuple(s for s, _ in TOY_RUNGS) and c.tick_scales == tuple(x for _, x in TOY_RUNGS)
    assert [x[0] for x in c.tiers] == list(TOY_CENTS)
    for ti, row in enumerate((spec.combine_costs,) + tuple(spec.funded_costs)):
        assert c.target_side[ti] == tuple(x.target_side for x in row) and c.stop_side[ti] == tuple(
            x.stop_side for x in row)
    assert c.target_side[0] == tuple(x / 100.0 for x in TOY_CENTS["combine"])
    # a trade's rung by its dollars at the stop a micro, its tier by its kind and cap
    assert c.cost("combine", 50, 40 * 0.5)["rung"] == 1 and c.cost("combine", 50, 90 * 0.8 * 0.5)["rung"] == 2
    assert c.cost("funded", 30, 20.0)["tier"] == "funded_1500"
    with pytest.raises(ValueError, match="names 0"):
        c.cost("funded", 25, 20.0)
    # the input file's hash is the solve's: an edited file is refused
    inp = tmp_path / "s" / "state_solve_inputs.csv"
    inp.write_text(inp.read_text(encoding="utf-8").replace("80.0", "70.0", 1), encoding="utf-8")
    with pytest.raises(CT.TableRefused):
        CT.table_costs(t, 1)
    # m-4: a funded room-sized leaf refused; m-10: a collect table whose carried R lack the widest refused
    room_f = RiskPolicy(id="rf", root=Phase(combine=Leaf("c $1,000 1R", 1000.0, 1.0, 1),
                                            funded=Leaf("funded room 2R", SENTINEL, 2.0, 1)))
    with pytest.raises(CT.TableRefused, match="m-4"):
        CT.table_mode(room_f, "rf", c)
    low = RiskPolicy(id="lo", root=Phase(combine=Leaf("c $1,000 1R", 1000.0, 1.0, 1),
                                         funded=Leaf("k", 250.0, None, 1, False, "collect")))
    with pytest.raises(CT.TableRefused, match="m-10"):
        CT.table_mode(low, "lo", c)
    with pytest.raises(ValueError, match="TableCosts"):
        TB.TableMode(sentinel=SENTINEL, r_max=3.0, table_id="x", rs=(1.0,))


def test_the_installed_table_is_checked_at_the_source():
    import types

    from extended import three_way_baseline as TB

    pol = multi_r_table(CT.table_id("off", 1))
    mode = _mode(pol)
    ok = types.SimpleNamespace(args={TB.TABLE_KEY: mode, "path": {"risk_policy": pol}},
                               table=types.SimpleNamespace(table_rs=(1.0, 3.0)))
    CT.check_installed(ok, mode, pol.id)
    for bad in (types.SimpleNamespace(args={"path": {"risk_policy": pol}}, table=ok.table),
                types.SimpleNamespace(args=ok.args, table=types.SimpleNamespace(table_rs=None)),
                types.SimpleNamespace(args={TB.TABLE_KEY: mode, "path": {"risk_policy": one_r_table("other")}},
                                      table=ok.table)):
        with pytest.raises(CT.TableRefused, match="m-14"):
            CT.check_installed(bad, mode, pol.id)


def test_the_table_runner_installs_on_the_cells_design_only(monkeypatch):
    from extended import combined_engine as CE

    monkeypatch.setattr(CE.CombinedRunner, "job", lambda self, schedule, base: _Job(
        {"path": {"risk_policy": "own"}}, {}, _route()))
    TR = CT.table_runner_class()
    rn = object.__new__(TR)
    pol = one_r_table("state_solve_a14_off_set1")
    rn.table_id, rn.table_policy, rn.table_design = pol.id, pol, {"S3": 1000.0}
    rn.table_mode = _mode(pol)
    assert rn.job({"design": {"S3": 1000.0}}, None).args["path"]["risk_policy"] is pol
    assert rn.job({"design": {"S3": 1500.0}}, None).args["path"]["risk_policy"] == "own"   # the control keeps its own


def test_the_table_runner_still_refuses_a_world_holding_2024_01_02():
    from extended import checkpoint_seeds as CKS
    from extended import combined_checkpoint as CK

    rn = object.__new__(CT.table_runner_class())
    import types

    w = types.SimpleNamespace(coin_source=CKS.world_coin, dates=["2023-12-29", "2024-01-02"])
    with pytest.raises(CK.CheckpointRefused, match="2024-01-02"):
        rn.world = w


# ------------------------------------------------------------------------------------------------ the audit


@pytest.fixture(scope="module")
def toy_export(tmp_path_factory):
    from test_checkpoint_audit import toy

    base = tmp_path_factory.mktemp("q306d")
    tid = CT.table_id("off", 1)
    csv = write_solve(base / "solve", {tid: one_r_table(tid)})
    folder = base / "export"
    info = toy(folder)
    t = CT.load(csv)
    blk = CT.manifest_block(t, tid, t.policies[tid], a14="off", dial=1, verdict=CT.walker_verdict(t.policies[tid]))
    (folder / "export_manifest.json").write_text(json.dumps({"cell": CELL, CT.BLOCK_KEY: blk}, indent=1) + "\n",
                                                 encoding="utf-8")
    return folder, info, csv


def _table_checks(a: dict) -> dict:
    (j,) = a["journeys"].values()
    return {c["key"]: c for c in j["checks"] if c["key"] in ("table_match", "table_conduct")}


def test_the_audit_matches_every_trade_and_bites_on_a_planted_mismatch(toy_export, tmp_path):
    from extended import checkpoint_audit as CA

    folder, info, csv = toy_export
    a = CA.audit_export(folder, void=None)
    c = _table_checks(a)
    m = c["table_match"]
    n = m["counts"]["trades"]
    # m-9: the count traded is read; the toy's #8-rescaled trades (their count asked the leaf's, fewer traded) are
    # reported apart, not matched -- a FLAG, every other trade matching exactly
    lg = info["log"]
    asked = pd.to_numeric(lg["h4_contracts_asked"], errors="coerce")
    resc = int((asked.notna() & (asked != lg["contracts"].astype(float))).sum())
    assert resc > 0 and m["counts"]["rescaled_by_8"] == resc and m["counts"]["differ"] == 0
    assert m["status"] == "FLAG" and m["counts"]["matched"] == n - resc > 0 and \
        m["counts"]["share_exact"] == f"{n - resc}/{n}", (m["summary"], m["examples"])
    assert {"dollar"} <= set(m["counts"]["by_leaf_kind"])
    assert any(h["key"] == "table_match" for h in a["headline"]) and a["state_table"]["table_id"] == m["detail"][
        "table_id"]
    cd = c["table_conduct"]
    assert cd["status"] == "REPORT" and cd["counts"]["flags"] > 0 and cd["counts"]["trades_hitting"] > 0
    log = info["log"]
    for col, val in (("h4_R", 2.0), ("contracts", None)):
        f2 = tmp_path / f"plant_{col}"
        f2.mkdir()
        for p in folder.iterdir():
            if p.is_file():
                (f2 / p.name).write_bytes(p.read_bytes())
        planted = log.copy()
        i = int(np.flatnonzero(planted["h4_acct"].astype(str).str.startswith("funded"))[1])
        planted.loc[i, col] = val if val is not None else int(planted.loc[i, col]) + 1
        if col == "contracts" and "h4_contracts_asked" in planted:
            planted.loc[i, "h4_contracts_asked"] = np.nan
        (f2 / f"{info['name']}.csv").write_text(planted.to_csv(index=False, lineterminator="\n"), encoding="utf-8")
        got = _table_checks(CA.audit_export(f2, void=None))["table_match"]
        assert got["status"] == "FAIL" and got["counts"]["matched"] == n - resc - 1 and got["counts"]["differ"] == 1, \
            (col, got["summary"])
        assert ("R differs" if col == "h4_R" else "contracts") in got["examples"][0]


def test_an_export_without_a_table_audits_as_before_and_refuses_one(toy_export, tmp_path):
    from extended import checkpoint_audit as CA
    from test_checkpoint_audit import toy

    folder = tmp_path / "plain"
    toy(folder)
    a = CA.audit_export(folder, void=None)
    assert not _table_checks(a) and "state_table" not in a
    assert [h["key"] for h in a["headline"]] == [k for k, _ in CA.CHECKS]
    with pytest.raises(CA.AuditRefused, match="names none"):
        CA.audit_export(folder, void=None, table=toy_export[2])


# ------------------------------------------------------------------------------------------------ the mirror


def test_the_mirror_names_the_table(toy_export, tmp_path):
    from extended import studio_mirror as SM

    folder, _, _ = toy_export
    m = SM.build(folder)
    rows = {r["field"]: r for r in m.fields}
    tid = CT.table_id("off", 1)
    for f in ("risk_policy", "risk_policy.paid", "risk_policy.rr"):
        assert tid in rows[f]["source"] and "policy_for" not in rows[f]["source"], rows[f]
    assert "paid_node" not in rows["risk_policy"]["source"] and "not survey_runner.paid_node" in \
        rows["risk_policy.paid"]["source"]
    assert m.spec["risk_policy"]["id"] == tid
    whats = [d["what"] for d in m.differences]
    assert "table_payout" in whats and "paid_rr" not in whats
    from test_checkpoint_audit import toy

    plain = tmp_path / "plain"
    toy(plain)
    m0 = SM.build(plain)
    r0 = {r["field"]: r for r in m0.fields}
    assert "policy_for" in r0["risk_policy"]["source"] and "paid_rr" in [d["what"] for d in m0.differences]
