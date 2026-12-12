"""Q-294, Q-296: the trigger screen's runner (F-15 sections 4, 5, 11, 12 and 16): stage A, run 1 (stages A and B on
the choice years under `ts_choose`, the result file and the freeze file) and run 2 (the refusals, the separate ledgered
recompute, stage C under `ts_rank`, the short list in its own file) -- against the narrow door of `extended.ts_reader`.

    from extended import ts_runner as RN
    out1 = RN.run1(door, providers, writer, run="<run id>")                 # the choice years only
    out2 = RN.run2(repo, door, providers, writer, read_params, run="<run id>")   # after the lead's freeze row

**Nothing here reads a bar of its own**: every bar comes through `door.bars` under a grant (the production door,
`ts_reader.production()`, is the reader's `ts_choose` and `ts_rank`: Q-294b), and every outside input through
`Providers`:

* `trail_table(bars)` -- per stored day, each lever session's trailing range T_s(d) (`trail_<session>`, points) and
  whether the day enters its population (`pop_<session>`): `s1_range.day_table` + `add_trailing` in production;
* `ceilings(data, k_range, table)` -- k*(1) per (session, w = 1): `resolution_range`'s rule (`unresolved_share` over
  2020 and 2021, `k_ceiling` at K2's line) on the reference design's walks of the choice years' bars the `ts_choose`
  grant read, the reference files checked by blob id (`check_reference_blobs`); production: `_prod_ceilings` through
  `extended.ts_ceilings` (Q-294b);
* `context(trigger, day, i)` -- the day's `triggers.DayContext` (the void calendar through `triggers.context_for`, and
  section 5's news windows); production: `extended.ts_news` (E-383's calendars and E-387 (1)'s blocks, Q-294b);
* `caps()` (`lever_space.stop_caps()`), `fee(stop)` (Stage 2's `atlas_a3.fee_by_stop`, the `assumed` profile) and
  `rank_sessions()` (the ranking years' calendar sessions -- the stored trading days, a closure skipped (Q-294c) --
  for stage A's supply ceiling).

**Stage A** (section 11, before any excess is read): per S1 session, lo and hi of k by `s1_range`'s rule on the
choice years' population (`k_bounds`, `k_range` at `SHARE`, the caps), k_1 = lo^(2/3) hi^(1/3), k_2 = lo^(1/3)
hi^(2/3), each capped per lever session at that lever session's k*(1) (`k_values_of`, keyed by lever session; an order
takes the k of the lever session it goes live in, `lever_of`; a lever session with no ceiling stands its own orders
aside, `no_ceiling`; the lead's ruling on the red team's n-1); T_ny's terciles; x_q (|ext_ma60| at the marks 09:30-13:00) and v_q (vol_5 at the marks 09:00-13:00)
over every choice-year mark (`s1_range.quantile`'s inverted CDF, an interpretation of "its q-quantile"); RL3's cutoff
per `rl3` and `pdhl` ticket variant (the latest of 14:30 ... 10:00 at which K2 holds on the choice years, read from the
flatten shares alone); each setting's admitted offers a session and year, and its expected trade ceiling on 2022-2023
beside n_req(N_list, 1). **Run 1** refuses first unless this declaration's calibration record verifies and passed
(`check_calibration`, section 17a's gate before run 1, the red team's n-4); it books every variant on the choice
years (K1 to K3 with K1's per-side line, the statistic e_bal), checks the count (`ts_screen.check_count`), applies the
choice rule, writes the result file with stage A's fields and the freeze file's sha256 in its manifest, then the
freeze file. **Run 2** is section 16 item 4 in order: (a) to (d) (`ts_freeze.check_row`,
`check_manifest_sha`), (e) the picks from run 1's file and the ledgered `ts_choose` recompute of every stage A field,
finished before (f) the `ts_rank` grant (the door's once rule; its line written first), then only the frozen picks,
trades only on 2022-01-03 to 2023-12-29, the short list by section 9's rule (the six new categories only; `p14`'s and
`rl3`'s places beside; each listed pick's gap flag), checked by the list's guard, in its own file.

**The result columns** (section 17a item 5; `summary`), per variant and per half: e_bal, e_bal,y a year, SE, SE_s,
SE_w, G, n_eff, LB and its one-sided p-value beside, the score; the pooled e_bar with its own SEs; the trades and the
mean excess per side and per year (K1's per-side counts); the win rate, the realised reward-to-risk and the expectancy
in R, overall and by year; the single-account population (each session's first taken trade); the trades and pooled
excess by volatility tercile (T_ny against stage A's terciles); **the gap rebook** (section 12): the count and share of
stop exits on a bar that opened beyond the stop and e_bal recomputed with each booked at that bar's open (e^gap = e -
the overshoot / S; a stop booked by a window's flatten is a flatten, not rebooked); **the unread flatten bar** (section
9 (d) 1): the trades booked on a flatten bar the walk did not read (the bars ending 15:09 and 15:10 after a 15:10
flatten, a window's flatten bar) that opened beyond the trade's target or stop, their count and summed excess; per side
and year the mean minutes held and the mean minutes held over the stop, and each year's drift mu_y (`year_drift`, from
the bars alone); the share of resting fills whose fill bar touched the stop; the stand-aside offers and days by
reason. Each is computed from the trades already walked (`trade_extras`: the exit kind, the exit bar's open, the fill
and exit times, the fill and the stop) -- `extended/walker.py` and the book's booking are not touched.

**Q-294b's reporting items** (section 12, beside, deciding nothing): the dollars after costs at one MNQ and at one NQ
(`trade_dollars`: each trade's net ticks at the instrument's tick value, `modes_terms.tick_values()`, less its round
turn, `modes_terms.topstep_round_turn()` -- an interpretation of "its own costs": the same fills.yaml schedule for both
contracts, the walk's own fee by stop staying in net_r); `walk_net` beside r0 per pick (`walk_net_r`, section 9's
beside line); every variant read recorded in `results/variants.jsonl` (`variant_rows`, CHARTER 3.3 (f)) with its
exposure; and the trades kept at trade level in their own result file (`RUN1_TRADES`, `RUN2_TRADES`; no price column:
`TRADE_DROPPED`). **The calibration's defence in depth** (the red team's m-1 and m-2): run 2 and the freeze check
re-run `check_calibration` and refuse unless run 1's manifest names the same record by sha256
(`check_same_calibration`); a test's `gate` is refused inside a clean run; `check_calibration` also ties the record to
section 17's sizes, the declaration's sha256, the calibrated code's blobs at HEAD (`CALIBRATED_CODE`) and its own rows'
verdict.
"""
from __future__ import annotations

import hashlib
import json
import math
import os
import subprocess
import time
from dataclasses import dataclass, field
from functools import lru_cache, partial
from datetime import date
from pathlib import Path
from statistics import NormalDist
from typing import Any, Callable, Iterable, Mapping, Sequence

import numpy as np
import pandas as pd

from extended import s1_range as S1
from extended import trigger_sides as SD
from extended import triggers as T
from extended import ts_book as TB
from extended import ts_freeze as FZ
from extended import ts_pool as TP
from extended import ts_reader as TR
from extended import ts_screen as TSS
from extended import ts_sources as SRC
from extended import ts_stats as ST
from extended import walker as W

TASK = "Q-294b"
SESSIONS = S1.SESSIONS
REFERENCE_BLOBS = {"extended/resolution_range.py": "b42f27ee9ac46f389676970187b4eae9d9f61118",
                   "scripts/f13_resolution_map.py": "edc78302a8ba2e751913cf25f3fcf0fef31cd701"}
P14_DAY_FIRST = W.slot(8, 55)
#: the stand-aside reasons counted by offer and by day (`book_day`'s `no_ceiling` and `survey_route.stop_on`'s)
ASIDE_REASONS = ("no_ceiling", "no_trail", "below_floor", "above_cap", "below_band", "above_band")
#: the result names, tied to the declaration (F-15 section 17a item 8, the red team's m-3): F-14's are never written
RUN1_NAME, RUN2_NAME, FREEZE_NAME = "ts15_screen_run1", "ts15_screen_run2", "ts15_screen_freeze.json"
CALIBRATION_NAME = "ts15_screen_calibration"
#: the trade-level result files (section 12, Q-294b) and the columns kept out of them (a price level, never written)
RUN1_TRADES, RUN2_TRADES = "ts15_screen_run1_trades", "ts15_screen_run2_trades"
TRADE_DROPPED = ("fill_price", "w")       # w: constant under F-15 (in the variant id); a ratio over it trips
                                          # the price-level guard's pair rule (100 x stop / w)
EXPOSED_LABEL = "exposed: not a confirmation"
#: section 17's sizes (R = R_0 = 2,000 replicates, R_P = 200 a pilot step), checked on the record (the red team's m-2)
CALIBRATION_SIZES = {"R": 2000, "R0": 2000, "RP": 200}
#: the code the calibration validated: its blobs at the record's commit equal HEAD's (the red team's m-2)
CALIBRATED_CODE = ("extended/ts_calibration.py", "extended/ts_stats.py", "extended/ts_book.py", "extended/walker.py",
                   "extended/triggers.py")
#: walk_net's account cushion: none (section 9's beside line, L = l)
WALK_NO_ACCOUNT = 10 ** 9


class RunRefused(RuntimeError):
    """A run section 16 refuses."""


# ------------------------------------------------------------------------------------------------ providers


@dataclass
class Providers:
    trail_table: Callable[[pd.DataFrame], pd.DataFrame]
    ceilings: Callable[[Any, Mapping[str, tuple[float, float]], Any], Mapping[tuple[str, float], float | None]]
    context: Callable[[Any, str, int], T.DayContext]
    caps: Callable[[], Mapping[str, Any]]
    fee: Callable[[int], float]
    rank_sessions: Callable[[], int]
    calendars: Any = None
    terms: Callable[[], Mapping[str, tuple[float, float]]] | None = None
    reference: Callable[[], Mapping[str, Any]] | None = None


class NotBuilt(RunRefused):
    """A production input this build does not provide yet (its reason names the item that will)."""


