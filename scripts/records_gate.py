"""The records form gate (Q-293; E-382, the measured proposal): what a records-only commit passes, in seconds and with no
test, before it takes the records tier.

    python scripts/records_gate.py --index "$COMMIT_INDEX"     # the hook's call: the commit's index against HEAD
    python scripts/records_gate.py                             # the default index against HEAD, by hand

**Where it sits.** `scripts/pre-commit` classes a commit records-only by its own rules (THE RECORDS TIER: every staged
path an added or modified regular file on the records allow-list, no merge, HEAD's tree verified, the work tree the
commit's index). Only then does it run this gate. A pass sends the commit to the records tier (`-m "records and (not
slow and not heavy)"`); **a refusal sends it to the full fast tier** -- never a refused commit, never a skipped check.
The script is the committing tree's own, and a records-only commit changes no code: it is HEAD's, which a verdict
passed.

**What it holds** (each staged record, read from the commit's index as git will record it -- the blob the raw diff
names, never the work tree):

1. **every staged record is valid UTF-8** (strict), with no NUL or other control character but tab, CR and LF (one
   HEAD's text of that record already holds is carried, never one more: the gate judges the change), no bare CR, and
   one kind of line ending throughout (all CRLF or all LF);
2. **DECISIONS.md is HEAD's text plus appended rows** (`check_decisions`): a modification, never an addition; HEAD's
   bytes are the new file's first bytes exactly; what follows is one or more lines, each a well-formed decision row
   (`ROW`: `| E-<id> | <YYYY-MM-DD, a real date> | <decision> | <basis> |`, four non-empty cells by `cells`), with the
   file's own line ending, the ids new (above HEAD's highest) and increasing;
3. **TASK_QUEUE.md, STATUS.md, PROGRESS.md are well-formed by their present grammar** (`check_markdown`): every table
   (a run of lines starting `|`) has a header, a delimiter row (`|---|...|`) and rows of the header's cell count, each
   ending `|`; in TASK_QUEUE.md every row of a queue table (`QUEUE_HEADER`) has an id `Q-<n>` with at most one letter
   after it; in PROGRESS.md every bullet is `- <YYYY-MM-DD>: <text>` and every log table row has its three cells;
4. **config/mac_assignments.json passes `extended.mac_assignments.parse`** (the Mac agent's own schema and refusals);
5. **docs/**/*.md**: rule 1 only.

A path that is not a record (the hook's allow-list, held again here) refuses. The gate reads digits only as digits:
a record's numbers may be anything a later edit makes them (the records tier's tests, measured under exactly the
mutations this gate lets through -- `scripts/records_measure.py`'s `gated-row` and `gated-rewrite` kinds -- read them).

Exit 0 pass; 1 refused (each reason printed, the last line `records_gate: REFUSED -- <first reason>`); 2 the index or
HEAD cannot be read (the hook takes the full tier either way). Light: the standard library, git, and
`extended.mac_assignments` when the assignment file is staged.
"""
from __future__ import annotations

import argparse
import os
import re
import subprocess
import sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

TOP = ("DECISIONS.md", "STATUS.md", "TASK_QUEUE.md", "PROGRESS.md")
MAC = "config/mac_assignments.json"
#: E-384 (5)'s progress board: a record checked by rule 1 only (E-456)
BOARD = "ROADMAP.md"
#: a decision row: id, date, then the decision and basis cells (counted by `cells`)
ROW = re.compile(r"\| E-(\d{3,}) \| (\d{4}-\d{2}-\d{2}) \| .*\|")
ROW_CELLS = 4
#: the task queue's table header, and the id a row of it carries
QUEUE_HEADER = ("id", "task", "owner", "state", "depends on", "weight", "retries", "row")
QUEUE_ID = re.compile(r"Q-\d+[a-z]?")
#: the progress log's table header and its bullet form
PROGRESS_HEADER = ("when (local)", "who", "entry")
PROGRESS_BULLET = re.compile(r"- \d{4}-\d{2}-\d{2}: \S.*")
DELIM = re.compile(r"\|(?:\s*:?-+:?\s*\|)+")
CONTROL = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]")
EXIT_PASS, EXIT_REFUSED, EXIT_UNREADABLE = 0, 1, 2


class Refused(ValueError):
    """A record the gate refuses; the message says why."""


def is_record(rel: str) -> bool:
    """The hook's allow-list (`is_record_path`), in Python."""
    return rel in TOP or rel in (MAC, BOARD) or (rel.startswith("docs/") and rel.endswith(".md") and not rel.startswith('"'))


# ------------------------------------------------------------------------------------------------ the rules

