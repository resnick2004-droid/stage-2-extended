"""Q-257: the four H4-B baselines' sample journeys as trade logs for the operator's Campaign Studio -- exploratory, a
report to look at; it decides nothing and is cited nowhere (E-289's hold).

**What it writes.** For one baseline (naive coin, P-14, P-15, P-16), three journeys of H4-B's deciding arm (`off`, the
martingale race on the firm path), each as a trade log in the Studio's upload format, with its own day set; the
pinned search-year day set; a settings note (the account policy H4-B ran); a plain-words summary of the baseline's
measured journey figures, computed from H4-B's readings files. Everything goes to one folder OUTSIDE every git tree and
OneDrive (`guard_out_dir`), because the logs carry licensed NQ prices -- the real open of each trade's fill bar --
by design, for the operator's own app. Nothing here prints a price.

**The Studio's format** (its `README.md`, "Trade-log columns" and the upload steps; its importer
`studio/logs.py::import_log`, which validates with Stage 2's `propedge.outcomes.tradelog.validate_tradelog`): the
canonical columns `CANONICAL` in that order, then `dollars_risked` (the Studio keeps a given one, else recomputes it),
`signal_time` (the Studio's duplicate key and chart read it), and this export's own `h4_*` columns, which the Studio
keeps and ignores (none matches its per-R patterns `r_net_<R>`, `mae_r_<R>`, `t_out_<R>`, `exit_kind_<R>`). No `mae`:
a race outcome has no path, so the Studio settles a trade that risks more than the room pessimistically and labels the
run a lower bound. The day set is a CSV with one `date` column.

**One trade.** From its H4-B trades row (`scripts/h4_rebaseline.py::_format_sampled_trade_rows`; ticks and times only)
and its schedule (`TradeSource`, from the bundle H4-B built: the side, the alert, the fill bar, the stop, the time
limit):

* **times** on Stage 2's clock (`extended/walker.py`'s docstring: a day's bar index is the bar's END minute after
  17:00 CT of the evening the session starts): the entry at the fill bar's open, `fill_bar - 1` minutes after that
  17:00 (the evening is the calendar day before the session's date -- Topstep's trading day, 8284197); `signal_time`
  the alert minute (`decision`, the signal bar's close); the exit at the end of the bar the engine holds the position
  to (`exit_bar_at_R`, H4-B's own hold for its overlap rule, kept within the fill bar and the time limit) -- the race
  draws the outcome, not its time -- except a time exit, at the time limit, and a fill failure, at the fill bar's end;
* **prices**: the entry is the fill bar's real open (the walker's market fill, `o[fill_bar]`, the price H4-B's mirror
  walks use; the entry's tick is a cost, as Stage 2 charges it); the stop is the entry less the trade's stop distance
  (`stop_ticks`) by side, the target the entry plus the race's `G` (the need-capped target where the need capped it,
  so it may sit off the tick grid); the exit at the level the coin chose: `G` on a target, `L_ticks` against on a stop
  (equal to the stop, or nearer where the room to the floor bound it: exit kind `floor`), the entry on a breakeven, and
  on a time exit the walk's level read back from the booked net, `(out + e_cost + xf_cost) / d` ticks; a fill failure
  exits at its entry, gross zero, net `-room` (the engine fails the account at the fill);
* **size and dollars as the engine booked them**: `d` dollars a tick for the position, so `d / 0.50` micro-equivalents
  (MNQ, $2 a point; the engine's mix of NQ and MNQ at the same dollars, its fee as booked); `pnl_gross` the gross ticks
  times `d`; `pnl_net` is the H4-B row's `out`, exactly; `dollars_risked` the stop distance times `d`. A flatten past
  the floor is booked by the engine at the floor (`max(out, -room)`); the log keeps `out` and `h4_room` beside it.
* **exit reasons**: `target`; `stop` (a full stop); `other` for a floor-bound loss, a breakeven and a fill failure;
  `flatten` for every time exit (`h4_exit` says `flatten` at the session's flatten bar, `time` at an earlier limit --
  a news window, an early close).

`reconcile` re-derives every exported field from the H4-B row, the schedule and the opens -- not from `build_log` --
and refuses any mismatch (same day, trade index, exit kind, net dollars, side, prices, contracts, times).

**The draw** (`draw_journeys`, declared here and in the brief's row): among the (start, seed index) units of the
deciding arm present in the given trades files -- H4-B writes the full taken-trade log of its 1 % audit sample of
units (`h4_audit.is_sampled_unit`), so every present unit is a complete journey -- rank each by the sha256 of
`"<DRAW_SEED>|<baseline>|<start>|<seed index>"` (hex, ascending) and take the first `N_JOURNEYS`. The draw does not
depend on the order the keys arrive in; a unit with no taken trade is not in the file and cannot be drawn; a file
added later changes the draw only where one of its units ranks above a drawn one.
"""
from __future__ import annotations

import dataclasses
import hashlib
import io
import json
import math
import re
from dataclasses import dataclass
from datetime import date, datetime, timedelta
from pathlib import Path
from typing import Any, Callable, Iterable, Mapping, Sequence

import numpy as np
import pandas as pd

#: the journey draw's seed: one role (this export's draw of three journeys a baseline), used nowhere else; a hash
#: salt, not a generator's seed (Q-257, 2026-12-03)
DRAW_SEED = 20261203257
N_JOURNEYS = 3
#: H4-B's deciding arm and its reading tag (`scripts/h4_rebaseline.py` ARM_SPECS; `extended/wave42.py` READING)
ARM = "off"
READING = "martingale_outcome"
SYMBOL = "MNQ"
MARKET = "NQ"
CHICAGO = "America/Chicago"
SEARCH_FIRST = "2020-01-02"
SEARCH_LAST = "2023-12-29"
HELD_OUT_FIRST = "2024-01-02"
#: the bar ending 15:08 CT: H4-B's time limit at the session's flatten (`extended/walker.py` FLAT_ENTRY)
FLAT_ENTRY = 1328

#: Stage 2's canonical trade-log columns, in order (`propedge/outcomes/tradelog.py` SCHEMA; the Studio's README)
CANONICAL: tuple[str, ...] = ("timestamp_in", "timestamp_out", "symbol", "side", "entry_price", "exit_price", "stop",
                              "target", "contracts", "pnl_gross", "pnl_net", "exit_reason")
OPTIONAL: tuple[str, ...] = ("dollars_risked", "signal_time")
EXTRA: tuple[str, ...] = ("h4_baseline", "h4_start", "h4_start_date", "h4_seed_index", "h4_day_idx", "h4_trade_date",
                          "h4_trade_idx", "h4_acct", "h4_law", "h4_exit_code", "h4_exit", "h4_R", "h4_G_ticks",
                          "h4_L_ticks", "h4_stop_ticks", "h4_room", "h4_d")
