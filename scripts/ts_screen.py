"""Q-294, Q-296, Q-294b: F-15's trigger screen from the command line -- section 15's measurement (light), the
calibration (the lead's clean run), run 1 and run 2 (clean runs through the reader's `ts_choose` and `ts_rank`,
`ts_reader.production()`), and the lead's freeze check of the calibration.

    python scripts/ts_screen.py measure [--workers 2] [--out <file.json>]
        # light: synthetic bars only (stream 1). Times a setting-session at its two brackets, run 1 on the synthetic
        # series at 1 and at `--workers` processes, and one calibration replicate of each world, each null-mean
        # replicate and each pilot replicate; prints the projections (run 1 at ~500 choice-year sessions, the
        # calibration at R = R_0 = 2,000 and R_P = 200 with 20 pilot steps at most) at 1, 2 and `--workers`
        # processes, and each process's peak working set. Writes no result file (`--out` is a scratch file).
    python scripts/ts_screen.py calibrate --workers N [--R 2000 --R0 2000 --RP 200]
        # section 17's calibration record `results/ts15_screen_calibration.csv` (F-15 section 17a item 8; F-14's
        # `results/ts_screen_calibration.csv` stays on record, never overwritten) -- a clean run under run.lock
        # (`extended.results.write_result` refuses otherwise); the fee is Stage 2's at the calibration's stop, read in
        # this process. Run 1 refuses until this record verifies and passed (`ts_runner.check_calibration`).
    python scripts/ts_screen.py run1 --workers N [--staged]     # a clean run: the choice years under ts_choose
        # (run_clean.py --supply results/s1_range.csv and the calibration record: F-13's space for k*(1), stage 0)
    python scripts/ts_screen.py freeze-check                    # the lead's check before the freeze row (m-1)
    python scripts/ts_screen.py run2 --workers N                # a clean run after the freeze row: ts_rank, once

`--staged` is section 15's declared fallback (off by default), used only if the measured projection puts run 1 above
48 hours; the record names the mode. `--workers` spreads independent units over processes (`extended.ts_pool`):
settings for run 1, replicates for the calibration; the bytes written are the same at any count (the tests). Set the
count by E-320 (4): min(cores - 2, (free GB - 2) / the measured peak a process).
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time
from datetime import date
from pathlib import Path

for _k in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_k, "1")

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))


from extended import procmem as PM  # noqa: E402
from extended import ts_screen as TSS  # noqa: E402

TASK = "Q-294b"
I_MEASURE_BARS = 3000                 # stream 1 (the build's), the measurement's synthetic bars
I_MEASURE_CAL = 3100                  # stream 1, the measurement's calibration units (3100 ... 3199)
CHOICE_SESSIONS = 500                 # section 15's "about 500 choice-year sessions"
MEASURE_FEE = 1.2                     # a stand-in fee for timing only (the calibration reads Stage 2's)


def _log(msg: str) -> None:
    print(f"[{time.strftime('%H:%M:%S')}] {msg}", flush=True)


def measure(workers: int, out: str | None, start: str, end: str) -> dict:
    import pandas as pd

    from extended import synthetic_bars as sb
    from extended import ts_calibration as CAL
    from extended import ts_pool as TP
    from extended import ts_reader as TR
    from extended import ts_runner as RN
    from extended import ts_sources as SRC
    from extended import ts_synthetic as SY

    rep: dict = {"workers": workers, "start": start, "end": end}
    t = time.perf_counter()
    bars = sb.generate(sb.Spec(date.fromisoformat(start), date.fromisoformat(end),
                               seed=TSS.key(TSS.STREAM_TESTS, I_MEASURE_BARS)))
    rep["bars_s"] = time.perf_counter() - t

    def door():
        return TR.LedgerDoor(lambda a, b: bars[(bars["day"].astype(str) >= a) & (bars["day"].astype(str) <= b)]
                             .reset_index(drop=True))

    prov = SY.providers()
    # (1) the setting-session: every setting's unit (its two brackets; a ticket setting's cutoff search) timed alone
    t = time.perf_counter()
    data = SRC.ScreenData.from_bars(bars, prov.calendars)
    env = RN.Env(data, prov.trail_table(bars), prov, prov.caps())
    static = RN.stage_a_static(env)
    rep["setup_s"] = time.perf_counter() - t
    D = len(RN._choice_days(env))
    rep["sessions"] = D
    state = RN._unit_state(env, static, None)
    per: list[dict] = []
    for u in RN.setting_units(TSS.variants()):
        t = time.perf_counter()
        RN._setting_unit(state, u)
        s = time.perf_counter() - t
        per.append({"setting": u[0].setting_id, "ticket": RN.needs_cutoff(u[0]), "s_per_session": s / D})
    ps = pd.DataFrame(per)
    rep["setting_session_s"] = {"mean": float(ps["s_per_session"].mean()),
                                "max": float(ps["s_per_session"].max()),
                                "mean_not_ticket": float(ps.loc[~ps["ticket"], "s_per_session"].mean()),
                                "mean_ticket": float(ps.loc[ps["ticket"], "s_per_session"].mean()),
                                "sum_all_settings": float(ps["s_per_session"].sum())}
    _log(f"setting-session at two brackets: {json.dumps(rep['setting_session_s'])}")
    # (2) run 1 end to end on the synthetic series at one worker and at `workers`
    walls, peaks = {}, {}
    import tempfile
    with tempfile.TemporaryDirectory() as tmp:
        for w in sorted({1, 2, int(workers)}):
            pk: dict = {}
            t = time.perf_counter()
            RN.run1(door(), prov, _scratch_writer(Path(tmp) / f"w{w}"), run=f"measure-{w}",
                    out_dir=Path(tmp) / f"w{w}", workers=w, peaks=pk)
            walls[w] = time.perf_counter() - t
            peaks[w] = pk
            _log(f"run 1 on {D} synthetic sessions at {w} worker(s): {walls[w]:.1f} s, peaks {pk}")
    rep["run1_wall_s"] = walls
    rep["run1_peak_mb"] = {w: (max(p.values()) if p else float("nan")) for w, p in peaks.items()}
    rep["run1_projection_h"] = {w: walls[w] * CHOICE_SESSIONS / D / 3600.0 for w in walls}
    # (3) the calibration's units, each timed alone; then a two-process pool's peaks
    spreads = {"W1": 1.0, "W2": 0.3}
    mu0 = {c: 0.0 for c in TSS.NULL_MEAN_CELLS}
    unit_s: dict = {}
    k = I_MEASURE_CAL
    for name in CAL.WORLDS:
        t = time.perf_counter()
        CAL._replicate_unit(None, (name, TSS.STREAM_TESTS, k, spreads, MEASURE_FEE, mu0, None))
        unit_s[f"replicate_{name}"] = time.perf_counter() - t
        k += 1
    for c, (name, w) in enumerate(TSS.NULL_MEAN_CELLS):
        t = time.perf_counter()
        CAL._null_unit(None, (name, w, TSS.STREAM_TESTS, k, MEASURE_FEE, spreads, None))
        unit_s[f"null_{name}_{w:g}"] = time.perf_counter() - t
        k += 1
    for name, mid in (("W1", 1.0), ("W2", 0.3)):
        t = time.perf_counter()
        CAL._pilot_unit(None, (name, TSS.STREAM_TESTS, k, 0, mid, MEASURE_FEE, None))
        unit_s[f"pilot_{name}"] = time.perf_counter() - t
        k += 1
    R, R0, RP, steps = 2000, 2000, 200, CAL.PILOT_STEPS
    serial = (R * sum(unit_s[f"replicate_{n}"] for n in CAL.WORLDS)
              + R0 * sum(v for kk, v in unit_s.items() if kk.startswith("null_"))
              + steps * RP * (unit_s["pilot_W1"] + unit_s["pilot_W2"]))
    rep["calibration_unit_s"] = unit_s
    rep["calibration_projection_h"] = {w: serial / w / 3600.0 for w in sorted({1, 2, int(workers)})}
    units = [(n, TSS.STREAM_TESTS, k + j, spreads, MEASURE_FEE, mu0, None) for j, n in enumerate(CAL.WORLDS * 2)]
    with TP.Pool(max(2, int(workers))) as pool:
        pool.map(CAL._replicate_unit, units)
        rep["calibration_peak_mb"] = dict(pool.peaks_mb)
    rep["this_process_peak_mb"] = PM.working_set_mb(peak=True)
    _log("calibration: " + json.dumps({"unit_s": unit_s, "projection_h": rep["calibration_projection_h"],
                                       "peak_mb": rep["calibration_peak_mb"]}))
    _log("run 1 projection (h, ~500 sessions): " + json.dumps(rep["run1_projection_h"]))
    if out:
        Path(out).write_text(json.dumps(rep, indent=1, default=str) + "\n", encoding="utf-8")
    return rep


def _scratch_writer(folder: Path):
    folder.mkdir(parents=True, exist_ok=True)

    def write(df, name, params):
        p, m = folder / f"{name}.csv", folder / f"{name}.manifest.json"
        p.write_bytes(df.to_csv(index=False, lineterminator="\n").encode("utf-8"))
        m.write_bytes((json.dumps({"parameters": params}, sort_keys=True, indent=1, default=str) + "\n")
                      .encode("utf-8"))
        return p, m

    return write


def calibrate(workers: int, R: int, R0: int, RP: int) -> None:
    from extended import results as RES
    from extended import ts_calibration as CAL
    from extended import ts_runner as RN

    fee = float(CAL.stage2_fee(CAL.CAL_STOP))
    peaks: dict = {}
    rec = CAL.calibrate(R=R, R0=R0, RP=RP, fee=fee, workers=workers, peaks=peaks, log=_log)
    _log(f"calibration done in {rec.seconds:.0f} s; passed {rec.passed}; peaks a process {peaks}")
    excluded = {f"{w}|{st}": int(pl["excluded"]) for (w, st, _), pl in rec.lines.items()}
    RES.write_result(rec.frame(), RN.CALIBRATION_NAME, script="scripts/ts_screen.py", seed=TSS.seed_block(),
                     parameters={"R": R, "R0": R0, "RP": RP, "fee": fee, "workers": workers, "passed": rec.passed,
                                 "spreads": rec.spreads, "pilots": json.loads(json.dumps(rec.pilots, default=str)),
                                 "excluded": excluded, "declaration_sha256": TSS.DECLARATION_SHA256,
                                 "w4": {"drift": CAL.W4_DRIFT, "long": CAL.W4_LONG}, "seconds": rec.seconds,
                                 "peaks_mb": {str(k): v for k, v in peaks.items()}},
                     prereg_id=TSS.DECLARATION_ID)


def _result_writer(df, name: str, params: dict):
    from extended import results as RES

    return RES.write_result(df, name, script="scripts/ts_screen.py", seed=TSS.seed_block(), parameters=params,
                            prereg_id=TSS.DECLARATION_ID)


def _read_params(p: Path) -> dict:
    return dict(json.loads(Path(p).read_text(encoding="utf-8"))["parameters"])


def _rel(name: str) -> str:
    return f"results/{name}"


def _run_id() -> str:
    from extended import RUN_ID_ENV

    run = os.environ.get(RUN_ID_ENV)
    if not run:
        raise SystemExit(f"REFUSED: run 1 and run 2 are clean runs ({RUN_ID_ENV} unset: scripts/run_clean.py sets it)")
    return run


def production_run1(workers: int, staged: bool) -> None:
    """Run 1 in production: the reader's door, the production providers, the vendored writer; stage 0 is
    `check_calibration` on this tree (no `gate` is passed: the red team's m-1)."""
    from extended import ts_reader as TR
    from extended import ts_runner as RN

    out = RN.run1(TR.production(ROOT), RN.production_providers(ROOT), _result_writer, run=_run_id(),
                  out_dir=ROOT / "results", workers=workers, staged=staged, log=_log)
    _log(f"run 1 written: {out['result']}, the freeze file {out['freeze']} (sha256 {out['freeze_sha256']})")


def production_run2(workers: int) -> None:
    from extended import ts_reader as TR
    from extended import ts_runner as RN

    out = RN.run2(ROOT, TR.production(ROOT), RN.production_providers(ROOT), _result_writer, _read_params,
                  run=_run_id(), freeze_rel=_rel(RN.FREEZE_NAME), run1_rel=_rel(f"{RN.RUN1_NAME}.csv"),
                  manifest_rel=_rel(f"{RN.RUN1_NAME}.csv.manifest.json"), workers=workers, log=_log)
    _log(f"run 2 written: {out['result']}")


def production_freeze_check() -> None:
    from extended import ts_runner as RN

    got = RN.freeze_check(ROOT, _rel(f"{RN.RUN1_NAME}.csv.manifest.json"), _read_params)
    _log(f"the calibration record verifies and run 1's manifest names it: {json.dumps(got)}")


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    m = sub.add_parser("measure")
    m.add_argument("--workers", type=int, default=2)
    m.add_argument("--out", default=None)
    m.add_argument("--start", default="2021-01-04")
    m.add_argument("--end", default="2021-03-31")
    c = sub.add_parser("calibrate")
    c.add_argument("--workers", type=int, default=1)
    c.add_argument("--R", type=int, default=2000)
    c.add_argument("--R0", type=int, default=2000)
    c.add_argument("--RP", type=int, default=200)
    sub.add_parser("freeze-check")
    for name in ("run1", "run2"):
        r = sub.add_parser(name)
        r.add_argument("--workers", type=int, default=1)
        if name == "run1":
            r.add_argument("--staged", action="store_true")
    a = ap.parse_args(argv)
    if a.cmd == "measure":
        if not (TSS.CHOICE_START <= a.start <= a.end <= TSS.CHOICE_END):
            raise SystemExit("the measurement's synthetic dates lie in the choice years")
        measure(a.workers, a.out, a.start, a.end)
    elif a.cmd == "calibrate":
        if a.R != 2000 or a.R0 != 2000 or a.RP != 200:
            raise SystemExit("REFUSED: section 17 fixes R = R_0 = 2,000 and R_P = 200 (never reduced for time)")
        calibrate(a.workers, a.R, a.R0, a.RP)
    elif a.cmd == "freeze-check":
        production_freeze_check()
    elif a.cmd == "run1":
        production_run1(a.workers, a.staged)
    else:
        production_run2(a.workers)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
