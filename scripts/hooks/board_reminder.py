"""UserPromptSubmit and Stop hook: remind -- never block -- when a turn changed files but not the board (E-457 (3)).

The operator's rule (2026-12-20, record as you go): every finished step updates `ROADMAP.md` in the same commit, and
every rule, decision or preference the operator states goes to `docs/OPERATOR_COMMENTS.md` before the reply. This hook
makes a lapse visible at the end of the turn in which it happens.

**How.** One script, two events (read from the payload's `hook_event_name`):

  * **UserPromptSubmit** -- the turn starts: record HEAD and a content hash of every changed or untracked path git
    reports (ignored files excepted) in `.git/board_reminder.json`. If the previous turn left a reminder pending, hand it
    to Claude as `additionalContext` and clear it.
  * **Stop** -- the turn ends: the paths changed this turn are those whose hash differs from the snapshot, those new
    since it, and those touched by commits made since it. If any changed and `ROADMAP.md` is not among them, show the
    reminder to the user (`systemMessage`) and leave it pending for the next turn's context. Nothing else happens.

The state lives under `.git/` (never in the work tree, which the pre-commit hook's tests read). Exit 0 always; any
unexpected input or git failure fails open, silently.
"""
from __future__ import annotations

import hashlib
import json
import subprocess
import sys
from pathlib import Path

BOARD = "ROADMAP.md"
COMMENTS = "docs/OPERATOR_COMMENTS.md"
STATE = "board_reminder.json"
PENDING = "board_reminder_pending.txt"


def _git(root: Path, *args: str) -> str:
    return subprocess.run(["git", "-C", str(root), *args], capture_output=True, text=True, encoding="utf-8",
                          errors="replace", timeout=30, check=True).stdout


def _root(payload: dict) -> Path | None:
    cwd = payload.get("cwd") or "."
    try:
        return Path(_git(Path(cwd), "rev-parse", "--show-toplevel").strip())
    except Exception:
        return None


def _gitdir(root: Path) -> Path:
    return Path(_git(root, "rev-parse", "--absolute-git-dir").strip())


def _dirty(root: Path) -> dict[str, str]:
    """Every changed or untracked path (ignored excepted) with a hash of its current bytes ('' if gone)."""
    out = _git(root, "status", "--porcelain=v1", "-z", "--untracked-files=all")
    paths, parts, i = {}, out.split("\0"), 0
    while i < len(parts):
        entry = parts[i]
        i += 1
        if len(entry) < 4:
            continue
        status, path = entry[:2], entry[3:]
        if status[0] in "RC":
            i += 1  # the rename's source path follows
        f = root / path
        paths[path] = hashlib.sha1(f.read_bytes()).hexdigest() if f.is_file() else ""
    return paths


def changed_this_turn(root: Path, snap: dict) -> set[str]:
    now = _dirty(root)
    changed = {p for p, h in now.items() if snap.get("dirty", {}).get(p) != h}
    changed |= {p for p in snap.get("dirty", {}) if p not in now}
    head = _git(root, "rev-parse", "HEAD").strip()
    if snap.get("head") and snap["head"] != head:
        changed |= set(filter(None, _git(root, "diff", "--name-only", snap["head"], head).splitlines()))
    return changed


def reminder(changed: set[str]) -> str | None:
    if not changed or BOARD in changed:
        return None
    shown = ", ".join(sorted(changed)[:5]) + (" ..." if len(changed) > 5 else "")
    log = "" if COMMENTS in changed else f" and {COMMENTS}"
    return (f"Board reminder (E-457): this turn changed {len(changed)} file(s) ({shown}) but not {BOARD}{log}. "
            f"If a step finished, update {BOARD} in the same commit; if the operator stated a rule, decision or "
            f"preference, log it in {COMMENTS}.")


def main() -> int:
    try:
        payload = json.loads(sys.stdin.read() or "{}")
        root = _root(payload)
        if root is None:
            return 0
        gitdir = _gitdir(root)
        state, pending = gitdir / STATE, gitdir / PENDING
        event = payload.get("hook_event_name")
        if event == "UserPromptSubmit":
            if pending.is_file():
                text = pending.read_text(encoding="utf-8")
                pending.unlink()
                print(json.dumps({"hookSpecificOutput": {"hookEventName": "UserPromptSubmit",
                                                         "additionalContext": "Last turn: " + text}}))
            snap = {"head": _git(root, "rev-parse", "HEAD").strip(), "dirty": _dirty(root)}
            state.write_text(json.dumps(snap), encoding="utf-8")
        elif event == "Stop" and state.is_file():
            text = reminder(changed_this_turn(root, json.loads(state.read_text(encoding="utf-8"))))
            if text:
                pending.write_text(text, encoding="utf-8")
                print(json.dumps({"systemMessage": text}))
    except Exception:
        return 0
    return 0


if __name__ == "__main__":
    sys.exit(main())
