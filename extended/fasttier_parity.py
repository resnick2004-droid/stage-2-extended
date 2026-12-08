"""Q-266a (E-349 (4)): does the fast tier behave the same on the Mac (darwin) as on the PC (win32)? The measuring tool.

    python identity/fasttier_parity.py [--workers N]             # in a clean checkout: the tier, then verdict lines
    python identity/fasttier_parity.py --compare MAC PC          # on the PC: the two sides' lines, the differences
    python identity/fasttier_parity.py --scan                    # the platform branches and the tests that reach them

    from extended import fasttier_parity as FP
    rec = FP.run_tier(root)                # the fast tier's exact selection in `root`, each test's outcome
    lines = FP.build_lines(rec)            # the verdict lines (small enough for the Mac's status)
    side = FP.parse_side(texts_or_dicts)   # the lines read back, shipped (masked) or not
    rep = FP.compare(mac, pc)              # the differences; outcome parity; what a Mac pass vouches for
    pb = FP.platform_branch(root)          # the test files that reach a platform branch (never vouched by the Mac)

**Why.** The commit hook's fast tier is the workflow's bottleneck; E-349 (4) queued a race in which the Mac runs a
commit's fast tier beside the PC's (Q-266b), **darwin and win32 parity measured first**. This module is that
measurement: the same selection the hook runs (`FAST_TIER`, `scripts/pre-commit`'s, held equal by a test), in a
clean checkout of a named commit, every test's outcome recorded, printed as a handful of JSON verdict lines that come
home through the Mac's check route (`scripts/mac_agent.py` (q): a check run, `outputs: []`); the same script run on
the PC at the same commit; and a compare that lists every difference, says whether the two sides are at **outcome
parity**, and says **what a Mac pass vouches for** -- never a test that reaches a platform branch. It runs nothing but
pytest and git, writes nothing in the checkout (pytest's output and its report go to a temporary folder, removed
after; pytest's cache provider is off; no bytecode: the child's `PYTHONDONTWRITEBYTECODE`, and the script's own
`sys.dont_write_bytecode` set before it imports this package) and nothing a later run reads.

**Where each side runs.** The Mac: a check run of the agent, which is a run of `scripts/run_clean.py` (its clean
checkout, its `S2X_CLEAN_RUN`). The PC: **only through `scripts/run_clean.py`, inside the machine's fast-tier lock**
(`python scripts/run_clean.py --name <n> --commit <sha> --new -- python scripts/fasttier_lock.py run -- python
identity/fasttier_parity.py [--workers N]`), so it never runs beside a hook's own tier and holds the slot's memory
the lock counts. Both sides with the same `--workers` (the compare refuses a mismatch).

**The run** (`run_tier`). In the checkout: HEAD, its tree, and whether the tree is clean (git status, untracked files
included) before and after -- every git call with git's repository and configuration variables removed
(`extended.git_env.clean_env`, E-306), so a `GIT_DIR` in the caller's environment never makes the record describe
another repository; the command `python -m pytest -o addopts= -q -m FAST_TIER -p no:cacheprovider` with this module's
recording plugin (`extended.fasttier_parity_plugin`: node ids, each outcome, the first line of each non-pass's
reason), serially, or with `--workers N` over pytest-xdist (`-n N --dist loadfile`); the platform-branch scan of the
checkout (`platform_branch`).

**How the run differs from the hook's** (every difference said):
- *Execution at n >= 2.* The hook (`scripts/fasttier_xdist.py`) runs a serial collection-count check, the parallel run,
  and a serial rerun of the tests that failed in parallel (one that passes only serially is an ISOLATION DEFECT and
  does not refuse the commit). This tool runs one plain xdist run and no rerun: stricter (a false difference at worst,
  never a false parity). At n = 1 both run the one serial command.
- *Plugin.* The hook loads `extended.fasttier_report` only at n >= 2; this tool always loads its own plugin (which
  imports that one's outcome rule). Neither selects, deselects or changes a test.
- *Cache.* `-p no:cacheprovider` here (no test uses pytest's `cache`); the hook keeps the provider.
- *Bytecode.* Off here (`PYTHONDONTWRITEBYTECODE=1` in the child); the hook writes it.
- *Environment.* The child's environment is the caller's without any `S2X_*` variable and without git's repository
  and configuration variables (the root conftest removes those anyway, E-306). The hook's pytest carries
  `S2X_FASTTIER_TEE` and the lock's `S2X_FASTTIER_TOKEN`, and whatever `S2X_*` the committing shell holds; no
  fast-tier test reads the first two from its own environment (the red team's reading of Q-266a). Stripping every
  `S2X_*` also removes run_clean's markers (`S2X_CLEAN_RUN`, `S2X_RUN_ID`, `S2X_LOCK_HOLDER`), which the hook's tier
  never has, so no test behaves as inside a clean run. run_clean sets one BLAS thread, which the hook does not. The
  names removed are reported, and `clean_run` records whether this side ran under run_clean: the repository's own
  stamp check (`extended.clean_stamp.problem`, Q-239: the marker, the linked worktree, run_clean's stamp, HEAD at the
  stamped commit, a clean tree), asked of the caller's environment before the markers are stripped (n-3: the
  variable's presence alone is not the proof; the reason, when it fails, is `clean_why`); the compare refuses a side
  that did not. (pytest's own per-test variable is not touched here: run_clean
  already strips it from the command's environment, E-328 m2-1, and the static audit scan,
  `tests/test_topstep_audit_scan.py`, refuses that name as a string outside a docstring.)
- *Git's configuration variables and a supply.* The tool's own git calls strip `GIT_CONFIG_COUNT` and its
  `GIT_CONFIG_KEY_n`/`VALUE_n` pairs (`extended.git_env.clean_env`), which are how run_clean excludes a run's supplied
  files from `git status`. **A parity run carries no `supply`** (n-4): with one, the supplied files would show as
  changed, both clean flags would be false and the side would never hold -- a false difference, never a false parity.
- *The slot's workers.* With `--workers` N > 1 the script writes N into its own fast-tier slot record before the tier
  starts (`record_slot_workers`, as `scripts/fasttier_xdist.py` does), so a hook's tier admitted beside it reserves for
  N workers (n-5); serial, the slot's own default stands.
- *Not run here.* The hook's vendor integrity, licence check, pre-flight and verdict log; they are not the tier.

**The verdict lines** (`build_lines`): every line one JSON object with `"check": CHECK` and a `part`, at most
`MAX_LINES` lines (the agent keeps a check's last `extended.mac_checks.VERDICTS_MAX`) of at most `LINE_CHARS`
characters each (a longer one is shrunk to its scalars, `mac_checks.VERDICT_CHARS`):
`platform` (sys.platform, os.name, machine, Python, every installed distribution's version and their sha256);
`run` (commit, tree, clean before and after, the selection, workers, clean_run, minutes, pytest's exit status, the
variables removed); `collected` (the count, the sha256 of the sorted collected node ids, the sha256 of every
`id<TAB>outcome` line, the counts by outcome); `files` (per test file: its count and the digest of its sorted ids,
chunked); `platform_branch` (the test files that reach a platform branch, the sha256 of that list and of the branch
sites, chunked); `not_passed` (every node id whose outcome is not `passed`, with its outcome and the first line of
its reason, chunked); `verdict` last (`holds`: the tier passed, every line complete, the scan present, the tree clean
before and after).

**What the Mac's route does to them, and why the compare survives it.** The agent scrubs every string (an integer of
five or more digits becomes `<n>`) and masks every number in the NQ level band on the tick grid (`<level>`;
`extended.mac_checks`) -- the collected count of the tier lies in the band, so it is masked: the compare never needs
it (the per-file counts sum to it, and the hashes decide). Every hash is computed on the Mac **before** shipping and is
a hex token, which neither step touches; the per-file digests carry a letter prefix (`DIGEST_PREFIX`) so a digest of
digits only is never scrubbed. Listed node ids, file names and reasons are compared in their shipped form: the compare
puts the PC's through the same two steps (`shipped`). `run.log` ships the lines as text, where a masked bare number is
not JSON; `parse_side` reads such a line with each bare `<level>` or `<n>` quoted (`_requote`), and reads `run.json`'s
parsed verdicts directly.

**Platform branches** (`platform_branch`; the red team's B-1 on Q-266a). Equal outcomes do not prove the Mac ran what
the PC runs: a test can pass on both while each platform takes its own branch of the code under it (a process-tree
kill by job object and `taskkill` on Windows, by process group elsewhere; `os.path.normcase`, the identity on posix;
a junction on Windows, a symlink elsewhere; a default folder from `LOCALAPPDATA`). So the scan reads, as code
(comments and docstrings blanked), every module of `extended/`, `scripts/` (and the git hooks `pre-commit`,
`commit-msg`, `post-commit`) and `identity/` for the tokens of `PROD_PATTERN`, and every module of `tests/` and the
root `conftest.py` for those of `TEST_PATTERN` (the same, with a skip); maps every module to the modules it imports
(each package on the way included) or names in its code (a file name such as `git_scan.py` or `pre-commit`, or
`extended.<name>`), transitively, every test file also to the root conftest (which pytest loads for every test); and
lists every `tests/test_*.py` file that reaches a module holding a site, its own code included. **When unsure it
lists**: a module-level import is an edge whether or not the branch runs, a name is an edge, and a source that does
not parse is read whole. The list and the sites are pinned by sha256 in the verdict lines, so a new branch shows, and
the two sides' lists must agree. (Measured at Q-266a's commit: the root conftest imports the `extended` package, whose
`__init__` reads `LOCALAPPDATA`, so the rule lists nearly every test file; the scan's `direct` list -- a file's own
code or its direct imports -- is printed by `--scan` for information and decides nothing.)

**The scan's known blind spots (n-2; the red team's re-read of Q-266a).** The token list does not hold
`os.linesep` (the CRLF pin), `open()` without `encoding` (cp1252 on Windows, UTF-8 on the Mac), `os.sep`,
`os.pathsep`, `shutil.which`, `signal` beyond the kill signals, `os.replace` and delete-while-open. The edge list does
not follow a name built from pieces, `importlib.import_module` on a computed name, or the vendored tree (`vendor/`),
which tests run in child processes and the scan never reads. **The vouched set's present safety rests on one site**:
`extended/__init__.py`'s read of `LOCALAPPDATA`, reached through the root conftest by every `tests/test_*.py` file --
it is not a property of the rule. No widening here; the finer rule (measured per test, not inferred from tokens) is
Q-266b's, and must not inherit this one as it stands. Also (n-1), a collected file outside the scan's universe
(`tests/test_*.py`, top level: a nested `tests/sub/test_x.py` or a `*_test.py`) is never vouched
(`scanned_test`, `Report.unscanned_files`).

**The compare** (`compare`). Differences: `incomplete` (a side's lines missing a part or a chunk); `platform` (the Mac
side not darwin or the PC side not win32, the red team's B-2: the same platform twice, or the sides swapped, never
stands); `commit`, `tree`; `selection` (either side not `FAST_TIER`, or the two unequal); `workers` (unequal);
`clean run` (a side not run under run_clean); `dirty`; `platform_branch` (the two scans' lists differ); `collected`
(the ids' sha256 differ: the files only one side has, or whose count or digest differ); `outcome` (a listed test whose
outcome differs; a test absent from a side's listing is read as passed there only when that listing is complete,
never from a truncated one); `platform-only skip` (skipped on one side, passed on the other); `outcome (unlisted)`
(the outcome hashes differ but a truncated listing hides where); `exit` (the tier not passed on a side). Notes, which
never decide: `skip reason` (the same skip, said differently), the machine, Python and package versions.
- **`stands` is outcome parity at this commit**: no difference at all -- a darwin and a win32 side, the same commit and
  tree, both clean and under run_clean, `FAST_TIER` and the same workers on both, the same scan, the same collected
  ids, every test's outcome identical (the outcome hashes equal), both passed.
- **`uncovered` is outcome-uncovered**: the tests passed on the PC and not passed on the Mac.
- **`platform_branch`** is reported beside it, and **a Mac pass never vouches for a test in it**, whatever its
  outcomes. What a Mac pass vouches for (`vouched_files`, `Report.vouches`) is, when the sides stand, every collected
  test file the scan read (`scanned_test`) and outside `platform_branch`; when they do not, nothing. What the PC must still run (Q-266b) is every
  `platform_branch` file and every file of an `uncovered` test.

Light: the standard library, git and pytest; `extended.mac_checks` for the mask (its constants only),
`extended.git_env` for git's environment.
"""
from __future__ import annotations

