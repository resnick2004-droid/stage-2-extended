"""Q-294, Q-296, Q-294b: the trigger screen's narrow door to the bars -- the interface the reader's purposes `ts_choose`
and `ts_rank` (F-15 section 16; `extended/ts_read.py` beside the frozen reader, Q-294b) satisfy, the production door through them, and the rules
every source of the screen applies to a session's date.

    from extended import ts_reader as TR
    TR.check_session("2022-03-01", grant)      # refuses a ranking-year session without a ts_rank grant (section 16)
    door = TR.production()                     # TR.ReaderDoor(): the reader's ts_choose and ts_rank, in a clean run
    g = door.choose(declaration=..., run=..., role="run1", what=...)   # a ts_choose grant, ledgered
    bars = door.bars(g, "2020-01-02", "2021-12-31")

**Why a narrow interface.** The runner is built against `Door` (below); `LedgerDoor` holds every rule of section 16
the reader applies -- the confinement, the once rule by declaration and by category, the ledger line written before a
ranking-year bar, the one ledgered `ts_choose` recompute finished before the `ts_rank` read -- over an abstract bar
source and ledger, so a test's fake (an in-memory frame and list) and the production door share them. **The
production door** (`ReaderDoor`, Q-294b) is `LedgerDoor` over the reader: each grant first passes
`ts_read.ts_authorise` (a clean run of a committed tree, the clean run's own run id, F-15 as pinned; a `ts_rank` grant
only with the freeze row), its lines are the reader's ledger's (`ts_read.TSLedger`, `results/read_ledger.jsonl`), and
its bars are `reader.read_bars` under the grant's purpose, each span checked first (`ts_read.ts_span`).
`ProductionStub` (the build's door before Q-294b, every call refused) is kept for the tests that name it.

**A grant** (`Grant`) is minted only by a door (`_mint`; a hand-built or `dataclasses.replace`d grant refuses, as
`trigger_sides.TriggerSide` does), carries the purpose, the declaration, the categories (a `ts_rank` grant's), the
run and the ledger line it was written under, and is checked by `check_session`:

* a session from 2024-01-02 on (the held-out years, then the confirmation window) refuses whatever the grant;
* a session from 2022-01-03 on refuses unless the grant is a live `ts_rank` grant (an exploratory call, a test on real
  bars, a call with no purpose: refused);
* a `ts_choose` grant refuses any session after 2021-12-31 (run 1's confinement, and run 2's recompute's).

Nothing here reads a file of bars but through `reader.read_bars`; `LedgerDoor` reads what its `source` returns and
writes what its `ledger` appends.
"""
from __future__ import annotations

import itertools
from dataclasses import dataclass, field
from typing import Any, Callable, Protocol, Sequence

import pandas as pd

from extended import ts_screen as TSS

TASK = "Q-294b"
_MINT = object()
_SERIAL = itertools.count(1)
LEDGER_KIND = "ts_screen"
DONE, START = "done", "start"


class TSReadRefused(RuntimeError):
    """A read the screen's rules refuse (F-15 sections 4 and 16)."""


class RankingYearsRefused(TSReadRefused):
    """A session from 2022-01-03 on without a live `ts_rank` grant, or from 2024-01-02 on under anything."""


@dataclass(frozen=True)
class Grant:
    purpose: str
    declaration: str
    categories: tuple[str, ...]
    run: str
    role: str
    line: int
    _mint: Any = field(default=None, repr=False, compare=False)

    def _fields(self) -> tuple:
        return self.purpose, self.declaration, self.categories, self.run, self.role, int(self.line)

    def __post_init__(self) -> None:
        if not (isinstance(self._mint, tuple) and len(self._mint) == 2 and self._mint[0] is _MINT
                and self._mint[1] == self._fields()):
            raise TSReadRefused("a grant is made only by a door (ts_reader), never by hand")
        if self.purpose not in TSS.PURPOSES:
            raise TSReadRefused(f"unknown purpose {self.purpose!r}")

    def __reduce__(self) -> Any:
        raise TSReadRefused("a grant never leaves the process its door minted it in (pickled, copied or sent to a "
                            "worker): a worker reads the bars its runner hands it, under no grant (ts_pool)")


