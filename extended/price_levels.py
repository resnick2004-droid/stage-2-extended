"""The licence guard on committed tables (Q-131, E-179/E-180): no tracked or staged CSV holds or reveals an NQ price level.

    from extended.price_levels import check_tree, load_allowlist
    report = check_tree(ROOT)                      # the working tree's copy of every candidate file
    report = check_tree(ROOT, source="index")      # the index's copy (what a commit would record) -- the hook's mode
    report.refused, report.stale, report.files, report.seconds

The bars are licensed for private use (CLAUDE.md, E-002): a committed file that holds a price level, or lets one be
recomputed, redistributes them. Q-130's scan found the one offender (`results/q121_vol_descriptive_a1.csv`, never
committed): a points column beside its percentage, so `100 * range_pts / range_pct` is the session's first open. This
module is the automated form of that scan's method; `tests/test_results_no_price_levels.py` runs it in the fast tier and
`scripts/check_price_levels.py --index` runs it in the pre-commit hook on the commit's own index.

**What is scanned.** Every path in the index (tracked or staged) ending in `.csv` or `.tsv` and not under `vendor/`
(which holds `results/*.csv`). Lines starting with `#` are comments (the calendars' headers) and are skipped. Only the
header and the first `SAMPLE_ROWS` data rows of a file are read, so the check stays fast on the large result files.

**The rules** (each finding names a file, a rule, a column or column pair and a share -- never a value):

- `name`: a column named as a level -- a token of its name (split on `_`, `-`, spaces, dots and case changes) is one of
  `LEVEL_TOKENS` (open, high, low, close, price, vwap, settle, bid, ask, ...), or the name pairs an entry, exit, fill,
  stop or target with `level` / `lvl`. Whatever the column holds.
- `level`: a column whose non-empty cells are mostly numbers inside the NQ level band `BAND` and on the 0.25 tick grid
  (within `GRID_TOL` of a tick). "Mostly" (`_mostly`): at least `MOSTLY` (half) of the cells judged, and at least
  `MIN_HITS` of them (every row, in a table of fewer rows).
- `pair`: an ordered pair of numeric columns (a, b) for which `m * a / b`, for `m` in `MULTIPLIERS` (1, a ratio; 100,
  a percentage), is mostly in the band and on the grid over the rows where both are numbers and b is not zero. It
  catches a points column beside its percentage (`x_pts` / `x_pct`: `100 * x_pts / x_pct` is the level) and a sum of
  points over a count (a mean level). Reported as `a/b` or `100*a/b`. (Basis points, `10000 * a / b`, were tried and
  dropped: on the tracked files they fire about four hundred times, almost all on ratios of counts near one.)
- `timestamp`: a column of intraday timestamps (cells mostly a clock time or a date with a clock time not all
  midnight, or a name token in `TIMESTAMP_TOKENS`) in a file that also has a price-class column: one refused under
  `name`, `level` or `pair` and not allow-listed, or one named for a distance in points or ticks (`DISTANCE_TOKENS`) --
  a distance at each intraday time can rebuild a path. Reported as `ts|column`.

**The allow-list** (`tests/price_level_allowlist.csv`, columns `file,rule,column,reason`): a finding is accepted only
when an entry names its file and rule exactly and its column exactly or by an `fnmatch` pattern (`*/p`: any pair over
the column `p`), with a reason classing the columns by their meaning (a count, a dollar figure, a significance level,
a clock time, a ratio that is 1/level by construction), seeded from Q-130's judged false positives. An entry that
matches no finding is **stale** and the test fails on it, so the list cannot outlive what it classed. An allow-listed
finding is not a price-class column for the timestamp rule.

**Declared column classes** (Q-243, the section of that name below): a file whose writer declares every column's
meaning (H4-B's `results/h4_units_*`, `h4_trades_*`, `h4_readings_*`, and H4-C's `results/h4_w42_input.csv` (Q-188d),
by an anchored name) has each finding of the
rules above judged by the declared class of its columns -- a count, day or index whose cells are whole numbers, a 0/1
flag, a share in [0, 1], dollars of the user's own cash, ticks -- and **classed** (accepted, with the reason) only under
that section's conditions: every column declared and satisfying its class on the sample, no undeclared column in the
file, `level` only on a whole-number count, day or index, `pair` **only for an exact pair label the reviewed pair list
names for the file's kind** (`tests/price_level_pairs.csv`, each entry with its reason by meaning; every other pair
refused), `timestamp` never. The rules themselves are unchanged: `BAND`, `MOSTLY`, `MULTIPLIERS` and the four rules are
the same for every file. A classed finding is not price class for the timestamp rule, and an allow-list entry matching
only classed findings is stale. `Report.classed` lists each with its reason; `Report.notes` says why a declared file or
column was not classed. `scan_table`, `scan_lines` and `scan_path` apply the schema by default (`schema=False`: every
finding), so their callers -- H4's M-5 check (`scripts/h4_rebaseline.py` `check_h4_price_levels`) and
`scripts/breakeven_fidelity_2.py` -- judge an H4-B file by it too.

**Not covered** (said so the guard is not over-trusted): rows after the first `SAMPLE_ROWS`; a long-format table whose
`value` column mixes units (each unit's rows are judged together with the rest); a level rescaled by anything other
than 1 or 100; a level rounded off the tick grid; files that are not `.csv`/`.tsv` (JSON, Parquet, images).

Light code: the standard library, numpy and `git`. Nothing here prints or returns a cell's value.
"""
from __future__ import annotations

import csv
import fnmatch
import io
import os
import re
import subprocess
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Iterable, Iterator, Mapping, Sequence

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
ALLOWLIST_REL = "tests/price_level_allowlist.csv"
#: the reviewed list of the exact `pair` labels a declared schema may class (Q-243 fix round, the red team's B-1)
PAIRS_REL = "tests/price_level_pairs.csv"
#: the reviewed pair list as `load_pairs` returns it: `{(schema name, kind): {pair label: reason}}`
PairList = Mapping[tuple[str, str], Mapping[str, str]]

#: the NQ level band (index points) and its tick; Q-130's scan used the same band
BAND = (5000.0, 30000.0)
TICK = 0.25
#: a value is on the grid when value / TICK is within this of an integer (a twenty-fifth of a tick each side)
GRID_TOL = 0.02
#: "mostly": at least this share of the cells (or formable rows) a rule is judged over
MOSTLY = 0.5
#: and at least this many hits (or every row, in a table of fewer rows): one coincidence in a sparse column is not
#: "mostly" -- a table whose rows are levels repeats them
MIN_HITS = 3
#: data rows read per file (after the header)
SAMPLE_ROWS = 1000
#: the scale factors of the pair rule: a ratio, a percentage
MULTIPLIERS = (1.0, 100.0)

LEVEL_TOKENS = frozenset({
    "open", "opens", "high", "highs", "low", "lows", "close", "closes", "price", "prices", "px", "vwap", "twap",
    "settle", "settles", "settlement", "ohlc", "ohlcv", "bid", "ask", "hod", "lod", "quote", "quotes",
})
_LEVEL_SIDE = frozenset({"entry", "exit", "fill", "stop", "target", "limit"})
_LEVEL_WORD = frozenset({"level", "lvl", "levels"})
DISTANCE_TOKENS = frozenset({"pts", "points", "point", "ticks", "tick"})
TIMESTAMP_TOKENS = frozenset({"ts", "timestamp", "timestamps", "datetime"})

