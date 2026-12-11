"""Q-294, Q-296: the trigger screen F-15 (`prereg/F-15_trigger_screen_w1.md`, pinned by E-400; the build of F-14,
pinned by E-381, pointed at F-15 by its section 17a) -- its fixed dates, purposes and streams, its variant grid and the
count guard (sections 4, 6, 8, 14, 16 and 17).

    from extended import ts_screen as TSS
    TSS.variants()                    # the 124 variants, in section 6's order, each with its exposure
    TSS.check_count(ids)              # refuses a run whose variant list is not section 6's grids x the two brackets
    TSS.rng(TSS.STREAM_TESTS, i)      # default_rng([block, stream, i]) -- the declared key, section 14

**One build serves one declaration** (F-15 section 18 item 18): F-14 stays pinned and never runs; this module reads
F-15 only.

**The grid** (section 6.9): eight categories, each a product of its axes, every setting crossed with the two brackets
(k in {k1, k2} x w in {1}, section 5). A variant's id is `<category>:<axis levels in the order written>:<k>:<w>`
(section 6); **section 6's order** -- used by the choice and ranking rules' last tie-break -- is the categories as
section 6 writes them, each category's axes nested in the order written (the first slowest), then k, then w (the
brackets innermost: an interpretation, the declaration names no bracket order). Every variant is exposed (section 2,
section 6.9's column): the confirmable set is empty.

**The count guard** (section 17): `check_count` refuses a variant list that is not, id for id and exposure for
exposure, the grid **recomputed from the declaration's own section 6.9 table** (`declared_grid`, parsed from the
pinned text, never from `GRID`), so a grid typed wrongly here is caught by the text and a text change by the pin.

**The seed block** is never typed here: `seed_block` reads section 14's table of the pinned file (the one row whose
role is the screen's one block); every stream is a child `default_rng([block, stream, i])` (E-171), keys of one length.

Nothing here reads a bar, a result or a record but the pinned declaration.
"""
from __future__ import annotations

import hashlib
import os
import re
from dataclasses import dataclass
from functools import lru_cache
from itertools import product
from pathlib import Path
from typing import Iterable, Sequence

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
TASK = "Q-296"
DECLARATION_REL = "prereg/F-15_trigger_screen_w1.md"
DECLARATION_ID = "F-15"
#: the LF sha256 the pinning row E-400 carries (section 17a item 1; `tests/test_declarations_fixed.py` holds the pin)
DECLARATION_SHA256 = "984396bb6e69d9c30bc5c9b37467a78a1c2c9ec7a07e66fa07c9c2631d6a18d2"

# ------------------------------------------------------------------------------------------------ dates (section 4)

CHOICE_START, CHOICE_END = "2020-01-02", "2021-12-31"
CHOICE_YEARS = ("2020", "2021")
RANK_START, RANK_END = "2022-01-03", "2023-12-29"
RANK_YEARS = ("2022", "2023")
#: run 2's look-back for the normalisers only (section 4; CHARTER 3.6 (d)): no trade before RANK_START
RANK_LOOKBACK_START = "2021-11-01"
#: nothing from here is read by any purpose of this file (the held-out years, then the confirmation window)
HELDOUT_START = "2024-01-02"
CONFIRMATION_START = "2026-07-17"

# ------------------------------------------------------------------------------------------------ purposes (section 16)

TS_CHOOSE, TS_RANK = "ts_choose", "ts_rank"
PURPOSES = (TS_CHOOSE, TS_RANK)

# ------------------------------------------------------------------------------------------------ the declared values

