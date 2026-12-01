"""Q-188b: H4-B's streamed merge (`scripts/h4_rebaseline.py`'s `merge_h4_b_parts`) against the in-memory merge it
replaces: 7ed79fb's `merge_h4_b_parts` AND its `summarise_baseline_readings`, both loaded from git
(`scripts/h4_merge_memory.py`'s `merge_reference_at`; the red team's m-4), and the renamed copy
`_merge_h4_b_parts_in_memory` beside it. **What the identity rests on:** the reference runs in today's module
namespace, so the helpers it calls (`HA`, `JM`, `SCAL`, the writer) are today's; a change to one of them reaches both
sides alike and is not caught here (the summariser test below holds today's summariser to 7ed79fb's source on the
same helpers).

The condition: the streamed merge's three files are byte-identical (raw sha256) to the in-memory merge's -- row order,
float forms and header included -- and their manifests agree in every field but the time and the disk free beside
rc-3's check; every refusal of the in-memory merge still fires on a planted defect and leaves no merged file. The
cases run in a process of their own (`tests/h4_merge_cases.py`: the merge imports the vendored writer) on small
synthetic parts (deterministic values, no randomness): the parts' types differing as the real parts' do, the tags out
of start order, an arm of two readings, blank arms and readings, a write chunk smaller than every part; coverage and
duplicates planted at a part boundary. Positive controls: the streamed merge with its cast removed differs from the
reference; the summariser's refactor is held to its 7ed79fb source. Light: no bar, no held part, no `results/`.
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

from scripts import h4_merge_memory as MM  # noqa: E402

IDENTITY = ("plain", "types", "order", "odd_arms")
#: each planted defect and the refusal it must meet (class, message)
REFUSALS: dict[str, tuple[str, str]] = {
    "missing_units": ("H4AuditRefused", r"^missing part file: .*h4_units_p14_p2\.csv$"),
    "missing_trades": ("H4AuditRefused", r"^missing part file: .*h4_trades_p14_p3\.csv$"),
    "sha_units": ("H4AuditRefused", r"^h4_units_p14_p3\.csv: sha256 mismatch vs manifest$"),
    "sha_trades": ("H4AuditRefused", r"^h4_trades_p14_p3\.csv: sha256 mismatch vs manifest$"),
    "schedules": ("H4AuditRefused", r"^p14 merge: parts built on different schedules_sha256"),
    "kept": ("H4AuditRefused", r"^p14 merge: parts built on different kept schedules"),
    "gap_at_boundary": ("H4AuditRefused", r"^p14 merge: covered 8 starts != 9 search calendar starts$"),
    "extra_start": ("H4AuditRefused", r"^p14 merge: covered 9 starts != 8 search calendar starts$"),
    "dup_at_boundary": ("H4AuditRefused", r"^p14 merge: duplicate \(start, seed\) rows across parts$"),
    "dup_one_seed": ("H4AuditRefused", r"^p14 merge: duplicate \(start, seed\) rows across parts$"),
    "overlap": ("H4OverlapRefused", r"^p14 merge: non-zero strict_overlaps in merged units$"),
    "disk": ("H4AuditRefused", r"^REFUSED \(rc-3\): free disk"),
}
#: the refusals the streamed merge makes before it parses any part (the files and their manifests alone)
BEFORE_PARSING = ("missing_units", "missing_trades", "sha_units", "sha_trades", "schedules", "kept", "disk")


@pytest.fixture(scope="module")
def cases(tmp_path_factory: pytest.TempPathFactory) -> dict[tuple[str, str, Any], dict[str, Any]]:
    work = tmp_path_factory.mktemp("h4merge")
    out = work / "cases.json"
    run = subprocess.run([sys.executable, str(ROOT / "tests" / "h4_merge_cases.py"), str(out), str(work / "w")],
                         cwd=str(ROOT), capture_output=True, text=True, encoding="utf-8", timeout=900,
                         env={**__import__("os").environ, "OMP_NUM_THREADS": "1", "OPENBLAS_NUM_THREADS": "1"})
    assert run.returncode == 0, f"{run.stdout[-2000:]}\n{run.stderr[-4000:]}"
    rows = json.loads(out.read_text(encoding="utf-8"))
    return {(r["case"], r["impl"], r.get("chunk")): r for r in rows}


@pytest.mark.parametrize("case", IDENTITY)
def test_streamed_merge_is_byte_identical(cases: dict, case: str) -> None:
    mem, st = cases[(case, "memory", None)], cases[(case, "stream", 7)]
    assert mem["ok"] and st["ok"], (mem.get("msg"), st.get("msg"))
    assert st["sha256"] == mem["sha256"]
    for name, man in mem["manifests"].items():
        assert MM.manifest_differences(man, st["manifests"][name]) == [], name
        assert man["sha256"] == mem["sha256"][name]
    assert mem["rows"]["h4_readings_p14.csv"] > 0 and mem["rows"]["h4_units_p14.csv"] > 0
    assert st["parses"] > mem["parses"]                    # the streamed merge re-reads, verified, instead of holding


def test_streamed_merge_default_chunk(cases: dict) -> None:
    assert cases[("plain", "stream", None)]["sha256"] == cases[("plain", "memory", None)]["sha256"]


def test_identity_cases_have_power(cases: dict) -> None:
    """Positive controls: the types case differs from the reference when the parts are written in their own types,
    and the tags-out-of-order case moves the units and not the trades."""
    nocast, mem = cases[("types", "stream_nocast", 7)], cases[("types", "memory", None)]
    assert nocast["ok"] and nocast["sha256"]["h4_trades_p14.csv"] != mem["sha256"]["h4_trades_p14.csv"]
    plain, order = cases[("plain", "memory", None)], cases[("order", "memory", None)]
    assert order["sha256"]["h4_units_p14.csv"] == plain["sha256"]["h4_units_p14.csv"]      # units sorted
    assert order["sha256"]["h4_readings_p14.csv"] == plain["sha256"]["h4_readings_p14.csv"]
    assert order["sha256"]["h4_trades_p14.csv"] != plain["sha256"]["h4_trades_p14.csv"]    # trades in tag order
    assert cases[("odd_arms", "memory", None)]["rows"]["h4_units_p14.csv"] > plain["rows"]["h4_units_p14.csv"]


@pytest.mark.parametrize("case", sorted(REFUSALS))
def test_every_refusal_fires(cases: dict, case: str) -> None:
    cls, pat = REFUSALS[case]
    for impl in ("memory", "stream"):
        r = cases[(case, impl, None)]
        assert not r["ok"] and r["refused"], (impl, r.get("msg"))
        assert r["exc"] == cls, (impl, r["exc"], r["msg"])
        assert re.search(pat, r["msg"]), (impl, r["msg"])
        assert r["outputs_left"] == [], (impl, r["outputs_left"])     # a refused merge writes nothing


@pytest.mark.parametrize("case", BEFORE_PARSING)
def test_stream_refuses_before_parsing(cases: dict, case: str) -> None:
    """The part files' existence, their sha256 against their manifests, the schedule hashes and the disk are checked
    before any part is parsed (a skipped up-front check is caught here even where a later read would catch it)."""
    assert cases[(case, "stream", None)]["parses"] == 0


def test_each_read_is_verified(cases: dict) -> None:
    """A part file changed after the up-front check is refused at its next read, before it is parsed."""
    r = cases[("reread_changed", "stream", None)]
    assert not r["ok"] and r["exc"] == "H4AuditRefused"
    assert r["msg"] == "h4_units_p14_p2.csv: sha256 mismatch vs manifest" and r["outputs_left"] == []


def test_a_trades_part_changed_during_the_writes_is_refused(cases: dict) -> None:
    """m-2: a trades part changed after the units were streamed is refused at its re-read (the trades pass)."""
    r = cases[("trades_reread_changed", "stream", None)]
    assert not r["ok"] and r["exc"] == "H4AuditRefused"
    assert r["msg"] == "h4_trades_p14_p2.csv: sha256 mismatch vs manifest"


def test_a_streamed_row_count_off_the_parts_is_refused(cases: dict) -> None:
    """m-2: rows dropped while an arm is gathered make the streamed count differ from the parts' count: refused."""
    r = cases[("count_mismatch", "stream", None)]
    assert not r["ok"] and r["exc"] == "H4AuditRefused"
    assert re.fullmatch(r"h4_units_p14\.csv: streamed \d+ rows, the merge counted \d+", r["msg"]), r["msg"]