import ast
import bisect
import hashlib
import importlib.metadata
import json
import os
import platform as _platform
import re
import shutil
import subprocess
import sys
import tempfile
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Iterable

from extended import RUNS_DIR
from extended import clean_stamp as CS
from extended import git_env as GE
from extended import mac_checks as MC

#: the check's name, in every verdict line
CHECK = "fasttier_parity"
#: the fast tier's selection: `scripts/pre-commit`'s FAST_TIER (held equal by tests/test_fasttier_parity.py)
FAST_TIER = "not slow and not heavy"
#: the recording plugin and its option
PLUGIN = "extended.fasttier_parity_plugin"
REPORT_OPTION = "--s2x-parity-report"
#: at most this many verdict lines: the agent keeps a check's last `mac_checks.VERDICTS_MAX`
MAX_LINES = MC.VERDICTS_MAX
#: each line's JSON (as `json.dumps(..., sort_keys=True)`) at most this long: below `mac_checks.VERDICT_CHARS`,
#: leaving room for the mask's longer tokens
LINE_CHARS = 15000
#: at most this many `files` chunks, and `platform_branch` chunks; the rest of the budget is `not_passed`'s
MAX_FILE_CHUNKS = 6
MAX_BRANCH_CHUNKS = 3
#: a per-file digest: this letter, then the first DIGEST_HEX hex characters of the sha256 of the file's sorted ids
DIGEST_PREFIX = "h"
DIGEST_HEX = 16
#: a reason's first line, cut to this many characters; a listed node id, cut to this many (both sides alike)
REASON_CHARS = 200
ID_CHARS = 2000
#: the outcomes (`extended.fasttier_report.OUTCOMES`) and the ones that fail a run
OUTCOMES = ("passed", "failed", "error", "skipped", "xfailed", "xpassed")
BAD = ("failed", "error")
#: the parts every side carries exactly once
SINGLE_PARTS = ("platform", "run", "collected", "verdict")
#: the platforms of the two sides (the red team's B-2 on Q-266a)
MAC_PLATFORM, PC_PLATFORM = "darwin", "win32"
#: `scripts/mac_agent.py`'s `_LONG_INT` (its `scrub`: an integer of five or more digits becomes `<n>`), held equal by
#: a test, so the compare puts the PC's texts through the Mac's own step
LONG_INT = re.compile(r"(?<![\w.])\d{5,}(?![\w.])")
#: the tokens the two shipping steps write where a number was
SHIPPED_TOKENS = ("<level>", "<n>")