SUFFIXES = (".csv", ".tsv")
RULES = ("name", "level", "pair", "timestamp")

_TIME_RE = re.compile(
    r"^\s*(?:(?P<date>\d{4}-\d{2}-\d{2})[ T])?(?P<h>\d{1,2}):(?P<m>\d{2})(?::(?P<s>\d{2})(?:\.\d+)?)?"
    r"\s*(?:Z|[+-]\d{2}:?\d{2}|[A-Za-z]{2,4})?\s*$")
_SPLIT_RE = re.compile(r"[^A-Za-z0-9]+")
_CAMEL_RE = re.compile(r"(?<=[a-z0-9])(?=[A-Z])")


@dataclass(frozen=True)
class Finding:
    file: str
    rule: str
    column: str
    share: float

    def __str__(self) -> str:                      # names and a share only
        return f"{self.file}: {self.rule} {self.column} (share {self.share:.2f})"


@dataclass(frozen=True)
class Allow:
    file: str
    rule: str
    column: str
    reason: str

    def key(self) -> tuple[str, str, str]:
        return (self.file, self.rule, self.column)

    def accepts(self, f: "Finding") -> bool:
        """Same file and rule; the column equal, or matching the entry's `fnmatch` pattern (`*`, `?`)."""
        return f.file == self.file and f.rule == self.rule and fnmatch.fnmatchcase(f.column, self.column)


@dataclass
class Report:
    files: list[str] = field(default_factory=list)
    findings: list[Finding] = field(default_factory=list)
    refused: list[Finding] = field(default_factory=list)
    stale: list[Allow] = field(default_factory=list)
    seconds: float = 0.0
    #: findings accepted by a declared schema (the declared column classes below), each with its reason (Q-243)
    classed: list[tuple[Finding, str]] = field(default_factory=list)
    #: why a declared file or column was not classed (names only)
    notes: list[str] = field(default_factory=list)


# ---------------------------------------------------------------------------------------------------- names and cells

def name_tokens(name: str) -> list[str]:
    parts = _SPLIT_RE.split(_CAMEL_RE.sub("_", name.strip()))
    return [p.lower() for p in parts if p]


def is_level_name(name: str) -> bool:
    toks = name_tokens(name)
    if any(t in LEVEL_TOKENS for t in toks):
        return True
    return any(t in _LEVEL_SIDE for t in toks) and any(t in _LEVEL_WORD for t in toks)


def is_distance_name(name: str) -> bool:
    return any(t in DISTANCE_TOKENS for t in name_tokens(name))


def _to_float(cell: str) -> float:
    s = cell.strip()
    if not s:
        return np.nan
    try:
        v = float(s)
    except ValueError:
        return np.nan
    return v if np.isfinite(v) else np.nan


def on_level(x: np.ndarray, band: tuple[float, float] = BAND, tick: float = TICK) -> np.ndarray:
    """True where x is a number inside the band and on the tick grid (NaN is never)."""
    with np.errstate(invalid="ignore"):
        q = x / tick
        return np.isfinite(x) & (x >= band[0]) & (x <= band[1]) & (np.abs(q - np.rint(q)) <= GRID_TOL)


def _mostly(hits: int, denom: int, nrow: int) -> bool:
    return denom > 0 and hits >= MOSTLY * denom and hits >= min(MIN_HITS, nrow)


def _is_intraday(name: str, cells: Sequence[str]) -> bool:
    if any(t in TIMESTAMP_TOKENS for t in name_tokens(name)):
        return True
    vals = [c for c in cells if c.strip()]
    if not vals:
        return False
    matches = [m for m in (_TIME_RE.match(c) for c in vals) if m is not None]
    if len(matches) < MOSTLY * len(vals):
        return False
    # a date column written with a midnight time is a date, not an intraday stamp
    return any(not (int(m["h"]) == 0 and int(m["m"]) == 0 and int(m["s"] or 0) == 0) for m in matches)


# ------------------------------------------------------------------------------------------------------- one table

def scan_table(file: str, header: Sequence[str], rows: Sequence[Sequence[str]], *,
               allow: Iterable[Allow] = (), band: tuple[float, float] = BAND, tick: float = TICK,
               schema: bool = True, pairs: PairList | None = None) -> list[Finding]:
    """Every finding of the four rules on one table that no declared schema classes (`schema=False`: every finding,
    classed or not). The allow-list is used only to decide price class for the timestamp rule; the caller filters the
    findings themselves. `pairs`: the reviewed pair list (`load_pairs`; None: this repository's `PAIRS_REL`)."""
    return _unclassed(scan_table_classed(file, header, rows, allow=allow, band=band, tick=tick, pairs=pairs), schema)


def scan_table_classed(file: str, header: Sequence[str], rows: Sequence[Sequence[str]], *,
                       allow: Iterable[Allow] = (), band: tuple[float, float] = BAND, tick: float = TICK,
                       pairs: PairList | None = None
                       ) -> tuple[list[Finding], list[tuple[Finding, str]], list[str]]:
    """(every finding of the four rules, the findings a declared schema classes with their reasons, the schema's
    notes) on one table (Q-243)."""
    header = [h.strip() for h in header]
    ncol = len(header)
    cells = [[(r[j] if j < len(r) else "") for r in rows] for j in range(ncol)]
    found: list[Finding] = []

    for j, name in enumerate(header):
        if is_level_name(name):
            found.append(Finding(file, "name", name, 1.0))

    nrow = len(rows)
    if nrow and ncol:
        M = np.array([[_to_float(c) for c in col] for col in cells], dtype=float).T      # (rows, cols)
        fin = np.isfinite(M)
        nonempty = np.array([[bool(c.strip()) for c in col] for col in cells], dtype=bool).T
        # level: share of non-empty cells in band and on grid
        hits = on_level(M, band, tick).sum(axis=0)
        denom = nonempty.sum(axis=0)
        for j, name in enumerate(header):
            if denom[j] and _mostly(hits[j], denom[j], nrow):
                found.append(Finding(file, "level", name, float(hits[j] / denom[j])))
        # pairs: m * a / b over the rows where both are numbers and b != 0
        numeric = [j for j in range(ncol) if fin[:, j].any()]
        if len(numeric) >= 2:
            A = M[:, numeric]
            FA = fin[:, numeric]
            for jb_i, jb in enumerate(numeric):
                b = M[:, jb]
                ok_b = np.isfinite(b) & (b != 0)
                if not ok_b.any():
                    continue
                form = FA & ok_b[:, None]
                nform = form.sum(axis=0)
                with np.errstate(divide="ignore", invalid="ignore"):
                    R = np.where(form, A / np.where(ok_b, b, 1.0)[:, None], np.nan)
                for m in MULTIPLIERS:
                    h = on_level(R * m, band, tick).sum(axis=0)
                    for ja_i in np.flatnonzero((nform > 0) & (h >= MOSTLY * nform) & (h >= min(MIN_HITS, nrow))):
                        if ja_i == jb_i:
                            continue
                        a = header[numeric[ja_i]]
                        lab = f"{a}/{header[jb]}" if m == 1.0 else f"{m:g}*{a}/{header[jb]}"
                        found.append(Finding(file, "pair", lab, float(h[ja_i] / nform[ja_i])))

    # the declared schema's classes (Q-243): computed before the timestamp rule, whose price class they settle
    classed, notes = classify(file, header, cells, found, band=band, pairs=pairs)
    is_classed = {id(f) for f, _ in classed}

    # timestamps beside a price-class column
    allow = list(allow)
    price_cols: set[str] = set()
    for f in found:
        if id(f) in is_classed or any(a.accepts(f) for a in allow):
            continue
        if f.rule in ("name", "level"):
            price_cols.add(f.column)
        elif f.rule == "pair":
            ab = f.column.split("*", 1)[-1]
            price_cols.update(ab.split("/", 1))
    price_cols.update(h for h in header if is_distance_name(h))
    for j, name in enumerate(header):
        if _is_intraday(name, cells[j]):
            for pc in sorted(price_cols - {name}):
                found.append(Finding(file, "timestamp", f"{name}|{pc}", 1.0))
    return found, classed, notes


