"""Q-188b: the streamed H4-B merge's memory, measured, and its byte identity on real prefixes.

`scripts/h4_rebaseline.py`'s `merge_h4_b_parts` is streamed (one part file, or one arm's units, held at a time);
`_merge_h4_b_parts_in_memory` is the merge as it stood at 7ed79fb, kept as the reference. This script:

* `synth` -- writes synthetic H4-B parts (`synth_parts`): the real files' columns and types, rows of the real width
  (a unit's funded-account string about a kilobyte, as the real ones are), every value a deterministic function of the
  row's position (no randomness, so no seed). Their sizes are a baseline's real part files' sizes times `--scale`
  (`--sizes-from` names the folder holding the real parts; only their byte sizes are read, by `stat`).
* `run` -- one merge (`--impl stream|memory`) on a folder of parts, in this process, reporting its peak working set
  (`extended.procmem`, Windows' psapi: the process's peak since it started, so each run is its own process).
* `measure` -- **heavy at the real sizes: refused unless run.lock is held by its job** (`HA.check_run_lock`, run it
  through `scripts/run_clean.py --hours --mem-gb`). `synth` at each `--scales`, then `run` of each implementation in a
  child process of its own; prints
  every peak and the streamed merge's projection (`project_merge_peak_mb`) beside it, and a straight-line fit of the
  peak on the scale with its value at scale 1 (the real parts' sizes): the projection's method.
* `measure-audit` -- **heavy at the real sizes: refused unless run.lock is held by its job**. Q-188c: for each
  `--shape BASELINE=UNITS_BYTES:TRADES_BYTES` (a baseline's merged files' sizes) and each `--scales`, `synth-audit`
  builds the auditor's inputs (synthetic merged files of those sizes' rows, the probe files, the collection stubbed)
  and `run-audit` runs each auditor (`--impls stream,whole`; the whole one only up to `--memory-max-scale`) in a child
  process of its own without the replay, printing each peak, the streamed auditor's projection beside it, and whether
  the two returned the same result.
* `audit-prefix-identity` -- Q-188c: the first rows of real held parts copied into a temporary folder, merged by the
  streamed merge, and audited by both auditors (each in its own process, H4's own checks recorded, no replay); prints
  their results or refusals and the recorded inputs' sha256. The copies are deleted after.
* `prefix-identity` -- copies the first `--units-rows` / `--trades-rows` rows of real held parts (copies of prefixes,
  into a temporary folder; the sources are only read) with manifests of their own, runs both merges on the copies (each
  in its own folder, its own process) and prints each output's raw sha256 pair; deletes the copies after.

Every run here writes into temporary folders only (never `results/`, never a held folder); the preconditions and the
search calendar are stubbed (`stub_merge_inputs`) to the synthetic or prefix parts' own starts. Light: no bar is read.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path
from types import SimpleNamespace
from typing import Any, Mapping, Sequence

for _k in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_k, "1")

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

#: the units files' columns as H4-B writes them (a real part's header, 76 columns)
UNIT_COLS: tuple[str, ...] = (
    "baseline", "arm", "reading", "block", "start_idx", "start", "seed", "sessions_left", "obs", "strict_overlaps",
    "net_month_1", "peak_month_1", "net_month_2", "peak_month_2", "net_month_3", "peak_month_3", "first_pass_days",
    "cash_to_first_pass", "cash_to_first_pass_censored", "evaluations_before_first_pass",
    "evaluations_before_first_pass_censored", "first_payout_days", "spent_before_first_payout",
    "spent_before_first_payout_censored", "first_payout_size", "break_even_days_126", "net_month_6", "peak_oop_126",
    "longest_wait_126", "longest_wait_126_censored", "orders_max", "orders_mean", "accounts_max", "accounts_mean",
    "screen_hours_mean", "screen_hours_max", "taken_mean", "offered_mean", "passed_by_21", "paid_by_21",
    "peak_oop_12_months", "share_months_positive", "net_month_12", "return_on_money_at_risk", "monthly_net_4_12_median",
    "monthly_net_4_12_mean", "spread_monthly_net", "payouts_per_month", "payouts_per_fee", "longest_no_payout_months",
    "largest_month_payout_share", "break_even_days_252", "fell_below_be_252", "deepest_fall_after_be_252",
    "first_pass_days_252", "cash_to_first_pass_252", "cash_to_first_pass_252_censored",
    "evaluations_before_first_pass_252", "evaluations_before_first_pass_252_censored", "first_payout_days_252",
    "spent_before_first_payout_252", "spent_before_first_payout_252_censored", "first_payout_size_252",
    "longest_wait_252", "longest_wait_252_censored", "fill_failures", "day_ends", "out_of_room_accounts",
    "time_exit_clip_credit", "funded_lifetimes", "move_trades", "b_redrawn", "b_historical", "be_differs",
    "be_unrecorded", "tb_overlaps",
)
#: the units columns a real part reads as whole numbers (the rest but the text columns read as floats)
UNIT_INT = frozenset((
    "start_idx", "seed", "sessions_left", "obs", "strict_overlaps", "cash_to_first_pass_censored",
    "evaluations_before_first_pass_censored", "spent_before_first_payout_censored", "longest_wait_126_censored",
    "cash_to_first_pass_252_censored", "evaluations_before_first_pass_252_censored",
    "spent_before_first_payout_252_censored", "longest_wait_252_censored", "fill_failures", "day_ends",
    "out_of_room_accounts", "move_trades", "b_redrawn", "b_historical", "be_differs", "be_unrecorded", "tb_overlaps",
))
UNIT_TEXT = frozenset(("baseline", "arm", "reading", "block", "start", "funded_lifetimes"))
#: the units columns blank in some rows of a real part (conditional measures)
UNIT_SOMETIMES_BLANK = frozenset(("first_payout_size", "largest_month_payout_share", "fell_below_be_252",
                                  "deepest_fall_after_be_252", "first_payout_size_252"))
#: H4-B's arms and their readings (`ARM_SPECS`)
ARMS: tuple[tuple[str, str], ...] = (("off", "martingale_outcome"), ("off_as_walked", "as_walked"),
                                     ("worse_1", "martingale_outcome"), ("missed_0.1", "martingale_outcome"))
#: the trades columns (`TRADE_LOG_COLS` at 7ed79fb; parts run at 8538664 lack the last two)
TRADE_COLS: tuple[str, ...] = (
    "baseline", "arm", "reading", "start", "start_date", "seed_index", "day_idx", "trade_date", "trade_idx", "acct_kind",
    "acct_index", "decision", "sub", "underlying", "fill_bar", "exit_bar_at_R", "exit_bar_latest", "time_limit",
    "be_open", "sigma", "stop_ticks", "R", "kind_hist", "G", "L_ticks", "room", "d", "fee", "e_cost", "xt_cost",
    "xs_cost", "xf_cost", "law", "exit_code", "p", "s1", "n1", "s2", "n2", "move_x", "move_moved", "move_G2",
    "move_down2", "race_need", "out", "need", "need_logged",
)
TRADE_INT = frozenset(("start", "seed_index", "day_idx", "trade_idx", "acct_index", "decision", "sub", "fill_bar",
                       "time_limit", "be_open", "stop_ticks", "race_need", "need_logged"))
TRADE_TEXT = frozenset(("baseline", "arm", "reading", "start_date", "trade_date", "acct_kind", "underlying",
                        "kind_hist", "law"))
TRADE_SOMETIMES_BLANK = frozenset(("L_ticks", "exit_code", "p", "s1", "n1", "s2", "n2", "move_x", "move_moved",
                                   "move_G2", "move_down2", "need"))
#: the word `text_in` puts in a numeric column: not one of `pd.read_csv`'s blank tokens (the red team's m-1: "n/a"
#: is one, and read as a blank), so the part reads the column as text
TEXT_WORD = "abc"
#: the merged files a merge writes
OUT_NAMES = ("h4_units_{b}.csv", "h4_readings_{b}.csv", "h4_trades_{b}.csv")
#: an audit-sample unit's taken trades in the synthetic log (H4-B samples about 1 % of the units; each sampled unit's
#: log holds its year's trades: hundreds of rows)
SAMPLE_UNIT_ROWS = 800
#: a real units part's mean bytes a row and a trades part's (H4-B's parts on this machine: their sizes over their rows)
UNIT_ROW_BYTES = 1370
TRADE_ROW_BYTES = 231


def synth_dates(n: int) -> list[str]:
    """`n` weekday dates from 2020-01-02 (a synthetic calendar: the merge's coverage check reads only its list)."""
    out, d = [], pd.Timestamp("2020-01-02")
    while len(out) < n:
        if d.weekday() < 5:
            out.append(d.strftime("%Y-%m-%d"))
        d += pd.Timedelta(days=1)
    return out


def _floats(i: np.ndarray, j: int) -> np.ndarray:
    """Deterministic floats: one column in six with long decimal forms, the rest short (as the real files print them:
    a real units row is about 1,370 bytes with its kilobyte of funded accounts, a trades row about 231)."""
    if j % 6 == 0:
        return ((i * 7919 + j * 104729) % 99991) / 7.0
    return ((i * 31 + j * 17) % 97).astype(float)


def _funded_pool(n: int = 97, target_len: int = 1036) -> list[str]:
    """Decodable funded-account strings (`act/end/ending/arrivals`) about `target_len` characters long."""
    pool = []
    for k in range(n):
        toks, a = [], 0
        while sum(len(t) + 1 for t in toks) < target_len:
            act = (k * 13 + a * 7) % 240
            end = act + 2 + (a % 19)
            arr = "+".join(str(act + 1 + q) for q in range(a % 3))
            toks.append(f"{act}/{end if end <= 252 else -1}/{'breach' if end <= 252 else 'window'}/{arr}")
            a += 1
        pool.append(";".join(toks))
    return pool


_POOL = _funded_pool()


def units_frame(baseline: str, dates: Sequence[str], lo: int, hi: int, n_seeds: int, *, n_sessions: int,
                arms: Sequence[tuple[str, str]] = ARMS, drop: Sequence[str] = (), blank_ints: Sequence[str] = (),
                all_blank: Sequence[str] = ()) -> pd.DataFrame:
    """Synthetic units for starts `[lo, hi)` (rows ordered start, arm, seed as H4-B writes them); a start's sessions
    left is `n_sessions` for two starts in four (every horizon read), else 130 or 40 (some horizons not). `drop` leaves
    columns out; `blank_ints` blanks one row of a whole-number column (so this part reads it as floats); `all_blank` blanks a
    column in every row."""
    n_a = len(arms)
    k = np.arange((hi - lo) * n_a * n_seeds, dtype=np.int64)
    s_idx = lo + k // (n_a * n_seeds)
    a_idx = (k // n_seeds) % n_a
    c_idx = k % n_seeds
    rid = s_idx * 100_000 + a_idx * 1_000 + c_idx
    cols: dict[str, Any] = {}
    for j, c in enumerate(UNIT_COLS):
        if c == "baseline":
            v: Any = np.full(len(k), baseline, dtype=object)
        elif c == "arm":
            v = np.array([arms[a][0] for a in range(n_a)], dtype=object)[a_idx]
        elif c == "reading":
            v = np.array([arms[a][1] for a in range(n_a)], dtype=object)[a_idx]
        elif c == "block":
            v = np.full(len(k), "search", dtype=object)
        elif c == "start_idx":
            v = s_idx
        elif c == "start":
            v = np.asarray(dates, dtype=object)[s_idx]
        elif c == "seed":
            v = c_idx
        elif c == "sessions_left":
            v = np.array([n_sessions, n_sessions, 130, 40], dtype=np.int64)[s_idx % 4]
        elif c == "obs":
            v = np.minimum(252, np.array([n_sessions, n_sessions, 130, 40], dtype=np.int64)[s_idx % 4])
        elif c == "strict_overlaps":
            v = np.zeros(len(k), dtype=np.int64)
        elif c == "funded_lifetimes":
            v = np.asarray(_POOL, dtype=object)[rid % len(_POOL)]
            v = np.where(rid % 11 == 0, np.nan, v)
        elif c in UNIT_INT:
            v = (rid + j) % 2 if c.endswith("_censored") else (rid + j) % 5
        elif c in ("passed_by_21", "paid_by_21"):
            v = ((rid + j) % 2).astype(float)                      # a share's per-unit value is 0 or 1
        else:
            v = _floats(rid, j)
            if c in UNIT_SOMETIMES_BLANK:
                v = np.where((rid + j) % 3 == 0, np.nan, v)
        cols[c] = v
    df = pd.DataFrame(cols, columns=list(UNIT_COLS))
    for c in blank_ints:
        df[c] = df[c].astype(float)
        df.loc[df.index[len(df) // 2], c] = np.nan
    for c in all_blank:
        df[c] = np.nan
    return df.drop(columns=list(drop))


def trades_frame(baseline: str, dates: Sequence[str], lo: int, hi: int, rows: int, *, drop: Sequence[str] = (),
                 blank_ints: Sequence[str] = (), text_in: Sequence[str] = (), unit_seeds: int | None = None
                 ) -> pd.DataFrame:
    """`rows` synthetic audit-sample trade rows over starts `[lo, hi)`. `drop`, `blank_ints` as `units_frame`;
    `text_in` puts a word in one row of a numeric column (so this part reads it as text); `unit_seeds`, when given,
    gives the rows to the units as H4-B's audit sample does: a run of `SAMPLE_UNIT_ROWS` rows a unit (one arm, one
    start, a seed in `0 .. unit_seeds - 1`), the units spread over the arms and starts."""
    k = np.arange(rows, dtype=np.int64)
    span = max(1, hi - lo)
    s_idx = lo + (k * span) // max(1, rows)
    cols: dict[str, Any] = {}
    for j, c in enumerate(TRADE_COLS):
        if c in ("baseline", "underlying"):
            v: Any = np.full(rows, baseline if c == "baseline" else "NQ", dtype=object)
        elif c == "arm":
            v = np.array([a for a, _ in ARMS], dtype=object)[k % len(ARMS)]
        elif c == "reading":
            v = np.array([r for _, r in ARMS], dtype=object)[k % len(ARMS)]
        elif c in ("start_date", "trade_date"):
            v = np.asarray(dates, dtype=object)[s_idx]
        elif c == "acct_kind":
            v = np.where(k % 3 == 0, "funded", "combine").astype(object)
        elif c == "kind_hist":
            v = np.array(["t", "s", "x"], dtype=object)[k % 3]
        elif c == "law":
            v = np.array(["race", "move"], dtype=object)[k % 2]
        elif c == "start":
            v = s_idx
        elif c in TRADE_INT:
            v = (k * 31 + j) % 1400
        else:
            v = _floats(k, j)
            if c in TRADE_SOMETIMES_BLANK:
                v = np.where((k + j) % 4 == 0, np.nan, v)
        cols[c] = v
    df = pd.DataFrame(cols, columns=list(TRADE_COLS))
    if unit_seeds is not None:
        u = k // SAMPLE_UNIT_ROWS                                       # the unit a row belongs to
        df["arm"] = np.array([a for a, _ in ARMS], dtype=object)[u % len(ARMS)]
        df["reading"] = np.array([r for _, r in ARMS], dtype=object)[u % len(ARMS)]
        df["seed_index"] = (u // len(ARMS)) % int(unit_seeds)
        df["start"] = lo + (u // (len(ARMS) * int(unit_seeds))) % span
    for c in blank_ints:
        df[c] = df[c].astype(float)
        if len(df):
            df.loc[df.index[len(df) // 2], c] = np.nan
    for c in text_in:
        df[c] = df[c].astype(object)
        if len(df):
            df.loc[df.index[0], c] = TEXT_WORD
    return df.drop(columns=list(drop))


def sha256_file(p: Path | str) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def write_part_file(df: pd.DataFrame, path: Path, parameters: Mapping[str, Any]) -> None:
    """A part file and a sidecar the merge reads (its `sha256` and `parameters`), as the writer lays them out."""
    df.to_csv(path, index=False)
    man = {"result_file": path.name, "sha256": sha256_file(path), "rows": int(len(df)),
           "columns": [str(c) for c in df.columns], "parameters": dict(parameters), "git_commit": "synthetic",
           "git_dirty": False}
    Path(f"{path}.manifest.json").write_text(json.dumps(man, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def part_parameters(lo: int, hi: int, *, schedules: str = "a" * 64, kept: str | None = "b" * 64,
                    tally: bool = True) -> dict[str, Any]:
    pm: dict[str, Any] = {"start_lo": lo, "start_hi": hi, "exact_checked": hi - lo, "exact_differs": 0,
                          "oracle_checked_trades": 3, "rung_alerts_sum": 5, "keys_checked": 7,
                          "schedules_sha256": schedules, "bundle_meta": {} if kept is None else {"kept_trades_sha256": kept}}
    if tally:
        pm["exact_differs_by_kind"] = {"off": {"21": {"same": hi - lo, "within": 1}}}
    return pm


def stub_merge_inputs(dates: Sequence[str]) -> None:
    """In this process only: the merge's preconditions (the pinned declaration, the clean checkout) and its search
    calendar stubbed to `dates`, so a merge runs on parts in a temporary folder."""
    from extended import h4_audit as HA
    from extended import search_calendar as SCAL

    HA.assert_h4_preconditions = lambda root, **kw: {"stub": "synthetic merge inputs (Q-188b)"}   # type: ignore
    SCAL.load_search_calendar = lambda path=None: SimpleNamespace(dates=tuple(dates))           # type: ignore


def synth_parts(folder: Path, baseline: str, units_bytes: Sequence[int], trades_bytes: Sequence[int], *,
                n_seeds: int = 128, unit_keys: bool = False) -> dict[str, Any]:
    """Synthetic parts in `folder` with the rows real files of `units_bytes[i]` / `trades_bytes[i]` bytes hold (at the
    real files' bytes a row, `UNIT_ROW_BYTES` / `TRADE_ROW_BYTES`), the starts split as the sizes are; returns the tags
    and the dates (the stubbed calendar)."""
    folder.mkdir(parents=True, exist_ok=True)
    per_start = len(ARMS) * n_seeds * UNIT_ROW_BYTES
    n_starts = [max(1, int(round(b / per_start))) for b in units_bytes]
    dates = synth_dates(sum(n_starts))
    tags, lo = [], 0
    for i, (ns, tb) in enumerate(zip(n_starts, trades_bytes), 1):
        tag = f"s{i}"
        hi = lo + ns
        u = units_frame(baseline, dates, lo, hi, n_seeds, n_sessions=300)
        write_part_file(u, folder / f"h4_units_{baseline}_{tag}.csv", part_parameters(lo, hi))
        del u
        t = trades_frame(baseline, dates, lo, hi, max(1, int(tb // TRADE_ROW_BYTES)),
                         unit_seeds=n_seeds if unit_keys else None)
        write_part_file(t, folder / f"h4_trades_{baseline}_{tag}.csv", part_parameters(lo, hi))
        del t
        tags.append(tag)
        lo = hi
    spec = {"baseline": baseline, "tags": tags, "dates": dates}
    (folder / "parts.json").write_text(json.dumps(spec), encoding="utf-8")
    return spec


def summariser_at(commit: str) -> Any:
    """`summarise_baseline_readings` as `commit` held it (its source from git), run in today's module namespace: the
    reference for Q-188b's change to its (31) reading (`funded_lifetime_compact`) and its `groups=` route."""
    import ast

    from scripts import h4_rebaseline as H4R

    src = subprocess.run(["git", "show", f"{commit}:scripts/h4_rebaseline.py"], cwd=ROOT, capture_output=True,
                         check=True).stdout.decode("utf-8")
    fn_src = next(ast.get_source_segment(src, n) for n in ast.parse(src).body
                  if isinstance(n, ast.FunctionDef) and n.name == "summarise_baseline_readings")
    ns = dict(vars(H4R))
    exec(compile(fn_src, f"summarise_baseline_readings@{commit}", "exec"), ns)   # noqa: S102 -- git's own copy
    return ns["summarise_baseline_readings"]


def merge_reference_at(commit: str) -> Any:
    """`merge_h4_b_parts` as `commit` held it, with `commit`'s `summarise_baseline_readings` (both sources from git, run
    in one copy of today's module namespace): the in-memory merge end to end at `commit` (the red team's m-4). The
    helpers it calls (`HA`, `JM`, `SCAL`, `RES`, the writer) are today's."""
    import ast

    from scripts import h4_rebaseline as H4R

    src = subprocess.run(["git", "show", f"{commit}:scripts/h4_rebaseline.py"], cwd=ROOT, capture_output=True,
                         check=True).stdout.decode("utf-8")
    body = {n.name: ast.get_source_segment(src, n) for n in ast.parse(src).body if isinstance(n, ast.FunctionDef)}
    ns = dict(vars(H4R))
    for name in ("summarise_baseline_readings", "merge_h4_b_parts"):
        exec(compile(body[name], f"{name}@{commit}", "exec"), ns)          # noqa: S102 -- git's own copy
    return ns["merge_h4_b_parts"]


def run_merge(folder: Path, impl: str) -> dict[str, Any]:
    """One merge on the parts in `folder` (its `parts.json`), in this process; its peak working set and outputs."""
    spec = json.loads((folder / "parts.json").read_text(encoding="utf-8"))
    stub_merge_inputs(spec["dates"])
    from extended import procmem as PM
    from scripts import h4_rebaseline as H4R

    if impl == "memory_v0":
        H4R.summarise_baseline_readings = summariser_at("7ed79fb")          # type: ignore[assignment]
    fn = {"stream": H4R.merge_h4_b_parts, "memory": H4R._merge_h4_b_parts_in_memory,
          "memory_v0": H4R._merge_h4_b_parts_in_memory}[impl]
    before = float(PM.working_set_mb(peak=True))
    t0 = time.perf_counter()
    fn(spec["baseline"], spec["tags"], results_dir=folder)
    out = {"impl": impl, "elapsed_s": round(time.perf_counter() - t0, 1), "peak_before_mb": round(before, 1),
           "peak_mb": round(float(PM.working_set_mb(peak=True)), 1),
           "sha256": {n.format(b=spec["baseline"]): sha256_file(folder / n.format(b=spec["baseline"]))
                      for n in OUT_NAMES}}
    return out


# --------------------------------------------------------------------------------------------- the audit (Q-188c)


def synth_audit_inputs(folder: Path, baseline: str, units_bytes: int, trades_bytes: int, n_parts: int = 3
                       ) -> dict[str, Any]:
    """The auditor's inputs for one baseline in `folder`: merged files of about the rows a real merged file of
    `units_bytes` / `trades_bytes` holds (synthetic parts merged by the streamed merge, the parts then removed; every
    trade row one of the units'), the H4-0 and H4-A files with their manifests, and H4-C's collection stubbed to the
    units' own deciding-arm matrices (`audit_readings.npz`, the sidecar naming the units file's sha256)."""
    from extended import wave42 as W42
    from scripts import h4_rebaseline as H4R

    spec = synth_parts(folder, baseline, [max(1, units_bytes // n_parts)] * n_parts,
                       [max(1, trades_bytes // n_parts)] * n_parts, unit_keys=True)
    stub_merge_inputs(spec["dates"])
    H4R.merge_h4_b_parts(baseline, spec["tags"], results_dir=folder)
    for tag in spec["tags"]:
        for kind in ("units", "trades"):
            q = folder / f"h4_{kind}_{baseline}_{tag}.csv"
            q.unlink()
            Path(f"{q}.manifest.json").unlink()
    _audit_side_files(folder, baseline, spec)
    return spec


def _audit_side_files(folder: Path, baseline: str, spec: dict[str, Any]) -> None:
    """The auditor's inputs beside a baseline's merged files in `folder`: H4-C's collection stubbed to the units' own
    deciding-arm matrices (`audit_readings.npz`; its sidecar names the starts and the units file's sha256), the H4-0
    and H4-A files with their manifests, and `parts.json` (the spec, the merged files' sizes)."""
    from extended import wave42 as W42

    up = folder / f"h4_units_{baseline}.csv"
    off = []
    for ch in pd.read_csv(up, chunksize=200_000, usecols=["arm", "reading", "start", "seed", *W42.REQUIRED]):
        off.append(ch[(ch["arm"] == W42.ARM) & (ch["reading"] == W42.READING)])
    o = pd.concat(off).sort_values(["start", "seed"], kind="stable")
    np.savez(folder / "audit_readings.npz", **{k: o.pivot(index="start", columns="seed", values=k)
                                                .loc[spec["dates"]].to_numpy(dtype=float) for k in W42.REQUIRED})
    del off, o
    for name, text, pm in (("h4_0_probe.csv", "x\nsealed\n", {}),
                           ("h4_as_traded.csv", "x\nas_traded\n", {"h4_0_sealed_hash_matched": True}),
                           (W42.COLLECTION_RESULT, "x\ncollection\n",
                            {"starts": list(spec["dates"]), "units_files_sha256": {baseline: sha256_file(up)}})):
        q = folder / name
        q.write_text(text, encoding="utf-8")
        Path(f"{q}.manifest.json").write_text(json.dumps({"sha256": sha256_file(q), "parameters": pm}),
                                              encoding="utf-8")
    spec["units_bytes"] = int(up.stat().st_size)
    spec["trades_bytes"] = int((folder / f"h4_trades_{baseline}.csv").stat().st_size)
    (folder / "parts.json").write_text(json.dumps(spec), encoding="utf-8")


def _norm(v: Any) -> Any:
    """A value as the checks read it: a number as a float (blank as None), anything else as text."""
    if v is None:
        return None
    if isinstance(v, (bool, np.bool_)):
        return bool(v)
    if isinstance(v, (int, float, np.integer, np.floating)):
        return None if np.isnan(float(v)) else float(v)
    return str(v)


def run_audit(folder: Path, impl: str, real_checks: bool = False) -> dict[str, Any]:
    """One audit (`--impl stream|whole`) of the inputs in `folder`, in this process, without the replay (it reads the
    bars). By default the overlap count, the oracle and the price scan pass every input (synthetic values are not
    trades), so the run measures the reading; with `real_checks` they are H4's own, each wrapped by a recorder that
    keeps every input it is handed. Its peak working set, result (or refusal) and the recorded inputs' sha256."""
    from extended import h4_audit as HA
    from extended import h4_collect as HC
    from extended import procmem as PM
    from scripts import h4_rebaseline as H4R

    spec = json.loads((folder / "parts.json").read_text(encoding="utf-8"))
    stub_merge_inputs(spec["dates"])
    with np.load(folder / "audit_readings.npz") as z:
        mats = {k: z[k] for k in z.files}
    H4R.BASELINES = (spec["baseline"],)                                  # type: ignore[assignment]
    HC.w42_readings = lambda csv_path, sidecar: {spec["baseline"]: mats}  # type: ignore[assignment]
    rec: dict[str, Any] = {"overlap": hashlib.sha256(), "oracle": hashlib.sha256(), "price": hashlib.sha256(),
                           "summary": hashlib.sha256()}
    n = {k: 0 for k in rec}
    real = {"ov": HA.count_strict_overlaps, "orc": HA.verify_race_trade_row, "price": H4R.check_h4_price_levels,
            "summ": H4R.summarise_baseline_readings}

    def _add(k: str, item: Any) -> None:
        rec[k].update(json.dumps(item, sort_keys=True, default=str).encode("utf-8"))
        n[k] += 1

    if real_checks:
        def ov_rec(recs: Any, **kw: Any) -> int:
            _add("overlap", [{k: _norm(v) for k, v in r.items()} for r in recs])
            return real["ov"](recs, **kw)

        def orc_rec(row: Any, **kw: Any) -> float:
            _add("oracle", {"row": {k: _norm(v) for k, v in row.items()}, **{k: _norm(v) for k, v in kw.items()}})
            return real["orc"](row, **kw)

        def price_rec(rdir: Path, root: Path = ROOT) -> list[str]:
            _add("price", sorted(q.name for q in Path(rdir).glob("h4_*.csv")))
            return real["price"](rdir, root)

        HA.count_strict_overlaps = ov_rec                                # type: ignore[assignment]
        HA.verify_race_trade_row = orc_rec                               # type: ignore[assignment]
        H4R.check_h4_price_levels = price_rec                            # type: ignore[assignment]
    else:
        HA.count_strict_overlaps = lambda recs, **kw: 0                  # type: ignore[assignment]
        HA.verify_race_trade_row = lambda row, **kw: 0.0                 # type: ignore[assignment]
        H4R.check_h4_price_levels = lambda rdir, root=ROOT: sorted(q.name for q in Path(rdir).glob("h4_*.csv"))  # type: ignore

    def summ_rec(*a: Any, **k: Any) -> pd.DataFrame:
        out = real["summ"](*a, **k)
        _add("summary", hashlib.sha256(out.to_csv(index=False).encode("utf-8")).hexdigest())
        return out

    H4R.summarise_baseline_readings = summ_rec                           # type: ignore[assignment]
    fn = {"stream": H4R.run_h4_audit, "whole": H4R._run_h4_audit_whole}[impl]
    before = float(PM.working_set_mb(peak=True))
    t0 = time.perf_counter()
    out: dict[str, Any] = {"impl": impl}
    try:
        out["result"] = fn(results_dir=folder, verify_replay=False)
    except Exception as exc:                                               # noqa: BLE001 -- recorded, not hidden
        out["refused"] = f"{type(exc).__name__}: {str(exc)[:300]}".replace(str(folder), "<folder>")
    out.update({"elapsed_s": round(time.perf_counter() - t0, 1), "peak_before_mb": round(before, 1),
                "peak_mb": round(float(PM.working_set_mb(peak=True)), 1),
                "projected_mb": round(H4R.project_audit_peak_mb(int(spec["units_bytes"]), len(H4R.ARM_SPECS)), 1),
                "recorded": {k: v.hexdigest() for k, v in rec.items()}, "recorded_n": n})
    return out


def audit_prefix_identity(sources: Sequence[Path], units_rows: int, trades_rows: int, work: Path, baseline: str
                          ) -> dict[str, Any]:
    """Copy the first rows of each real part into `work/m` (copies of prefixes, manifests of their own), merge them
    with the streamed merge, add the auditor's other inputs (`_audit_side_files`), and run the whole-frame and the
    streamed auditor each on its own copy in its own process with H4's own overlap count, oracle and price scan
    (recorded), without the replay. Returns each one's result or refusal and its recorded inputs' sha256. The copies
    are deleted after."""
    m = work / "m"
    m.mkdir(parents=True, exist_ok=True)
    tags, starts = [], set()
    try:
        for i, up in enumerate(sources, 1):
            tp = up.with_name(up.name.replace("h4_units_", "h4_trades_"))
            tag = f"x{i}"
            for src, kind, nrows in ((up, "units", units_rows), (tp, "trades", trades_rows)):
                with open(src, "rb") as fh:
                    head = b"".join(fh.readline() for _ in range(nrows + 1))
                man = json.loads(Path(f"{src}.manifest.json").read_text(encoding="utf-8"))
                dst = m / f"h4_{kind}_{baseline}_{tag}.csv"
                dst.write_bytes(head)
                Path(f"{dst}.manifest.json").write_text(
                    json.dumps(dict(man, sha256=hashlib.sha256(head).hexdigest(), result_file=dst.name)),
                    encoding="utf-8")
                if kind == "units":
                    u = pd.read_csv(dst)
                    starts |= set(u.loc[(u["arm"] == "off") & (u["reading"] == "martingale_outcome"), "start"].astype(str))
            tags.append(tag)
        spec = {"baseline": baseline, "tags": tags, "dates": sorted(starts)}
        (m / "parts.json").write_text(json.dumps(spec), encoding="utf-8")
        _child(["run", "--dir", str(m), "--impl", "stream"])
        for tag in tags:
            for kind in ("units", "trades"):
                q = m / f"h4_{kind}_{baseline}_{tag}.csv"
                q.unlink()
                Path(f"{q}.manifest.json").unlink()
        _audit_side_files(m, baseline, spec)
        out: dict[str, Any] = {"sources": [str(x) for x in sources], "units_rows": units_rows,
                               "trades_rows": trades_rows}
        for impl in ("whole", "stream"):
            d = work / impl
            shutil.copytree(m, d)
            r = _child(["run-audit", "--dir", str(d), "--impl", impl, "--real-checks"])
            out[impl] = {k: r.get(k) for k in ("result", "refused", "recorded", "recorded_n")}
        w, st = out["whole"], out["stream"]
        out["identical"] = (w["result"] == st["result"] and w["refused"] == st["refused"]
                            and w["recorded"] == st["recorded"] and w["recorded_n"] == st["recorded_n"])
        return out
    finally:
        for d in (m, work / "whole", work / "stream"):
            shutil.rmtree(d, ignore_errors=True)


def measure_audit(shapes: Sequence[tuple[str, int, int]], scales: Sequence[float], impls: Sequence[str],
                  whole_max_scale: float, work: Path) -> list[dict[str, Any]]:
    rows = []
    for name, ub, tb in shapes:
        for sc in scales:
            folder = work / f"audit_{name}_s{sc:g}"
            if folder.exists():
                shutil.rmtree(folder)
            _child(["synth-audit", "--dir", str(folder), "--baseline", name, "--units-bytes", str(int(ub * sc)),
                    "--trades-bytes", str(int(tb * sc))])
            spec = json.loads((folder / "parts.json").read_text(encoding="utf-8"))
            results = {}
            for impl in impls:
                if impl == "whole" and sc > whole_max_scale:
                    continue
                r = _child(["run-audit", "--dir", str(folder), "--impl", impl])
                results[impl] = r["result"]
                rows.append({"shape": name, "scale": sc, "impl": impl, "units_mb": round(spec["units_bytes"] / 2**20, 1),
                             "trades_mb": round(spec["trades_bytes"] / 2**20, 1), "peak_mb": r["peak_mb"],
                             "base_mb": r["peak_before_mb"], "elapsed_s": r["elapsed_s"],
                             "projected_mb": r["projected_mb"] if impl == "stream" else None,
                             "phases": [ln.split("] ", 1)[-1] for ln in r["log"]]})
                print(json.dumps(rows[-1]), flush=True)
            if len(results) == 2:
                print(json.dumps({"shape": name, "scale": sc, "same_result": results["stream"] == results["whole"]}),
                      flush=True)
            shutil.rmtree(folder)
    return rows


def real_sizes(folder: Path, baseline: str, tags: Sequence[str]) -> tuple[list[int], list[int]]:
    """The byte sizes of a baseline's real part files (`stat` only; nothing is read)."""
    ub = [int((folder / f"h4_units_{baseline}_{t}.csv").stat().st_size) for t in tags]
    tb = [int((folder / f"h4_trades_{baseline}_{t}.csv").stat().st_size) for t in tags]
    return ub, tb


def _child(args: list[str]) -> dict[str, Any]:
    out = subprocess.run([sys.executable, str(Path(__file__).resolve()), *args], capture_output=True, text=True,
                         encoding="utf-8", cwd=str(ROOT), timeout=7200)
    if out.returncode:
        raise RuntimeError(f"child {args} failed:\n{out.stdout[-3000:]}\n{out.stderr[-3000:]}")
    res = json.loads(out.stdout.strip().splitlines()[-1])
    res["log"] = [ln.strip() for ln in out.stdout.splitlines() if "[H4-B merge" in ln or "[H4 audit" in ln]
    return res


def measure(sizes: Sequence[tuple[str, list[int], list[int]]], scales: Sequence[float], impls: Sequence[str],
            work: Path) -> list[dict[str, Any]]:
    from scripts import h4_rebaseline as H4R

    rows = []
    for name, ub, tb in sizes:
        for s in scales:
            folder = work / f"{name}_s{s:g}"
            if folder.exists():
                shutil.rmtree(folder)
            sub_u = [max(1, int(b * s)) for b in ub]
            sub_t = [max(1, int(b * s)) for b in tb]
            _child(["synth", "--dir", str(folder), "--baseline", name, "--units-bytes", ",".join(map(str, sub_u)),
                    "--trades-bytes", ",".join(map(str, sub_t))])
            got_u, got_t = real_sizes(folder, name, json.loads((folder / "parts.json").read_text())["tags"])
            proj = H4R.project_merge_peak_mb(got_u, got_t, len(H4R.ARM_SPECS))
            shas = {}
            for impl in impls:
                for n in OUT_NAMES:
                    for q in (folder / n.format(b=name), Path(f"{folder / n.format(b=name)}.manifest.json")):
                        q.unlink(missing_ok=True)
                r = _child(["run", "--dir", str(folder), "--impl", impl])
                shas[impl] = r["sha256"]
                rows.append({"shape": name, "scale": s, "impl": impl, "units_mb": round(sum(got_u) / 2**20, 1),
                             "trades_mb": round(sum(got_t) / 2**20, 1), "peak_mb": r["peak_mb"],
                             "base_mb": r["peak_before_mb"], "elapsed_s": r["elapsed_s"],
                             "projected_mb": round(proj, 1) if impl == "stream" else None,
                             "phases": [ln.split("] ", 1)[-1] for ln in r["log"]]})
                print(json.dumps(rows[-1]), flush=True)
            if len(shas) == 2:
                print(json.dumps({"shape": name, "scale": s, "identical": shas["stream"] == shas["memory"]}), flush=True)
            shutil.rmtree(folder)
    return rows


def fit_line(xs: Sequence[float], ys: Sequence[float]) -> tuple[float, float]:
    a, b = np.polyfit(np.asarray(xs, float), np.asarray(ys, float), 1)
    return float(b), float(a)          # intercept, slope


#: the manifest fields two runs of one merge on the same inputs may differ in: when it was written, and the disk free
#: at the time (rc-3's reading beside its check)
VOLATILE_FIELDS = (("timestamp",), ("parameters", "disk_check", "free_bytes"))


def manifest_differences(ma: Mapping[str, Any], mb: Mapping[str, Any]) -> list[str]:
    """The fields (dotted paths) two manifests differ in, `VOLATILE_FIELDS` left out; [] when they agree."""
    out: list[str] = []

    def walk(x: Any, y: Any, path: tuple[str, ...]) -> None:
        if path in VOLATILE_FIELDS:
            return
        if isinstance(x, Mapping) and isinstance(y, Mapping):
            for k in sorted(set(x) | set(y)):
                if k not in x or k not in y:
                    out.append(".".join(path + (str(k),)))
                else:
                    walk(x[k], y[k], path + (str(k),))
        elif x != y:
            out.append(".".join(path))

    walk(ma, mb, ())
    return out


def prefix_identity(sources: Sequence[Path], units_rows: int, trades_rows: int, work: Path, baseline: str
                    ) -> dict[str, Any]:
    """Copy the first rows of each real part (units and trades, `sources` the units files) into `work/a`, `work/b` and
    `work/c` with manifests of their own (the source's parameters, the copy's sha256), run the in-memory merge, the
    streamed merge, and the in-memory merge with 7ed79fb's summariser, each on its own copy in its own process, and
    return the outputs' sha256 and the manifests' differences. The copies are deleted after."""
    a, b, c = work / "a", work / "b", work / "c"
    for d in (a, b, c):
        d.mkdir(parents=True, exist_ok=True)
    tags, starts = [], set()
    try:
        for i, up in enumerate(sources, 1):
            tp = up.with_name(up.name.replace("h4_units_", "h4_trades_"))
            tag = f"x{i}"
            for src, kind, n in ((up, "units", units_rows), (tp, "trades", trades_rows)):
                with open(src, "rb") as fh:
                    head = b"".join(fh.readline() for _ in range(n + 1))
                man = json.loads(Path(f"{src}.manifest.json").read_text(encoding="utf-8"))
                for d in (a, b, c):
                    dst = d / f"h4_{kind}_{baseline}_{tag}.csv"
                    dst.write_bytes(head)
                    m2 = dict(man, sha256=hashlib.sha256(head).hexdigest(), result_file=dst.name)
                    Path(f"{dst}.manifest.json").write_text(json.dumps(m2), encoding="utf-8")
                if kind == "units":
                    u = pd.read_csv(a / f"h4_units_{baseline}_{tag}.csv")
                    starts |= set(u.loc[(u["arm"] == "off") & (u["reading"] == "martingale_outcome"), "start"].astype(str))
            tags.append(tag)
        spec = {"baseline": baseline, "tags": tags, "dates": sorted(starts)}
        for d in (a, b, c):
            (d / "parts.json").write_text(json.dumps(spec), encoding="utf-8")
        ra = _child(["run", "--dir", str(a), "--impl", "memory"])
        rb = _child(["run", "--dir", str(b), "--impl", "stream"])
        rc = _child(["run", "--dir", str(c), "--impl", "memory_v0"])
        man_eq = {}
        for n in OUT_NAMES:
            ma = json.loads(Path(f"{a / n.format(b=baseline)}.manifest.json").read_text(encoding="utf-8"))
            mb = json.loads(Path(f"{b / n.format(b=baseline)}.manifest.json").read_text(encoding="utf-8"))
            man_eq[n.format(b=baseline)] = manifest_differences(ma, mb)
        return {"sources": [str(s) for s in sources], "units_rows": units_rows, "trades_rows": trades_rows,
                "memory": ra["sha256"], "stream": rb["sha256"], "identical": ra["sha256"] == rb["sha256"],
                "memory_summariser_7ed79fb": rc["sha256"], "identical_to_7ed79fb": rc["sha256"] == ra["sha256"],
                "manifest_differences": man_eq}
    finally:
        for d in (a, b, c):
            shutil.rmtree(d, ignore_errors=True)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("mode", choices=("synth", "run", "measure", "prefix-identity", "synth-audit", "run-audit",
                                     "measure-audit", "audit-prefix-identity"))
    ap.add_argument("--real-checks", action="store_true", help="run-audit: H4's own overlap count, oracle, price scan")
    ap.add_argument("--dir", type=Path)
    ap.add_argument("--baseline", default="p14")
    ap.add_argument("--impl", choices=("stream", "memory", "memory_v0", "whole"), default="stream")
    ap.add_argument("--shape", action="append", default=[], metavar="BASELINE=UNITS_BYTES:TRADES_BYTES",
                    help="measure-audit: a baseline's merged files' sizes (repeatable)")
    ap.add_argument("--units-bytes", default="")
    ap.add_argument("--trades-bytes", default="")
    ap.add_argument("--sizes-from", action="append", default=[], metavar="BASELINE=FOLDER:TAG,TAG,...",
                    help="measure: a baseline's real part sizes (repeatable; a tag may be FOLDER2/TAG)")
    ap.add_argument("--scales", default="0.0625,0.125,0.25")
    ap.add_argument("--impls", default="stream,memory")
    ap.add_argument("--memory-max-scale", type=float, default=0.125,
                    help="measure: the in-memory reference runs only at scales up to this (it holds every part)")
    ap.add_argument("--source", action="append", type=Path, default=[], help="prefix-identity: a real units part")
    ap.add_argument("--units-rows", type=int, default=3072)
    ap.add_argument("--trades-rows", type=int, default=4000)
    a = ap.parse_args(argv)

    if a.mode == "synth":
        spec = synth_parts(a.dir, a.baseline, [int(x) for x in a.units_bytes.split(",")],
                           [int(x) for x in a.trades_bytes.split(",")])
        print(json.dumps({"tags": spec["tags"], "starts": len(spec["dates"])}))
    elif a.mode == "run":
        print(json.dumps(run_merge(a.dir, a.impl)))
    elif a.mode == "synth-audit":
        spec = synth_audit_inputs(a.dir, a.baseline, int(a.units_bytes), int(a.trades_bytes))
        print(json.dumps({"starts": len(spec["dates"]), "units_bytes": spec["units_bytes"]}))
    elif a.mode == "run-audit":
        print(json.dumps(run_audit(a.dir, a.impl, real_checks=a.real_checks), default=str))
    elif a.mode == "audit-prefix-identity":
        work = Path(tempfile.mkdtemp(prefix="h4audit_prefix_"))
        try:
            print(json.dumps(audit_prefix_identity(a.source, a.units_rows, a.trades_rows, work, a.baseline), default=str))
        finally:
            shutil.rmtree(work, ignore_errors=True)
    elif a.mode == "measure-audit":
        from extended import RESULTS_DIR
        from extended import h4_audit as HA

        HA.check_run_lock(ROOT)              # heavy at the real sizes: only as the holder of run.lock (as `measure`)
        shapes = []
        for item in a.shape:
            name, rest = item.split("=", 1)
            ub, tb = rest.split(":", 1)
            shapes.append((name, int(ub), int(tb)))
        work = Path(tempfile.mkdtemp(prefix="h4audit_mem_"))
        if RESULTS_DIR.resolve() in work.resolve().parents:
            raise SystemExit("REFUSED: the measurement's folder is under results/")
        try:
            measure_audit(shapes, [float(x) for x in a.scales.split(",")], a.impls.split(","), a.memory_max_scale,
                          work)
        finally:
            shutil.rmtree(work, ignore_errors=True)
    elif a.mode == "measure":
        from extended import RESULTS_DIR
        from extended import h4_audit as HA

        # the red team's m-7: at the real sizes this writes and merges GB of synthetic parts -- heavy, so it runs only
        # as the holder of run.lock (scripts/run_clean.py --hours --mem-gb), the check H4-B and the early look make
        HA.check_run_lock(ROOT)

        sizes = []
        for item in a.sizes_from:
            name, rest = item.split("=", 1)
            folder, tags = rest.rsplit(":", 1)
            ub, tb = [], []
            for t in tags.split(","):
                f, tag = (Path(folder) / t).parent, Path(t).name
                u1, t1 = real_sizes(f, name, [tag])
                ub += u1
                tb += t1
            sizes.append((name, ub, tb))
        work = Path(tempfile.mkdtemp(prefix="h4merge_mem_"))
        if RESULTS_DIR.resolve() in work.resolve().parents:
            raise SystemExit("REFUSED: the measurement's folder is under results/")
        try:
            scales = [float(x) for x in a.scales.split(",")]
            rows = []
            for s in scales:
                impls = [i for i in a.impls.split(",") if i == "stream" or s <= a.memory_max_scale]
                rows += measure(sizes, [s], impls, work)
            from scripts import h4_rebaseline as H4R

            for name, ub, tb in sizes:
                pts = [(r["scale"], r["peak_mb"]) for r in rows if r["shape"] == name and r["impl"] == "stream"]
                c0, c1 = fit_line([p[0] for p in pts], [p[1] for p in pts])
                print(json.dumps({"shape": name, "fit_intercept_mb": round(c0, 1), "fit_slope_mb": round(c1, 1),
                                  "fit_at_scale_1_mb": round(c0 + c1, 1),
                                  "projection_at_real_sizes_mb": round(H4R.project_merge_peak_mb(ub, tb, len(H4R.ARM_SPECS)), 1),
                                  "real_units_mb": round(sum(ub) / 2**20, 1), "real_trades_mb": round(sum(tb) / 2**20, 1),
                                  "largest_units_part_mb": round(max(ub) / 2**20, 1),
                                  "largest_trades_part_mb": round(max(tb) / 2**20, 1)}), flush=True)
        finally:
            shutil.rmtree(work, ignore_errors=True)
    else:
        work = Path(tempfile.mkdtemp(prefix="h4merge_prefix_"))
        try:
            print(json.dumps(prefix_identity(a.source, a.units_rows, a.trades_rows, work, a.baseline)))
        finally:
            shutil.rmtree(work, ignore_errors=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