EXIT_OK, EXIT_DIFFERS, EXIT_UNUSABLE = 0, 1, 2


# ------------------------------------------------------------------------------------------------ the hashes

def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def ids_sha256(ids: Iterable[str]) -> str:
    """The sha256 of the collected node ids, sorted, one a line (no trailing newline)."""
    return sha256_text("\n".join(sorted(ids)))


def outcomes_sha256(outcomes: dict[str, str]) -> str:
    """The sha256 of every `node id<TAB>outcome`, sorted by id, one a line: equal on two sides only when every test's
    outcome is."""
    return sha256_text("\n".join(f"{nid}\t{outcomes[nid]}" for nid in sorted(outcomes)))


def file_of(nid: str) -> str:
    return nid.split("::", 1)[0]


def file_digests(ids: Iterable[str]) -> dict[str, list]:
    """Per test file: [its count, `DIGEST_PREFIX` + the first DIGEST_HEX hex of the sha256 of its sorted ids]."""
    by: dict[str, list[str]] = {}
    for nid in ids:
        by.setdefault(file_of(nid), []).append(nid)
    return {f: [len(v), DIGEST_PREFIX + ids_sha256(v)[:DIGEST_HEX]] for f, v in sorted(by.items())}


def first_line(text: str | None) -> str:
    lines = [x.strip() for x in str(text or "").splitlines() if x.strip()]
    return lines[0][:REASON_CHARS] if lines else ""


def shipped(text: str) -> str:
    """`text` as the Mac's check route ships it: `scrub`'s long integers to `<n>`, then the level mask. (The scrub's
    home-folder, user and e-mail steps are the machine's own and never reach a node id.)"""
    return MC.mask_text(LONG_INT.sub("<n>", text))[0]


# ------------------------------------------------------------------------------------------------ the record

@dataclass
class Record:
    """One run of the tier: where it ran, what it collected, each test's outcome and each non-pass's reason."""
    platform: dict
    run: dict
    collected: list[str]
    outcomes: dict[str, str]
    reasons: dict[str, str] = field(default_factory=dict)
    #: `platform_branch(root).summary()` of the checkout the tier ran in (empty: not scanned, the side never holds)
    branch: dict = field(default_factory=dict)

    @property
    def exitstatus(self) -> int | None:
        return self.run.get("exitstatus")


def platform_info() -> dict:
    """This interpreter's platform and every installed distribution's version, with their sha256."""
    pk: dict[str, str] = {}
    for d in importlib.metadata.distributions():
        name = (d.metadata["Name"] or "").strip()
        if name:
            pk[name.lower()] = str(d.version)
    pk = dict(sorted(pk.items()))
    return {"sys_platform": sys.platform, "os_name": os.name, "machine": _platform.machine(),
            "python": sys.version.split()[0], "implementation": sys.implementation.name, "packages": pk,
            "packages_sha256": sha256_text("\n".join(f"{k}=={v}" for k, v in pk.items()))}


def _size(o: dict) -> int:
    return len(json.dumps(o, sort_keys=True))


def _chunks(items: list, make, budget: int) -> tuple[list[dict], int]:
    """`items` packed into lines `make(chunk)` of at most LINE_CHARS each, at most `budget` lines; (the lines, how many
    items they hold)."""
    out: list[list] = []
    cur: list = []
    for it in items:
        if cur and _size(make(cur + [it])) > LINE_CHARS:
            out.append(cur)
            cur = []
        cur.append(it)
    if cur:
        out.append(cur)
    out = out[:max(0, budget)]
    return [make(c) for c in out], sum(len(c) for c in out)


def build_lines(rec: Record) -> list[dict]:
    """The verdict lines of `rec`, in order (module docstring): at most MAX_LINES, each at most LINE_CHARS."""
    head = {"check": CHECK}
    counts: dict[str, int] = {}
    for o in rec.outcomes.values():
        counts[o] = counts.get(o, 0) + 1
    files = list(file_digests(rec.collected).items())
    not_passed = [[nid[:ID_CHARS], rec.outcomes[nid], first_line(rec.reasons.get(nid))]
                  for nid in sorted(rec.outcomes) if rec.outcomes[nid] != "passed"]
    pinfo = dict(rec.platform)
    plat = {**head, "part": "platform", **pinfo}
    if _size(plat) > LINE_CHARS:                       # never in practice: the versions go, their hash stays
        plat = {**head, "part": "platform", **{k: v for k, v in pinfo.items() if k != "packages"},
                "packages_listed": False}
    run = {**head, "part": "run", **rec.run}

    def files_line(c):                                 # the chunk's numbers at their widest while it is packed
        return {**head, "part": "files", "files": dict(c), "chunk": MAX_LINES, "of": MAX_LINES}

    def np_line(c):
        return {**head, "part": "not_passed", "items": c, "chunk": MAX_LINES, "of": MAX_LINES}

    br = dict(rec.branch or {})
    bfiles = list(br.get("files") or [])

    def br_line(c):
        return {**head, "part": "platform_branch", "files": c, "files_total": len(bfiles),
                "files_sha256": br.get("files_sha256"), "sites": br.get("sites"),
                "sites_sha256": br.get("sites_sha256"), "chunk": MAX_LINES, "of": MAX_LINES}

    flines, nf = _chunks(files, files_line, MAX_FILE_CHUNKS)
    blines, nb = _chunks(bfiles, br_line, MAX_BRANCH_CHUNKS) if br else ([], 0)
    if br and not bfiles:                              # a scan that found nothing says so, in one line
        blines = [br_line([])]
    nplines, nn = _chunks(not_passed, np_line, MAX_LINES - len(SINGLE_PARTS) - len(flines) - len(blines))
    for kind, lines in (("files", flines), ("platform_branch", blines), ("not_passed", nplines)):
        for i, ln in enumerate(lines):
            ln["chunk"], ln["of"] = i + 1, len(lines)
    complete = nf == len(files) and nn == len(not_passed) and bool(br) and nb == len(bfiles)
    collected = {**head, "part": "collected", "count": len(rec.collected), "ids_sha256": ids_sha256(rec.collected),
                 "outcomes_sha256": outcomes_sha256(rec.outcomes), "counts": dict(sorted(counts.items())),
                 "files_total": len(files), "files_listed": nf, "not_passed_total": len(not_passed),
                 "not_passed_listed": nn}
    run_ok = (rec.exitstatus == 0 and rec.run.get("report") == "written" and rec.run.get("clean_before") is True
              and rec.run.get("clean_after") is True)
    same = bool(rec.collected) and sorted(rec.collected) == sorted(rec.outcomes)
    holds = bool(run_ok and complete and same)
    verdict = {**head, "part": "verdict", "holds": holds,
               "verdict": "PASSED" if holds else ("FAILED" if rec.exitstatus == 1 else "INCOMPLETE"),
               "exitstatus": rec.exitstatus, "listing_complete": complete, "outcome_per_collected_test": same}
    out = [plat, run, collected, *flines, *blines, *nplines, verdict]
    assert len(out) <= MAX_LINES and all(_size(x) <= LINE_CHARS for x in out)
    return out


