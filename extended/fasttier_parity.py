"""Q-266a (E-349 (4)): does the fast tier behave the same on the Mac (darwin) as on the PC (win32)? The measuring tool.

    python identity/fasttier_parity.py [--workers N]             # in a clean checkout: the tier, then verdict lines
    python identity/fasttier_parity.py --compare MAC PC          # on the PC: the two sides' lines, the differences
    python identity/fasttier_parity.py --scan                    # every test site that reads the platform

    from extended import fasttier_parity as FP
    rec = FP.run_tier(root)                # the fast tier's exact selection in `root`, each test's outcome
    lines = FP.build_lines(rec)            # the verdict lines (small enough for the Mac's status)
    side = FP.parse_side(texts_or_dicts)   # the lines read back, shipped (masked) or not
    rep = FP.compare(mac, pc)              # the differences, and whether a Mac pass could stand for a PC pass

**Why.** The commit hook's fast tier is the workflow's bottleneck; E-349 (4) queued a race in which the Mac runs a
commit's fast tier beside the PC's (Q-266b), **darwin and win32 parity measured first**. This module is that
measurement: the same selection the hook runs (`FAST_TIER`, `scripts/pre-commit`'s, held equal by a test), in a
clean checkout of a named commit, every test's outcome recorded, printed as a handful of JSON verdict lines that come
home through the Mac's check route (`scripts/mac_agent.py` (q): a check run, `outputs: []`); the same script run on
the PC at the same commit; and a compare that lists every difference and says whether a Mac pass could stand for a
PC pass on that commit. It runs nothing but pytest and git, writes nothing in the checkout (pytest's output and its
report go to a temporary folder, removed after; pytest's cache provider is off) and nothing a later run reads.

**The run** (`run_tier`). In the checkout: HEAD, its tree, and whether the tree is clean (git status, untracked files
included) before and after; the command `python -m pytest -o addopts= -q -m FAST_TIER -p no:cacheprovider` with this
module's recording plugin (`extended.fasttier_parity_plugin`: node ids, each outcome, the first line of each
non-pass's reason), serially, or with `--workers N` over pytest-xdist as the hook does (`-n N --dist loadfile`).
The child's environment is the caller's **without any `S2X_*` variable**: the hook runs the tier with none of
run_clean's markers (`S2X_CLEAN_RUN`, `S2X_RUN_ID`, `S2X_LOCK_HOLDER`), and a test that reads one would otherwise
behave as inside a clean run; the names removed are reported. (pytest's own per-test variable is not touched here:
run_clean already strips it from the command's environment, E-328 m2-1, and the static audit scan,
`tests/test_topstep_audit_scan.py`, refuses that name as a string outside a docstring.)

**The verdict lines** (`build_lines`): every line one JSON object with `"check": CHECK` and a `part`, at most
`MAX_LINES` lines (the agent keeps a check's last `extended.mac_checks.VERDICTS_MAX`) of at most `LINE_CHARS`
characters each (a longer one is shrunk to its scalars, `mac_checks.VERDICT_CHARS`):
`platform` (sys.platform, os.name, machine, Python, every installed distribution's version and their sha256);
`run` (commit, tree, clean before and after, the selection, workers, minutes, pytest's exit status, the variables
removed); `collected` (the count, the sha256 of the sorted collected node ids, the sha256 of every `id<TAB>outcome`
line, the counts by outcome); `files` (per test file: its count and the digest of its sorted ids, chunked); `not_passed`
(every node id whose outcome is not `passed`, with its outcome and the first line of its reason, chunked); `verdict`
last (`holds`: the tier passed, every line complete, the tree clean before and after).

**What the Mac's route does to them, and why the compare survives it.** The agent scrubs every string (an integer of
five or more digits becomes `<n>`) and masks every number in the NQ level band on the tick grid (`<level>`;
`extended.mac_checks`) -- the collected count of the tier lies in the band, so it is masked: the compare never needs
it (the per-file counts sum to it, and the hashes decide). Every hash is computed on the Mac **before** shipping and is
a hex token, which neither step touches; the per-file digests carry a letter prefix (`DIGEST_PREFIX`) so a digest of
digits only is never scrubbed. Listed node ids and reasons are compared in their shipped form: the compare puts the
PC's through the same two steps (`shipped`). `run.log` ships the lines as text, where a masked bare number is not
JSON; `parse_side` reads such a line with each bare `<level>` or `<n>` quoted (`_requote`), and reads `run.json`'s
parsed verdicts directly.

**The compare** (`compare`): differences of kind `incomplete` (a side's lines missing a part or a chunk), `commit`,
`tree`, `selection`, `dirty`, `collected` (the ids' sha256 differ: the files only one side has, or whose count or
digest differ), `outcome` (a listed test whose outcome differs; a test absent from a side's listing is read as passed
there only when that listing is complete, never from a truncated one), `platform-only skip` (skipped on one side, passed
on the other), `outcome (unlisted)` (the outcome hashes differ but a truncated listing hides where), `exit` (the tier
not passed on a side); and notes, which never decide (`skip reason`: the same skip, said differently; the platform,
Python and package versions). **A Mac pass stands for a PC pass on that commit** only when there is no difference at
all -- same commit, same tree, both clean, the same selection, the same collected ids, every test's outcome identical
(the outcome hashes equal), both passed. Otherwise the report names the tests a Mac pass does not vouch for
(`uncovered`: passed on the PC, not passed on the Mac) -- the remainder a race (Q-266b) would still have to run on
the PC.

Light: the standard library, git and pytest; `extended.mac_checks` for the mask (its constants only).
"""
from __future__ import annotations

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
#: at most this many `files` chunks; the rest of the budget is the `not_passed` listing's
MAX_FILE_CHUNKS = 6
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

    flines, nf = _chunks(files, files_line, MAX_FILE_CHUNKS)
    nplines, nn = _chunks(not_passed, np_line, MAX_LINES - len(SINGLE_PARTS) - len(flines))
    for kind, lines in (("files", flines), ("not_passed", nplines)):
        for i, ln in enumerate(lines):
            ln["chunk"], ln["of"] = i + 1, len(lines)
    complete = nf == len(files) and nn == len(not_passed)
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
    out = [plat, run, collected, *flines, *nplines, verdict]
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
    uncovered: list[str] = field(default_factory=list)
    stands: bool = False

    def kinds(self) -> list[str]:
        return [k for k, _ in self.differences]

    def lines(self) -> list[str]:
        out = [f"DIFF {k}: {t}" for k, t in self.differences] + [f"NOTE {k}: {t}" for k, t in self.notes]
        out.append(json.dumps({"compare": CHECK, "stands": self.stands, "differences": len(self.differences),
                               "kinds": sorted(set(self.kinds())), "uncovered": len(self.uncovered),
                               "uncovered_ids": self.uncovered[:50]}, sort_keys=True))
        return out


