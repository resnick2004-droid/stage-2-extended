"""The Mac run agent (Q-229, E-298 (4)): one assigned heavy run per wake on the operator's Mac, its result files put on
a branch `mac/<run>` for the lead to collect -- never a record, never a merge, never an order.

    python scripts/mac_agent.py              # one wake: at most one run, then exit (by hand, or the launchd timer)
    python scripts/mac_agent.py --status     # the lock, the markers and the next assignment; changes nothing
    python scripts/mac_agent.py --plist      # the launchd timer's plist for this tree, on stdout

Started by the operator in their own clone (`~/stage2x/stage-2-extended`), or every `INTERVAL_S` seconds by the
launchd timer `--plist` prints. Each wake:

(a) `git fetch origin`, then reads `config/mac_assignments.json` **from `origin/master`** (`git show`), never a local
    copy; the schema (`extended.mac_assignments`) refuses the whole file on any problem, and nothing runs.
(b) Skips every run already done -- its branch `mac/<run>` is on origin, or a local done-marker -- and every run that
    failed (a failure marker). While a failure is not acknowledged in the file (`failures_acknowledged`), it starts
    nothing new (exit 6): the lead decides (the failure protocol). A run whose branch was made but not pushed (the
    network failed) is finished first: the guard again, then the push.
(c) Takes the Mac's own `run.lock` through `scripts/run_clean.py --hours --mem-gb --task`, after a look of its own: a
    lock that is held (exit 3), or memory that is short or cannot be read (exit 4), means it does nothing and exits --
    it never steals or breaks a lock. A checkout or log of the run left from an earlier wake with no marker (an
    interrupted run) is a failure: it is never re-run by itself.
(d) Runs the assignment's exact command through `run_clean.py --commit <sha>`: a clean, detached checkout at the named
    commit, one BLAS thread, watched to its exit (the log beside the checkout, `<RUNS_DIR>/<run>.log`). "python" is
    this agent's own interpreter (the venv's).
(e) On exit 0 it checks that the checkout changed exactly the assignment's outputs and their manifests, each manifest
    at the commit and clean, each CSV matching its manifest's sha256; builds, in a temporary index (no hook: no code
    is committed and no commit is made on a branch of the tree), a commit holding only those files, the run's log
    (`run.log`) and a record (`run.json`: the assignment as read, the host, the exit, each file's sha256); runs **the
    price-level guard** (`extended.price_levels.check_tree` on that index, the pre-commit hook's own mode, with
    origin/master's allow-list) on exactly those files, **before any push**; if it refuses, nothing is pushed and the
    run is marked failed, loudly. Then it pushes that one branch, `refs/heads/mac/<run>`, and nothing else -- never
    master, never a `wt/` branch (`push` refuses any other ref).
(f) On a non-zero exit it pushes nothing and writes a failure marker with the log's tail; that assignment is never
    re-run by the agent.
(g) One run per wake, then exit.

**Reporting its own state (the operator, 2026-12-01: a run died silently and no one knew for hours).** Plain
Python under launchd: no model session is used on the Mac.

(h) **The heartbeat.** At every wake, and every `HEARTBEAT_S` seconds from a thread during a run, a small status JSON
    (`status_doc`: host, UTC time, state idle / running / failed / blocked, the run's name, its log's last
    `STATUS_TAIL` lines and size, free memory and the run's process-tree RSS, the lock's content) is written to
    `<state>/status.json` and pushed as the one file of a parentless commit to `refs/heads/mac/status`
    (`push_status`: force-with-lease on that ref alone -- it carries no result; every other push is `push`'s, never
    forced). Its text is scrubbed first (`scrub`: the home folder, a user name, an e-mail, every integer of five or
    more digits); a push that fails is said and never stops the wake.
(i) **Its own dead run.** At a wake, before anything else, a run lock held by this host's agent whose recorded pid is not
    alive and whose log has not grown for `DEAD_LOG_S` seconds (`dead_own_run`) is a run that died: read-only
    diagnostics (`diagnose`: the log's tail, `log show` for the run's window, the newest DiagnosticReports, `pmset -g
    log`'s sleep and wake lines, `last -10`, `sysctl hw.memsize`, `memory_pressure`; each with a time limit, a missing
    tool noted) go to `<state>/<run>.diag.txt`; the failure marker is written (reason "died without EXIT"), so the run
    is never re-run until the lead acknowledges it; the lock is released through `run_lock` with the reason recorded
    in `<state>/lock-releases.jsonl`; the status is pushed `failed` with the diagnostics. A lock held by another
    holder, by a live pid, or with a growing log is never touched.
(j) **Run memory.** During a run the status thread samples, every `SAMPLE_S` seconds, the run's process-tree RSS
    (`ps`, `tree_rss_kb`) and the free memory; the peak and the low go into the status and the done or failed marker.
(k) **Self-update.** At a wake with the lock free and the agent's tree on `master` and clean (tracked files): `git pull
    --ff-only origin master` before the assignments are read; a dirty tree, another branch or a pull that is not a
    fast-forward is refused (status `blocked`, nothing started). When the pull changes `scripts/` or `extended/`, the
    new code runs from the next wake. Never while the lock is held.

The lead's side of (h) to (j) is `scripts/mac_watch.py`.

**A guard refusal re-checked (Q-243).** A run whose files the price-level guard refused is a failure like any other:
never re-run. When the guard itself is fixed on master, its files need not be recomputed:

(l) **The recheck.** For a run the lead lists in the assignment file's `guard_recheck` (which the schema accepts only
    for a run in `failures_acknowledged`), at a wake with nothing blocking, the agent -- never by itself, only for a run
    so listed, at most once for each origin/master commit -- re-checks the files the run already computed, in its
    checkout `<RUNS_DIR>/<run>` (`recheck`): its failure marker must say the guard refused it (no other failure is ever
    re-checked) at the assignment's commit; its log must end `EXIT 0`; the checkout must have changed exactly the
    assignment's outputs and their manifests, each at the commit and clean, each CSV matching its manifest's sha256
    (`file_problems`, as at the first publish) and, when the failure marker recorded the files' and the log's
    sha256 (every marker written from Q-243 on), matching those too; and no output or manifest may have been modified
    after the log's last line (`EXIT 0`) was written (its modification time: the one binding a marker written before
    Q-243, such as p6's, which recorded no sha256), and the log no later than the failure marker's `when` (to its
    second, with a second's allowance) -- a residual: modification times and the marker can be forged together. The
    recheck runs only on a wake whose guard code -- `RECHECK_CODE` in this tree, working copy included -- equals
    origin/master's (`git diff`), which the self-update gives on a wake the lock is free; otherwise it waits, said,
    without spending its try. Then the guard runs again with origin/master's allow-list and reviewed pair list, and
    only if it passes is the commit made and pushed, as in (e), its record (`run.json`) naming the recheck: `finished`
    is the computation's end (the log's `EXIT 0` write time) and `guard_recheck.rechecked` the recheck's time.
    Nothing is recomputed and no run command starts. The outcome is kept in `<state>/<run>.recheck` (with the
    origin/master commit it was made at); a refused recheck is said loudly and not tried again until origin/master
    moves (a new guard, allow-list or pair list). The failure marker is kept as the record of the first refusal.
    Every status (h) carries `rechecks` (Q-262, `recheck_status`): for each run in `guard_recheck`, its marker as held
    here -- the origin/master commit `at`, the outcome passed / refused / waiting, and for a refusal its reason (the
    guard's: its REFUSED lines, names and a share only, capped) -- so the lead sees each refusal at each master.

**Large files (Q-258): GitHub refuses any file over 100 MB (GH001).**

(m) **Compressed on the branch.** Each output CSV is committed as `results/<file>.csv.gz` (`extended.mac_transport`:
    gzip level `GZ_LEVEL`, mtime 0, no name), its manifest unchanged (the raw CSV's sha256). The guard (e) still scans
    the raw CSVs, exactly as before, in an index of the raw files built before the commit's own; the commit's index
    holds the manifests, the compressed files, the log and the record. `run.json` records, for each output, the raw
    sha256 and size and the compressed sha256 and size (`compressed`) and the form (`gzip`); each compressed file is
    read back before the commit and must give the raw bytes the guard scanned. A compressed file over
    `GZ_LIMIT_BYTES` is refused with its reason and never pushed (a failure marker, or for a re-checked run its recheck
    marker; the files' and the log's sha256 recorded).
(n) **An unpushed branch.** A local `refs/heads/mac/<run>` that origin does not have -- its push failed (the network,
    or GitHub's size refusal) -- is taken up at the next wake, before any recheck or new run, for a run with no failure
    marker, or for a re-checked run whose recheck marker says its push failed (the lead still listing it in
    `guard_recheck`): in the compressed form, the guard again on the decompressed CSVs (each checked against the
    record's sha256), then the push of the same commit; in the plain form an agent before Q-258 made, **rebuilt**
    from its own blobs (each checked against the record's and the manifests' sha256), compressed, the guard again,
    the record naming the commit it was rebuilt from, the ref moved from that commit to the new one only (a
    compare-and-swap), then pushed. **A ref origin has is never altered** (it is marked done). Any other content is
    refused. A wake whose lock is free updates the agent first (k), so a fix reaches an agent stuck on a push.
(o) **Kept awake (Q-250).** `caffeinate -s -w <agent's pid>` is held from before a run starts to after its push (and
    around a recheck's or an unpushed branch's push), and `caffeinate -s -w <run_clean's pid>` for the run's own
    process, so a run that outlives its agent is still covered; each ends with the process it waits on. Off macOS,
    or with no `caffeinate`, it is said and the run goes on.

**A supplied input rebuilt; a check run (Q-265).**

(p) **The supply.** An assignment's `supply` (e.g. `["results/s1_range.csv"]`, keys of `extended.mac_supply.SUPPLY`)
    goes to `run_clean.py` as `--build-supply` (its item 8): each file, and each file it needs, is rebuilt in the
    run's checkout on this Mac's own bars before the command, its builder run under the file's declared line
    convention (`scripts/run_with_linesep.py`: the pinned files' CRLF, written so, never converted), and the command
    runs only when every rebuilt file's raw sha256 is its pin and its manifest and verifier pass. A refusal ends the log `EXIT 8` with `SUPPLY REFUSED:`
    lines (hashes only), and is a failure marked like any other, its reason those lines -- in the status, so the lead
    sees it. A rebuilt file is git-ignored: never in `git status`, so never among a run's files; and before any commit
    the agent refuses (`AgentRefused`) a branch holding a supplied file in any form (`mac_supply.touches_supply`).
    The record (`run.json`) carries each rebuilt file's sha256 (from the supply record), never a byte of it.
(q) **A check run** (`outputs: []`, a `python identity/...` command; `extended.mac_checks`). Exit 0: the checkout
    must have changed no file (`file_problems`: a check writes none); the branch `mac/<run>` then holds two files
    only -- `run.log`, the log's host line and its last `CHECK_TAIL` lines, and `run.json`, the record with `check`:
    its JSON verdict lines (the last `VERDICTS_MAX`, each `shrink`-ed) and a `summary` (exit, holds, verdict). Both
    are scrubbed (`scrub`) and put through **the text guard** (`mask_text` / `mask_obj`: every number in the NQ level
    band on the tick grid masked), re-scanned (`levels_in`; one left refuses the push), and the price-level guard runs
    on the index as for any run. A non-zero exit is a failure like any run's (nothing pushed, never re-run, blocking
    until acknowledged), its reason carrying the last verdict line, masked. The status's log tail (h) is masked the
    same way for every run.

**Its own pinned packages (Q-269): no manual step on the Mac.**

(r) **Provisioned.** At a wake whose run lock is free, after the self-update (k) and before anything else of the wake
    (`provision`): the package file `PACKAGES_REL` (`config/mac_packages.txt`, a pip requirements file in
    `--require-hashes` form) is read **from origin/master** (`git show`, never a local copy), and refused whole, before
    pip is called, unless it is plain printable ASCII with no byte-order mark and no PEP 263 `coding` declaration
    (Q-269 B-1: pip decodes by those) and every logical line is a comment or `name==version` with its
    `--hash=sha256:<64 hex>` digests and nothing else (`parse_packages`: no option, URL, extra, marker or variable).
    Each pinned package is compared with `importlib.metadata.version` in the agent's own interpreter
    (`installed_version`). When one is missing or differs -- or an earlier install was left `failed` or `installing`
    (interrupted), whose pins are then installed again with `--force-reinstall` whatever version reads (m-3) -- pip is
    given **only the judged pins re-made** (`render_pins`: one ASCII line `name==version --hash=...` a pin to install,
    in `<state>/tmp/`, never the file's own bytes), and runs once, **under the agent's own take of the run lock** (job
    `PROVISION_JOB`, released after the check that follows; m-2): `<its python> -I -m pip install --no-deps
    --only-binary=:all: --require-hashes --no-input --disable-pip-version-check --index-url <PyPI, pip's default>
    [--force-reinstall] -r <that copy>` in `<state>/tmp/`, under `PIP_TIMEOUT_S` (`run_pip`: on macOS only; Python
    isolated, every `PIP_*` and `PYTHON*` variable dropped and `PIP_CONFIG_FILE` the null device, so no configuration
    names another index; m-1) -- then every package is checked again. pip's own pid is recorded in that lock and the
    marker as soon as it runs (n-1). A provisioning lock left by a wake that died inside pip is released at the next
    wake (one wake runs at a time) and recorded in `lock-releases.jsonl` -- only when its job is `PROVISION_JOB` (a
    name the schema refuses for a run), its task `PROVISION_TASK`, its holder this agent, and its pid not alive: a pip
    that outlived its wake keeps it held (n-1).
    The outcome (satisfied / installed / failed / refused, `installing` while pip runs, the machine
    (`platform.machine()`), the packages short, pip's exit and the tail of its output) is the marker
    `<state>/packages.json`, carried by every status (h) as `packages`, which the watch reports
    (`scripts/mac_watch.py`). It is never retried on the same wake; the next lock-free wake tries again. Nothing
    outside the file is installed (`--no-deps`), no other package is upgraded or removed, and no index but PyPI's.
(s) **A run refused while the packages are short.** Before any run starts (`start`, after the lock and the memory
    look), `packages_short` checks again: the packages not checked on this wake, a refused file, a failed install on
    this wake, or a pinned package missing or at another version -- the run is not started (exit 7, status `blocked`
    with the reason), and no failure marker is written: it starts at a later wake once the packages are there. A
    recheck (l) or an unpushed branch (n) runs nothing and is not held by it.

It writes no record and no result into the tree it runs from (its markers live in `<RUNS_DIR>/mac-agent/`), reads no
data but what the run reads, and calls no broker or firm. `STOP` in its state folder makes every wake exit at once.

Exit codes: 0 done or nothing to do (a recheck pushed included); 2 the file refused, git failed, a commit not on
origin, a push failed (retried next wake); 3 the lock held (or another agent running); 4 memory short or unreadable;
5 a failure marked now, or a recheck refused; 6 blocked by an unacknowledged failure; 7 a run refused while the pinned
packages are short (s). A refused self-update is 2.
"""
from __future__ import annotations