COLUMNS: tuple[str, ...] = CANONICAL + OPTIONAL + EXTRA
#: Q-305b (E-430): the checkpoint export's own block under Q-304's conventions, after `COLUMNS` and before the per-R
#: columns, all of it or none (`check_columns`): the trade's regime scale s (#13; 1 with the scale off) and its dollars
#: a tick a contract (a micro's times s: `contracts` are the engine's reference contracts, `dollars_risked` the stop
#: times `h4_d`, so the Studio's risk a contract -- `dollars_risked / contracts`, Stage 2's `day_blocks` -- is the
#: engine's scaled one), and #8's notes as the engine's race logged them (`combined_conventions.PlaceableRace`):
#: the whole-tick target and floor-cut level, the room the barrier was placed at, the need asked and its kind, the
#: contracts asked before the cost-floor scaling, whether it scaled, the declared corner. Blank where the race wrote none.
Q304_COLUMNS: tuple[str, ...] = ("h4_regime_scale", "h4_contract_tick_value", "h4_G_whole", "h4_L_whole",
                                 "h4_room_placed", "h4_need_asked", "h4_need_kind", "h4_contracts_asked",
                                 "h4_need_scaled", "h4_min_target_corner")
#: Q-306d: a solved state table's notes as the race logged them (`three_way_baseline.TableMode`; under `--table` only,
#: all of them or none, after `Q304_COLUMNS`): a room-sized trade's stop-side cost a micro -- the solve's (sized on,
#: B-1) and the engine's beside -- and the engine's own count before the solve's room sizing; a collect trade's flag,
#: its shortfall and its target side's cost -- the solve's (the target placed on) and the engine's (the P&L's); the
#: solve's rung and tier the costs were read at. Blank where none.
TABLE_COLUMNS: tuple[str, ...] = ("h4_table_unit_cost", "h4_table_unit_cost_engine", "h4_table_contracts_engine",
                                  "h4_table_collect", "h4_table_need", "h4_table_collect_ct",
                                  "h4_table_collect_ct_engine", "h4_table_rung", "h4_table_tier")
#: the Studio's per-R column patterns (`studio/logs.py` RR_COL, EXIT_COL): an export column must match none
STUDIO_RESERVED = (re.compile(r"^(r_net|mae_r)_(\d+(?:\.\d+)?)$"), re.compile(r"^(t_out|exit_kind)_(\d+(?:\.\d+)?)$"))

#: the H4-B trades columns this export reads (`scripts/h4_rebaseline.py` TRADE_LOG_COLS)
ROW_STR = ("baseline", "arm", "reading", "start_date", "trade_date", "acct_kind", "underlying", "law")
ROW_NUM = ("start", "seed_index", "day_idx", "trade_idx", "acct_index", "decision", "fill_bar", "exit_bar_at_R",
           "time_limit", "stop_ticks", "R", "G", "L_ticks", "room", "d", "fee", "e_cost", "xt_cost", "xs_cost",
           "xf_cost", "exit_code", "out")
ROW_COLS = ROW_STR + ROW_NUM
#: the laws a taken deciding-arm trade is booked by (`extended/three_way_baseline.py` RaceOver._law) and their codes
LAW_CODES: dict[str, frozenset] = {"race": frozenset({1, -1}), "walk": frozenset({1, -1, 0}),
                                   "move": frozenset({1, -1, 0, 3}), "fill_fail": frozenset()}
EPS = 1e-9


class ExportRefused(RuntimeError):
    """The export refuses: nothing is written."""


@dataclass(frozen=True)
class TradeSource:
    """One schedule trade as the bundle H4-B built holds it (`TradeFacts` and the schedule's side)."""

    date: str
    side: int              # +1 long, -1 short
    decision: int          # the alert minute (bar-end clock)
    entry: int             # the fill bar (its END minute; the fill at its open)
    stop_ticks: int
    limit: int             # the time limit (the flatten bar, a news window, an early close)


# --------------------------------------------------------------------------------------------------- the clock


def _evening(trade_date: str) -> datetime:
    """17:00 CT the calendar day before the session's date (Topstep's trading day, 8284197)."""
    return datetime.fromisoformat(str(trade_date)) - timedelta(days=1) + timedelta(hours=17)


def clock(trade_date: str, minute: int) -> pd.Timestamp:
    """The wall time `minute` minutes after the session's 17:00 CT start, in Chicago (no session spans a DST change:
    the change is at 02:00 on a Sunday, when the market is shut)."""
    return pd.Timestamp(_evening(trade_date) + timedelta(minutes=int(minute))).tz_localize(CHICAGO)


def _ct(x: Any) -> pd.Timestamp:
    t = pd.Timestamp(x)
    return t.tz_localize(CHICAGO) if t.tzinfo is None else t.tz_convert(CHICAGO)


def trading_days(values: Iterable[Any]) -> list[str]:
    """Topstep's trading day of each timestamp (at or after 17:00 CT the next day's; a weekend date Monday's)."""
    out = []
    for x in values:
        t = _ct(x)
        d = t.date() + timedelta(days=1 if t.hour >= 17 else 0)
        d += timedelta(days={5: 2, 6: 1}.get(d.weekday(), 0))
        out.append(d.isoformat())
    return out


# ------------------------------------------------------------------------------------------------ one trade


def _num(x: Any) -> float:
    try:
        v = float(x)
    except (TypeError, ValueError):
        return float("nan")
    return v


def _exit_of(law: str, code: float, L: float, stop: int, limit: int) -> tuple[str, str]:
    """(h4_exit, exit_reason) of a booked trade."""
    if law == "fill_fail":
        return "fill_fail", "other"
    if law not in LAW_CODES:
        raise ExportRefused(f"REFUSED: law {law!r} is not a taken deciding-arm trade's ({sorted(LAW_CODES)})")
    if not math.isfinite(code) or int(code) != code or int(code) not in LAW_CODES[law]:
        raise ExportRefused(f"REFUSED: exit code {code!r} is not one law {law!r} books")
    c = int(code)
    if c == 1:
        return "target", "target"
    if c == -1:
        if not math.isfinite(L) or L <= 0 or L > stop + EPS:
            raise ExportRefused(f"REFUSED: a stop-side exit with L_ticks {L!r} against a stop of {stop} ticks")
        return ("stop", "stop") if abs(L - stop) <= EPS else ("floor", "other")
    if c == 3:
        return "breakeven", "other"
    return ("flatten" if int(limit) >= FLAT_ENTRY else "time"), "flatten"


def _check_row_kind(h: Mapping[str, Any]) -> None:
    if str(h["arm"]) != ARM or str(h["reading"]) != READING:
        raise ExportRefused(f"REFUSED: a row of arm {h['arm']!r} / reading {h['reading']!r}; the export reads "
                            f"H4-B's deciding arm {ARM!r} ({READING}) only")
    if str(h["underlying"]) != MARKET:
        raise ExportRefused(f"REFUSED: a trade on {h['underlying']!r}; the export prices {MARKET} only")


