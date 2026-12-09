"""Q-290 (F-13 text 3's head item 14, sections 10 and 11): the rules a search-years-only round's real path, reports and
start obey -- each a refusing check with a planted control in `tests/test_survey_text3.py`.

    from extended import survey_text3 as T3
    rp = T3.real_protocol(protocol)          # (i) the real path's own protocol: the block cut at REAL_LAST
    T3.check_real_protocol(rp)               # (i) refuses a block ending after 2021-12-31
    facts = T3.real_facts(facts, dates)      # (ii) the trade table restricted to days on or before REAL_LAST
    T3.check_real_facts(facts, dates)        # (ii) a 2022 fact refuses
    T3.check_real_horizons(starts, dates)    # (iii) every real-path start read to the block's end, never past it
    T3.baseline_real_output(runner, rp)      # (iv) the baselines' real path on that protocol only
    T3.scan_report(rows, where)              # (v) no real-path key on a 2022 or 2023 row; no raw unresolved_share
    T3.scan_journal(records)                 # (v) the same over the checkpoint journal's records
    s = SCR.unresolved_split(dates, flat, years)   # (v') the gate's key split at source
    T3.trade_lift(trade)                     # (viii) the per-trade lift against R-10's law, paired on the same fill
    T3.check_ledger_gate(decisions, "F-13", sha)   # (ix) the round's start row cites the trigger screen's ledger row

**(i)-(iii): the real path on 2020 and 2021 only** (section 10 (b'), the lead's constraint and ruling of 2026-12-07):
the real path is built on **its own protocol** -- the design arm's block cut at `REAL_LAST`, the same seeds, horizon,
stride and offset, so its starts are the design's first ones -- and never computed on a later session and filtered
afterwards. `survey_reading.real_output` refuses any other (`check_real_protocol`); `survey_reading.real_arms`
builds its facts from the table restricted to days on or before `REAL_LAST` and refuses a later one
(`check_real_facts`); every start's horizon is counted to that block's end (`starts_of` on the real protocol) and a
horizon reaching 2022 refuses (`check_real_horizons`). The survey's sessions left for the real path are counted to
`REAL_LAST` on the pinned calendar (`real_sessions_left`).

**(iv): the baselines' real path** read once on the real protocol: `baseline_real_output` refuses any other, then
reads `runner.baseline_real_arms(protocol)` -- **which no runner offers yet** (the four registered baselines' as-traded
reading through the baseline mode's race is not built: `survey_replay.simulate` takes no outcome), so a text-3 run
refuses there until it is (stated in the hand-back of Q-290, never skipped).

**(v): the report scan**, run on every report row and on the checkpoint journal's records before anything is written:
any real-path key (`REAL_PATH_KEYS`, matched by name) on a row or group dated 2022 or 2023 refuses; any resolution key
(`RESOLUTION_KEYS`) of 2022 or 2023 refuses; a gate reason naming either year refuses; and **a raw
`unresolved_share`** -- the gate's key, whose value is the largest of the overall and every year's share -- refuses
anywhere (`RAW_GATE_KEY`). **(v'): the gate's key split at source** (`survey_screen.unresolved_split`): the pooled share,
the 2020 and 2021 shares and one pass/fail bit for the per-year line, the only resolution figures a call may return.

**(viii): the lift's zero line** (section 10 (b)): per trade, the real net outcome in R less the zero-edge expectation of
the same trade at its own fill, room c and costs -- R-10's race for a trade that cannot reach a forced flatten, its
stopped walk (sigma and T read on bars closed before the fill) for one that can -- and the win-rate lift, a real win
(net above zero) less **P(win) = P(net > 0) under that law**: the target branch plus the walk's time exits booked above
zero, never P(target) alone (which shows a positive lift on a driftless path; the planted control).

**(ix): the ledger gate** (section 2; the re-read's n-3): a text-3 run refuses at its start unless the round's start
row (`round-start: F-NN @ <sha256> -- runner <commit> -- <text>`, the reader's form proposed by the head's item 15 (a))
exists in `DECISIONS.md` and cites, by id, a row recording the trigger screen's exposure-ledger entries (`LEDGER_MARK`)
or the trigger screen's pin row (a row naming `TRIGGER_SCREEN_FILE` as pinned).

**Section 11's breakdown** (`tercile_cuts`, `tercile_of`, `groups_of`, `breakdown_flags`): a start's year its first
session's, its tercile v(t) against the inverted empirical CDF's one-third and two-thirds points
(`s1_range.quantile`) over the search-year starts; the flag where a cell's positive margin over a baseline is at or
below zero without one group. **Section 10 (c)'s order** (`map_order`): the real-path composite, best first; ties by
the zero-edge composite, then the cell id.

Pure: no bar, no file written, no draw (the tests draw on the survey block's tests role).
"""
from __future__ import annotations