def _unclassed(full: tuple[list[Finding], list[tuple[Finding, str]], list[str]], schema: bool) -> list[Finding]:
    found, classed, _ = full
    done = {id(f) for f, _ in classed} if schema else set()
    return [f for f in found if id(f) not in done]


def read_sample(lines: Iterable[str], *, delimiter: str = ",", sample_rows: int = SAMPLE_ROWS
               ) -> tuple[list[str], list[list[str]]]:
    """The header and up to `sample_rows` data rows of a delimited text, '#' comment lines skipped."""
    def body() -> Iterator[str]:
        for line in lines:
            if line.lstrip("﻿").startswith("#"):
                continue
            yield line.lstrip("﻿") if line.startswith("﻿") else line
    reader = csv.reader(body(), delimiter=delimiter)
    header: list[str] = []
    rows: list[list[str]] = []
    for row in reader:
        if not header:
            if row:
                header = row
            continue
        if not row:
            continue
        rows.append(row)
        if len(rows) >= sample_rows:
            break
    return header, rows


def scan_lines_classed(file: str, lines: Iterable[str], *, allow: Iterable[Allow] = (),
                       sample_rows: int = SAMPLE_ROWS, pairs: PairList | None = None
                       ) -> tuple[list[Finding], list[tuple[Finding, str]], list[str]]:
    delim = "\t" if file.lower().endswith(".tsv") else ","
    header, rows = read_sample(lines, delimiter=delim, sample_rows=sample_rows)
    return scan_table_classed(file, header, rows, allow=allow, pairs=pairs)


def scan_lines(file: str, lines: Iterable[str], *, allow: Iterable[Allow] = (),
               sample_rows: int = SAMPLE_ROWS, schema: bool = True, pairs: PairList | None = None) -> list[Finding]:
    """The findings no declared schema classes (`schema=False`: every finding)."""
    return _unclassed(scan_lines_classed(file, lines, allow=allow, sample_rows=sample_rows, pairs=pairs), schema)


def scan_path_classed(path: Path | str, *, name: str | None = None, allow: Iterable[Allow] = (),
                      sample_rows: int = SAMPLE_ROWS, pairs: PairList | None = None
                      ) -> tuple[list[Finding], list[tuple[Finding, str]], list[str]]:
    p = Path(path)
    with open(p, encoding="utf-8", errors="replace", newline="") as fh:
        return scan_lines_classed(name or p.as_posix(), fh, allow=allow, sample_rows=sample_rows, pairs=pairs)


def scan_path(path: Path | str, *, name: str | None = None, allow: Iterable[Allow] = (),
              sample_rows: int = SAMPLE_ROWS, schema: bool = True, pairs: PairList | None = None) -> list[Finding]:
    """The findings no declared schema classes (`schema=False`: every finding)."""
    return _unclassed(scan_path_classed(path, name=name, allow=allow, sample_rows=sample_rows, pairs=pairs), schema)


# ----------------------------------------------------------------------------------------------------- the allow-list

def load_allowlist(path: Path | str | None = None) -> list[Allow]:
    p = Path(path) if path is not None else ROOT / ALLOWLIST_REL
    with open(p, encoding="utf-8", newline="") as fh:
        rows = list(csv.DictReader(line for line in fh if not line.startswith("#")))
    out: list[Allow] = []
    seen: set[tuple[str, str, str]] = set()
    for i, r in enumerate(rows, start=2):
        a = Allow(*(str(r.get(k) or "").strip() for k in ("file", "rule", "column", "reason")))
        if not (a.file and a.rule and a.column and a.reason):
            raise ValueError(f"{p.name} entry {i}: file, rule, column and reason are all required")
        if a.rule not in RULES:
            raise ValueError(f"{p.name} entry {i}: rule {a.rule!r} is not one of {RULES}")
        if a.key() in seen:
            raise ValueError(f"{p.name} entry {i}: a duplicate of an earlier entry")
        seen.add(a.key())
        out.append(a)
    return out


def apply_allowlist(findings: Sequence[Finding], allow: Sequence[Allow]) -> tuple[list[Finding], list[Allow]]:
    """(the findings no entry accepts, the entries that accepted none -- stale)."""
    used = [False] * len(allow)
    refused: list[Finding] = []
    for f in findings:
        hit = False
        for i, a in enumerate(allow):
            if a.accepts(f):
                used[i] = hit = True
        if not hit:
            refused.append(f)
    return refused, [a for a, u in zip(allow, used) if not u]


