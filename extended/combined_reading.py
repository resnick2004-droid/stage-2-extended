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


__all__ = ["TASK", "REAL_BLOCK", "ELECTION_NOTES", "ReadingRefused", "check_real_block", "real_starts",
           "election_beside", "election_beside_problems"]