N_LIST = 4                       # section 8: the short list's size
STAGED_BRACKET = ("k1", 1.0)     # section 15's staged fallback: stage 1 reads every setting at (k_1, w = 1) ...
STAGED_TOP = 4                   # ... then the other bracket (k_2, 1) of each category's best four settings there
K1_TRADES = 100                  # section 11: trades in each choice year and in each ranking year
K1_SIDE = 50                     # section 11: K1's per-side line, at least 50 of each side (long, short) in each year
K2_FLAT_MAX = 0.05               # section 11: the flatten share overall and in each year (D-212 (2) as D-308 raised it)
K3_TOL, K3_SHARE = 0.10, 0.90    # section 11: realised risk within 10 % of intended on at least 90 % of trades
ONE_SIDED = 0.025                # section 9: LB at one-sided 0.025 / N_list, beside
ACCOUNTS = 5                     # section 5: five accounts in total
WS = (1.0,)                      # section 5: the target multiple, w = 1 only (F-14: 1, 1.5 and 2; E-395 (3))
K_NAMES = ("k1", "k2")           # section 5: the geometric third points of the stage A k range
W_LABELS = {1.0: "1"}            # a variant's id still ends `:<k>:1`; any other w has no label (refused)
#: section 9's list categories: the six new ones take list places; `p14` and `rl3` are read and reported, never listed
LIST_CATEGORIES = ("pdhl", "vwap", "sweep", "gap", "ext", "vsurge")

# ------------------------------------------------------------------------------------------------ seeds (section 14)

STREAM_TESTS = 1                 # the build's synthetic tests (the positive control, the shift-invariance walks)
STREAM_W1_PILOT = 2              # W1's pilot: the session drift's spread
STREAM_W1, STREAM_W2, STREAM_W3 = 3, 4, 5      # the worlds' replicates
STREAM_NULL_MEAN = 6             # the null-mean pilot: each (world, bracket) cell on i = c R_0 + j
STREAM_W2_PILOT = 7              # W2's pilot: s_W, step s on i = s R_P + j
STREAM_W4 = 8                    # W4's replicates, i = j (W4 has no pilot and no null-mean cell)
STREAMS = (STREAM_TESTS, STREAM_W1_PILOT, STREAM_W1, STREAM_W2, STREAM_W3, STREAM_NULL_MEAN, STREAM_W2_PILOT,
           STREAM_W4)
#: section 14's cell order for the null-mean pilot (c = 0 .. 2): W1, W2 and W3 at w = 1; W4 is read uncentred
NULL_MEAN_CELLS = (("W1", 1.0), ("W2", 1.0), ("W3", 1.0))


class ScreenRefused(RuntimeError):
    """Something section 6, 14 or 17 of the declaration does not allow (a variant off the grid, a stream not
    declared, ...)."""


def declaration_path(repo: Path | str | None = None) -> Path:
    return Path(repo or ROOT) / DECLARATION_REL


@lru_cache(maxsize=16)
def _read_at(path: str, mtime_ns: int, size: int) -> str:
    return Path(path).read_text(encoding="utf-8")


def read_cached(path: Path | str) -> str | None:
    """A file's text read once a process while it is unchanged (keyed by its path, mtime and size: the red team's n-3);
    None when it is absent."""
    try:
        st = Path(path).stat()
    except FileNotFoundError:
        return None
    return _read_at(os.path.abspath(str(path)), int(st.st_mtime_ns), int(st.st_size))


def declaration_text(repo: Path | str | None = None) -> str:
    got = read_cached(declaration_path(repo))
    if got is None:
        raise FileNotFoundError(declaration_path(repo))
    return got


def lf_sha256(text: str) -> str:
    return hashlib.sha256(text.replace("\r\n", "\n").encode("utf-8")).hexdigest()


_HEX64 = re.compile(r"(?<![0-9a-fA-F])[0-9a-fA-F]{64}(?![0-9a-fA-F])")
_A_PATH = re.compile(r"[A-Za-z0-9_.-]+(?:/[A-Za-z0-9_.-]+)*\.(?:md|py|csv|json|jsonl|yaml|yml|txt|sha256)\b")


