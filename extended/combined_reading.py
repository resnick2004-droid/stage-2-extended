"""Q-297b items 10 and 4 (m-6): the combined survey's real-path block and the election's beside readings -- read from
a run's own ledger and race log, never deciding, never typed.

**Item 10** (E-410 (1); the draft's head item 10): **the real path reads the search years 2020-2023 whole**
(`REAL_BLOCK`, 2020-01-02 to 2023-12-29): `check_real_block` refuses any other block -- one ending later (the sealed
years from 2024-01-02, the confirmation window from 2026-07-17) and one cut short (F-13 section 10 (b')'s 2020-2021
restriction does not hold here); `real_starts` the real path's starts on a world's sessions through
`survey_reading.starts_of` on that block only. F-13 text 3's refusal of a real-path key dated 2022 or 2023 (its head's
item 14 (v)) was never built in code (no module refuses one), so nothing is removed: this module states the family's
block and refuses every other.

**Item 4, m-6's beside readings** (E-405 (4); the draft's section 11, "The election's readings"): `election_beside`
from a run of an elected design -- the account-days stopped at the limit (the day's booked loss reached it), the share
of booked trades whose loss barrier was the day's room (`dll_day_binds`, the elected draw's stamp), the day-bound fill
failures that booked nothing (the race log's `day_end`, E-247), the Back2Funded reactivations (a funded instance from a
Combine already funded; none where A12 is zero) -- and `ELECTION_NOTES`, the assumptions the ledger does not state
(the cap's carry through a reactivation, the reset carry, the unmodelled discounts), printed beside every A14 reading.
"""
from __future__ import annotations

from typing import Any, Mapping, Sequence

TASK = "Q-297b"
#: E-410 (1): the real path's one block, the search years whole
REAL_BLOCK = ("2020-01-02", "2023-12-29")
EPS = 1e-9

#: m-6's assumptions, beside every A14 reading (the Q-282 build review's m-6; the draft's section 11)
ELECTION_NOTES = (
    "the doubled payout cap and the limit are carried through a Back2Funded reactivation by the brief's direction; "
    "back2funded_dll_discount (12060405) says the limit stays with the account for its lifetime, nothing verified says "
    "the doubled cap does (no reactivation here: A12 is zero); a rules-verifier read before a held-out verdict leans "
    "on it",
    "the limit is kept through a Combine reset: unreachable on this path (reset_failed_combines stays False)",
    "unmodelled discounts, each against the election: $10 a month off the 50K no-activation-fee Combine, $50 off a "
    "reactivation with the limit, the activation discount (unstated on record)",
    "a day-bound fill failure books nothing and ends the day (E-247), where the floor's books the room; under A3 "
    "'one' it cannot occur (the day's one trade sees min(cushion, the limit))",
)


class ReadingRefused(ValueError):
    """A block or a record this module refuses."""


def check_real_block(blocks: Sequence[Sequence[str]]) -> tuple[str, str]:
    """Item 10: the real path's blocks are exactly one, `REAL_BLOCK`; any other refused."""
    bl = tuple(tuple(str(x) for x in b) for b in blocks)
    if bl != (REAL_BLOCK,):
        raise ReadingRefused(f"REFUSED (Q-297b item 10, E-410 (1)): the real path reads the one block {REAL_BLOCK}, "
                             f"got {bl}")
    return REAL_BLOCK


class _RealProtocol:
    def __init__(self, stride: int, offset: int) -> None:
        self.blocks, self.horizon, self.starts = (REAL_BLOCK,), 0, (int(stride), int(offset))


def real_starts(dates: Sequence[str], stride: int, offset: int = 0) -> list[Any]:
    """The real path's starts on the world's sessions (`survey_reading.starts_of` on `REAL_BLOCK`), every one inside
    the block; a world session past it is never a start and never in a start's horizon (refused otherwise)."""
    from extended import survey_reading as RD

    p = _RealProtocol(stride, offset)
    check_real_block(p.blocks)
    out = RD.starts_of(dates, p)
    for st in out:
        last = st.index + st.horizon - 1
        if not (REAL_BLOCK[0] <= str(st.date) <= REAL_BLOCK[1]) or str(dates[last]) > REAL_BLOCK[1]:
            raise ReadingRefused(f"REFUSED (Q-297b item 10): the start {st} reaches past {REAL_BLOCK[1]}")
    return out


def _rows(run: Any) -> list[dict]:
    return [dict(r, lane=lane) for lane, p in enumerate(run.records.paths) for r in (getattr(p, "trades", None) or [])]