def _contracts(d: float, micro_tick_value: float) -> int:
    n = float(d) / float(micro_tick_value)
    if not math.isfinite(n) or abs(n - round(n)) > 1e-6 or round(n) < 1:
        raise ExportRefused(f"REFUSED: d = {d!r} dollars a tick is not a whole number of micro-equivalents "
                            f"({micro_tick_value} a tick)")
    return int(round(n))


def _scale_of(scale: Mapping[int, float] | None, day_idx: int) -> float:
    """Q-305b: the regime scale of block day `day_idx` (1 without a scale), refused unless positive and finite."""
    if scale is None:
        return 1.0
    if int(day_idx) not in scale:
        raise ExportRefused(f"REFUSED (Q-304 #13): no regime scale for the block day {day_idx}")
    s = float(scale[int(day_idx)])
    if not (math.isfinite(s) and s > 0):
        raise ExportRefused(f"REFUSED (Q-304 #13): the block day {day_idx}'s regime scale {s!r} is not positive")
    return s


def build_log(rows: pd.DataFrame, sources: Mapping[tuple[int, int], TradeSource], open_at: Callable[[str, int], float],
              *, tick_size: float, micro_tick_value: float, symbol: str = SYMBOL,
              scale: Mapping[int, float] | None = None) -> pd.DataFrame:
    """One journey's H4-B trades rows as a Studio trade log (the module's docstring), in entry order.

    Q-305b (`scale`, {block day: s}, Q-304 #13): the engine's dollars a tick a contract on that day are a micro's
    times s, so a position of `d` dollars a tick is `d / (micro x s)` reference contracts -- a whole count, at or under
    the engine's cap -- and its dollars (`pnl_gross`, `pnl_net`, `dollars_risked`) are the engine's as booked; the
    prices stay the market's (ticks of `tick_size`). The Studio replays it exactly: its risk a contract is
    `dollars_risked / contracts` (Stage 2's `day_blocks`), the engine's scaled one."""
    out = []
    seen: set[tuple[int, int]] = set()
    for h in rows.to_dict("records"):
        _check_row_kind(h)
        key = (int(h["day_idx"]), int(h["trade_idx"]))
        if key in seen:
            raise ExportRefused(f"REFUSED: the trade {key} appears twice in one journey")
        seen.add(key)
        s = sources.get(key)
        if s is None:
            raise ExportRefused(f"REFUSED: the rebuilt schedule has no trade {key}")
        logged = (str(h["trade_date"]), int(h["fill_bar"]), int(h["stop_ticks"]), int(h["time_limit"]),
                  int(h["decision"]))
        if logged != (s.date, s.entry, s.stop_ticks, s.limit, s.decision):
            raise ExportRefused(f"REFUSED: trade {key}: H4-B logged (date, fill bar, stop, limit, alert) {logged}, the "
                                f"rebuilt schedule holds {(s.date, s.entry, s.stop_ticks, s.limit, s.decision)}")
        law, code = str(h["law"]), _num(h["exit_code"])
        L, G, d = _num(h["L_ticks"]), _num(h["G"]), float(h["d"])
        kind, reason = _exit_of(law, code, L, s.stop_ticks, s.limit)
        n = _contracts(d, micro_tick_value * _scale_of(scale, key[0]))
        entry = float(open_at(s.date, s.entry))
        if not math.isfinite(entry):
            raise ExportRefused(f"REFUSED: no open at trade {key}'s fill bar")
        if kind == "target":
            g = G
        elif kind in ("stop", "floor"):
            g = -L
        elif kind in ("breakeven", "fill_fail"):
            g = 0.0
        else:
            g = (float(h["out"]) + float(h["e_cost"]) + float(h["xf_cost"])) / d
        side = int(s.side)
        if side not in (1, -1):
            raise ExportRefused(f"REFUSED: trade {key} has side {side!r}")
        if kind in ("flatten", "time"):
            x_min = s.limit
        elif kind == "fill_fail":
            x_min = s.entry
        else:
            xb = _num(h["exit_bar_at_R"])
            if not math.isfinite(xb):
                raise ExportRefused(f"REFUSED: trade {key} has no exit bar")
            x_min = min(max(int(round(xb)), s.entry), s.limit)
        out.append({
            "timestamp_in": clock(s.date, s.entry - 1).isoformat(),
            "timestamp_out": clock(s.date, x_min).isoformat(),
            "symbol": symbol,
            "side": "long" if side > 0 else "short",
            "entry_price": entry,
            "exit_price": entry + side * g * tick_size,
            "stop": entry - side * s.stop_ticks * tick_size,
            "target": entry + side * G * tick_size,
            "contracts": n,
            "pnl_gross": g * d,
            "pnl_net": float(h["out"]),
            "exit_reason": reason,
            "dollars_risked": s.stop_ticks * d,
            "signal_time": clock(s.date, s.decision).isoformat(),
            "h4_baseline": str(h["baseline"]), "h4_start": int(h["start"]), "h4_start_date": str(h["start_date"]),
            "h4_seed_index": int(h["seed_index"]), "h4_day_idx": key[0], "h4_trade_date": s.date,
            "h4_trade_idx": key[1], "h4_acct": f"{h['acct_kind']}-{int(h['acct_index'])}", "h4_law": law,
            "h4_exit_code": "" if not math.isfinite(code) else int(code), "h4_exit": kind, "h4_R": float(h["R"]),
            "h4_G_ticks": G, "h4_L_ticks": L, "h4_stop_ticks": s.stop_ticks, "h4_room": float(h["room"]), "h4_d": d,
        })
    if not out:
        raise ExportRefused("REFUSED: a journey without a trade")
    log = pd.DataFrame(out, columns=list(COLUMNS))
    order = pd.to_datetime(log["timestamp_in"], utc=True)
    log = log.assign(_t=order).sort_values(["_t", "h4_day_idx", "h4_trade_idx"], kind="stable")
    return log.drop(columns="_t").reset_index(drop=True)