@pytest.mark.parametrize("case", ("trades_reread_changed", "count_mismatch", "reread_changed"))
def test_a_refusal_while_streaming_leaves_nothing(cases: dict, case: str) -> None:
    """m-3: a refusal while the tables are streamed (after the readings, before any result is written) leaves no file
    in the results folder -- no partial CSV, no manifest -- and nothing in the staging folder; restored, the same merge
    reruns into the same folder (no `ResultExists`)."""
    r = cases[(case, "stream", None)]
    assert not r["ok"] and r["outputs_left"] == [] and r["stage_left"] == []
    if case == "trades_reread_changed":
        assert r["rerun_ok"] and len(r["rerun_outputs"]) == 6, r.get("rerun_msg")


def test_every_successful_merge_leaves_its_staging_folder_empty(cases: dict) -> None:
    done = [r for k, r in cases.items() if k[1].startswith("stream") and r.get("ok")]
    assert done and all(r["stage_left"] == [] for r in done)


def test_the_renamed_copy_equals_the_reference(cases: dict) -> None:
    assert cases[("plain", "memory_here", None)]["sha256"] == cases[("plain", "memory", None)]["sha256"]


def test_the_text_case_is_text() -> None:
    """m-1: the word `text_in` writes is no blank token of `pd.read_csv`, so the part reads the column as text (the
    text-against-number concatenation the types case claims), and the cases saw it so."""
    import io

    import pandas as pd

    t = MM.trades_frame("p14", MM.synth_dates(3), 0, 3, 8, text_in=["exit_code"])
    got = pd.read_csv(io.StringIO(t.to_csv(index=False)))["exit_code"]
    assert str(got.dtype) in ("str", "object") and (got == MM.TEXT_WORD).sum() == 1