def check_reference_blobs(repo: Path | str) -> None:
    """Section 5: the reference design's files hash to their pinned git blob ids, else stage A refuses."""
    import subprocess

    for rel, blob in REFERENCE_BLOBS.items():
        r = subprocess.run(["git", "hash-object", rel], cwd=str(repo), capture_output=True, text=True)
        if r.returncode != 0 or r.stdout.strip() != blob:
            raise RunRefused(f"REFUSED (section 5): {rel} does not hash to its pinned blob {blob}")


def _prod_trail(bars: pd.DataFrame) -> pd.DataFrame:
    """Production: `s1_range.day_table` + `add_trailing` on the vendored A1 walk's calendars (as scripts/s1_range.py)."""
    from extended import day_calendar as DC
    from extended import use_vendored_stage2

    use_vendored_stage2()
    from propedge.research import atlas_walk

    q = atlas_walk.params(atlas_walk.config("A1"))
    fomc, bls = {int(x) for x in q["fomc"]}, {int(x) for x in q["bls"]}
    t = S1.add_trailing(S1.day_table(bars, fomc=fomc, bls=bls, src=DC.load_sources()))
    for s in SESSIONS:
        t[f"pop_{s}"] = S1.population(t, s)
    return t


#: every file k*(1)'s reference route reads beyond the walk (the red team's m-3 on Q-294b): their blob ids, the supplied
#: S1 reading's sha256, F-13's pilot coin seed and each lever session's route id go into run 1's manifest and the
#: freeze file, and run 2 refuses a change
REFERENCE_FILES = ("prereg/DRAFT_F-13_topstep_survey.md", "scripts/f13_resolution_map.py", "scripts/f13_pilot.py",
                   "extended/resolution_range.py", "extended/ts_ceilings.py", "extended/survey_route.py",
                   "extended/survey_parts.py", "extended/survey_runner.py", "extended/survey_seeds.py",
                   "extended/search_space.py", "extended/design_trades.py", "extended/lever_space.py",
                   "extended/s1_range.py", "extended/t7_forecast.py", "extended/triggers.py", "extended/walker.py")
S1_SUPPLIED = "results/s1_range.csv"


@lru_cache(maxsize=2)
def _reference(root: str) -> tuple[Any, int]:
    """The reference cell's builder (`ts_ceilings.Reference` from `f13_resolution_map.setup()`) and F-13's pilot coin
    seed it re-draws the base from, built once a process."""
    from extended import ts_ceilings as TC

    env = TC.load_map_script(Path(root)).setup()
    return TC.Reference.from_setup(env), int(env["seed"])


def reference_identity(repo: Path | str, ref: Any = None, seed: int | None = None) -> dict[str, Any]:
    """k*(1)'s reference route's identity: `REFERENCE_FILES`' blob ids (`git hash-object`), the supplied S1 reading's
    sha256 (None when absent), the pilot coin seed, and each lever session's route id and provenance (`ref`'s)."""
    root = Path(repo)
    files = {}
    for rel in REFERENCE_FILES:
        r = subprocess.run(["git", "hash-object", rel], cwd=str(root), capture_output=True, text=True)
        files[rel] = r.stdout.strip() if r.returncode == 0 else None
    s1 = root / S1_SUPPLIED
    routes = {}
    if ref is not None:
        for ls in ref.sessions():
            rt = ref.route(ls, 1.0)
            routes[ls] = {"design_id": str(rt.design_id), "provenance": {str(k): str(v) for k, v in
                                                                          dict(rt.provenance).items()}}
    return {"files": files, "s1_range_sha256": _sha_file(s1) if s1.is_file() else None,
            "pilot_coin_seed": None if seed is None else int(seed), "routes": routes}


def _prod_reference(repo: str | None) -> dict[str, Any]:
    root = Path(repo or TSS.ROOT)
    check_reference_blobs(root)
    ref, seed = _reference(str(root))
    return reference_identity(root, ref, seed)


def check_reference(freeze: Mapping[str, Any], now: Mapping[str, Any] | None) -> None:
    """Run 2: the reference route's identity is the one run 1 froze (the red team's m-3)."""
    a = json.dumps(FZ._canon(freeze.get("reference")), sort_keys=True)
    b = json.dumps(FZ._canon(now), sort_keys=True)
    if a != b:
        raise RunRefused("REFUSED (16 (e)): k*(1)'s reference route (its files, the S1 reading, the pilot coin seed or a "
                         "lever session's route) is not the one run 1 froze")


def _prod_ceilings(repo: str | None, data: Any, k_range: Mapping[str, tuple[float, float]],
                   table: pd.DataFrame | None = None, *, reference: Any = None, cal: Any = None,
                   fee: Callable[[int], float] | None = None) -> Any:
    """Production k*(1) (section 5, Q-294b; `extended.ts_ceilings`): the reference files checked by blob id first, then
    `resolution_range`'s rule on the reference design's walks of `data`'s history -- the choice years' bars of the
    `ts_choose` grant, every day checked against them -- with the day kinds of the screen's own day table (`table`),
    the screen's day calendar (`day_calendar.load_sources()`, as the trail table's), Stage 2's fee by stop and the
    walker's tick value and market entry ticks. `setup()` of the map script needs `results/s1_range.csv` (F-13's
    space): a clean run is given it by `run_clean.py --supply`. `reference`, `cal` and `fee` are a test's (synthetic
    bars, `tests/survey_route_world.py`'s route)."""
    from extended import day_calendar as DC
    from extended import survey_route as SR
    from extended import ts_calibration as CAL
    from extended import ts_ceilings as TC

    root = Path(repo or TSS.ROOT)
    check_reference_blobs(root)
    for d in data.hist.days:
        _choice_check(d)
    if table is None or "day_kind" not in table.columns:
        raise RunRefused("REFUSED: k*(1) needs the day table's day kinds")
    kinds = {str(d): str(k) for d, k in zip(table["date"].astype(str), table["day_kind"])}
    cal = cal if cal is not None else DC.load_sources()
    trail = SR.trailing(data.hist, day_kinds=kinds, cal=cal)
    ref = reference if reference is not None else _reference(str(root))[0]
    costs = W.Costs(0.0)
    counts_at = TC.counts_on(ref.route, hist=data.hist, cal=cal, day_kinds=kinds, trail=trail,
                             fee_for_stop=fee or CAL.stage2_fee, tick_value=float(costs.tick_value),
                             market_entry_ticks=float(costs.market_entry_ticks))
    return TC.ceilings(k_range, counts_at, available=ref.sessions())


@lru_cache(maxsize=1)
def _news_inputs() -> tuple[Any, Any]:
    """The production news calendar (`ts_news.load()`) and the day calendar, read once a process."""
    from extended import day_calendar as DC
    from extended import ts_news as NW

    return NW.load(), DC.load_sources()


def _prod_context(trigger: Any, day: str, i: int) -> T.DayContext:
    """Section 5's day context in production (Q-294b): `ts_news.context` -- the void calendar through
    `triggers.context_for` and the day's news windows from E-383's calendars and E-387 (1)'s blocks."""
    from extended import ts_news as NW

    cal, src = _news_inputs()
    return NW.context(trigger, src, day, int(i), cal)


def _prod_rank_sessions(src: Any = None, start: str | None = None, end: str | None = None) -> int:
    """Stage A's supply ceiling's session count (section 11: "the ranking years' calendar sessions"): the stored
    trading days from `start` to `end` (default `RANK_START` to `RANK_END`) that are neither an FOMC statement day nor
    a day-wide void (`day_calendar.day_flags`). **Q-294c**: a date the calendar's sources do not hold (`Sources.days`)
    inside the search years is not a session and is skipped -- run 1 (f15-run1) died asking about Good Friday
    2022-04-15, a weekday the exchange did not open, when this walked weekdays; any other date is asked, so a held-out
    day raises `HeldOutDay`, a confirmation-window day `ConfirmationDay`, a date before the search years `KeyError`.
    `src` is a test's (default `day_calendar.load_sources()`)."""
    from datetime import timedelta

    from extended import day_calendar as DC

    src = DC.load_sources() if src is None else src
    stored = frozenset(src.days)
    d = date.fromisoformat(str(TSS.RANK_START if start is None else start))
    z = date.fromisoformat(str(TSS.RANK_END if end is None else end))
    n = 0
    while d <= z:
        if not (DC.SEARCH_START <= d <= DC.SEARCH_END and d not in stored):     # a closure is not a session
            f = DC.day_flags(src, "NQ", d)
            n += int(not (f.fomc or f.void))
        d += timedelta(days=1)
    return n


def production_providers(repo: Path | str | None = None) -> Providers:
    """The production inputs (Q-294b: the ceilings and the news windows built, `_prod_ceilings`, `_prod_context`).
    Every one is a module-level function (or a partial of one), so a
    worker process can receive it."""
    from extended import lever_space as LS
    from extended import ts_calibration as CAL

    r = None if repo is None else str(repo)
    return Providers(_prod_trail, partial(_prod_ceilings, r), _prod_context, LS.stop_caps, CAL.stage2_fee,
                     _prod_rank_sessions, reference=partial(_prod_reference, r))


def windows_for(releases_ct: Iterable[tuple[int, int, str]], before: int, after: int) -> tuple[T.Window, ...]:
    """Section 5's news windows of one day from its releases (CT hour, minute, source), `before` and `after` the
    record's minutes (`tier1_window.load()`'s, never typed): no entry or fill on the bars stamped from `before`
    minutes before each release to `after` minutes after it."""
    return tuple(T.release_window(W.slot(h, m), int(before), int(after), str(src)) for h, m, src in releases_ct)


# ------------------------------------------------------------------------------------------------ settings


LEVER_SESSIONS = tuple(S1.LEVER_SESSIONS)


@lru_cache(maxsize=4096)
def _ny_split(day: str) -> int:
    from extended import lever_space as LS

    return int(LS.ny_boundary(date.fromisoformat(day)))


def lever_of(live: int, day: str) -> str:
    """The lever session an order goes live in: its S1 session (`session_of`), NY split at T2b's boundary (noon New
    York on that date, `lever_space.ny_boundary`: `ny_am` before it, `ny_pm` from it, as `lever_space.session_windows`
    splits)."""
    s = session_of(live, day)
    if s != "ny":
        return s
    return "ny_am" if int(live) < _ny_split(str(day)) else "ny_pm"