import argparse
import contextlib
import getpass
import hashlib
import io
import json
import os
import platform as PF
import plistlib
import re
import shutil
import socket
import subprocess
import sys
import threading
import time
from collections import deque
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Callable, Iterator

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
for _p in (str(ROOT), str(HERE)):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import run_lock as RL  # noqa: E402

from extended import RUNS_DIR  # noqa: E402
from extended import mac_assignments as MA  # noqa: E402
from extended import mac_checks as MC  # noqa: E402  (Q-265: a check run's text guard)
from extended import mac_supply as MS  # noqa: E402  (Q-265: the supply rebuilt in the checkout)
from extended import mac_transport as MT  # noqa: E402

REMOTE = "origin"
#: the only refs the agent ever pushes
MAC_REF = re.compile(r"refs/heads/mac/" + MA.NAME.pattern)
STATE_NAME = "mac-agent"
LABEL = "com.stage2x.mac-agent"
INTERVAL_S = 1800
TAIL = 60
RECORD, LOG = "run.json", "run.log"
#: the read ledger a clean run's identity read appends to, and its line's keys (Q-268 m-7; equal to
#: `extended.reader.LEDGER_REL` and `LEDGER_KEYS`, a test holds them so; the reader is not imported here)
LEDGER_REL = "results/read_ledger.jsonl"
LEDGER_KEYS = ("ledger", "when", "who", "what", "dates", "declaration", "purpose", "repeat")
OK, BAD, HELD, MEMORY, FAILED, BLOCKED, PACKAGES = 0, 2, 3, 4, 5, 6, 7
#: the identity a `mac/<run>` commit is made under (no personal detail)
IDENT = {"GIT_AUTHOR_NAME": "stage2x mac agent", "GIT_AUTHOR_EMAIL": "mac-agent@localhost.invalid",
         "GIT_COMMITTER_NAME": "stage2x mac agent", "GIT_COMMITTER_EMAIL": "mac-agent@localhost.invalid"}
LOCK_REFUSED = "REFUSED: the run lock was not taken"
#: the failure reason a guard refusal is marked with: the only failure a recheck (l) may re-check
GUARD_REFUSED = "the price-level guard refused the run's files: "

#: the heartbeat (the Mac self-report): its branch and file, its cadence, its size
STATUS_REF = "refs/heads/mac/status"
STATUS_FILE = "status.json"
HEARTBEAT_S = 1200          # a status push every 20 minutes during a run
SAMPLE_S = 30               # a memory sample every 30 seconds during a run
STATUS_TAIL = 40            # the log lines a status or a diagnosis carries
DIAG_LINES = 60             # each diagnostic command's output, at most
DEAD_LOG_S = 600            # a log unchanged this long, its pid dead: the run died
STATES = ("idle", "running", "failed", "blocked")
#: a pull that changes these paths changes the agent itself: its new code runs from the next wake
AGENT_CODE = ("scripts/", "extended/")
#: the code a recheck (l) judges with: it runs only when these equal origin/master's in the agent's tree
RECHECK_CODE = ("extended/price_levels.py", "scripts/mac_agent.py", "extended/mac_assignments.py",
                "extended/mac_transport.py")
#: Q-262: the recheck outcomes in the status -- the guard's REFUSED lines at most, each line's and a reason's length
RECHECK_FINDINGS = 8
RECHECK_TEXT = 200
#: the marker's outcome -> the status's: passed (the guard passed), refused, or waiting (no marker: not yet tried)
RECHECK_OUTCOMES = {"pushed": "passed", "push failed": "passed", "refused": "refused"}
_DECIMAL = re.compile(r"\d+\.\d+")
#: (p) run_clean's exit and log line for a supply refused before the command (its SUPPLY_REFUSED, SUPPLY_REFUSED_LINE)
SUPPLY_REFUSED = 8
SUPPLY_REFUSED_LINE = "SUPPLY REFUSED:"
#: (q) the failure reason of a check run whose shipped text the text guard refused
CHECK_GUARD_REFUSED = "the check's text guard refused what it would ship: "
#: the failure reason of a compressed file over the limit (m)
TOO_LARGE = "a compressed output is over the push limit: "
#: (o) the keep-awake command: no system sleep while the process `pid` lives
CAFFEINATE = "/usr/bin/caffeinate"
#: (r) the agent's own pinned packages: the file (read from origin/master), pip's time limit, its index (pip's default,
#: named so that no configuration file can replace it), the marker of the last outcome
PACKAGES_REL = "config/mac_packages.txt"
PIP_TIMEOUT_S = 900
PYPI_INDEX = "https://pypi.org/simple/"
PACKAGES_MARKER = "packages.json"
PIP_TAIL = 15
#: (r), Q-269 m-2: the run lock's job while pip runs (the agent's own take, released after the check that follows)
PROVISION_JOB = MA.PROVISION_JOB          # "mac-provision", a name no run may take (the schema, n-1)
PROVISION_TASK = "Q-269"                  # the task the provisioning lock carries (n-1: checked before a release)
#: Q-269 B-1: what pip would decode a requirements file by before UTF-8 -- a byte-order mark, or a PEP 263 declaration
#: (pip's `coding[:=]`); the agent refuses a file holding either, or any byte that is not printable ASCII
_BOMS = (b"\xef\xbb\xbf", b"\xff\xfe", b"\xfe\xff")
_CODING = re.compile(rb"coding[:=]", re.IGNORECASE)
_NOT_ASCII = re.compile(rb"[^\t\n\r\x20-\x7e]")
#: a requirement line as the agent accepts it: `name==version`, then one or more sha256 digests, nothing else
_REQ = re.compile(r"([A-Za-z0-9](?:[A-Za-z0-9._-]*[A-Za-z0-9])?)==([0-9][A-Za-z0-9.+!]*)"
                  r"((?:[ \t]+--hash=sha256:[0-9a-f]{64})+)")
_HASH = re.compile(r"--hash=sha256:([0-9a-f]{64})")


class PackageFileError(ValueError):
    """The package file is refused (r); `problems` lists every reason. pip is never called on it."""

    def __init__(self, problems: list[str]):
        self.problems = list(problems)
        super().__init__("; ".join(self.problems))


def canonical(name: str) -> str:
    """A distribution's name as pip and importlib.metadata compare it (PEP 503)."""
    return re.sub(r"[-_.]+", "-", name).lower()


def parse_packages(data: bytes | str) -> dict[str, tuple[str, tuple[str, ...]]]:
    """(r) The package file's pins, {canonical name: (version, its sha256 digests)}, or PackageFileError with every
    problem. The file must be plain printable ASCII (tabs and line ends aside) with no byte-order mark and no PEP 263
    `coding` declaration anywhere (Q-269 B-1: pip decodes by those, so the agent's reading and pip's could differ; text
    given as `str` is judged as its UTF-8 bytes). Accepted then: blank lines, `#` comment lines, and `name==version
    --hash=sha256:<64 hex> [...]` with pip's line continuation (a trailing backslash); anything else -- an option
    (`--index-url`, `-r`, `-e`, ...), a URL, an extra, a marker, an inline comment, a requirement without a digest, a
    name twice -- refuses the whole file. pip never reads this file: it reads `render_pins` of what this returns."""
    raw_bytes = data.encode("utf-8") if isinstance(data, str) else bytes(data)
    if raw_bytes.startswith(_BOMS):
        raise PackageFileError(["the file starts with a byte-order mark (pip would decode by it)"])
    odd = _NOT_ASCII.search(raw_bytes)
    if odd is not None:
        raise PackageFileError([f"byte {odd.start()} is not printable ASCII ({odd.group(0)!r}): the file must be "
                                "plain ASCII"])
    if _CODING.search(raw_bytes):
        raise PackageFileError(["the file holds a `coding` declaration (PEP 263; pip would decode by it)"])
    text = raw_bytes.decode("ascii")
    bad: list[str] = []
    logical: list[tuple[int, str]] = []
    buf, start = "", 0
    for i, raw in enumerate(text.splitlines(), start=1):
        if raw.strip().startswith("#"):
            if buf:                                      # pip would end the requirement here: refused, never guessed
                bad.append(f"line {i}: a comment inside the requirement begun on line {start}")
            continue                                     # a comment line (pip never continues one)
        if not buf:
            start = i
        if raw.endswith("\\"):
            buf += raw[:-1] + " "
            continue
        logical.append((start, buf + raw))
        buf = ""
    if buf:
        bad.append(f"line {start}: a continuation runs past the end of the file")
    pins: dict[str, tuple[str, tuple[str, ...]]] = {}
    for n, line in logical:
        s = line.strip()
        if not s:
            continue
        m = _REQ.fullmatch(s)
        if m is None:
            bad.append(f"line {n}: not `name==version --hash=sha256:<64 hex>` alone ({s[:80]!r})")
            continue
        name = canonical(m.group(1))
        if name in pins:
            bad.append(f"line {n}: {m.group(1)} is pinned twice")
            continue
        pins[name] = (m.group(2), tuple(_HASH.findall(m.group(3))))
    if not pins and not bad:
        bad.append("the file pins no package")
    if bad:
        raise PackageFileError(bad)
    return pins


def installed_version(name: str) -> str | None:
    """(r) The version of the distribution `name` installed for this interpreter (importlib.metadata, its caches
    cleared first so an install a moment ago is seen), or None."""
    import importlib
    import importlib.metadata
    importlib.invalidate_caches()
    try:
        return importlib.metadata.version(name)
    except importlib.metadata.PackageNotFoundError:
        return None


def render_pins(pins: dict[str, tuple[str, tuple[str, ...]]], names=None) -> bytes:
    """(r), Q-269 B-1: the only bytes pip is given -- one plain ASCII line `name==version --hash=sha256:<hex> ...` for
    each pin (of `names`, default every pin), sorted, no comment, no option; re-made from what `parse_packages`
    judged, never the file's own bytes."""
    keep = sorted(pins if names is None else set(names) & set(pins))
    return "".join(f"{n}=={pins[n][0]} " + " ".join(f"--hash=sha256:{h}" for h in pins[n][1]) + "\n"
                   for n in keep).encode("ascii")


def pip_argv(python: str, req: Path, force: bool = False) -> list[str]:
    """(r) The one pip command the agent ever runs: the file's wheels alone, hash-checked, from PyPI; Python isolated
    (`-I`: no working folder on its path, no `PYTHON*` variable, no user site; Q-269 m-1); `--force-reinstall` after
    a failed or interrupted install (m-3), the copy then holding only the pins being installed."""
    return [python, "-I", "-m", "pip", "install", "--no-deps", "--only-binary=:all:", "--require-hashes", "--no-input",
            "--disable-pip-version-check", "--index-url", PYPI_INDEX, *(["--force-reinstall"] if force else []),
            "-r", str(req)]


def pip_env(base: dict[str, str] | None = None) -> dict[str, str]:
    """(r) pip's environment: every `PIP_*` and `PYTHON*` variable dropped (Q-269 m-1) and `PIP_CONFIG_FILE` the null
    device (pip then loads no configuration file), so nothing but the command names an index, a source or an option."""
    env = {k: v for k, v in (os.environ if base is None else base).items()
           if not k.upper().startswith(("PIP_", "PYTHON"))}
    env["PIP_CONFIG_FILE"] = os.devnull
    return env


def run_pip(argv: list[str], timeout: float, cwd: Path | str | None = None,
            on_start: Callable[[int], None] | None = None, platform: str | None = None) -> tuple[int | None, str]:
    """(r) pip run under the time limit in `cwd` (the agent's temporary folder): (its exit, its output); a time-out or a
    start failure is (None, words). `on_start` is given pip's own pid as soon as it runs (n-1: the agent records it in
    the provisioning lock, so a pip that outlives the agent keeps the lock held). Only on the Mac (darwin): anywhere
    else it refuses without starting anything (no install on another machine). pip is stopped if the agent's wait
    ends otherwise (a time-out, an interrupt)."""
    platform = sys.platform if platform is None else platform
    if platform != "darwin":
        return None, f"REFUSED: the agent installs its packages on the Mac (darwin) only, not on {platform}"
    try:
        proc = subprocess.Popen(argv, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding="utf-8",
                                errors="replace", env=pip_env(), stdin=subprocess.DEVNULL, cwd=cwd)
    except OSError as exc:
        return None, f"pip could not start: {exc}"
    try:
        if on_start is not None:
            on_start(proc.pid)
        out, _ = proc.communicate(timeout=timeout)
    except subprocess.TimeoutExpired:
        proc.kill()
        proc.communicate()
        return None, f"pip timed out after {timeout:.0f} s (stopped)"
    except BaseException:
        proc.kill()
        proc.communicate()
        raise
    return proc.returncode, out or ""


def caffeinate_argv(pid: int) -> list[str]:
    return [CAFFEINATE, "-s", "-w", str(int(pid))]


def default_keep_awake(platform: str | None = None,
                       have: bool | None = None) -> Callable[[list[str]], subprocess.Popen] | None:
    """On macOS with `caffeinate`: a starter of the keep-awake process; elsewhere None (said, never fatal)."""
    platform = sys.platform if platform is None else platform
    if platform != "darwin" or not (Path(CAFFEINATE).is_file() if have is None else have):
        return None
    return lambda argv: subprocess.Popen(argv, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                                         stderr=subprocess.DEVNULL)


@dataclass
class Package:
    """A run's files made ready to push (m): the guard's index of the raw files, the files the commit holds, the
    record, and what is wrong with them (a compressed file over the limit, or one that does not read back)."""
    guard_idx: Path
    ship: dict[str, Path]
    record: dict
    problems: list[str]


class AgentRefused(RuntimeError):
    """Something the agent must never do (a push to a ref that is not `mac/<run>`)."""


def _now() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


# ------------------------------------------------------------------------------------- the heartbeat's helpers
def pid_alive(pid) -> bool:
    """True when the process `pid` exists. POSIX: signal 0. Windows (the tests): OpenProcess and its exit code --
    never `os.kill`, which terminates the process there."""
    if not isinstance(pid, int) or isinstance(pid, bool) or pid <= 0:
        return False
    if os.name == "nt":
        import ctypes
        k32 = ctypes.windll.kernel32
        h = k32.OpenProcess(0x1000, False, pid)              # PROCESS_QUERY_LIMITED_INFORMATION
        if not h:
            return k32.GetLastError() == 5                    # access denied: it exists
        try:
            code = ctypes.c_ulong()
            if not k32.GetExitCodeProcess(h, ctypes.byref(code)):
                return True
            return code.value == 259                          # STILL_ACTIVE
        finally:
            k32.CloseHandle(h)
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        return False
    except PermissionError:
        return True
    except OSError:
        return False
    return True


