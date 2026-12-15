"""Q-298 (E-418): **the combined survey's checkpoint** -- ONE grid design (the first in the declared order) read
through the survey's own engine reader (`combined_engine.EngineReader`) at one size, **exploratory**, before the pin:
it decides nothing, spends no k, never writes or reads the once-record, and draws its own seed block
(`extended/checkpoint_seeds.py`), never the survey's. Built here; run by the lead (heavy: the search years' world).

    from extended import combined_checkpoint as CK
    rn = CK.CheckpointRunner(coin_role=CKS.COIN_ROLE, side_rules=RN.SIDE_RULES, source_params=PARAMS,
                             news_rule=CN.NewsRule.load(CN.HOLD), m3=CFL.m3_spec())
    cell = CK.first_cell(spec)                              # spec.cells[0]
    table = CK.signal_table(rn, schedule)                   # one row a signal, walked at every w of `W_GRID`
    units = CK.draw(keys, name)                             # the sample journeys (the checkpoint's draw salt)
    files = CK.journey_files(rn, schedule, units, starts, name)   # Studio trade logs, licensed prices: outside the repo

**The runner** (`CheckpointRunner`): `combined_engine.CombinedRunner` -- the deciding news rule, M3, the one band, the
shared cap, every design's job as the survey builds it -- with one change: its world's coin source is the checkpoint's
(`checkpoint_seeds.world_coin`), so every coin key it draws is the checkpoint's block's (a synthetic world the combined
build's tests' role).

**The per-signal table** (`signal_table`): every trade of the design's route table on the search years -- `survey_route.
build`'s own loop (`survey_route._plans`, each slot's trigger on its window, `survey_route._context` under the rule,
`design_trades.build_trades`) with the R grid widened to `W_GRID` -- one row a signal: the date, the session, the
alert and entry times (Chicago), the side, the stop in ticks, the news flags (a window of the rule on the day; M3's
release at or after the entry), and for each w the walked result (`target`, `stop`, `flat`, `breakeven`), the exit
time and the R after costs. **No price column.** A test holds every row at the design's own w to the route's table
(`survey_route.build`) column for column. Which account took a signal and at which bracket is added per sample
journey (`taken_columns`).

**The sample journeys** (`draw`, `journey_files`): the reading's (start, seed index) units ranked by
`studio_export.draw_journeys` with the checkpoint's draw salt, the first `N_JOURNEYS` with a booked trade; each unit
re-run alone (`survey_runner.run_unit`, the race's `off` arm, the reading's own coin seed and part), its race log
formatted as H4-B's trade rows (`h4_rebaseline._format_sampled_trade_rows`), and written as Studio trade logs
exactly as `scripts/studio_export.py` writes them (`studio_export.build_log`, re-derived by `reconcile`), its day set
beside -- into a folder `studio_export.guard_out_dir` admits (never `results/`, OneDrive or a git tree: the logs carry
the fill bars' real opens, by design, for the operator's app); the per-signal table beside them (its clock times beside
the stops' ticks are refused in a results file by the licence guard's timestamp rule; it holds no price). **Every date is checked**: a day from 2024-01-02 on is
refused (`check_dates`) before a world, a table or a log is touched.
"""
from __future__ import annotations

import dataclasses
from datetime import date
from typing import Any, Mapping, Sequence

import numpy as np
import pandas as pd

from extended import checkpoint_seeds as CKS
from extended import combined_engine as CE

TASK = "Q-298"
#: the w each signal is walked at (the brief)
W_GRID = (0.75, 1.0, 1.5, 2.0, 3.0)
#: the last day read (E-208); any day from `HELD_OUT_FIRST` on is refused
SEARCH_LAST = "2023-12-29"
HELD_OUT_FIRST = "2024-01-02"
N_JOURNEYS = 3
SIZES = ("screen", "deciding")
RESULT_KIND = {"t": "target", "s": "stop", "f": "flat", "b": "breakeven"}
SIGNAL_COLUMNS = ("date", "session", "component", "alert_ct", "entry_ct", "side", "stop_ticks", "news_day",
                  "m3_release_after_entry")