def session_of(live: int, day: str) -> str:
    if int(live) >= T.RTH_OPEN:
        return "ny"
    for s, (a, b) in S1.session_windows(date.fromisoformat(day)).items():
        if a <= int(live) < b:
            return s
    return "evening"


@dataclass(frozen=True)
class Built:
    trigger: Any
    rule: Any


def build(v: TSS.Variant, stage_a: Mapping[str, Any], grant: Any = None, *, cutoff: int | None = None) -> Built:
    """The variant's trigger and side rule (sections 6.1 to 6.8), its frozen fields from stage A."""
    a = dict(v.axes)
    cat = v.category
    cut = cutoff if cutoff is not None else (stage_a.get("cutoffs") or {}).get(v.id)
    if cat == "pdhl":
        if a["entry"] == "market":
            return Built(SRC.PDHLMarket(grant=grant), a["side"])
        trig = SRC.Library(T.RL3Tickets("pd", int(cut) if cut is not None else T.RL3_CUTOFFS[-1]), grant=grant)
        return Built(trig, {n: a["side"] for n in SD.rl3_names(trig)})
    if cat == "vwap":
        return Built(SRC.VWAPBand(a["anchor"], float(a["b"]), a["event"], grant=grant), a["side"])
    if cat == "sweep":
        return Built(SRC.Sweep(a["level"], int(a["W"]), grant=grant), a["side"])
    if cat == "p14":
        first = P14_DAY_FIRST if a["span"] == "day" else 0
        trig = SRC.Library(T.P14Breakout(T.REFERENCE_L, a["entry"], first=first), grant=grant)
        return Built(trig, f"{a['side']}_breakout")
    if cat == "rl3":
        trig = SRC.Library(T.RL3Tickets(a["kind"], int(cut) if cut is not None else T.RL3_CUTOFFS[-1]), grant=grant)
        return Built(trig, {n: a["rule"] for n in SD.rl3_names(trig)})
    if cat == "gap":
        return Built(SRC.Gap(float(a["g"]), grant=grant), a["side"])
    if cat == "ext":
        return Built(SRC.Ext(float(stage_a["x_q"][a["q"]]), grant=grant), a["side"])
    if cat == "vsurge":
        return Built(SRC.VSurge(float(stage_a["v_q"][a["q"]]), grant=grant), a["side"])
    raise RunRefused(f"unknown category {cat!r}")


def needs_cutoff(v: TSS.Variant) -> bool:
    return v.category == "rl3" or (v.category == "pdhl" and v.axis("entry") == "ticket")


def k_key(session: str, k_name: str, w: float) -> str:
    return f"{session}|{k_name}|{TSS.W_LABELS[float(w)]}"


# ------------------------------------------------------------------------------------------------ the bookings


class _Cached:
    """A trigger whose offers are computed once a session (shared by a setting's two brackets)."""

    def __init__(self, trig: Any):
        self.trig = trig
        self.source = trig.source
        self._memo: dict[int, list[T.Offer]] = {}

    def offers(self, data, i, ctx):
        if i not in self._memo:
            self._memo[i] = self.trig.offers(data, i, ctx)
        return self._memo[i]


@dataclass
class Env:
    data: SRC.ScreenData
    table: pd.DataFrame
    providers: Providers
    caps: Mapping[str, Any]
    contexts: dict = field(default_factory=dict)
    fees: dict = field(default_factory=dict)

    def __post_init__(self) -> None:
        t = self.table.assign(date=self.table["date"].astype(str)).set_index("date")
        self._trail = {s: t[f"trail_{s}"].to_dict() for s in SESSIONS}

    def ctx(self, trig: Any, i: int) -> T.DayContext:
        reads = trig.calendar_reads() if hasattr(trig, "calendar_reads") else (False, False)
        key = (reads, i)
        if key not in self.contexts:
            self.contexts[key] = self.providers.context(trig, self.data.hist.days[i], i)
        return self.contexts[key]

    def trail(self, day: str, session: str) -> float:
        return float(self._trail[session].get(day, float("nan")))

    def terms(self) -> Mapping[str, tuple[float, float]]:
        if self.providers.terms is not None:
            return self.providers.terms()
        return contract_terms()

    def costs(self, stop: int) -> W.Costs:
        if stop not in self.fees:
            self.fees[stop] = W.Costs(float(self.providers.fee(int(stop))), 0.5, float(W.SLIP_TICKS))
        return self.fees[stop]


def trade_extras(t: Mapping[str, Any], o: np.ndarray, h: np.ndarray, l: np.ndarray,
                 ctx: T.DayContext) -> dict[str, Any]:
    """Section 12's per-trade readings, from the trade as walked and its day's bars (`extended/walker.py` untouched):

    * `window_booked` -- the exit booked by a window's flatten (`triggers.window_flatten_trade`; at its flatten bar,
      whether at the stop or at the adverse extreme), found from the trade's live slot and the day's windows
      (`triggers.rules_for`, `triggers.flatten_bar`), as the walk found it;
    * `gap_over` -- **the gap rebook**: a stop exit the walk reached (not a window's booking) on a bar whose open lies
      beyond the stop by `gap_over` ticks (more than S adverse ticks from the fill; 0 otherwise), and `excess_gap` =
      excess - gap_over / S (the gross the open's distance; the stop's one exit tick as now; r0 unchanged). A stop
      touched within a bar, a target and a flatten are not rebooked, nor a resting fill's stop on its own fill bar
      (that bar opened before the position existed: the red team's m-3);
    * `unread_beyond` -- an exit booked on a flatten bar the walk did not read (a window's flatten bar; the bars ending
      15:09 and 15:10 after the 15:10 flatten) that opened beyond the trade's target (more than T favourable ticks) or
      its stop (more than S adverse ticks) -- section 9 (d) 1's residual (an interpretation: "beyond" is strict for
      both barriers, as the gap rebook's);
    * `held` -- the minutes from the fill (its bar's open) to the exit (its bar's end);
    * `fill_touch` -- a resting fill whose fill bar touched the stop (the fill-bar rule's reach)."""
    S, Tt, d, e = int(t["stop_ticks"]), int(t["target_ticks"]), int(t["side"]), float(t["fill_price"])
    j = int(t["exit_slot"])

    def adv(x: float) -> int:
        return int(round(d * (e - float(x)) / W.TICK))

    booked = False
    if bool(t["window_flatten"]):
        er = T.rules_for(int(t["live"]), ctx, T.JOURNEY)
        fb = T.flatten_bar(o, er, T.JOURNEY)
        booked = fb is not None and j == int(fb) and j > int(er.walk_end)
    over = 0
    own_bar = bool(t["resting"]) and j == int(t["fill_slot"]) + 1     # the red team's m-3: no gap before the fill
    if t["kind"] == "s" and not booked and not own_bar and 0 <= j < len(o) and math.isfinite(o[j]):
        over = max(0, adv(o[j]) - S)
    if booked:
        unread = [j]
    elif t["kind"] == "f" and not bool(t["window_flatten"]):
        unread = [b for b in W.FLATTEN_BARS if int(T.JOURNEY.walk_end) < b < len(o)]
    else:
        unread = []
    beyond = any(math.isfinite(o[b]) and (adv(o[b]) > S or -adv(o[b]) > Tt) for b in unread)
    fbar = int(t["fill_slot"]) + 1
    touch = False
    if bool(t["resting"]) and 0 <= fbar < len(o):
        x = l[fbar] if d > 0 else h[fbar]
        touch = bool(math.isfinite(x) and adv(x) >= S)
    ex = t.get("excess")
    return {"window_booked": bool(booked), "gap_over": int(over), "unread_beyond": bool(beyond),
            "excess_gap": None if ex is None else float(ex) - over / S, "held": int(j - int(t["fill_slot"])),
            "fill_touch": touch}


@lru_cache(maxsize=1)
def contract_terms() -> dict[str, tuple[float, float]]:
    """{instrument: (tick value, round turn)} for MNQ and NQ (`modes_terms.tick_values()`, `topstep_round_turn()`)."""
    from extended import modes_terms as MT

    tv = MT.tick_values()
    mnq, nq = MT.topstep_round_turn()
    return {"MNQ": (float(tv["MNQ"]), float(mnq)), "NQ": (float(tv["NQ"]), float(nq))}


_KIND_OF = {c: k for k, c in W.KIND_CODE.items()}


def trade_dollars(t: Mapping[str, Any], terms: Mapping[str, tuple[float, float]]) -> dict[str, float]:
    """One trade's dollars after costs at one contract of each instrument: (gross ticks - the entry's ticks - the exit's
    ticks, `walker.EXIT_TICKS` by kind) x the tick value - the round turn (`usd_mnq`, `usd_nq`)."""
    net = (float(t["gross_ticks"]) - W.Costs(0.0).entry_ticks(str(t["order_kind"]))
           - float(W.EXIT_TICKS[_KIND_OF[str(t["kind"])]]))
    return {f"usd_{c.lower()}": net * tv - rt for c, (tv, rt) in terms.items()}


@lru_cache(maxsize=4096)
def _walk_net(S: int, g: int, n: int, s: int, entry: float) -> float | None:
    from extended import three_way_redraw as RD

    got = RD.walk_net(int(S), int(g), WALK_NO_ACCOUNT, int(n), int(s), entry=entry, x_target=0,
                      x_stop=W.STOP_EXIT_TICKS, x_flat=W.EXIT_TICKS[W.FLATTEN])
    return None if got is None else float(got[1])


