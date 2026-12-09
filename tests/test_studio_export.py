"""Q-257: the H4-B baselines' sample journeys exported as Campaign Studio trade logs (`extended/studio_export.py`,
`scripts/studio_export.py`). Synthetic only: toy H4-B trades rows, toy bar opens, toy readings, toy engine arguments;
every file is written under pytest's temporary folder. Nothing here reads the bars or the atlas.

What is held:

* **the rows reconcile**: every law H4-B books (the race's target and stop, a cushion-bound loss on the floor, the
  walk's time exit at the flatten and before it, the move's breakeven and stop, a fill failure) becomes one Studio row
  whose entry is the fill bar's open, whose stop and target are the entry less / plus the trade's distances by side,
  whose exit is at the level the coin chose, whose net is the H4-B row's `out`, and whose trading day is the row's;
  `reconcile` re-derives every one of them from the H4-B row, the sources and the opens, not from the builder;
* **a mismatch refuses** (positive controls): a planted defect in the net, the exit code, a missing or an extra trade,
  the entry price, the side, the contracts, the day, the fill bar -- each refused;
* **the column set and order** are Stage 2's canonical trade-log schema, the validator the Studio imports
  (`propedge.outcomes.tradelog`, held to the vendored copy in a child process), and the Studio's own import
  (`studio.logs.import_log`, Campaign Studio at `C:/Users/resni/OneDrive/Desktop/Stage 2C - Campaign Studio`, commit
  96f9c77, in a child process with its store in a temporary folder; skipped where that tree is absent) takes the
  toy export with its day set; a swapped column order refuses;
* **the draw is fixed by its seed**: the same keys in any order give the same three journeys; another seed another;
* **nothing is written under `results/`, inside a git tree, or on OneDrive**, nor over an existing file;
* the day set is the pinned search calendar, 2020-01-02 to 2023-12-29; the names say zero-edge, the baseline, the start
  and the seed; the summary's figures are computed from the readings rows; the settings note says the payout denial as
  the engine's arguments hold it.
"""
from __future__ import annotations

import dataclasses
import hashlib
import json
import os
import subprocess
import sys
import textwrap
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from extended import search_calendar as SCAL
from extended import studio_export as SE

pytestmark = pytest.mark.records  # Q-240: reads a records file (scripts/records_scan.py)


ROOT = Path(__file__).resolve().parent.parent
VENDOR = ROOT / "vendor" / "stage2"
STUDIO = Path(os.environ.get("S2X_STUDIO_ROOT", r"C:\Users\resni\OneDrive\Desktop\Stage 2C - Campaign Studio"))

TICK = 0.25
MICRO = 0.5          # MNQ's tick value, the sizing's unit (a toy here; the run reads Stage 2's instrument specs)


# --------------------------------------------------------------------------------------------------- toy journey


def toy_dates() -> list[str]:
    """A slice of the real search calendar (the run checks every date against it): a Monday, a DST change."""
    cal = SCAL.load_search_calendar().dates
    i = cal.index("2021-03-12")
    return list(cal[i - 3: i + 8])


def toy_open(day: str, bar: int) -> float:
    """A fake open: on the tick grid, different on every day and bar."""
    k = sum(ord(c) for c in day)
    return 12000.0 + TICK * ((k * 7 + bar * 3) % 4000)


def src(date: str, side: int, decision: int, entry: int, stop: int = 60, limit: int = 1328) -> SE.TradeSource:
    return SE.TradeSource(date=date, side=side, decision=decision, entry=entry, stop_ticks=stop, limit=limit)