def test_the_types_case_reads_a_text_column(cases: dict) -> None:
    assert cases[("types", "memory", None)]["p3_exit_code_dtype"] in ("str", "object")


def test_measure_refuses_without_the_lock(tmp_path) -> None:
    """m-7: `h4_merge_memory.py measure` is heavy at the real sizes: refused unless run.lock is held by its job."""
    import os

    env = {k: v for k, v in os.environ.items() if k != "S2X_LOCK_HOLDER"}
    r = subprocess.run([sys.executable, str(ROOT / "scripts" / "h4_merge_memory.py"), "measure", "--sizes-from",
                        f"p14={tmp_path}:p1", "--scales", "0.01"], cwd=str(ROOT), capture_output=True, text=True,
                       encoding="utf-8", timeout=300, env=env)
    assert r.returncode != 0 and "S2X_LOCK_HOLDER is unset" in (r.stdout + r.stderr)
    assert not list(tmp_path.iterdir())


def test_projection_refused_when_it_cannot_be_made(cases: dict) -> None:
    r = cases[("empty_units_file", "stream", None)]
    assert not r["ok"] and "the merge's peak cannot be projected" in r["msg"] and r["parses"] == 0


def test_summariser_refactor_unchanged(cases: dict) -> None:
    r = cases[("summariser_refactor", "both", None)]
    assert r["old_equals_new"] and r["old_equals_groups"] and r["rows"] > 0