def text_of(rel: str, data: bytes, old: bytes | None = None) -> str:
    """Rule 1: the record as text -- strict UTF-8, no control character but tab/CR/LF, no bare CR, one line ending.
    A control character HEAD's text (`old`) already holds is carried, not refused (Q-293: HEAD's DECISIONS.md held a
    U+0008 in its E-379 row): the gate judges the change, so each control character may occur at most as often as in
    HEAD's text; one more, or one HEAD does not hold, refuses."""
    try:
        text = data.decode("utf-8")
    except UnicodeDecodeError as e:
        raise Refused(f"{rel} is not valid UTF-8 (byte {e.start})") from None
    carried = old.decode("utf-8", errors="replace") if old else ""
    for m in CONTROL.finditer(text):
        c = m.group()
        if text.count(c) > carried.count(c):
            raise Refused(f"{rel} holds a control character (U+{ord(c):04X}) at offset {m.start()}")
    crlf = text.count("\r\n")
    if text.count("\r") != crlf:
        raise Refused(f"{rel} holds a bare CR")
    if crlf and crlf != text.count("\n"):
        raise Refused(f"{rel} mixes CRLF and LF line endings")
    return text


def cells(line: str) -> list[str]:
    """A table line's cells: split on `|` outside backtick code spans and not escaped (`\\|`); the empty text before
    the first and after the last bar dropped."""
    out, cur, tick, i = [], "", False, 0
    while i < len(line):
        c = line[i]
        if c == "\\" and i + 1 < len(line):
            cur += line[i:i + 2]
            i += 2
            continue
        if c == "`":
            tick = not tick
        if c == "|" and not tick:
            out.append(cur)
            cur = ""
        else:
            cur += c
        i += 1
    out.append(cur)
    return [c.strip() for c in out[1:-1]] if len(out) >= 2 else [c.strip() for c in out]


def _lines(text: str) -> list[str]:
    return text.replace("\r\n", "\n").split("\n")


def tables(lines: list[str]) -> list[tuple[int, list[str]]]:
    """Every table: (the 1-based number of its first line, its lines) for each run of lines starting `|`."""
    out, i = [], 0
    while i < len(lines):
        if lines[i].startswith("|"):
            j = i
            while j < len(lines) and lines[j].startswith("|"):
                j += 1
            out.append((i + 1, lines[i:j]))
            i = j
        else:
            i += 1
    return out


def check_markdown(rel: str, text: str) -> None:
    """Rule 3: every table well-formed; the queue's ids and the progress log's bullets by their present grammar."""
    lines = _lines(text)
    for first, blk in tables(lines):
        if len(blk) < 2 or not DELIM.fullmatch(blk[1].strip()):
            raise Refused(f"{rel} line {first}: a table without a header and a delimiter row")
        head = cells(blk[0])
        for k, ln in enumerate(blk):
            if not ln.rstrip().endswith("|"):
                raise Refused(f"{rel} line {first + k}: a table row that does not end with `|`")
            if len(cells(ln)) != len(head):
                raise Refused(f"{rel} line {first + k}: {len(cells(ln))} cells where its table's header has "
                              f"{len(head)}")
        rows = blk[2:]
        if rel == "TASK_QUEUE.md" and tuple(head) == QUEUE_HEADER:
            for k, ln in enumerate(rows):
                if not QUEUE_ID.fullmatch(cells(ln)[0]):
                    raise Refused(f"{rel} line {first + 2 + k}: a queue row whose id is not Q-<n>")
        if rel == "PROGRESS.md" and tuple(head) == PROGRESS_HEADER:
            for k, ln in enumerate(rows):
                if not all(cells(ln)):
                    raise Refused(f"{rel} line {first + 2 + k}: a log row with an empty cell")
    if rel == "PROGRESS.md":
        for n, ln in enumerate(lines, 1):
            if ln.startswith("- ") and not PROGRESS_BULLET.fullmatch(ln):
                raise Refused(f"{rel} line {n}: a log bullet that is not `- <YYYY-MM-DD>: <text>`")


def decision_row(line: str) -> int:
    """A well-formed decision row's id; Refused otherwise."""
    m = ROW.fullmatch(line)
    if not m:
        raise Refused("DECISIONS.md: an appended line that is not `| E-<id> | <YYYY-MM-DD> | <decision> | <basis> |`")
    try:
        date.fromisoformat(m.group(2))
    except ValueError:
        raise Refused(f"DECISIONS.md: E-{m.group(1)}'s date {m.group(2)} is not a date") from None
    cs = cells(line)
    if len(cs) != ROW_CELLS or not all(cs):
        raise Refused(f"DECISIONS.md: E-{m.group(1)} has {len(cs)} cells (or an empty one) where a row has "
                      f"{ROW_CELLS}")
    return int(m.group(1))