# ------------------------------------------------------------------------------------------------ reading back

def _requote(line: str) -> str:
    """`line` with every `<level>` or `<n>` outside a JSON string quoted (the run.log form: a masked bare number)."""
    out, i, n, in_str = [], 0, len(line), False
    while i < n:
        c = line[i]
        if in_str:
            out.append(c)
            if c == "\\" and i + 1 < n:
                out.append(line[i + 1])
                i += 2
                continue
            if c == '"':
                in_str = False
            i += 1
            continue
        if c == '"':
            in_str = True
            out.append(c)
            i += 1
            continue
        for tok in SHIPPED_TOKENS:
            if line.startswith(tok, i):
                out.append(json.dumps(tok))
                i += len(tok)
                break
        else:
            out.append(c)
            i += 1
    return "".join(out)


def read_lines(items: Iterable[Any]) -> list[dict]:
    """This check's verdict lines among `items` (each a parsed dict, or a text line), in order."""
    out = []
    for it in items:
        if isinstance(it, dict):
            v = it
        else:
            s = str(it).strip()
            if not (s.startswith("{") and s.endswith("}")):
                continue
            try:
                v = json.loads(s)
            except ValueError:
                try:
                    v = json.loads(_requote(s))
                except ValueError:
                    continue
        if isinstance(v, dict) and v.get("check") == CHECK:
            out.append(v)
    return out


@dataclass
class Side:
    """One side's lines, assembled; `problems` names what is missing (an incomplete side never stands)."""
    platform: dict = field(default_factory=dict)
    run: dict = field(default_factory=dict)
    collected: dict = field(default_factory=dict)
    verdict: dict = field(default_factory=dict)
    files: dict[str, tuple] = field(default_factory=dict)
    not_passed: dict[str, tuple[str, str]] = field(default_factory=dict)
    #: the platform-branch scan: files_total, files_sha256, sites, sites_sha256; and its files (shipped form)
    branch: dict = field(default_factory=dict)
    branch_files: set[str] = field(default_factory=set)
    files_complete: bool = False
    listing_complete: bool = False
    problems: list[str] = field(default_factory=list)


def _assemble(lines: list[dict], part: str, problems: list[str]) -> list[dict] | None:
    got = [x for x in lines if x.get("part") == part]
    if not got:
        return []
    ofs = {x.get("of") for x in got}
    idx = sorted(x.get("chunk") for x in got if isinstance(x.get("chunk"), int))
    if len(ofs) != 1 or not isinstance(next(iter(ofs)), int) or idx != list(range(1, next(iter(ofs)) + 1)):
        problems.append(f"the {part} lines are not chunks 1..n of one n")
        return None
    return sorted(got, key=lambda x: x["chunk"])


def parse_side(items: Iterable[Any]) -> Side:
    """A side from its verdict lines (`read_lines`), in shipped form or not: every listed id and reason put in
    shipped form (`shipped`), so two sides compare alike."""
    lines = read_lines(items)
    s = Side()
    for part in SINGLE_PARTS:
        got = [x for x in lines if x.get("part") == part]
        if len(got) != 1:
            s.problems.append(f"{len(got)} {part} line(s), not one")
        else:
            setattr(s, part, got[0])
    fl = _assemble(lines, "files", s.problems)
    npl = _assemble(lines, "not_passed", s.problems)
    bl = _assemble(lines, "platform_branch", s.problems)
    if bl == []:
        s.problems.append("no platform_branch line")
    for x in bl or []:
        s.branch = {k: x.get(k) for k in ("files_total", "files_sha256", "sites", "sites_sha256")}
        s.branch_files.update(shipped(str(f)) for f in x.get("files") or [])
    if bl and s.branch.get("files_total") != len(s.branch_files):
        s.problems.append(f"the platform_branch lines hold {len(s.branch_files)} files, their total says "
                          f"{s.branch.get('files_total')!r} (a line is missing)")
    for x in fl or []:
        for f, v in (x.get("files") or {}).items():
            v = v if isinstance(v, list) and len(v) == 2 else [v, ""]
            s.files[shipped(str(f))] = (shipped(str(v[0])), str(v[1]))      # a count in the band is masked
    for x in npl or []:
        for it in x.get("items") or []:
            if isinstance(it, list) and len(it) == 3:
                s.not_passed[shipped(str(it[0]))] = (str(it[1]), shipped(str(it[2])))
    c = s.collected
    for part, key, got in (("files", "files_listed", s.files), ("not_passed", "not_passed_listed", s.not_passed)):
        if c and c.get(key) != len(got):
            s.problems.append(f"the {part} lines hold {len(got)} entries, the collected line says {c.get(key)!r} "
                              "were listed (a line is missing)")
    s.files_complete = fl is not None and c.get("files_listed") == c.get("files_total") == len(s.files)
    s.listing_complete = (npl is not None and c.get("not_passed_listed") == c.get("not_passed_total")
                          == len(s.not_passed))
    return s


def load_side(path: Path) -> Side:
    """A side from a file: a result branch's `run.json` (its `check.verdicts`), or any log (`run.log`, the PC's run
    log, this script's own output) read line by line."""
    text = Path(path).read_text(encoding="utf-8", errors="replace")
    try:
        doc = json.loads(text)
    except ValueError:
        doc = None
    if isinstance(doc, dict) and isinstance(doc.get("check"), dict):
        return parse_side(doc["check"].get("verdicts") or [])
    return parse_side(text.splitlines())


