"""Q-265: a check run on the Mac -- a `python identity/...` command that writes no result file -- and the text guard on
what it ships: its exit, its JSON verdict lines and a tail of its log, with no price level.

    from extended import mac_checks as MC
    verdicts = MC.verdict_lines(lines)        # every log line that is one JSON object
    text, n = MC.mask_text(line)              # every number in the NQ level band on the tick grid -> "<level>"
    obj, n = MC.mask_obj(verdict)             # the same inside a parsed verdict (keys and values)
    MC.levels_in(text)                        # how many such numbers remain (the re-scan before a push or a collect)
    MC.summary(verdicts, exit_code)           # the scalars a watcher line names: exit, preflight, holds, verdict
    MC.mask_strings(doc)                      # every string (and key) of a document masked; its numbers kept

**The text guard.** The licence guard (`extended.price_levels`) scans CSV tables; a check ships text. Every number
in the text whose absolute value lies in `price_levels.BAND` and sits on its tick grid (`TICK`, within `GRID_TOL`:
the guard's own `level` test, cell by cell) is replaced by `LEVEL` before anything is pushed; the shipped text is
then re-scanned (`levels_in`) and a push or a collect is refused if one remains. Every whole number from the band's
low end to its high end is on the grid, so a count in that span is masked too: a check's verdict is its `holds`, not
its counts. Numbers glued to a letter or digit before them (an identifier, a hex hash) are not numbers here; nor is
a whole number that runs on into a hex token (`HEX_TOKEN`: at least seven lower-case hex characters, one a letter, up
to the token's end -- a sha, a commit, a sub-hash a check prints, Q-265 m-5), so `sha256 12345abcdef0` ships intact
while `15000.25pts` and `17500 points` are masked.

**Not covered** (said, so the guard is not over-trusted): a level written in another scale (a ratio, a percentage,
thousands separators, an exponent); a level recoverable from two numbers on different lines. The checks this route
runs print counts, hashes and verdicts only (their docstrings: "counts only, no value").

Light: the standard library and `extended.price_levels`' constants.
"""
from __future__ import annotations

import json
import math
import re
from typing import Any

from extended.price_levels import BAND, GRID_TOL, TICK

#: a check run is a command starting with this (`extended.mac_assignments`)
CHECK_PREFIX = "python identity/"
#: what a masked number becomes
LEVEL = "<level>"
#: the log lines a check ships (after its host line), and the verdict lines kept
CHECK_TAIL = 60
VERDICTS_MAX = 20
#: a verdict whose JSON is longer than this ships only its top-level scalars (`shrink`)
VERDICT_CHARS = 20000

NUMBER = re.compile(r"(?<![A-Za-z0-9_.])\d+(?:\.\d+)?(?![0-9])")
#: a hex token from a number's start (Q-265 m-5): a whole number running on into one is a hash, not a number
HEX_TOKEN = re.compile(r"[0-9a-f]{7,}(?![A-Za-z0-9_])")


def is_level(x: float) -> bool:
    """The guard's `level` test for one number: in the band, on the tick grid."""
    if not math.isfinite(x):
        return False
    a = abs(x)
    if not (BAND[0] <= a <= BAND[1]):
        return False
    q = a / TICK
    return abs(q - round(q)) <= GRID_TOL


def _hash_head(text: str, m: re.Match) -> bool:
    """True when the whole number `m` starts a hex token (`HEX_TOKEN`, with a letter in it): a hash, not a number."""
    if "." in m.group(0):
        return False
    h = HEX_TOKEN.match(text, m.start())
    return h is not None and any(c in "abcdef" for c in h.group(0))


def _numbers(text: str):
    for m in NUMBER.finditer(text):
        if _hash_head(text, m):
            continue
        try:
            v = float(m.group(0))
        except ValueError:                                   # pragma: no cover -- the pattern is a number
            continue
        if is_level(v):
            yield m


def mask_text(text: str) -> tuple[str, int]:
    """`text` with every level-like number replaced by `LEVEL`, and how many."""
    hits = list(_numbers(text))
    for m in reversed(hits):
        text = text[:m.start()] + LEVEL + text[m.end():]
    return text, len(hits)


def levels_in(text: str) -> int:
    """How many level-like numbers `text` holds (0: the guard passes)."""
    return sum(1 for _ in _numbers(text))