def reconcile(log: pd.DataFrame, rows: pd.DataFrame, sources: Mapping[tuple[int, int], TradeSource],
              open_at: Callable[[str, int], float], *, tick_size: float, micro_tick_value: float,
              scale: Mapping[int, float] | None = None) -> int:
    """Every exported trade against its H4-B row, re-derived from the row, the schedule and the opens (not from
    `build_log`); refuses on the first problems found. Returns the number of trades checked. `scale` (Q-305b): the
    block days' regime scale, as `build_log` took it (the contracts are then reference contracts at a micro x s)."""
    check_columns(list(log.columns))
    probs: list[str] = []
    lk = [(int(a), int(b)) for a, b in zip(log["h4_day_idx"], log["h4_trade_idx"])]
    hk = [(int(a), int(b)) for a, b in zip(rows["day_idx"], rows["trade_idx"])]
    if len(set(lk)) != len(lk) or len(set(hk)) != len(hk):
        raise ExportRefused("REFUSED (reconcile): a trade appears twice")
    if set(lk) != set(hk):
        raise ExportRefused(f"REFUSED (reconcile): exported trades {sorted(set(lk) - set(hk))[:3]} not in H4-B's rows, "
                            f"H4-B's {sorted(set(hk) - set(lk))[:3]} not exported")
    t_in_all = [_ct(x) for x in log["timestamp_in"]]
    if any(b < a for a, b in zip(t_in_all, t_in_all[1:])):
        probs.append("the log is not in entry order")
    by = {k: r for k, r in zip(lk, log.to_dict("records"))}
    for h in rows.to_dict("records"):
        k = (int(h["day_idx"]), int(h["trade_idx"]))
        r, s = by[k], sources.get(k)
        p = []
        if s is None:
            probs.append(f"{k}: no schedule trade")
            continue
        day, fb, lim, S, d = str(h["trade_date"]), int(h["fill_bar"]), int(h["time_limit"]), int(h["stop_ticks"]), float(h["d"])
        if (s.date, s.entry, s.limit, s.stop_ticks) != (day, fb, lim, S):
            p.append("the schedule's day / fill bar / limit / stop differ from H4-B's row")
        ev = datetime.fromisoformat(day) - timedelta(days=1) + timedelta(hours=17)
        t_in, t_out = _ct(r["timestamp_in"]), _ct(r["timestamp_out"])
        if t_in != pd.Timestamp(ev + timedelta(minutes=fb - 1)).tz_localize(CHICAGO):
            p.append("entry time is not the fill bar's open")
        if trading_days([t_in])[0] != day or str(r["h4_trade_date"]) != day:
            p.append("not on the H4-B row's trading day")
        if not (t_in <= t_out <= pd.Timestamp(ev + timedelta(minutes=lim)).tz_localize(CHICAGO)):
            p.append("exit time outside the fill bar .. the time limit")
        sd = 1 if s.side > 0 else -1
        if str(r["side"]) != ("long" if sd > 0 else "short"):
            p.append("side")
        e = float(open_at(day, fb))
        if float(r["entry_price"]) != e:
            p.append("entry price is not the fill bar's open")
        sc = float(scale[k[0]]) if scale is not None and k[0] in scale else (1.0 if scale is None else float("nan"))
        if not abs(int(r["contracts"]) * float(micro_tick_value) * sc - d) <= 1e-9 * max(1.0, abs(d)):
            p.append("contracts")
        if abs(float(r["stop"]) - (e - sd * S * tick_size)) > EPS:
            p.append("stop level")
        G, L = _num(h["G"]), _num(h["L_ticks"])
        if abs(float(r["target"]) - (e + sd * G * tick_size)) > EPS:
            p.append("target level")
        if abs(float(r["dollars_risked"]) - S * d) > 1e-6:
            p.append("dollars risked")
        if float(r["pnl_net"]) != float(h["out"]):
            p.append("net dollars differ from H4-B's out")
        # the exit kind, re-derived
        law, code = str(h["law"]), _num(h["exit_code"])
        if law == "fill_fail":
            want = ("fill_fail", "other")
        elif law in LAW_CODES and math.isfinite(code) and int(code) in LAW_CODES[law]:
            want = {1: ("target", "target"), 3: ("breakeven", "other"),
                    0: (("flatten" if lim >= FLAT_ENTRY else "time"), "flatten"),
                    -1: (("stop", "stop") if abs(L - S) <= EPS else ("floor", "other"))}[int(code)]
        else:
            want = ("?", "?")
        if (str(r["h4_exit"]), str(r["exit_reason"])) != want:
            p.append(f"exit kind {(r['h4_exit'], r['exit_reason'])} != {want}")
        g = (float(r["exit_price"]) - float(r["entry_price"])) * sd / tick_size
        if abs(float(r["pnl_gross"]) - g * d) > 1e-6:
            p.append("gross dollars differ from the exit price")
        kind = want[0]
        cost = {"target": "xt_cost", "stop": "xs_cost", "floor": "xs_cost", "breakeven": "xs_cost",
                "flatten": "xf_cost", "time": "xf_cost"}.get(kind)
        if kind == "target" and abs(g - G) > 1e-6:
            p.append("a target exit away from G")
        if kind in ("stop", "floor") and abs(g + L) > 1e-6:
            p.append("a stop-side exit away from L")
        if kind in ("breakeven", "fill_fail") and abs(g) > 1e-9:
            p.append("a breakeven or fill failure away from the entry")
        if kind == "fill_fail" and float(r["pnl_net"]) != -float(h["room"]):
            p.append("a fill failure not booked at -room")
        if kind in ("flatten", "time") and not (-L - 1e-6 <= g <= G + 1e-6):
            p.append("a time exit outside the barriers")
        if kind in ("flatten", "time") and t_out != pd.Timestamp(ev + timedelta(minutes=lim)).tz_localize(CHICAGO):
            p.append("a time exit not at the time limit")
        if cost is not None:
            want_cost = float(h["e_cost"]) + float(h[cost])
            if abs((float(r["pnl_gross"]) - float(r["pnl_net"])) - want_cost) > 1e-6:
                p.append("gross less net is not the entry and exit costs")
        ident = (int(r["h4_start"]), int(r["h4_seed_index"]), str(r["h4_law"]))
        if ident != (int(h["start"]), int(h["seed_index"]), law):
            p.append("identity columns")
        if p:
            probs.append(f"{k}: " + "; ".join(p))
    if probs:
        raise ExportRefused(f"REFUSED (reconcile): {len(probs)} problems, e.g. {probs[:3]}")
    return len(hk)


#: Q-305 (#14): the Studio's per-R columns a checkpoint journey carries, in this order for each R
PER_R_PREFIXES = ("r_net", "mae_r", "t_out", "exit_kind")
#: the Studio's exit kinds (`studio/logs.py` EXIT_KINDS)
PER_R_KINDS = ("stop", "target", "breakeven", "flatten")


def rr_label(r: float) -> str:
    """An R in a per-R column's name, as the Studio writes it (`f"{rr:g}"`, `studio/logs.py`)."""
    return f"{float(r):g}"