# ------------------------------------------------------------------------------------------------ the compare

@dataclass
class Report:
    differences: list[tuple[str, str]] = field(default_factory=list)
    notes: list[tuple[str, str]] = field(default_factory=list)
    #: outcome-uncovered: passed on the PC, not passed on the Mac
    uncovered: list[str] = field(default_factory=list)
    #: the test files that reach a platform branch: never vouched for by a Mac pass, whatever their outcomes
    platform_branch: list[str] = field(default_factory=list)
    #: the test files a Mac pass vouches for: when the sides stand, every collected file outside platform_branch
    vouched_files: list[str] = field(default_factory=list)
    #: collected test files outside the scan's universe (n-1): never vouched
    unscanned_files: list[str] = field(default_factory=list)
    #: per collected test file, its test count (the PC's; None where masked)
    file_counts: dict[str, int | None] = field(default_factory=dict)
    #: outcome parity at this commit: no difference at all
    stands: bool = False

    def kinds(self) -> list[str]:
        return [k for k, _ in self.differences]

    def vouches(self, nid: str) -> bool:
        """Whether a Mac pass vouches for the test `nid`: its file is vouched (so the sides stand and the file
        reaches no platform branch) and the test is not uncovered."""
        nid = shipped(nid)
        return file_of(nid) in set(self.vouched_files) and nid not in self.uncovered

    def _tests(self, files) -> int | None:
        counts = [self.file_counts.get(f) for f in files]
        return None if any(c is None for c in counts) else sum(counts)

    def lines(self) -> list[str]:
        out = [f"DIFF {k}: {t}" for k, t in self.differences] + [f"NOTE {k}: {t}" for k, t in self.notes]
        out.append(json.dumps({"compare": CHECK, "stands": self.stands, "outcome_parity": self.stands,
                               "differences": len(self.differences), "kinds": sorted(set(self.kinds())),
                               "uncovered": len(self.uncovered), "uncovered_ids": self.uncovered[:50],
                               "platform_branch_files": len(self.platform_branch),
                               "platform_branch_tests": self._tests(self.platform_branch),
                               "vouched_files": len(self.vouched_files),
                               "vouched_tests": self._tests(self.vouched_files),
                               "unscanned_files": len(self.unscanned_files), "rule": VOUCH_RULE},
                              sort_keys=True))
        return out


#: what a compare's last line says the two sets mean
VOUCH_RULE = ("stands = outcome parity at this commit; a Mac pass vouches only for vouched_files; every "
              "platform_branch file and every file of an uncovered test still runs on the PC")


def _names(ids: list[str], k: int = 20) -> str:
    return ", ".join(ids[:k]) + (f" and {len(ids) - k} more" if len(ids) > k else "")


def compare(mac: Side, pc: Side) -> Report:
    """Every difference between the Mac's side and the PC's (module docstring); whether they stand (outcome parity
    at this commit); the platform-branch files, and the files a Mac pass vouches for."""
    r = Report()
    d, note = r.differences.append, r.notes.append
    for who, s in (("the Mac", mac), ("the PC", pc)):
        for p in s.problems:
            d(("incomplete", f"{who}'s lines: {p}"))
    for who, s, want in (("the Mac", mac, MAC_PLATFORM), ("the PC", pc, PC_PLATFORM)):
        got = s.platform.get("sys_platform")
        if got != want:
            d(("platform", f"{who}'s side ran on {got!r}, not {want!r} (the same side twice, or the sides swapped?)"))
    for key, kind in (("commit", "commit"), ("tree", "tree"), ("selection", "selection"), ("workers", "workers")):
        a, b = mac.run.get(key), pc.run.get(key)
        if a != b or a is None:
            d((kind, f"the Mac's {key} {a!r}, the PC's {b!r}"))
    for who, s in (("the Mac", mac), ("the PC", pc)):
        if s.run.get("selection") != FAST_TIER:
            d(("selection", f"{who}'s selection {s.run.get('selection')!r} is not the hook's {FAST_TIER!r}"))
        if s.run.get("clean_run") is not True:
            d(("clean run", f"{who}'s side did not run under scripts/run_clean.py (clean_run "
                            f"{s.run.get('clean_run')!r})"))
    a, b = mac.branch.get("files_sha256"), pc.branch.get("files_sha256")
    if a != b or a is None or mac.branch_files != pc.branch_files:
        d(("platform_branch", f"the two scans' platform-branch file lists differ ({a} on the Mac, {b} on the PC)"))
    for who, s in (("the Mac", mac), ("the PC", pc)):
        for key in ("clean_before", "clean_after"):
            if s.run.get(key) is not True:
                d(("dirty", f"{who}'s checkout: {key} is {s.run.get(key)!r} ({s.run.get('changed', '')})"))
    ids_same = mac.collected.get("ids_sha256") == pc.collected.get("ids_sha256") is not None
    if not ids_same:
        only_m = sorted(set(mac.files) - set(pc.files))
        only_p = sorted(set(pc.files) - set(mac.files))
        diff = sorted(f for f in set(mac.files) & set(pc.files) if mac.files[f] != pc.files[f])
        words = [f"the collected ids' sha256 differ ({mac.collected.get('ids_sha256')} on the Mac, "
                 f"{pc.collected.get('ids_sha256')} on the PC)"]
        if only_m:
            words.append(f"files only the Mac collected: {_names(only_m)}")
        if only_p:
            words.append(f"files only the PC collected: {_names(only_p)}")
        if diff:
            words.append("files collected differently (count, digest): "
                         + _names([f"{f} {list(mac.files[f])} vs {list(pc.files[f])}" for f in diff]))
        if not (only_m or only_p or diff):
            words.append("no file differs in the listings (a listing is incomplete)")
        d(("collected", "; ".join(words)))
    outs_same = mac.collected.get("outcomes_sha256") == pc.collected.get("outcomes_sha256") is not None
    listed = 0
    unknown = 0
    for nid in sorted(set(mac.not_passed) | set(pc.not_passed)):
        if not all(nid in x.not_passed or x.listing_complete for x in (mac, pc)):
            unknown += 1                       # absent from a truncated listing: its outcome there is not known
            continue
        mo, mr = mac.not_passed.get(nid, ("passed", ""))
        po, pr = pc.not_passed.get(nid, ("passed", ""))
        absent = "" if ids_same else " (or not collected)"
        mtxt = mo if nid in mac.not_passed else "passed" + absent
        ptxt = po if nid in pc.not_passed else "passed" + absent
        if mo == po:
            if mr != pr:
                note(("skip reason", f"{nid}: {mo} on both; the Mac's reason {mr!r}, the PC's {pr!r}"))
            continue
        listed += 1
        if {mo, po} == {"skipped", "passed"}:
            who = "the Mac" if mo == "skipped" else "the PC"
            reason = mr if mo == "skipped" else pr
            d(("platform-only skip", f"{nid}: skipped on {who} only ({reason!r}); passed{absent} on the other"))
        else:
            d(("outcome", f"{nid}: {mtxt} on the Mac, {ptxt} on the PC"))
        if po == "passed" and mo != "passed":
            r.uncovered.append(nid)
    if not outs_same and not listed:
        complete = mac.listing_complete and pc.listing_complete
        d(("outcome (unlisted)", "the outcome hashes differ and no listed test differs"
           + ("" if complete else f" (a listing is truncated: the difference is among the unlisted tests; {unknown} "
                                  "listed on one side only, not compared)")
           + ("" if ids_same else "; the collected ids differ too")))
    for who, s in (("the Mac", mac), ("the PC", pc)):
        if s.verdict.get("holds") is not True or s.run.get("exitstatus") != 0:
            d(("exit", f"{who}'s tier did not pass: exit status {s.run.get('exitstatus')!r}, verdict "
                       f"{s.verdict.get('verdict')!r}"))
    for key in ("sys_platform", "machine", "python", "implementation", "packages_sha256"):
        a, b = mac.platform.get(key), pc.platform.get(key)
        if a != b:
            note(("platform", f"{key}: the Mac's {a!r}, the PC's {b!r}"))
    mp, pp = mac.platform.get("packages") or {}, pc.platform.get("packages") or {}
    pk = sorted(k for k in set(mp) | set(pp) if mp.get(k) != pp.get(k))
    if pk:
        note(("packages", _names([f"{k} {mp.get(k)!r} vs {pp.get(k)!r}" for k in pk], 40)))
    r.stands = not r.differences and outs_same and ids_same
    r.platform_branch = sorted(pc.branch_files | mac.branch_files)
    for f, v in pc.files.items():
        r.file_counts[f] = int(v[0]) if str(v[0]).isdigit() else None
    r.unscanned_files = sorted(f for f in pc.files if not scanned_test(f))
    if r.stands:
        r.vouched_files = sorted(f for f in pc.files if scanned_test(f) and f not in set(r.platform_branch))
    return r


