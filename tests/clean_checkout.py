"""Q-239's test helper: a simulated clean checkout made as `scripts/run_clean.py` makes one -- a linked worktree
(`git worktree add --detach`) of a throwaway repository at `<runs>/<name>`, with run_clean's stamp
(`extended.clean_stamp.write_stamp`) for a run id -- so a test of anything behind `extended.results.clean_run_problem`
runs against the real guard, never a stub. Light: no engine, no numpy; git only.
"""
from __future__ import annotations

import subprocess
from pathlib import Path
from typing import Mapping

from extended import clean_stamp as CS


def git(cwd: Path, *args: str) -> str:
    r = subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True)
    assert r.returncode == 0, (args, r.stderr)
    return r.stdout.strip()


def base_repo(path: Path, files: Mapping[str, bytes]) -> Path:
    """A throwaway repository at `path` holding `files` (relative path -> bytes), committed once."""
    path.mkdir(parents=True)
    git(path, "init", "-q")
    for k, v in (("user.email", "t@example.invalid"), ("user.name", "t"), ("core.autocrlf", "false"),
                 ("commit.gpgsign", "false")):
        git(path, "config", k, v)
    for rel, data in files.items():
        p = path / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(data)
    git(path, "add", "-A")
    git(path, "commit", "-q", "--no-verify", "-m", "base")
    return path


def make(runs: Path, name: str, files: Mapping[str, bytes] | None = None, *, run_id: str | None = None,
         stamp: bool = True) -> Path:
    """`<runs>/<name>`: a linked worktree of a new repository `<runs>/../<name>.base` holding `files` (default one
    code file), detached at its commit, stamped for `run_id` (default `<name>@test`) unless `stamp` is False."""
    runs.mkdir(parents=True, exist_ok=True)
    base = base_repo(runs.parent / f"{name}.base", files if files is not None else {"code.py": b"x = 1\n"})
    wt = runs / name
    git(base, "worktree", "add", "-q", "--detach", str(wt), "HEAD")
    if stamp:
        CS.write_stamp(wt, name=name, run_id=run_id or run_id_for(name))
    return wt


def run_id_for(name: str) -> str:
    return f"{name}@test"


def env_for(name: str, run_id: str | None = None) -> dict[str, str]:
    """The environment run_clean gives the command of the run `name`."""
    return {"S2X_CLEAN_RUN": name, "S2X_RUN_ID": run_id or run_id_for(name)}
