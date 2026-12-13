"""Q-223 (E-294 (3), (6); E-326 (3)): F-13's exact-bound screen -- a design dropped before its campaign **only on a
predicate proven to hold on every start**, never on the composite, a limit or a floor; and the screen's three exact
savings. `docs/plans/CONTRACT_SCREEN_SCOUT_2026-11-27.md` sections 4, 5 and 7 are its source; `extended/survey.py`
calls it (`read_design`, `plateau_step`), each saving switched by `survey.SAVINGS` and taken only when the parts offer
it, so a part without the capability runs exactly as before.

**Why the gate and nothing else drops** (the identity's reason). A design the gate refuses gives no reading: the survey
records its refused row and the surrogate, the promotion, the floors and the finalist order never see it
(`survey.read_all` catches `_Refused`). So refusing it before its campaign, on the same verdict, leaves every reading,
every proposal and every survivor unchanged. A design failing a *limit* (`not_paid_within_B`, `taken_mean_p10`, ...)
is still read: its readings train the surrogate and it may take a candidate's slot (the scout's consequences 1 and 2),
so a limit predicate (the scout's C-1 to C-3, T-2 to T-4) cannot be dropped on without changing the readings -- and
`not_paid_within_B` is a floor, which E-294 (3) never drops on. None is built here.

**Where the saved run's record differs from the reference's** (the red team's m-1; the design's verdict, the readings,
the proposals and the finalists are the same in every case): (a) **the book comes first in the full path** -- a
design with both a conduct breach (tier 1 or an overlap) and a refused table is recorded `tier1:` or `overlap:` by
the reference and `gate:` by the screen, which never builds the book; (b) **an empty table** -- the reference arm's
`survey_runner.prepare` refuses a route with no trade (`RunnerRefused`, which stops the run), while the screen reads
supply 0 and the gate refuses the design as F-13 section 6 says ("cannot be read there and fails"): the screen
governs; (c) **plateau stand-ins** (saving 2) -- a neighbour stood in is never read, so where the full check would have
refused the candidate earlier on that neighbour's book or `realised_risk`, or met a defect there, the saved run
refuses it at the gated neighbour instead (the same refusal of the candidate, another recorded reason, and the
`plateau:` cells up to the gated neighbour), and a defect at a stood-in neighbour is not met.

**The table keys** (saving 1; the scout's T-1). The gate's keys that are **properties of the design's schedule** --
its trade table, built once from the bars with no campaign -- are `TABLE_KEYS`; each is one number a design, the same
on every unit (start by seed), and the runner reports it so (broadcast over the units). Each key's function below
takes the table's columns only and carries its proof. **The proof of exactness, for every key:** the runner's
per-unit value of a table key is the table's value on every unit (`table_problems`, a refusing check the survey runs
on every design it does run -- S-I1 and S-I2 below); the gate refuses a design when **any** unit's value is on the
refusing side (`survey_parts.make_gate`: `(x > line).any()`, ...); so when the table's value is on the refusing side,
every unit's is, and the full campaign's gate refuses that design on every start, with the same first reason (the gate
checks its table keys first, `survey_parts.TABLE_KEYS`). Refusing it before the campaign is the same verdict. A
design whose table value is on the passing side -- a near miss, a value exactly at the line included -- is never
dropped here: it is run and gated on its full reading as before. `realised_risk` is **not** a table key: its intention
is allowance-capped (E-022 (1), E-032), so its value moves with the room on the path; it is gated after the campaign
only.

**The runner's capability** (the part offers it; `survey_runner.DesignRunner` does, through Q-234's reading call,
`survey_reading`): a method `table_keys(schedule, protocol) -> TableReport` -- the table keys of the design's schedule
on the protocol's search years, its tag, its blocks and its table's sha256 -- reading the bars once and running no
campaign (`route_table_keys` below computes the keys from `survey_route.build`'s `RouteTrades`).

**The identities** (the scout's section 5, read for the table keys; the brief names them):
- **S-I1, the inputs hash-equal**: the table the screen reads is the runner's own -- the `TableReport.trades_hash`
  equals the `RunOutput.trades_hash` of the same design's run; a runner offering `table_keys` must report the hash,
  and a run without it refuses (`survey._check_table`, the red team's m-3);
- **S-I2, every bound holds unit by unit**: on every design the survey runs, every unit's reported table key equals the
  screen's value exactly (`table_problems`; zero violations, tolerance zero; one violation refuses the run as a
  defect, never the design);
- **S-I3, every predicate where it fires**: on every design the screen drops, the full campaign's gate refuses on every
  unit, with the predicted key (the synthetic fixtures run the dropped designs in full; the real-bar part is
  `identity/screen_identity.py`, heavy, the lead's).

**Saving 2, the plateau gate-first** (`survey.plateau_step`): before any neighbour's campaign, every neighbour the
space admits is gated on its table, in the plateau's own order (`plateau.neighbours`, the same arguments); a
candidate with a refused neighbour is refused at the first such neighbour (`first_refused`), its earlier neighbours
never read (each stood in by the candidate's re-read, which never reaches a verdict), the plateau role's cells recorded
as the full check records them up to the refused neighbour -- with the exception (c) above.

**Saving 3, lazy real-path arms and baseline arms once a protocol.** The real path (as-traded and reflected) feeds
only the no-harm floor; a runner that offers `design_run(schedule, protocol)` returns it `Deferred`, and the survey
computes and checks it on first use (`LazyArms`), so a plateau neighbour, a gated design or a design never floored
never runs it. Every baseline arm depends on the protocol (its seeds and starts) and not on the design
(`baseline_arms(protocol)` takes no design), so it is run once a protocol and shared (`BaselineCache`). The stress arms
(`survey_runner.ARMS` `worse_1`, `missed_0.1`) are read on finalists only (F-13 section 10 (c), Q-224); Q-234's
reading call does not yet report them (the finalists' stress reading is a later item), and when it does it offers
them `Deferred` in the same way.

Nothing here reads a bar, a file or a held-out day; nothing draws randomness.
"""
from __future__ import annotations