import math
import re
from dataclasses import dataclass
from typing import Any, Callable, Iterable, Mapping, Sequence

import numpy as np

TASK = "Q-290"
REAL_FIRST, REAL_LAST = "2020-01-02", "2021-12-31"
#: the years whose real path and resolution figures are deferred until the trigger screen's pin (section 10 (b'))
DEFERRED_YEARS = ("2022", "2023")
#: the real-path keys the report scan refuses on a 2022 or 2023 row or group (matched as whole names or prefixes)
REAL_PATH_KEYS = ("as_traded", "reflected", "rebooked", "as_walked", "real_", "win_rate", "realised_rr",
                  "expectancy", "lift")
#: the resolution keys the scan refuses per year for 2022 or 2023
RESOLUTION_KEYS = ("unresolved", "resolved_share")
#: the gate's raw key: its value (the max over the overall and every year's share) never leaves the gate (v')
RAW_GATE_KEY = "unresolved_share"
#: the only resolution figures a call may return (v'): the pooled share, the 2020 and 2021 shares, the per-year bit
SPLIT_KEYS = ("unresolved_pooled", "unresolved_2020", "unresolved_2021", "unresolved_years_ok")
#: (ix): the round's start row and what it must cite
START_TOKEN = "round-start:"
TRIGGER_SCREEN_FILE = "prereg/F-14_trigger_screen.md"
LEDGER_MARK = "the trigger screen's exposure ledger"
_ISO = re.compile(r"(?<!\d)(20\d{2})-\d{2}-\d{2}(?!\d)")
_YEAR_WORD = re.compile(r"(?<!\d)(20\d{2})(?!\d)")
_ROW = re.compile(r"^\|\s*(E-\d+)\s*\|([^|]*)\|(.*)$")
_START = re.compile(r"^\s*round-start:\s*(F-\d+)\s*@\s*([0-9a-f]{64})\s*--\s*runner\s*([0-9a-f]{40})\s*--(.*)$")


class Text3Refused(RuntimeError):
    """A text-3 rule broken: a defect of the run, never a refused cell."""


def _r(msg: str) -> Text3Refused:
    return Text3Refused(f"REFUSED (F-13 text 3, Q-290): {msg}")


# ------------------------------------------------------------------------------------------------ (i) to (iii)


def real_protocol(protocol: Any) -> Any:
    """(i) The real path's own protocol: the design arm's one block cut at `REAL_LAST`, everything else the same."""
    from extended import search_space as SS

    blocks = tuple(tuple(str(x) for x in b) for b in protocol.blocks)
    if len(blocks) != 1:
        raise _r(f"the real path reads one block, got {blocks}")
    b0, b1 = blocks[0]
    if b0 > REAL_LAST:
        raise _r(f"the block {blocks[0]} starts after {REAL_LAST}: no real path on it")
    return SS.Protocol(protocol.measure, ((b0, min(b1, REAL_LAST)),), tuple(protocol.seeds), int(protocol.horizon),
                       protocol.libs, int(protocol.start_stride), int(protocol.start_offset))


def check_real_protocol(protocol: Any) -> None:
    """(i) Refused unless every block of `protocol` ends on or before `REAL_LAST` (the real path's own protocol)."""
    late = [tuple(b) for b in protocol.blocks if str(b[1]) > REAL_LAST]
    if late:
        raise _r(f"the real path reads its own protocol, block {REAL_FIRST} to {REAL_LAST}; got a block ending after "
                 f"it {late[0]} (the design arm's protocol is never the real path's)")