class CheckpointRefused(RuntimeError):
    """The checkpoint cannot stand behind an input (a held-out day, a mismatch with the route's table)."""


def check_dates(dates: Sequence[Any], what: str = "the checkpoint") -> None:
    """Refuse any day from 2024-01-02 on (and the confirmation window with it)."""
    late = sorted(str(d)[:10] for d in dates if str(d)[:10] >= HELD_OUT_FIRST)
    if late:
        raise CheckpointRefused(f"REFUSED ({TASK}): {what} holds {len(late)} day(s) from {late[0]} on; the checkpoint "
                                f"reads the search years only (to {SEARCH_LAST})")


class CheckpointRunner(CE.CombinedRunner):
    """`CombinedRunner` with the checkpoint's coin source (the module docstring)."""

    @staticmethod
    def coin_roles() -> tuple[str, ...]:
        return (CKS.COIN_ROLE,)

    @property
    def world(self) -> Any:
        if getattr(self, "_world", None) is None:
            from extended import combined_floor as CFL
            from extended import survey_reading as RD

            w = RD.load_world(coin_role=self.coin_role, coin_source=CKS.world_coin,
                              base_seed=CKS.issue(CKS.COIN_ROLE))
            self.world = dataclasses.replace(w, news=CFL.floor_calendar())
        return self._world

    @world.setter
    def world(self, w: Any) -> None:
        from extended import combined_news as CN
        from extended import survey_runner as RN

        if getattr(w, "coin_source", None) is not CKS.world_coin:
            raise CE.EngineRefused("REFUSED (Q-298): the checkpoint reads a world whose coin source is "
                                   "checkpoint_seeds.world_coin, never the survey's")
        check_dates(w.dates, "the world")
        news = getattr(w, "news", None)
        if news is not None and tuple(int(x) for x in news.minutes) != tuple(self.m3.minutes):
            raise CE.EngineRefused("REFUSED: M3's release minutes are not the major-news floor's calendar's")
        nw = getattr(w, "news_windows", None)
        if not (isinstance(nw, CN.DayWindows) and nw.news_rule is self.news_rule):
            w = dataclasses.replace(w, news_windows=self.news_rule.for_days(w.dates))
        RN.DesignRunner.world.fset(self, w)


def first_cell(spec: Any) -> Any:
    """The grid's first design in its declared order."""
    cells = tuple(spec.cells)
    if not cells:
        raise CheckpointRefused("REFUSED: the spec declares no grid cell")
    return cells[0]


def pick_cell(spec: Any, cell_id: str | None = None) -> Any:
    """Q-298b: the grid's cell whose `combined_survey.cell_id` is `cell_id`, or the first in the declared order when
    None; an id that is not one of the draft's grid cells refused (before anything is read)."""
    from extended import combined_survey as CV

    if cell_id is None:
        return first_cell(spec)
    cells = tuple(spec.cells)
    for c in cells:
        if CV.cell_id(c) == str(cell_id):
            return c
    first = CV.cell_id(cells[0]) if cells else "none"
    raise CheckpointRefused(f"REFUSED (Q-298b): the cell {cell_id!r} is not in the draft's grid ({len(cells)} cells, "
                            f"the first {first!r})")


# ------------------------------------------------------------------------------------------------ the signals


def _ct(day: str, minute: int) -> str:
    from extended import studio_export as SE

    return SE.clock(str(day), int(minute)).isoformat()