def election_beside(run: Any, dll: float) -> dict[str, Any]:
    """m-6's readings of one elected run (the module docstring): counts and shares, beside only."""
    if not (isinstance(dll, (int, float)) and float(dll) > 0):
        raise ReadingRefused(f"REFUSED: the limit is a positive dollar figure, got {dll!r}")
    rows = _rows(run)
    day_pnl: dict = {}
    hit: set = set()
    binds = 0
    for r in rows:
        k = (r["lane"], r["kind"], int(r["index"]), int(r["day"]))
        day_pnl[k] = day_pnl.get(k, 0.0) + float(r["pnl"])
        if day_pnl[k] <= -float(dll) + EPS:
            hit.add(k)
        if "dll_day_binds" not in r:
            raise ReadingRefused("REFUSED: a booked trade of an elected run carries no dll_day_binds stamp")
        binds += int(bool(r["dll_day_binds"]))
    day_end = sum(1 for lg in run.records.logs for e in lg if e.get("law") == "day_end")
    react = 0
    for p in run.records.paths:
        roots = [(int(f.combine_index), int(f.combine_purchase_day)) for f in p.funded if int(f.combine_index) >= 0]
        react += len(roots) - len(set(roots))
    return {"booked": len(rows), "limit_days": len(hit), "day_room_barrier_trades": binds,
            "day_room_barrier_share": (binds / len(rows)) if rows else float("nan"),
            "day_bound_fill_failures": day_end, "reactivations": react, "notes": list(ELECTION_NOTES)}


def election_beside_problems(out: Mapping[str, Any], a12: int) -> list[str]:
    """The readings' own checks: shares in [0, 1]; no reactivation where A12 is zero; every note printed."""
    bad = []
    s = out["day_room_barrier_share"]
    if out["booked"] and not (0.0 <= s <= 1.0):
        bad.append(f"the share {s}")
    if int(a12) == 0 and out["reactivations"]:
        bad.append(f"{out['reactivations']} reactivations with A12 zero")
    if tuple(out["notes"]) != ELECTION_NOTES:
        bad.append("a note dropped")
    return bad



# ------------------------------------------------------------------------------------------------ item 13: the beside items

#: the lead's ruling (E-414): F-15's formula at m = 54, the family's counted cells (48 grid cells + 6 probe cells)
N_REQ_M = 54
PHASES = ("evaluation", "funded_open", "funded_after")
#: F-15's run 2 lacked these beside items (E-409 (3)); the supply block's keys, in print order
SUPPLY_KEYS = ("sessions", "offers", "admitted", "offers_a_session", "stand_aside_days", "refused", "skipped_busy")
#: skipped while busy is the race router's D-429 count (`shared_days.SharedDayDraws.router.skipped_busy`), which the
#: firm path's records do not carry (`three_way_baseline.BaselineRecords`): reported as not surfaced, never as zero
SKIPPED_BUSY_UNSURFACED = "not surfaced: the router's D-429 count is not on the firm path's records"


def n_req(m: int, w: float) -> float:
    """F-15's required trade count, n_req(m, w) = w (z_{1-0.025/m} + z_{0.80})^2 / (0.02 (1 + w))^2 -- the formula
    of `ts_runner.n_req`, written here so the family's closure does not take F-15's runner; a test holds the two
    equal."""
    from statistics import NormalDist

    if isinstance(m, bool) or int(m) != m or int(m) < 1 or not (isinstance(w, (int, float)) and float(w) > 0):
        raise ReadingRefused(f"REFUSED (Q-297b item 13): n_req reads m a positive whole and w above zero, got {m!r}, "
                             f"{w!r}")
    z = NormalDist().inv_cdf
    return float(w) * (z(1 - 0.025 / int(m)) + z(0.80)) ** 2 / ((1 + float(w)) ** 2 * 0.02 ** 2)


def n_req_by_phase(cell: Any, archetypes: Mapping[str, Sequence[float]] | None = None, m: int = N_REQ_M
                   ) -> dict[str, float]:
    """Item 13 (E-414): the cell's required trade count at each phase's w of its archetype, m = 54; descriptive."""
    from extended import combined_space as CSP

    CSP.check_cell(cell)
    if int(m) != N_REQ_M:
        raise ReadingRefused(f"REFUSED (Q-297b item 13, E-414): m is the family's counted cells, {N_REQ_M}, got {m!r}")
    arch = CSP.archetypes() if archetypes is None else archetypes
    ws = tuple(float(x) for x in arch[cell.archetype])
    if len(ws) != len(PHASES):
        raise ReadingRefused(f"REFUSED: an archetype carries a w for each of {PHASES}, got {ws}")
    return {ph: n_req(m, w) for ph, w in zip(PHASES, ws)}