def trow(dates, start, seed, i, j, s: SE.TradeSource, *, law, code, G=60.0, L=None, d=5.0, room=2000.0,
         gross=None, exit_bar=None, acct=("combine", 0)) -> dict:
    """One H4-B trades row, its `out` computed as the engine books it (`three_way_baseline._law`)."""
    fee, e_t, xt_t, xs_t, xf_t = 3.7, 1.0, 0.0, 1.0, 2.0
    e, xt, xs, xf = e_t * d + fee, xt_t * d, xs_t * d, xf_t * d
    L = float(s.stop_ticks) if L is None and law != "fill_fail" else L
    if law == "fill_fail":
        out = -room
    elif code == 1:
        out = -e + G * d - xt
    elif code == -1:
        out = -e - L * d - xs
    elif code == 3:
        out = -e - xs
    else:
        out = -e + float(gross) * d - xf
    return {
        "baseline": "p16", "arm": "off", "reading": "martingale_outcome", "start": start,
        "start_date": dates[start], "seed_index": seed, "day_idx": i, "trade_date": dates[i], "trade_idx": j,
        "acct_kind": acct[0], "acct_index": acct[1], "decision": s.decision, "sub": 0, "underlying": "NQ",
        "fill_bar": s.entry, "exit_bar_at_R": float(exit_bar if exit_bar is not None else s.entry + 30),
        "exit_bar_latest": float(s.entry + 40), "time_limit": s.limit, "be_open": "", "sigma": 4.0,
        "stop_ticks": s.stop_ticks, "R": 1.0, "kind_hist": "t", "G": float(G),
        "L_ticks": np.nan if L is None else float(L), "room": room, "d": d, "fee": fee, "e_cost": e, "xt_cost": xt,
        "xs_cost": xs, "xf_cost": xf, "law": law, "exit_code": np.nan if law == "fill_fail" else float(code),
        "p": "", "s1": "", "n1": "", "s2": "", "n2": "", "move_x": "", "move_moved": "", "move_G2": "",
        "move_down2": "", "race_need": 0, "out": out, "need": "", "need_logged": 1,
    }


def toy_journey():
    """(dates, sources, rows): one journey (start 1, seed index 7) with every law and exit H4-B books."""
    dates = toy_dates()
    S = {
        (1, 0): src(dates[1], +1, 600, 601),                  # race target
        (1, 1): src(dates[1], -1, 700, 701),                  # race loss on the floor (L < stop)
        (2, 0): src(dates[2], +1, 900, 905),                  # walk time exit at the flatten bar
        (3, 0): src(dates[3], -1, 600, 601),                  # move breakeven
        (4, 0): src(dates[4], +1, 900, 901, limit=930),       # walk time exit before the flatten (a news window)
        (5, 0): src(dates[5], -1, 600, 601),                  # fill failure
        (6, 0): src(dates[6], +1, 120, 121),                  # an evening entry (19:01 CT the evening before)
        (6, 1): src(dates[6], -1, 650, 651),                  # move stop
    }
    R = [
        trow(dates, 1, 7, 1, 0, S[(1, 0)], law="race", code=1, G=60.0),
        trow(dates, 1, 7, 1, 1, S[(1, 1)], law="race", code=-1, L=37.5, room=600.0, acct=("combine", 1)),
        trow(dates, 1, 7, 2, 0, S[(2, 0)], law="walk", code=0, gross=12.5, exit_bar=1200),
        trow(dates, 1, 7, 3, 0, S[(3, 0)], law="move", code=3),
        trow(dates, 1, 7, 4, 0, S[(4, 0)], law="walk", code=0, gross=-7.25, exit_bar=1000, acct=("funded", 0)),
        trow(dates, 1, 7, 5, 0, S[(5, 0)], law="fill_fail", code=None, room=4.0),
        trow(dates, 1, 7, 6, 0, S[(6, 0)], law="race", code=1, G=91.5, d=2.5),
        trow(dates, 1, 7, 6, 1, S[(6, 1)], law="move", code=-1),
    ]
    return dates, S, pd.DataFrame(R)


def build(rows, S):
    return SE.build_log(rows, S, toy_open, tick_size=TICK, micro_tick_value=MICRO)


def check(log, rows, S, open_at=toy_open):
    return SE.reconcile(log, rows, S, open_at, tick_size=TICK, micro_tick_value=MICRO)


# --------------------------------------------------------------------------------------------- the rows reconcile