def pin_shas(log_text: str) -> set[str]:
    """Every sha256 the decision log pins this declaration at, in any form (the red team's n-2): within one table cell
    (or one line outside a table), each 64-hex string that follows the declaration's path before any other path."""
    out: set[str] = set()
    for line in log_text.splitlines():
        if DECLARATION_REL not in line:
            continue
        for cell in line.split("|"):
            i = cell.find(DECLARATION_REL)
            while i >= 0:
                rest = cell[i + len(DECLARATION_REL):]
                m = _A_PATH.search(rest)
                seg = rest[:m.start()] if m else rest
                out |= {h.lower() for h in _HEX64.findall(seg)}
                i = cell.find(DECLARATION_REL, i + 1)
    return out


def check_pin(text: str, repo: Path | str | None = None) -> None:
    """The declaration read is the pinned one (the red team's m-6): its LF sha256 is E-400's pin (`DECLARATION_SHA256`),
    and every pin row of `DECISIONS.md` that names this file carries that same sha256 (a row pinning another refuses;
    before the pin row is in the log the constant governs alone). Each (text, log) pair is checked once a process."""
    prob = _pin_problem(text, read_cached(Path(repo or ROOT) / "DECISIONS.md"))
    if prob:
        raise ScreenRefused(prob)


@lru_cache(maxsize=8)
def _pin_problem(text: str, text_log: str | None) -> str | None:
    if lf_sha256(text) != DECLARATION_SHA256:
        return f"REFUSED: {DECLARATION_REL} does not hash to its pin (E-400)"
    if text_log is not None:
        other = sorted({h for h in pin_shas(text_log) if h != DECLARATION_SHA256})
        if other:
            return f"REFUSED: DECISIONS.md pins {DECLARATION_REL} at another sha256 {other[0][:12]}..."
    return None


def pinned_text(repo: Path | str | None = None) -> str:
    """The declaration's text, refused unless it is the pinned one (`check_pin`)."""
    text = declaration_text(repo)
    check_pin(text, repo)
    return text


def _section(text: str, head: str) -> str:
    i = text.index(head)
    j = text.find("\n## ", i + 1)
    return text[i:] if j < 0 else text[i:j]


@lru_cache(maxsize=4)
def _block_from(text: str) -> int:
    sec = _section(text, "## 14. Seeds")
    rows = re.findall(r"^\|\s*(\d{8})\s*\|\s*the screen's one block", sec, flags=re.M)
    if len(rows) != 1:
        raise ScreenRefused(f"section 14 names {len(rows)} seed blocks for the screen, not one")
    return int(rows[0])


def seed_block(repo: Path | str | None = None) -> int:
    """The screen's one block, read from section 14 of the pinned declaration (never typed in code)."""
    return _block_from(pinned_text(repo))


def key(stream: int, i: int, block: int | None = None) -> list[int]:
    """The declared key `[block, stream, i]` (section 14): a declared stream, a non-negative index."""
    if int(stream) not in STREAMS:
        raise ScreenRefused(f"stream {stream} is not one of section 14's streams {STREAMS}")
    if int(i) < 0:
        raise ScreenRefused("a replicate or case index is non-negative")
    return [int(seed_block() if block is None else block), int(stream), int(i)]


def rng(stream: int, i: int, block: int | None = None) -> np.random.Generator:
    return np.random.default_rng(key(stream, i, block))


_CELLS = re.compile(r"c the cell's index in the order (?P<cells>.+?) \(c = 0 to (?P<last>\d+)")
_CELL = re.compile(r"^(W\d) at w = (\d+(?:\.\d+)?)$")


def declared_null_cells(text: str | None = None) -> tuple[tuple[str, float], ...]:
    """Section 14's null-mean cells in their declared order (`c the cell's index in the order W1 at w = 1, ...`),
    parsed from the pinned text and checked against its own `c = 0 to n`."""
    t = pinned_text() if text is None else text
    m = _CELLS.search(" ".join(_section(t, "## 14. Seeds").split()))
    if m is None:
        raise ScreenRefused("section 14's null-mean cell order was not found")
    cells = []
    for part in m.group("cells").split(", "):
        c = _CELL.match(part.strip())
        if c is None:
            raise ScreenRefused(f"section 14's null-mean cell {part!r} is not `W<n> at w = <w>`")
        cells.append((c.group(1), float(c.group(2))))
    if len(cells) != int(m.group("last")) + 1:
        raise ScreenRefused(f"section 14 names {len(cells)} null-mean cells but c = 0 to {m.group('last')}")
    return tuple(cells)