def supply_beside(counts: Mapping[str, Mapping[str, Any]], sessions: int,
                  skipped_busy: int | None = None) -> dict[str, Any]:
    """Item 13: the supply beside a cell (`survey_route.build`'s per-component counts): per component and in total,
    its sessions, offers, admitted offers, admitted offers a session, the stand-aside days by reason (every reason of
    `survey_route.STAND_ASIDE`, zero included), the refusals by reason; skipped while busy from the race when given,
    else `SKIPPED_BUSY_UNSURFACED`."""
    from extended import survey_route as SR

    n = int(sessions)
    if n < 1:
        raise ReadingRefused(f"REFUSED (Q-297b item 13): a supply reads at least one session, got {sessions!r}")
    out: dict[str, Any] = {}
    tot = {"offers": 0, "admitted": 0, "stand_aside_days": {r: 0 for r in SR.STAND_ASIDE}, "refused": {}}
    for name in sorted(counts):
        c = counts[name]
        aside = dict(c.get("stand_aside") or {})
        extra = sorted(set(aside) - set(SR.STAND_ASIDE))
        if extra:
            raise ReadingRefused(f"REFUSED (Q-297b item 13): component {name} stands aside for undeclared reasons "
                                 f"{extra}")
        row = {"sessions": n, "offers": int(c["offers"]), "admitted": int(c["admitted"]),
               "offers_a_session": int(c["admitted"]) / n,
               "stand_aside_days": {r: int(aside.get(r, 0)) for r in SR.STAND_ASIDE},
               "refused": {k: int(v) for k, v in sorted((c.get("refused") or {}).items())}}
        out[name] = row
        tot["offers"] += row["offers"]
        tot["admitted"] += row["admitted"]
        for r in SR.STAND_ASIDE:
            tot["stand_aside_days"][r] += row["stand_aside_days"][r]
        for k, v in row["refused"].items():
            tot["refused"][k] = tot["refused"].get(k, 0) + v
    tot.update(sessions=n, offers_a_session=tot["admitted"] / n,
               skipped_busy=SKIPPED_BUSY_UNSURFACED if skipped_busy is None else int(skipped_busy))
    out["total"] = {k: tot[k] for k in SUPPLY_KEYS}
    return out


def recompute_equality(pre_gate: Mapping[str, Mapping[str, Any]], survey: Mapping[str, Mapping[str, Any]]
                       ) -> dict[str, Any]:
    """Item 13 (E-409 (3)), section 6's recompute: the survey's own deciding-size baseline reading equals the pre-gate
    baseline reading (keyed identically, section 9) -- every baseline, every key, byte for byte. Returns the equality
    to write to the manifest and the log; `check_recompute` refuses a difference."""
    import numpy as np

    names = sorted(set(pre_gate) | set(survey))
    each: dict[str, bool] = {}
    first = None
    for b in names:
        a, s = pre_gate.get(b), survey.get(b)
        ok = a is not None and s is not None and set(a) == set(s)
        if ok:
            for k in sorted(a):
                x, y = np.asarray(a[k]), np.asarray(s[k])
                if x.shape != y.shape or x.dtype != y.dtype or x.tobytes() != y.tobytes():
                    ok = False
                    first = first or f"{b}.{k}"
                    break
        elif first is None:
            first = f"{b} (missing or other keys)"
        each[b] = ok
    return {"equal": bool(names) and all(each.values()), "baselines": each, "first_difference": first}


def check_recompute(eq: Mapping[str, Any]) -> None:
    if not eq.get("equal"):
        raise ReadingRefused(f"REFUSED (Q-297b item 13, section 6): the survey's deciding-size baseline reading differs "
                             f"from the pre-gate reading at {eq.get('first_difference')}")


def ledger_lines(path: Any) -> int:
    """The read ledger's records (non-blank lines) now."""
    from pathlib import Path

    p = Path(path)
    if not p.is_file():
        return 0
    return sum(1 for ln in p.read_text(encoding="utf-8").splitlines() if ln.strip())