def check_decisions(new: bytes, old: bytes | None) -> None:
    """Rule 2: HEAD's text, byte for byte, then appended well-formed rows with new, increasing ids."""
    if old is None:
        raise Refused("DECISIONS.md is added, not appended to: HEAD holds none")
    if not new.startswith(old):
        raise Refused("DECISIONS.md does not begin with HEAD's text: an existing row was edited, moved or removed")
    if new == old:
        raise Refused("DECISIONS.md: nothing appended")
    old_text = text_of("DECISIONS.md (HEAD)", old, old)
    text = text_of("DECISIONS.md", new, old)
    nl = "\r\n" if "\r\n" in old_text else "\n"
    if old_text and not old_text.endswith(nl):
        raise Refused("DECISIONS.md: HEAD's text does not end with a line ending; append after one")
    tail = text[len(old_text):]
    if not tail.endswith(nl):
        raise Refused("DECISIONS.md: the appended rows do not end with the file's line ending")
    if nl == "\n" and "\r" in tail:
        raise Refused("DECISIONS.md: the appended rows' line endings are not the file's")
    ids = [int(m.group(1)) for m in re.finditer(r"^\| E-(\d+) \|", old_text, re.MULTILINE)]
    last = max(ids, default=0)
    for ln in tail[:-len(nl)].split(nl):
        i = decision_row(ln)
        if i <= last:
            raise Refused(f"DECISIONS.md: E-{i} is not new and increasing (after E-{last})")
        last = i


def check_mac(text: str) -> None:
    """Rule 4: the Mac agent's own parser accepts the file."""
    if str(ROOT) not in sys.path:
        sys.path.insert(0, str(ROOT))
    from extended import mac_assignments as MA
    try:
        MA.parse(text)
    except MA.AssignmentError as e:
        first = str(e).strip().splitlines()
        raise Refused(f"{MAC} is refused by extended.mac_assignments.parse: "
                      f"{' '.join(x.strip() for x in first[:3])}") from None


def check_record(rel: str, new: bytes, old: bytes | None) -> None:
    """One staged record against the rules; Refused with the first reason."""
    if not is_record(rel):
        raise Refused(f"{rel} is not a records file")
    if rel == "DECISIONS.md":
        check_decisions(new, old)
        return
    text = text_of(rel, new, old)
    if rel in ("TASK_QUEUE.md", "STATUS.md", "PROGRESS.md"):
        check_markdown(rel, text)
    elif rel == MAC:
        check_mac(text)


# ------------------------------------------------------------------------------------------------ the commit's index

def _env(index: str | None) -> dict[str, str]:
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    env["GIT_NO_REPLACE_OBJECTS"] = "1"
    if index:
        env["GIT_INDEX_FILE"] = index
    return env


def _git(root: Path, args: list[str], index: str | None) -> bytes:
    p = subprocess.run(["git", "-C", str(root), *args], capture_output=True, env=_env(index))
    if p.returncode:
        raise OSError(f"git {' '.join(args)} failed: {p.stderr.decode('utf-8', 'replace').strip()}")
    return p.stdout


def staged(root: Path, index: str | None = None) -> list[tuple[str, str, str | None, str]]:
    """(status, path, HEAD's blob or None, the index's blob) of each path the commit's index changes against HEAD."""
    raw = _git(root, ["diff-index", "--cached", "--raw", "--no-renames", "--no-abbrev", "-z", "HEAD", "--"], index)
    parts = raw.split(b"\0")
    out = []
    for i in range(0, len(parts) - 1, 2):
        meta, path = parts[i].decode("ascii"), parts[i + 1].decode("utf-8", "surrogateescape")
        if not meta:
            continue
        f = meta.lstrip(":").split()
        old, new, status = f[2], f[3], f[4]
        out.append((status, path, None if set(old) == {"0"} else old, new))
    return out


def check_index(root: Path = ROOT, index: str | None = None) -> list[str]:
    """Every reason the commit's index fails the gate (empty: it passes). OSError when git cannot read it."""
    probs = []
    changes = staged(root, index)
    if not changes:
        return ["nothing staged against HEAD"]
    for status, rel, old, new in changes:
        if status not in ("A", "M"):
            probs.append(f"{rel}: status {status}; only an added or modified record passes")
            continue
        try:
            check_record(rel, _git(root, ["cat-file", "blob", new], index),
                         None if old is None else _git(root, ["cat-file", "blob", old], index))
        except Refused as e:
            probs.append(str(e))
    return probs


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--index", default="", help="the index file the commit records (the hook passes it); empty: "
                                                "the default index")
    ap.add_argument("--root", default=str(ROOT))
    a = ap.parse_args(argv)
    try:
        probs = check_index(Path(a.root), a.index or None)
    except (OSError, UnicodeDecodeError, IndexError) as e:
        print(f"records_gate: CANNOT READ the commit's index: {e}", flush=True)
        return EXIT_UNREADABLE
    if probs:
        for p in probs:
            print(f"records_gate: {p}", flush=True)
        print(f"records_gate: REFUSED -- {probs[0]}", flush=True)
        return EXIT_REFUSED
    print("records_gate: PASSED -- every staged record is well-formed (UTF-8; DECISIONS.md appended rows only)",
          flush=True)
    return EXIT_PASS


if __name__ == "__main__":
    raise SystemExit(main())