def walk_net_r(t: Mapping[str, Any], closes: np.ndarray, costs: W.Costs) -> float:
    """Section 9's beside line for one trade: `three_way_redraw.walk_net`'s net expectation (R-10's stopped walk; L = l,
    no account; x_flat the flatten's least cost) in R, its fee charged as r0's: net ticks / S - fee / (S tv). T the
    minutes from the fill to the bar ending 15:08 CT; sigma `three_way_baseline.alert_sigma` over the 60 bars
    (`h4_coin_source.SIGMA_LOOKBACK_BARS`) whose end lies at or before the alert; the step and steps by
    `walk_step`, `walk_steps` at `three_way_journey.WALK_MAX`. NaN when sigma is unreadable (fewer than two bars)."""
    from extended import h4_coin_source as HC
    from extended import three_way_baseline as TWB
    from extended import three_way_journey as J
    from extended import three_way_redraw as RD

    S, g, fill = int(t["stop_ticks"]), int(t["target_ticks"]), int(t["fill_slot"])
    span = int(T.JOURNEY.walk_end) - fill
    c = np.asarray(closes, dtype=float)
    ok = np.isfinite(c)
    if span <= 0:
        return float("nan")
    try:
        sigma = TWB.alert_sigma(np.arange(c.size)[ok], c[ok], decision=int(t["alert"]),
                                lookback=int(HC.SIGMA_LOOKBACK_BARS), tick=W.TICK)
    except ValueError:
        return float("nan")
    if not sigma > 0:
        return float("nan")
    s = RD.walk_step(sigma, span, J.WALK_MAX)
    n = RD.walk_steps(sigma, span, s)
    net = _walk_net(S, g, n, s, float(costs.entry_ticks(str(t["order_kind"]))))
    if net is None:
        return float("nan")
    return net / S - float(costs.fee_micro_eq) / (S * float(costs.tick_value))


def walk_net_beside(env: "Env", trades: Sequence[Mapping[str, Any]]) -> dict[str, float]:
    """A pick's `walk_net` beside r0: the mean of `walk_net_r` over its trades (those with sigma readable), their
    count, and the mean r0 of the same trades."""
    at = {d: i for i, d in enumerate(env.data.hist.days)}
    got = []
    for t in trades:
        _o, _h, _l, c = env.data.hist.day(at[t["date"]])
        x = walk_net_r(t, c, env.costs(int(t["stop_ticks"])))
        if math.isfinite(x):
            got.append((x, float(t["r0"])))
    return {"walk_net_r": _mean([a for a, _ in got]), "walk_net_n": len(got), "r0_walked": _mean([b for _, b in got])}


def book_variant(env: Env, v: TSS.Variant, built: Built, cached: _Cached, days: Sequence[int],
                 k_values: Mapping[str, float | None], check_day: Callable[[str], None]) -> dict[str, Any]:
    """Every session of `days` booked for one variant: its trades (each with `trade_extras` and the day's T_ny) and
    its counts (the stand-aside offers and days by reason among them)."""
    book = TB.Book()
    side_trig = built.trigger
    trades, counts = [], {"refused": 0, "skipped": 0, "stood_aside": 0, "admitted": 0}
    aside: dict[str, int] = {}
    aside_days: dict[str, int] = {}
    for i in days:
        day = env.data.hist.days[i]
        check_day(day)
        ctx = env.ctx(built.trigger, i)

        def stop_of(off, day=day):
            s = session_of(off.live, day)                            # T_s(d) and the k range: the S1 session's
            k = k_values.get(k_key(lever_of(off.live, day), v.k, v.w))   # the cap: the lever session's k*(1) (n-1)
            if k is None or not math.isfinite(float(k)):
                return None, "no_ceiling", None
            tr = env.trail(day, s)
            S, why = TB.stop_for(float(k), tr, env.caps)
            return S, why, (float(k) * tr if math.isfinite(tr) else None)

        d = TB.book_day(cached, lambda o: SD.trigger_side(side_trig, built.rule, o).side, env.data, i, ctx,
                        w=v.w, costs=env.costs, book=book, variant=v.id, stop_of=stop_of, rule=str(built.rule))
        o, h, l, _c = env.data.hist.day(i)
        t_ny = env.trail(day, "ny")
        for t in d.trades:
            t.update(trade_extras(t, o, h, l, ctx), trail_ny=t_ny)
            t.update(trade_dollars(t, env.terms()))
        trades += d.trades
        counts["refused"] += len(d.refused)
        counts["skipped"] += len(d.skipped)
        counts["stood_aside"] += len(d.stood_aside)
        counts["admitted"] += int(d.admitted)
        for why in {str(r) for _, r in d.stood_aside}:
            aside_days[why] = aside_days.get(why, 0) + 1
        for _, r in d.stood_aside:
            aside[str(r)] = aside.get(str(r), 0) + 1
    counts["aside"] = aside
    counts["aside_days"] = aside_days
    return {"trades": trades, "counts": counts}


def _balanced_of(trades: Sequence[Mapping[str, Any]], years: Sequence[str], key: str = "excess") -> ST.Balanced:
    return ST.balanced([t[key] for t in trades], [int(t["side"]) for t in trades], [str(t["year"]) for t in trades],
                       [t["date"] for t in trades], [TB.week_key(t["date"]) for t in trades], Y=tuple(years))


def _mean(xs: Sequence[float]) -> float:
    return float(np.mean(xs)) if len(xs) else float("nan")


def _rr(trades: Sequence[Mapping[str, Any]]) -> float:
    """The realised reward-to-risk: the mean winning net R over the mean losing net R's size."""
    w = [float(t["net_r"]) for t in trades if float(t["net_r"]) > 0]
    lo = [float(t["net_r"]) for t in trades if float(t["net_r"]) < 0]
    return _mean(w) / abs(_mean(lo)) if w and lo else float("nan")


def _dollar_cols(trades: Sequence[Mapping[str, Any]], suffix: str) -> dict[str, float]:
    """The dollars after costs at one MNQ and one NQ: the mean a trade and the sum."""
    out = {}
    for c in ("mnq", "nq"):
        xs = [float(t[f"usd_{c}"]) for t in trades if t.get(f"usd_{c}") is not None]
        out[f"usd_{c}{suffix}"] = _mean(xs)
        out[f"usd_{c}_sum{suffix}"] = float(sum(xs))
    return out


def _tercile_cols(tt: Sequence[Mapping[str, Any]], years: Sequence[str], k: int) -> dict[str, Any]:
    """Section 12's columns within one volatility tercile (the red team's m-5): the trades, e_bal with its SE, the
    pooled excess, the win rate, the realised reward-to-risk, the expectancy in R and the dollars."""
    nan = float("nan")
    b = _balanced_of(tt, years) if tt else None
    out = {f"trades_t{k}": len(tt), f"e_bar_t{k}": _mean([float(t["excess"]) for t in tt]),
           f"e_bal_t{k}": b.e_bal if b is not None and b.defined else nan,
           f"se_t{k}": b.se if b is not None and b.defined else nan,
           f"win_rate_t{k}": (sum(1 for t in tt if t["kind"] == "t") / len(tt)) if tt else nan,
           f"rr_t{k}": _rr(tt), f"expectancy_r_t{k}": _mean([float(t["net_r"]) for t in tt])}
    out.update(_dollar_cols(tt, f"_t{k}"))
    return out


def summary(v: TSS.Variant, trades: Sequence[Mapping[str, Any]], years: Sequence[str], *,
            terciles: Sequence[float] | None = None, drift: Mapping[str, float] | None = None) -> dict[str, Any]:
    """One variant's row on one half's years (the module docstring's result columns)."""
    nan = float("nan")
    b = _balanced_of(trades, years)
    s = ST.clustered([t["excess"] for t in trades], [t["date"] for t in trades],
                     [TB.week_key(t["date"]) for t in trades])
    kl = ST.k_lines(trades, years)
    first: dict[str, Mapping[str, Any]] = {}
    for t in trades:
        first.setdefault(t["date"], t)
    single = list(first.values())
    bs = _balanced_of(single, years)
    wins = [t for t in trades if t["kind"] == "t"]
    stops = [t for t in trades if t["kind"] == "s" and not t["window_booked"]]
    gapped = [t for t in stops if int(t["gap_over"]) > 0]
    bg = _balanced_of(trades, years, "excess_gap")
    unread = [t for t in trades if t["unread_beyond"]]
    resting = [t for t in trades if t["resting"]]
    row = {"variant": v.id, "category": v.category, "exposed": bool(v.exposed), "k": v.k, "w": v.w,
           "trades": b.n, **{f"trades_{y}": kl["trades_by_year"][y] for y in years},
           "e_bal": b.e_bal, "se": b.se, "se_s": b.se_s, "se_w": b.se_w, "G": b.G, "se_by": b.by, "n_eff": b.n_eff,
           "s2": b.s2, "lb": ST.lb(b) if b.defined else nan,
           "p_lb": ST.p_value(b.e_bal, b.se, b.G) if b.defined else nan,
           "score": ST.score(b.e_bal, b.se, v.w) if b.defined else nan,
           **{f"e_bal_{y}": b.e_bal_y[str(y)] for y in years},
           "e_bar": s.e_bar, "se_pooled": s.se, "se_s_pooled": s.se_s, "se_w_pooled": s.se_w,
           "win_rate": len(wins) / len(trades) if trades else nan, "rr": _rr(trades),
           "expectancy_r": _mean([float(t["net_r"]) for t in trades]),
           "flat_share": kl["flat_share"], "risk_share": kl["risk_share"], "k1": kl["k1"], "k2": kl["k2"],
           "k3": kl["k3"], "passes": kl["passes"], "trades_single": len(single), "e_bal_single": bs.e_bal,
           "se_single": bs.se, "e_bar_single": _mean([float(t["excess"]) for t in single]),
           "win_rate_single": (sum(1 for t in single if t["kind"] == "t") / len(single)) if single else nan,
           "gap_stops": len(gapped), "gap_share": len(gapped) / len(stops) if stops else nan,
           "e_bal_gap": bg.e_bal, "se_gap": bg.se, **{f"e_bal_gap_{y}": bg.e_bal_y[str(y)] for y in years},
           "unread_flat_n": len(unread), "unread_flat_excess": float(sum(float(t["excess"]) for t in unread)),
           "fill_touch_share": (sum(1 for t in resting if t["fill_touch"]) / len(resting)) if resting else nan,
           **_dollar_cols(trades, ""),
           "label": EXPOSED_LABEL}
    for y in years:
        ty = [t for t in trades if str(t["year"]) == str(y)]
        row[f"win_rate_{y}"] = (sum(1 for t in ty if t["kind"] == "t") / len(ty)) if ty else nan
        row[f"rr_{y}"] = _rr(ty)
        row[f"expectancy_r_{y}"] = _mean([float(t["net_r"]) for t in ty])
        row[f"flat_share_{y}"] = kl["flat_by_year"][y]
        row.update(_dollar_cols(ty, f"_{y}"))
        row[f"mu_{y}"] = float((drift or {}).get(str(y), nan))
        for sd, nm in ST.SIDE_NAMES.items():
            ts = [t for t in ty if int(t["side"]) == sd]
            row[f"trades_{nm}_{y}"] = len(ts)
            row[f"e_{nm}_{y}"] = b.means[(sd, str(y))]
            row[f"held_{nm}_{y}"] = _mean([float(t["held"]) for t in ts])
            row[f"held_per_stop_{nm}_{y}"] = _mean([float(t["held"]) / float(t["stop_ticks"]) for t in ts])
    if terciles is not None:
        lo, hi = float(terciles[0]), float(terciles[1])
        for k, (a, z) in enumerate(((-math.inf, lo), (lo, hi), (hi, math.inf)), start=1):
            tt = [t for t in trades if math.isfinite(float(t["trail_ny"])) and a < float(t["trail_ny"]) <= z]
            row.update(_tercile_cols(tt, years, k))
    return row