def _mint(purpose: str, declaration: str, categories: Sequence[str], run: str, role: str, line: int) -> Grant:
    cats = tuple(categories)
    return Grant(purpose, declaration, cats, run, role, int(line),
                 _mint=(_MINT, (purpose, declaration, cats, run, role, int(line))))


def is_grant(g: Any) -> bool:
    return isinstance(g, Grant) and isinstance(g._mint, tuple) and g._mint[0] is _MINT and g._mint[1] == g._fields()


def is_rank_grant(g: Any) -> bool:
    return is_grant(g) and g.purpose == TSS.TS_RANK


def check_session(day: str, grant: Any = None, *, what: str = "a screen source") -> None:
    """Section 16's date rules for one session (the module docstring)."""
    d = str(day)
    if d >= TSS.HELDOUT_START:
        raise RankingYearsRefused(f"REFUSED: {what} on {d}: {TSS.DECLARATION_ID} reads nothing from "
                                  f"{TSS.HELDOUT_START} on")
    if d >= TSS.RANK_START and not is_rank_grant(grant):
        raise RankingYearsRefused(f"REFUSED: {what} on {d}: a ranking-year session is read only under a ts_rank "
                                  "grant (F-15 section 16), not under an exploratory purpose or none")
    if is_grant(grant) and grant.purpose == TSS.TS_CHOOSE and d > TSS.CHOICE_END:
        raise RankingYearsRefused(f"REFUSED: {what} on {d}: ts_choose is confined to {TSS.CHOICE_START} to "
                                  f"{TSS.CHOICE_END}")


class Door(Protocol):
    """What the runner needs of the reader (Q-294b: `ReaderDoor`, over `extended/ts_read.py` and the reader)."""

    def choose(self, *, declaration: str, run: str, role: str, what: str) -> Grant: ...
    def finish(self, grant: Grant) -> None: ...
    def rank(self, *, declaration: str, categories: Sequence[str], run: str, freeze_rel: str, freeze_sha256: str,
             what: str) -> Grant: ...
    def bars(self, grant: Grant, start: str, end: str) -> pd.DataFrame: ...
    def ledger(self) -> list[dict[str, Any]]: ...


class ProductionStub:
    """The build's door before Q-294b: every call refuses (kept for the tests that name it; production is
    `ReaderDoor`)."""

    WHY = ("REFUSED: the build's stub door (before Q-294b gave the reader its purposes ts_choose and ts_rank); the "
           "production door is ReaderDoor")

    def choose(self, **kw: Any) -> Grant:
        raise TSReadRefused(self.WHY)

    def finish(self, grant: Grant) -> None:
        raise TSReadRefused(self.WHY)

    def rank(self, **kw: Any) -> Grant:
        raise TSReadRefused(self.WHY)

    def bars(self, grant: Grant, start: str, end: str) -> pd.DataFrame:
        raise TSReadRefused(self.WHY)

    def ledger(self) -> list[dict[str, Any]]:
        raise TSReadRefused(self.WHY)


def production(repo: Any = None) -> Door:
    """The production door: `ReaderDoor` on this tree (or `repo`)."""
    return ReaderDoor(repo)


