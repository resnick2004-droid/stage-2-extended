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

**Q-305 (E-422).** (#16) **Full-year journeys**: a sample journey is drawn only among the units whose start has at
least `FULL_YEAR_SESSIONS` sessions left in the search block (`full_year`; `survey_reading.YEAR`, a year of sessions,
every start's longest horizon), the draw salt and its ranking unchanged -- an ineligible unit is passed over in the
ranking, as a unit with no booked trade is. (#14) **Per-R outcomes**: each journey trade log carries, for every R of
`W_GRID`, the trade's **uncut** zero-edge outcome and exit (`per_r_outcomes`): the engine's own redraw
(`three_way_baseline.RaceOver._law`, the race, the walk or the move by the trade's walked kind at that R) on the unit's
own coin field (`three_way_journey.CoinLanes` at the reading's coin seed and part, the trade's own key: one uniform
for every R), at the full stop (no room cut) and the full target at R (no need cut) -- so a trade the engine booked
uncut reproduces its `pnl_net` exactly at its own R. The columns are the Studio's (`studio_export.per_r_columns`):
`r_net_<R>` (net, in units of `dollars_risked`), `mae_r_<R>` (a redraw has no path: the full stop's loss after costs,
the room below which the engine's race cuts its barrier, never less than the trade's loss at R -- the Studio then
settles a trade risking more than the room as its pessimistic rule does), `t_out_<R>` (the walked exit at R, the time
limit on a time exit, as `studio_export.build_log` times the trade's own) and `exit_kind_<R>`. No price.
(#23a) **Stand-asides**: every stand-aside the engine records on the journey -- M3's, the registered stand-aside's
(D-272), an unsized trade (the room for less than one micro, D-313), the race's day end -- is a row of the journey's
sidecar `<log>_stand_asides.csv` (`STAND_ASIDE_COLUMNS`), never a trade row.

**Q-305b (E-430): the export under Q-304's conventions.** (1) **The regime scale (#13)**: a trade's dollars a tick a
contract are a micro's times its session's s_d, so k engine contracts are k reference contracts, not k real micros.
The Campaign Studio replays that exactly: its importer keeps the log's `dollars_risked` (`studio/logs.py`
`add_dollar_risk`, computed only when absent) and Stage 2's `day_blocks` reads each trade's risk a contract as
`dollars_risked / contracts` (`propedge/outcomes/distribution.py`), which its tier sizing sizes from and caps in the
log's own units (`propedge/campaign/sizing.py` `size_trade`, `TierSizedDraw.trade_dollars`) -- so the log carries the
engine's reference contracts (whole, at or under its cap), its dollars as booked, and the scale beside
(`studio_export.Q304_COLUMNS`: `h4_regime_scale`, `h4_contract_tick_value`; the day set's `regime_scale` column; the
export's manifest `EXPORT_MANIFEST`). (2) **#8's notes** as the race logged them (`G_whole`, `L_whole`, `room_placed`,
`need_asked`, `need_kind`, `contracts_asked`, `need_scaled`, `min_target_corner`; `with_q304`), and #8's `below_min`
(no trade) a stand-aside of its own.

**Q-306c (E-437): the signal list alone, per stop-width dial setting.** `signals_only` is `signal_table` at an empty
grid -- `SIGNAL_COLUMNS` only, each slot's trades walked at its own w alone -- written by the script's `--signals-only`
mode with `signals_manifest`'s JSON beside it (the commit, the cell, the dial setting, the span, the file's sha256). The
rows never read the cell's S2, S3, A14 or rotation setting: the route the table is cut from is the base's slots (their
windows, S1's stops at the dial setting, `combined_base.DIAL_COORDS`), the side rules, the news rule and M3; a cell
changes only the w a trade is walked at (S2), which no row reads. The file is the state solve's input
(`state_solve_inputs.read_signals`: its allowlist never parses `side`).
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
#: Q-305 (#16): a sample journey's least sessions left in the search block -- a year of sessions
#: (`survey_reading.YEAR`, read at import, never typed here)
def _year() -> int:
    from extended import survey_reading as RD

    return int(RD.YEAR)


FULL_YEAR_SESSIONS = _year()
#: Q-305 (#23a): the stand-aside sidecar's columns (one row a stand-aside; no price)
STAND_ASIDE_COLUMNS = ("date", "session", "signal_time", "account", "reason", "h4_day_idx", "h4_trade_idx")
#: Q-305 (#23a): the race's unbooked laws kept as stand-asides (`survey_route.UNBOOKED_LAWS`); Q-305b: #8's `below_min`
#: (`combined_conventions.PlaceableRace`: a cut target no whole tick or count at the cost floor carries -- no trade)
RACE_STAND_ASIDES = {"day_end": "day_end_race", "missed": "missed", "below_min": "below_min",
                     # Q-306d: a solved table's collect beyond the menu and room-sized trade with no micro (TB.TABLE_LAWS)
                     "collect_out_of_menu": "collect_out_of_menu", "room_sized_unsized": "room_sized_unsized"}
#: the race's laws that book no trade and are not H4's own unbooked two (the formatter skips only those)
UNBOOKED_CONVENTION_LAWS = ("below_min", "collect_out_of_menu", "room_sized_unsized")
#: Q-305b: the race log's #8 notes (`combined_conventions.PlaceableRace._law`) and the export's columns for them
#: (`studio_export.Q304_COLUMNS`, after the scale's two)
Q304_NOTES = (("G_whole", "h4_G_whole"), ("L_whole", "h4_L_whole"), ("room_placed", "h4_room_placed"),
              ("need_asked", "h4_need_asked"), ("need_kind", "h4_need_kind"),
              ("contracts_asked", "h4_contracts_asked"), ("need_scaled", "h4_need_scaled"),
              ("min_target_corner", "h4_min_target_corner"))
#: Q-306d: a solved table's race notes (`three_way_baseline.TableMode`) and the export's columns for them
#: (`studio_export.TABLE_COLUMNS`), under `--table` only
TABLE_NOTES = (("table_unit_cost", "h4_table_unit_cost"), ("table_unit_cost_engine", "h4_table_unit_cost_engine"),
               ("contracts_engine", "h4_table_contracts_engine"), ("collect", "h4_table_collect"),
               ("need", "h4_table_need"), ("collect_ct", "h4_table_collect_ct"),
               ("collect_ct_engine", "h4_table_collect_ct_engine"), ("table_rung", "h4_table_rung"),
               ("table_tier", "h4_table_tier"))
#: Q-305 (#14): an exit code of the redraw (`three_way_baseline`: race and walk 1 / -1 / 0, the move's 3) as the Studio's
#: exit kind
EXIT_KIND = {1: "target", -1: "stop", 0: "flatten", 3: "breakeven"}


#: Q-304 #13: the prepared job's key carrying the regime scale (`combined_conventions.REGIME_KEY`, held equal by the
#: checkpoint's test)
REGIME_KEY = "regime_scale"
#: Q-304: the job's key carrying the conventions (`combined_conventions.KEY`, held equal by the checkpoint's test)
Q304_KEY = "q304_conventions"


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


# ------------------------------------------------------------------------------------------------ Q-306c: signals only

#: Q-306c: the signals-only mode's JSON beside the signals file
SIGNALS_MANIFEST = "signals_manifest.json"


def signals_only(runner: Any, schedule: Mapping[str, Any]) -> pd.DataFrame:
    """Q-306c: the per-signal table's `SIGNAL_COLUMNS` alone -- `signal_table` at an empty grid, so each slot's trades
    are walked at its own w only (the route's table needs one walk; no other w, no journey, no export). A trade's
    existence, its alert, fill, side and stop never read the w (`design_trades.build_trades`: the offers, the admission,
    the fill, the OCO and the volatility drop come before the walk), so the rows are the full table's row for row.
    Every date refused from 2024-01-02 on."""
    out = signal_table(runner, schedule, grid=())
    if list(out.columns) != list(SIGNAL_COLUMNS):
        raise CheckpointRefused(f"REFUSED (Q-306c): the signals-only columns are {list(out.columns)}")
    check_dates(out["date"].astype(str), "the signal list")
    return out


def signals_text(table: pd.DataFrame) -> str:
    """The signals file's text, as the full run writes `signals.csv` (`to_csv`, no index, LF), its `SIGNAL_COLUMNS`."""
    return table[list(SIGNAL_COLUMNS)].to_csv(index=False, lineterminator="\n")


def signals_manifest(text: str, *, commit: str | None, clean_problem: str | None, cell_id: str, dial: int,
                     coord: float, base_sha256: str, map_sha256: str, last: str, file: str = "signals.csv") -> str:
    """Q-306c: the JSON beside the signals-only file: the commit (and why the checkout is not a clean run, or None),
    the cell, the dial setting and its coordinate, the base's and the map's sha256, the rows' span (first and last
    date; `--last` beside) and the file's sha256 (of its LF text: equal to `state_solve_inputs.sha256_file`'s
    line-ending-free hash)."""
    import hashlib
    import io
    import json

    df = pd.read_csv(io.StringIO(text), usecols=["date"], dtype={"date": str})
    days = sorted(str(d)[:10] for d in df["date"])
    check_dates(days, "the signal list")
    man = {"task": "Q-306c", "commit": commit, "clean_run_problem": clean_problem, "cell": str(cell_id),
           "dial_setting": int(dial), "dial_coordinate": float(coord), "base_sha256": str(base_sha256),
           "map_sha256": str(map_sha256), "rows": len(days), "span_first": days[0] if days else None,
           "span_last": days[-1] if days else None, "last": str(last), "columns": list(SIGNAL_COLUMNS),
           "file": str(file), "sha256": hashlib.sha256(text.encode("utf-8")).hexdigest()}
    return json.dumps(man, indent=1) + "\n"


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

    out = ["README.txt", "signals.csv", EXPORT_MANIFEST]
    for d in dates:
        for c in seeds:
            base = SE.log_name(name, str(d), int(c))
            out += [f"{base}.csv", f"{base}_days.csv", f"{base}{STAND_ASIDES_SUFFIX}"]
    return out


#: Q-305 (#23a): the stand-aside sidecar's file name after a journey's log stem
STAND_ASIDES_SUFFIX = "_stand_asides.csv"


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


def unit_rows(runner: Any, schedule: Mapping[str, Any], start: Any, seed_index: int, name: str,
              stand_asides: list | None = None) -> list[dict]:
    """One unit's booked trades as H4-B's trade rows (ticks and times only), from its race log, the unit re-run alone
    with the reading's coin seed and part. Q-305 (#23a): with `stand_asides` (a list) the unit's stand-asides are
    appended to it as raw records (`survey_route.AccountingDraw._event`'s, and the race log's unbooked laws):
    {"i", "j", "acct", "reason"}, `i` the block day."""
    from extended import survey_reading as RD
    from extended import survey_runner as RN
    from extended import wave42 as W42

    w = runner.world
    prep = RD.prepared(runner, schedule)
    check_dates(prep.dates, "the prepared table")
    seed, part = w.coin()
    events: list = []
    run = RN.run_unit(prep, int(start.index), [int(seed_index)], int(start.horizon), arm=RN.POINT, seed=seed,
                      part=part, history=0, calendar=RD.calendar_set(prep.dates), events=events)
    if stand_asides is not None:
        for e in (events[0] if events else []):
            stand_asides.append({"i": int(start.index) + int(e["h"]), "j": int(e["j"]), "acct": e["acct"],
                                 "reason": str(e["reason"])})
        for r in run.records.logs[0]:
            law = str(r.get("law", ""))
            if law in RACE_STAND_ASIDES:
                stand_asides.append({"i": int(r["i"]), "j": int(r["j"]), "acct": r.get("acct"),
                                     "reason": RACE_STAND_ASIDES[law]})
    subs: dict[tuple[int, int], int] = {}
    at: dict[tuple[int, int], int] = {}
    for i, j in sorted(prep.facts):
        m = (int(i), int(prep.facts[(i, j)].decision))
        subs[(int(i), int(j))] = at.get(m, 0)
        at[m] = at.get(m, 0) + 1
    h4 = RD.h4_runner()
    # Q-305b: #8's `below_min` books no trade (a stand-aside above); the formatter skips only H4's unbooked laws
    logs = [r for r in run.records.logs[0] if str(r.get("law", "")) not in UNBOOKED_CONVENTION_LAWS]   # Q-306d too
    rows = h4._format_sampled_trade_rows(name, "off", W42.READING, int(start.index), str(start.date), int(seed_index),
                                         list(prep.dates), prep.blocks, prep.facts, subs, RN.ARMS[RN.POINT], logs)
    booked = [r for r in logs if str(r.get("law", "")) not in RACE_STAND_ASIDES]
    if len(booked) != len(rows):
        raise CheckpointRefused(f"REFUSED: {len(rows)} formatted trades for {len(booked)} booked race rows")
    for h, r in zip(rows, booked):                     # Q-305b: #8's notes beside each trade, as the race logged them
        if (int(h["day_idx"]), int(h["trade_idx"])) != (int(r["i"]), int(r["j"])):
            raise CheckpointRefused("REFUSED: a formatted trade is not its race row")
        for key, _col in Q304_NOTES:
            h[f"q304_{key}"] = r.get(key)
        for key, _col in TABLE_NOTES:                  # Q-306d: a collect trade's need only (the need-aware exits' apart)
            h[f"table_{key}"] = r.get(key) if (key != "need" or r.get("collect")) else None
    return rows


def full_year(starts: Sequence[Any], need: int | None = None) -> set[int]:
    """Q-305 (#16): the start indices with at least `need` sessions left in the search block (`FULL_YEAR_SESSIONS` by
    default; a start's `horizon` is its sessions left, `survey_reading.starts_of`)."""
    k = FULL_YEAR_SESSIONS if need is None else int(need)
    return {int(s.index) for s in starts if int(s.horizon) >= k}


def journey_files(runner: Any, schedule: Mapping[str, Any], ranked: Sequence[tuple[int, int]],
                  starts: Sequence[Any], name: str, n: int = N_JOURNEYS, *, min_sessions: int | None = None,
                  grid: Sequence[float] = W_GRID) -> tuple[dict[str, str], list[dict]]:
    """The first `n` ranked units with a booked trade whose start has a full year left (Q-305 #16, `full_year` at
    `min_sessions`) as Studio trade logs (`studio_export.build_log`, reconciled) carrying the per-R columns at `grid`
    (#14, `per_r_outcomes`), with their day sets and stand-aside sidecars (#23a): ({file name: text}, [each journey's
    rows, its per-R values and its stand-asides]). The texts carry real opens: write them only through
    `studio_export.write_export`."""
    from extended import studio_export as SE
    from extended import survey_reading as RD

    w = runner.world
    prep = RD.prepared(runner, schedule)
    # Q-305b (E-430): under the regime scale (Q-304 #13) a trade's dollars a tick a contract are a micro's x s_d; the
    # export carries the engine's reference contracts, its dollars as booked, and s_d beside (`scale_map`)
    sc = scale_map(prep)
    day_scale = {} if sc is None else {str(prep.dates[i])[:10]: s for i, s in sc.items()}
    conventions = prep.args.get(Q304_KEY) is not None      # the design's job carries Q-304's conventions
    from extended import three_way_baseline as TB

    table = prep.args.get(TB.TABLE_KEY) is not None         # Q-306d: the design's job carries a solved table
    by_index = {int(s.index): s for s in starts}
    srcs = SE.sources_from_bundle(prep.table.trades, prep.facts, list(prep.dates))
    pos = {d: i for i, d in enumerate(w.dates)}
    ok = full_year(starts, min_sessions)
    wide = widened(runner, schedule, grid)

    def open_at(day: str, bar: int) -> float:
        return float(w.hist.o[pos[str(day)]][int(bar)])

    files: dict[str, str] = {}
    taken: list[dict] = []
    for st_i, ci in ranked:
        if len(taken) >= n:
            break
        if int(st_i) not in ok:
            continue                                     # Q-305 (#16): not a full year left
        st = by_index[int(st_i)]
        raw: list = []
        rows = unit_rows(runner, schedule, st, ci, name, stand_asides=raw)
        if not rows:
            continue
        df = pd.DataFrame(rows)
        check_dates(df["trade_date"].astype(str), "a journey")
        tv = float(w.tick_value)
        log = SE.build_log(df, srcs, open_at, tick_size=0.25, micro_tick_value=tv, scale=sc)
        SE.reconcile(log, df, srcs, open_at, tick_size=0.25, micro_tick_value=tv, scale=sc)
        if conventions:
            log = with_q304(log, rows, sc, tv)
        if table:                                        # Q-306d: the solved table's notes
            log = with_table_notes(log, rows)
        per = per_r_outcomes(runner, schedule, st, ci, rows, wide, grid)
        log = with_per_r(log, per, grid)
        side = stand_aside_rows(raw, wide, prep.dates)
        check_dates(side["date"].astype(str), "a journey's stand-asides")
        base = SE.log_name(name, str(st.date), int(ci))
        files[f"{base}.csv"] = SE.to_csv_text(log)
        jdays = SE.journey_days(w.dates, int(st.index), int(st.horizon))
        files[f"{base}_days.csv"] = (SE.day_set_text(jdays) if sc is None else
                                     SE.day_set_text_scaled(jdays, [day_scale[str(d)] for d in jdays]))
        files[f"{base}{STAND_ASIDES_SUFFIX}"] = side.to_csv(index=False, lineterminator="\n")
        taken.append({"start": int(st.index), "start_date": str(st.date), "seed_index": int(ci), "rows": rows,
                      "per_r": per, "stand_asides": side,
                      "regime_scale": None if sc is None else [float(min(sc[int(r["day_idx"])] for r in rows)),
                                                               float(max(sc[int(r["day_idx"])] for r in rows))]})
    if len(taken) < n:
        raise CheckpointRefused(f"REFUSED: {len(taken)} units with a booked trade and a full year left, fewer "
                                f"than {n}")
    return files, taken


# ------------------------------------------------------------------------------------------------ Q-305 (#14, #23a)


@dataclasses.dataclass(frozen=True)
class Widened:
    """The design's route table walked at every R of a grid, keyed as the engine's facts (block day, index in the day):
    each trade's facts with a kind at every R (`facts`), its walked exit at every R (`exits`, bar-end minutes) and
    its session (`session`)."""

    facts: Mapping[tuple[int, int], Any]
    exits: Mapping[tuple[int, int], Mapping[float, float]]
    session: Mapping[tuple[int, int], str]
    grid: tuple[float, ...]


def widened(runner: Any, schedule: Mapping[str, Any], grid: Sequence[float] = W_GRID) -> Widened:
    """`route_trades` keyed as the prepared job's facts (`survey_route.facts`' keying: the table's order, the index
    within each block day), each fact given a kind at every R of `grid` from the widened table -- refused unless the
    widened row is the fact's own trade (its date, alert, fill and stop) and agrees with every kind the fact carries."""
    from extended import survey_reading as RD

    prep = RD.prepared(runner, schedule)
    trades, aux = route_trades(runner, schedule, grid)
    if len(trades) != len(prep.table.trades):
        raise CheckpointRefused(f"REFUSED: the widened table has {len(trades)} rows, the route's {len(prep.table.trades)}")
    at = {str(d): i for i, d in enumerate(prep.dates)}
    day_n: dict[int, int] = {}
    facts, exits, sess = {}, {}, {}
    g = tuple(float(x) for x in grid)
    for p, r in enumerate(trades.to_dict("records")):
        i = at[str(r["date"])]
        j = day_n.get(i, 0)
        day_n[i] = j + 1
        f = prep.facts.get((i, j))
        if f is None:
            raise CheckpointRefused(f"REFUSED: the widened row {p} has no fact ({i}, {j})")
        if (int(r["decision_slot_minutes"]), int(round(float(r["entry_t"]))), int(r["S"])) != (
                int(f.decision), int(f.entry), int(f.stop_ticks)):
            raise CheckpointRefused(f"REFUSED: the widened row {p} is not the fact ({i}, {j})'s trade")
        kinds = {x: str(r[f"o_{x:g}"]) for x in g}
        for R, k in f.kinds.items():
            if float(R) in kinds and kinds[float(R)] != str(k):
                raise CheckpointRefused(f"REFUSED: the fact ({i}, {j}) walks {k!r} at R {R:g}, the widened row "
                                        f"{kinds[float(R)]!r}")
        facts[(i, j)] = dataclasses.replace(f, kinds={**{float(R): str(k) for R, k in f.kinds.items()}, **kinds})
        exits[(i, j)] = {x: float(r[f"exit_t_{x:g}"]) for x in g}
        sess[(i, j)] = str(aux["session_name"].iloc[p])
    return Widened(facts, exits, sess, g)


def per_r_outcomes(runner: Any, schedule: Mapping[str, Any], start: Any, seed_index: int,
                   rows: Sequence[Mapping[str, Any]], wide: Widened, grid: Sequence[float] = W_GRID
                   ) -> dict[tuple[int, int], dict[str, Any]]:
    """Each booked trade's uncut zero-edge outcome at every R of `grid` (the module docstring): {(day_idx, trade_idx):
    {column: value}} in `studio_export.per_r_columns`' names. The redraw is the engine's (`RaceOver._law`) on a coin
    field built exactly as the run's (`three_way_baseline.simulate`: `CoinLanes(seed, part, history 0, start,
    [seed index], no guard, the arm's twin)`, `_Unit` on the same facts' keys, so every trade's sub and key are the
    run's), lane 0, at the trade's own dollars a tick and fee, an infinite room and no need."""
    import math

    from extended import studio_export as SE
    from extended import survey_reading as RD
    from extended import survey_runner as RN
    from extended import three_way_baseline as TB
    from extended import three_way_journey as J

    w = runner.world
    prep = RD.prepared(runner, schedule)
    seed, part = w.coin()
    arm = RN.ARMS[RN.POINT]
    coins = J.CoinLanes(seed, part, 0, int(start.index), [int(seed_index)], None, arm.twin)
    unit = TB._Unit(wide.facts, prep.blocks, int(start.index), coins, arm)
    race = TB.RaceOver(None, unit, 0, "race", None, None)
    g = [float(x) for x in grid]
    out: dict[tuple[int, int], dict[str, Any]] = {}
    for h in rows:
        i, j = int(h["day_idx"]), int(h["trade_idx"])
        f = wide.facts[(i, j)]
        d, fee = float(h["d"]), float(h["fee"])
        risk = float(f.stop_ticks) * d
        n = int(round(d / float(f.tick_value)))
        e = f.e_ticks * d + fee + float(arm.worse_ticks) * d
        xs = f.xs_ticks * d + float(arm.worse_ticks) * d
        full_loss = (risk + e + xs) / risk
        day = str(prep.dates[i])
        vals: dict[str, Any] = {}
        for R in g:
            lt = {"rr": R, "risk_per_contract": float(f.stop_ticks) * float(f.tick_value), "fee": fee,
                  "contracts": n, "need": None}
            v, info = race._law(i - int(start.index), j, risk, lt, math.inf, [math.inf, 0.0, False], math.nan)
            lab = SE.rr_label(R)
            if not math.isfinite(float(v)):
                vals.update({f"r_net_{lab}": float("nan"), f"mae_r_{lab}": float("nan"), f"t_out_{lab}": "",
                             f"exit_kind_{lab}": ""})
                continue
            code = int(info["exit"])
            kind = EXIT_KIND.get(code)
            if kind is None:
                raise CheckpointRefused(f"REFUSED: the redraw of ({i}, {j}) at R {R:g} exits with code {code!r}")
            r_net = float(v) / risk
            if kind == "flatten":
                x_min = int(f.limit)
            else:
                x_min = min(max(int(round(float(wide.exits[(i, j)][R]))), int(f.entry)), int(f.limit))
            vals.update({f"r_net_{lab}": r_net, f"mae_r_{lab}": max(full_loss, -r_net),
                         f"t_out_{lab}": _ct(day, x_min), f"exit_kind_{lab}": kind})
        out[(i, j)] = vals
    return out


def with_per_r(log: pd.DataFrame, per: Mapping[tuple[int, int], Mapping[str, Any]],
               grid: Sequence[float] = W_GRID) -> pd.DataFrame:
    """The trade log with the per-R columns after its own (`studio_export.per_r_columns`), matched on the log's
    (`h4_day_idx`, `h4_trade_idx`); refused where a trade has none."""
    from extended import studio_export as SE

    cols = SE.per_r_columns(grid)
    keys = list(zip(log["h4_day_idx"].astype(int), log["h4_trade_idx"].astype(int)))
    miss = [k for k in keys if k not in per]
    if miss:
        raise CheckpointRefused(f"REFUSED: {len(miss)} trades carry no per-R outcomes, e.g. {miss[:3]}")
    extra = pd.DataFrame([[per[k][c] for c in cols] for k in keys], columns=cols, index=log.index)
    return pd.concat([log, extra], axis=1)


def scale_map(prep: Any) -> dict[int, float] | None:
    """Q-305b: the prepared job's regime scale (Q-304 #13, `combined_conventions.scale_prepared`) as {block day: s},
    one a block day, each positive; None with the scale off."""
    s = prep.args.get(REGIME_KEY)
    if s is None:
        return None
    arr = np.asarray(s, dtype=float)
    if arr.ndim != 1 or len(arr) != len(prep.dates) or not bool(np.all(np.isfinite(arr) & (arr > 0))):
        raise CheckpointRefused("REFUSED (Q-304 #13): the prepared job's regime scale is not one positive value a "
                                "block day")
    return {i: float(v) for i, v in enumerate(arr)}


def _note_value(v: Any) -> Any:
    if v is None:
        return ""
    if isinstance(v, (bool, np.bool_)):
        return int(bool(v))
    return v


def with_q304(log: pd.DataFrame, rows: Sequence[Mapping[str, Any]], scale: Mapping[int, float] | None,
              micro_tick_value: float) -> pd.DataFrame:
    """Q-305b: the trade log with `studio_export.Q304_COLUMNS` after its own: each trade's regime scale (1 with it off),
    its dollars a tick a contract (`micro_tick_value` x s, the engine's: `h4_d / contracts`, checked), and #8's notes
    from its race row (`unit_rows`' `q304_*`; blank where none), matched on (`h4_day_idx`, `h4_trade_idx`)."""
    from extended import studio_export as SE

    by = {(int(h["day_idx"]), int(h["trade_idx"])): h for h in rows}
    keys = list(zip(log["h4_day_idx"].astype(int), log["h4_trade_idx"].astype(int)))
    miss = [k for k in keys if k not in by]
    if miss:
        raise CheckpointRefused(f"REFUSED: {len(miss)} trades have no race row, e.g. {miss[:3]}")
    out = []
    for k, d, n in zip(keys, log["h4_d"].astype(float), log["contracts"].astype(int)):
        s = 1.0 if scale is None else float(scale[k[0]])
        ctv = float(micro_tick_value) * s
        if abs(n * ctv - d) > 1e-9 * max(1.0, abs(d)):
            raise CheckpointRefused(f"REFUSED (Q-304 #13): trade {k}: {n} contracts at {ctv!r} a tick is not its "
                                    f"position's dollars a tick {d!r}")
        h = by[k]
        out.append([s, ctv] + [_note_value(h.get(f"q304_{key}")) for key, _ in Q304_NOTES])
    cols = list(SE.Q304_COLUMNS)
    if cols != ["h4_regime_scale", "h4_contract_tick_value"] + [c for _, c in Q304_NOTES]:
        raise CheckpointRefused("REFUSED: the export's Q-304 columns are not the race's notes in order")
    extra = pd.DataFrame(out, columns=cols, index=log.index)
    return pd.concat([log, extra], axis=1)


def with_table_notes(log: pd.DataFrame, rows: Sequence[Mapping[str, Any]]) -> pd.DataFrame:
    """Q-306d: the trade log with `studio_export.TABLE_COLUMNS` after its own: each trade's table notes from its race
    row (`unit_rows`' `table_*`; blank where none), matched on (`h4_day_idx`, `h4_trade_idx`)."""
    from extended import studio_export as SE

    by = {(int(h["day_idx"]), int(h["trade_idx"])): h for h in rows}
    keys = list(zip(log["h4_day_idx"].astype(int), log["h4_trade_idx"].astype(int)))
    miss = [k for k in keys if k not in by]
    if miss:
        raise CheckpointRefused(f"REFUSED: {len(miss)} trades have no race row, e.g. {miss[:3]}")
    cols = list(SE.TABLE_COLUMNS)
    if cols != [c for _, c in TABLE_NOTES]:
        raise CheckpointRefused("REFUSED: the export's table columns are not the race's notes in order")
    out = [[_note_value(by[k].get(f"table_{key}")) for key, _ in TABLE_NOTES] for k in keys]
    return pd.concat([log, pd.DataFrame(out, columns=cols, index=log.index)], axis=1)


def stand_aside_rows(raw: Sequence[Mapping[str, Any]], wide: Widened, dates: Sequence[str]) -> pd.DataFrame:
    """The journey's stand-aside sidecar (`STAND_ASIDE_COLUMNS`), in time order: each raw record's date, session,
    alert (Chicago), account (`kind-index`) and reason."""
    rows = []
    for e in raw:
        i, j = int(e["i"]), int(e["j"])
        f = wide.facts.get((i, j))
        if f is None:
            raise CheckpointRefused(f"REFUSED: a stand-aside on ({i}, {j}) has no fact")
        a = e.get("acct")
        acct = f"{a[0]}-{int(a[1])}" if isinstance(a, (tuple, list)) and len(a) == 2 else str(a)
        day = str(dates[i])
        rows.append({"date": day, "session": wide.session[(i, j)], "signal_time": _ct(day, int(f.decision)),
                     "account": acct, "reason": str(e["reason"]), "h4_day_idx": i, "h4_trade_idx": j})
    out = pd.DataFrame(rows, columns=list(STAND_ASIDE_COLUMNS))
    return out.sort_values(["h4_day_idx", "signal_time", "h4_trade_idx", "account"], kind="stable").reset_index(drop=True)


#: Q-305b: the export folder's own manifest (beside the README): its design's cell id, the regime scale's state and
#: every file's sha256 -- the audit refuses a reading of another cell against it (`checkpoint_audit.reading_cell_problem`)
EXPORT_MANIFEST = "export_manifest.json"


def export_manifest(cell_id: str, name: str, size: str, files: Mapping[str, str],
                    journeys: Sequence[Mapping[str, Any]], *, regime: bool, conventions: bool) -> str:
    """The export's manifest text (JSON): the cell, the file stem, the size, the regime scale -- on or off, its per-trade
    columns and the day set's column, each journey's least and greatest trade scale -- and each file's sha256."""
    import hashlib
    import json

    from extended import studio_export as SE

    man = {"task": "Q-305b", "cell": str(cell_id), "export_name": str(name), "size": str(size),
           "conventions": bool(conventions),
           "regime_scale": {"on": bool(regime),
                            "per_trade_columns": ["h4_regime_scale", "h4_contract_tick_value"] if conventions else [],
                            "day_set_column": SE.DAY_SCALE_COLUMN if regime else None,
                            "contracts": ("reference contracts: a micro's dollars a tick times the session's scale "
                                          "each (Q-304 #13); the Studio's risk a contract is dollars_risked / "
                                          "contracts") if regime else "real micros",
                            "journeys": [{"start_date": j["start_date"], "seed_index": j["seed_index"],
                                          "trade_scale_min_max": j.get("regime_scale")} for j in journeys]},
           "files": {k: hashlib.sha256(v.encode("utf-8")).hexdigest() for k, v in sorted(files.items())}}
    return json.dumps(man, indent=1) + "\n"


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
           "check_export_names", "FULL_YEAR_SESSIONS", "STAND_ASIDE_COLUMNS", "STAND_ASIDES_SUFFIX",
           "RACE_STAND_ASIDES", "EXIT_KIND", "full_year", "Widened", "widened", "per_r_outcomes", "with_per_r",
           "stand_aside_rows", "Q304_NOTES", "TABLE_NOTES", "with_table_notes", "UNBOOKED_CONVENTION_LAWS", "Q304_KEY", "scale_map", "with_q304", "EXPORT_MANIFEST",
           "export_manifest", "SIGNALS_MANIFEST", "signals_only", "signals_text", "signals_manifest"]
