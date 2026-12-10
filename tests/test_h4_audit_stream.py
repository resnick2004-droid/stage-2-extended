"""Q-188c: H4's streamed auditor (`scripts/h4_rebaseline.py`'s `run_h4_audit`) against the whole-frame auditor it
replaces (`_run_h4_audit_whole`, the auditor as it stood at 52b5464, its body unchanged).

The condition: on the same inputs the two return the same result, refuse with the same class and message, and hand
every check the same values in the same order -- the recomputed summary (its CSV's sha256), every unit's trades given
to the strict-overlap count, every race row given to the scalar oracle with its keywords, the files given to the
price-level scan. The cases run in a process of their own (`tests/h4_audit_cases.py`) on two baselines' synthetic
merged files, read in chunks of 7 rows (every file in pieces, a unit's trades split across chunks and, in `plain`,
interleaved with other units'); a planted defect for each check, made to fire in both. The replay (it reads the bars)
is not run here: its inputs the streamed auditor keeps are held to the whole frame's expressions. Light: no bar, no
held file, no `results/`.
"""
from __future__ import annotations

import json
import math
import re
import subprocess
import sys
from pathlib import Path
from typing import Any

import pytest

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

IDENTITY = ("plain", "sorted_trades")
#: each planted defect, the refusal it must meet (class, message), and how far the audit got (its records) is compared
REFUSALS: dict[str, tuple[str, str]] = {
    "no_probe": ("H4AuditRefused", r"^REFUSED \(m-3\): auditor requires both h4_0_probe\.csv and h4_as_traded\.csv$"),
    "probe_sha": ("H4AuditRefused", r"^REFUSED \(m-3\): h4_0_probe\.csv sha256 mismatch vs manifest$"),
    "as_traded_sha": ("H4AuditRefused", r"^REFUSED \(m-3\): h4_as_traded\.csv sha256 mismatch vs manifest$"),
    "not_sealed": ("H4AuditRefused", r"^REFUSED \(m-3\): h4_as_traded manifest does not confirm"),
    "units_sha": ("H4AuditRefused", r"^REFUSED \(m-3\): h4_w42_input units_files_sha256\[p15\]="),
    "parity": ("H4AuditRefused", r"^REFUSED \(m-3\): h4_w42_input mismatch vs h4_units_p15 on taken_mean$"),
    "starts": ("H4AuditRefused", r"^REFUSED \(Q-188e\): h4_w42_input starts for p14 are not the calendar"),
    "summary_length": ("H4AuditRefused", r"^auditor summary length mismatch for p14: \d+ != \d+$"),
    "summary_value": ("H4AuditRefused", r"^auditor summary mismatch for p15 column r1_p50$"),
    "runner_overlap": ("H4OverlapRefused", r"^auditor overlap mismatch on p15/.*recomputed=0, runner=1$"),
    "overlap_blank": ("ValueError", r"NaN"),
    "recomputed_overlap": ("H4OverlapRefused", r"^auditor overlap mismatch on p14/.*recomputed=1, runner=0$"),
    "oracle": ("H4OracleRefused", r"^REFUSED \(planted\)"),
    "price": ("H4AuditRefused", r"^price-level guard refused: planted$"),
}


@pytest.fixture(scope="module")
def cases(tmp_path_factory: pytest.TempPathFactory) -> dict[tuple[str, str, Any], dict[str, Any]]:
    import os

    work = tmp_path_factory.mktemp("h4audit")
    out = work / "cases.json"
    run = subprocess.run([sys.executable, str(ROOT / "tests" / "h4_audit_cases.py"), str(out), str(work / "w")],
                         cwd=str(ROOT), capture_output=True, text=True, encoding="utf-8", timeout=900,
                         env={**os.environ, "OMP_NUM_THREADS": "1", "OPENBLAS_NUM_THREADS": "1"})
    assert run.returncode == 0, f"{run.stdout[-2000:]}\n{run.stderr[-4000:]}"
    return {(r["case"], r["impl"], r.get("chunk")): r for r in json.loads(out.read_text(encoding="utf-8"))}


@pytest.mark.parametrize("case", IDENTITY)
def test_the_streamed_audit_equals_the_whole_frame_audit(cases: dict, case: str) -> None:
    whole, st = cases[(case, "whole", None)], cases[(case, "stream", 7)]
    assert whole["ok"] and st["ok"], (whole.get("msg"), st.get("msg"))
    assert st["result"] == whole["result"]
    assert st["recorded"] == whole["recorded"] and st["recorded_n"] == whole["recorded_n"]
    n = whole["recorded_n"]
    assert n["summary"] == 2 and n["overlap"] > 0 and n["oracle"] > 0 and n["price"] == 1
    assert whole["result"]["sampled_units_verified"] == n["overlap"]
    assert whole["result"]["sampled_race_trades_verified"] == n["oracle"]


def test_the_default_chunk_too(cases: dict) -> None:
    a, b = cases[("plain", "stream", None)], cases[("plain", "whole", None)]
    assert a["result"] == b["result"] and a["recorded"] == b["recorded"]