def year_drift(hist: T.History, days: Sequence[int]) -> dict[str, float]:
    """Each year's drift mu_y in ticks a minute (section 12, the red team's n-1), from the bars alone: over the
    year's sessions read, the summed change in ticks from the open of the bar stamped 08:30 CT to the close of the bar
    ending 15:10 CT, over the summed minutes of those spans; a session missing either bar is left out (an
    interpretation). A difference, no price level, no trade's outcome."""
    a, z = W.slot(8, 30) + 1, W.slot(15, 10)
    num: dict[str, float] = {}
    den: dict[str, float] = {}
    for i in days:
        o, _h, _l, c = hist.day(i)
        if z >= len(c) or not (math.isfinite(o[a]) and math.isfinite(c[z])):
            continue
        y = str(hist.days[i])[:4]
        num[y] = num.get(y, 0.0) + float(round((c[z] - o[a]) / W.TICK))
        den[y] = den.get(y, 0.0) + float(z - (a - 1))
    return {y: num[y] / den[y] for y in sorted(num) if den[y] > 0}


def n_req(m: int, w: float) -> float:
    z = NormalDist().inv_cdf
    return float(w) * (z(1 - 0.025 / m) + z(0.80)) ** 2 / ((1 + float(w)) ** 2 * 0.02 ** 2)


# ------------------------------------------------------------------------------------------------ stage A


def _choice_days(env: Env) -> list[int]:
    return [i for i, d in enumerate(env.data.hist.days) if TSS.CHOICE_START <= d <= TSS.CHOICE_END]


def stage_a_static(env: Env) -> dict[str, Any]:
    """Stage A's bar-derived fields except RL3's cutoffs (section 5, 4, 6.7, 6.8): the k range, k values, ceilings,
    terciles and thresholds, on the choice years only."""
    t = env.table.assign(date=env.table["date"].astype(str))
    ch = ((t["date"] >= TSS.CHOICE_START) & (t["date"] <= TSS.CHOICE_END)).to_numpy()
    floor, cap = int(env.caps["floor_ticks"]), int(env.caps["cap_ticks"])
    k_range: dict[str, Any] = {}
    for s in SESSIONS:
        pop = ch & t[f"pop_{s}"].to_numpy(bool) & np.isfinite(t[f"trail_{s}"].to_numpy(float))
        T_s = t.loc[pop, f"trail_{s}"].to_numpy(float)
        if T_s.size == 0:
            k_range[s] = None
            continue
        kmin, kmax = S1.k_bounds(T_s, floor, cap)
        kr = S1.k_range(kmin, kmax, S1.SHARE)
        k_range[s] = None if not math.isfinite(kr["k_lo"]) else [float(kr["k_lo"]), float(kr["k_hi"])]
    ceil = env.providers.ceilings(env.data, {s: tuple(v) for s, v in k_range.items() if v is not None}, env.table)
    ceilings, k_values = k_values_of(k_range, ceil)
    ny = t.loc[ch & t["pop_ny"].to_numpy(bool), "trail_ny"].to_numpy(float)
    ny = ny[np.isfinite(ny)]
    terciles = [S1.quantile(ny, 1 / 3), S1.quantile(ny, 2 / 3)]
    days = _choice_days(env)
    marks = env.data.marks
    em = [k for k, m in enumerate(marks) if SRC.ALERT_0930 <= m <= SRC.ALERT_1300]
    vm = [k for k, m in enumerate(marks) if SRC.ALERT_0900 <= m <= SRC.ALERT_1300]
    e = np.abs(env.data.feats["ext_ma60"][np.ix_(days, em)]).ravel()
    vv = env.data.feats["vol_5"][np.ix_(days, vm)].ravel()
    e, vv = e[np.isfinite(e)], vv[np.isfinite(vv)]
    x_q = {q: S1.quantile(e, float(q)) for q in dict(dict(TSS.GRID)["ext"])["q"]}
    v_q = {q: S1.quantile(vv, float(q)) for q in dict(dict(TSS.GRID)["vsurge"])["q"]}
    return {"k_range": k_range, "ceilings": ceilings, "k_values": k_values, "terciles": terciles, "x_q": x_q,
            "v_q": v_q}


def k_values_of(k_range: Mapping[str, Any], ceil: Mapping[tuple[str, float], float | None]
                ) -> tuple[dict[str, float | None], dict[str, float | None]]:
    """(the ceilings, the k values), both keyed by lever session (the lead's ruling on n-1): each lever session's
    k*(1) (`ceil`, keyed (lever session, w); a lever session absent has none), and k_j' = min(k_j, k*(1) of that lever
    session) with k_j from its S1 session's k range -- none when the range or the ceiling is none."""
    ceilings = {f"{ls}|{TSS.W_LABELS[w]}": (None if ceil.get((ls, w)) is None else float(ceil[(ls, w)]))
                for ls in LEVER_SESSIONS for w in TSS.WS}
    k_values: dict[str, float | None] = {}
    for ls in LEVER_SESSIONS:
        kr = k_range.get(S1.LEVER_SESSIONS[ls])
        for kn, (a, b) in zip(TSS.K_NAMES, ((2 / 3, 1 / 3), (1 / 3, 2 / 3))):
            for w in TSS.WS:
                c = ceilings[f"{ls}|{TSS.W_LABELS[w]}"]
                if kr is None or c is None:
                    k_values[k_key(ls, kn, w)] = None
                    continue
                k = kr[0] ** a * kr[1] ** b
                k_values[k_key(ls, kn, w)] = float(min(k, c))
    return ceilings, k_values


def bracket_collapse(k_values: Mapping[str, float | None], vs: Sequence[TSS.Variant]) -> dict[str, Any]:
    """Reporting only (the red team's observation on the pinned rule; the rule unchanged): the settings whose two
    capped brackets are equal, k_1' = k_2' (both capped at the lever session's k*(1)). A setting is a (setting, w)
    pair -- its two brackets k_1 and k_2. `by_lever_session`: per lever session and w, True / False (None when either
    bracket is none); `settings_by_lever_session`: per lever session, the number of settings collapsed there;
    `settings_collapsed`: the number collapsed in every lever session where both brackets exist (and in one at least).
    k does not vary with the trigger's setting, so a lever session's answer holds for every setting at that w."""
    by: dict[str, bool | None] = {}
    for ls in LEVER_SESSIONS:
        for w in TSS.WS:
            a, b = (k_values.get(k_key(ls, kn, w)) for kn in TSS.K_NAMES)
            by[f"{ls}|{TSS.W_LABELS[w]}"] = None if a is None or b is None else bool(a == b)
    pairs = sorted({(v.setting_id, float(v.w)) for v in vs})
    per = {ls: sum(1 for _, w in pairs if by[f"{ls}|{TSS.W_LABELS[w]}"]) for ls in LEVER_SESSIONS}
    every = 0
    for _, w in pairs:
        f = [by[f"{ls}|{TSS.W_LABELS[w]}"] for ls in LEVER_SESSIONS]
        every += int(any(x for x in f) and not any(x is False for x in f))
    return {"by_lever_session": by, "settings_by_lever_session": per, "settings_collapsed": every,
            "settings": len(pairs)}


def check_lever_ceilings(recomputed: Mapping[str, Any], freeze: Mapping[str, Any],
                         run1_params: Mapping[str, Any]) -> None:
    """The red team's n-2: each lever session's k*(1) (or none), for every lever session and w, as run 1's manifest
    (`lever_ceilings`) and the freeze file (stage A's `ceilings`) carry it, equals run 2's recompute (canonical JSON)."""
    want = sorted(f"{ls}|{TSS.W_LABELS[w]}" for ls in LEVER_SESSIONS for w in TSS.WS)
    got = recomputed.get("ceilings") or {}
    m, fz = run1_params.get("lever_ceilings"), (freeze.get("stage_a") or {}).get("ceilings")
    if not isinstance(m, Mapping) or not isinstance(fz, Mapping) or sorted(got) != want:
        raise RunRefused("REFUSED (n-2): run 1's manifest and the freeze file carry each lever session's k*(1)")
    canon = (lambda x: json.dumps(FZ._canon({k: x.get(k) for k in want}), sort_keys=True))
    if sorted(m) != want or sorted(fz) != want or not canon(got) == canon(m) == canon(fz):
        raise RunRefused("REFUSED (n-2): a lever session's k*(1) recomputed differs from run 1's manifest or the "
                         "freeze file")


def _cutoff_search(env: Env, v: TSS.Variant, static: Mapping[str, Any], grant: Any,
                   days: Sequence[int]) -> tuple[int | None, dict]:
    """RL3's cutoff for one ticket variant (RL3 7.2 on the choice years): the latest of 14:30 ... 10:00 at which K2
    holds, read from the flatten shares alone; its booking at that cutoff (or at 10:00 when none holds)."""
    res: dict = {}
    for c in sorted(T.RL3_CUTOFFS, reverse=True):
        b = build(v, static, grant, cutoff=c)
        res = book_variant(env, v, b, _Cached(b.trigger), days, static["k_values"], _choice_check)
        if ST.k_lines(res["trades"], TSS.CHOICE_YEARS)["k2"]:
            return int(c), res
    return None, res