def route_trades(runner: Any, schedule: Mapping[str, Any], grid: Sequence[float] = W_GRID) -> Any:
    """The design's route table walked at every w of `grid` and its own: `survey_route.build`'s loop, the R grid
    widened (the module docstring). Returns (trades, aux), in `build`'s order."""
    from extended import design_trades as DT
    from extended import survey_route as SR
    from extended import triggers as T

    w = runner.world
    check_dates(w.dates, "the world")
    job = runner.job(schedule, w.base)
    rt = job.route
    hist = w.hist
    trail = SR.trailing(hist, day_kinds=w.day_kinds, cal=w.cal)
    lim = SR.check_caps(None, rt)
    st = SR.stops(rt, trail, lim)
    frames, auxes = [], []
    cache: dict = {}
    for sl, (name, groups) in zip(rt.slots, SR._plans(rt, hist, st).items()):
        own = tuple(sorted({float(sl.w), *(float(x) for x in grid)}))
        own = (float(sl.w),) + tuple(x for x in own if x != float(sl.w))
        for (s, a, b), days in sorted(groups.items()):
            trig = sl.trigger(a, b)
            reads = trig.calendar_reads()
            for i in days:
                if (reads, i) not in cache:
                    cache[(reads, i)] = SR._context(trig, w.cal, hist, i, w.news_windows)
            spec = DT.DesignSpec(f"{name}@{s}:{a}-{b}", SR.Windowed(trig, a, b), sl.side_of(trig), int(s), T.JOURNEY,
                                 "journey", True, sl.entry_kind)
            out = DT.build_trades(spec, hist, lambda i, r=reads: cache[(r, i)], day_kinds=w.day_kinds, rr_grid=own,
                                  fresh_rr=own[0], fee_micro_eq=float(w.fee_for_stop(int(s))),
                                  tick_value=w.tick_value, market_entry_ticks=w.market_entry_ticks, days=days)
            if len(out.trades):
                ax = out.aux.copy()
                ax["component"], ax["session_name"], ax["_slot"] = name, sl.session, int(sl.order)
                frames.append(out.trades)
                auxes.append(ax)
    if not frames:
        raise CheckpointRefused("REFUSED: the design's route gives no trade")
    trades = pd.concat(frames, ignore_index=True)
    aux = pd.concat(auxes, ignore_index=True)
    order = np.lexsort((np.arange(len(aux)), aux["_slot"].to_numpy(int),
                        trades["decision_slot_minutes"].to_numpy(int), trades["entry_t"].to_numpy(float),
                        trades["date"].astype(str).str.replace("-", "").astype(np.int64).to_numpy()))
    return trades.iloc[order].reset_index(drop=True), aux.iloc[order].reset_index(drop=True)


def signal_table(runner: Any, schedule: Mapping[str, Any], grid: Sequence[float] = W_GRID) -> pd.DataFrame:
    """One row a signal (the module docstring): no price column."""
    trades, aux = route_trades(runner, schedule, grid)
    check_dates(trades["date"].astype(str), "the route table")
    w = runner.world
    m3 = getattr(runner, "m3", None)
    pos = {x: j for j, x in enumerate(w.dates)}
    rows = []
    for k, r in enumerate(trades.to_dict("records")):
        d = str(r["date"])
        i = pos[d]
        wins = tuple(w.news_windows(i)) if w.news_windows is not None else ()
        ent = int(round(float(r["entry_t"])))
        row = {"date": d, "session": str(aux["session_name"].iloc[k]), "component": str(aux["component"].iloc[k]),
               "alert_ct": _ct(d, int(r["decision_slot_minutes"])), "entry_ct": _ct(d, ent - 1),
               "side": str(r["side"]), "stop_ticks": int(r["S"]), "news_day": bool(wins),
               "m3_release_after_entry": bool(m3.binds(d, ent)) if m3 is not None else False}
        for x in grid:
            code = str(r[f"o_{x:g}"])
            row[f"result_w{x:g}"] = RESULT_KIND.get(code, code)
            row[f"exit_ct_w{x:g}"] = _ct(d, int(round(float(r[f"exit_t_{x:g}"]))))
            row[f"r_net_w{x:g}"] = float(r[f"r_{x:g}"])
        rows.append(row)
    cols = list(SIGNAL_COLUMNS) + [f"{p}_w{x:g}" for x in grid for p in ("result", "exit_ct", "r_net")]
    return pd.DataFrame(rows, columns=cols)