import hashlib
from collections.abc import Mapping as _Mapping
from types import MappingProxyType
from dataclasses import dataclass, field
from typing import Any, Callable, Iterator, Mapping, Sequence

import numpy as np

TASK = "Q-223"
#: the gate keys read on the schedule (the module docstring): one value a design, the same on every unit
TABLE_KEYS = ("supply", "unresolved_share", "stop_band", "pair_share")
#: the gate keys read on the path (each unit's realised share and booked trades), gated after the campaign only
PATH_KEYS = ("realised_risk", "realised_booked")


class ScreenRefused(RuntimeError):
    """A table, a report or a check the screen cannot stand behind: a defect, never a refused cell."""


# ------------------------------------------------------------------------------------------------ the table keys


def _years(dates: Sequence[str]) -> np.ndarray:
    return np.array([str(d)[:4] for d in dates], dtype=object)


def supply_key(dates: Sequence[str], years: Sequence[str]) -> int:
    """`supply`: the fewest scheduled trades in any of the search years `years` (a year with none gives 0).

    Proof (refuses iff 0, `survey_parts.make_gate`): the schedule is the design's offer list before any account takes a
    trade, so its count in a year is the same for every start and seed; 0 in some year means no unit can trade that
    year, the gate's `supply <= 0` on every unit."""
    ys = [str(y) for y in years]
    if not ys:
        raise ScreenRefused("the supply key reads at least one search year")
    got = _years(dates)
    return int(min(int(np.sum(got == y)) for y in ys))