def _names(ids: list[str], k: int = 20) -> str:
    return ", ".join(ids[:k]) + (f" and {len(ids) - k} more" if len(ids) > k else "")


def compare(mac: Side, pc: Side) -> Report:
    """Every difference between the Mac's side and the PC's (module docstring), and whether a Mac pass could stand
    for a PC pass on that commit."""
    r = Report()
    d, note = r.differences.append, r.notes.append
    for who, s in (("the Mac", mac), ("the PC", pc)):
        for p in s.problems:
            d(("incomplete", f"{who}'s lines: {p}"))
    for key, kind in (("commit", "commit"), ("tree", "tree"), ("selection", "selection")):
        a, b = mac.run.get(key), pc.run.get(key)
        if a != b or a is None:
            d((kind, f"the Mac's {key} {a!r}, the PC's {b!r}"))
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
    return r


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
    return subprocess.run(["git", *args], cwd=root, capture_output=True, text=True, encoding="utf-8",
                          errors="replace", check=True).stdout


def changed_paths(root: Path) -> list[str]:
    """What `git status` shows changed or untracked (ignored files excepted) -- what the Mac agent would refuse."""
    out = _git(root, "status", "--porcelain", "-z", "--untracked-files=all")
    return [p[3:] for p in out.split("\0") if len(p) > 3]


def child_env(env: dict[str, str] | None = None) -> tuple[dict[str, str], list[str]]:
    """The tier's environment: `env` (default this process's) without any `S2X_*` variable, bytecode off; and
    the names removed."""
    src = dict(os.environ if env is None else env)
    gone = sorted(k for k in src if k.startswith("S2X_"))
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


def run_tier(root: Path, workers: int = 1, selection: str = FAST_TIER, python: str = sys.executable,
             env: dict[str, str] | None = None, timeout: float | None = None) -> Record:
    """The tier in `root` (module docstring), its output and report in a temporary folder removed after."""
    root = Path(root)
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
           "minutes": minutes, "exitstatus": rep.get("exitstatus", p.returncode), "pytest_exit": p.returncode,
           "env_removed": gone, "pytest_summary": first_line(summary),
           "report": "written" if rep else "absent"}
    return Record(platform=platform_info(), run=run, collected=list(rep.get("collected") or []),
                  outcomes=dict(rep.get("outcomes") or {}), reasons=dict(rep.get("reasons") or {}))


# ------------------------------------------------------------------------------------------------ the scan

#: what marks a test whose run or outcome can depend on the platform
PLATFORM_PATTERN = re.compile(r"sys\.platform|os\.name|\bwin32\b|\bdarwin\b|skipif|platform\.system|importorskip"
                              r"|pytest\.skip\(")


def scan(root: Path) -> list[tuple[str, int, str]]:
    """Every line of `tests/*.py` and the root `conftest.py` that reads the platform or skips (PLATFORM_PATTERN):
    (path, line number, the line stripped)."""
    root = Path(root)
    files = sorted((root / "tests").glob("*.py")) + [root / "conftest.py"]
    out = []
    for p in files:
        if not p.is_file():
            continue
        for i, line in enumerate(p.read_text(encoding="utf-8", errors="replace").splitlines(), 1):
            if PLATFORM_PATTERN.search(line):
                out.append((p.relative_to(root).as_posix(), i, line.strip()))
    return out


__all__ = ["CHECK", "FAST_TIER", "PLUGIN", "REPORT_OPTION", "MAX_LINES", "LINE_CHARS", "DIGEST_PREFIX", "Record",
           "Side", "Report", "ids_sha256", "outcomes_sha256", "file_digests", "shipped", "platform_info",
           "build_lines", "read_lines", "parse_side", "load_side", "compare", "child_env", "tier_command", "run_tier",
           "changed_paths", "scan", "preflight", "version_of", "PLATFORM_PATTERN", "LONG_INT", "EXIT_OK", "EXIT_DIFFERS", "EXIT_UNUSABLE"]
