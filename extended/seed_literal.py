"""A seed literal's boundaries in a text scan: a match that is part of a decimal number is not a seed (Q-218, E-290 (7)).

**Why.** `tests/test_family_o_runner.py::test_t11` matched a family seed's eight digits inside a decimal value of
H4-B's uncollected result files and refused a commit for the whole line; the files had to be moved away (E-290 (7)).
Every whole-tree seed scan that reads data files had the same defect in some form: a substring scan matches inside
any longer number; a word-bounded one (`git grep -w`, a regex `\\b`) still matches `0.<seed>` and `<seed>.5`, since a
full stop is not a word character.

**The rule** (the lead's brief, Q-218). A match is excluded **only** when it is part of a decimal number:

* a digit immediately before it or immediately after it;
* a digit and a full stop immediately before it (`3.<seed>`);
* a full stop and a digit immediately after it (`<seed>.5`).

Everything else still matches: a seed followed by a sentence's full stop, a comma, a quote, a bracket or the end of a
line, or preceded by `=`, a space, `:` or `-`. A scan that was word-bounded keeps its word boundary as well
(`word=True`: git's `-w` word characters, ASCII letters, digits and `_`), so the only matches it loses are the decimal
ones; a scan that was a plain substring (`word=False`) loses those and the digit-adjacent ones, nothing else.

**How a scan uses it.** A scan keeps its own search (the same files, the same refs, the same seeds) for its candidates
and confirms each candidate it would report with `holds` / `file_holds` / `blob_holds` on the candidate's text, so a
candidate is reported only when it holds a literal under both its old boundary and this one. `tests/
test_seed_literal_boundary.py` holds the controls; `tests/seed_scan_mutants.py` reverts each scan to its old matching.
"""
from __future__ import annotations

import functools
import re
from pathlib import Path
from typing import BinaryIO, Iterable

#: not part of a decimal number: no digit, and no `digit.`, immediately before; no digit, and no `.digit`, after
BEFORE = r"(?<![0-9])(?<![0-9]\.)"
AFTER = r"(?![0-9])(?!\.[0-9])"
#: the same, and no word character (git grep -w's: ASCII letters, digits, `_`) adjacent
WORD_BEFORE = r"(?<![A-Za-z0-9_])(?<![0-9]\.)"
WORD_AFTER = r"(?![A-Za-z0-9_])(?!\.[0-9])"
#: a streamed file is searched in chunks of this many bytes, each with this much context on either side
CHUNK = 1 << 24
LEFT = 8
RIGHT = 64


def pattern(core: str, *, word: bool = False) -> str:
    """`core` (an alternation of seeds, or a prefix and a digit class) between the decimal-aware boundaries."""
    before, after = (WORD_BEFORE, WORD_AFTER) if word else (BEFORE, AFTER)
    return f"{before}(?:{core}){after}"


@functools.lru_cache(maxsize=256)
def compiled(core: str, *, word: bool = False, binary: bool = False) -> re.Pattern:
    p = pattern(core, word=word)
    return re.compile(p.encode("ascii") if binary else p)


def alternation(seeds: Iterable[int | str]) -> str:
    """The seeds as one alternation, each written as its decimal digits."""
    return "|".join(str(int(s)) for s in seeds)


def holds(data: str | bytes, core: str, *, word: bool = False) -> bool:
    """Whether `data` holds a literal of `core` that is not part of a decimal number."""
    return compiled(core, word=word, binary=isinstance(data, bytes)).search(data) is not None


def stream_holds(fh: BinaryIO, core: str, *, word: bool = False, chunk: int = CHUNK) -> bool:
    """`holds` on a binary stream read in chunks: every start position is tried once, with `LEFT` bytes of context
    before it and `RIGHT` after (a seed is eight digits), so a chunk's edge neither hides nor makes a match."""
    rx = compiled(core, word=word, binary=True)
    chunk = max(int(chunk), 1)
    tail, ahead, eof = b"", b"", False
    buf = fh.read(chunk)
    while buf:
        while len(ahead) < RIGHT and not eof:          # the context after this chunk, whatever the chunk's size
            more = fh.read(max(chunk, RIGHT))
            eof = not more
            ahead += more
        win = tail + buf + ahead[:RIGHT]
        m = rx.search(win, len(tail))                  # lookbehind still reads `tail`
        if m is not None and m.start() < len(tail) + len(buf):
            return True
        tail = (tail + buf)[-LEFT:]
        buf, ahead = ahead[:chunk], ahead[chunk:]
    return False


def file_holds(path: Path | str, core: str, *, word: bool = False) -> bool:
    """`stream_holds` on a file; a file that cannot be read holds nothing (as the scans skip it)."""
    try:
        with open(path, "rb") as fh:
            return stream_holds(fh, core, word=word)
    except OSError:
        return False


def blob_holds(repo: Path | str, ref: str, rel: str, core: str, *, word: bool = False) -> bool:
    """`holds` on `<ref>:<rel>` as git stores it (`git show`, time-limited); a blob git cannot show raises, never a
    "no match"."""
    from extended import git_scan as GS

    r = GS.git("show", f"{ref}:{rel}", cwd=str(repo))
    if r.returncode != 0:
        raise RuntimeError(f"git show {ref}:{rel} failed in {repo}: {r.stderr[:200]!r}")
    return holds(r.stdout, core, word=word)


def grep_line_holds(line: str, core: str, *, word: bool = False, fields: int = 2) -> bool:
    """`holds` on the text of one `git grep -n` output line (`path:line:text`, or `ref:path:line:text` with
    `fields=3`): the separators before the text are dropped first, so a path or a line number is never read as text."""
    parts = line.split(":", fields)
    return len(parts) == fields + 1 and holds(parts[fields], core, word=word)


__all__ = ["AFTER", "BEFORE", "WORD_AFTER", "WORD_BEFORE", "alternation", "blob_holds", "compiled", "file_holds",
           "grep_line_holds", "holds", "pattern", "stream_holds"]