def per_r_columns(grid: Sequence[float]) -> list[str]:
    """Q-305 (#14): the per-R columns for the R grid `grid` (ascending, no repeat): for each R, `r_net_<R>`,
    `mae_r_<R>`, `t_out_<R>`, `exit_kind_<R>` (the Studio's `RR_COL` and `EXIT_COL` pairs, both of each)."""
    g = [float(x) for x in grid]
    if not g or g != sorted(set(g)) or any(not (math.isfinite(x) and x > 0) for x in g):
        raise ExportRefused(f"REFUSED: the per-R grid is positive, ascending and without a repeat, got {list(grid)}")
    return [f"{p}_{rr_label(x)}" for x in g for p in PER_R_PREFIXES]


def per_r_grid(cols: Sequence[str]) -> list[float]:
    """The R grid a log's per-R columns name (from its `r_net_<R>` columns, in their order)."""
    return [float(m.group(2)) for m in (STUDIO_RESERVED[0].match(str(c)) for c in cols)
            if m is not None and m.group(1) == "r_net"]


def check_columns(cols: Sequence[str]) -> None:
    """The export's columns are exactly `COLUMNS` -- Stage 2's canonical ones first, in order; none the Studio reads as
    a per-R outcome -- or (Q-305, #14) `COLUMNS` followed by exactly `per_r_columns` of the grid its `r_net_<R>`
    columns name: every R with all four of its columns, nothing else the Studio reads as a per-R column. Q-305b:
    `Q304_COLUMNS` may stand, whole and in order, between `COLUMNS` and the per-R columns; Q-306d: `TABLE_COLUMNS`,
    whole and in order, after them."""
    cols = [str(c) for c in cols]
    head, tail = cols[: len(COLUMNS)], cols[len(COLUMNS):]
    if tail[: len(Q304_COLUMNS)] == list(Q304_COLUMNS):
        tail = tail[len(Q304_COLUMNS):]
    if tail[: len(TABLE_COLUMNS)] == list(TABLE_COLUMNS):
        tail = tail[len(TABLE_COLUMNS):]
    bad = [c for c in head if any(p.match(c) for p in STUDIO_RESERVED)]
    ok = not bad and head == list(COLUMNS)
    if ok and tail:
        try:
            ok = tail == per_r_columns(per_r_grid(tail))
        except ExportRefused:
            ok = False
    if not ok:
        raise ExportRefused(f"REFUSED: the columns are not the Studio's canonical order and this export's own, with "
                            f"the per-R columns only as a whole grid after them (reserved names {bad})")


# --------------------------------------------------------------------------------------------- reading and writing


def to_csv_text(log: pd.DataFrame) -> str:
    check_columns(list(log.columns))
    return log.to_csv(index=False, lineterminator="\n")


def read_log_text(text: str) -> pd.DataFrame:
    """An exported log as the Studio's importer reads it (offset-aware strings through UTC into Chicago), its floats
    read back exactly."""
    df = pd.read_csv(io.StringIO(text), float_precision="round_trip")
    for c in ("timestamp_in", "timestamp_out"):
        df[c] = pd.to_datetime(df[c], utc=True).dt.tz_convert(CHICAGO)
    return df


def day_set_text(dates: Sequence[str]) -> str:
    return "date\n" + "".join(f"{d}\n" for d in dates)


#: Q-305b: the day set's second column under the regime scale (the Studio reads the `date` column only,
#: `studio/logs.py` `read_sessions`)
DAY_SCALE_COLUMN = "regime_scale"


def day_set_text_scaled(dates: Sequence[str], scales: Sequence[float]) -> str:
    """Q-305b: the day set with each session's regime scale beside its date (Q-304 #13; the audit reads the crumb and
    out-of-room thresholds at the session's scale from it), each written at full precision (`repr`)."""
    if len(dates) != len(scales):
        raise ExportRefused("REFUSED: one regime scale a session of the day set")
    bad = [d for d, s in zip(dates, scales) if not (math.isfinite(float(s)) and float(s) > 0)]
    if bad:
        raise ExportRefused(f"REFUSED (Q-304 #13): a session's regime scale is not positive ({bad[0]})")
    return f"date,{DAY_SCALE_COLUMN}\n" + "".join(f"{d},{float(s)!r}\n" for d, s in zip(dates, scales))


def read_day_set(path: Path | str) -> tuple[list[str], dict[str, float] | None]:
    """A day set's dates and, when it carries them (Q-305b), each session's regime scale."""
    df = pd.read_csv(path, dtype={"date": str}, float_precision="round_trip")
    days = [str(x)[:10] for x in df["date"]]
    if DAY_SCALE_COLUMN not in df.columns:
        return days, None
    return days, {d: float(s) for d, s in zip(days, df[DAY_SCALE_COLUMN])}


def journey_days(dates: Sequence[str], start: int, horizon: int) -> list[str]:
    """The journey's sessions: from its start day, min(horizon, sessions left) of them (H4-B's `obs`)."""
    return list(dates[int(start): int(start) + min(int(horizon), len(dates) - int(start))])


def log_name(baseline: str, start_date: str, seed_index: int) -> str:
    return f"zero-edge_{baseline}_start-{start_date}_seed-{int(seed_index)}"


def guard_out_dir(path: Path | str) -> Path:
    """The export's folder: never under a `results` folder, on OneDrive or inside a git work tree; new or empty."""
    p = Path(path).resolve()
    low = [x.lower() for x in p.parts]
    if "results" in low:
        raise ExportRefused(f"REFUSED: {p} is under a results folder; the export never writes there")
    if any("onedrive" in x for x in low):
        raise ExportRefused(f"REFUSED: {p} is on OneDrive; the licensed prices never go there")
    for q in (p, *p.parents):
        if (q / ".git").exists():
            raise ExportRefused(f"REFUSED: {p} is inside the git work tree {q}; the licensed prices never go there")
    if p.exists() and (not p.is_dir() or any(p.iterdir())):
        raise ExportRefused(f"REFUSED: {p} exists and is not empty; nothing is written over an earlier export "
                            "(remove the folder, or name another)")
    return p


#: the characters Windows refuses in a file name, and its reserved device names (Q-298 fix round 1)
WINDOWS_FORBIDDEN = frozenset('<>:"/\\|?*')
WINDOWS_RESERVED = frozenset({"CON", "PRN", "AUX", "NUL", *(f"COM{i}" for i in range(1, 10)),
                              *(f"LPT{i}" for i in range(1, 10))})


def illegal_name(name: str) -> str | None:
    """Why `name` is not a file name Windows accepts (a forbidden character, a control character, a trailing dot or
    space, a reserved device name), or None."""
    bad = sorted({c for c in str(name) if c in WINDOWS_FORBIDDEN or ord(c) < 32})
    if bad:
        return f"{name!r} holds the character(s) {bad}, which Windows refuses in a file name"
    if str(name).endswith((".", " ")):
        return f"{name!r} ends with a dot or a space, which Windows drops"
    if str(name).split(".")[0].upper() in WINDOWS_RESERVED:
        return f"{name!r} is a Windows device name"
    return None