def test_every_law_reconciles_and_reads_as_booked():
    dates, S, rows = toy_journey()
    log = build(rows, S)
    assert list(log.columns) == list(SE.COLUMNS)
    assert check(log, rows, S) == len(rows)
    by = {(int(r.h4_day_idx), int(r.h4_trade_idx)): r for r in log.itertuples(index=False)}
    want = {(1, 0): ("target", "target"), (1, 1): ("floor", "other"), (2, 0): ("flatten", "flatten"),
            (3, 0): ("breakeven", "other"), (4, 0): ("time", "flatten"), (5, 0): ("fill_fail", "other"),
            (6, 0): ("target", "target"), (6, 1): ("stop", "stop")}
    for k, (h4_exit, reason) in want.items():
        r, s = by[k], S[k]
        assert (r.h4_exit, r.exit_reason) == (h4_exit, reason), k
        entry = toy_open(s.date, s.entry)
        assert r.entry_price == entry
        assert r.side == ("long" if s.side > 0 else "short")
        assert r.stop == pytest.approx(entry - s.side * s.stop_ticks * TICK, abs=1e-12)
        assert r.symbol == "MNQ"
    for r, h in zip(log.sort_values(["h4_day_idx", "h4_trade_idx"]).itertuples(index=False),
                    rows.sort_values(["day_idx", "trade_idx"]).itertuples(index=False)):
        assert r.pnl_net == h.out                                  # exactly the H4-B row's net dollars
        assert r.contracts * MICRO == pytest.approx(h.d)
        assert r.dollars_risked == pytest.approx(h.stop_ticks * h.d)
        assert r.h4_trade_date == h.trade_date
    # the target's level is the race's G, the floor-bound loss exits at L, the breakeven at the entry
    t = by[(6, 0)]
    assert t.target == pytest.approx(t.entry_price + 91.5 * TICK) and t.exit_price == pytest.approx(t.target)
    f = by[(1, 1)]
    assert f.exit_price == pytest.approx(f.entry_price + 37.5 * TICK)     # a short: the loss is above the entry
    assert by[(3, 0)].exit_price == by[(3, 0)].entry_price
    assert by[(5, 0)].exit_price == by[(5, 0)].entry_price and by[(5, 0)].pnl_gross == 0.0


def test_times_sit_on_the_trading_day_and_the_engine_clock():
    dates, S, rows = toy_journey()
    log = build(rows, S)
    t_in = pd.to_datetime(log["timestamp_in"], utc=True).dt.tz_convert("America/Chicago")
    t_out = pd.to_datetime(log["timestamp_out"], utc=True).dt.tz_convert("America/Chicago")
    assert (t_out >= t_in).all()
    assert t_in.is_monotonic_increasing
    ev = log[(log["h4_day_idx"] == 6) & (log["h4_trade_idx"] == 0)].index[0]
    # the bar ending 121 minutes after 17:00 opens at 19:00 CT the evening before its session
    assert t_in[ev].strftime("%Y-%m-%d %H:%M") == (pd.Timestamp(dates[6]) - pd.Timedelta(days=1)).strftime("%Y-%m-%d") + " 19:00"
    assert SE.trading_days(log["timestamp_in"]) == list(log["h4_trade_date"])
    fl = log[log["h4_exit"] == "flatten"].index[0]
    assert t_out[fl].strftime("%H:%M") == "15:08"                  # the flatten bar (1328) ends 15:08 CT
    flat = pd.to_datetime(log["h4_trade_date"] + " 15:10").dt.tz_localize("America/Chicago")
    assert (t_out <= flat).all()                                   # no exit after its session's 15:10 CT flatten


def test_a_fractional_contract_count_refuses():
    dates, S, rows = toy_journey()
    rows.loc[0, "d"] = 5.2
    with pytest.raises(SE.ExportRefused, match="whole"):
        build(rows, S)


@pytest.mark.parametrize("defect", ["net", "exit_code", "missing", "extra", "entry", "side", "contracts", "day",
                                    "exit_price", "target"])
