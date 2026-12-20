"""The board reminder (E-457 (3); `scripts/hooks/board_reminder.py`): a turn that changes files but not ROADMAP.md gets a
reminder at its end and in the next turn's context; a turn that updates the board, or changes nothing, gets none; bad
input fails open. Everything runs on a temporary git repository, never this one.
"""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import pytest

pytestmark = pytest.mark.records  # names a records file (scripts/records_scan.py)

HOOK = Path(__file__).resolve().parent.parent / "scripts" / "hooks" / "board_reminder.py"


def _git(repo: Path, *args: str) -> None:
    subprocess.run(["git", "-C", str(repo), *args], check=True, capture_output=True)


@pytest.fixture()
def repo(tmp_path: Path) -> Path:
    _git(tmp_path, "init", "-q")
    _git(tmp_path, "config", "user.email", "t@example.invalid")
    _git(tmp_path, "config", "user.name", "t")
    (tmp_path / "ROADMAP.md").write_text("board\n")
    (tmp_path / "code.py").write_text("x = 1\n")
    _git(tmp_path, "add", ".")
    _git(tmp_path, "commit", "-qm", "init")
    return tmp_path


def run(repo: Path, event: str) -> dict | None:
    proc = subprocess.run([sys.executable, str(HOOK)], input=json.dumps({"hook_event_name": event, "cwd": str(repo)}),
                          capture_output=True, text=True, timeout=60)
    assert proc.returncode == 0
    return json.loads(proc.stdout) if proc.stdout.strip() else None


def test_a_code_change_without_the_board_is_reminded_then_handed_to_the_next_turn(repo):
    assert run(repo, "UserPromptSubmit") is None
    (repo / "code.py").write_text("x = 2\n")
    out = run(repo, "Stop")
    assert out and "code.py" in out["systemMessage"] and "ROADMAP.md" in out["systemMessage"]
    nxt = run(repo, "UserPromptSubmit")
    assert nxt and "Board reminder" in nxt["hookSpecificOutput"]["additionalContext"]
    assert run(repo, "Stop") is None  # nothing changed since: the pending reminder was spent


def test_a_turn_that_updates_the_board_is_silent(repo):
    run(repo, "UserPromptSubmit")
    (repo / "code.py").write_text("x = 3\n")
    (repo / "ROADMAP.md").write_text("board, updated\n")
    assert run(repo, "Stop") is None


def test_a_file_committed_within_the_turn_counts(repo):
    run(repo, "UserPromptSubmit")
    (repo / "new.txt").write_text("n\n")
    _git(repo, "add", "new.txt")
    _git(repo, "commit", "-qm", "c")
    out = run(repo, "Stop")
    assert out and "new.txt" in out["systemMessage"]


def test_a_quiet_turn_and_bad_input_are_silent(repo):
    run(repo, "UserPromptSubmit")
    assert run(repo, "Stop") is None
    proc = subprocess.run([sys.executable, str(HOOK)], input="not json", capture_output=True, text=True, timeout=60)
    assert proc.returncode == 0 and not proc.stdout.strip()