def write_export(out_dir: Path | str, files: Mapping[str, str]) -> Path:
    """Write `files` (name -> text) into the guarded folder, each new (never over a file); every name checked before
    the folder is made (a plain file name that Windows accepts, `illegal_name`)."""
    for name in files:
        if Path(name).name != name or name in ("", ".", ".."):
            raise ExportRefused(f"REFUSED: {name!r} is not a plain file name")
        why = illegal_name(name)
        if why:
            raise ExportRefused(f"REFUSED: {why}")
    p = guard_out_dir(out_dir)
    p.mkdir(parents=True, exist_ok=True)
    for name, text in files.items():
        with open(p / name, "x", encoding="utf-8", newline="") as fh:
            fh.write(text)
    return p


def sha256_file(path: Path | str, block: int = 1 << 20) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        while chunk := fh.read(block):
            h.update(chunk)
    return h.hexdigest()


def verify_result_file(path: Path | str) -> dict[str, Any]:
    """A result file is read only with its sidecar manifest, its bytes the manifest's sha256."""
    p = Path(path)
    side = Path(str(p) + ".manifest.json")
    if not p.is_file() or not side.is_file():
        raise ExportRefused(f"REFUSED: {p} or its manifest {side.name} is missing")
    man = json.loads(side.read_text(encoding="utf-8"))
    sha = sha256_file(p)
    if man.get("sha256") != sha:
        raise ExportRefused(f"REFUSED: {p.name}'s sha256 {sha} is not its manifest's {man.get('sha256')}")
    return man


def scan_keys(paths: Sequence[Path | str], *, baseline: str, arm: str = ARM, chunksize: int = 200_000
              ) -> tuple[list[tuple[int, int]], dict[int, str]]:
    """The (start, seed index) units of `arm` present in the trades files, and each start's date."""
    keys: set[tuple[int, int]] = set()
    starts: dict[int, str] = {}
    for p in paths:
        for ch in pd.read_csv(p, usecols=["baseline", "arm", "start", "start_date", "seed_index"],
                              dtype={"baseline": str, "arm": str, "start_date": str}, chunksize=chunksize):
            if (ch["baseline"] != baseline).any():
                raise ExportRefused(f"REFUSED: {Path(p).name} holds rows of {sorted(set(ch['baseline']))}, not "
                                    f"{baseline!r} only")
            ch = ch[ch["arm"] == arm]
            for s, sd, c in zip(ch["start"].astype(int), ch["start_date"], ch["seed_index"].astype(int)):
                if starts.setdefault(int(s), str(sd)) != str(sd):
                    raise ExportRefused(f"REFUSED: start {s} carries two dates")
                keys.add((int(s), int(c)))
    if not keys:
        raise ExportRefused(f"REFUSED: no unit of arm {arm!r} in the trades files")
    return sorted(keys), starts


def gather_rows(paths: Sequence[Path | str], keys: Sequence[tuple[int, int]], *, baseline: str, arm: str = ARM,
                chunksize: int = 200_000) -> dict[tuple[int, int], pd.DataFrame]:
    """Every trades row of the units `keys` on `arm`, its numbers read back exactly (`round_trip`)."""
    want = pd.MultiIndex.from_tuples([(int(a), int(b)) for a, b in keys], names=["start", "seed_index"])
    got: list[pd.DataFrame] = []
    for p in paths:
        for ch in pd.read_csv(p, usecols=list(ROW_COLS), dtype={c: str for c in ROW_STR}, chunksize=chunksize,
                              float_precision="round_trip"):
            ch = ch[ch["arm"] == arm]
            if ch.empty:
                continue
            idx = pd.MultiIndex.from_arrays([ch["start"].astype(int), ch["seed_index"].astype(int)])
            ch = ch[idx.isin(want)]
            if len(ch):
                if (ch["baseline"] != baseline).any():
                    raise ExportRefused(f"REFUSED: rows of another baseline in {Path(p).name}")
                got.append(ch)
    df = pd.concat(got, ignore_index=True) if got else pd.DataFrame(columns=list(ROW_COLS))
    out: dict[tuple[int, int], pd.DataFrame] = {}
    for k in keys:
        sub = df[(df["start"].astype(int) == int(k[0])) & (df["seed_index"].astype(int) == int(k[1]))]
        if sub.empty:
            raise ExportRefused(f"REFUSED: the unit {k} has no rows")
        if sub.duplicated(["day_idx", "trade_idx"]).any():
            raise ExportRefused(f"REFUSED: the unit {k} has a trade twice (a merged file and its parts both given?)")
        out[(int(k[0]), int(k[1]))] = sub.sort_values(["day_idx", "fill_bar", "trade_idx"], kind="stable"
                                                      ).reset_index(drop=True)
    return out


def draw_journeys(keys: Iterable[tuple[int, int]], *, baseline: str, n: int = N_JOURNEYS, seed: int = DRAW_SEED
                  ) -> list[tuple[int, int]]:
    """The declared draw (the module's docstring): the units ranked by sha256 of 'seed|baseline|start|seed index',
    the first `n`, returned in (start, seed index) order."""
    uniq = sorted({(int(a), int(b)) for a, b in keys})
    if len(uniq) < n:
        raise ExportRefused(f"REFUSED: {len(uniq)} units present, fewer than the {n} to draw")
    rank = sorted(uniq, key=lambda k: hashlib.sha256(f"{int(seed)}|{baseline}|{k[0]}|{k[1]}".encode()).hexdigest())
    return sorted(rank[:n])


def check_rows_light(rows: pd.DataFrame, calendar: Sequence[str], *, horizon: int,
                     micro_tick_value: float | None = None) -> None:
    """What needs no bars: the deciding arm, a known law, the calendar's dates at the logged indices, every trade in
    the journey's window, nothing on or after the held-out years' first day, whole micro-equivalents."""
    cal = list(calendar)
    if not cal or cal[0] != SEARCH_FIRST or cal[-1] != SEARCH_LAST:
        raise ExportRefused("REFUSED: the calendar is not the search years' (2020-01-02 .. 2023-12-29)")
    for h in rows.to_dict("records"):
        _check_row_kind(h)
        law = str(h["law"])
        if law not in LAW_CODES:
            raise ExportRefused(f"REFUSED: law {law!r}")
        s, i = int(h["start"]), int(h["day_idx"])
        if not (0 <= s < len(cal)) or cal[s] != str(h["start_date"]):
            raise ExportRefused(f"REFUSED: start {s} is not {h['start_date']} on the search calendar")
        if not (s <= i < s + min(int(horizon), len(cal) - s)) or cal[i] != str(h["trade_date"]):
            raise ExportRefused(f"REFUSED: trade day {i} ({h['trade_date']}) is outside the journey or off the calendar")
        if not (SEARCH_FIRST <= str(h["trade_date"]) < HELD_OUT_FIRST):
            raise ExportRefused(f"REFUSED: {h['trade_date']} is outside the search years")
        if micro_tick_value is not None:
            _contracts(float(h["d"]), micro_tick_value)