def test_a_mismatch_refuses(defect):
    dates, S, rows = toy_journey()
    log = build(rows, S)
    assert check(log, rows, S) == len(rows)                         # clean first: the defect is what refuses
    open_at = toy_open
    if defect == "net":
        rows.loc[2, "out"] = rows.loc[2, "out"] + 0.01
    elif defect == "exit_code":
        rows.loc[0, "exit_code"] = -1.0
    elif defect == "missing":
        log = log.iloc[1:].reset_index(drop=True)
    elif defect == "extra":
        log = pd.concat([log, log.iloc[[0]]], ignore_index=True)
    elif defect == "entry":
        open_at = lambda d, b: toy_open(d, b) + TICK                 # noqa: E731
    elif defect == "side":
        k = log.index[0]
        log.loc[k, "side"] = "short" if log.loc[k, "side"] == "long" else "long"
    elif defect == "contracts":
        log.loc[0, "contracts"] = int(log.loc[0, "contracts"]) + 1
    elif defect == "day":
        rows.loc[3, "trade_date"] = dates[4]
    elif defect == "exit_price":
        log.loc[2, "exit_price"] = log.loc[2, "exit_price"] + TICK
    elif defect == "target":
        log.loc[0, "target"] = log.loc[0, "target"] + TICK
    with pytest.raises(SE.ExportRefused):
        check(log, rows, S, open_at)


@pytest.mark.parametrize("field", ["entry", "stop_ticks", "limit", "decision", "date"])
def test_the_rebuilt_schedule_must_be_h4b_s(field):
    """The bundle rebuilt at export time must give each trade the facts H4-B logged: else the build refuses."""
    dates, S, rows = toy_journey()
    k = (2, 0)
    bad = {"entry": S[k].entry + 1, "stop_ticks": S[k].stop_ticks + 4, "limit": S[k].limit - 1,
           "decision": S[k].decision + 5, "date": dates[3]}[field]
    S[k] = dataclasses.replace(S[k], **{field: bad})
    with pytest.raises(SE.ExportRefused):
        build(rows, S)


def test_unknown_laws_and_arms_refuse():
    dates, S, rows = toy_journey()
    for col, val in (("law", "as_walked"), ("law", "missed"), ("arm", "worse_1"), ("underlying", "ES")):
        bad = rows.copy()
        bad.loc[0, col] = val
        with pytest.raises(SE.ExportRefused):
            build(bad, S)


def test_csv_round_trip_is_exact():
    dates, S, rows = toy_journey()
    text = SE.to_csv_text(build(rows, S))
    back = SE.read_log_text(text)
    assert check(back, rows, S) == len(rows)
    assert (back["pnl_net"].to_numpy() == build(rows, S)["pnl_net"].to_numpy()).all()


# ------------------------------------------------------------------------- the Studio's columns, its validator, its import


def test_column_order_check_refuses_a_swap():
    SE.check_columns(list(SE.COLUMNS))
    cols = list(SE.COLUMNS)
    cols[2], cols[3] = cols[3], cols[2]
    with pytest.raises(SE.ExportRefused):
        SE.check_columns(cols)
    with pytest.raises(SE.ExportRefused):
        SE.check_columns(list(SE.COLUMNS)[:-1] + ["r_net_2"])           # a name the Studio reads as an outcome


def _child(code: str, env: dict | None = None, cwd: Path | None = None) -> subprocess.CompletedProcess:
    e = dict(os.environ, PYTHONDONTWRITEBYTECODE="1", OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1",
             MKL_NUM_THREADS="1", **(env or {}))
    return subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, timeout=600, env=e,
                          cwd=str(cwd or ROOT))


def _write_toy_export(tmp_path: Path) -> tuple[Path, Path]:
    dates, S, rows = toy_journey()
    log = build(rows, S)
    lp = tmp_path / "zero-edge_p16_start-x_seed-7.csv"
    lp.write_text(SE.to_csv_text(log), encoding="utf-8", newline="")
    dp = tmp_path / "days.csv"
    dp.write_text(SE.day_set_text(dates[1:8]), encoding="utf-8", newline="")
    return lp, dp