def manifest_beside(*, supply: Mapping[str, Any], n_req: Mapping[str, Any], recompute: Mapping[str, Any],
                    ledger_path: Any, ledger_at_commit: int) -> dict[str, Any]:
    """Item 13: the manifest's beside block -- the supply and n_req per cell, the recompute's equality, and the
    read-ledger lines this run appended **counted last, after the run's final read** (F-15's run 1 and run 2 counted
    before it, one short: E-409 (3)). Call it after every read of the run."""
    got = ledger_lines(ledger_path) - int(ledger_at_commit)
    if got < 0:
        raise ReadingRefused("REFUSED (Q-297b item 13): the read ledger lost lines during the run")
    return {"supply": dict(supply), "n_req": {"m": N_REQ_M, "cells": dict(n_req)},
            "recompute": dict(recompute), "read_ledger_lines": got}


def ledger_count_problem(manifest: Mapping[str, Any], ledger_path: Any, ledger_at_commit: int) -> str | None:
    """The manifest's read-ledger count against the ledger as it stands: None when equal."""
    want = ledger_lines(ledger_path) - int(ledger_at_commit)
    got = manifest.get("read_ledger_lines")
    return None if got == want else f"the manifest counts {got} read-ledger lines, the ledger holds {want} new"


def log_line(beside: Mapping[str, Any]) -> str:
    """The log's line for the beside block: the recompute's equality and the ledger count, stated."""
    r = beside["recompute"]
    return (f"recompute (section 6, the pre-gate reading == the survey's deciding-size baselines): "
            f"{'EQUAL' if r.get('equal') else 'DIFFERS at ' + str(r.get('first_difference'))}; "
            f"read-ledger lines appended: {beside['read_ledger_lines']}")


# ------------------------------------------------------------------------------------------------ item 18: the prints

#: Topstep's best-day rule (Stage 2's ledger key, verified, article 8284208); its value read from the engine's rules
BEST_DAY_KEY = "combine_consistency_max_day_frac"
RISK_SHARES = ("asked", "micro_cap", "floor_cut", "room_cut", "other")


def _booked(rows: Sequence[Mapping[str, Any]]) -> list[Mapping[str, Any]]:
    return [r for r in rows if r.get("contracts")]


def risk_shares(rows: Sequence[Mapping[str, Any]]) -> dict[str, Any]:
    """Item 18: the booked trades' realised-risk shares -- at the asked risk (realised within `REALISED_TOL` of the
    intended risk), at the micro cap (the capped intention below the asked and the realised at it), **at the floor
    cut** (Q-298's checkpoint: the whole-contract intention, `survey_reading.whole_intention`, below the capped one by
    more than the tolerance and the realised at it), at the room cut (realised below both by more than the
    tolerance), other -- from each trade's `intended_risk`, `intended_capped_risk`, `realised_risk` and
    `risk_per_contract` (where a row lacks it, its realised risk over its contracts); a booked trade without them
    refuses. Beside: `share_intention_floor_cut`, the booked trades whose intention the floor cut by more than the
    tolerance, whatever they realised. E-434: a trade Q-304 #8 scaled down to meet the need at the least target
    (`survey_reading.need_scaled`; a flag on a trade not scaled refuses) is a declared need cut, not off-intention: set
    apart from the classes and the booked count, counted beside (`need_scaled`, `share_need_scaled` of every booked
    trade)."""
    from extended import survey_parts as SP
    from extended import survey_reading as RD

    tol = SP.REALISED_TOL + 1e-12
    n = {k: 0 for k in RISK_SHARES}
    cut = apart = 0
    rows = _booked(rows)
    for r in rows:
        try:
            ask, cap, real = (float(r[k]) for k in ("intended_risk", "intended_capped_risk", "realised_risk"))
        except (KeyError, TypeError, ValueError) as e:
            raise ReadingRefused(f"REFUSED (Q-297b item 18): a booked trade lacks its risks: {e}") from e
        if not (ask > 0 and cap > 0 and real >= 0):
            raise ReadingRefused(f"REFUSED (Q-297b item 18): a booked trade's risks {ask}, {cap}, {real}")
        try:
            scaled = RD.need_scaled(r)
        except RD.ReadingRefused as e:
            raise ReadingRefused(str(e)) from e
        if scaled:                                         # E-434: a declared need cut, apart from the gate
            apart += 1
            continue
        rpc = r.get("risk_per_contract")
        try:
            whole = RD.whole_intention(cap, real / float(r["contracts"]) if rpc is None else rpc)
        except RD.ReadingRefused as e:
            raise ReadingRefused(f"REFUSED (Q-298): {e}") from e
        floored = whole < cap * (1.0 - tol)
        cut += int(floored)
        if abs(real / ask - 1.0) <= tol:
            n["asked"] += 1
        elif cap < ask * (1.0 - tol) and abs(real / cap - 1.0) <= tol:
            n["micro_cap"] += 1
        elif floored and abs(real / whole - 1.0) <= tol:
            n["floor_cut"] += 1
        elif real < min(ask, cap) * (1.0 - tol):
            n["room_cut"] += 1
        else:
            n["other"] += 1
    every = len(rows)
    tot = every - apart
    return {"booked": tot, **{f"share_{k}": (n[k] / tot if tot else float("nan")) for k in RISK_SHARES},
            "share_intention_floor_cut": (cut / tot if tot else float("nan")),
            "need_scaled": apart, "share_need_scaled": (apart / every if every else float("nan"))}