def process_table() -> list[tuple[int, int, int]] | None:
    """Every process's (pid, parent pid, RSS in KB) from `ps`, or None (Windows, or `ps` unreadable)."""
    if os.name == "nt":
        return None
    try:
        out = subprocess.run(["ps", "-axo", "pid=,ppid=,rss="], capture_output=True, text=True, timeout=30,
                             check=True).stdout
    except (OSError, subprocess.SubprocessError):
        return None
    rows = []
    for line in out.splitlines():
        parts = line.split()
        if len(parts) == 3 and all(x.isdigit() for x in parts):
            rows.append((int(parts[0]), int(parts[1]), int(parts[2])))
    return rows


def tree_rss_kb(table: list[tuple[int, int, int]] | None, root: int | None) -> int | None:
    """The RSS of `root` and all its descendants in `table`, in KB; None when `root` is not in it."""
    if not table or root is None:
        return None
    rss = {pid: kb for pid, _, kb in table}
    if root not in rss:
        return None
    kids: dict[int, list[int]] = {}
    for pid, ppid, _ in table:
        if pid != ppid:
            kids.setdefault(ppid, []).append(pid)
    total, todo, seen = 0, [root], set()
    while todo:
        pid = todo.pop()
        if pid in seen:
            continue
        seen.add(pid)
        total += rss.get(pid, 0)
        todo.extend(kids.get(pid, []))
    return total


_EMAIL = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
_LONG_INT = re.compile(r"(?<![\w.])\d{5,}(?![\w.])")
_POSIX_HOME = re.compile(r"/(Users|home)/[^/\s:'\"]+")
_WIN_HOME = re.compile(r"([A-Za-z]:[\\/]Users[\\/])[^\\/\s:'\"]+")


def _user() -> str:
    try:
        return getpass.getuser()
    except Exception:                                          # noqa: BLE001 -- no user known: nothing to remove
        return ""


def scrub(text: str) -> str:
    """`text` with no personal detail and no long number: the home folder as `~`, any other user folder's name as
    `<user>`, the user name, any e-mail, and every integer of five or more digits as `<n>` (a seed is never quoted)."""
    home = str(Path.home())
    for form in sorted({home, home.replace("\\", "/")}, key=len, reverse=True):
        if len(form) > 3:
            text = text.replace(form, "~")
    text = _POSIX_HOME.sub(lambda m: f"/{m.group(1)}/<user>", text)
    text = _WIN_HOME.sub(lambda m: m.group(1) + "<user>", text)
    text = _EMAIL.sub("<email>", text)
    user = _user()
    if len(user) >= 3:
        text = re.sub(r"(?<!\w)" + re.escape(user) + r"(?!\w)", "<user>", text, flags=re.IGNORECASE)
    return _LONG_INT.sub("<n>", text)