#: the test files the scan reads and can list: `tests/test_*.py`, top level (pytest also collects nested and `*_test.py`)
SCANNED_TEST = re.compile(r"tests/test_[^/]+\.py")


def scanned_test(path: str) -> bool:
    """Whether the platform-branch scan reads `path` as a test file (n-1): only these may ever be vouched."""
    return SCANNED_TEST.fullmatch(path) is not None


# ------------------------------------------------------------------------------------------------ the run

def version_of(dist: str) -> str | None:
    try:
        return importlib.metadata.version(dist)
    except importlib.metadata.PackageNotFoundError:
        return None


def preflight(workers: int = 1, version=version_of) -> dict:
    """What the run needs, checked in seconds (a check's `--preflight`, `extended.mac_checks.summary`): pytest, and
    pytest-xdist when `workers` > 1 -- the Mac's pinned packages (`config/mac_packages.txt`) may hold neither."""
    pt, xd = version("pytest"), version("pytest-xdist")
    why = ([] if pt else ["pytest is not installed"]) + ([] if workers == 1 or xd else
                                                         [f"--workers {workers} needs pytest-xdist, not installed"])
    return {"check": CHECK, "preflight": "Q-266a fast-tier parity", "holds": not why, "why": why, "pytest": pt,
            "xdist": xd, "workers": int(workers), "sys_platform": sys.platform, "python": sys.version.split()[0]}


def _git(root: Path, *args: str) -> str:
    """git in `root`, git's repository and configuration variables removed (E-306; the red team's m-2): a `GIT_DIR`
    in the caller's environment never makes the record describe another repository."""
    return subprocess.run(["git", *args], cwd=root, capture_output=True, text=True, encoding="utf-8",
                          errors="replace", check=True, env=GE.clean_env()).stdout


def changed_paths(root: Path) -> list[str]:
    """What `git status` shows changed or untracked (ignored files excepted) -- what the Mac agent would refuse."""
    out = _git(root, "status", "--porcelain", "-z", "--untracked-files=all")
    return [p[3:] for p in out.split("\0") if len(p) > 3]


def child_env(env: dict[str, str] | None = None) -> tuple[dict[str, str], list[str]]:
    """The tier's environment: `env` (default this process's) without any `S2X_*` variable and without git's
    repository and configuration variables (`extended.git_env.clean_env`), bytecode off; and the names removed."""
    src = dict(os.environ if env is None else env)
    kept = GE.clean_env(src)
    gone = sorted(k for k in src if k.startswith("S2X_") or k not in kept)
    out = {k: v for k, v in src.items() if k not in gone}
    out["PYTHONDONTWRITEBYTECODE"] = "1"
    return out, gone


def tier_command(report: Path, workers: int = 1, selection: str = FAST_TIER,
                 python: str = sys.executable) -> list[str]:
    """The hook's command (`-o addopts= -q -m <selection>`), the cache provider off, this module's plugin on; with
    `workers` > 1, xdist as the hook runs it (`-n N --dist loadfile`)."""
    cmd = [python, "-m", "pytest", "-o", "addopts=", "-q", "-m", selection, "-p", "no:cacheprovider",
           "-p", PLUGIN, REPORT_OPTION, str(report)]
    if workers > 1:
        cmd += ["-n", str(int(workers)), "--dist", "loadfile"]
    return cmd


def clean_problem(root: Path, env: dict[str, str]) -> str | None:
    """Why `root` is not a checkout this process runs in under `scripts/run_clean.py` (n-3), or None."""
    return CS.problem(root, RUNS_DIR, env)


def record_slot_workers(n: int, env: dict[str, str] | None = None, lock: Path | None = None) -> bool:
    """n-5: write `n` into this process's own fast-tier slot record (the token in `S2X_FASTTIER_TOKEN`), as
    `scripts/fasttier_xdist.py` does, so a tier admitted beside it counts it at `n`. Only for n > 1 (a serial slot's
    default is already right); False outside a slot, serial, or if the record cannot be written."""
    env = os.environ if env is None else env
    token = env.get("S2X_FASTTIER_TOKEN")
    if int(n) <= 1 or not token:
        return False
    scripts = str(Path(__file__).resolve().parents[1] / "scripts")
    if scripts not in sys.path:
        sys.path.insert(0, scripts)
    import fasttier_lock as L
    try:
        return L.record_workers(L.default_lock_path() if lock is None else lock, token, int(n)) is not None
    except (OSError, SystemExit, ValueError):
        return False