def mask_obj(o: Any) -> tuple[Any, int]:
    """`o` (parsed JSON) with every level-like number -- a value, or inside a string or a key -- masked; and how many."""
    if isinstance(o, bool) or o is None:
        return o, 0
    if isinstance(o, (int, float)):
        return (LEVEL, 1) if is_level(float(o)) else (o, 0)
    if isinstance(o, str):
        return mask_text(o)
    if isinstance(o, dict):
        out, n = {}, 0
        for k, v in o.items():
            k2, a = mask_text(str(k))
            v2, b = mask_obj(v)
            out[k2] = v2
            n += a + b
        return out, n
    if isinstance(o, (list, tuple)):
        out_l, n = [], 0
        for v in o:
            v2, b = mask_obj(v)
            out_l.append(v2)
            n += b
        return out_l, n
    return mask_text(str(o))


def mask_strings(o: Any) -> tuple[Any, int]:
    """`o` (parsed JSON) with the text guard run over every string and key, its numbers kept as they are (Q-265 m-2:
    the pushed status, whose numbers are the agent's own -- a pid, memory, counts -- and whose texts may quote a log).
    """
    if isinstance(o, str):
        return mask_text(o)
    if isinstance(o, dict):
        out, n = {}, 0
        for k, v in o.items():
            k2, a = mask_text(str(k))
            v2, b = mask_strings(v)
            out[k2] = v2
            n += a + b
        return out, n
    if isinstance(o, (list, tuple)):
        out_l, n = [], 0
        for v in o:
            v2, b = mask_strings(v)
            out_l.append(v2)
            n += b
        return out_l, n
    return o, 0


def verdict_lines(lines) -> list[dict]:
    """Every line that is one JSON object (a check's verdict or pre-flight line), parsed, in order."""
    out = []
    for line in lines:
        s = line.strip()
        if not (s.startswith("{") and s.endswith("}")):
            continue
        try:
            v = json.loads(s)
        except ValueError:
            continue
        if isinstance(v, dict):
            out.append(v)
    return out


def shrink(v: dict) -> dict:
    """`v`, or -- when its JSON is over `VERDICT_CHARS` -- its top-level scalars, its keys and `truncated`."""
    if len(json.dumps(v, sort_keys=True, default=str)) <= VERDICT_CHARS:
        return v
    keep = {k: x for k, x in v.items() if isinstance(x, (str, int, float, bool)) or x is None}
    keep = {k: (x[:500] if isinstance(x, str) else x) for k, x in keep.items()}
    return {**keep, "truncated": True, "keys": sorted(map(str, v))}


def summary(verdicts: list[dict], exit_code: int | None, ledger_lines: int = 0) -> dict:
    """The scalars a watcher line names: the exit, and the last verdict line's `preflight` (Q-265 m-4: a check run
    with `--preflight` reads no bar and says only that it could run), `holds` and `verdict` (when scalars)."""
    last = verdicts[-1] if verdicts else {}
    pick = {k: last.get(k) for k in ("preflight", "holds", "verdict", "identity", "check")
            if isinstance(last.get(k), (str, int, float, bool))}
    out = {"exit": exit_code, "verdict_lines": len(verdicts), **pick}
    if ledger_lines:                    # Q-268 m-7: only when the run wrote some, so a run without one is as before
        out["ledger_lines"] = ledger_lines
    return out


def summary_words(s: dict) -> str:
    """One short phrase for a watcher line; a preflight is named as one, never read as the check holding."""
    parts = [f"exit {s.get('exit')}"]
    if "preflight" in s:
        parts.append(f"PREFLIGHT ONLY ({s['preflight']}), not the check's verdict")
    for k in ("holds", "verdict"):
        if k in s:
            parts.append(f"{k} {s[k]}")
    if s.get("ledger_lines"):
        parts.append(f"READ LEDGER: {s['ledger_lines']} line(s) written on the Mac, not on master -- bring them home "
                     "(the record's check.ledger_lines)")
    return ", ".join(parts)


__all__ = ["CHECK_PREFIX", "LEVEL", "CHECK_TAIL", "VERDICTS_MAX", "is_level", "mask_text", "mask_obj", "mask_strings",
           "levels_in",
           "verdict_lines", "shrink", "summary", "summary_words"]