def real_facts(facts: Mapping[tuple[int, int], Any], dates: Sequence[str]) -> dict[tuple[int, int], Any]:
    """(ii) The facts of the trades on days on or before `REAL_LAST` (keyed (block day, index), the day an index of
    `dates`)."""
    return {k: v for k, v in facts.items() if str(dates[int(k[0])]) <= REAL_LAST}


def check_real_facts(facts: Mapping[tuple[int, int], Any], dates: Sequence[str]) -> None:
    """(ii) Refused when a fact lies on a day after `REAL_LAST`."""
    late = sorted(str(dates[int(k[0])]) for k in facts if str(dates[int(k[0])]) > REAL_LAST)
    if late:
        raise _r(f"the real arms' facts hold {len(late)} trade(s) after {REAL_LAST}, first on {late[0]}: the real path "
                 "is built from the table restricted to its own years, never filtered afterwards")


def check_real_horizons(starts: Sequence[Any], dates: Sequence[str]) -> None:
    """(iii) Every real-path start (`survey_reading.Start`) read to at most the block's end: its last session read,
    `dates[index + horizon - 1]`, on or before `REAL_LAST`."""
    for st in starts:
        last = int(st.index) + int(st.horizon) - 1
        if last >= len(dates) or str(dates[last]) > REAL_LAST:
            got = dates[last] if last < len(dates) else "past the world's sessions"
            raise _r(f"the real path's start {st.date} reads to {got}, past {REAL_LAST}: its horizon is counted to the "
                     "real block's end")


def real_starts(starts: Sequence[str]) -> tuple[str, ...]:
    """The real path's starts among a size's starts: those on or before `REAL_LAST` (a prefix, the same stride)."""
    return tuple(str(s) for s in starts if str(s) <= REAL_LAST)


def real_sessions_left(calendar: Sequence[str], starts: Sequence[str]) -> np.ndarray:
    """(iii) Each real-path start's sessions left on the pinned calendar, counted to `REAL_LAST` (the start counted)."""
    cal = [str(d) for d in calendar]
    pos = {d: i for i, d in enumerate(cal)}
    inside = [i for i, d in enumerate(cal) if d <= REAL_LAST]
    if not inside:
        raise _r(f"the pinned calendar holds no session on or before {REAL_LAST}")
    end = inside[-1]
    out = []
    for s in starts:
        s = str(s)
        if s not in pos or s > REAL_LAST:
            raise _r(f"the real path's start {s} is not a calendar session on or before {REAL_LAST}")
        out.append(end - pos[s] + 1)
    return np.asarray(out, dtype=int)


# ------------------------------------------------------------------------------------------------ (iv)


def baseline_real_output(runner: Any, protocol: Any) -> Any:
    """(iv) The four baselines' real path, once, on the real path's own protocol -- any other refuses; read through the
    runner's `baseline_real_arms`, which no runner offers until the baselines' as-traded reading is built."""
    check_real_protocol(protocol)
    fn = getattr(runner, "baseline_real_arms", None)
    if not callable(fn):
        raise _r("the baselines' real path (their as-traded reading on the real protocol) is not built: no runner "
                 "offers `baseline_real_arms` -- a text-3 run refuses here until it is, never skipping it")
    return fn(protocol)


# ------------------------------------------------------------------------------------------------ (v) the scan


def _row_years(row: Mapping[str, Any]) -> set[str]:
    """The years a report row or group is dated by: a `year` or `group` field, and every ISO date in its date fields."""
    out: set[str] = set()
    for k in ("year", "group", "years"):
        v = row.get(k)
        if v is None:
            continue
        for y in _YEAR_WORD.findall(str(v)):
            out.add(y)
    for k, v in row.items():
        if isinstance(v, str) and k in ("date", "start", "day", "first", "last", "block", "starts"):
            out.update(m.group(1) for m in _ISO.finditer(v))
    return out