def check_null_cells(cells: Sequence[tuple[str, float]] = NULL_MEAN_CELLS, *, text: str | None = None) -> None:
    """Refuse a null-mean cell list that is not section 14's, cell for cell, in order (a fourth cell refused)."""
    want = declared_null_cells(text)
    got = tuple((str(a), float(b)) for a, b in cells)
    if got != want:
        raise ScreenRefused(f"REFUSED: the null-mean cells {got} are not section 14's {want}")


# ------------------------------------------------------------------------------------------------ the grid (section 6)

#: section 6's categories, each axis (name, levels) in the order written; the entry type(s) and latency per section 6.9
GRID: tuple[tuple[str, tuple[tuple[str, tuple[str, ...]], ...]], ...] = (
    ("pdhl", (("entry", ("market", "ticket")), ("side", ("break", "fade")))),
    ("vwap", (("anchor", ("session", "day")), ("b", ("1", "2", "3")), ("event", ("beyond", "reject")),
              ("side", ("revert", "continue")))),
    ("sweep", (("level", ("pd", "on")), ("W", ("5", "15")), ("side", ("fade", "follow")))),
    ("p14", (("side", ("with", "against")), ("entry", ("market", "limit")), ("span", ("day", "registered")))),
    ("rl3", (("kind", ("on", "pdc", "rn100")), ("rule", ("fade", "break")))),
    ("gap", (("g", ("0.25", "0.5")), ("side", ("fill", "extend")))),
    ("ext", (("q", ("0.90", "0.97")), ("side", ("revert", "continue")))),
    ("vsurge", (("q", ("0.95", "0.99")), ("side", ("with", "against")))),
)
CATEGORIES = tuple(c for c, _ in GRID)


@dataclass(frozen=True)
class Variant:
    """One variant: its id, category, the setting's axis levels (name -> level), k's name and w, its place in section
    6's order and its exposure (section 2: every variant exposed)."""

    id: str
    category: str
    axes: tuple[tuple[str, str], ...]
    k: str
    w: float
    order: int
    exposed: bool = True

    @property
    def setting_id(self) -> str:
        return self.id.rsplit(":", 2)[0]

    def axis(self, name: str) -> str:
        return dict(self.axes)[name]


def variant_id(category: str, levels: Sequence[str], k: str, w: float) -> str:
    return ":".join([category, *levels, k, W_LABELS[float(w)]])


def settings(grid=GRID) -> list[tuple[str, tuple[tuple[str, str], ...]]]:
    """(category, ((axis, level), ...)) for every setting, in section 6's order."""
    out = []
    for cat, axes in grid:
        for levels in product(*(lv for _, lv in axes)):
            out.append((cat, tuple(zip((a for a, _ in axes), levels))))
    return out


def variants(grid=GRID) -> list[Variant]:
    out = []
    for cat, ax in settings(grid):
        for k in K_NAMES:
            for w in WS:
                out.append(Variant(variant_id(cat, [v for _, v in ax], k, w), cat, ax, k, float(w), len(out)))
    return out


def order_of(ids: Iterable[str] | None = None) -> dict[str, int]:
    return {v.id: v.order for v in variants()}


# ------------------------------------------------------------------------------------------------ the count guard

_ROW = re.compile(r"^\| `(?P<cat>[a-z0-9]+)` \| (?P<axes>[^|]+) \| (?P<prod>[^|]+) \| (?P<settings>\d+) \| "
                  r"(?P<variants>\d+) \| (?P<exposed>\d+) \|", re.M)