def scrub_obj(o):
    """`scrub` on every string inside `o` (dicts, lists); numbers and the rest unchanged."""
    if isinstance(o, str):
        return scrub(o)
    if isinstance(o, dict):
        return {scrub_obj(k): scrub_obj(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return [scrub_obj(v) for v in o]
    return o


def tail_lines(path: Path, n: int) -> list[str]:
    """The last `n` lines of `path` (from its last 256 KB), or [] when it cannot be read."""
    try:
        with open(path, "rb") as f:
            f.seek(0, os.SEEK_END)
            size = f.tell()
            f.seek(max(0, size - (1 << 18)))
            data = f.read()
    except OSError:
        return []
    return data.decode("utf-8", "replace").splitlines()[-n:]


def run_command(argv: list[str], timeout: float) -> tuple[int | None, str]:
    """A read-only diagnostic command: (exit, output); a missing tool or a timeout is said, never raised."""
    try:
        out = subprocess.run(argv, capture_output=True, text=True, encoding="utf-8", errors="replace",
                             timeout=timeout)
    except FileNotFoundError:
        return None, f"(not available: {argv[0]} is not on this machine)"
    except subprocess.TimeoutExpired:
        return None, f"(timed out after {timeout:.0f} s)"
    except OSError as exc:
        return None, f"(could not run: {exc})"
    return out.returncode, out.stdout + (out.stderr if out.returncode else "")


def _gb(kb: int | None) -> float | None:
    return None if kb is None else round(kb / 2**20, 3)


def _age_s(p: Path) -> float | None:
    try:
        return time.time() - p.stat().st_mtime
    except OSError:
        return None


def _sha256(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


@contextlib.contextmanager
def single_instance(path: Path) -> Iterator[bool]:
    """True while this process alone holds the agent's own instance lock (an OS lock, gone with the process)."""
    path.parent.mkdir(parents=True, exist_ok=True)
    f = open(path, "w")
    try:
        try:
            if os.name == "nt":
                import msvcrt
                msvcrt.locking(f.fileno(), msvcrt.LK_NBLCK, 1)
            else:
                import fcntl
                fcntl.flock(f.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError:
            yield False
            return
        yield True
    finally:
        f.close()


class Agent:
    """One wake of the agent over the clone `repo` (production: this tree), with its checkouts in `runs` (production:
    `RUNS_DIR`, where `run_clean.py` makes them) and its markers in `state`."""

    def __init__(self, repo: Path = ROOT, runs: Path = RUNS_DIR, state: Path | None = None, *,
                 python: str = sys.executable,
                 run_clean: Callable[[list[str]], tuple[int, list[str]]] | None = None,
                 say: Callable[[str], None] | None = None, update: bool = True,
                 sh: Callable[[list[str], float], tuple[int | None, str]] = run_command,
                 table: Callable[[], list[tuple[int, int, int]] | None] = process_table,
                 report_dirs: tuple[Path, ...] | None = None,
                 sample_s: float = SAMPLE_S, heartbeat_s: float = HEARTBEAT_S,
                 keep_awake: Callable[[list[str]], subprocess.Popen] | None | str = "auto",
                 gz_limit: int = MT.GZ_LIMIT_BYTES,
                 installer: Callable[[list[str], float, Path, Callable[[int], None]], tuple[int | None, str]] = run_pip,
                 version_of: Callable[[str], str | None] = installed_version):
        self.repo, self.runs = Path(repo), Path(runs)
        self.installer, self.version_of = installer, version_of      # (r): pip, and importlib.metadata
        #: (r) this wake's outcome: None until `provision` ran on this wake
        self.packages: dict | None = None
        self.provision_calls = 0                # how often `provision` was entered, for the tests
        self._pins: dict[str, tuple[str, tuple[str, ...]]] | None = None
        self.keep_awake = default_keep_awake() if keep_awake == "auto" else keep_awake
        self._no_caffeinate_said = False
        self.gz_limit = gz_limit
        self.state = Path(state) if state is not None else self.runs / STATE_NAME
        self.tmp = self.state / "tmp"
        self.python = python
        self.run_clean = run_clean or self._run_clean_child
        self._say = say or (lambda s: print(s, flush=True))
        self.remote = REMOTE
        self.trace: list[str] = []          # the order of the guard and the push, for the tests
        self.host = socket.gethostname()
        self.update, self.sh, self.table = update, sh, table
        self.report_dirs = report_dirs if report_dirs is not None else (
            Path("/Library/Logs/DiagnosticReports"), Path.home() / "Library" / "Logs" / "DiagnosticReports")
        self.sample_s, self.heartbeat_s = sample_s, heartbeat_s
        self._status_lock = threading.Lock()
        self._child_pid: int | None = None      # run_clean's process during a run: the root of the run's tree
        self._last_said: str | None = None
        self._reason: str | None = None         # a failure's own words, for the status
        self._run_name: str | None = None       # the run this wake started or diagnosed
        self._diagnostics: str | None = None
        self.mem: dict | None = None            # the run's memory, sampled
        self.pushed_status: list[dict] = []     # every status this agent pushed, for the tests

    # ---------------------------------------------------------------------------------------------------- plumbing
    def say(self, s: str) -> None:
        if not s.startswith(("=", "  |")):
            self._last_said = s
        self._say(f"mac_agent: {s}")

    @property
    def own_holder(self) -> str:
        """The lock's holder this agent writes (`start`'s `--holder`): this host's agent."""
        return f"mac_agent ({self.host})"

    def git(self, *args: str, env: dict[str, str] | None = None, check: bool = True) -> subprocess.CompletedProcess:
        # never a prompt: under the timer no one can answer it (a credential that does not work fails the wake)
        env = {**(env if env is not None else os.environ), "GIT_TERMINAL_PROMPT": "0"}
        out = subprocess.run(["git", *args], cwd=self.repo, capture_output=True, env=env, timeout=600)
        if check and out.returncode:
            raise RuntimeError(f"git {' '.join(args)}: {out.stderr.decode('utf-8', 'replace').strip()}")
        return out

    def text(self, *args: str, env: dict[str, str] | None = None) -> str:
        return self.git(*args, env=env).stdout.decode("utf-8").strip()

    def _index_env(self, idx: Path, extra: dict[str, str] | None = None) -> dict[str, str]:
        env = {k: v for k, v in os.environ.items() if k not in ("GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE")}
        env["GIT_INDEX_FILE"] = str(idx.absolute())
        env.update(extra or {})
        return env

    def _has(self, ref: str) -> str | None:
        out = self.git("rev-parse", "--verify", "--quiet", f"{ref}^{{commit}}", check=False)
        return out.stdout.decode().strip() or None if out.returncode == 0 else None

    def _run_clean_child(self, args: list[str]) -> tuple[int, list[str]]:
        """`scripts/run_clean.py` in its own process, its output streamed and its last lines kept."""
        tail: deque[str] = deque(maxlen=TAIL)
        p = subprocess.Popen([self.python, str(self.repo / "scripts" / "run_clean.py"), *args], cwd=self.repo,
                             stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding="utf-8",
                             errors="replace")
        self._child_pid = p.pid
        self._start_awake(p.pid, "the run's own process")     # (o): it ends with run_clean, even past the agent
        assert p.stdout is not None
        for line in p.stdout:
            line = line.rstrip("\n")
            print(line, flush=True)
            tail.append(line)
        return p.wait(), list(tail)          # the agent waits on its run: it never ends before it (see `plist`)

    # ------------------------------------------------------------------------------------- (o) kept awake (Q-250)
    def _start_awake(self, pid: int, what: str):
        """`caffeinate -s -w <pid>` started (None when it cannot be: said, never fatal)."""
        if self.keep_awake is None:
            if not self._no_caffeinate_said:
                self._no_caffeinate_said = True
                self.say(f"no caffeinate on this machine ({sys.platform}): {what} is not kept awake by the agent")
            return None
        try:
            return self.keep_awake(caffeinate_argv(pid))
        except (OSError, subprocess.SubprocessError) as exc:
            self.say(f"caffeinate could not start for {what} ({exc}); the run goes on")
            return None

    @contextlib.contextmanager
    def awake(self, what: str) -> Iterator[None]:
        """No system sleep from here to the block's end (a run to its push): `caffeinate -s -w <this agent's pid>`,
        ended at the block's end (and by itself if the agent dies)."""
        proc = self._start_awake(os.getpid(), what)
        try:
            yield
        finally:
            if proc is not None:
                with contextlib.suppress(Exception):
                    proc.terminate()
                    try:
                        proc.wait(timeout=30)
                    except subprocess.TimeoutExpired:
                        proc.kill()

    # ------------------------------------------------------------------------------------------------------ state
    def marker(self, run: str, kind: str) -> Path:
        return self.state / f"{run}.{kind}"

    def fail(self, run: MA.Run, reason: str, tail: list[str] | None = None, extra: dict | None = None) -> int:
        """Mark `run` failed (never re-run by the agent), loudly; nothing is pushed."""
        return self._failed(run.name, run.commit, run.task, reason, tail, extra)

    def _failed(self, name: str, commit: str | None, task: str | None, reason: str, tail: list[str] | None = None,
                extra: dict | None = None) -> int:
        self.state.mkdir(parents=True, exist_ok=True)
        rec = {"run": name, "commit": commit, "task": task, "host": self.host, "when": _now(),
               "reason": reason, "log_tail": list(tail or [])[-TAIL:], "memory": self.mem, **(extra or {})}
        self.marker(name, "failed").write_text(json.dumps(rec, indent=2) + "\n", encoding="utf-8")
        self._run_name, self._reason = name, f"{name}: {reason}"
        bar = "=" * 100
        self.say(bar)
        self.say(f"FAILED: {name} ({task}) -- {reason}")
        for line in rec["log_tail"][-20:]:
            self.say(f"  | {line}")
        self.say(f"Nothing was pushed. The marker is {self.marker(name, 'failed')}. The agent never re-runs this "
                 "assignment by itself: tell the lead (the failure protocol).")
        self.say(bar)
        return FAILED

    def done(self, run: MA.Run, commit: str, extra: dict | None = None) -> None:
        self.state.mkdir(parents=True, exist_ok=True)
        self.marker(run.name, "done").write_text(json.dumps(
            {"run": run.name, "branch": f"mac/{run.name}", "commit": commit, "when": _now(), "memory": self.mem,
             **(extra or {})},
            indent=2) + "\n",
            encoding="utf-8")

    # ------------------------------------------------------------------------------------------------ assignments
    def assignments(self) -> MA.Book:
        out = self.git("show", f"{self.remote}/master:{MA.CONFIG_REL}", check=False)
        if out.returncode:
            raise MA.AssignmentError([f"{self.remote}/master has no {MA.CONFIG_REL}"])
        return MA.parse(out.stdout.decode("utf-8"))

    def on_origin(self, run: MA.Run) -> str | None:
        return self._has(f"refs/remotes/{self.remote}/mac/{run.name}")

    def local(self, run: MA.Run) -> str | None:
        return self._has(f"refs/heads/mac/{run.name}")

    def commit_on_origin(self, sha: str) -> bool:
        if self.git("cat-file", "-e", f"{sha}^{{commit}}", check=False).returncode:
            return False
        out = self.git("branch", "-r", "--contains", sha, check=False)
        return out.returncode == 0 and bool(out.stdout.strip())

    # ---------------------------------------------------------------------------------------------------- the wake
    def wake(self) -> int:
        if (self.state / "STOP").exists():
            self.say(f"STOP is present in {self.state}: nothing started")
            self.write_status("blocked", "STOP is present in the agent's state folder: nothing starts", exit_code=OK)
            return OK
        with single_instance(self.state / "agent.instance") as alone:
            if not alone:                   # the wake that is running owns the status: this one pushes none
                self.say("another wake of the agent is running: nothing started")
                return HELD
            try:
                rc = self._wake()
            except BaseException as exc:
                self.write_status("blocked", f"the wake raised {type(exc).__name__}: {exc}", exit_code=None)
                raise
            finally:
                self.tidy()
            self.end_status(rc)
            return rc

    def tidy(self) -> None:
        """The wake's copies of large files removed from its temporary folder (m, n): the compressed outputs and an
        unpushed branch's extracted files -- each is in git's objects, the run's checkout or the branch."""
        if self.tmp.is_dir():
            for d in list(self.tmp.glob("*.gz")) + list(self.tmp.glob("*.unpushed")):
                if d.is_dir():
                    shutil.rmtree(d, ignore_errors=True)

    def _wake(self) -> int:
        self.packages, self._pins = None, None          # (s): only this wake's own check lets a run start
        held = RL.read()
        if self.stale_provision_lock(held):
            held = self.release_provision_lock(held)     # m-2/m-3: an earlier wake died inside pip (n-1: and pip too)
        if held is not None:
            why = self.dead_own_run(held)
            if why is not None:
                return self.bury(held, why)
        try:
            self.git("fetch", "--quiet", self.remote)
        except RuntimeError as exc:
            self.say(f"git fetch failed, nothing started: {exc}")
            return BAD
        if held is None:                    # never while a run holds the lock
            stop = self.self_update()
            if stop is not None:
                return stop
            self.provision()                # (r): after the self-update, before anything of the wake runs
        try:
            book = self.assignments()
        except MA.AssignmentError as exc:
            self.say(f"REFUSED: {exc}")
            return BAD
        failed = [r for r in book.runs if self.marker(r.name, "failed").exists()]
        for r in failed:
            ack = "acknowledged by the lead" if r.name in book.failures_acknowledged else "NOT acknowledged"
            self.say(f"failed earlier, never re-run by the agent: {r.name} ({ack})")
        blocking = [r.name for r in failed if r.name not in book.failures_acknowledged]
        if blocking:
            self.say(f"BLOCKED: unacknowledged failure(s) {blocking}; nothing new starts until the lead lists them in "
                     f"failures_acknowledged on master")
            return BLOCKED
        unpushed = self.next_unpushed(book)
        if unpushed is not None:
            # a re-checked run's guard runs on origin/master's guard code only, as at (l)
            stale = self.recheck_code_differs() if self.marker(unpushed.name, "failed").exists() else []
            if not stale:
                self.say(f"{unpushed.name}: its branch was made but not pushed; the guard again, then the push")
                with self.awake(f"the push of mac/{unpushed.name}"):
                    return self.republish(unpushed)
            self.say(f"UNPUSHED WAITS: {unpushed.name}: this tree's guard code is not {self.remote}/master's "
                     f"({stale}); its push waits for a wake whose self-update brings it")
        recheck = self.next_recheck(book)
        if recheck is not None:
            stale = self.recheck_code_differs()
            if not stale:
                with self.awake(f"the recheck of {recheck[0].name}"):
                    return self.recheck(*recheck)
            self.say(f"RECHECK WAITS: {recheck[0].name}: this tree's guard code is not {self.remote}/master's "
                     f"({stale}); it is not tried (its try kept) until a wake whose self-update brings it")
        nxt = None
        for r in book.runs:
            if self.marker(r.name, "done").exists() or self.marker(r.name, "failed").exists():
                continue
            pushed = self.on_origin(r)
            if pushed:
                self.done(r, pushed)
                continue
            nxt = r
            break
        if nxt is None:
            self.say("nothing to run: every assignment is done or failed")
            return OK
        return self.start(nxt)

    def start(self, run: MA.Run) -> int:
        if not self.commit_on_origin(run.commit):
            self.say(f"{run.name}: the commit {run.commit} is not on {self.remote}; nothing started (the lead pushes it)")
            return BAD
        held = RL.read()
        if held is not None:
            self.say(f"the run lock is held, nothing started (never stolen): {RL.describe(held)}")
            return HELD
        gb = RL.available_gb()
        if gb is None:
            self.say("this machine's available memory cannot be read: nothing started")
            return MEMORY
        if gb < run.mem_gb:
            self.say(f"{gb:.2f} GB available, {run.name} needs {run.mem_gb:.2f} GB: nothing started")
            return MEMORY
        short = self.packages_short()                   # (s): refused before it starts, never started and failed
        if short:
            self.say(f"REFUSED to start {run.name}: the agent's pinned packages ({PACKAGES_REL}) are short -- "
                     f"{short}; nothing started and nothing marked failed: it starts at a later wake once they are "
                     "installed")
            return PACKAGES
        wt, log = self.runs / run.name, self.runs / f"{run.name}.log"
        if wt.exists() or log.exists():
            last = (tail_lines(log, 1) or [""])[0] if log.exists() else ""
            ended = f"; its log ends {last!r} (the run outlived the agent that started it)" if \
                re.fullmatch(r"EXIT -?\d+", last) else ""
            return self.fail(run, f"a checkout or log of this run is left from an earlier wake ({wt}, {log}) with no "
                                  "marker -- an interrupted run; it is not re-run by itself" + ended)
        with self.awake(f"the run {run.name}"):        # (o): from before the run starts to after its push
            return self._run_and_publish(run, wt, log)

    def _run_and_publish(self, run: MA.Run, wt: Path, log: Path) -> int:
        argv = [self.python, *run.argv()[1:]]
        supply = [w for path in run.supply for w in ("--build-supply", path)]        # (p)
        args = ["--name", run.name, "--commit", run.commit, "--hours", repr(run.hours), "--mem-gb", repr(run.mem_gb),
                "--task", run.task, "--holder", self.own_holder, *supply, "--", *argv]
        self.say(f"RUN {run.name} ({run.task}) at {run.commit[:12]}: {run.command}")
        self._run_name = run.name
        self.write_status("running", f"started {run.name} ({run.task})", run=run.name)
        with self.monitor(run.name):
            rc, tail = self.run_clean(args)
        if not log.exists():
            if rc in (HELD, MEMORY) and any(line.startswith(LOCK_REFUSED) for line in tail):
                self.say(f"run_clean did not take the lock (exit {rc}); nothing started")
                return rc
            return self.fail(run, f"run_clean exited {rc} before the command ran", tail)
        lines = log.read_text(encoding="utf-8", errors="replace").splitlines()
        last = lines[-1] if lines else ""
        m = re.fullmatch(r"EXIT (-?\d+)", last)
        if rc != 0 or m is None or int(m.group(1)) != 0:
            refused = [x for x in lines if x.startswith(SUPPLY_REFUSED_LINE)]
            if refused:                                   # (p): hashes and reasons only
                return self.fail(run, "the supply refused the run before its command (Q-265): "
                                      + " | ".join(x[len(SUPPLY_REFUSED_LINE):].strip() for x in refused),
                                 lines[-TAIL:])
            why = f"the run exited {rc} (its log's last line: {last!r})"
            if run.is_check:                              # (q): its last verdict line, masked
                v = MC.verdict_lines(lines)
                if v:
                    shown, _ = MC.mask_obj(MC.shrink(v[-1]))
                    why = f"the check exited {rc}; its verdict: {json.dumps(shown, sort_keys=True)[:600]} ({why})"
                led, lbad = self.ledger_delta(wt)         # Q-268 m-7: a read happened even though the check failed
                if led or lbad:
                    why += "; " + self.ledger_words(led, lbad)
                    return self.fail(run, why, lines[-TAIL:], {"ledger_lines": led, "ledger_problems": lbad})
            return self.fail(run, why, lines[-TAIL:])
        self.say(f"{run.name}: exit 0; checking its files")
        if run.is_check:
            return self.publish_check(run, wt, log)
        return self.publish(run, wt, log)

    # ------------------------------------------------------------------------------------------- the files, pushed
    def changed(self, wt: Path) -> list[str]:
        out = subprocess.run(["git", "status", "--porcelain", "-z", "--untracked-files=all"], cwd=wt,
                             capture_output=True, text=True, encoding="utf-8", check=True).stdout
        paths, skip = [], False
        for p in out.split("\0"):
            if skip:
                skip = False
                continue
            if len(p) > 3:
                paths.append(p[3:])
                skip = p[0] in "RC"
        return paths

    def ledger_delta(self, wt: Path) -> tuple[list[dict], list[str]]:
        """Q-268 m-7: the read-ledger lines this run appended in its checkout (`results/read_ledger.jsonl`, tracked: an
        identity read inside a clean run is ledgered there, `extended.reader`), as (the new lines, scrubbed and
        masked, each a ledger record; the problems). A problem: the earlier lines are not an unchanged prefix, or a new
        line is not a ledger record. Nothing here is pushed to master; the lines ride in the check's own record."""
        path = wt / LEDGER_REL
        if not path.is_file():
            return [], []
        cur = path.read_text(encoding="utf-8", errors="replace").splitlines()
        old = subprocess.run(["git", "show", f"HEAD:{LEDGER_REL}"], cwd=wt, capture_output=True, text=True,
                             encoding="utf-8", errors="replace").stdout.splitlines()
        if cur[:len(old)] != old:
            return [], [f"the checkout's {LEDGER_REL} no longer starts with the commit's {len(old)} line(s)"]
        out, bad = [], []
        for i, raw in enumerate(cur[len(old):], start=len(old) + 1):
            try:
                rec = json.loads(raw)
            except ValueError:
                rec = None
            if not isinstance(rec, dict) or any(k not in rec for k in LEDGER_KEYS):
                bad.append(f"{LEDGER_REL} line {i} is not a ledger record")
                continue
            masked, _ = MC.mask_obj(scrub_obj({k: rec[k] for k in LEDGER_KEYS}))
            out.append(masked)
        return out, bad

    @staticmethod
    def ledger_words(lines: list[dict], bad: list[str]) -> str:
        """The failure reason's sentence for a read-ledger delta (Q-268 m-7)."""
        return (f"READ LEDGER: {len(lines)} ledger line(s) were written on this machine (not on master) and must be "
                "brought home; they are in the failure marker's ledger_lines" + ("; " + "; ".join(bad) if bad else ""))

    def file_problems(self, run: MA.Run, wt: Path, allow: tuple[str, ...] = ()) -> list[str]:
        """Why the checkout's changes are not exactly the assignment's outputs, each at the commit and clean (`allow`:
        paths a check may change, the read ledger -- Q-268 m-7)."""
        want, got = MA.expected_files(run), set(self.changed(wt)) - set(allow)
        bad = [f"missing: {p}" for p in sorted(want - got)] + [f"not assigned: {p}" for p in sorted(got - want)]
        if bad:
            return bad
        return self.manifest_problems(run, wt)

    def manifest_problems(self, run: MA.Run, wt: Path) -> list[str]:
        """Why the outputs under `wt` are not each at the assignment's commit, clean, matching its manifest."""
        bad: list[str] = []
        for o in run.outputs:
            try:
                m = json.loads((wt / (o + MA.MANIFEST_SUFFIX)).read_text(encoding="utf-8"))
            except (OSError, ValueError) as exc:
                bad.append(f"{o}: its manifest cannot be read ({exc})")
                continue
            if m.get("git_commit") != run.commit or m.get("git_dirty") is not False:
                bad.append(f"{o}: its manifest's commit is {m.get('git_commit')!r} (dirty {m.get('git_dirty')!r}), not "
                           f"the assignment's {run.commit}, clean")
            if m.get("sha256") != _sha256(wt / o):
                bad.append(f"{o}: the file does not match its manifest's sha256")
        return bad

    def build_index(self, run: MA.Run, files: dict[str, Path], kind: str = "index") -> Path:
        self.tmp.mkdir(parents=True, exist_ok=True)
        idx = self.tmp / f"{run.name}.{kind}"
        if idx.exists():
            idx.unlink()
        env = self._index_env(idx)
        for rel, src in sorted(files.items()):
            sha = self.text("hash-object", "-w", "--no-filters", "--", str(src))
            self.git("update-index", "--add", "--cacheinfo", f"100644,{sha},{rel}", env=env)
        return idx

    def guard(self, run: MA.Run, idx: Path) -> list[str]:
        """The price-level guard (Q-131) on exactly the index's files, as the pre-commit hook runs it (`check_tree` on
        the commit's own index), judged against origin/master's allow-list and reviewed pair list (Q-243; no list on
        master: every pair of a declared schema refused). Its problems; empty when it passes. The allow-list's stale
        entries are not judged here: they are about the whole tree, not these files."""
        self.trace.append("guard")
        from extended import price_levels as PL
        allow_file = self.tmp / "price_level_allowlist.csv"
        out = self.git("show", f"{self.remote}/master:{PL.ALLOWLIST_REL}", check=False)
        if out.returncode:
            return [f"{self.remote}/master has no {PL.ALLOWLIST_REL}"]
        allow_file.write_bytes(out.stdout)
        pairs_file = self.tmp / "price_level_pairs.csv"          # origin/master's reviewed pair list; none: no pair
        out = self.git("show", f"{self.remote}/master:{PL.PAIRS_REL}", check=False)
        if pairs_file.exists():
            pairs_file.unlink()
        if out.returncode == 0:
            pairs_file.write_bytes(out.stdout)
        try:
            rep = PL.check_tree(self.repo, source="index", index_file=str(idx), allow=PL.load_allowlist(allow_file),
                                pairs=PL.load_pairs(pairs_file))
        except (OSError, RuntimeError, ValueError) as exc:
            return [f"the guard could not run: {exc}"]
        bad = [f"REFUSED {f}" for f in rep.refused]
        if set(rep.files) != set(run.outputs):
            bad.append(f"the guard scanned {sorted(rep.files)}, not exactly the outputs {sorted(run.outputs)}")
        return bad

    def push(self, ref: str) -> None:
        """Push the one branch `ref` (`refs/heads/mac/<run>`) to origin under its own name; any other ref refused."""
        if not MAC_REF.fullmatch(ref) or ref == STATUS_REF or self.remote != REMOTE:
            raise AgentRefused(f"REFUSED: the agent pushes only refs/heads/mac/<run> to {REMOTE}, not {ref!r}")
        self.trace.append("push")
        self.git("push", "--porcelain", self.remote, f"{ref}:{ref}")

    def record_and_index(self, run: MA.Run, wt: Path, log: Path, extra: dict | None = None,
                         base: dict | None = None) -> Package:
        """(m): the outputs under `wt` compressed, the run's record (`run.json`; `base`, an earlier record, kept and
        extended when given) written, the guard's index of the raw files, the log and the record built, and the files
        the commit will hold listed; each compressed file read back against its raw sha256 and its size checked."""
        expected = sorted(MA.expected_files(run))
        gzdir = self.tmp / f"{run.name}.gz"
        if gzdir.exists():
            shutil.rmtree(gzdir)
        compressed: dict[str, dict] = {}
        ship: dict[str, Path] = {}
        problems: list[str] = []
        for o in sorted(run.outputs):
            dst = gzdir / (o + MT.GZ_SUFFIX)
            dst.parent.mkdir(parents=True, exist_ok=True)
            info = MT.gzip_file(wt / o, dst)
            info["path"] = o + MT.GZ_SUFFIX
            compressed[o] = info
            ship[o + MT.GZ_SUFFIX] = dst
        files = {p: _sha256(wt / p) for p in expected}
        if base is None:
            record = {"run": run.name, "assignment": run.as_dict(), "host": self.host, "platform": sys.platform,
                      "python": sys.version.split()[0], "exit": 0, "finished": _now(),
                      "origin_master": self._has(f"refs/remotes/{self.remote}/master"),
                      "agent_head": self._has("HEAD")}
            if run.supply:
                record["supply"] = self.supply_hashes(run)
        else:
            record = dict(base)
        record.update({"files": files, "log": LOG, "log_sha256": _sha256(log), "compressed": compressed,
                       "gzip": dict(MT.FORM, limit_bytes=self.gz_limit), **(extra or {})})
        self.tmp.mkdir(parents=True, exist_ok=True)
        rec = self.tmp / f"{run.name}.{RECORD}"
        rec.write_text(json.dumps(record, indent=2, sort_keys=True) + "\n", encoding="utf-8", newline="\n")
        raw = {p: wt / p for p in expected}
        raw[LOG], raw[RECORD] = log, rec
        idx = self.build_index(run, raw)                  # the guard's: the raw CSVs, as before Q-258
        for o, info in compressed.items():
            back = gzdir / (o + ".readback")
            sha, n = MT.gunzip_file(ship[o + MT.GZ_SUFFIX], back)
            back.unlink(missing_ok=True)
            if sha != files[o] or sha != info["raw_sha256"] or n != info["raw_bytes"]:
                problems.append(f"{o}{MT.GZ_SUFFIX} does not read back to the raw file the guard scanned")
            if info["gz_bytes"] > self.gz_limit:
                problems.append(f"{TOO_LARGE}{o}{MT.GZ_SUFFIX} is {info['gz_bytes']} bytes, over the limit of "
                                f"{self.gz_limit} bytes (GitHub refuses a file over 100 MB); it needs splitting, its "
                                "own item")
        for p in expected:
            if p not in run.outputs:
                ship[p] = wt / p                           # the manifests, unchanged
        ship[LOG], ship[RECORD] = log, rec
        return Package(idx, ship, record, problems)

    def supply_hashes(self, run: MA.Run) -> dict:
        """(p) Each rebuilt file's sha256 and pin, from run_clean's supply record beside the log (never a byte)."""
        p = self.runs / f"{run.name}.supply.json"
        try:
            rec = json.loads(p.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            return {"record": None}
        return {"record": p.name, "built": bool(rec.get("built")),
                "files": {str(f.get("path")): {"sha256": f.get("sha256"), "pinned_sha256": f.get("pinned_sha256")}
                          for f in rec.get("files", []) if isinstance(f, dict)}}

    def no_supply_shipped(self, run: MA.Run, paths) -> None:
        """(p) Never a supplied file on a branch, in any form: `AgentRefused` (the schema refuses one as an output, and
        a rebuilt one is git-ignored, so this is a broken invariant, never a run's failure)."""
        bad = sorted(p for p in paths if MS.touches_supply(str(p)))
        if bad:
            raise AgentRefused(f"REFUSED: mac/{run.name} would carry the supplied input(s) {bad}: a supplied file is "
                               "never shipped (Q-265); nothing is committed")

    def commit_and_push(self, run: MA.Run, pkg: Package, what: str = "exit 0", done: dict | None = None) -> int:
        """The commit of the package's files (the compressed outputs, the manifests, the log, the record) on
        `mac/<run>`, then the push. The ref is made only if it does not exist, or moved from the unpushed commit it
        holds (a compare-and-swap); a ref origin has is never altered."""
        self.no_supply_shipped(run, pkg.ship)
        ref = f"refs/heads/mac/{run.name}"
        pushed = self.on_origin(run)
        if pushed:
            self.say(f"{ref} is on {self.remote} ({pushed[:12]}): it is never altered")
            self.done(run, pushed)
            return OK
        idx = self.build_index(run, pkg.ship, kind="ship.index")
        tree = self.text("write-tree", env=self._index_env(idx))
        msg = (f"mac/{run.name}: {run.task} at {run.commit[:12]} on {self.host}, {what}, outputs gzip-compressed "
               "(scripts/mac_agent.py, Q-229, Q-258)")
        commit = self.text("commit-tree", tree, "-m", msg, env=self._index_env(idx, IDENT))
        old = self.local(run)
        self.git("update-ref", ref, commit, old or "")               # made, or moved from the unpushed commit only
        return self._push_and_mark(run, ref, commit, done)

    def publish(self, run: MA.Run, wt: Path, log: Path) -> int:
        bad = self.file_problems(run, wt)
        if bad:
            return self.fail(run, "the run's files are not the assignment's: " + "; ".join(bad))
        pkg = self.record_and_index(run, wt, log)
        record = pkg.record
        bad = self.guard(run, pkg.guard_idx)
        if bad:
            return self.fail(run, GUARD_REFUSED + "; ".join(bad),
                             extra={"files": record["files"], "log_sha256": record["log_sha256"]})
        if pkg.problems:
            return self.fail(run, "; ".join(pkg.problems),
                             extra={"files": record["files"], "log_sha256": record["log_sha256"]})
        return self.commit_and_push(run, pkg)

    # ------------------------------------------------------------------------------------------- (q) a check run
    def check_texts(self, log_text: str, check: dict) -> list[str]:
        """The text guard's re-scan (q) of what a check run ships: its log text and its verdicts. Empty: it passes."""
        bad = []
        n = MC.levels_in(log_text)
        if n:
            bad.append(f"the shipped log holds {n} number(s) in the NQ level band on the tick grid")
        n = MC.levels_in(json.dumps(check.get("verdicts"), sort_keys=True))
        if n:
            bad.append(f"the shipped verdicts hold {n} number(s) in the NQ level band on the tick grid")
        n = MC.levels_in(json.dumps(check.get("ledger_lines"), sort_keys=True))
        if n:
            bad.append(f"the shipped ledger lines hold {n} number(s) in the NQ level band on the tick grid")
        return bad

    def check_package(self, run: MA.Run, log: Path, ledger: list[dict] | None = None) -> Package:
        """(q): the check's shipped log (its host line and its tail) and record (its verdicts and summary), scrubbed and
        masked, the guard's index of the two, and what the re-scan still finds."""
        lines = log.read_text(encoding="utf-8", errors="replace").splitlines()
        host, body = (lines[0], lines[1:]) if lines else ("", [])
        tail = body[-MC.CHECK_TAIL:]
        masked = 0
        shipped = [host]
        if len(body) > len(tail):
            shipped.append(f"... {len(body) - len(tail)} earlier line(s) not shipped: a check ships its log's tail only "
                           "(Q-265)")
        for x in tail:
            t, n = MC.mask_text(scrub(x))
            shipped.append(t)
            masked += n
        log_text = "\n".join(shipped) + "\n"
        verdicts = []
        for v in MC.verdict_lines(body)[-MC.VERDICTS_MAX:]:
            o, n = MC.mask_obj(scrub_obj(MC.shrink(v)))
            verdicts.append(o)
            masked += n
        ledger = list(ledger or [])
        check = {"summary": MC.summary(verdicts, 0, len(ledger)), "verdicts": verdicts, "log_lines": len(lines),
                 "tail_lines": len(tail), "masked_levels": masked,
                 "form": "run.log: the host line and the log's tail; every number in the NQ level band on the tick grid "
                         "masked (extended.mac_checks)"}
        if ledger:                                  # Q-268 m-7: only when the run wrote one
            check["ledger_lines"] = ledger
        self.tmp.mkdir(parents=True, exist_ok=True)
        slog = self.tmp / f"{run.name}.check.log"
        slog.write_text(log_text, encoding="utf-8", newline="\n")
        record = {"run": run.name, "assignment": run.as_dict(), "host": self.host, "platform": sys.platform,
                  "python": sys.version.split()[0], "exit": 0, "finished": _now(),
                  "origin_master": self._has(f"refs/remotes/{self.remote}/master"), "agent_head": self._has("HEAD"),
                  "files": {}, "compressed": {}, "log": LOG, "log_sha256": _sha256(slog), "check": check}
        if run.supply:
            record["supply"] = self.supply_hashes(run)
        rec = self.tmp / f"{run.name}.{RECORD}"
        rec.write_text(json.dumps(record, indent=2, sort_keys=True) + "\n", encoding="utf-8", newline="\n")
        ship = {LOG: slog, RECORD: rec}
        return Package(self.build_index(run, ship), ship, record, self.check_texts(log_text, check))

    def publish_check(self, run: MA.Run, wt: Path, log: Path) -> int:
        led, lbad = self.ledger_delta(wt)            # Q-268 m-7: the one change a check may make, and it is brought home
        bad = self.file_problems(run, wt, allow=(LEDGER_REL,))
        if bad or lbad:
            why = "a check run writes no file, and this one changed its checkout: " + "; ".join(bad + lbad)
            if led or lbad:
                why += "; " + self.ledger_words(led, lbad)
            return self.fail(run, why, None, {"ledger_lines": led, "ledger_problems": lbad} if led or lbad else None)
        pkg = self.check_package(run, log, led)
        bad = pkg.problems + self.guard(run, pkg.guard_idx)
        if bad:
            return self.fail(run, CHECK_GUARD_REFUSED + "; ".join(bad))
        words = MC.summary_words(pkg.record["check"]["summary"])
        return self.commit_and_push(run, pkg, what=f"a check run ({words}), its verdict lines and log tail only")

    # ---------------------------------------------------------------------------------- (l) a guard refusal re-checked
    def recheck_code_differs(self) -> list[str]:
        """The files of `RECHECK_CODE` whose copy in this tree (working copy included) differs from origin/master's;
        empty when they are equal (m-2 of the red team's read of Q-243)."""
        out = self.git("diff", "--name-only", f"{self.remote}/master", "--", *RECHECK_CODE, check=False)
        if out.returncode:
            return [f"git diff failed: {out.stderr.decode('utf-8', 'replace').strip()[:200]}"]
        return out.stdout.decode("utf-8", "replace").split()

    def next_recheck(self, book: MA.Book) -> tuple[MA.Run, str | None] | None:
        """The first run the lead lists in `guard_recheck` that is failed, not done, and not yet tried at this
        origin/master commit; (the run, origin/master's sha), or None."""
        at = self._has(f"refs/remotes/{self.remote}/master")
        for name in book.guard_recheck:
            run = book.by_name(name)
            if run is None or name not in book.failures_acknowledged:      # the schema refuses both; never assumed
                continue
            if self.marker(name, "done").exists() or not self.marker(name, "failed").exists():
                continue
            pushed = self.on_origin(run)
            if pushed:
                self.done(run, pushed)
                continue
            tried = self.marker(name, "recheck")
            if tried.exists():
                try:
                    if json.loads(tried.read_text(encoding="utf-8")).get("origin_master") == at:
                        continue
                except (OSError, ValueError):
                    pass
            return run, at
        return None

    def recheck_note(self, run: MA.Run, at: str | None, outcome: str, why: str,
                     guard: list[str] | None = None) -> None:
        """The recheck marker `<state>/<run>.recheck`: the outcome at origin/master's commit `at`; `guard`: the guard's
        problems when it was the guard that refused (Q-262: its REFUSED lines go to the status)."""
        self.state.mkdir(parents=True, exist_ok=True)
        doc = {"run": run.name, "origin_master": at, "when": _now(), "outcome": outcome, "reason": why}
        if guard is not None:
            doc["guard"] = list(guard)
        self.marker(run.name, "recheck").write_text(json.dumps(doc, indent=2) + "\n", encoding="utf-8")

    def recheck_status(self) -> dict:
        """(Q-262) Each run the lead lists in `guard_recheck`, its recheck marker as this Mac holds it: `at` (the
        origin/master commit it was made at), `outcome` (passed / refused / waiting -- no marker: not yet tried),
        `detail` (the marker's own outcome), `when`. A refusal by the guard: its reason and the guard's REFUSED lines
        (file, rule and column names and a share: no cell), at most `RECHECK_FINDINGS`, each at most `RECHECK_TEXT`
        long, the rest counted; any other refusal: its reason, every number with a decimal point masked, capped."""
        try:
            listed = self.assignments().guard_recheck
        except Exception:                                      # noqa: BLE001 -- no list readable: none shown
            return {}
        out: dict = {}
        for name in listed:
            try:
                m = json.loads(self.marker(name, "recheck").read_text(encoding="utf-8"))
            except (OSError, ValueError):
                m = None
            if not isinstance(m, dict):
                out[name] = {"at": None, "outcome": "waiting", "detail": None, "when": None}
                continue
            detail = str(m.get("outcome"))
            e = {"at": m.get("origin_master"), "outcome": RECHECK_OUTCOMES.get(detail, "waiting"), "detail": detail,
                 "when": m.get("when")}
            if e["outcome"] == "refused":
                guard = m.get("guard")
                if isinstance(guard, list):
                    lines = [str(x)[:RECHECK_TEXT] for x in guard if str(x).startswith("REFUSED ")]
                    e.update(reason=GUARD_REFUSED.rstrip(": "), findings=lines[:RECHECK_FINDINGS],
                             findings_more=max(0, len(lines) - RECHECK_FINDINGS),
                             other_guard_problems=len(guard) - len(lines))
                else:
                    e["reason"] = _DECIMAL.sub("<x>", str(m.get("reason", "")))[:RECHECK_TEXT]
            out[name] = e
        return out

    def recheck_refused(self, run: MA.Run, at: str | None, why: str, guard: list[str] | None = None) -> int:
        """A re-checked run refused, loudly: its recheck marker says so (its failure marker, the first refusal's
        record, is never rewritten); not tried again until origin/master moves."""
        self.recheck_note(run, at, "refused", why, guard)
        self._reason = f"{run.name}: recheck refused: {why}"
        bar = "=" * 100
        self.say(bar)
        self.say(f"RECHECK REFUSED: {run.name} ({run.task}) -- {why}")
        self.say("Nothing was pushed and nothing re-run; it is not tried again until origin/master moves. Tell the "
                 "lead.")
        self.say(bar)
        return FAILED

    def recheck(self, run: MA.Run, at: str | None) -> int:
        """(l): the guard again on the files `run` already computed, then the push; nothing is recomputed."""
        self.trace.append("recheck")
        self._run_name = run.name
        self.say(f"RECHECK {run.name} ({run.task}): listed in guard_recheck by the lead; its computed files "
                 "through the guard again, nothing recomputed")
        self.state.mkdir(parents=True, exist_ok=True)

        def note(outcome: str, why: str) -> None:
            self.recheck_note(run, at, outcome, why)

        def refuse(why: str, guard: list[str] | None = None) -> int:
            return self.recheck_refused(run, at, why, guard)

        try:
            failed = json.loads(self.marker(run.name, "failed").read_text(encoding="utf-8"))
        except (OSError, ValueError) as exc:
            return refuse(f"its failure marker cannot be read ({exc})")
        if not str(failed.get("reason", "")).startswith(GUARD_REFUSED):
            return refuse("its failure was not the price-level guard's refusal: only a guard refusal is re-checked, "
                          "and no failed run is ever re-run")
        if failed.get("commit") != run.commit:
            return refuse(f"its failure was marked at {failed.get('commit')!r}, not the assignment's {run.commit}")
        wt, log = self.runs / run.name, self.runs / f"{run.name}.log"
        if not wt.is_dir() or not log.is_file():
            return refuse(f"its checkout or log is gone ({wt}, {log}): there are no computed files to re-check")
        lines = log.read_text(encoding="utf-8", errors="replace").splitlines()
        if not lines or lines[-1].strip() != "EXIT 0":
            return refuse(f"its log does not end 'EXIT 0' (its last line: {(lines or [''])[-1]!r})")
        bad = self.file_problems(run, wt)
        if bad:
            return refuse("the run's files are not the assignment's: " + "; ".join(bad))
        refused_files = failed.get("files")
        if refused_files is not None:
            now = {p: _sha256(wt / p) for p in sorted(MA.expected_files(run))}
            if now != refused_files:
                return refuse("the run's files differ from those the guard refused (their sha256 in the failure "
                              "marker)")
        if failed.get("log_sha256") is not None and failed["log_sha256"] != _sha256(log):
            return refuse("the run's log differs from the one beside the files the guard refused (its sha256 in the "
                          "failure marker)")
        ended = log.stat().st_mtime_ns
        later = [p for p in sorted(MA.expected_files(run)) if (wt / p).stat().st_mtime_ns > ended]
        if later:
            return refuse(f"the run's files {later} were modified after its log's last line ('EXIT 0') was written: "
                          "they are not the files the run computed")
        try:
            marked = datetime.fromisoformat(str(failed.get("when")))
        except ValueError:
            marked = None
        if marked is None or marked.tzinfo is None:
            return refuse(f"its failure marker's time {failed.get('when')!r} cannot be read: the log cannot be dated "
                          "against the refusal")
        if ended > (marked.timestamp() + 1.0) * 1e9:          # `when` is to the second: one second's allowance
            return refuse("its log was modified after the failure was marked (the marker's `when`): the log and the "
                          "files are not dated by the run")
        computed = datetime.fromtimestamp(ended / 1e9, timezone.utc).replace(microsecond=0).isoformat()
        pkg = self.record_and_index(run, wt, log, extra={
            "finished": computed, "guard_recheck": {
                "finished_is": "the computation's end: the write time of the log's last line, 'EXIT 0'",
                "rechecked": _now(), "failed_when": failed.get("when"), "origin_master": at,
                "files_matched_marker": refused_files is not None, "files_not_newer_than_log": True}})
        bad = self.guard(run, pkg.guard_idx)
        if bad:
            return refuse("the price-level guard refused the run's files again: " + "; ".join(bad), bad)
        if pkg.problems:
            return refuse("; ".join(pkg.problems))
        rc = self.commit_and_push(run, pkg, what="exit 0, re-checked by the guard (Q-243)",
                                  done={"guard_recheck": {"failed_when": failed.get("when"), "origin_master": at}})
        note("pushed" if rc == OK else "push failed", "the guard passed" + ("" if rc == OK else "; the push failed"))
        return rc

    # ------------------------------------------------------------------------------- (n) an unpushed branch
    def recheck_outcome(self, run: MA.Run) -> str | None:
        try:
            return json.loads(self.marker(run.name, "recheck").read_text(encoding="utf-8")).get("outcome")
        except (OSError, ValueError, AttributeError):
            return None

    def next_unpushed(self, book: MA.Book) -> MA.Run | None:
        """(n): the first run with a local `mac/<run>` that origin does not have, to be pushed now -- a run with no
        failure marker, or a re-checked run (listed by the lead, acknowledged) whose recheck marker says its push
        failed. A branch origin has is never altered: it is marked done."""
        for r in book.runs:
            if self.marker(r.name, "done").exists() or not self.local(r):
                continue
            pushed = self.on_origin(r)
            if pushed:
                self.say(f"mac/{r.name} is on {self.remote} ({pushed[:12]}): never altered; marked done")
                self.done(r, pushed)
                continue
            if self.marker(r.name, "failed").exists():
                if r.name not in book.guard_recheck or r.name not in book.failures_acknowledged:
                    continue                                    # a failure is never taken up by itself
                if self.recheck_outcome(r) != "push failed":
                    continue
            return r
        return None

    def _extract(self, sha: str, dst: Path) -> None:
        """The blob `sha` written to `dst`, byte for byte (streamed)."""
        dst.parent.mkdir(parents=True, exist_ok=True)
        env = {**os.environ, "GIT_TERMINAL_PROMPT": "0"}
        with open(dst, "wb") as f:
            out = subprocess.run(["git", "cat-file", "blob", sha], cwd=self.repo, stdout=f, stderr=subprocess.PIPE,
                                 env=env, timeout=600)
        if out.returncode:
            raise RuntimeError(f"git cat-file blob {sha}: {out.stderr.decode('utf-8', 'replace').strip()}")

    def republish(self, run: MA.Run) -> int:
        """(n): an unpushed `mac/<run>` -- compressed: the guard again on its decompressed CSVs, then the push of the
        same commit; plain (made before Q-258): rebuilt compressed from its own blobs, the guard again, then the push."""
        ref = f"refs/heads/mac/{run.name}"
        commit = self.local(run)
        assert commit is not None
        at = self._has(f"refs/remotes/{self.remote}/master")
        rechecked = self.marker(run.name, "failed").exists()     # a re-checked run's push (next_unpushed)

        def refuse(why: str, record: dict | None = None, guard: list[str] | None = None) -> int:
            if rechecked:                                         # its failure marker is the first refusal's record
                return self.recheck_refused(run, at, why, guard)
            extra = None
            if isinstance(record, dict) and isinstance(record.get("files"), dict):
                extra = {"files": record["files"], "log_sha256": record.get("log_sha256")}
            return self.fail(run, why, extra=extra)

        def pushed(rc: int) -> int:
            if rechecked:
                self.recheck_note(run, at, "pushed" if rc == OK else "push failed",
                                  "the unpushed branch: the guard passed" + ("" if rc == OK else "; the push failed"))
            return rc

        src = self.tmp / f"{run.name}.unpushed"
        if src.exists():
            shutil.rmtree(src)
        src.mkdir(parents=True)
        entries: dict[str, str] = {}
        for rec in filter(None, self.git("ls-tree", "-r", "-z", "--full-tree", commit).stdout.decode("utf-8")
                          .split("\0")):
            meta, path = rec.split("\t", 1)
            mode, kind, sha = meta.split()
            if mode != "100644" or kind != "blob":
                return refuse(f"the unpushed branch {ref} holds {path}, not a plain file (mode {mode}, {kind})")
            entries[path] = sha
        expected = MA.expected_files(run)
        manifests = expected - set(run.outputs)
        plain = expected | {LOG, RECORD}
        packed = manifests | {o + MT.GZ_SUFFIX for o in run.outputs} | {LOG, RECORD}
        have = set(entries)
        if have not in (plain, packed):
            return refuse(f"the unpushed branch {ref} holds {sorted(have)}, not {sorted(packed)} (nor the plain form "
                          "an agent before Q-258 made)")
        for p, sha in entries.items():
            self._extract(sha, src / p)
        try:
            record = json.loads((src / RECORD).read_text(encoding="utf-8"))
        except (OSError, ValueError) as exc:
            return refuse(f"the unpushed branch's {RECORD} cannot be read ({exc})")
        if not isinstance(record, dict) or not MA.same_identity(record.get("assignment") or {}, run.as_dict()):
            return refuse(f"the unpushed branch's {RECORD} is not origin/master's assignment for {run.name}")
        files = record.get("files") if isinstance(record.get("files"), dict) else {}
        if record.get("log_sha256") != _sha256(src / LOG):
            return refuse(f"the unpushed branch's {LOG} does not match its record's sha256", record)
        if run.is_check:                                          # (q): the text guard and the guard again, then the push
            check = record.get("check") if isinstance(record.get("check"), dict) else {}
            bad = self.check_texts((src / LOG).read_text(encoding="utf-8", errors="replace"), check)
            bad += self.guard(run, self.build_index(run, {LOG: src / LOG, RECORD: src / RECORD}))
            if bad:
                return refuse(CHECK_GUARD_REFUSED + "; ".join(bad), record)
            self.no_supply_shipped(run, entries)
            return pushed(self._push_and_mark(run, ref, commit))
        if have == plain:                                         # made before Q-258: rebuilt compressed
            self.trace.append("rebuild")
            self.say(f"REBUILD mac/{run.name}: the unpushed commit {commit[:12]} holds the plain CSVs; its outputs are "
                     "compressed from its own blobs (Q-258), the guard again, then the push")
            off = [p for p in sorted(expected) if files.get(p) != _sha256(src / p)]
            if off:
                return refuse(f"the unpushed branch's files {off} do not match its record's sha256", record)
            bad = self.manifest_problems(run, src)
            if bad:
                return refuse("the unpushed branch's files are not the assignment's: " + "; ".join(bad), record)
            pkg = self.record_and_index(run, src, src / LOG, base=record, extra={"rebuilt": {
                "from_commit": commit, "when": _now(),
                "why": "an unpushed commit in the plain form (an agent before Q-258); its outputs compressed from "
                       "its own blobs"}})
            bad = self.guard(run, pkg.guard_idx)
            if bad:
                return refuse(GUARD_REFUSED + "; ".join(bad), record, bad)
            if pkg.problems:
                return refuse("; ".join(pkg.problems), record)
            return pushed(self.commit_and_push(run, pkg, what="exit 0, rebuilt compressed from an unpushed commit "
                                                              f"{commit[:12]} (Q-258)"))
        comp = record.get("compressed") if isinstance(record.get("compressed"), dict) else {}
        for o in sorted(run.outputs):
            info = comp.get(o) if isinstance(comp.get(o), dict) else {}
            gz = src / (o + MT.GZ_SUFFIX)
            if info.get("gz_sha256") != _sha256(gz):
                return refuse(f"{o}{MT.GZ_SUFFIX} does not match its record's compressed sha256", record)
            try:
                raw_sha, _ = MT.gunzip_file(gz, src / o)
            except MT.TransportError as exc:
                return refuse(f"{o}{MT.GZ_SUFFIX}: {exc}", record)
            if raw_sha != info.get("raw_sha256") or raw_sha != files.get(o):
                return refuse(f"{o}{MT.GZ_SUFFIX} does not decompress to its record's raw sha256", record)
            if gz.stat().st_size > self.gz_limit:
                return refuse(f"{TOO_LARGE}{o}{MT.GZ_SUFFIX} is {gz.stat().st_size} bytes, over the limit of "
                              f"{self.gz_limit} bytes", record)
        off = [p for p in sorted(manifests) if files.get(p) != _sha256(src / p)]
        if off:
            return refuse(f"the unpushed branch's manifests {off} do not match its record's sha256", record)
        bad = self.manifest_problems(run, src)
        if bad:
            return refuse("the unpushed branch's files are not the assignment's: " + "; ".join(bad), record)
        raw = {p: src / p for p in expected}
        raw[LOG], raw[RECORD] = src / LOG, src / RECORD
        bad = self.guard(run, self.build_index(run, raw))        # the raw CSVs, decompressed, as at (e)
        if bad:
            return refuse(GUARD_REFUSED + "; ".join(bad), record, bad)
        return pushed(self._push_and_mark(run, ref, commit))

    def _push_and_mark(self, run: MA.Run, ref: str, commit: str, done: dict | None = None) -> int:
        try:
            self.push(ref)
        except RuntimeError as exc:
            if isinstance(exc, AgentRefused):
                raise
            size = " -- declined for a file's size (GH001)" if re.search(r"GH001|file size limit", str(exc)) else ""
            self.say(f"the push of {ref} failed{size} ({exc}); it is tried again at the next wake, the guard first")
            return BAD
        self.done(run, commit, done)
        if run.is_check:
            self.say(f"PUSHED mac/{run.name} ({commit[:12]}): a check run's verdict lines, its log's tail and the record. "
                     "Tell the lead it is there.")
        else:
            self.say(f"PUSHED mac/{run.name} ({commit[:12]}): {len(run.outputs)} result file(s) with their manifests, "
                     "the log and the record. Tell the lead it is there.")
        return OK

    # ------------------------------------------------------------------------------------- (h) the heartbeat
    def _log_path(self, lock: dict | None, run: str | None) -> Path | None:
        if lock and isinstance(lock.get("log"), str) and lock["log"]:
            return Path(lock["log"])
        return self.runs / f"{run}.log" if run else None

    def lock_alive(self, lock: dict) -> bool:
        """A held lock whose run shows life: its pid alive, or its log grown within `DEAD_LOG_S`."""
        if pid_alive(lock.get("pid")):
            return True
        log = self._log_path(lock, lock.get("job") if isinstance(lock.get("job"), str) else None)
        age = _age_s(log) if log is not None else None
        return age is not None and age < DEAD_LOG_S

    def status_doc(self, state: str, reason: str, run: str | None = None, exit_code: int | None = None,
                   diagnostics: str | None = None) -> dict:
        """The status as pushed (before `scrub_obj`): small, numbers and names only."""
        if state not in STATES:
            raise ValueError(f"the state {state!r} is not one of {STATES}")
        lock = RL.read()
        run = run or self._run_name or (lock or {}).get("job")
        log = self._log_path(lock if lock and lock.get("job") == run else None, run)
        logd: dict = {"name": None, "size_kb": None, "changed_utc": None, "tail": []}
        if log is not None and log.is_file():
            st = log.stat()
            logd = {"name": log.name, "size_kb": round(st.st_size / 1024, 1),
                    "changed_utc": datetime.fromtimestamp(st.st_mtime, timezone.utc).replace(microsecond=0).isoformat(),
                    "tail": [MC.mask_text(x)[0] for x in tail_lines(log, STATUS_TAIL)]}       # (q): no level
        root = self._child_pid or ((lock or {}).get("pid") if (lock or {}).get("job") == run else None)
        free = RL.available_gb()
        failed = sorted(p.name[:-len(".failed")] for p in self.state.glob("*.failed")) if self.state.is_dir() else []
        return {"schema": 1, "host": self.host, "time_utc": _now(), "state": state, "reason": reason, "run": run,
                "wake_exit": exit_code, "agent_head": self._has("HEAD"), "log": logd,
                "memory": {"free_gb": None if free is None else round(free, 3),
                           "run_tree_rss_gb": _gb(tree_rss_kb(self.table(), root)) if isinstance(root, int) else None,
                           "run": self.mem},
                "lock": lock, "failed_markers": failed, "rechecks": self.recheck_status(),
                "packages": self.packages_status(), "diagnostics": diagnostics}

    def push_status(self, doc: dict) -> str:
        """Push `doc` as `status.json`, the one file of a parentless commit, to `refs/heads/mac/status` -- forced
        with a lease on that ref alone (it carries no result). The commit's sha."""
        if self.remote != REMOTE:
            raise AgentRefused(f"REFUSED: the status goes only to {REMOTE}")
        self.tmp.mkdir(parents=True, exist_ok=True)
        idx, body = self.tmp / f"status.{os.getpid()}.index", self.tmp / f"status.{os.getpid()}.json"
        if idx.exists():
            idx.unlink()
        body.write_text(json.dumps(doc, indent=1, sort_keys=True) + "\n", encoding="utf-8", newline="\n")
        env = self._index_env(idx)
        sha = self.text("hash-object", "-w", "--no-filters", "--", str(body))
        self.git("update-index", "--add", "--cacheinfo", f"100644,{sha},{STATUS_FILE}", env=env)
        tree = self.text("write-tree", env=env)
        msg = f"mac/status: {doc.get('state')} at {doc.get('time_utc')} (scripts/mac_agent.py, the heartbeat)"
        commit = self.text("commit-tree", tree, "-m", msg, env=self._index_env(idx, IDENT))
        tracking = f"refs/remotes/{self.remote}/mac/status"
        err = ""
        for attempt in (1, 2):
            expect = self._has(tracking) or ""
            out = self.git("push", "--porcelain", f"--force-with-lease={STATUS_REF}:{expect}", self.remote,
                           f"{commit}:{STATUS_REF}", check=False)
            if out.returncode == 0:
                self.git("update-ref", tracking, commit, check=False)
                return commit
            err = out.stderr.decode("utf-8", "replace").strip()
            if attempt == 1:                # the lease was stale: read the remote's ref and try once more
                got = self.git("fetch", "--quiet", self.remote, f"+{STATUS_REF}:{tracking}", check=False)
                if got.returncode:
                    self.git("update-ref", "-d", tracking, check=False)
        raise RuntimeError(f"git push of {STATUS_REF}: {err}")

    def write_status(self, state: str, reason: str, run: str | None = None, exit_code: int | None = None,
                     diagnostics: str | None = None) -> dict | None:
        """Write the status to `<state>/status.json` and push it; a failure is said and never stops the wake."""
        try:
            with self._status_lock:
                # Q-265 m-2: the text guard over every string of the doc (a reason or diagnosis may quote a log's
                # line), not only the log tail; its numbers -- a pid, memory, counts -- are the agent's own, kept
                doc = MC.mask_strings(scrub_obj(self.status_doc(state, reason, run, exit_code, diagnostics)))[0]
                self.state.mkdir(parents=True, exist_ok=True)
                (self.state / STATUS_FILE).write_text(json.dumps(doc, indent=1, sort_keys=True) + "\n",
                                                      encoding="utf-8")
                self.push_status(doc)
                self.pushed_status.append(doc)
                return doc
        except AgentRefused:
            raise
        except Exception as exc:                               # noqa: BLE001 -- the heartbeat never stops a wake
            self._say(f"mac_agent: the status was not pushed (the wake goes on): {exc}")
            return None

    def end_status(self, rc: int) -> dict | None:
        """The status at the end of a wake, from its exit and what it said."""
        lock = RL.read()
        run = self._run_name
        if rc == FAILED:
            state = "failed"
        elif rc == OK:
            state = "idle"
        elif rc == HELD and lock is not None and self.lock_alive(lock):
            state, run = "running", lock.get("job")
        else:
            state = "blocked"
        reason = (self._reason if state == "failed" else None) or self._last_said or ""
        return self.write_status(state, reason, run=run, exit_code=rc, diagnostics=self._diagnostics)

    # ----------------------------------------------------------------------------------- (j) the run's memory
    def sample(self) -> dict:
        """One sample of the run's memory: its process-tree RSS (from run_clean's process) and the free memory."""
        free = RL.available_gb()
        kb = tree_rss_kb(self.table(), self._child_pid) if self._child_pid is not None else None
        m = dict(self.mem or {"peak_rss_gb": None, "free_low_gb": None, "samples": 0, "sample_s": self.sample_s})
        m["samples"] += 1
        if kb is not None:
            g = _gb(kb)
            m["peak_rss_gb"] = g if m["peak_rss_gb"] is None else max(m["peak_rss_gb"], g)
        if free is not None:
            f = round(free, 3)
            m["free_low_gb"] = f if m["free_low_gb"] is None else min(m["free_low_gb"], f)
        self.mem = m
        return m

    @contextlib.contextmanager
    def monitor(self, run: str) -> Iterator[None]:
        """During a run: a memory sample every `sample_s` seconds and a status push every `heartbeat_s`."""
        self.mem = None
        stop = threading.Event()

        def loop() -> None:
            last = time.monotonic()
            while not stop.wait(self.sample_s):
                try:
                    self.sample()
                    if time.monotonic() - last >= self.heartbeat_s:
                        last = time.monotonic()
                        self.write_status("running", f"{run} is running", run=run)
                except Exception as exc:                       # noqa: BLE001 -- the thread never stops the run
                    self._say(f"mac_agent: the status thread: {exc}")

        self.sample()
        t = threading.Thread(target=loop, name="mac-agent-status", daemon=True)
        t.start()
        try:
            yield
        finally:
            stop.set()
            t.join(timeout=120)
            self.sample()
            self._child_pid = None

    # ------------------------------------------------------------------------------- (i) its own dead run
    def dead_own_run(self, lock: dict) -> str | None:
        """Why `lock` is this host's agent's own run that died (its pid not alive, its log unchanged `DEAD_LOG_S`
        seconds), or None -- never for another holder, a live pid, or a log that grows."""
        if lock.get("holder") != self.own_holder:
            return None
        job = lock.get("job")
        if not isinstance(job, str) or not MA.NAME.fullmatch(job):
            return None
        pid = lock.get("pid")
        if pid is not None and pid_alive(pid):
            return None
        if pid is None:                     # run_clean died before it recorded the command's pid
            try:
                started = datetime.fromisoformat(lock["start"])
            except (KeyError, TypeError, ValueError):
                return None
            if (datetime.now(timezone.utc) - started).total_seconds() < DEAD_LOG_S:
                return None
        log = self._log_path(lock, job)
        age = _age_s(log) if log is not None else None
        if age is not None and age < DEAD_LOG_S:
            return None
        last = (tail_lines(log, 1) or [""])[0] if log is not None else ""
        grew = "no log" if age is None else f"its log unchanged for {age / 60:.0f} minutes"
        if re.fullmatch(r"EXIT -?\d+", last):
            return (f"died without releasing the lock: its log ends {last!r} but run_clean never released the lock "
                    f"held by this host's agent ({grew})")
        return (f"died without EXIT: the run lock is held by this host's agent, the run's pid is "
                f"{'not recorded' if pid is None else 'not alive'}, {grew}")

    def diagnose(self, lock: dict, why: str) -> str:
        """Read-only diagnostics of a dead run, each command with a time limit (a missing tool noted, never fatal);
        each section at most `DIAG_LINES` lines; scrubbed."""
        job = lock.get("job")
        log = self._log_path(lock, job)
        now = datetime.now(timezone.utc)
        try:
            start = datetime.fromisoformat(lock["start"])
        except (KeyError, TypeError, ValueError):
            start = now - timedelta(hours=24)
        age = _age_s(log) if log is not None else None
        end = min(now, now - timedelta(seconds=age or 0) + timedelta(minutes=5))
        loc = "%Y-%m-%d %H:%M:%S"
        s_loc, e_loc = start.astimezone().strftime(loc), end.astimezone().strftime(loc)
        out = [f"== diagnostics of {job} by scripts/mac_agent.py at {_now()} on {self.host}", f"== why: {why}",
               "== the lock", json.dumps(lock, indent=1, sort_keys=True)]
        if log is not None and log.is_file():
            out += [f"== the log {log.name}: {log.stat().st_size / 1024:.1f} KB; its last {STATUS_TAIL} lines",
                    *tail_lines(log, STATUS_TAIL)]
        else:
            out += [f"== the log: not found ({log})"]
        pid = lock.get("pid")
        pred = ('eventMessage CONTAINS[c] "jetsam" OR eventMessage CONTAINS[c] "memorystatus" OR '
                f'eventMessage CONTAINS "{LABEL}"' + (f' OR eventMessage CONTAINS "{pid}"' if isinstance(pid, int)
                                                      else ""))
        out += self._section(f"log show (jetsam, memorystatus, the agent's label, the pid) from {s_loc} to {e_loc}",
                             ["log", "show", "--style", "compact", "--start", s_loc, "--end", e_loc, "--predicate",
                              pred], 180, last=True)
        out += self._reports(start)
        out += self._section("pmset -g log: sleep and wake", ["pmset", "-g", "log"], 120, last=True,
                             keep=re.compile(r"\b(Sleep|Wake|DarkWake)\b"))
        out += self._section("last -10", ["last", "-10"], 30)
        out += self._section("sysctl hw.memsize", ["sysctl", "hw.memsize"], 30, gb=True)
        out += self._section("memory_pressure", ["memory_pressure"], 60)
        return scrub("\n".join(line[:300] for line in out)) + "\n"

    def _section(self, title: str, argv: list[str], timeout: float, *, last: bool = False,
                 keep: re.Pattern | None = None, gb: bool = False) -> list[str]:
        rc, text = self.sh(argv, timeout)
        lines = text.splitlines()
        if keep is not None and rc is not None:
            lines = [x for x in lines if keep.search(x)]
        if gb:                              # the size in GB: the raw byte count is a long number, scrubbed
            m = re.search(r"(\d{6,})", text)
            if m:
                lines.append(f"(= {int(m.group(1)) / 2**30:.1f} GB)")
        lines = lines[-DIAG_LINES:] if last else lines[:DIAG_LINES]
        return [f"== {title} (exit {rc})", *(lines or ["(no output)"])]

    def _reports(self, start: datetime) -> list[str]:
        out = ["== the newest DiagnosticReports entries"]
        entries: list[tuple[float, Path]] = []
        for d in self.report_dirs:
            try:
                entries += [(p.stat().st_mtime, p) for p in d.iterdir() if p.is_file()]
            except OSError as exc:
                out.append(f"({d}: not read: {type(exc).__name__})")
        entries.sort(key=lambda e: e[0], reverse=True)
        for mt, p in entries[:10]:
            when = datetime.fromtimestamp(mt, timezone.utc).replace(microsecond=0).isoformat()
            out.append(f"{when}  {p.name}  {p.stat().st_size / 1024:.1f} KB")
        jet = [p for mt, p in entries if "jetsam" in p.name.lower() and mt >= start.timestamp() - 60]
        if jet:
            out.append(f"== the newest JetsamEvent since the run started: {jet[0].name}, its first {DIAG_LINES} lines")
            try:
                with open(jet[0], "rb") as f:
                    out += f.read(1 << 16).decode("utf-8", "replace").splitlines()[:DIAG_LINES]
            except OSError as exc:
                out.append(f"(not read: {type(exc).__name__})")
        else:
            out.append("(no JetsamEvent since the run started)")
        return out

    def bury(self, lock: dict, why: str) -> int:
        """This host's agent's own run died: diagnose it, mark it failed (never re-run until the lead acknowledges
        it), release the lock through run_lock with the reason recorded, and report `failed`."""
        job = lock["job"]
        self._run_name = job
        self.say(f"DEAD RUN {job}: {why}; diagnosing (read-only)")
        diag = self.diagnose(lock, why)
        self.state.mkdir(parents=True, exist_ok=True)
        diag_path = self.state / f"{job}.diag.txt"
        diag_path.write_text(diag, encoding="utf-8")
        self._diagnostics = diag
        self.git("fetch", "--quiet", self.remote, check=False)       # the run's commit: offline, as last fetched
        try:
            run = self.assignments().by_name(job)
        except (MA.AssignmentError, RuntimeError, OSError, subprocess.SubprocessError):
            run = None
        log = self._log_path(lock, job)
        tail = [scrub(x) for x in tail_lines(log, TAIL)] if log is not None else []
        reason = f"{why}; diagnostics in {diag_path}"
        if self.marker(job, "failed").exists():
            self._reason = f"{job}: {reason} (its failure marker was already written)"
        else:
            self._failed(job, run.commit if run else None, lock.get("task"), reason, tail,
                         extra={"diagnosis_file": str(diag_path), "diagnosis": diag, "lock": lock})
        if RL.read() != lock:
            self.say("the run lock changed while the run was diagnosed: it is not touched")
            return FAILED
        with open(self.state / "lock-releases.jsonl", "a", encoding="utf-8") as f:
            f.write(json.dumps({"when": _now(), "job": job, "holder": lock.get("holder"), "reason": reason,
                                "lock": lock}, sort_keys=True) + "\n")
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            rc = RL.main(["release", "--job", job])
        self.say(f"run_lock release --job {job}: exit {rc}, {buf.getvalue().strip()} (reason: {why})")
        return FAILED

    # ------------------------------------------------------------------------- (r), (s) its own pinned packages
    def short_of(self, pins: dict[str, tuple[str, tuple[str, ...]]]) -> list[str]:
        """Each pinned package not installed at its pinned version in this interpreter, in words (empty: none)."""
        out = []
        for name, (version, _) in sorted(pins.items()):
            try:
                got = self.version_of(name)
            except Exception as exc:                           # noqa: BLE001 -- unreadable: short, said
                got = f"unreadable ({type(exc).__name__})"
            if got != version:
                out.append(f"{name} {got or 'missing'} (pinned {version})")
        return out

    def short_pins(self, pins: dict[str, tuple[str, tuple[str, ...]]]) -> list[str]:
        """The names of the pins not installed at their version in this interpreter (an unreadable one included)."""
        out = []
        for name, (version, _) in sorted(pins.items()):
            try:
                got = self.version_of(name)
            except Exception:                                  # noqa: BLE001 -- unreadable: short
                got = None
            if got != version:
                out.append(name)
        return out

    def packages_status(self) -> dict | None:
        """The last provisioning outcome as this Mac holds it (`<state>/packages.json`), for the status (h)."""
        try:
            doc = json.loads((self.state / PACKAGES_MARKER).read_text(encoding="utf-8"))
        except (OSError, ValueError):
            return None
        return doc if isinstance(doc, dict) else None

    def provision(self) -> dict | None:
        """(r) The pinned packages checked and, when short, installed once from origin/master's file; the outcome
        (also `self.packages` and the marker). None when the lock is held, or cannot be taken for pip: nothing is
        installed under a run, and no run starts on this wake (s).

        pip reads only `render_pins` of the judged pins (B-1); it runs under the agent's own take of the run lock,
        released after the check that follows (m-2); after a failed or interrupted install (the marker left `failed`
        or `installing`) the pins that install was for are installed again with `--force-reinstall` whatever version
        reads now (m-3)."""
        self.provision_calls += 1
        held = RL.read()
        if held is not None:                                   # the wake only calls it with the lock free: said
            self.say(f"the pinned packages are not checked: the run lock is held ({RL.describe(held)}); nothing is "
                      "installed under a run")
            return None
        prev = self.packages_status()
        doc: dict = {"file": PACKAGES_REL, "file_sha256": None, "when": _now(), "machine": PF.machine(),
                     "origin_master": self._has(f"refs/remotes/{self.remote}/master"), "state": None, "reason": None,
                     "pinned": {}, "short": [], "short_names": [], "forced": [], "after_failure": None,
                     "pip_file_sha256": None, "pip_pid": None, "short_after": None, "pip_exit": None, "pip_tail": []}

        def mark(state: str, reason: str | None = None) -> None:
            doc.update(state=state, reason=reason)
            self.state.mkdir(parents=True, exist_ok=True)
            (self.state / PACKAGES_MARKER).write_text(json.dumps(doc, indent=2, sort_keys=True) + "\n",
                                                      encoding="utf-8")

        def outcome(state: str, reason: str | None = None) -> dict:
            mark(state, reason)
            self.packages = doc
            pinned = ", ".join(f"{n} {v}" for n, v in doc["pinned"].items())
            if state == "satisfied":
                self.say(f"packages: {pinned} as pinned ({PACKAGES_REL}; machine {doc['machine']})")
            elif state == "installed":
                forced = f", reinstalled by force after {doc['after_failure']}" if doc["forced"] else ""
                self.say(f"PACKAGES INSTALLED: {pinned} from {PACKAGES_REL} (pip exit 0, each checked again{forced})")
            else:
                self.say(f"PACKAGES {state.upper()}: {reason} -- no run starts while they are short; tried again at "
                         "the next wake whose lock is free, never again on this one")
            return doc

        if self.python != sys.executable:
            return outcome("refused", f"the run's interpreter {self.python} is not the agent's own {sys.executable}: "
                                      "the check after pip would read another environment")
        got = self.git("show", f"{self.remote}/master:{PACKAGES_REL}", check=False)
        if got.returncode:
            return outcome("refused", f"{self.remote}/master has no {PACKAGES_REL}")
        data = got.stdout
        doc["file_sha256"] = hashlib.sha256(data).hexdigest()
        try:
            pins = parse_packages(data)
        except PackageFileError as exc:
            return outcome("refused", f"{PACKAGES_REL} is refused, pip is not called: {exc}")
        self._pins = pins
        doc["pinned"] = {n: v for n, (v, _) in sorted(pins.items())}
        doc["short"] = self.short_of(pins)
        forced: list[str] = []
        if isinstance(prev, dict) and prev.get("state") in ("failed", "installing"):          # m-3
            earlier = prev.get("short_names")
            forced = sorted(set(earlier if isinstance(earlier, list) else pins) & set(pins))
            doc["after_failure"] = f"an install left {prev.get('state')} at {prev.get('when')}"
        todo = sorted(set(self.short_pins(pins)) | set(forced))
        doc["short_names"], doc["forced"] = todo, forced
        if not todo:
            return outcome("satisfied")
        self.tmp.mkdir(parents=True, exist_ok=True)
        req = self.tmp / "mac_packages.txt"
        pip_file = render_pins(pins, todo)
        req.write_bytes(pip_file)                              # B-1: the judged pins re-made, never the file's bytes
        doc["pip_file_sha256"] = hashlib.sha256(pip_file).hexdigest()
        if not self.take_provision_lock():                     # m-2: pip runs under the agent's own take
            return None
        mark("installing")                                     # left so if the wake dies inside pip (m-3)

        def pip_started(pid: int) -> None:                     # n-1: pip's own pid in the lock and the marker, so a
            self._lock_call("set-pid", "--job", PROVISION_JOB, "--pid", str(int(pid)))   # pip outliving the agent
            doc["pip_pid"] = int(pid)                                                     # keeps the lock held
            mark("installing")

        self.say(f"packages short: {doc['short']}{' (forced: ' + str(forced) + ')' if forced else ''}; pip installs "
                 f"{todo} from {PACKAGES_REL}'s judged pins alone, hash-checked, once")
        try:
            try:
                rc, text = self.installer(pip_argv(self.python, req, force=bool(forced)), PIP_TIMEOUT_S, self.tmp,
                                          pip_started)
            except Exception as exc:                           # noqa: BLE001 -- an installer that raises: failed
                rc, text = None, f"pip raised {type(exc).__name__}: {exc}"
            lines = [x.rstrip()[:300] for x in str(text or "").splitlines() if x.strip()]
            doc["pip_exit"], doc["pip_tail"] = rc, lines[-PIP_TAIL:]
            after = self.short_of(pins)
            doc["short_after"] = after
        finally:
            self.release_provision()
        if rc != 0:
            what = "pip did not finish" if rc is None else f"pip exited {rc}"
            if "DO NOT MATCH THE HASHES" in str(text).upper():
                what += " (a hash mismatch: a downloaded wheel is not the pinned digest)"
            return outcome("failed", f"{what}: {(lines or ['(no output)'])[-1][:300]}; short after it: {after}")
        if after:
            return outcome("failed", f"pip exited 0 but the packages are still short after it: {after}")
        return outcome("installed")

    def _lock_call(self, *argv: str) -> tuple[int, str]:
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            rc = RL.main(list(argv))
        return rc, buf.getvalue().strip()

    def take_provision_lock(self) -> bool:
        """m-2: the run lock taken for pip (job `PROVISION_JOB`, this host's agent, its pid), so nothing starts against
        a half-replaced package; False (said) when it cannot be taken."""
        rc, out = self._lock_call("take", "--job", PROVISION_JOB, "--task", PROVISION_TASK, "--holder", self.own_holder,
                                  "--hours", repr(round(PIP_TIMEOUT_S / 3600 + 0.25, 3)), "--mem-gb", "0.5",
                                  "--cmd", f"pip install -r <the agent's copy of {PACKAGES_REL}'s judged pins>")
        if rc == 0:
            self._lock_call("set-pid", "--job", PROVISION_JOB, "--pid", str(os.getpid()))
            return True
        self.say(f"the pinned packages are not installed now: the run lock was not taken for pip ({out}); no run "
                 "starts on this wake")
        return False

    def release_provision(self) -> None:
        rc, out = self._lock_call("release", "--job", PROVISION_JOB)
        if rc:
            self.say(f"the provisioning lock was not released ({out})")

    def stale_provision_lock(self, held: dict | None) -> bool:
        """n-1: True only for this agent's own provisioning lock whose process is gone -- job `PROVISION_JOB` (a name
        the schema refuses for a run), task `PROVISION_TASK`, this host's agent as holder, and its recorded pid (pip's
        own once pip started, else the agent's) not alive. A live pid -- a pip that outlived its wake -- keeps it held
        (said); anything else is never released here."""
        if not (isinstance(held, dict) and held.get("job") == PROVISION_JOB and held.get("task") == PROVISION_TASK
                and held.get("holder") == self.own_holder):
            return False
        if pid_alive(held.get("pid")):
            self.say(f"the provisioning lock is kept: its process (pid {held.get('pid')}) is still alive -- a pip "
                     "install of an earlier wake still runs")
            return False
        return True

    def release_provision_lock(self, held: dict) -> dict | None:
        """An earlier wake of this agent ended inside pip and left its provisioning lock, its process gone
        (`stale_provision_lock`). Only this agent takes that job, and one wake runs at a time (`single_instance`, held
        now), so it is stale: released, the reason recorded in `lock-releases.jsonl`. The marker it left
        (`installing`) makes the next install forced (m-3). The lock as it is after (None when released)."""
        why = "an earlier wake of the agent ended inside its pip install and left the provisioning lock (pid not alive)"
        self.state.mkdir(parents=True, exist_ok=True)
        with open(self.state / "lock-releases.jsonl", "a", encoding="utf-8") as f:
            f.write(json.dumps({"when": _now(), "job": PROVISION_JOB, "holder": held.get("holder"), "reason": why,
                                "lock": held}, sort_keys=True) + "\n")
        rc, out = self._lock_call("release", "--job", PROVISION_JOB)
        self.say(f"run_lock release --job {PROVISION_JOB}: exit {rc}, {out} (reason: {why})")
        return RL.read()

    def packages_short(self) -> str | None:
        """(s) Why a run may not start now for the pinned packages, or None: they were not checked on this wake, the
        file was refused, the install failed on this wake, or a package is not at its pin now."""
        p = self.packages
        if p is None or self._pins is None and p.get("state") not in ("refused", "failed"):
            return "they were not checked on this wake (its run lock was held at its start)"
        if p.get("state") == "refused":
            return f"the package file is refused: {p.get('reason')}"
        if p.get("state") == "failed":
            return f"their install failed on this wake: {p.get('reason')}"
        short = self.short_of(self._pins or {})
        return f"short now: {short}" if short else None

    # ----------------------------------------------------------------------------------- (k) the self-update
    def self_update(self) -> int | None:
        """`git pull --ff-only origin master` on a clean tree on master; None to go on, or the wake's exit."""
        if not self.update:
            return None
        branch = self.git("symbolic-ref", "--quiet", "--short", "HEAD", check=False).stdout.decode().strip()
        if branch != "master":
            self.say(f"REFUSED self-update: the agent's tree is on {branch or 'a detached HEAD'}, not master; nothing "
                     "started (the operator puts it back on master)")
            return BAD
        dirty = self.text("status", "--porcelain", "--untracked-files=no")
        if dirty:
            self.say(f"REFUSED self-update: the agent's tree has changed tracked files ({dirty.splitlines()[:5]}); "
                     "nothing started (the operator restores them)")
            return BAD
        old = self._has("HEAD")
        out = self.git("pull", "--ff-only", "--quiet", self.remote, "master", check=False)
        if out.returncode:
            self.say("REFUSED self-update: git pull --ff-only failed (not a fast-forward?): "
                     f"{out.stderr.decode('utf-8', 'replace').strip()[:300]}; nothing started")
            return BAD
        new = self._has("HEAD")
        if new == old or old is None or new is None:
            return None
        changed = self.text("diff", "--name-only", old, new, "--", *AGENT_CODE).splitlines()
        if changed:
            self.say(f"UPDATED the agent's tree {old[:12]} -> {new[:12]}; its code changed ({len(changed)} file(s) "
                     "under scripts/ or extended/): nothing starts now, the new code runs from the next wake")
            return OK
        self.say(f"updated the agent's tree {old[:12]} -> {new[:12]} (no code changed)")
        return None

    # ------------------------------------------------------------------------------------------------------ status
    def status(self) -> int:
        RL.status(None)
        self.say(f"state folder {self.state}{' (STOP present)' if (self.state / 'STOP').exists() else ''}")
        for p in sorted(self.state.glob("*.done")) + sorted(self.state.glob("*.failed")) + \
                sorted(self.state.glob("*.recheck")):
            self.say(f"  {p.name}")
        try:
            last = json.loads((self.state / STATUS_FILE).read_text(encoding="utf-8"))
            self.say(f"the last status written: {last.get('state')} at {last.get('time_utc')} -- {last.get('reason')}")
        except (OSError, ValueError):
            self.say("no status written yet")
        pk = self.packages_status()                    # (r): the last provisioning outcome
        self.say("the pinned packages: not checked yet" if pk is None else
                 f"the pinned packages ({PACKAGES_REL}): {pk.get('state')} at {pk.get('when')}"
                 + (f" -- {pk.get('reason')}" if pk.get("reason") else ""))
        try:
            book = self.assignments()
        except (MA.AssignmentError, RuntimeError) as exc:
            self.say(f"the assignment file (as last fetched) is refused: {exc}")
            return BAD
        todo = [r.name for r in book.runs if not (self.marker(r.name, "done").exists()
                                                  or self.marker(r.name, "failed").exists())]
        self.say(f"assignments as last fetched: {len(book.runs)}; not done or failed: {todo}")
        return OK


def plist(repo: Path = ROOT, runs: Path = RUNS_DIR, python: str = sys.executable) -> bytes:
    """The launchd timer: every `INTERVAL_S` seconds (and at load), under `caffeinate -i` so the Mac does not idle-sleep
    during a run; its output appended to `<RUNS_DIR>/mac-agent/agent.log`.

    Two keys (the Mac self-report), from launchd.plist(5):
    - `AbandonProcessGroup` true: "When a job dies, launchd kills any remaining processes with the same process group
      ID as the job. Setting this key to true disables that behavior." The agent waits on its run (`_run_clean_child`
      returns only after `wait()`), so at a normal end nothing of the run is left; if the agent itself is killed, the
      run is no longer killed with it -- it finishes under run_clean, which writes `EXIT` and releases the lock, and
      the next wake reports it (a run that outlived its agent is a failure marker, never published by itself).
    - `ProcessType` `Interactive`: unset (= `Standard`) "the system will apply light resource limits to the job,
      throttling its CPU usage and I/O bandwidth"; "Interactive jobs run with the same resource limitations as apps,
      that is to say, none." No key that disables a system protection (memory limits and jetsam still apply)."""
    state = Path(runs) / STATE_NAME
    return plistlib.dumps({
        "Label": LABEL,
        "AbandonProcessGroup": True,
        "ProcessType": "Interactive",
        "ProgramArguments": ["/usr/bin/caffeinate", "-i", str(python), str(Path(repo) / "scripts" / "mac_agent.py")],
        "WorkingDirectory": str(repo),
        "StartInterval": INTERVAL_S,
        "RunAtLoad": True,
        "StandardOutPath": str(state / "agent.log"),
        "StandardErrorPath": str(state / "agent.log"),
        "EnvironmentVariables": {"PATH": "/usr/bin:/bin:/usr/sbin:/sbin:/usr/local/bin:/opt/homebrew/bin",
                                 "OMP_NUM_THREADS": "1", "OPENBLAS_NUM_THREADS": "1", "MKL_NUM_THREADS": "1",
                                 "PYTHONUNBUFFERED": "1"},
    })


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--status", action="store_true", help="the lock, the markers, the next assignment; no change")
    ap.add_argument("--plist", action="store_true", help="print the launchd timer's plist for this tree")
    a = ap.parse_args(argv)
    if a.plist:
        sys.stdout.buffer.write(plist())
        return OK
    agent = Agent()
    if a.status:
        return agent.status()
    agent.say(f"wake at {_now()} on {agent.host} ({sys.platform})")
    return agent.wake()


if __name__ == "__main__":
    raise SystemExit(main())