def sources_from_bundle(trades: pd.DataFrame, facts: Mapping[tuple[int, int], Any], dates: Sequence[str]
                        ) -> dict[tuple[int, int], TradeSource]:
    """The schedule H4-B's bundle holds (`scripts/h4_rebaseline.py::_build_facts_for_trades`): the kept trades in
    (date, entry_t) order, trade j of a day its j-th row; each with its `TradeFacts` and its side."""
    pos = {str(d): i for i, d in enumerate(dates)}
    out: dict[tuple[int, int], TradeSource] = {}
    per_day: dict[int, int] = {}
    for r in trades.to_dict("records"):
        di = pos[str(r["date"])]
        j = per_day.get(di, 0)
        per_day[di] = j + 1
        f = facts.get((di, j))
        if f is None:
            raise ExportRefused(f"REFUSED: the bundle's facts lack trade {(di, j)}")
        ent = int(round(float(r["entry_t"])))
        if (int(f.entry), int(f.decision), int(f.stop_ticks)) != (ent, int(r["decision_slot_minutes"]), int(r["S"])):
            raise ExportRefused(f"REFUSED: the bundle's trade {(di, j)} and its facts disagree")
        side = {"long": 1, "short": -1}.get(str(r["side"]))
        if side is None:
            raise ExportRefused(f"REFUSED: trade {(di, j)} has side {r['side']!r}")
        out[(di, j)] = TradeSource(date=str(r["date"]), side=side, decision=int(f.decision), entry=int(f.entry),
                                   stop_ticks=int(f.stop_ticks), limit=int(f.limit))
    if len(out) != len(facts):
        raise ExportRefused(f"REFUSED: {len(out)} schedule trades against {len(facts)} facts")
    return out


# ------------------------------------------------------------------------------------- the settings note, the summary


def _plain(x: Any, depth: int = 0) -> str:
    """A readable rendering of an engine argument (no array's values; long reprs cut)."""
    if isinstance(x, (bool, int, str)) or x is None:
        return repr(x)
    if isinstance(x, float):
        return f"{x:,.2f}" if abs(x) >= 100 else repr(x)
    if isinstance(x, np.ndarray):
        return f"<array {x.shape}>"
    if depth >= 2:
        s = repr(x)
        return s if len(s) <= 160 else f"<{type(x).__name__}>"
    if isinstance(x, Mapping):
        return "{" + ", ".join(f"{k}: {_plain(v, depth + 1)}" for k, v in x.items()) + "}"
    if isinstance(x, (list, tuple)):
        items = [_plain(v, depth + 1) for v in list(x)[:12]]
        return "[" + ", ".join(items) + (", ..." if len(x) > 12 else "") + "]"
    if dataclasses.is_dataclass(x) and not isinstance(x, type):
        return f"{type(x).__name__}(" + ", ".join(f"{f.name}={_plain(getattr(x, f.name), depth + 1)}"
                                                  for f in dataclasses.fields(x)) + ")"
    attrs = getattr(x, "__dict__", None)
    if isinstance(attrs, dict) and attrs and not callable(x):
        return f"{type(x).__name__}(" + ", ".join(f"{k}={_plain(v, depth + 1)}" for k, v in attrs.items()
                                                  if not str(k).startswith("_")) + ")"
    s = repr(x)
    return s if len(s) <= 240 else f"<{type(x).__name__}>"


def settings_note(baseline: str, args: Mapping[str, Any], journeys: Sequence[Mapping[str, Any]]) -> str:
    """The account policy H4-B ran for `baseline`, in the Studio's terms, from the engine's own arguments."""
    path = dict(args.get("path", {}))
    draws = dict(args.get("draws", {}))
    conduct = path.get("conduct")
    p_deny = float(getattr(conduct, "enforcement_p", float("nan")))
    deny = ("payout denial: 0 % (the engine's enforcement_p is 0)" if p_deny == 0.0 else
            f"payout denial: enforcement_p = {p_deny!r} -- WARNING: the verdict's convention is 0 %; check the run")
    L = [f"Campaign Studio settings for {baseline} -- zero-edge sample journeys (Q-257; exploratory, decides nothing)",
         "",
         "These logs are NOT a strategy's performance. Every trade's direction is removed and its outcome redrawn at",
         "its bracket's driftless odds (H4-B's deciding arm 'off', the martingale race on the firm path). They are",
         "for checking the executions by eye: entries, exits, sizes, the rotation across accounts.",
         "",
         "Upload each log with ITS OWN day set (the *_days.csv beside it): the journey's sessions from its start day,",
         "so the Studio's day 1 is the journey's first session. The search-year day set (search_days_*.csv) is every",
         "session 2020-01-02 .. 2023-12-29, for a run over the whole calendar.",
         "",
         "Set the Studio's spec to match H4-B's run (the engine's arguments, as scripts/h4_rebaseline.py built them):",
         f"- firm rules: {_plain(path.get('rules'))}",
         f"- allocation: {draws.get('mode', '?')} (rotation: each trade to the next live account)",
         f"- accounts at once (max_concurrent_accounts): {_plain(path.get('max_concurrent_accounts'))}",
         f"- evaluations at once (max_concurrent_combines): {_plain(path.get('max_concurrent_combines'))}",
         f"- total accounts cap (max_total_accounts): {_plain(path.get('max_total_accounts'))}",
         f"- bankroll (initial_bankroll): {_plain(path.get('initial_bankroll'))}",
         f"- subscription / billing days / activation: {_plain(path.get('subscription'))} / "
         f"{_plain(path.get('billing_days'))} / {_plain(path.get('activation'))}",
         f"- payout lag days: {_plain(path.get('payout_lag_days'))}; payout timing: {_plain(path.get('payout_timing'))}",
         f"- purchase budget: {_plain(path.get('purchase_budget'))}",
         f"- sizing: {_plain(draws.get('sizing'))}",
         f"- risk policy: {_plain(path.get('risk_policy'))}",
         f"- {deny}",
         "",
         "Sizes are micro-equivalents (MNQ, $2 a point): the engine books a mix of NQ and MNQ at the same dollars, its",
         "fee as booked. pnl_net is the engine's net for the trade (H4-B's 'out'); a time exit past the account's floor",
         "is booked by the engine at the floor (h4_room beside it). No 'mae' column: the race has no path, so the",
         "Studio settles a trade that risks more than the room pessimistically and labels its run a lower bound.",
         "Exit reasons: target; stop (a full stop); other = a loss bound by the floor (h4_exit 'floor'), a breakeven,",
         "or a fill failure (the account fails at the fill); flatten = every time exit (h4_exit 'flatten' at the",
         "session's flatten bar, 'time' at an earlier limit such as a news window or an early close).",
         "Exit times: the race draws the outcome, not its time; a log shows the exit at the bar the engine held the",
         "position to (the historical exit bar at the trade's R), a time exit at its limit.",
         "",
         "The journeys:"]
    for j in journeys:
        L.append(f"- {j['name']}: {j['trades']} trades on {j['accounts']} accounts over {j['sessions']} sessions")
    L += ["", "Every argument H4-B passed to the engine:"]
    for part in ("path", "draws"):
        for k, v in dict(args.get(part, {})).items():
            if k == "settlement":
                L.append(f"- {part}.{k}: <{type(v).__name__}>")
            else:
                L.append(f"- {part}.{k}: {_plain(v)}")
    L.append(f"- seed: {_plain(args.get('seed'))}")
    return "\n".join(L) + "\n"