def _is_real_key(k: str) -> bool:
    k = str(k).lower()
    return any(k == x or k.startswith(x) or f"_{x}" in k or k.endswith(x) for x in REAL_PATH_KEYS)


def _is_resolution_key(k: str) -> bool:
    k = str(k).lower()
    return any(x in k for x in RESOLUTION_KEYS)


def _present(v: Any) -> bool:
    if v is None:
        return False
    if isinstance(v, float) and math.isnan(v):
        return False
    return True


def scan_row(row: Mapping[str, Any], where: str, inherited: frozenset[str] = frozenset()) -> None:
    """(v) One row or group: refused on a raw gate key anywhere, a real-path or resolution key dated 2022 or 2023,
    or a gate reason naming either year. `inherited`: the years of the rows it is nested in (a nested mapping carries
    its parent's dates: an output's arms under its starts)."""
    keys = [str(k) for k in row]
    if RAW_GATE_KEY in keys:
        raise _r(f"{where}: a raw {RAW_GATE_KEY!r} (the gate's key never leaves the gate; the split's {SPLIT_KEYS} "
                 "only)")
    for k in keys:                                      # a key that names a deferred year, e.g. `unresolved_2022`
        if any(y in k for y in DEFERRED_YEARS) and (_is_real_key(k) or _is_resolution_key(k)):
            raise _r(f"{where}: the key {k!r} reports a deferred year's real-path or resolution figure")
    years = _row_years(row) | set(inherited)
    deferred = sorted(years & set(DEFERRED_YEARS))
    if deferred:
        bad = [k for k in keys if (_is_real_key(k) or _is_resolution_key(k)) and _present(row[k])]
        if bad:
            raise _r(f"{where}: a row dated {deferred} carries real-path or resolution keys {bad[:4]} (the 2022-2023 "
                     "part is deferred until the trigger screen's pin)")
    for k in ("reason", "refused", "why"):
        v = row.get(k)
        if isinstance(v, str) and "unresolved" in v and any(y in v for y in DEFERRED_YEARS):
            raise _r(f"{where}: a gate reason names a deferred year: {v[:120]!r}")


def scan_report(rows: Iterable[Mapping[str, Any]], where: str) -> int:
    """(v) Every row of a report (the map, the breakdown, the variants rows, a result frame's records) scanned before
    it is written (`scan_row`); returns the rows scanned. Nested mappings in a row's values are scanned as rows."""
    n = 0
    for i, row in enumerate(rows):
        _scan_nested(row, f"{where} row {i}")
        n += 1
    return n


def _scan_nested(obj: Any, where: str, depth: int = 0, inherited: frozenset[str] = frozenset()) -> None:
    if depth > 6:
        return
    if isinstance(obj, Mapping):
        scan_row(obj, where, inherited)
        here = frozenset(_row_years(obj)) | inherited
        for k, v in obj.items():
            if isinstance(v, (Mapping, list, tuple)):
                _scan_nested(v, f"{where}.{k}", depth + 1, here)
    elif isinstance(obj, (list, tuple)):
        for j, v in enumerate(obj):
            if isinstance(v, (Mapping, list, tuple)):
                _scan_nested(v, f"{where}[{j}]", depth + 1, inherited)