class LedgerDoor:
    """Section 16's rules over an abstract `source(start, end) -> bars` and an append-only `ledger` (a list of dicts,
    or an object with `append` and iteration). Every line carries `kind`, `purpose`, `declaration`, `categories`,
    `run`, `role`, `status` and `what`."""

    def __init__(self, source: Callable[[str, str], pd.DataFrame], ledger: list[dict[str, Any]] | None = None):
        self._source = source
        self._ledger: list[dict[str, Any]] = ledger if ledger is not None else []
        self._open: dict[int, Grant] = {}
        self._ranked_runs: set[str] = set()

    # -- the ledger
    def ledger(self) -> list[dict[str, Any]]:
        return [dict(x) for x in self._ledger]

    def _write(self, **line: Any) -> int:
        self._ledger.append({"kind": LEDGER_KIND, **line})
        return len(self._ledger) - 1

    # -- ts_choose
    def choose(self, *, declaration: str, run: str, role: str, what: str) -> Grant:
        """A `ts_choose` read, ledgered: run 1's (role 'run1'), or run 2's one recompute (role 'recompute'), which must
        come before that run's `ts_rank` grant and is the only `ts_choose` read run 2 is granted."""
        if role not in ("run1", "recompute"):
            raise TSReadRefused(f"unknown ts_choose role {role!r}")
        if role == "recompute":
            if run in self._ranked_runs:
                raise TSReadRefused("REFUSED (16 (e)): run 2's ts_choose recompute must finish before its ts_rank read")
            if any(x.get("purpose") == TSS.TS_CHOOSE and x.get("role") == "recompute" and x.get("run") == run
                   for x in self._ledger):
                raise TSReadRefused("REFUSED (16 (e)): run 2 is granted one ts_choose recompute and no other")
        line = self._write(purpose=TSS.TS_CHOOSE, declaration=declaration, categories=[], run=run, role=role,
                           status=START, what=what)
        g = _mint(TSS.TS_CHOOSE, declaration, (), run, role, line)
        self._open[line] = g
        return g

    def finish(self, grant: Grant) -> None:
        if not is_grant(grant) or self._open.get(grant.line) is not grant:
            raise TSReadRefused("finish: not an open grant of this door")
        self._write(purpose=grant.purpose, declaration=grant.declaration, categories=list(grant.categories),
                    run=grant.run, role=grant.role, status=DONE, what=f"line {grant.line} finished")
        del self._open[grant.line]

    # -- ts_rank
    def rank(self, *, declaration: str, categories: Sequence[str], run: str, freeze_rel: str, freeze_sha256: str,
             what: str) -> Grant:
        """The once rule by declaration and by category (16 (f)); the run's recompute ledgered and finished first
        (16 (e)); the line written before any ranking-year bar, so a crash spends the read."""
        from extended.ts_read import norm_declaration

        cats = tuple(sorted(set(categories)))
        for x in self._ledger:
            if x.get("purpose") != TSS.TS_RANK:
                continue
            if norm_declaration(x.get("declaration")) == norm_declaration(declaration):     # the red team's m-10
                raise TSReadRefused(f"REFUSED (16 (f)): the ledger already holds a ts_rank read of {declaration} "
                                    f"(run {x.get('run')}, status {x.get('status')}): the once rule")
            hit = sorted(set(cats) & set(x.get("categories") or ()))
            if hit:
                raise TSReadRefused(f"REFUSED (16 (f)): categories {hit} were already ranked under "
                                    f"{x.get('declaration')}: a later declaration is refused its own reading")
        rec = [i for i, x in enumerate(self._ledger) if x.get("purpose") == TSS.TS_CHOOSE
               and x.get("role") == "recompute" and x.get("run") == run]
        done = [i for i, x in enumerate(self._ledger) if x.get("purpose") == TSS.TS_CHOOSE
                and x.get("role") == "recompute" and x.get("run") == run and x.get("status") == DONE]
        if not rec:
            raise TSReadRefused("REFUSED (16 (e)): run 2's ts_choose recompute is not ledgered")
        if not done or any(g.run == run and g.purpose == TSS.TS_CHOOSE for g in self._open.values()):
            raise TSReadRefused("REFUSED (16 (e)): run 2's ts_choose recompute has not finished")
        self._before_rank_line(declaration, cats, run)
        line = self._write(purpose=TSS.TS_RANK, declaration=declaration, categories=list(cats), run=run,
                           role="run2", status=START, what=what, freeze=freeze_rel, freeze_sha256=freeze_sha256)
        self._ranked_runs.add(run)
        g = _mint(TSS.TS_RANK, declaration, cats, run, "run2", line)
        self._open[line] = g
        return g

    def _before_rank_line(self, declaration: str, categories: Sequence[str], run: str) -> None:
        """After every check and before the ranking line: nothing here (`ReaderDoor` takes the shared markers)."""

    # -- bars
    def bars(self, grant: Grant, start: str, end: str) -> pd.DataFrame:
        if not is_grant(grant) or self._open.get(grant.line) is not grant:
            raise TSReadRefused("bars: not an open grant of this door")
        if grant.purpose == TSS.TS_CHOOSE:
            if grant.run in self._ranked_runs:
                raise TSReadRefused("REFUSED (16 (e)): a ts_choose read after the run's ts_rank grant")
            if str(start) < TSS.CHOICE_START or str(end) > TSS.CHOICE_END:
                raise RankingYearsRefused(f"REFUSED: ts_choose is confined to {TSS.CHOICE_START} to {TSS.CHOICE_END}")
        else:
            if str(start) < TSS.RANK_LOOKBACK_START or str(end) > TSS.RANK_END:
                raise RankingYearsRefused(f"REFUSED: ts_rank reads {TSS.RANK_LOOKBACK_START} (look-back) to "
                                          f"{TSS.RANK_END} only")
        if str(end) >= TSS.HELDOUT_START:
            raise RankingYearsRefused("REFUSED: nothing from 2024-01-02 on")
        out = self._source(str(start), str(end))
        if "day" in out.columns and len(out) and (out["day"].astype(str).max() > str(end)
                                                   or out["day"].astype(str).min() < str(start)):
            raise TSReadRefused("the source returned a day outside the span asked")
        return out