# =============================================================== declared column classes (Q-243)
# Declared column classes for the licence guard (Q-243; E-179, E-180, E-338): a result file whose writer declares every
# column's meaning is judged by that meaning, column by column, never by loosening the price test.
#
#     schema_for("results/h4_units_naive_coin_p6.csv")     # (the schema, the file kind) or None
#     classed, notes = classify(file, header, cells, findings, band=BAND)    # scan_table_classed calls it
#
# The rules above find what they always found (the `name`, `level`, `pair` and `timestamp` rules, unchanged: no
# band narrowed, no share raised, no multiplier or rule dropped). For a file whose name is one a schema here declares, a
# finding is then **classed** -- accepted with a reason naming each column's declared class -- only when every one of
# these holds; otherwise it stands, and the allow-list (`tests/price_level_allowlist.csv`) is the only way past it:
#
# 1. **The file is the writer's.** Its repository path fullmatches the schema's anchored pattern (H4-B: `results/`, then
#    `h4_units_`, `h4_trades_` or `h4_readings_`, a declared baseline, an optional part tag `_p<k>`, `.csv`; H4-C:
#    `results/h4_w42_input.csv` exactly, its kind `w42`); its header
#    holds the kind's identifying columns, no column twice, and **no column the schema does not declare** -- one
#    undeclared column (a writer that changed, or a planted column) and nothing in the file is classed.
# 2. **Every column of the finding is declared and its sampled cells satisfy its class** (the validators below): a 0/1
#    flag holds only 0 and 1, a share only numbers in [0, 1], a count, day, index or clock bar only whole numbers (a bar
#    also below the price band). A price written under a declared count, flag, share or bar name fails its class (a
#    level on the 0.25 grid is a whole number only one time in four), and the column is then classed for nothing.
# 3. **The rule's own condition:**
#    - `name`: only a column the schema lists by name with its reason (H4-B: `be_open`, the bar the break-even move
#      opens at -- `open` as a time, not a price), its class satisfied;
#    - `level`: only a column classed `count`, `day`, `index` or `year`, its cells whole numbers -- **never** a dollar,
#      tick, ratio or statistic column, so a level written under a declared dollar name is still refused by `level`;
#    - `pair` `m * a / b`: **only an exact label (`a/b` or `100*a/b`) that the reviewed pair list names for the
#      file's schema and kind** (`PAIRS_REL`, `tests/price_level_pairs.csv`: columns `schema,kind,pair,reason`, one
#      entry a pair, each with its reason by the two columns' meaning, built from the names-only scans of the PC's
#      finished H4-B parts and merged files and reviewed as allow-list entries are), both columns satisfying their
#      classes (2). No pair is classed by its columns' classes alone: a pair the list does not name is refused, and a
#      file of a schema with no list (the file missing) has every pair refused. A new pair a later part shows (of
#      P-16's parts only p6pc and p7pc were scanned) is refused until the lead lists it after review. Whether every
#      entry is still used is checked on demand on the run folders (`pair_usage`, `check_price_levels --pair-usage`),
#      never in the fast tier, which holds no H4-B file;
#    - `timestamp`: never classed.
# 4. **The writer's identities** (`Schema.identities`, `identity_holds`), where the writer fixes one: every column of
#    an identity the sample breaks is classed in no finding, so a price planted in one of them is refused although
#    its pair is listed. H4-B units: the cash spent to the first pass or payout is at most the peak out-of-pocket over
#    the same window, and equal to it on the rows the event's censored flag is 1. H4-B trades (the redraw,
#    `extended/three_way_baseline.py` `_law`): `p = L_ticks / (L_ticks + G)` on every row `p` is logged (a race);
#    `G <= target_ticks(R, stop_ticks) = floor(R x stop_ticks + 1e-9)` (equal unless the need caps it); and
#    `L_ticks <= stop_ticks` (`L = min(stop_ticks x d, room - e - xs)`). H4-C (`results/h4_w42_input.csv`, Q-188d:
#    the units' cells copied, `H4C`): the cash spent to the first pass and to the first payout are each at most
#    `peak_oop_12_months` on every row both are numbers.
#
# **Where a false pass could still enter** (said so the schema is not over-trusted):
#    - **a leak under exactly a listed pair passes**, as it would under an allow-list entry: the list says which column
#      pairs reach the band by their meaning, and a price-derived quantity a writer put under those two names, in that
#      form, is not told apart (for example a level on the flagged rows of a listed dollar-over-flag pair whose
#      numerator no identity ties -- `peak_oop_126`, `peak_oop_12_months` -- or carried in a tied column and its
#      bound together);
#    - a price-derived quantity under a declared dollar, tick, ratio or statistic name whose own column is not a level
#      and which forms no unlisted pair (those classes cannot be checked from their cells);
#    - a level rounded to a whole number under a declared count, day or index name; rows past the guard's sample.
#    The writer's declaration is pinned by the tests (`tests/test_price_level_schema.py`: the trade log's columns are
#    `scripts/h4_rebaseline.py`'s `TRADE_LOG_COLS`; every other declared name matches a name or name template the
#    writer's code holds -- names, not meanings: no test ties a column's declared class to what the writer computes),
#    and a column the writer adds is undeclared, so its file is classed for nothing until the schema here names it
#    (fail-safe).
#
# (It lives in this module, not one of its own: this module is on F-13's draft deciding-files line, whose import
# closure `tests/test_f13_draft.py` holds.)

# ------------------------------------------------------------------------------------------------------ the classes

#: each class's meaning, said in every reason that cites it
CLASSES: dict[str, str] = {
    "flag": "a 0/1 flag",
    "share": "a share or probability in [0, 1]",
    "count": "a whole count",
    "day": "a whole count of sessions",
    "index": "an ordinal index (-1 for none)",
    "code": "a whole-number code",
    "year": "a calendar year",
    "bar": "a bar of the session's clock, below the price band",
    "tickcount": "a whole number of ticks (a distance, not a level)",
    "dollar": "dollars of the user's own cash (a fee, cost, payout, net, room or need)",
    "ticks": "a distance in ticks (the design's or the drawn walk's), not a level",
    "ratio": "a dimensionless ratio, rate or mean (a reward multiple, sigma, hours, a mean count)",
    "stat": "a statistic of a per-unit measure (a quantile, variance or difference of dollars, days, counts or shares)",
    "text": "a label, a date or an encoded record",
}
#: classes whose cells are checked whole numbers (a bar also below the band; a flag 0 or 1)
WHOLE = frozenset({"flag", "count", "day", "index", "code", "year", "bar", "tickcount"})
#: classes the `level` rule may be classed for: whole numbers that count or index something
LEVEL_OK = frozenset({"count", "day", "index", "year"})
#: classes whose cells cannot be checked beyond being numbers
UNCHECKED = frozenset({"dollar", "ticks", "ratio", "stat"})
assert WHOLE | UNCHECKED | {"share", "text"} == set(CLASSES)

_TRUE_FALSE = frozenset({"true", "false"})
_WHOLE_TOL = 1e-9


@dataclass(frozen=True)
class Schema:
    """One writer's declared columns: `kinds[kind][column] = class`, the file pattern (a fullmatch with a group
    `kind`), the identifying columns each kind's header must hold, and the columns a `name` finding may be classed for
    (with the reason)."""
    name: str
    writer: str
    pattern: re.Pattern
    kinds: Mapping[str, Mapping[str, str]]
    required: Mapping[str, tuple[str, ...]]
    name_ok: Mapping[str, Mapping[str, str]] = field(default_factory=dict)
    #: the writer's identities by kind (`Identity`): a column of one the sample breaks is classed in no finding
    identities: Mapping[str, tuple["Identity", ...]] = field(default_factory=dict)


@dataclass(frozen=True)
class Identity:
    """An identity the writer's arithmetic fixes among `columns` (`identity_holds` checks it on the sample):
    - `bounded` (column, bound, flag): column at most bound on every row both are numbers, equal to it where flag is 1;
    - `race_p` (p, L_ticks, G): `p = L_ticks / (L_ticks + G)` on every row where p is a number;
    - `target` (G, R, stop_ticks): `G <= floor(R x stop_ticks + 1e-9)` on every row where G is a number;
    - `at_most` (column, bound): column at most bound on every row where column is a number;
    - `both_at_most` (column, bound): column at most bound on every row where both are numbers (a bound over a
      longer window, blank where the unit's window is shorter -- H4-C, Q-188d)."""
    check: str
    columns: tuple[str, ...]

    def says(self) -> str:
        c = self.columns
        return {"bounded": lambda: f"{c[0]} at most {c[1]} on every row, equal to it where {c[2]} is 1",
                "race_p": lambda: f"{c[0]} = {c[1]} / ({c[1]} + {c[2]}) on every row {c[0]} is logged",
                "target": lambda: f"{c[0]} at most floor({c[1]} x {c[2]} + 1e-9), the target in ticks",
                "at_most": lambda: f"{c[0]} at most {c[1]} on every row",
                "both_at_most": lambda: f"{c[0]} at most {c[1]} on every row both are numbers"}[self.check]()