# ------------------------------------------------------------------------------------------------ the journeys


def export_name(cell_id: str) -> str:
    """The journeys' file-name stem for a cell (Q-298 fix round 1): `checkpoint_` and the cell id with each `|` made
    `__` and any other character Windows refuses in a file name made `_` (`studio_export.WINDOWS_FORBIDDEN`, control
    characters); `=` kept. The real cell id stays in the README and the result's manifest."""
    from extended import studio_export as SE

    out = str(cell_id).replace("|", "__")
    out = "".join("_" if (c in SE.WINDOWS_FORBIDDEN or ord(c) < 32) else c for c in out)
    return f"checkpoint_{out}".rstrip(". ")


def export_names(name: str, dates: Sequence[str], seeds: Sequence[int]) -> list[str]:
    """Every file name the export can write for the stem `name`: each journey's log and day set at every start date of
    `dates` and seed index of `seeds` (`studio_export.log_name`), the README and the signal table."""
    from extended import studio_export as SE

    out = ["README.txt", "signals.csv"]
    for d in dates:
        for c in seeds:
            base = SE.log_name(name, str(d), int(c))
            out += [f"{base}.csv", f"{base}_days.csv"]
    return out


def check_export_names(names: Sequence[str]) -> None:
    """Refuse any name Windows would refuse (`studio_export.illegal_name`), before a world is loaded."""
    from extended import studio_export as SE

    bad = [w for w in (SE.illegal_name(n) for n in names) if w]
    if bad:
        raise CheckpointRefused(f"REFUSED (Q-298): {len(bad)} export file name(s) Windows refuses, first: {bad[0]}")


def draw(keys: Sequence[tuple[int, int]], name: str, n: int | None = None) -> list[tuple[int, int]]:
    """Every unit in the rank order of `studio_export.draw_journeys`' rule under the checkpoint's draw salt (sha256 of
    'salt|name|start|seed index', ascending), held equal to `draw_journeys`' own first `N_JOURNEYS`; the caller takes
    the first with a booked trade."""
    import hashlib

    from extended import studio_export as SE

    uniq = sorted({(int(a), int(b)) for a, b in keys})
    salt = CKS.draw_salt()
    ranked = sorted(uniq, key=lambda k: hashlib.sha256(f"{salt}|{name}|{k[0]}|{k[1]}".encode()).hexdigest())
    m = min(len(uniq), N_JOURNEYS)
    if m and sorted(ranked[:m]) != SE.draw_journeys(uniq, baseline=name, n=m, seed=salt):
        raise CheckpointRefused("REFUSED: the ranking is not studio_export.draw_journeys' rule")
    return ranked if n is None else ranked[: int(n)]


def unit_rows(runner: Any, schedule: Mapping[str, Any], start: Any, seed_index: int, name: str) -> list[dict]:
    """One unit's booked trades as H4-B's trade rows (ticks and times only), from its race log, the unit re-run alone
    with the reading's coin seed and part."""
    from extended import survey_reading as RD
    from extended import survey_runner as RN
    from extended import wave42 as W42

    w = runner.world
    prep = RD.prepared(runner, schedule)
    check_dates(prep.dates, "the prepared table")
    seed, part = w.coin()
    run = RN.run_unit(prep, int(start.index), [int(seed_index)], int(start.horizon), arm=RN.POINT, seed=seed,
                      part=part, history=0, calendar=RD.calendar_set(prep.dates))
    subs: dict[tuple[int, int], int] = {}
    at: dict[tuple[int, int], int] = {}
    for i, j in sorted(prep.facts):
        m = (int(i), int(prep.facts[(i, j)].decision))
        subs[(int(i), int(j))] = at.get(m, 0)
        at[m] = at.get(m, 0) + 1
    h4 = RD.h4_runner()
    return h4._format_sampled_trade_rows(name, "off", W42.READING, int(start.index), str(start.date), int(seed_index),
                                         list(prep.dates), prep.blocks, prep.facts, subs, RN.ARMS[RN.POINT],
                                         run.records.logs[0])