def test_the_vendored_validator_takes_the_export(tmp_path):
    """Stage 2's validator (the one the Studio imports), strict, and its session blocks on the journey's day set."""
    lp, dp = _write_toy_export(tmp_path)
    code = textwrap.dedent(f"""
        import sys, json
        sys.path.insert(0, {str(ROOT)!r})
        from extended import use_vendored_stage2
        use_vendored_stage2()
        import pandas as pd
        from propedge.outcomes.tradelog import SCHEMA, validate_tradelog, trading_day
        from propedge.outcomes.distribution import day_blocks
        from extended import studio_export as SE
        df = SE.read_log_text(open({str(lp)!r}, encoding="utf-8").read())
        rep = validate_tradelog(df, strict=True)
        days = pd.read_csv({str(dp)!r})["date"].tolist()
        blocks = day_blocks(df, sessions=days)
        print(json.dumps({{"schema": list(SCHEMA), "n": rep.n_trades, "warnings": rep.warnings,
                          "blocks": len(blocks), "traded": sum(1 for b in blocks if len(b.pnl)),
                          "td": [str(x) for x in trading_day(df["timestamp_in"])], "h4": df["h4_trade_date"].tolist()}}))
    """)
    r = _child(code)
    assert r.returncode == 0, r.stderr[-3000:]
    out = json.loads(r.stdout.strip().splitlines()[-1])
    assert out["schema"] == list(SE.CANONICAL)
    assert list(SE.COLUMNS[: len(SE.CANONICAL)]) == out["schema"]
    assert out["n"] == 8 and out["warnings"] == []
    assert out["blocks"] == 7 and out["traded"] == 6
    assert out["td"] == out["h4"]                                   # Stage 2's trading day is the H4-B row's


@pytest.mark.skipif(not (STUDIO / "studio" / "logs.py").is_file(), reason="Campaign Studio's tree is not on this machine")
def test_the_studio_imports_the_export(tmp_path):
    """The Studio's own import (`studio.logs.import_log`: its column checks, Stage 2's validator, the dollar risk from
    the verified instrument specs, the duplicate and excursion checks, the session blocks on the day set), its store in
    a temporary folder; nothing is written into the Studio's tree (no bytecode either)."""
    lp, dp = _write_toy_export(tmp_path)
    store = tmp_path / "store"
    code = textwrap.dedent(f"""
        import sys, json
        sys.path.insert(0, {str(STUDIO)!r})
        from studio import logs as L
        meta = L.import_log({str(lp)!r}, name="zero-edge_p16_toy", sessions={str(dp)!r})
        import pandas as pd
        kept = pd.read_csv(L.store_dir() / "logs" / meta.file)
        print(json.dumps({{"n": meta.n_trades, "sessions": meta.n_sessions, "empty": meta.n_empty_days,
                          "symbols": meta.symbols, "cols": list(kept.columns), "warnings": meta.warnings}}))
    """)
    before = sorted(p for p in STUDIO.rglob("*") if "store" not in p.parts and ".git" not in p.parts)
    r = _child(code, env={"STUDIO_STORE": str(store)}, cwd=tmp_path)
    assert r.returncode == 0, r.stderr[-3000:]
    out = json.loads(r.stdout.strip().splitlines()[-1])
    assert out["n"] == 8 and out["sessions"] == 7 and out["empty"] == 1 and out["symbols"] == ["MNQ"]
    assert out["cols"][: len(SE.CANONICAL)] == list(SE.CANONICAL)
    assert not [w for w in out["warnings"] if "duplicate" in w.lower()]
    after = sorted(p for p in STUDIO.rglob("*") if "store" not in p.parts and ".git" not in p.parts)
    assert before == after


# ------------------------------------------------------------------------------------------------ the draw