def journal_view(value: Any) -> Any:
    """A journal record's value as plain mappings for the scan: a `RunOutput`'s arms and table report keys, a
    `TableReport`'s keys, mappings and sequences as they are; anything else its type's name."""
    if isinstance(value, Mapping):
        return {str(k): journal_view(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [journal_view(v) for v in value]
    for attr in ("arms", "keys"):
        got = getattr(value, attr, None)
        if isinstance(got, Mapping):
            out = {attr: journal_view(got)}
            starts = getattr(value, "starts", None)
            if starts is not None:
                out["starts"] = ",".join(str(s) for s in starts)
            return out
    return type(value).__name__


def scan_journal(records: Iterable[Any], where: str = "the checkpoint journal") -> int:
    """(v) The checkpoint journal's records (`survey_parallel`'s, each a mapping or a (method, value) pair), scanned
    as reports: a raw `unresolved_share` or a deferred year's real-path key in any refuses."""
    n = 0
    for i, rec in enumerate(records):
        _scan_nested(journal_view(rec), f"{where} record {i}")
        n += 1
    return n


def journal_records(folder: Any) -> list[tuple[str, Any]]:
    """The checkpoint journal's complete records in order, each (method, value) -- this run's own records
    (`survey_parallel.read_records`), decompressed as the journal's replay does."""
    import pickle
    import zlib
    from pathlib import Path

    from extended import survey_parallel as SPL

    data = (Path(folder) / SPL.JOURNAL).read_bytes()
    recs, _ = SPL.read_records(data)
    return [(m, pickle.loads(zlib.decompress(payload))) for _, m, payload in recs]


def split_view(split: Mapping[str, Any]) -> dict[str, Any]:
    """(v') The split's report row: exactly `SPLIT_KEYS`, refused otherwise (a raw share or another year's)."""
    if set(split) != set(SPLIT_KEYS):
        raise _r(f"the resolution split carries exactly {list(SPLIT_KEYS)}, got {sorted(split)}")
    return {k: split[k] for k in SPLIT_KEYS}


def gate_unresolved(split: Mapping[str, Any], line: float) -> str | None:
    """(v') The gate's resolution check on the split: the pooled share against the line and the per-year bit; the
    reason names no year."""
    s = split_view(split)
    if float(s["unresolved_pooled"]) > float(line) or not bool(s["unresolved_years_ok"]):
        return f"unresolved: the pooled share or a search year's share above D-212's line {line}"
    return None


# ------------------------------------------------------------------------------------------------ (viii) the lift


@dataclass(frozen=True)
class TradeLaw:
    """One real-path trade's zero-edge law inputs, at its own fill (ticks): its stop l and target g, the cushion
    before its entry cost c, the entry cost and the exit costs (target, stop, flatten), and its law -- `race` (it
    cannot reach a forced flatten) or `walk` (R-10's stopped walk: sigma in ticks per sqrt of T's unit, T the time to
    the limit, both known at the fill)."""

    l: int
    g: int
    c: float
    entry: float
    x_target: float
    x_stop: float
    x_flat: float
    law: str
    sigma: float | None = None
    T: float | None = None
    walk_max: int = 1024


def zero_edge(t: TradeLaw, *, p_win_rule: str = "net") -> tuple[float, float]:
    """(the zero-edge expected net outcome in ticks, P(win)) of the trade under R-10's law at its own fill, room and
    costs. `p_win_rule` `net` is the declared P(net > 0); `target` (P(target) alone) is the planted control's error."""
    from fractions import Fraction

    from extended import three_way_redraw as RW

    e, xt, xs, xf = float(t.entry), float(t.x_target), float(t.x_stop), float(t.x_flat)
    c_after = float(t.c) - e
    if t.law == "race":
        r = RW.race(t.l, t.g, Fraction(c_after).limit_denominator(10 ** 6), Fraction(xs).limit_denominator(10 ** 6))
        if r is None:
            raise _r("a trade with no race (L <= 0) is no trade taken")
        p, win, loss = (float(x) for x in r)
        exp = -e + p * (win - xt) + (1 - p) * (-loss - xs)
        p_win = p if (win - xt - e) > 0 else 0.0
        return exp, p_win
    if t.law != "walk" or t.sigma is None or t.T is None:
        raise _r(f"a trade's law is 'race' or 'walk' with sigma and T, got {t.law!r}")
    s = RW.walk_step(float(t.sigma), float(t.T), int(t.walk_max))
    n = RW.walk_steps(float(t.sigma), float(t.T), s)
    b = RW.walk_barriers(int(t.l), int(t.g), c_after, xs, xf, s)
    if b is None:
        raise _r("a trade whose take fails at the fill is no trade taken")
    G, L = (float(x) for x in b)
    law = RW.walk_law(G, L, float(s), n)
    exp, p_win = 0.0, 0.0
    for (kind, v), pr in law.items():
        cost = {"target": xt, "stop": xs, "time": xf}[kind]
        ch = max(-e + float(v) - cost, -float(t.c))
        exp += float(pr) * ch
        if p_win_rule == "target":
            p_win += float(pr) if kind == "target" and ch > 0 else 0.0
        elif ch > 0:
            p_win += float(pr)
    return exp, p_win


def trade_lift(t: TradeLaw, real_net: float, *, p_win_rule: str = "net") -> dict[str, float]:
    """One trade's lift, paired on its own fill: `lift_r` (real net less the zero-edge expectation, in R = ticks over
    the stop l) and `lift_win` (a real win, net above zero, less P(win))."""
    exp, p_win = zero_edge(t, p_win_rule=p_win_rule)
    return {"real_r": float(real_net) / t.l, "lift_r": (float(real_net) - exp) / t.l,
            "lift_win": float(float(real_net) > 0) - p_win, "p_win": p_win}


def summary(rows: Sequence[Mapping[str, float]], *, target: Sequence[bool] | None = None) -> dict[str, float]:
    """The per-trade summaries of section 10 (b) over `trade_lift` rows: the real win rate, the realised
    reward-to-risk (the mean net winning trade over the mean net losing trade, in R), the expectancy in R, the mean
    lifts with their standard errors, and the target-exit share beside."""
    r = np.array([x["real_r"] for x in rows], dtype=float)
    if not r.size:
        return {"trades": 0}
    lr = np.array([x["lift_r"] for x in rows], dtype=float)
    lw = np.array([x["lift_win"] for x in rows], dtype=float)
    wins, losses = r[r > 0], r[r <= 0]
    out = {"trades": int(r.size), "win_rate": float(np.mean(r > 0)), "expectancy_r": float(r.mean()),
           "realised_rr": float(wins.mean() / -losses.mean()) if wins.size and losses.size and losses.mean() < 0
           else float("nan"),
           "lift_r": float(lr.mean()), "lift_r_se": float(lr.std(ddof=1) / math.sqrt(lr.size)) if lr.size > 1
           else float("nan"),
           "lift_win": float(lw.mean()), "lift_win_se": float(lw.std(ddof=1) / math.sqrt(lw.size)) if lw.size > 1
           else float("nan")}
    if target is not None:
        out["target_share"] = float(np.mean(np.asarray(target, dtype=bool)))
    return out


# ------------------------------------------------------------------------------------------------ (ix) the gate


def _rows(decisions: str) -> dict[str, str]:
    out = {}
    for ln in decisions.replace("\r\n", "\n").split("\n"):
        m = _ROW.match(ln)
        if m:
            out.setdefault(m.group(1), m.group(3))
    return out


def _qualifies(text: str) -> bool:
    flat = " ".join(text.split())
    return LEDGER_MARK in flat or (f"`{TRIGGER_SCREEN_FILE}`" in flat and "pinned" in flat)


def check_ledger_gate(decisions: str, prereg_id: str, sha: str) -> str:
    """(ix) The row id the round's start row cites that records the trigger screen's ledger entries or its pin;
    refused when the start row is absent, twice, or cites no such row."""
    rows = _rows(decisions)
    starts = []
    for rid, rest in rows.items():
        m = _START.match(rest.split("|")[0])
        if m and m.group(1) == prereg_id and m.group(2) == sha:
            starts.append((rid, m.group(4) + "|" + "|".join(rest.split("|")[1:])))
    if len(starts) != 1:
        raise _r(f"the round's start row `{START_TOKEN} {prereg_id} @ {sha[:12]}...` is {len(starts)} times in "
                 "DECISIONS.md: exactly one starts the round")
    rid, text = starts[0]
    cited = [c for c in dict.fromkeys(re.findall(r"E-\d+", text)) if c != rid]
    for c in cited:
        if c in rows and _qualifies(rows[c]):
            return c
    raise _r(f"the round's start row {rid} cites no row recording the trigger screen's exposure-ledger entries "
             f"({LEDGER_MARK!r}) or its pin (`{TRIGGER_SCREEN_FILE}` pinned): the run does not start (section 2; the "
             f"re-read's n-3); cited {cited}")


# ------------------------------------------------------------------------------------------------ section 11, 10 (c)


def tercile_cuts(v: Sequence[float]) -> tuple[float, float]:
    """The first and second tercile points of v over the search-year starts: the inverted empirical CDF at one third and
    two thirds (`s1_range.quantile`)."""
    from extended import s1_range as S1

    x = [float(a) for a in v if a is not None and math.isfinite(float(a))]
    if len(x) < 3:
        raise _r("the terciles read at least three starts")
    return S1.quantile(x, 1.0 / 3.0), S1.quantile(x, 2.0 / 3.0)


def tercile_of(v: float, cuts: tuple[float, float]) -> str:
    lo, hi = cuts
    return "low" if v <= lo else ("middle" if v <= hi else "high")


def groups_of(starts: Sequence[str], v: Sequence[float], cuts: tuple[float, float], *, real: bool = False
              ) -> dict[str, np.ndarray]:
    """{group: start mask}: each start's year (its first session's) and tercile; on the real path the year cells
    2020 and 2021 only and the terciles on those years' starts."""
    s = [str(x) for x in starts]
    if len(s) != len(v):
        raise _r("one v(t) a start")
    years = np.array([x[:4] for x in s])
    keep = np.array([x <= REAL_LAST for x in s]) if real else np.ones(len(s), dtype=bool)
    out = {}
    for y in sorted(set(years[keep])):
        out[str(y)] = (years == y) & keep
    terc = np.array([tercile_of(float(a), cuts) for a in v])
    for t in ("low", "middle", "high"):
        out[t] = (terc == t) & keep
    return out


def breakdown_flags(comp: Callable[[np.ndarray], float], base: Mapping[str, Callable[[np.ndarray], float]],
                    groups: Mapping[str, np.ndarray]) -> list[dict[str, Any]]:
    """Section 11's flag: for each baseline b with a positive margin (the cell's composite less b's on all starts),
    every group g whose margin without g (the same difference on the starts outside g) is at or below zero."""
    out = []
    n = len(next(iter(groups.values()))) if groups else 0
    every = np.ones(n, dtype=bool)
    for b, fb in base.items():
        m = comp(every) - fb(every)
        if not m > 0:
            continue
        for g, mask in groups.items():
            rest = ~np.asarray(mask, dtype=bool)
            if not rest.any():
                continue
            if comp(rest) - fb(rest) <= 0:
                out.append({"baseline": b, "group": g, "margin": float(m), "margin_without": float(comp(rest) - fb(rest)),
                            "flag": f"its margin over {b} comes from {g} alone"})
    return out


def map_order(rows: Sequence[Mapping[str, Any]]) -> list[Mapping[str, Any]]:
    """Section 10 (c): the cells by the real-path composite, best first; ties by the zero-edge composite, then id.
    A row lacks neither (refused)."""
    for r in rows:
        for k in ("real_composite", "composite", "id"):
            if k not in r:
                raise _r(f"a map row carries {k!r}")
    return sorted(rows, key=lambda r: (-float(r["real_composite"]), -float(r["composite"]), str(r["id"])))


__all__ = ["TASK", "REAL_FIRST", "REAL_LAST", "DEFERRED_YEARS", "REAL_PATH_KEYS", "RESOLUTION_KEYS", "RAW_GATE_KEY",
           "SPLIT_KEYS", "START_TOKEN", "TRIGGER_SCREEN_FILE", "LEDGER_MARK", "Text3Refused", "real_protocol",
           "check_real_protocol", "real_facts", "check_real_facts", "check_real_horizons", "real_starts",
           "real_sessions_left", "baseline_real_output", "scan_row", "scan_report", "journal_view", "scan_journal", "journal_records",
           "split_view", "gate_unresolved", "TradeLaw", "zero_edge", "trade_lift", "summary", "check_ledger_gate",
           "tercile_cuts", "tercile_of", "groups_of", "breakdown_flags", "map_order"]