def unresolved_key(dates: Sequence[str], flat: Sequence[bool], years: Sequence[str]) -> float:
    """`unresolved_share`: the largest of the overall share and every search year's share of scheduled trades the walk
    flattened (each trade's `flat` at its own w) -- **any** forced flatten: the 15:10 CT one (the walk's 15:08 end) or a
    window's (the closed 08:30-08:59 window, E-223 M-8, or a news window, E-223 M-4: the trade booked at the window's
    first bar's adverse extreme less two ticks, at neither its stop nor its target, so not held to them as D-212 (2)
    requires; Q-263 (3)); a year with no trade has no share (supply gates it).

    Proof (refuses iff above D-212's line): the flatten is the walk's, fixed by the bars and the trade's own bracket
    before any account takes it, so each share is the same on every unit; above the line, every unit's is above it."""
    f = np.asarray(flat, dtype=bool)
    got = _years(dates)
    if len(f) != len(got):
        raise ScreenRefused("the flatten flags and the dates differ in length")
    if not len(f):
        return 0.0
    shares = [float(f.mean())]
    for y in years:
        m = got == str(y)
        if m.any():
            shares.append(float(f[m].mean()))
    return float(max(shares))


def stop_band_key(stops: Sequence[int], lo: float, hi: float) -> int:
    """`stop_band`: the scheduled trades whose stop (ticks) lies outside the band [lo, hi], both edges inside. Since
    Q-264 the route stands a day aside outside its design's band (`survey_route.limits`: D-212 (1) at the design's S3
    and S4), so on a table read against that band (`survey_route.RouteTrades.band`, `survey_reading.table_band`) the key
    is structurally 0: above 0 it refuses a defect.

    Proof (refuses iff above 0): a trade's stop is S1's k x T(d) on its day, set before the session from earlier days
    (`survey_route.stops`), the same on every unit; one outside the band is outside on every unit."""
    s = np.asarray(stops, dtype=float)
    if not (np.isfinite(lo) and np.isfinite(hi)) or lo > hi:
        raise ScreenRefused(f"the stop band [{lo}, {hi}] is not an interval")
    return int(np.sum((s < float(lo)) | (s > float(hi))))


def pair_share_key(components: Sequence[str], resting: Sequence[bool], ambiguous: Sequence[bool]) -> float:
    """`pair_share`: the largest resting component's share of its fills the pair rule settled (`walker.AMBIGUOUS`, the
    kind 'a' at the trade's own w); 0.0 with no resting component.

    Proof (refuses iff above the pair cap): the pair rule settles on the fill bar (`walker.walk_pair`), fixed by the
    bars and the bracket before any account takes the trade, so each share is the same on every unit."""
    c = np.asarray(components, dtype=object)
    r, a = np.asarray(resting, dtype=bool), np.asarray(ambiguous, dtype=bool)
    if not (len(c) == len(r) == len(a)):
        raise ScreenRefused("the components, resting flags and pair flags differ in length")
    out = 0.0
    for comp in dict.fromkeys(c[r].tolist()):
        m = (c == comp) & r
        out = max(out, float(a[m].mean()))
    return float(out)


def route_table_keys(rt_trades: Any, *, years: Sequence[str], band: tuple[float, float]) -> dict[str, float]:
    """The table keys of a design's `survey_route.RouteTrades` (its `trades` and `aux`, row for row): each from its
    function above, every trade read at its own w (`aux["rr"]`: its `o_<w>` kind, `flat` its own w's). An empty table
    gives supply 0, a gate refusal; the reference arm's `prepare` refuses the same design as a defect instead (the
    module docstring's exception (b): the screen governs).

    **A per-phase table** (Q-297b item 2, lifting Q-203c's red team m-2's refusal): which phase takes an offer is the
    accounts' (decided after the table), and every row carries every phase's w (`survey_route.build`), so each
    phase's `unresolved_share` and `pair_share` read every row at that phase's own w (`phase_table_keys`: the flatten
    and the pair kind from `o_<w>`) and the key is the largest over the phases -- a property of the table alone, the
    same on every unit, above its line on every unit when any phase's is. `supply` and `stop_band` do not depend on w."""
    pw = getattr(rt_trades, "phase_w", None)
    if pw is not None:
        by = phase_table_keys(rt_trades, years=years, band=band)
        first = next(iter(by.values()))
        return {"supply": first["supply"], "stop_band": first["stop_band"],
                "unresolved_share": float(max(v["unresolved_share"] for v in by.values())),
                "pair_share": float(max(v["pair_share"] for v in by.values()))}
    t, a = rt_trades.trades, rt_trades.aux
    if not len(t):
        return {"supply": 0, "unresolved_share": 0.0, "stop_band": 0, "pair_share": 0.0}
    if len(t) != len(a) or list(t["date"].astype(str)) != list(a["date"].astype(str)):
        raise ScreenRefused("the route's trades and aux frame are not row for row")
    dates = t["date"].astype(str).tolist()
    own = a["rr"].astype(float).to_numpy()
    kind = np.array([str(t[f"o_{w:g}"].iloc[i]) for i, w in enumerate(own)], dtype=object)
    return {"supply": supply_key(dates, years),
            "unresolved_share": unresolved_key(dates, t["flat"].to_numpy(bool), years),
            "stop_band": stop_band_key(a["stop_ticks"].to_numpy(float), *band),
            "pair_share": pair_share_key(a["component"].astype(str).tolist(), a["resting"].to_numpy(bool),
                                         kind == "a")}