def test_projection_function() -> None:
    from scripts import h4_rebaseline as H4R

    mb = 2**20
    got = H4R.project_merge_peak_mb([100 * mb, 60 * mb], [300 * mb, 10 * mb], 4)
    units = H4R.MERGE_PEAK_PER_ARM_UNITS_MB * 40 + H4R.MERGE_PEAK_PER_UNITS_PART_MB * 100
    want = H4R.MERGE_PEAK_BASE_MB + max(units, H4R.MERGE_PEAK_PER_TRADES_PART_MB * 300)
    assert math.isclose(got, want)
    # the units phase governs when the units outweigh the largest trades part
    assert math.isclose(H4R.project_merge_peak_mb([100 * mb] * 8, [mb] * 8, 4),
                        H4R.MERGE_PEAK_BASE_MB + H4R.MERGE_PEAK_PER_ARM_UNITS_MB * 200
                        + H4R.MERGE_PEAK_PER_UNITS_PART_MB * 100)
    # within the brief's budget at P-14's and P-15's part sizes (their files' bytes, read by stat on 2026-11-28: P-14's
    # p1 to p5; P-15's p1 to p7, p5 the rerun in h4-b-p15-p5r)
    p14_u = [181921079, 137596835, 105012098, 119950046, 95873459]
    p14_t = [279913576, 201104505, 167059955, 195104800, 129572354]
    p15_u = [89592450, 119265646, 120094342, 120559730, 118693443, 69188009, 9633599]
    p15_t = [121168743, 191347413, 173558068, 191400950, 187964198, 101742644, 8509407]
    assert H4R.project_merge_peak_mb(p14_u, p14_t, 4) < H4R.MERGE_MEM_BUDGET_MB
    assert H4R.project_merge_peak_mb(p15_u, p15_t, 4) < H4R.MERGE_MEM_BUDGET_MB
    for ub, tb, arms in (([], [], 4), ([mb], [], 4), ([0], [mb], 4), ([mb], [-1], 4), ([mb], [1.5], 4),
                         ([mb], [mb], 0), ([True], [mb], 4)):
        with pytest.raises(H4R.HA.H4AuditRefused, match="cannot be projected"):
            H4R.project_merge_peak_mb(ub, tb, arms)


def test_cli_runs_the_streamed_merge() -> None:
    src = (ROOT / "scripts" / "h4_rebaseline.py").read_text(encoding="utf-8")
    main = src[src.index("def main("):]
    assert "res = merge_h4_b_parts(args.baseline, tags)" in main and "_in_memory" not in main
    # the reference is called by nothing in the runner (only its definition names it)
    assert len(re.findall(r"_merge_h4_b_parts_in_memory\(", src)) == 1


@pytest.mark.parametrize("window", (126, 252))
def test_funded_lifetime_compact_is_jm_funded_lifetime(monkeypatch: pytest.MonkeyPatch, window: int) -> None:
    """(31) read unit by unit into arrays equals `JM.funded_lifetime` on the decoded list, field for field and float
    for float, across decode chunks (blank units, accounts activated after the window, open, breached, payouts)."""
    import pandas as pd

    from extended import h4_audit as HA
    from extended import journey_measures as JM
    from scripts import h4_rebaseline as H4R

    vals = [MM._POOL[k % len(MM._POOL)] if k % 7 else float("nan") for k in range(41)] + ["", "5/-1/window/6+9"]
    ser = pd.Series(vals, dtype="str")
    want = JM.funded_lifetime([HA.decode_funded_accounts(v, window=window) for v in ser.tolist()], window)
    monkeypatch.setattr(H4R, "FUNDED_DECODE_UNITS", 5)
    got = H4R.funded_lifetime_compact(ser, window)
    assert want["n_accounts"] > 100 and 0 < want["n_censored"] < want["n_accounts"]
    for k in ("curve_payouts", "curve_sessions", "n_accounts", "n_censored"):
        assert got[k] == want[k], k
    empty = H4R.funded_lifetime_compact(pd.Series([float("nan")] * 3, dtype="str"), window)
    ref = JM.funded_lifetime([[], [], []], window)
    assert empty["curve_payouts"] == ref["curve_payouts"] and empty["n_accounts"] == 0


def test_representative_keeps_a_value_for_every_column() -> None:
    """`_representative` keeps, for each column, a row where it is not blank (if any): under pandas 3 `pd.concat`
    chooses types from the types alone, but a pandas that skips all-blank frames (pandas 2's rule) would read it."""
    import numpy as np
    import pandas as pd

    from scripts import h4_rebaseline as H4R

    df = pd.DataFrame({"a": [np.nan] * 5 + [1.5] + [np.nan] * 4, "b": ["x"] + [np.nan] * 9, "c": [np.nan] * 10,
                       "d": list(range(10))})
    rep = H4R._representative(df)
    assert list(rep.columns) == list(df.columns) and list(rep.dtypes) == list(df.dtypes)
    for c in ("a", "b", "d"):
        assert rep[c].notna().any(), c
    assert rep["c"].isna().all() and len(rep) <= df.shape[1]
    assert len(H4R._representative(df.iloc[:0])) == 0