def run_tier(root: Path, workers: int = 1, selection: str = FAST_TIER, python: str = sys.executable,
             env: dict[str, str] | None = None, timeout: float | None = None, clean_problem=clean_problem) -> Record:
    """The tier in `root` (module docstring), its output and report in a temporary folder removed after."""
    root = Path(root)
    why_unclean = clean_problem(root, dict(os.environ if env is None else env))     # n-3: before the markers go
    head = _git(root, "rev-parse", "HEAD").strip()
    tree = _git(root, "rev-parse", "HEAD^{tree}").strip()
    before = changed_paths(root)
    cenv, gone = child_env(env)
    tmp = Path(tempfile.mkdtemp(prefix="s2x_parity_"))
    try:
        report, log = tmp / "report.json", tmp / "pytest.log"
        t0 = time.monotonic()
        with open(log, "wb") as f:
            p = subprocess.run(tier_command(report, workers, selection, python), cwd=root, env=cenv, stdout=f,
                               stderr=subprocess.STDOUT, timeout=timeout)
        minutes = round((time.monotonic() - t0) / 60.0, 1)
        tail = log.read_text(encoding="utf-8", errors="replace").splitlines()
        summary = next((x.strip() for x in reversed(tail) if x.strip()), "")
        rep = json.loads(report.read_text(encoding="utf-8")) if report.is_file() else {}
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    after = changed_paths(root)
    run = {"commit": head, "tree": tree, "clean_before": not before, "clean_after": not after,
           "changed": _names(after, 5) if after else "", "selection": selection, "workers": int(workers),
           "clean_run": why_unclean is None,
           "minutes": minutes, "exitstatus": rep.get("exitstatus", p.returncode), "pytest_exit": p.returncode,
           "env_removed": gone, "pytest_summary": first_line(summary),
           "report": "written" if rep else "absent"}
    if why_unclean is not None:
        run["clean_why"] = first_line(why_unclean)
    return Record(platform=platform_info(), run=run, collected=list(rep.get("collected") or []),
                  outcomes=dict(rep.get("outcomes") or {}), reasons=dict(rep.get("reasons") or {}),
                  branch=platform_branch(root).summary())


# ------------------------------------------------------------------------------------------------ the scan

#: what marks a test whose run or outcome can depend on the platform: a platform token or a skip (its own code)
PLATFORM_PATTERN = re.compile(r"sys\.platform|os\.name|\bwin32\b|\bdarwin\b|skipif|platform\.system|importorskip"
                              r"|pytest\.skip\(")
#: what marks a platform branch in the code under test (B-1): the platform read, and the calls and names that exist
#: or behave on one platform only (a process tree, a link, a path's case, a default folder, memory, the OS's APIs)
PROD_PATTERN = re.compile(
    r"\bsys\.platform\b|\bos\.name\b|\bwin32\b|\bdarwin\b|\bplatform\.(?:system|machine|platform|release)\b"
    r"|\bnormcase\b|\bisjunction\b|\bjunction\b|\bCreateJunction\b|\bmklink\b|\bsymlink(?:_to)?\b|\bislink\b"
    r"|\bis_symlink\b|\breadlink\b|\b_winapi\b|\bwindll\b|\bWinDLL\b|\bctypes\b|\bmsvcrt\b|\bwinreg\b|\bfcntl\b"
    r"|\btermios\b|\btaskkill\b|\bkillpg\b|\bgetpgid\b|\bsetsid\b|\bstart_new_session\b|\bcreationflags\b"
    r"|CREATE_NEW_PROCESS_GROUP|CREATE_NO_WINDOW|\bOpenProcess\b|\bTerminateProcess\b|JobObject|\bpsapi\b"
    r"|\bvm_stat\b|\bsysctl\b|\bcaffeinate\b|/proc\b|\bwinpid\b|\bLOCALAPPDATA\b|\bAPPDATA\b|\bUSERPROFILE\b"
    r"|\bSIGKILL\b|\bSIGBREAK\b|\bCTRL_BREAK_EVENT\b|\bos\.kill\b|\bcase.?insensitive|\bcasefold\b")
#: the tests' own platform tokens: PLATFORM_PATTERN's and PROD_PATTERN's
TEST_PATTERN = re.compile(PLATFORM_PATTERN.pattern + "|" + PROD_PATTERN.pattern)
#: the code under test the scan reads, and the git hooks (shell scripts the tests run)
PROD_DIRS = ("extended", "scripts", "identity")
HOOK_FILES = ("scripts/pre-commit", "scripts/commit-msg", "scripts/post-commit")
CONFTEST = "conftest.py"
#: a module named in code: a file name (`git_scan.py`, a hook's name) or `extended.<name>`
_NAMED = re.compile(r"(?<![\w.-])([\w-]+\.py|pre-commit|commit-msg|post-commit)(?![\w-])|\bextended\.(\w+)")
#: where a bare or dotted import is looked for: the root, then the folders the tests and scripts put on sys.path
_IMPORT_ROOTS = ("", "scripts/", "identity/", "tests/")


def _statements(body: list, docs: list, imports: list, doc_ok: bool = True) -> None:
    """Walk statements only (never expressions): each docstring's line span (`doc_ok`: `body` is a module's, a
    class's or a function's), each import."""
    if doc_ok and body and isinstance(body[0], ast.Expr) and isinstance(body[0].value, ast.Constant) \
            and isinstance(body[0].value.value, str):
        docs.append((body[0].lineno, body[0].end_lineno or body[0].lineno))
    for st in body:
        if isinstance(st, (ast.Import, ast.ImportFrom)):
            imports.append(st)
        for name in ("body", "orelse", "finalbody"):
            sub = getattr(st, name, None)
            if isinstance(sub, list) and sub and isinstance(sub[0], ast.stmt):
                _statements(sub, docs, imports, name == "body" and isinstance(
                    st, (ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)))
        for h in getattr(st, "handlers", None) or []:
            _statements(h.body, docs, imports, False)
        for c in getattr(st, "cases", None) or []:
            _statements(c.body, docs, imports, False)


def _analyse(text: str, rel: str = "") -> tuple[list[str], list]:
    """`text`'s code lines -- its comment lines and docstrings blanked (a comment after code is kept: when unsure, it
    is read) -- and its import statements. A source that does not parse is read whole, with no import."""
    lines = text.splitlines()
    out = ["" if ln.lstrip().startswith("#") else ln for ln in lines]
    if not rel.endswith(".py"):
        return out, []
    try:
        tree = ast.parse(text)
    except (SyntaxError, ValueError):
        return lines, []
    docs: list[tuple[int, int]] = []
    imports: list = []
    _statements(tree.body, docs, imports)
    for a, b in docs:
        for i in range(a, b + 1):
            out[i - 1] = ""
    return out, imports


def code_lines(text: str, rel: str = "") -> list[str]:
    """`text`'s lines with comment lines and docstrings blanked (`_analyse`)."""
    return _analyse(text, rel)[0]