def test_the_draw_is_fixed_by_its_seed():
    keys = [(s, c) for s in range(40) for c in range(128) if (s * 131 + c * 17) % 97 == 0]
    a = SE.draw_journeys(keys, baseline="p14")
    assert a == SE.draw_journeys(list(reversed(keys)), baseline="p14")            # any order of the keys
    assert a == SE.draw_journeys(keys + keys[:5], baseline="p14")                 # repeats change nothing
    assert len(a) == SE.N_JOURNEYS == len(set(a)) and set(a) <= set(keys)
    assert a == sorted(a)
    assert SE.draw_journeys(keys, baseline="p14", seed=SE.DRAW_SEED) == a
    assert SE.draw_journeys(keys, baseline="p14", seed=SE.DRAW_SEED ^ 1) != a      # another seed, another draw
    assert SE.draw_journeys(keys, baseline="p15") != a                            # each baseline its own draw
    with pytest.raises(SE.ExportRefused):
        SE.draw_journeys(keys[:2], baseline="p14")


def test_the_draw_is_the_declared_rank():
    """The rule as written in the module: the keys ranked by sha256 of 'seed|baseline|start|seed index', the
    smallest three -- recomputed here from the rule's words, not from the module's code."""
    keys = [(s, c) for s in range(12) for c in range(6)]
    rank = sorted(keys, key=lambda k: hashlib.sha256(f"{SE.DRAW_SEED}|p16|{k[0]}|{k[1]}".encode()).hexdigest())
    assert SE.draw_journeys(keys, baseline="p16") == sorted(rank[:3])


# ---------------------------------------------------------------------------------- streaming the H4-B result files


def _result_file(path: Path, df: pd.DataFrame, params: dict) -> Path:
    path.write_text(df.to_csv(index=False, lineterminator="\n"), encoding="utf-8", newline="")
    sha = hashlib.sha256(path.read_bytes()).hexdigest()
    man = {"result_file": path.name, "sha256": sha, "rows": len(df), "columns": list(df.columns),
           "git_commit": "0" * 40, "parameters": params, "description": "toy"}
    Path(str(path) + ".manifest.json").write_text(json.dumps(man), encoding="utf-8")
    return path


def _toy_trades_files(tmp_path: Path) -> list[Path]:
    dates, S, rows = toy_journey()
    other = rows.copy()
    other["seed_index"] = 9
    third = rows.copy()
    third["seed_index"] = 13
    beside = rows.copy()
    beside["arm"] = "off_as_walked"
    beside["seed_index"] = 11
    p1 = _result_file(tmp_path / "h4_trades_p16_p1.csv", pd.concat([rows, beside], ignore_index=True),
                      {"baseline": "p16", "schedules_sha256": "a" * 64, "part": "H4-B_p1"})
    p2 = _result_file(tmp_path / "h4_trades_p16_p2.csv", pd.concat([other, third], ignore_index=True),
                      {"baseline": "p16", "schedules_sha256": "a" * 64, "part": "H4-B_p2"})
    return [p1, p2]


def test_result_files_are_read_only_with_their_manifests(tmp_path):
    p1, p2 = _toy_trades_files(tmp_path)
    assert SE.verify_result_file(p1)["parameters"]["baseline"] == "p16"
    with open(p2, "a", encoding="utf-8") as fh:
        fh.write("tampered\n")
    with pytest.raises(SE.ExportRefused, match="sha256"):
        SE.verify_result_file(p2)
    Path(str(p1) + ".manifest.json").unlink()
    with pytest.raises(SE.ExportRefused, match="manifest"):
        SE.verify_result_file(p1)


def test_keys_and_rows_stream_across_files_and_chunks(tmp_path):
    files = _toy_trades_files(tmp_path)
    keys, start_dates = SE.scan_keys(files, baseline="p16", chunksize=3)
    assert keys == [(1, 7), (1, 9), (1, 13)]                         # the deciding arm only
    rows = SE.gather_rows(files, keys, baseline="p16", chunksize=3)
    _, S, want = toy_journey()
    assert set(rows) == {(1, 7), (1, 9), (1, 13)} and len(rows[(1, 7)]) == len(want)
    assert (rows[(1, 7)]["out"].to_numpy() == want["out"].to_numpy()).all()    # read exactly, to the last bit
    assert check(build(rows[(1, 7)], S), rows[(1, 7)], S) == len(want)
    with pytest.raises(SE.ExportRefused):
        SE.scan_keys(files, baseline="p14", chunksize=3)