def phase_table_keys(rt_trades: Any, *, years: Sequence[str], band: tuple[float, float]) -> dict[str, dict[str, float]]:
    """Q-297b item 2: a per-phase table's keys phase by phase ({phase: keys}, `survey_route.PHASE_NAMES`' order), every
    row read at that phase's w -- its flatten `o_<w>` = 'f' (the walk's forced flatten at w, as `flat` is at the
    evaluation's: `h4_coin_source`), its pair kind `o_<w>` = 'a'. Printed beside the screen (section 11's per-phase
    readings); refused on a one-w table and on a table whose rows lack a phase's w."""
    pw = getattr(rt_trades, "phase_w", None)
    if pw is None:
        raise ScreenRefused("REFUSED (Q-297b item 2): a one-w table has no phases (route_table_keys reads it)")
    t, a = rt_trades.trades, rt_trades.aux
    phases = pw.as_dict()
    if not len(t):
        return {ph: {"supply": 0, "unresolved_share": 0.0, "stop_band": 0, "pair_share": 0.0} for ph in phases}
    if len(t) != len(a) or list(t["date"].astype(str)) != list(a["date"].astype(str)):
        raise ScreenRefused("the route's trades and aux frame are not row for row")
    if not np.all(a["rr"].astype(float).to_numpy() == float(pw.evaluation)):
        raise ScreenRefused("REFUSED (Q-297b item 2): a per-phase table's rows are not at the evaluation's w")
    dates = t["date"].astype(str).tolist()
    supply = supply_key(dates, years)
    sb = stop_band_key(a["stop_ticks"].to_numpy(float), *band)
    comps, resting = a["component"].astype(str).tolist(), a["resting"].to_numpy(bool)
    out = {}
    for ph, w in phases.items():
        col = f"o_{float(w):g}"
        if col not in t:
            raise ScreenRefused(f"REFUSED (Q-297b item 2): the table carries no kind at {ph}'s w {w:g} ({col})")
        kind = t[col].astype(str).to_numpy(dtype=object)
        out[ph] = {"supply": supply, "unresolved_share": unresolved_key(dates, kind == "f", years), "stop_band": sb,
                   "pair_share": pair_share_key(comps, resting, kind == "a")}
    return out


def table_hash(rt_trades: Any) -> str:
    """S-I1's input hash: the sha256 of the route's trades and aux frames (CSV, LF, in order)."""
    h = hashlib.sha256()
    for f in (rt_trades.trades, rt_trades.aux):
        h.update(f.to_csv(index=False, lineterminator="\n").encode("utf-8"))
        h.update(b"\x00")
    return h.hexdigest()


def search_years(blocks: Sequence[Sequence[str]]) -> tuple[str, ...]:
    """Every calendar year a protocol's blocks touch (the supply and resolution keys' years)."""
    out: list[str] = []
    for b0, b1 in blocks:
        for y in range(int(str(b0)[:4]), int(str(b1)[:4]) + 1):
            if str(y) not in out:
                out.append(str(y))
    return tuple(out)