# ----------------------------------------------------------------------------------------------- H4-B's declaration

_H4B_BASELINES = ("naive_coin", "p14", "p15", "p16")      # scripts/h4_rebaseline.py BASELINES (BASELINE_LATENCY's keys)

#: the per-unit scorecard (`results/h4_units_*.csv`): `extended/h4_audit.py` `extract_unit_measures` writes every
#: column but the beside counts, which `scripts/h4_rebaseline.py` `_h4b_start_chunk` adds (`beside`)
H4B_UNITS: dict[str, str] = {
    "baseline": "text", "arm": "text", "reading": "text", "block": "text", "start_idx": "index", "start": "text",
    "seed": "index", "sessions_left": "day", "obs": "day", "strict_overlaps": "count",
    "net_month_1": "dollar", "peak_month_1": "dollar", "net_month_2": "dollar", "peak_month_2": "dollar",
    "net_month_3": "dollar", "peak_month_3": "dollar",
    "first_pass_days": "day", "cash_to_first_pass": "dollar", "cash_to_first_pass_censored": "flag",
    "evaluations_before_first_pass": "count", "evaluations_before_first_pass_censored": "flag",
    "first_payout_days": "day", "spent_before_first_payout": "dollar", "spent_before_first_payout_censored": "flag",
    "first_payout_size": "dollar", "break_even_days_126": "day", "net_month_6": "dollar", "peak_oop_126": "dollar",
    "longest_wait_126": "day", "longest_wait_126_censored": "flag",
    "orders_max": "count", "orders_mean": "ratio", "accounts_max": "count", "accounts_mean": "ratio",
    "screen_hours_mean": "ratio", "screen_hours_max": "ratio", "taken_mean": "ratio", "offered_mean": "ratio",
    "passed_by_21": "flag", "paid_by_21": "flag",
    "peak_oop_12_months": "dollar", "share_months_positive": "share", "net_month_12": "dollar",
    "return_on_money_at_risk": "ratio", "monthly_net_4_12_median": "dollar", "monthly_net_4_12_mean": "dollar",
    "spread_monthly_net": "dollar", "payouts_per_month": "ratio", "payouts_per_fee": "ratio",
    "longest_no_payout_months": "count", "largest_month_payout_share": "share",
    "break_even_days_252": "day", "fell_below_be_252": "flag", "deepest_fall_after_be_252": "dollar",
    "first_pass_days_252": "day", "cash_to_first_pass_252": "dollar", "cash_to_first_pass_252_censored": "flag",
    "evaluations_before_first_pass_252": "count", "evaluations_before_first_pass_252_censored": "flag",
    "first_payout_days_252": "day", "spent_before_first_payout_252": "dollar",
    "spent_before_first_payout_252_censored": "flag", "first_payout_size_252": "dollar",
    "longest_wait_252": "day", "longest_wait_252_censored": "flag",
    "fill_failures": "count", "day_ends": "count", "out_of_room_accounts": "count",
    "time_exit_clip_credit": "dollar", "funded_lifetimes": "text",
    "move_trades": "count", "b_redrawn": "count", "b_historical": "count", "be_differs": "count",
    "be_unrecorded": "count", "tb_overlaps": "count",
}

#: the 1 % audit sample's taken-trade log (`results/h4_trades_*.csv`): `scripts/h4_rebaseline.py` `TRADE_LOG_COLS`,
#: written by `_format_sampled_trade_rows` ("ticks and times only, no prices")
H4B_TRADES: dict[str, str] = {
    "baseline": "text", "arm": "text", "reading": "text", "start": "index", "start_date": "text",
    "seed_index": "index", "day_idx": "index", "trade_date": "text", "trade_idx": "index", "acct_kind": "text",
    "acct_index": "index", "decision": "bar", "sub": "index", "underlying": "text", "fill_bar": "bar",
    "exit_bar_at_R": "bar", "exit_bar_latest": "bar", "time_limit": "bar", "be_open": "bar", "sigma": "ratio",
    "stop_ticks": "tickcount", "R": "ratio", "kind_hist": "text", "G": "ticks", "L_ticks": "ticks", "room": "dollar",
    "d": "dollar", "fee": "dollar", "e_cost": "dollar", "xt_cost": "dollar", "xs_cost": "dollar", "xf_cost": "dollar",
    "law": "text", "exit_code": "code", "p": "share", "s1": "count", "n1": "count", "s2": "count", "n2": "count",
    "move_x": "ticks", "move_moved": "flag", "move_G2": "ticks", "move_down2": "ticks", "race_need": "flag",
    "out": "dollar", "need": "dollar", "need_logged": "flag",
}

#: the summary readings (`results/h4_readings_*.csv`): `scripts/h4_rebaseline.py` `summarise_baseline_readings`, with
#: `extended/journey_measures.py` `coin_readings` (r1, r2, r3, n_eff) and `design_coin_readings`
H4B_READINGS: dict[str, str] = {
    "baseline": "text", "arm": "text", "reading": "text", "comparator_label": "text", "measure": "text",
    "horizon": "day", "n_starts": "count", "n_seeds": "count", "share_window_after_last_cut": "share",
    "r1_p10": "stat", "r1_p50": "stat", "r1_p90": "stat", "r1_share": "share",
    "r2_median_day_p10": "stat", "r2_median_day_p90": "stat", "r2_spread_p10": "stat", "r2_spread_p50": "stat",
    "r2_spread_p90": "stat", "r2_q_p10": "share", "r2_q_p50": "share", "r2_q_p90": "share",
    "r3_p10": "stat", "r3_p50": "stat", "r3_p90": "stat",
    "n_eff_median_seed": "stat", "n_eff_day_means": "stat",
    "var_within": "stat", "var_between": "stat", "share_start_day": "share",
    "worst_year": "year", "worst_year_val": "stat",
    "fill_failures_total": "count", "day_ends_total": "count", "out_of_room_total": "count",
    "time_exit_clip_credit_total": "dollar", "move_trades_total": "count", "b_redrawn_total": "count",
    "b_historical_total": "count", "be_differs_total": "count", "tb_overlaps_total": "count",
    "strict_overlaps_total": "count",
    "sq_n_censored": "count", "sq_p10_exact": "flag", "sq_p50_exact": "flag", "sq_p90_exact": "flag",
    "n_finite": "count", "path_structure_edge": "stat", "reading_label": "text", "record_read": "text",
}