def journey_files(runner: Any, schedule: Mapping[str, Any], ranked: Sequence[tuple[int, int]],
                  starts: Sequence[Any], name: str, n: int = N_JOURNEYS) -> tuple[dict[str, str], list[dict]]:
    """The first `n` ranked units with a booked trade as Studio trade logs (`studio_export.build_log`, reconciled),
    with their day sets: ({file name: text}, [each journey's rows]). The texts carry real opens: write them only
    through `studio_export.write_export`."""
    from extended import studio_export as SE
    from extended import survey_reading as RD

    w = runner.world
    prep = RD.prepared(runner, schedule)
    by_index = {int(s.index): s for s in starts}
    srcs = SE.sources_from_bundle(prep.table.trades, prep.facts, list(prep.dates))
    pos = {d: i for i, d in enumerate(w.dates)}

    def open_at(day: str, bar: int) -> float:
        return float(w.hist.o[pos[str(day)]][int(bar)])

    files: dict[str, str] = {}
    taken: list[dict] = []
    for st_i, ci in ranked:
        if len(taken) >= n:
            break
        st = by_index[int(st_i)]
        rows = unit_rows(runner, schedule, st, ci, name)
        if not rows:
            continue
        df = pd.DataFrame(rows)
        check_dates(df["trade_date"].astype(str), "a journey")
        tv = float(w.tick_value)
        log = SE.build_log(df, srcs, open_at, tick_size=0.25, micro_tick_value=tv)
        SE.reconcile(log, df, srcs, open_at, tick_size=0.25, micro_tick_value=tv)
        base = SE.log_name(name, str(st.date), int(ci))
        files[f"{base}.csv"] = SE.to_csv_text(log)
        files[f"{base}_days.csv"] = SE.day_set_text(SE.journey_days(w.dates, int(st.index), int(st.horizon)))
        taken.append({"start": int(st.index), "start_date": str(st.date), "seed_index": int(ci), "rows": rows})
    if len(taken) < n:
        raise CheckpointRefused(f"REFUSED: {len(taken)} units with a booked trade, fewer than {n}")
    return files, taken


def taken_columns(table: pd.DataFrame, journeys: Sequence[Mapping[str, Any]]) -> pd.DataFrame:
    """For each sample journey, which account took each signal and at which bracket (`j<k>_account`, `j<k>_bracket`
    as a label `w<R>`, never a bare number -- the licence guard's pair rule reads a numeric column beside the stop as a
    price's partner; empty where the journey did not take it). A signal is matched by its date and decision minute
    (`trade_date`, `decision`)."""
    out = table.copy()
    dec = out["alert_ct"]
    for k, jn in enumerate(journeys):
        acct = {(str(r["trade_date"]), _ct(str(r["trade_date"]), int(r["decision"]))):
                (f"{r['acct_kind']}-{int(r['acct_index'])}", float(r["R"])) for r in jn["rows"]}
        got = [acct.get((d, a)) for d, a in zip(out["date"].astype(str), dec)]
        out[f"j{k}_account"] = [g[0] if g else "" for g in got]
        out[f"j{k}_bracket"] = [f"w{g[1]:g}" if g else "" for g in got]
    return out


__all__ = ["TASK", "W_GRID", "SEARCH_LAST", "HELD_OUT_FIRST", "N_JOURNEYS", "SIZES", "RESULT_KIND", "SIGNAL_COLUMNS",
           "CheckpointRefused", "check_dates", "CheckpointRunner", "first_cell", "pick_cell", "route_trades",
           "signal_table",
           "draw", "unit_rows", "journey_files", "taken_columns", "export_name", "export_names",
           "check_export_names"]