class ReaderDoor(LedgerDoor):
    """The production door (the module docstring): `LedgerDoor`'s rules over the screen's purposes
    (`extended.ts_read`), the reader's ledger and the reader's bars."""

    def __init__(self, repo: Any = None):
        from pathlib import Path

        from extended import ts_read as TS

        self.repo = Path(repo).resolve() if repo is not None else TSS.ROOT
        self._reading: Grant | None = None
        super().__init__(self._read, TS.TSLedger(self.repo))

    def choose(self, *, declaration: str, run: str, role: str, what: str) -> Grant:
        from extended import ts_read as TS

        TS.ts_authorise(TSS.TS_CHOOSE, declaration=declaration, run=run, what=what, repo=self.repo)
        return super().choose(declaration=declaration, run=run, role=role, what=what)

    def rank(self, *, declaration: str, categories: Sequence[str], run: str, freeze_rel: str, freeze_sha256: str,
             what: str) -> Grant:
        from extended import ts_read as TS

        TS.ts_authorise(TSS.TS_RANK, declaration=declaration, run=run, what=what, repo=self.repo,
                        freeze_rel=freeze_rel, freeze_sha256=freeze_sha256)
        return super().rank(declaration=declaration, categories=categories, run=run, freeze_rel=freeze_rel,
                            freeze_sha256=freeze_sha256, what=what)

    def _before_rank_line(self, declaration: str, categories: Sequence[str], run: str) -> None:
        """The red team's B-1: the once rule across every checkout of this repository -- the create-only markers
        (`ts_read.take_rank_markers`) taken after the door's checks and before the ranking line, refused if any
        exists."""
        from extended import ts_read as TS

        TS.take_rank_markers(self.repo, declaration, categories)

    def bars(self, grant: Grant, start: str, end: str) -> pd.DataFrame:
        self._reading = grant
        try:
            return super().bars(grant, start, end)
        finally:
            self._reading = None

    def _read(self, start: str, end: str) -> pd.DataFrame:
        from datetime import date

        from extended import reader as R
        from extended import ts_read as TS

        g = self._reading
        if not is_grant(g):
            raise TSReadRefused("a read without a grant")
        what = f"{g.declaration} {g.purpose} ({g.role}, run {g.run})"
        TS.ts_span(g.purpose, date.fromisoformat(str(start)), date.fromisoformat(str(end)), what, TS._TS_TOKEN)
        # the bars are always this tree's (the reader's own root: no `repo=` outside the tests, tests/test_reader.py's
        # one-door guard); the grant's checks and the ledger lines are the door's tree's (the same tree in production)
        out = R.read_bars(start, end, purpose=g.purpose, declaration=g.declaration, what=what)
        for d in sorted({str(x) for x in out["day"].astype(str).unique()}):
            check_session(d, g, what=f"the door's read ({g.purpose})")
        return out


__all__ = ["TASK", "TSReadRefused", "RankingYearsRefused", "Grant", "is_grant", "is_rank_grant", "check_session",
           "Door", "ProductionStub", "production", "LedgerDoor", "ReaderDoor"]