def test_the_cases_have_power(cases: dict) -> None:
    """The trade log's order reaches the checks (the sorted log hands them the units in another order), so equal
    records are not equal by construction."""
    p, s = cases[("plain", "whole", None)], cases[("sorted_trades", "whole", None)]
    assert p["recorded"]["summary"] == s["recorded"]["summary"]
    assert p["recorded"]["overlap"] != s["recorded"]["overlap"] and p["recorded"]["oracle"] != s["recorded"]["oracle"]


@pytest.mark.parametrize("case", sorted(REFUSALS))
def test_every_check_refuses_in_both(cases: dict, case: str) -> None:
    cls, pat = REFUSALS[case]
    whole, st = cases[(case, "whole", None)], cases[(case, "stream", 7)]
    for r in (whole, st):
        assert not r["ok"] and r["exc"] == cls, (r["impl"], r.get("exc"), r.get("msg"))
        assert re.search(pat, r["msg"]), (r["impl"], r["msg"])
    assert st["msg"] == whole["msg"]
    assert st["recorded"] == whole["recorded"] and st["recorded_n"] == whole["recorded_n"]   # as far, the same values


def test_the_harness_reads_the_real_adapter(cases: dict) -> None:
    """Q-188e: the audits read H4-C's own file through the REAL `HC.w42_readings` (a `BaselineReading` a baseline, its
    matrices at `.values[key]`): no stub of the adapter in the harness, and a planted cell the adapter accepts (its
    sha256 and digest re-bound) is refused by the parity check alone. On 537311e's code every case crashed here with
    `TypeError: 'BaselineReading' object is not subscriptable`."""
    src = (ROOT / "tests" / "h4_audit_cases.py").read_text(encoding="utf-8")
    assert not re.search(r"w42_readings\s*=\s*lambda", src) and "scripts import h4_collect" in src
    for impl, ch in (("whole", None), ("stream", 7)):
        r = cases[("plain", impl, ch)]
        assert r["ok"] and r["result"]["w42_baselines"] == ["naive_coin", "p14", "p15", "p16"], r.get("msg")
    for impl, ch in (("whole", None), ("stream", 7)):
        r = cases[("parity", impl, ch)]
        assert r["exc"] == "H4AuditRefused" and "taken_mean" in r["msg"] and r["recorded_n"]["summary"] == 1   # p14 passed first


def test_the_real_price_level_scan_passes_the_audits_inputs_and_refuses_a_planted_one(cases: dict) -> None:
    r = cases[("price_real", "both", None)]
    assert r["names"] == ["h4_w42_input.csv"] and r["planted_refused"] is True


def test_the_replay_inputs_are_the_whole_frames(cases: dict) -> None:
    r = cases[("replay_inputs", "both", None)]
    assert r["same_overlaps"] and r["same_by_key"] and r["same_seed_max"] and r["n_by_key"] > 0 and r["n_wanted"] > 0


def test_projection() -> None:
    from scripts import h4_rebaseline as H4R

    mb = 2**20
    got = H4R.project_audit_peak_mb(400 * mb, 4)
    want = (H4R.AUDIT_PEAK_BASE_MB + H4R.AUDIT_PEAK_PER_ARM_UNITS_MB * 100) * H4R.AUDIT_REAL_OVER_SYNTHETIC
    assert math.isclose(got, want)
    # within the merge's budget at P-14's and P-15's merged units files (their bytes, by stat, in the held checkouts
    # h4b-merge-p14 and h4b-merge-p15 at 52b5464)
    for size in (645374962, 651721440):
        assert H4R.project_audit_peak_mb(size, 4) < H4R.MERGE_MEM_BUDGET_MB
    for size, arms in ((0, 4), (-1, 4), (1.5, 4), (True, 4), (mb, 0)):
        with pytest.raises(H4R.HA.H4AuditRefused, match="cannot be projected"):
            H4R.project_audit_peak_mb(size, arms)


def test_the_cli_runs_the_streamed_audit_and_a_subset_refuses_what_it_does_not_know() -> None:
    from scripts import h4_rebaseline as H4R

    src = (ROOT / "scripts" / "h4_rebaseline.py").read_text(encoding="utf-8")
    main = src[src.index("def main("):]
    assert "res = run_h4_audit(baselines=" in main and "_run_h4_audit_whole" not in main
    assert len(re.findall(r"_run_h4_audit_whole\(", src)) == 1
    with pytest.raises(H4R.HA.H4AuditRefused, match="not a non-empty subset"):
        H4R.run_h4_audit(baselines=["p99"])
    with pytest.raises(H4R.HA.H4AuditRefused, match="not a non-empty subset"):
        H4R.run_h4_audit(baselines=[])


def test_measure_audit_refuses_without_the_lock(tmp_path) -> None:
    """The audit's memory measurement is heavy at the real sizes: refused unless run.lock is held by its job."""
    import os

    env = {k: v for k, v in os.environ.items() if k != "S2X_LOCK_HOLDER"}
    r = subprocess.run([sys.executable, str(ROOT / "scripts" / "h4_merge_memory.py"), "measure-audit",
                        "--shape", "p14=1000000:1000000", "--scales", "0.01"], cwd=str(ROOT),
                       capture_output=True, text=True, encoding="utf-8", timeout=300, env=env)
    assert r.returncode != 0 and "S2X_LOCK_HOLDER is unset" in (r.stdout + r.stderr)