def on_calendar(rows: pd.DataFrame) -> pd.DataFrame:
    """The toy rows' indices moved onto the whole search calendar (the toy dates are a slice of it)."""
    cal = list(SCAL.load_search_calendar().dates)
    off = cal.index(toy_dates()[0])
    return rows.assign(start=rows["start"] + off, day_idx=rows["day_idx"] + off)


def test_the_light_checks_refuse_rows_outside_the_window():
    dates, S, rows = toy_journey()
    rows = on_calendar(rows)
    cal = list(SCAL.load_search_calendar().dates)
    SE.check_rows_light(rows, cal, horizon=252)
    bad = rows.copy()
    bad.loc[0, "trade_date"] = "2024-01-02"
    with pytest.raises(SE.ExportRefused):
        SE.check_rows_light(bad, cal, horizon=252)
    with pytest.raises(SE.ExportRefused):
        SE.check_rows_light(rows.assign(d=5.2), cal, horizon=252, micro_tick_value=MICRO)
    with pytest.raises(SE.ExportRefused):
        SE.check_rows_light(rows, cal, horizon=3)                   # a trade past the journey's last session
    bad = rows.copy()
    bad.loc[1, "day_idx"] = bad.loc[1, "start"] - 1                 # before the journey's start
    bad.loc[1, "trade_date"] = cal[int(bad.loc[1, "day_idx"])]
    with pytest.raises(SE.ExportRefused):
        SE.check_rows_light(bad, cal, horizon=252)


# --------------------------------------------------------------------------------- the output folder and the files


def test_the_output_folder_is_guarded(tmp_path):
    ok = tmp_path / "export" / "p16"
    assert SE.guard_out_dir(ok) == ok.resolve()
    repo = tmp_path / "repo"
    repo.mkdir()
    subprocess.run(["git", "init", "-q", str(repo)], check=True, capture_output=True)
    for bad in (repo / "out", tmp_path / "results" / "p16", tmp_path / "OneDrive" / "x", ROOT / "tmp_export"):
        with pytest.raises(SE.ExportRefused):
            SE.guard_out_dir(bad)
    full = tmp_path / "full"
    full.mkdir()
    (full / "a.csv").write_text("x")
    with pytest.raises(SE.ExportRefused, match="not empty"):
        SE.guard_out_dir(full)


def test_files_are_written_only_in_the_folder_and_never_over_a_file(tmp_path):
    before = set(tmp_path.rglob("*"))
    out = tmp_path / "export" / "p16"
    SE.write_export(out, {"a.csv": "date\n2021-03-01\n", "b.txt": "note\n"})
    assert set(tmp_path.rglob("*")) - before == {tmp_path / "export", out, out / "a.csv", out / "b.txt"}
    with pytest.raises(SE.ExportRefused):
        SE.write_export(out, {"c.txt": "x"})                         # the folder is not empty any more
    with pytest.raises(SE.ExportRefused):
        SE.write_export(tmp_path / "e2", {"../escape.txt": "x"})     # a name is a file name, never a path


def test_the_day_set_is_the_pinned_search_calendar():
    cal = SCAL.load_search_calendar()
    text = SE.day_set_text(cal.dates)
    lines = text.splitlines()
    assert lines[0] == "date" and lines[1] == "2020-01-02" and lines[-1] == "2023-12-29"
    assert len(lines) - 1 == len(cal.dates) and all(d < "2024-01-02" for d in lines[1:])
    assert SE.journey_days(cal.dates, 3, 252) == list(cal.dates[3:255])
    assert SE.journey_days(cal.dates, len(cal.dates) - 5, 252) == list(cal.dates[-5:])


def test_names_say_zero_edge_baseline_start_and_seed():
    n = SE.log_name("naive_coin", "2021-03-04", 117)
    assert n.startswith("zero-edge_") and "naive_coin" in n and "2021-03-04" in n and "seed-117" in n
    import re
    assert re.fullmatch(r"[A-Za-z0-9_.-]+", n) and len(n + "_days") <= 80      # the Studio's own name rule