H4B = Schema(
    name="H4-B",
    writer="scripts/h4_rebaseline.py run_h4_b (E-287; Q-188b)",
    pattern=re.compile(r"results/h4_(?P<kind>units|trades|readings)_(?:" + "|".join(_H4B_BASELINES)
                       + r")(?:_p[1-9][0-9]?)?\.csv"),
    kinds={"units": H4B_UNITS, "trades": H4B_TRADES, "readings": H4B_READINGS},
    required={"units": ("baseline", "arm", "reading", "start_idx", "seed", "sessions_left"),
              "trades": ("baseline", "arm", "reading", "start", "seed_index", "trade_idx"),
              "readings": ("baseline", "arm", "reading", "measure", "horizon")},
    name_ok={"trades": {"be_open": "the bar the break-even move opens at (`TradeFacts.be_open`, against `limit` and "
                                   "`entry`): `open` as a time on the session's clock, not an opening price"}},
    identities={
        # extended/h4_audit.py extract_unit_measures: the cash spent to an event is `spent_before(rel, k)`, the deepest
        # net below zero over closes 0 .. k - 1 with k at most W + 1 (`journey_measures.spent_to_event`), so never more
        # than the peak out-of-pocket over closes 0 .. W (`peak_oop`, the same `rel`), and equal to it when the event
        # did not come by W (k = W + 1, the censored flag 1); W = 126 (`peak_oop_126`) and 252 (`peak_oop_12_months`)
        "units": (Identity("bounded", ("cash_to_first_pass", "peak_oop_126", "cash_to_first_pass_censored")),
                  Identity("bounded", ("spent_before_first_payout", "peak_oop_126",
                                       "spent_before_first_payout_censored")),
                  Identity("bounded", ("cash_to_first_pass_252", "peak_oop_12_months",
                                       "cash_to_first_pass_252_censored")),
                  Identity("bounded", ("spent_before_first_payout_252", "peak_oop_12_months",
                                       "spent_before_first_payout_252_censored"))),
        # extended/three_way_baseline.py `_law` (the redraw), logged by scripts/h4_rebaseline.py
        # `_format_sampled_trade_rows`: G = target_ticks(R, stop_ticks), or less when the need caps it; L = min(stop_ticks
        # x d, room - e - xs) and L_ticks = L / d; a race's p = L / (L + G d) = L_ticks / (L_ticks + G)
        "trades": (Identity("race_p", ("p", "L_ticks", "G")),
                   Identity("target", ("G", "R", "stop_ticks")),
                   Identity("at_most", ("L_ticks", "stop_ticks"))),
    },
)

# ----------------------------------------------------------------------------------------------- H4-C's declaration

#: H4-C's one collection result (`results/h4_w42_input.csv`; Q-188d): `scripts/h4_collect.py` `collect_from_units`
#: copies each baseline's cells of `wave42.REQUIRED`'s measures from `results/h4_units_<baseline>.csv` cell for cell
#: (`mats[k][si, ci] = v`, the units row's own column `k`), and `extended/h4_collect.py` `rows_from_readings` writes
#: them after its `ID_COLUMNS`. Each measure keeps its H4-B units class (`H4B_UNITS`): the same writer's value. The
#: names are literal (this module imports neither file: its import closure is F-13's deciding files); a test pins
#: them to `extended.h4_collect.COLUMNS`.
_H4C_MEASURES = ("accounts_max", "cash_to_first_pass", "first_pass_days", "first_payout_days", "net_month_1",
                 "net_month_2", "net_month_3", "orders_max", "peak_month_1", "peak_month_2", "peak_month_3",
                 "peak_oop_12_months", "share_months_positive", "spent_before_first_payout", "taken_mean")
H4C_W42: dict[str, str] = {"baseline": "text", "start": "text", "seed": "index",
                           **{c: H4B_UNITS[c] for c in _H4C_MEASURES}}

H4C = Schema(
    name="H4-C",
    writer="scripts/h4_collect.py collect_from_units, extended/h4_collect.py rows_from_readings (H4-C; Q-188d)",
    pattern=re.compile(r"results/h4_(?P<kind>w42)_input\.csv"),
    kinds={"w42": H4C_W42},
    required={"w42": ("baseline", "start", "seed")},
    identities={
        # the units' `bounded` identity without its 126-close bound (not collected): the cash spent to an event by
        # close 126 (`spent_to_event(rel, ., 126)`, `max(0, -min rel[0 .. k - 1])` with k at most 127) is at most the
        # peak out-of-pocket over closes 0 .. 252 (`peak_oop(rel, 252)`) wherever the unit has both (the 252-close
        # peak is blank on a unit with fewer than 252 sessions left)
        "w42": (Identity("both_at_most", ("cash_to_first_pass", "peak_oop_12_months")),
                Identity("both_at_most", ("spent_before_first_payout", "peak_oop_12_months"))),
    },
)

SCHEMAS: tuple[Schema, ...] = (H4B, H4C)


# ------------------------------------------------------------------------------------------------------ the checks

def schema_for(file: str) -> tuple[Schema, str] | None:
    """The schema declaring `file` (a repository path, `/`-separated) and the file's kind, or None."""
    for s in SCHEMAS:
        m = s.pattern.fullmatch(file)
        if m is not None:
            return s, m.group("kind")
    return None


def _num(cell: str) -> float | None:
    """A cell as a number (NaN for 'nan'/'inf' and the like), or None when it is not a number."""
    try:
        return float(cell)
    except ValueError:
        return None


#: the relative tolerance of a writer's identity (`bounded`, `identity_holds`): the cells are the writer's floats,
#: written in full
BOUND_TOL = 1e-9


def _fin(cell: str) -> float | None:
    """A cell as a finite number, or None."""
    v = _num(cell.strip()) if cell.strip() else None
    return v if v is not None and np.isfinite(v) else None


def target_ticks(R: float, stop_ticks: float) -> int:
    """The target in ticks at R, as the writer computes it (`extended/three_way_baseline.py` `target_ticks`, pinned by
    a test; not imported: this module's import closure is F-13's deciding files)."""
    return int(np.floor(float(R) * int(stop_ticks) + 1e-9))


def identity_holds(ident: Identity, cols: Mapping[str, Sequence[str]]) -> bool:
    """Whether the sample keeps `ident` (`cols[c]`: column c's sampled cells, rows matched by position)."""
    c = ident.columns
    if ident.check == "bounded":
        return bounded(cols[c[0]], cols[c[1]], cols[c[2]])
    for row in zip(*(cols[k] for k in c)):
        v = [_fin(x) for x in row]
        if ident.check == "race_p":
            if v[0] is None:
                continue
            if v[1] is None or v[2] is None or not v[1] + v[2] > 0:
                return False
            if abs(v[0] - v[1] / (v[1] + v[2])) > BOUND_TOL:
                return False
        elif ident.check == "target":
            if v[0] is None:
                continue
            if v[1] is None or v[2] is None or v[2] != round(v[2]):
                return False
            if v[0] > target_ticks(v[1], v[2]) + BOUND_TOL * max(1.0, abs(v[0])):
                return False
        elif ident.check == "at_most":
            if v[0] is None:
                continue
            if v[1] is None or v[0] > v[1] + BOUND_TOL * max(1.0, abs(v[1])):
                return False
        elif ident.check == "both_at_most":
            if v[0] is None or v[1] is None:
                continue
            if v[0] > v[1] + BOUND_TOL * max(1.0, abs(v[1])):
                return False
        else:
            raise ValueError(f"no identity check {ident.check!r}")
    return True