def _sources(root: Path) -> dict[str, str]:
    """Every module the scan reads, by path relative to `root`: `PROD_DIRS`' .py files (recursively), the git hooks,
    `tests/*.py` and the root conftest."""
    out: dict[str, str] = {}
    paths = [p for d in PROD_DIRS for p in (root / d).rglob("*.py")]
    paths += [root / h for h in HOOK_FILES] + list((root / "tests").glob("*.py")) + [root / CONFTEST]
    for p in paths:
        if p.is_file() and "__pycache__" not in p.parts:
            out[p.relative_to(root).as_posix()] = p.read_text(encoding="utf-8", errors="replace")
    return dict(sorted(out.items()))


def _resolve(mods, name: str, rel: str = "", level: int = 0) -> list[str]:
    """The modules an import of `name` from `rel` loads: the module, and each package on the way."""
    if level:
        base = rel.split("/")[:-1]
        base = base[:len(base) - (level - 1)] if level - 1 <= len(base) else []
        parts, roots = base + (name.split(".") if name else []), ("",)
    else:
        parts, roots = name.split("."), _IMPORT_ROOTS
    out = []
    for prefix in roots:
        for i in range(1, len(parts) + 1):
            stem = prefix + "/".join(parts[:i])
            out += [c for c in (stem + ".py", stem + "/__init__.py") if c in mods]
    return out


def _edges(mods: dict[str, str], code: dict[str, str], imports: dict[str, list]) -> dict[str, set[str]]:
    """Each module's edges: the modules it imports (and their packages), the modules it names in its code, and, for
    a module of tests/, the root conftest."""
    by_name: dict[str, set[str]] = {}
    for m in mods:
        if m != CONFTEST and not m.endswith("__init__.py"):
            by_name.setdefault(m.rsplit("/", 1)[-1], set()).add(m)
    out: dict[str, set[str]] = {}
    for m in mods:
        e: set[str] = set()
        for node in imports[m]:
            if isinstance(node, ast.Import):
                for a in node.names:
                    e.update(_resolve(mods, a.name))
            else:
                base = node.module or ""
                e.update(_resolve(mods, base, m, node.level))
                for a in node.names:
                    e.update(_resolve(mods, f"{base}.{a.name}" if base else a.name, m, node.level))
        for hit in _NAMED.finditer(code[m]):
            if hit.group(1):
                e.update(by_name.get(hit.group(1), ()))
            else:
                e.update(_resolve(mods, "extended." + hit.group(2)))
        if m.startswith("tests/"):
            e.add(CONFTEST)
        out[m] = e - {m}
    return out


@dataclass
class PlatformBranch:
    """The platform-branch scan of one tree: the sites, the modules holding one, the test files that reach one (each
    with the chain that reaches it), and, for information, the `direct` ones (their own code or a direct import)."""
    sites: list[tuple[str, int, str]]
    branched: list[str]
    files: list[str]
    why: dict[str, list[str]]
    direct: list[str]

    def summary(self) -> dict:
        return {"files": list(self.files), "files_sha256": sha256_text("\n".join(self.files)),
                "sites": len(self.sites),
                "sites_sha256": sha256_text("\n".join(f"{p}:{i}:{t}" for p, i, t in sorted(self.sites)))}


def _sites(text: str, pat: re.Pattern) -> list[tuple[int, str]]:
    """The (line number, line) of every line of `text` holding a match of `pat`. Fast: one search of the whole text
    for `pat` without its word boundaries (a superset of its matches, many times quicker), then `pat` itself on
    each line that search hit."""
    loose = _LOOSE.get(pat.pattern)
    if loose is None:
        loose = _LOOSE[pat.pattern] = re.compile(pat.pattern.replace(r"\b", ""))
    out, seen = [], set()
    lines = text.split("\n")
    starts = [0]
    for ln in lines:
        starts.append(starts[-1] + len(ln) + 1)
    for hit in loose.finditer(text):
        i = bisect.bisect_right(starts, hit.start()) - 1
        if i not in seen:
            seen.add(i)
            if pat.search(lines[i]):
                out.append((i + 1, lines[i].strip()))
    return out


_LOOSE: dict[str, re.Pattern] = {}


def platform_branch(root: Path) -> PlatformBranch:
    """The B-1 scan of `root` (module docstring): every test file that reaches a platform branch."""
    mods = _sources(Path(root))
    code, imports = {}, {}
    for m, text in mods.items():
        lines, imports[m] = _analyse(text, m)
        code[m] = "\n".join(lines)
    sites = []
    for m in mods:
        pat = TEST_PATTERN if m.startswith("tests/") or m == CONFTEST else PROD_PATTERN
        sites += [(m, i, t) for i, t in _sites(code[m], pat)]
    sites.sort()
    branched = sorted({m for m, _, _ in sites})
    edges = _edges(mods, code, imports)
    rev: dict[str, set[str]] = {}
    for m, es in edges.items():
        for t in es:
            rev.setdefault(t, set()).add(m)
    nxt: dict[str, str | None] = {m: None for m in branched}     # breadth first from the sites, backwards
    queue = list(branched)
    while queue:
        t = queue.pop(0)
        for m in sorted(rev.get(t, ())):
            if m not in nxt:
                nxt[m] = t
                queue.append(m)
    why: dict[str, list[str]] = {}
    for t in (m for m in mods if scanned_test(m)):
        if t in nxt:
            chain = [t]
            while nxt.get(chain[-1]) is not None:
                chain.append(nxt[chain[-1]])
            why[t] = chain
    direct = sorted(t for t in why if t in branched or edges[t] & (set(branched) - {CONFTEST}))
    return PlatformBranch(sites=sites, branched=branched, files=sorted(why), why=why, direct=direct)


def scan(root: Path) -> list[tuple[str, int, str]]:
    """Every line of `tests/*.py` and the root `conftest.py` that reads the platform or skips (PLATFORM_PATTERN), in
    its code: (path, line number, the line stripped)."""
    out = []
    for m, text in _sources(Path(root)).items():
        if m.startswith("tests/") or m == CONFTEST:
            out += [(m, i, t) for i, t in _sites("\n".join(code_lines(text, m)), PLATFORM_PATTERN)]
    return out


__all__ = ["CHECK", "FAST_TIER", "PLUGIN", "REPORT_OPTION", "MAX_LINES", "LINE_CHARS", "DIGEST_PREFIX", "Record",
           "Side", "Report", "ids_sha256", "outcomes_sha256", "file_digests", "shipped", "platform_info",
           "build_lines", "read_lines", "parse_side", "load_side", "compare", "child_env", "tier_command", "run_tier",
           "changed_paths", "scan", "SCANNED_TEST", "scanned_test", "clean_problem", "record_slot_workers", "preflight", "version_of", "PLATFORM_PATTERN", "PROD_PATTERN", "TEST_PATTERN",
           "platform_branch", "PlatformBranch", "code_lines", "MAC_PLATFORM", "PC_PLATFORM", "VOUCH_RULE", "LONG_INT", "EXIT_OK", "EXIT_DIFFERS", "EXIT_UNUSABLE"]