# ------------------------------------------------------------------------------------------------ the report


@dataclass(frozen=True)
class TableReport:
    """A design's table keys on a protocol's search years (`keys`: one number a key), the tag and blocks it read, and
    its table's sha256 (S-I1)."""

    keys: Mapping[str, float]
    blocks: tuple[tuple[str, str], ...]
    trades_hash: str
    tag: str = "search"


def route_report(rt_trades: Any, blocks: Sequence[Sequence[str]], *, band: tuple[float, float]) -> TableReport:
    """The report a runner's `table_keys` returns for a route table (`survey_route.build`'s `RouteTrades`) read on a
    protocol's `blocks`: its keys on the blocks' years and its sha256."""
    bl = tuple((str(a), str(b)) for a, b in blocks)
    return TableReport(route_table_keys(rt_trades, years=search_years(bl), band=band), bl, table_hash(rt_trades))


def table_view(report: TableReport, keys: Sequence[str]) -> Mapping[str, np.ndarray]:
    """The gate's view of a report: each table key a one-element array (the value every unit carries)."""
    missing = [k for k in keys if k not in report.keys]
    if missing:
        raise ScreenRefused(f"the table report lacks the gate's table keys {missing}")
    out = {}
    for k in keys:
        v = float(report.keys[k])
        if not np.isfinite(v):
            raise ScreenRefused(f"the table key {k!r} is not finite")
        out[k] = np.array([v])
    return out


def table_problems(report: TableReport, arm: Mapping[str, Any], keys: Sequence[str]) -> list[str]:
    """S-I2: every unit's reported value of each table key equals the report's, exactly (tolerance zero). Empty when
    all hold; one line a key that does not, with its violating units counted."""
    out = []
    for k in keys:
        x = np.asarray(arm[k], dtype=float)
        bad = int(np.sum(x != float(report.keys[k])))
        if bad:
            out.append(f"{k}: {bad} of {x.size} units differ from the table's {report.keys[k]!r}")
    return out


# ------------------------------------------------------------------------------------------------ the plateau


def first_refused(neighbours: Sequence[Mapping[str, Any]], refusal: Callable[[Mapping[str, Any]], str | None]
                  ) -> tuple[int, str] | None:
    """Saving 2: (position, reason) of the first neighbour, in the order given, whose table the gate refuses, or None.
    `neighbours` are the neighbours the space admits, in the plateau's order; the gate is read on each until one
    refuses (none after it is read). Proof: the full check reads its neighbours in this order and a gate refusal of
    any refuses the candidate (`survey.plateau_step`); the table refusal is the full gate's (the table keys' proof),
    so the candidate is refused, at this neighbour at the latest."""
    for i, nb in enumerate(neighbours):
        why = refusal(nb)
        if why:
            return i, str(why)
    return None


# ------------------------------------------------------------------------------------------------ lazy arms


class Deferred:
    """A runner's arms not yet run: `thunk()` runs them (a mapping of arm to {key: start-by-seed matrix})."""

    def __init__(self, thunk: Callable[[], Mapping[str, Mapping[str, Any]]]):
        if not callable(thunk):
            raise ScreenRefused("a deferred arm is a callable")
        self.thunk = thunk


class LazyArms(_Mapping):
    """Saving 3: arms run on first read and checked then (`check`), read-only after; `computed` says whether they
    ran. The survey wraps a runner's `Deferred` in it, so an arm never read is never run."""

    def __init__(self, deferred: Deferred, check: Callable[[Mapping[str, Mapping[str, Any]]], None],
                 on_compute: Callable[[Mapping[str, Mapping[str, Any]]], None] | None = None):
        self._d, self._check, self._on = deferred, check, on_compute
        self._v: Mapping[str, Mapping[str, Any]] | None = None

    @property
    def computed(self) -> bool:
        return self._v is not None

    def _get(self) -> Mapping[str, Mapping[str, Any]]:
        if self._v is None:
            v = self._d.thunk()
            if not isinstance(v, _Mapping):
                raise ScreenRefused("a deferred arm runs to a mapping of arms")
            v = {k: dict(x) for k, x in v.items()}
            self._check(v)
            self._v = v
            if self._on is not None:
                self._on(v)
        return self._v

    def __getitem__(self, k: str) -> Mapping[str, Any]:
        return self._get()[k]

    def __iter__(self) -> Iterator[str]:
        return iter(self._get())

    def __len__(self) -> int:
        return len(self._get())