def bounded(cells: Sequence[str], bound: Sequence[str], flag: Sequence[str]) -> bool:
    """Whether `cells` keeps the identity `(column, bound, flag)`: at most `bound` on every row where both are finite
    numbers and equal to it on every row where `flag` is 1 -- where the flag is 1 both must be finite numbers. Rows
    are matched by position; a blank row is skipped unless flagged."""
    for x, y, f in zip(cells, bound, flag):
        fv = _num(f.strip()) if f.strip() else None
        flagged = fv == 1.0 or f.strip().lower() == "true"
        xv = _num(x.strip()) if x.strip() else None
        yv = _num(y.strip()) if y.strip() else None
        both = xv is not None and yv is not None and np.isfinite(xv) and np.isfinite(yv)
        if flagged and not both:
            return False
        if not both:
            continue
        tol = BOUND_TOL * max(1.0, abs(yv))
        if xv > yv + tol or (flagged and abs(xv - yv) > tol):
            return False
    return True


def satisfies(cls: str, cells: Sequence[str], band: tuple[float, float]) -> bool:
    """Whether every non-empty cell satisfies the class (a non-finite number is a blank)."""
    if cls == "text":
        return True
    for raw in cells:
        c = raw.strip()
        if not c:
            continue
        if cls == "flag" and c.lower() in _TRUE_FALSE:
            continue
        v = _num(c)
        if v is None:
            return False
        if not np.isfinite(v):
            continue
        whole = abs(v - round(v)) <= _WHOLE_TOL
        if cls == "flag":
            ok = v in (0.0, 1.0)
        elif cls == "share":
            ok = 0.0 <= v <= 1.0
        elif cls in ("count", "day", "tickcount"):
            ok = whole and v >= 0
        elif cls == "index":
            ok = whole and v >= -1
        elif cls == "code":
            ok = whole
        elif cls == "year":
            ok = whole and 1900 <= v <= 2100
        elif cls == "bar":
            ok = whole and 0.0 <= v < band[0]
        else:                                          # dollar, ticks, ratio, stat: a number
            ok = True
        if not ok:
            return False
    return True


#: a pair label as the `pair` rule writes it: `a/b` (m = 1) or `100*a/b` (m = 100)
_PAIR_RE = re.compile(r"(?:(?P<m>100)\*)?(?P<a>[^*/]+)/(?P<b>[^*/]+)")
PAIR_COLUMNS = ("schema", "kind", "pair", "reason")


def pair_columns(label: str) -> tuple[str, str] | None:
    """(a, b) of a `pair` label, or None when it is not one."""
    m = _PAIR_RE.fullmatch(label)
    return (m["a"], m["b"]) if m else None


def load_pairs(path: Path | str | None = None) -> dict[tuple[str, str], dict[str, str]]:
    """The reviewed pair list (`PAIRS_REL`): `{(schema name, kind): {pair label: reason}}`. Each entry names a schema
    of `SCHEMAS`, one of its kinds, an exact label whose two columns that kind declares (distinct, neither `text`) and a
    reason; a malformed or repeated entry raises ValueError. A missing file lists no pair (every pair refused)."""
    p = Path(path) if path is not None else ROOT / PAIRS_REL
    if not p.is_file():
        return {}
    with open(p, encoding="utf-8", newline="") as fh:
        reader = csv.DictReader(line for line in fh if not line.startswith("#"))
        if tuple(reader.fieldnames or ()) != PAIR_COLUMNS:
            raise ValueError(f"{p.name}: the columns are {list(reader.fieldnames or ())}, not {list(PAIR_COLUMNS)}")
        rows = list(reader)
    by_name = {s.name: s for s in SCHEMAS}
    out: dict[tuple[str, str], dict[str, str]] = {}
    for i, r in enumerate(rows, start=1):
        name, kind, label, reason = (str(r.get(k) or "").strip() for k in PAIR_COLUMNS)
        if not (name and kind and label and reason):
            raise ValueError(f"{p.name} entry {i}: schema, kind, pair and reason are all required")
        schema = by_name.get(name)
        if schema is None or kind not in schema.kinds:
            raise ValueError(f"{p.name} entry {i}: no schema {name!r} with a kind {kind!r}")
        ab = pair_columns(label)
        decl = schema.kinds[kind]
        if ab is None or ab[0] == ab[1] or not all(c in decl and decl[c] != "text" for c in ab):
            raise ValueError(f"{p.name} entry {i}: {label!r} is not a pair label of two distinct numeric columns the "
                             f"{name} {kind} schema declares")
        listed = out.setdefault((name, kind), {})
        if label in listed:
            raise ValueError(f"{p.name} entry {i}: a duplicate of an earlier entry")
        listed[label] = reason
    return out


def classify(file: str, header: Sequence[str], cells: Sequence[Sequence[str]], findings: Sequence,
             *, band: tuple[float, float], pairs: PairList | None = None
             ) -> tuple[list[tuple[object, str]], list[str]]:
    """(the findings classed by a declared schema, each with its reason; notes on why a declared file or column was
    not classed). `cells[j]` are column j's sampled cells, `findings` the guard's `Finding`s on this table, `pairs` the
    reviewed pair list (`load_pairs`; None: this repository's `PAIRS_REL`)."""
    hit = schema_for(file)
    if hit is None:
        return [], []
    schema, kind = hit
    if pairs is None:
        pairs = load_pairs()
    listed = pairs.get((schema.name, kind), {})
    decl = schema.kinds[kind]
    head = [h.strip() for h in header]
    notes: list[str] = []
    undeclared = [h for h in head if h not in decl]
    dupes = sorted({h for h in head if head.count(h) > 1})
    missing = [c for c in schema.required[kind] if c not in head]
    if undeclared or dupes or missing:
        why = "; ".join(x for x in (
            f"undeclared columns {undeclared[:8]}" if undeclared else "",
            f"repeated columns {dupes[:8]}" if dupes else "",
            f"missing identifying columns {missing}" if missing else "") if x)
        notes.append(f"{file}: the {schema.name} {kind} schema is not applied ({why}): no finding of it is classed")
        return [], notes
    col = {h: j for j, h in enumerate(head)}
    ok: dict[str, bool] = {}
    kept: dict[int, bool] = {}

    def cells_of(c: str) -> Sequence[str]:
        return cells[col[c]] if c in col and col[c] < len(cells) else []

    def good(c: str) -> bool:
        if c not in ok:
            ok[c] = satisfies(decl[c], cells_of(c), band)
            if not ok[c]:
                notes.append(f"{file}: column {c} fails its declared class {decl[c]} ({CLASSES[decl[c]]}): "
                             "nothing involving it is classed")
            for i, ident in enumerate(schema.identities.get(kind, ())):
                if not ok[c] or c not in ident.columns:
                    continue
                if i not in kept:
                    kept[i] = (all(k in col for k in ident.columns)
                               and identity_holds(ident, {k: cells_of(k) for k in ident.columns}))
                if not kept[i]:
                    ok[c] = False
                    notes.append(f"{file}: column {c} is in a writer's identity the sample breaks "
                                 f"({ident.says()}): nothing involving it is classed")
        return ok[c]

    def says(c: str) -> str:
        return f"{c} is {CLASSES[decl[c]]} ({decl[c]})"

    tag = f"{schema.name} {kind} schema ({schema.writer})"
    out: list[tuple[object, str]] = []
    unlisted: list[str] = []
    for f in findings:
        reason = None
        if f.rule == "name":
            why = schema.name_ok.get(kind, {}).get(f.column)
            if why and good(f.column):
                reason = f"{tag}: {f.column}: {why}"
        elif f.rule == "level":
            if decl[f.column] in LEVEL_OK and good(f.column):
                reason = f"{tag}: {says(f.column)}, every sampled cell a whole number"
        elif f.rule == "pair":
            why = listed.get(f.column)
            ab = pair_columns(f.column)
            if why is None or ab is None:
                unlisted.append(f.column)
            elif all(c in decl and good(c) for c in ab):
                reason = f"{tag}: {f.column} is listed in {PAIRS_REL}: {why}; {says(ab[0])}; {says(ab[1])}"
        if reason is not None:
            out.append((f, reason))
    if unlisted:
        notes.append(f"{file}: {len(unlisted)} pair(s) not on the reviewed pair list ({PAIRS_REL}, {schema.name} "
                     f"{kind}), refused until the lead lists each after review: {sorted(unlisted)[:8]}")
    return out, notes