def test_the_summary_is_computed_from_the_readings():
    rows = [
        {"baseline": "p16", "arm": "off", "reading": "martingale_outcome", "measure": "first_pass_days", "horizon": 126,
         "n_starts": 40, "n_seeds": 128, "r1_p10": 9.0, "r1_p50": 33.5, "r1_p90": 127.0, "sq_p90_exact": False},
        {"baseline": "p16", "arm": "off", "reading": "martingale_outcome", "measure": "passed_by_21", "horizon": 21,
         "n_starts": 40, "n_seeds": 128, "r1_share": 0.4375},
        {"baseline": "p16", "arm": "worse_1", "reading": "martingale_outcome", "measure": "passed_by_21",
         "horizon": 21, "n_starts": 40, "n_seeds": 128, "r1_share": 0.25},
    ]
    df = pd.DataFrame(rows)
    part = SE.readings_summary("p16", [("h4_readings_p16_p4.csv", df, {"parameters": {"part": "H4-B_p4",
                                                                                      "start_lo": 450, "start_hi": 600}})])
    assert "33.50" in part and "43.75 %" in part and "at least" in part
    assert "25.00 %" not in part                                    # the deciding arm's rows, not a stress arm's
    assert "PART" in part and "450" in part
    merged = SE.readings_summary("p16", [("h4_readings_p16.csv", df, {"parameters": {"part": "H4-B-merge",
                                                                                    "merged_parts": ["p1", "p2"]}})])
    assert "PART" not in merged and "merged" in merged


@dataclasses.dataclass(frozen=True)
class _Rules:
    name: str = "toy 50K"
    subscription: float = 49.0


@dataclasses.dataclass(frozen=True)
class _Conduct:
    rtp: bool = True
    enforcement_p: float = 0.0


def test_the_settings_note_says_the_engine_arguments():
    args = {"draws": {"mode": "rotation", "sizing": "toy", "settlement": np.zeros(5)},
            "path": {"edge": 0.0, "rules": _Rules(), "initial_bankroll": 1500.0, "max_concurrent_accounts": 5,
                     "max_concurrent_combines": 1, "subscription": 49.0, "payout_lag_days": 3,
                     "conduct": _Conduct()}, "seed": 1}
    note = SE.settings_note("p16", args, [{"name": "zero-edge_p16_start-2021-03-04_seed-7", "trades": 8,
                                           "accounts": 2, "sessions": 252}])
    assert "zero-edge" in note and "rotation" in note and "toy 50K" in note
    assert "payout denial: 0 %" in note
    assert "1,500.00" in note and "max_concurrent_accounts" in note
    class PlainRules:                                               # an engine object that is not a dataclass
        def __init__(self):
            self.account = "toy plain 50K"
            self._private = "hidden"
    plain = SE.settings_note("p16", dict(args, path=dict(args["path"], rules=PlainRules())), [])
    assert "toy plain 50K" in plain and "hidden" not in plain
    deny = dict(args, path=dict(args["path"], conduct=_Conduct(enforcement_p=0.2)))
    assert "payout denial: 0 %" not in SE.settings_note("p16", deny, [])
    assert "WARNING" in SE.settings_note("p16", deny, [])


# ------------------------------------------------------------------------------------------------ the CLI pre-flight


def test_the_preflight_reads_no_bars_and_writes_nothing(tmp_path, monkeypatch):
    from scripts import studio_export as SX

    files = _toy_trades_files(tmp_path)
    # the toy journey's dates are the real calendar's from index start; the pre-flight checks them against it
    cal = list(SCAL.load_search_calendar().dates)
    for f in files:
        df = on_calendar(pd.read_csv(f))
        _result_file(f, df, json.loads(Path(str(f) + ".manifest.json").read_text())["parameters"])
    out = tmp_path / "studio-export" / "p16"
    rc = SX.main(["--baseline", "p16", "--trades", *map(str, files), "--out", str(out), "--preflight"])
    assert rc == 0
    assert not out.exists()
    with pytest.raises(SE.ExportRefused):
        SX.main(["--baseline", "p15", "--trades", *map(str, files), "--out", str(out), "--preflight"])