def _unit_state(env: Env, static: Mapping[str, Any], grant: Any) -> dict[str, Any]:
    return {"env": env, "static": static, "grant": grant}


def _setting_unit(state: Mapping[str, Any], vs: Sequence[TSS.Variant]) -> list[tuple[str, int | None, dict]]:
    """One unit of run 1 (a pool's unit): the brackets `vs` of one setting over every choice-year session, booked in
    order (a ticket variant through its cutoff search), the setting's offers computed once a session. A setting's
    sessions are not split across units: the book rotates its five accounts across sessions, so a variant's sessions
    depend on one another (an interpretation of "setting-sessions" as the unit of the lead's addition)."""
    env, static, grant = state["env"], state["static"], state["grant"]
    days = _choice_days(env)
    out, cached = [], None
    for v in vs:
        if needs_cutoff(v):
            cut, res = _cutoff_search(env, v, static, grant, days)
        else:
            b = build(v, static, grant)
            if cached is None:
                cached = _Cached(b.trigger)
            cut, res = None, book_variant(env, v, b, cached, days, static["k_values"], _choice_check)
        out.append((v.id, cut, res))
    return out


def setting_units(vs: Sequence[TSS.Variant]) -> list[list[TSS.Variant]]:
    """`vs` grouped by setting, in their order (a setting's brackets in one unit)."""
    units: list[list[TSS.Variant]] = []
    for v in vs:
        if units and units[-1][0].setting_id == v.setting_id:
            units[-1].append(v)
        else:
            units.append([v])
    return units


def book_units(env: Env, static: Mapping[str, Any], grant: Any, units: Sequence[Sequence[TSS.Variant]], *,
               workers: int = 1, log: Callable[[str], None] | None = None,
               peaks: dict[int, float] | None = None) -> dict[str, tuple[int | None, dict]]:
    """Every unit booked over `workers` processes; {variant id: (cutoff, booking)}. At one worker the grant is the
    door's; above one no grant crosses (ts_pool): the workers' sources refuse any session from 2022-01-03 on, and
    every session is checked against the choice years (`_choice_check`) in either case."""
    got: dict[str, tuple[int | None, dict]] = {}
    t0 = time.perf_counter()
    step = max(2 * int(workers), 4)
    with TP.Pool(workers, init=_unit_state, initargs=(env, static, grant if int(workers) == 1 else None)) as pool:
        for a in range(0, len(units), step):
            for res in pool.map(_setting_unit, units[a:a + step]):
                for vid, cut, r in res:
                    got[vid] = (cut, r)
            if log:
                log(f"booked {min(a + step, len(units))} of {len(units)} units, {time.perf_counter() - t0:.0f} s, "
                    f"peak {pool.peak_mb():.0f} MB a process")
        if peaks is not None:
            for pid, pk in pool.peaks_mb.items():
                peaks[pid] = max(peaks.get(pid, 0.0), pk)
    return got


def rl3_cutoffs(env: Env, static: Mapping[str, Any], grant: Any, *,
                workers: int = 1) -> tuple[dict[str, int | None], dict[str, dict]]:
    """RL3's cutoff per `rl3` and `pdhl` ticket variant, and each one's booking at its cutoff (`_cutoff_search`)."""
    vs = [v for v in TSS.variants() if needs_cutoff(v)]
    got = book_units(env, static, grant, setting_units(vs), workers=workers)
    return {v.id: got[v.id][0] for v in vs}, {v.id: got[v.id][1] for v in vs}


def stage_a(env: Env, grant: Any, *, workers: int = 1) -> tuple[dict[str, Any], dict[str, dict]]:
    static = stage_a_static(env)
    cuts, booked = rl3_cutoffs(env, static, grant, workers=workers)
    return {**static, "cutoffs": cuts}, booked


def _choice_check(day: str) -> None:
    if not TSS.CHOICE_START <= day <= TSS.CHOICE_END:
        raise TR.RankingYearsRefused(f"REFUSED: run 1 refuses the session {day} (ts_choose: {TSS.CHOICE_START} to "
                                     f"{TSS.CHOICE_END})")


def check_trade_session(day: str) -> None:
    """Run 2 books a trade only on 2022-01-03 to 2023-12-29 (section 4; the look-back is for the normalisers)."""
    if not TSS.RANK_START <= day <= TSS.RANK_END:
        raise TR.RankingYearsRefused(f"REFUSED: run 2 books no trade on {day} (its trades lie in {TSS.RANK_START} to "
                                     f"{TSS.RANK_END})")


# ------------------------------------------------------------------------------------------------ the reporting files


def trades_frame(booked: Sequence[tuple[TSS.Variant, Sequence[Mapping[str, Any]]]]) -> pd.DataFrame:
    """The trade-level file (section 12): every trade of every variant read, in the variants' order, each with its
    variant's id, category and k name; `TRADE_DROPPED` left out (the fill price, a price level; w, constant at 1 under
    F-15 and named by the variant id, whose ratios trip the price-level guard's pair rule)."""
    rows = []
    for v, trades in booked:
        for t in trades:
            r = {k: x for k, x in t.items() if k not in TRADE_DROPPED}
            r.update(variant=v.id, category=v.category, k_name=v.k)
            rows.append(r)
    return pd.DataFrame(rows)


def variant_rows(vs: Sequence[TSS.Variant], *, run: str, role: str, years: Sequence[str], block: int,
                 stage: Mapping[str, int] | None = None) -> list[dict[str, Any]]:
    """`results/variants.jsonl`'s rows (CHARTER 3.3 (f), section 8): one a variant read, with its exposure, the years
    it was read on and the run; the declaration's block as the seed; the label `exposed: not a confirmation`."""
    out = []
    for v in vs:
        p = {"variant": v.id, "category": v.category, "setting": v.setting_id, "axes": dict(v.axes), "k": v.k,
             "w": float(v.w), "exposed": bool(v.exposed), "years": list(years), "run": run, "role": role,
             "_declaration_sha256": TSS.DECLARATION_SHA256}
        if stage and v.id in stage:
            p["stage"] = int(stage[v.id])
        out.append({"prereg_id": TSS.DECLARATION_ID, "params": p, "seed": int(block), "label": EXPOSED_LABEL})
    return out


def _default_variants_writer(rows: Sequence[Mapping[str, Any]], folder: Path) -> Path:
    from extended import survey as SV

    return SV.vendored_variants_writer(rows, Path(folder))


def _sha_file(p: Path | str) -> str:
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


# ------------------------------------------------------------------------------------------------ run 1


Writer = Callable[[pd.DataFrame, str, Mapping[str, Any]], tuple[Path, Path]]


def _staged_reads(vs: Sequence[TSS.Variant]) -> tuple[list[TSS.Variant], list[TSS.Variant]]:
    """Stage 1 of the staged fallback: each setting's bracket (k_1, w = 1); and the ticket variants (every bracket of
    an `rl3` or `pdhl` ticket setting), whose bookings stage A needs for RL3's cutoffs (section 5) whatever is read."""
    first = [v for v in vs if (v.k, v.w) == TSS.STAGED_BRACKET]
    return first, [v for v in vs if needs_cutoff(v) and (v.k, v.w) != TSS.STAGED_BRACKET]


def check_calibration(repo: Path | str | None = None) -> dict[str, Any]:
    """Section 17a's calibration gate before run 1 (the red team's n-4; section 11's stage 0 and section 16's refusal
    made code): refuses unless `results/ts15_screen_calibration.csv` verifies by its manifest
    (`extended.results.verify_result`), its manifest records `passed` true among its parameters, `prereg_id` this
    declaration's id and `seed` this declaration's block (section 14) -- so F-14's record under its own name
    (`results/ts_screen_calibration.csv`, E-394) can never stand in for it. Returns what it verified (the record's
    path, sha256 and commit), which run 1 writes in its manifest. Imports the vendored writer's reader: call it in a
    run's own process (the clean run's), never in the test runner's."""
    from extended import results as RES

    root = Path(repo or TSS.ROOT)
    rel = f"results/{CALIBRATION_NAME}.csv"
    csv = root / rel
    ok, msg = RES.verify_result(csv)
    if not ok:
        raise RunRefused(f"REFUSED (stage 0): the calibration record {rel} does not verify by its manifest: {msg}")
    man = RES.read_manifest(csv)
    params = dict(man.parameters or {})
    if params.get("passed") is not True:
        raise RunRefused(f"REFUSED (stage 0): the calibration record {rel} did not pass (its manifest's `passed` is "
                         f"{params.get('passed')!r}); the screen does not run (section 17)")
    if man.prereg_id != TSS.DECLARATION_ID:
        raise RunRefused(f"REFUSED (stage 0): the calibration record {rel} is {man.prereg_id!r}'s, not "
                         f"{TSS.DECLARATION_ID}'s")
    if man.seed is None or int(man.seed) != int(TSS.seed_block(root)):
        raise RunRefused(f"REFUSED (stage 0): the calibration record {rel} was not drawn on this declaration's block "
                         "(section 14)")
    for k, want in CALIBRATION_SIZES.items():                             # the red team's m-2, (1)
        if params.get(k) != want:
            raise RunRefused(f"REFUSED (stage 0): the calibration record {rel} has {k} = {params.get(k)!r}, not "
                             f"section 17's {want}")
    if params.get("declaration_sha256") != TSS.DECLARATION_SHA256:          # (2)
        raise RunRefused(f"REFUSED (stage 0): the calibration record {rel} names another declaration sha256")
    rows = pd.read_csv(csv, float_precision="round_trip")
    if record_verdict(rows) is not True:                                    # (4)
        raise RunRefused(f"REFUSED (stage 0): the calibration record {rel}'s own rows do not give a pass (its "
                         "manifest's `passed` disagrees with the verdict recomputed from them)")
    check_calibrated_code(root, man.git_commit)                             # (3)
    return {"calibration": rel, "sha256": man.sha256, "git_commit": man.git_commit}