# ------------------------------------------------------------------------------------------------ the counts


def units_of(arms: Mapping[str, Mapping[str, Any]]) -> int:
    """The units (start by seed paths) an arms mapping holds, summed over its arms (each arm's first key's shape)."""
    n = 0
    for arm in arms.values():
        for x in arm.values():
            n += int(np.asarray(x).size)
            break
    return n


@dataclass
class ScreenStats:
    """What the screen saved in one survey, counted as it runs (never written to a result: the readings and the
    ledger are the same with or without it)."""

    table_reports: int = 0
    dropped: list[dict[str, Any]] = field(default_factory=list)
    design_runs: int = 0
    design_units: int = 0
    baseline_runs: int = 0
    baseline_units: int = 0
    baseline_reused: int = 0
    real_deferred: int = 0
    real_computed: int = 0
    real_units: int = 0
    plateau_gate_first: list[dict[str, Any]] = field(default_factory=list)
    stand_ins: int = 0

    def as_dict(self) -> dict[str, Any]:
        return {k: (list(v) if isinstance(v, list) else v) for k, v in self.__dict__.items()}


def _frozen(x: Any) -> np.ndarray:
    """A shared baseline matrix, copied and read-only: a reader that wrote into it would raise, never alter the next
    design's baselines."""
    a = np.array(x, copy=True)
    a.setflags(write=False)
    return a


class BaselineCache:
    """Saving 3: each protocol's baseline arms run once (`baseline_arms(protocol)`, which takes no design) and shared
    by every design read on that protocol -- keyed by its seeds, starts, blocks and horizon, never its measure (one
    run reports every key). Shared read-only at every level (the red team's m-7): the arms' mapping and each arm's
    mapping are `MappingProxyType`s and each matrix a read-only copy, so no reader can alter a later design's
    baselines by writing into an array or assigning a key."""

    def __init__(self) -> None:
        self._by: dict[tuple, tuple[tuple[str, ...], Mapping[str, Mapping[str, Any]]]] = {}

    @staticmethod
    def key(protocol: Any) -> tuple:
        return (tuple(protocol.seeds), tuple(getattr(protocol, "starts", (1, 0))),
                tuple(tuple(b) for b in protocol.blocks), int(protocol.horizon))

    def get(self, protocol: Any, run: Callable[[Any], tuple[Sequence[str], Mapping[str, Mapping[str, Any]]]],
            stats: ScreenStats) -> tuple[tuple[str, ...], Mapping[str, Mapping[str, Any]]]:
        k = self.key(protocol)
        if k in self._by:
            stats.baseline_reused += 1
            return self._by[k]
        starts, arms = run(protocol)
        frozen = {b: MappingProxyType({kk: _frozen(v) for kk, v in a.items()}) for b, a in arms.items()}
        got = (tuple(str(s) for s in starts), MappingProxyType(frozen))     # m-7: read-only at every level
        self._by[k] = got
        stats.baseline_runs += 1
        stats.baseline_units += units_of(got[1])
        return got


__all__ = ["TASK", "TABLE_KEYS", "PATH_KEYS", "ScreenRefused", "supply_key", "unresolved_key", "stop_band_key",
           "phase_table_keys", "pair_share_key", "route_table_keys", "table_hash", "search_years", "TableReport", "route_report",
           "table_view", "table_problems", "first_refused", "Deferred", "LazyArms", "units_of", "ScreenStats", "BaselineCache"]