def pair_usage(paths: Iterable[Path | str], pairs: PairList | None = None
               ) -> tuple[list[tuple[str, str, str]], list[str], int]:
    """The reviewed pair list's stale-entry check (f-4 of Q-243's fix check), run on demand -- never in the fast tier,
    which holds no H4-B file: each path a declared file (named `results/<its file name>`), scanned as the guard scans
    it. Returns (the entries -- schema, kind, label -- no classed finding of these files used, sorted; the paths no
    schema declares; the number of files scanned). Names only."""
    pairs = load_pairs() if pairs is None else pairs
    used: set[tuple[str, str, str]] = set()
    skipped: list[str] = []
    n = 0
    for path in paths:
        name = f"results/{Path(path).name}"
        hit = schema_for(name)
        if hit is None:
            skipped.append(str(path))
            continue
        n += 1
        _, classed, _ = scan_path_classed(path, name=name, pairs=pairs)
        used.update((hit[0].name, hit[1], f.column) for f, _ in classed if f.rule == "pair")
    listed = {(s, k, label) for (s, k), entries in pairs.items() for label in entries}
    return sorted(listed - used), skipped, n


# ---------------------------------------------------------------------------------------------------------- the tree

def _git(root: Path, *args: str, env: Mapping[str, str] | None = None) -> subprocess.CompletedProcess:
    return subprocess.run(["git", *args], cwd=root, capture_output=True, timeout=60, env=env)


def _git_env(index_file: str | None) -> dict[str, str]:
    env = {k: v for k, v in os.environ.items() if k not in ("GIT_DIR", "GIT_WORK_TREE", "GIT_PREFIX")}
    env.pop("GIT_INDEX_FILE", None)
    if index_file:
        env["GIT_INDEX_FILE"] = str(Path(index_file).absolute())     # git may hand a hook a relative path
    return env


def is_candidate(path: str) -> bool:
    return path.lower().endswith(SUFFIXES) and not path.startswith("vendor/")


def candidate_entries(root: Path, index_file: str | None = None) -> list[tuple[str, str]]:
    """(path, blob sha) of every index entry the guard covers: tracked or staged, `.csv`/`.tsv`, outside `vendor/`."""
    out = _git(root, "ls-files", "-s", "-z", env=_git_env(index_file))
    if out.returncode:
        raise RuntimeError(f"git ls-files failed in {root}: {out.stderr.decode(errors='replace').strip()}")
    entries: list[tuple[str, str]] = []
    for rec in out.stdout.decode("utf-8", errors="replace").split("\0"):
        if not rec:
            continue
        meta, path = rec.split("\t", 1)
        mode, sha, stage = meta.split()
        if stage in ("0", "2") and is_candidate(path):
            entries.append((path, sha))
    return sorted(set(entries))


def _blob_lines(root: Path, sha: str, sample_rows: int) -> list[str]:
    """The first lines of a blob, enough for the header, comments and the sample; the rest is not read."""
    proc = subprocess.Popen(["git", "cat-file", "blob", sha], cwd=root, stdout=subprocess.PIPE,
                            stderr=subprocess.DEVNULL, env=_git_env(None))
    lines: list[str] = []
    data_lines = 0
    try:
        assert proc.stdout is not None
        text = io.TextIOWrapper(proc.stdout, encoding="utf-8", errors="replace", newline="")
        for line in text:
            lines.append(line)
            if not line.startswith("#"):
                data_lines += 1
                if data_lines > sample_rows + 1:
                    break
    finally:
        proc.kill()
        proc.wait(timeout=30)
    return lines


def check_tree(root: Path | str = ROOT, *, source: str = "worktree", index_file: str | None = None,
               allow: Sequence[Allow] | None = None, allowlist: Path | str | None = None,
               pairs: PairList | None = None, pairlist: Path | str | None = None,
               sample_rows: int = SAMPLE_ROWS) -> Report:
    """Scan every candidate file of `root` and judge the findings against the allow-list.

    `source="worktree"` reads the working tree's copy (the index's when the file is missing from the working tree);
    `source="index"` reads the index's blob -- what a commit records -- from `index_file` (the hook passes git's
    GIT_INDEX_FILE) or the default index. The allow-list and the reviewed pair list are `root`'s working-tree copies
    unless given (`allow`/`allowlist`, `pairs`/`pairlist`; the Mac agent passes origin/master's)."""
    if source not in ("worktree", "index"):
        raise ValueError("source is 'worktree' or 'index'")
    root = Path(root)
    t0 = time.perf_counter()
    if allow is None:
        allow = load_allowlist(allowlist if allowlist is not None else root / ALLOWLIST_REL)
    if pairs is None:
        pairs = load_pairs(pairlist if pairlist is not None else root / PAIRS_REL)
    rep = Report()
    for path, sha in candidate_entries(root, index_file):
        rep.files.append(path)
        wt = root / path
        if source == "worktree" and wt.is_file():
            found, classed, notes = scan_path_classed(wt, name=path, allow=allow, sample_rows=sample_rows,
                                                      pairs=pairs)
        else:
            found, classed, notes = scan_lines_classed(path, _blob_lines(root, sha, sample_rows), allow=allow,
                                                       sample_rows=sample_rows, pairs=pairs)
        rep.findings.extend(found)
        rep.classed.extend(classed)
        rep.notes.extend(notes)
    done = {id(f) for f, _ in rep.classed}
    rep.refused, rep.stale = apply_allowlist([f for f in rep.findings if id(f) not in done], allow)
    rep.seconds = time.perf_counter() - t0
    return rep