def best_day_counts(rows: Sequence[Mapping[str, Any]], *, profit_target: float, frac: float) -> dict[str, Any]:
    """Item 18: the evaluation's winning days and the best-day line (frac x the profit target): the winning evaluation
    days, those above the line, and the target raises -- a day whose gain sets a new best day above the line, so the
    effective target max(target, best / frac) rises (the engine's `trade_day`); per account (lane, index) in day order."""
    if not (profit_target > 0 and 0 < frac < 1):
        raise ReadingRefused(f"REFUSED (Q-297b item 18): the target {profit_target!r} and the fraction {frac!r}")
    line = float(frac) * float(profit_target)
    day: dict[tuple, float] = {}
    for r in rows:
        if r.get("kind") != "combine":
            continue
        k = (r.get("lane", 0), int(r["index"]), int(r["day"]))
        day[k] = day.get(k, 0.0) + float(r["pnl"])
    wins = above = raises = 0
    best: dict[tuple, float] = {}
    for (lane, idx, d) in sorted(day):
        x = day[(lane, idx, d)]
        if x > 0:
            wins += 1
            above += int(x > line + EPS)
        b = best.get((lane, idx), 0.0)
        if x > max(b, line) + EPS:
            raises += 1
        best[(lane, idx)] = max(b, x)
    return {"line": line, "winning_days": wins, "above_line": above, "target_raises": raises}


def barrier_pair(rows: Sequence[Mapping[str, Any]]) -> dict[str, Any]:
    """Item 18, under the election: the booked trades' effective barrier pair -- the loss barrier (the realised risk,
    at most the day's room) and the reward g (the trade's w x the realised risk) -- their means, and the share whose
    barrier the day's room set (`dll_day_binds`); a booked trade without the stamp refuses."""
    rows = _booked(rows)
    lo, g, binds = [], [], 0
    for r in rows:
        if "dll_day_binds" not in r:
            raise ReadingRefused("REFUSED (Q-297b item 18): an elected run's booked trade carries no dll_day_binds")
        real = float(r["realised_risk"])
        lo.append(real)
        g.append(float(r.get("rr_used", r.get("rr"))) * real)
        binds += int(bool(r["dll_day_binds"]))
    n = len(rows)
    mean = (lambda xs: sum(xs) / len(xs)) if n else (lambda xs: float("nan"))
    return {"booked": n, "loss_barrier_mean": mean(lo), "reward_g_mean": mean(g),
            "share_room_set": (binds / n) if n else float("nan")}


def best_day_print(run: Any, *, rules: Any, elected: bool) -> dict[str, Any]:
    """Item 18's print for one screen cell's run (every lane's ledger): the risk shares, the best-day counts at the
    engine's own rules (`profit_target`, `consistency_max_day_frac`), and under the election the barrier pair."""
    rows = _rows(run)
    out = {"risk": risk_shares(rows),
           "best_day": best_day_counts(rows, profit_target=float(rules.profit_target),
                                       frac=float(rules.consistency_max_day_frac))}
    if elected:
        out["barrier"] = barrier_pair(rows)
    return out


__all__ = ["TASK", "REAL_BLOCK", "ELECTION_NOTES", "ReadingRefused", "check_real_block", "real_starts",
           "election_beside", "election_beside_problems", "N_REQ_M", "PHASES", "SUPPLY_KEYS", "SKIPPED_BUSY_UNSURFACED",
           "n_req", "n_req_by_phase", "supply_beside", "recompute_equality", "check_recompute", "ledger_lines",
           "manifest_beside", "ledger_count_problem", "log_line", "BEST_DAY_KEY", "RISK_SHARES", "risk_shares",
           "best_day_counts", "barrier_pair", "best_day_print"]