#: the measures said in plain words first (measure: words); the others are listed in the table after
PLAIN: dict[str, str] = {
    "passed_by_21": "journeys with an evaluation passed within 21 sessions (about a month)",
    "paid_by_21": "journeys with a first payout within 21 sessions",
    "first_pass_days": "sessions to the first evaluation pass",
    "first_payout_days": "sessions to the first payout",
    "first_pass_days_252": "sessions to the first evaluation pass",
    "first_payout_days_252": "sessions to the first payout",
    "evaluations_before_first_pass": "evaluations bought up to the first pass",
    "cash_to_first_pass": "dollars spent up to the first pass",
    "spent_before_first_payout": "dollars spent before the first payout",
    "first_payout_size": "the first payout's size in dollars (journeys with one)",
    "net_month_1": "net dollars after 1 month",
    "net_month_3": "net dollars after 3 months",
    "net_month_6": "net dollars after 6 months",
    "net_month_12": "net dollars after 12 months",
    "payouts_per_month": "payouts a month",
    "peak_oop_126": "the deepest out-of-pocket in dollars",
    "break_even_days_126": "sessions to break even",
    "accounts_max": "most accounts held at once",
    "taken_mean": "trades taken a session, mean",
    "screen_hours_mean": "screen hours a session, mean",
}
CENSORED_AT_H_PLUS_1 = {"first_pass_days", "first_payout_days", "first_pass_days_252", "first_payout_days_252",
                        "break_even_days_126", "break_even_days_252"}


def _f(v: Any, share: bool = False) -> str:
    x = _num(v)
    if not math.isfinite(x):
        return "n/a"
    return f"{x * 100:.2f} %" if share else f"{x:,.2f}"


def _i(v: Any) -> str:
    x = _num(v)
    return str(int(x)) if math.isfinite(x) else "n/a"


def _exact(v: Any) -> bool:
    return not (v is False or str(v).strip().lower() == "false")


def readings_summary(baseline: str, items: Sequence[tuple[str, pd.DataFrame, Mapping[str, Any]]]) -> str:
    """Each readings file's deciding-arm figures in plain words, every number computed from its rows."""
    L = [f"{baseline}: the measured journey under zero edge -- H4-B's readings (Q-257; exploratory, decides nothing)",
         "",
         "Every figure below is read from the named file's rows of the deciding arm ('off', the martingale race),",
         "pooled over every start day and coin seed of the file: p10 / median / p90, or a share. A value of the",
         "horizon plus one in a 'sessions to' measure means not reached within the horizon. '(at least)' marks a",
         "quantile the censoring leaves a lower bound.", ""]
    for name, df, man in items:
        prm = dict(man.get("parameters") or {})
        merged = prm.get("part") == "H4-B-merge" or bool(prm.get("merged_parts"))
        if merged:
            scope = f"merged over parts {', '.join(map(str, prm.get('merged_parts') or []))}: the full journey set"
        else:
            lo, hi = prm.get("start_lo"), prm.get("start_hi")
            span = f"starts {lo}..{int(hi) - 1}" if lo is not None and hi is not None else "a subset of starts"
            scope = f"PART ONLY ({prm.get('part', '?')}, {span}): not the full journey set"
        L += [f"== {name} -- {scope}", ""]
        dec = df[(df["arm"].astype(str) == ARM) & (df["reading"].astype(str) == READING)]
        others = sorted(set(df["arm"].astype(str)) - {ARM})
        for m, words in PLAIN.items():
            for r in dec[dec["measure"].astype(str) == m].to_dict("records"):
                hz = int(r["horizon"])
                n = f"({int(r['n_starts'])} starts x {int(r['n_seeds'])} seeds)"
                if "r1_share" in r and math.isfinite(_num(r.get("r1_share"))):
                    L.append(f"- {words}: {_f(r['r1_share'], share=True)} {n}")
                    continue
                q = []
                for p in ("p10", "p50", "p90"):
                    tag = "" if _exact(r.get(f"sq_{p}_exact", True)) else " (at least)"
                    q.append(_f(r.get(f"r1_{p}")) + tag)
                cens = f"; {hz + 1} = not by then" if m in CENSORED_AT_H_PLUS_1 else ""
                L.append(f"- {words}, over {hz} sessions{cens}: p10 {q[0]} / median {q[1]} / p90 {q[2]} {n}")
        L += ["", "All deciding-arm readings (measure, horizon, starts, seeds, p10, median, p90, share):"]
        for r in dec.to_dict("records"):
            L.append(f"  {r['measure']} | {_i(r.get('horizon'))} | {_i(r.get('n_starts'))} | {_i(r.get('n_seeds'))} | "
                     f"{_f(r.get('r1_p10'))} | {_f(r.get('r1_p50'))} | {_f(r.get('r1_p90'))} | "
                     f"{_f(r.get('r1_share'), share=True)}")
        if others:
            L += ["", f"Beside (not summarised here): the arms {', '.join(others)} in the same file."]
        L.append("")
    return "\n".join(L) + "\n"


__all__ = ["DRAW_SEED", "N_JOURNEYS", "ARM", "READING", "CANONICAL", "OPTIONAL", "EXTRA", "COLUMNS", "ExportRefused",
           "TradeSource", "clock", "trading_days", "build_log", "reconcile", "check_columns", "to_csv_text",
           "read_log_text", "day_set_text", "journey_days", "log_name", "guard_out_dir", "write_export",
           "verify_result_file", "scan_keys", "gather_rows", "draw_journeys", "check_rows_light",
           "sources_from_bundle", "settings_note", "readings_summary", "PER_R_PREFIXES", "PER_R_KINDS",
           "rr_label", "per_r_columns", "per_r_grid", "Q304_COLUMNS", "DAY_SCALE_COLUMN", "day_set_text_scaled",
           "read_day_set"]