_AXIS = re.compile(r"(?P<name>[A-Za-z]+) \{(?P<levels>[^}]*)\}")


def declared_grid(text: str | None = None) -> tuple[tuple[str, tuple[tuple[str, tuple[str, ...]], ...]], ...]:
    """Section 6.9's table, parsed from the declaration: each category's axes and levels as written, checked against
    the row's own settings and variants counts and its exposed column (every variant exposed)."""
    t = pinned_text() if text is None else text
    sec = t[t.index("### 6.9 The table"):t.index("## 7.")]
    out = []
    for m in _ROW.finditer(sec):
        axes = tuple((a.group("name"), tuple(x.strip() for x in a.group("levels").split(",")))
                     for a in _AXIS.finditer(m.group("axes")))
        n_set = int(np.prod([len(lv) for _, lv in axes]))
        if n_set != int(m.group("settings")) or len(K_NAMES) * len(WS) * n_set != int(m.group("variants")):
            raise ScreenRefused(f"section 6.9's row {m.group('cat')} miscounts: {n_set} settings from its axes")
        if int(m.group("exposed")) != int(m.group("variants")):
            raise ScreenRefused(f"section 6.9's row {m.group('cat')} is not wholly exposed")
        out.append((m.group("cat"), axes))
    if not out:
        raise ScreenRefused("section 6.9's table was not found")
    return tuple(out)


def check_count(ids: Sequence[str], exposure: Sequence[bool] | None = None, *, text: str | None = None) -> None:
    """Refuse a run whose variant list is not section 6's grids crossed with the two brackets, id for id, in order, each
    exposed (section 17's count guard): the reference recomputed from the declaration's table -- the declaration first
    checked against its pin (`check_pin`, the red team's m-6), a text passed in included."""
    t = pinned_text() if text is None else text
    if text is not None:
        check_pin(t)
    ref = variants(declared_grid(t))
    want = [v.id for v in ref]
    got = list(ids)
    if len(got) != len(set(got)):
        raise ScreenRefused("REFUSED (the count): a variant id repeats")
    if got != want:
        extra = sorted(set(got) - set(want))
        missing = sorted(set(want) - set(got))
        raise ScreenRefused(f"REFUSED (the count): the run's variants are not section 6's grid x two brackets "
                            f"({len(got)} against {len(want)}; not declared {extra[:3]}, missing {missing[:3]}, or out "
                            "of section 6's order)")
    if exposure is not None and (len(exposure) != len(got) or not all(bool(x) for x in exposure)):
        raise ScreenRefused("REFUSED (the count): every variant is exposed (section 2, section 6.9's column)")


__all__ = ["TASK", "pin_shas", "read_cached", "STAGED_BRACKET", "STAGED_TOP", "DECLARATION_REL", "DECLARATION_ID", "DECLARATION_SHA256", "CHOICE_START", "CHOICE_END",
           "CHOICE_YEARS", "RANK_START", "RANK_END", "RANK_YEARS", "RANK_LOOKBACK_START", "HELDOUT_START",
           "CONFIRMATION_START", "TS_CHOOSE", "TS_RANK", "PURPOSES", "N_LIST", "K1_TRADES", "K2_FLAT_MAX", "K3_TOL",
           "K3_SHARE", "ONE_SIDED", "ACCOUNTS", "WS", "K_NAMES", "STREAMS", "STREAM_TESTS", "STREAM_W1_PILOT",
           "STREAM_W1", "STREAM_W2", "STREAM_W3", "STREAM_NULL_MEAN", "STREAM_W2_PILOT", "STREAM_W4", "NULL_MEAN_CELLS",
           "K1_SIDE", "LIST_CATEGORIES", "declared_null_cells", "check_null_cells",
           "ScreenRefused", "seed_block", "key", "rng", "GRID", "CATEGORIES", "Variant", "variant_id", "settings",
           "variants", "order_of", "declared_grid", "check_count", "check_pin", "pinned_text"]