def record_verdict(rows: pd.DataFrame) -> bool:
    """Section 17's verdict recomputed from a calibration record's rows alone (`ts_calibration.verdict`): per (world,
    statistic, w), R from its rate rows, each rate at most `band_hi(level, R)`, the mean at most its row's `band_hi`."""
    from extended import ts_calibration as CAL

    lines: dict[tuple[str, str, float], dict[str, Any]] = {}
    for (world, stat, w), g in rows.groupby(["world", "statistic", "w"], sort=False):
        rate, mean = g[g["section"] == "rate"], g[g["section"] == "mean"]
        if rate.empty or mean.empty:
            continue
        R = int(float(rate["R"].iloc[0]))
        rate_ok = all(float(x) <= CAL.band_hi(float(a), R) for a, x in zip(rate["level"], rate["value"]))
        rate_ok = rate_ok and sorted(float(a) for a in rate["level"]) == sorted(float(a) for a in CAL.LEVELS)
        m, hi = float(mean["value"].iloc[0]), float(mean["band_hi"].iloc[0])
        mean_ok = bool(m <= hi)
        lines[(str(world), str(stat), float(w))] = {"R": R, "rate_ok": bool(rate_ok), "mean_ok": mean_ok,
                                                    "passes": bool(rate_ok and mean_ok)}
    return bool(CAL.verdict(lines))


def _blob(root: Path, rev: str, rel: str) -> str | None:
    r = subprocess.run(["git", "rev-parse", f"{rev}:{rel}"], cwd=str(root), capture_output=True, text=True)
    return r.stdout.strip() if r.returncode == 0 else None


def check_calibrated_code(root: Path | str, commit: str | None) -> None:
    """The record's commit holds the same blobs as HEAD, and HEAD's as the working tree, for `CALIBRATED_CODE` (the
    red team's m-2, (3)): a statistic, book or walk changed after the calibration refuses run 1."""
    root = Path(root)
    if not commit:
        raise RunRefused("REFUSED (stage 0): the calibration record names no commit")
    for rel in CALIBRATED_CODE:
        a, b = _blob(root, str(commit), rel), _blob(root, "HEAD", rel)
        r = subprocess.run(["git", "hash-object", rel], cwd=str(root), capture_output=True, text=True)
        c = r.stdout.strip() if r.returncode == 0 else None
        if a is None or a != b or b != c:
            raise RunRefused(f"REFUSED (stage 0): {rel} at the calibration record's commit is not the file at HEAD "
                             "and in the tree: the record did not validate this code")


def check_same_calibration(params: Mapping[str, Any], got: Mapping[str, Any] | None) -> None:
    """The red team's m-1: run 1's manifest names the calibration record the gate verifies now, by sha256."""
    want = (params.get("calibration") or {}).get("sha256") if isinstance(params.get("calibration"), Mapping) else None
    have = (got or {}).get("sha256")
    if not want or not have or str(want) != str(have):
        raise RunRefused("REFUSED (stage 0): run 1's manifest does not name the verified calibration record by sha256 "
                         f"(run 1's {want!r}, the record's {have!r})")


def _gate_of(gate: Callable[[], Mapping[str, Any] | None] | None, repo: Path | str | None = None) -> Mapping[str, Any]:
    """The calibration gate: `check_calibration` on the tree, or a unit test's `gate` -- refused inside a clean run
    (the red team's m-1: no hook bypasses stage 0 in production)."""
    from extended import CLEAN_RUN_ENV

    if gate is not None:
        if os.environ.get(CLEAN_RUN_ENV):
            raise RunRefused("REFUSED (stage 0): a test's calibration gate inside a clean run")
        return dict(gate() or {})
    return check_calibration(repo)


def freeze_check(repo: Path | str, manifest_rel: str, read_params: Callable[[Path], Mapping[str, Any]], *,
                 gate: Callable[[], Mapping[str, Any] | None] | None = None) -> dict[str, Any]:
    """The lead's freeze-row check of the calibration (the red team's m-1): `check_calibration` re-run, and run 1's
    manifest naming the same record by sha256."""
    got = _gate_of(gate, repo)
    check_same_calibration(read_params(Path(repo) / manifest_rel), got)
    return dict(got)


def run1(door: TR.Door, providers: Providers, writer: Writer, *, run: str, out_dir: Path | str,
         variants: Sequence[TSS.Variant] | None = None, log: Callable[[str], None] | None = None,
         workers: int = 1, staged: bool = False, peaks: dict[int, float] | None = None,
         gate: Callable[[], Mapping[str, Any] | None] | None = None,
         variants_writer: Callable[[Sequence[Mapping[str, Any]], Path], Any] | None = None) -> dict[str, Any]:
    """Run 1 (section 16 item 2): the calibration gate first (`gate`, default `check_calibration` on this tree -- a
    unit test passes its own, on synthetic bars only), then stage A and B on the choice years under `ts_choose`; the
    result file (every variant's choice-year statistics, with its exposure), the freeze file, its sha256 in the result's
    manifest.

    `workers` spreads the settings over processes (`ts_pool`; the bytes are the same at any count). `staged` is section
    15's declared fallback, **off by default**, used only if the measured projection puts run 1 above 48 hours: every
    setting at (k_1, w = 1) first, then the other bracket (k_2, 1) of each category's best four settings by section 9's
    rule at that bracket (`ts_stats.staged_settings`); the result file holds the variants read (its `stage` column),
    the manifest the mode (`mode`: `full` or `staged`) and the number read; N_list is unchanged."""
    vs = list(variants) if variants is not None else TSS.variants()
    TSS.check_count([v.id for v in vs], [v.exposed for v in vs])
    calibration = _gate_of(gate)                                    # stage 0: before any grant or bar
    reference = providers.reference() if providers.reference is not None else None      # m-3: before any bar
    g = door.choose(declaration=TSS.DECLARATION_REL, run=run, role="run1",
                    what=f"{TSS.DECLARATION_ID} run 1: stages A and B")
    bars = door.bars(g, TSS.CHOICE_START, TSS.CHOICE_END)
    data = SRC.ScreenData.from_bars(bars, providers.calendars)
    for d in data.hist.days:
        _choice_check(d)
        TR.check_session(d, g, what="run 1")
    env = Env(data, providers.trail_table(bars), providers, providers.caps())
    static = stage_a_static(env)
    days = _choice_days(env)
    drift = year_drift(data.hist, days)
    stage_of: dict[str, int] = {}
    if not staged:
        got = book_units(env, static, g, setting_units(vs), workers=workers, log=log, peaks=peaks)
        read = list(vs)
    else:
        first, tickets = _staged_reads(vs)
        got = book_units(env, static, g, setting_units(sorted(first + tickets, key=lambda v: v.order)),
                         workers=workers, log=log, peaks=peaks)
        stage_of = {v.id: 1 for v in first}
    sa = {**static, "cutoffs": {v.id: got[v.id][0] for v in vs if needs_cutoff(v)}}
    n_rank = int(providers.rank_sessions())

    def row_of(v: TSS.Variant) -> dict[str, Any]:
        cut, res = got[v.id]
        row = summary(v, res["trades"], TSS.CHOICE_YEARS, terciles=static["terciles"], drift=drift)
        if needs_cutoff(v) and cut is None:
            row.update(k2=False, passes=False)
        per = res["counts"]["admitted"] / max(len(days), 1)
        row.update({"offers_per_session": per, "rank_ceiling": min(per, TSS.ACCOUNTS) * n_rank,
                    "n_req": n_req(TSS.N_LIST, v.w), "refused": res["counts"]["refused"],
                    "skipped": res["counts"]["skipped"], "stood_aside": res["counts"]["stood_aside"],
                    **{f"aside_{r}": res["counts"]["aside"].get(r, 0) for r in ASIDE_REASONS},
                    **{f"aside_days_{r}": res["counts"]["aside_days"].get(r, 0) for r in ASIDE_REASONS}})
        return row

    if staged:
        best = ST.staged_settings([row_of(v) for v in vs if stage_of.get(v.id) == 1])
        second = [v for v in vs if v.setting_id in best and v.id not in stage_of]
        rest = [v for v in second if v.id not in got]
        if rest:
            got.update(book_units(env, static, g, setting_units(rest), workers=workers, log=log, peaks=peaks))
        stage_of.update({v.id: 2 for v in second})
        read = [v for v in vs if v.id in stage_of]
    rows = []
    for v in read:
        row = row_of(v)
        if staged:
            row["stage"] = stage_of[v.id]
        rows.append(row)
    frame = pd.DataFrame(rows)
    picks = ST.choose(frame.to_dict("records"))
    by_id = {v.id: v for v in vs}
    frozen = [pick_record(by_id[p["variant"]], sa) for p in picks]
    beside = {p["variant"]: walk_net_beside(env, got[p["variant"]][1]["trades"]) for p in frozen}   # per pick only
    for col in ("walk_net_r", "walk_net_n", "r0_walked"):
        frame[col] = [beside[x][col] if x in beside else np.nan for x in frame["variant"]]
    payload = {"declaration": TSS.DECLARATION_REL, "declaration_sha256": TSS.DECLARATION_SHA256, "run": run,
               "picks": frozen, "stage_a": sa, "reference": reference}
    fb, fsha = FZ.freeze_bytes(payload)
    params = {"prereg_id": TSS.DECLARATION_ID, "n_list": TSS.N_LIST, "freeze_sha256": fsha, "freeze_name": FREEZE_NAME,
              "stage_a": json.loads(json.dumps(FZ._canon(sa), sort_keys=True)), "variants": len(vs),
              "mode": "staged" if staged else "full", "variants_read": len(read),
              "picks": [p["variant"] for p in frozen], "run": run, "calibration": calibration,
              "year_drift": drift, "reference": reference, "lever_ceilings": static["ceilings"],
              "bracket_collapse": bracket_collapse(static["k_values"], vs)}
    if staged:                                          # the red team's m-8: booked for RL3's cutoff, never read
        cut_only = [v.id for v in vs if needs_cutoff(v) and v.id not in stage_of]
        params.update({"booked_for_cutoff_only": len(cut_only), "booked_for_cutoff_only_ids": cut_only,
                       "booked_for_cutoff_only_note": "every bracket of an rl3 or pdhl-ticket setting is booked for "
                       "stage A's cutoff search (section 5); these were booked in memory and neither written nor read"})
    FZ.check_run1_file(frame, params)
    fp = Path(out_dir) / FREEZE_NAME
    if fp.exists():
        raise RunRefused(f"REFUSED: {fp} exists; a freeze file is never overwritten")
    tr_path, _ = writer(trades_frame([(v, got[v.id][1]["trades"]) for v in read]), RUN1_TRADES,
                        {"prereg_id": TSS.DECLARATION_ID, "run": run, "of": RUN1_NAME, "label": EXPOSED_LABEL})
    params.update(trades_name=RUN1_TRADES, trades_sha256=_sha_file(tr_path))
    res_path, man_path = writer(frame, RUN1_NAME, params)
    (variants_writer or _default_variants_writer)(
        variant_rows(read, run=run, role="run1", years=TSS.CHOICE_YEARS, block=TSS.seed_block(),
                     stage=stage_of or None), Path(out_dir))
    fp.write_bytes(fb)
    door.finish(g)
    return {"result": res_path, "manifest": man_path, "freeze": fp, "freeze_sha256": fsha, "frame": frame,
            "picks": frozen, "stage_a": sa, "trades": tr_path}


# ------------------------------------------------------------------------------------------------ run 2


def pick_record(v: TSS.Variant, sa: Mapping[str, Any]) -> dict[str, Any]:
    """A pick's record in the freeze file, every per-pick field made from stage A and the variant id alone: run 1
    writes it, run 2 recomputes it from its own stage A and refuses a difference (`check_pick_fields`)."""
    return {"variant": v.id, "category": v.category, "exposed": True, "axes": dict(v.axes), "k_name": v.k,
            "w": v.w, "k_values": {ls: sa["k_values"][k_key(ls, v.k, v.w)] for ls in LEVER_SESSIONS},
            "cutoff": sa["cutoffs"].get(v.id),
            "threshold": (sa["x_q"][v.axis("q")] if v.category == "ext" else
                          sa["v_q"][v.axis("q")] if v.category == "vsurge" else None)}


def check_pick_fields(freeze: Mapping[str, Any], sa: Mapping[str, Any]) -> None:
    """16 (e) for the per-pick copies (the red team's B-2): every field of every pick in the freeze file -- its
    cutoff, its k values, its threshold, k name, w, axes, category and exposure -- equals the record the recomputed
    stage A and the variant id give (`pick_record`), compared as canonical JSON."""
    by_id = {v.id: v for v in TSS.variants()}
    for p in freeze["picks"]:
        v = by_id.get(str(p.get("variant")))
        if v is None:
            raise FZ.FreezeRefused(f"REFUSED (16 (e)): the freeze file names a pick {p.get('variant')!r} off the grid")
        want = json.dumps(FZ._canon(pick_record(v, sa)), sort_keys=True)
        got = json.dumps(FZ._canon(dict(p)), sort_keys=True)
        if got != want:
            raise FZ.FreezeRefused(f"REFUSED (16 (e)): the freeze file's pick {v.id} does not equal its recomputation "
                                   "from stage A (its cutoff, k values, threshold or another per-pick field)")


def run2(repo: Path | str, door: TR.Door, providers: Providers, writer: Writer,
         read_params: Callable[[Path], Mapping[str, Any]], *, run: str, freeze_rel: str, run1_rel: str,
         manifest_rel: str, variants: Sequence[str] | None = None,
         log: Callable[[str], None] | None = None, workers: int = 1,
         gate: Callable[[], Mapping[str, Any] | None] | None = None) -> dict[str, Any]:
    """Run 2 (section 16 item 4), in the module docstring's order; after (d), the calibration gate re-run and run 1's
    manifest naming its record by sha256 (the red team's m-1), and k*(1)'s reference route unchanged since run 1 (m-3),
    before any bar. It writes no variants-ledger row: its picks are among run 1's 124 (the lead's ruling on m-4)."""
    repo = Path(repo)
    pins = FZ.check_row(repo, freeze_rel, run1_rel, manifest_rel)                     # (a) to (d)
    freeze = FZ.read_freeze(repo / freeze_rel)
    params = read_params(repo / manifest_rel)
    FZ.check_manifest_sha(params, pins[freeze_rel])                                  # (d)
    check_same_calibration(params, _gate_of(gate, repo))                             # m-1: stage 0 again
    run1 = pd.read_csv(repo / run1_rel, float_precision="round_trip")      # the red team's m-2
    FZ.check_run1_file(run1, params)                                                 # (e), the reads
    FZ.check_picks(FZ.run1_rows(run1), freeze)                                       # (e), the picks
    check_reference(freeze, providers.reference() if providers.reference is not None else None)   # m-3
    by_id = {v.id: v for v in TSS.variants()}
    frozen = {p["variant"]: p for p in freeze["picks"]}
    asked = list(variants) if variants is not None else list(frozen)
    stray = [x for x in asked if x not in frozen]
    if stray:
        raise RunRefused(f"REFUSED (16): variants not named in the freeze file: {stray}")
    if asked != list(frozen):                           # the red team's m-1: no pick dropped, none reordered
        raise RunRefused(f"REFUSED (16): run 2 ranks every frozen pick, in the freeze file's order; asked {asked}, "
                         f"frozen {list(frozen)}")
    # (e), the ledgered ts_choose recompute, finished before any ranking-year bar
    gc = door.choose(declaration=TSS.DECLARATION_REL, run=run, role="recompute",
                     what=f"{TSS.DECLARATION_ID} run 2 (e): stage A recomputed on the choice years")
    bars_c = door.bars(gc, TSS.CHOICE_START, TSS.CHOICE_END)
    data_c = SRC.ScreenData.from_bars(bars_c, providers.calendars)
    env_c = Env(data_c, providers.trail_table(bars_c), providers, providers.caps())
    sa, _ = stage_a(env_c, gc, workers=workers)
    FZ.check_fields(sa, freeze, params)
    check_lever_ceilings(sa, freeze, params)                                         # the red team's n-2
    check_pick_fields(freeze, sa)                                                    # (e), every pick's own fields
    door.finish(gc)
    del bars_c, data_c, env_c
    if not asked:
        frame = pd.DataFrame(columns=["section", "variant", "rank"])
        rp, mp = writer(frame, RUN2_NAME, {"prereg_id": TSS.DECLARATION_ID, "short_list": [], "run": run,
                                            "freeze_sha256": pins[freeze_rel]})
        return {"result": rp, "manifest": mp, "short_list": [], "frame": frame}
    cats = sorted({by_id[x].category for x in asked})
    gr = door.rank(declaration=TSS.DECLARATION_REL, categories=cats, run=run, freeze_rel=freeze_rel,
                   freeze_sha256=pins[freeze_rel], what=f"{TSS.DECLARATION_ID} run 2: stage C, once")    # (f)
    bars = door.bars(gr, TSS.RANK_LOOKBACK_START, TSS.RANK_END)
    data = SRC.ScreenData.from_bars(bars, providers.calendars)
    env = Env(data, providers.trail_table(bars), providers, providers.caps())
    days = [i for i, d in enumerate(data.hist.days) if TSS.RANK_START <= d <= TSS.RANK_END]
    drift = year_drift(data.hist, days)
    rows, booked = [], []
    for x in asked:
        v = by_id[x]
        b = build(v, sa, gr, cutoff=sa["cutoffs"].get(v.id))         # the recomputed stage A, never the pick's copies
        kv = {k_key(ls, v.k, v.w): sa["k_values"][k_key(ls, v.k, v.w)] for ls in LEVER_SESSIONS}
        res = book_variant(env, v, b, _Cached(b.trigger), days, kv, check_trade_session)
        row = summary(v, res["trades"], TSS.RANK_YEARS, terciles=sa["terciles"], drift=drift)
        row.update(walk_net_beside(env, res["trades"]))
        rows.append({"section": "pick", **row})
        booked.append((v, res["trades"]))
    place = ST.places(rows)
    for r in rows:
        r["place"] = place[r["variant"]]
    short = ST.rank(rows)
    rows += [{"section": "list", "variant": r["variant"], "rank": k + 1, "gap_flag": ST.gap_flag(r),
              "label": "exposed: not a confirmation"} for k, r in enumerate(short)]
    frame = pd.DataFrame(rows)
    if "rank" not in frame.columns:                     # no pick passed on the ranking years: an empty short list
        frame["rank"] = np.nan
    FZ.check_list(frame, freeze)
    tr_path, _ = writer(trades_frame(booked), RUN2_TRADES,
                        {"prereg_id": TSS.DECLARATION_ID, "run": run, "of": RUN2_NAME, "label": EXPOSED_LABEL})
    rp, mp = writer(frame, RUN2_NAME, {"prereg_id": TSS.DECLARATION_ID, "n_list": TSS.N_LIST, "run": run,
                                       "freeze_sha256": pins[freeze_rel], "short_list": [r["variant"] for r in short],
                                       "gap_flags": {r["variant"]: ST.gap_flag(r) for r in short},
                                       "year_drift": drift, "trades_name": RUN2_TRADES,
                                       "trades_sha256": _sha_file(tr_path)})
    door.finish(gr)                                     # a completed run's line; a crash leaves only its start
    return {"result": rp, "manifest": mp, "short_list": [r["variant"] for r in short], "frame": frame,
            "trades": tr_path}


__all__ = ["TASK", "SESSIONS", "REFERENCE_BLOBS", "RunRefused", "NotBuilt", "Providers", "check_reference_blobs",
           "production_providers", "windows_for", "session_of", "Built", "build", "needs_cutoff", "k_key", "Env",
           "book_variant", "trade_extras", "summary", "year_drift", "check_calibration", "CALIBRATION_NAME",
           "ASIDE_REASONS", "n_req", "pick_record", "check_pick_fields", "stage_a_static", "rl3_cutoffs", "stage_a",
           "setting_units", "book_units", "check_trade_session", "RUN1_TRADES", "RUN2_TRADES", "TRADE_DROPPED",
           "CALIBRATION_SIZES", "CALIBRATED_CODE", "contract_terms", "trade_dollars", "walk_net_r", "walk_net_beside",
           "trades_frame", "variant_rows", "record_verdict", "REFERENCE_FILES", "reference_identity", "check_reference",
           "LEVER_SESSIONS", "lever_of", "k_values_of", "bracket_collapse", "check_lever_ceilings", "check_calibrated_code", "check_same_calibration",
           "freeze_check", "run1", "run2"]
