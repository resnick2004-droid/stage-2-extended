"""The quarantine of frozen-study tests (Q-293 part 2): a path-triggered tier beside the every-commit fast tier.

    python scripts/quarantine.py --list                              # the quarantined modules, each with its reason
    python scripts/quarantine.py --why tests/test_x.py               # the files whose change runs it
    python scripts/quarantine.py --select --index "$COMMIT_INDEX" --out <file>   # the hook's call
    python scripts/quarantine.py --check                             # the refusals (tests/test_quarantine.py's)

**What.** A test module tied only to a completed, frozen study -- its declaration pinned, its runner and result files
untouched since -- is listed in `tests/quarantine.txt` (`<tests/test_x.py> TAB <reason>` a line). The pre-commit hook's
fast tier then runs it on a commit **only when the commit's diff touches a file it imports or reads** (`triggers`), and
always in an explicit full run (`S2X_FASTTIER_FULL=1`, a by-hand `python -m pytest -m "not slow and not heavy"`, or
/validate). No check is removed: a quarantined module's outcome is a function of the files in its reach, so a commit
that touches none of them cannot change it. Its last full-tier pass stands for it.

**Its triggers** (`triggers`): every file of its reach -- the module, the tests/ helpers it imports and the package code
of extended/, scripts/ and identity/ it imports or names as a script, transitively (`scripts/records_scan.reach`) --;
every tracked file named by a string constant of any file in that reach (`named_files`: a prereg/ declaration, a
results/ or config/ file, a fixture under tests/ -- exact paths and globs); the declared ties of `tests/quarantine_ties.txt`
(`<tests/test_x.py> TAB <path or glob>` a line: what it reads by a path built from data; or `<code file> TAB <glob>`, a
file tie: what that file lists, joining the triggers of every module whose reach holds it); and `ALWAYS_TRIGGERS`, the
files that change every test's run (the root conftest.py, pyproject.toml, this script and its two lists, the runner
`scripts/fasttier_xdist.py`) and anything under vendor/ (the engine). The diff (`changed_paths`) is the commit's index
against HEAD, the work tree against the index and every untracked file -- what the tests would read. No HEAD (a first
commit) or a diff git cannot read runs everything.

**Never quarantined** (`refusals`, tested in `tests/test_quarantine.py`): a module carrying the `records` marker; a
guard of the draft tier (`scripts/draft_tier.GUARDS`) or a preflight target (`scripts/hook_preflight.targets`); a module
whose name names a never-quarantined class (`NEVER_NAMES`: integrity, vendor, seed, reader, held-out, declarations,
identity, records, the licence check, the hooks and locks, the quarantine itself) or a live item (`LIVE_NAMES`: F-14's
trigger screen, Q-203c's route and Q-282's DLL election on the Topstep levers, Q-188e's H4, Q-189's W42-R2, the supply
probe, the calendars, F-13's survey, the Mac); a module whose own imports (its direct subject, `code_imports`) include
code a live item uses (`live_code`: the live items' own code, `LIVE_CODE`, and everything it reaches -- the walker,
the reader, the features, the shared measures), read on the module's `subject` (the package code it imports or runs by
name itself; what that code runs in turn is in its reach and runs it when changed); a module imported, or named as a file, by any file that is not quarantined (a test module
or helper, a script, the package) -- its code is then a live dependency; and a module whose reach lists a folder or
scans the tree (`listings`: `.glob`, `.rglob`, `.iterdir`, `os.walk`, `os.listdir`, `os.scandir`, a git `ls-files`,
`ls-tree` or `grep`) with no declared tie -- what it finds that way is named nowhere (E-280's lesson).

**The daily full run** (`select(verdicts=...)`): the hook passes its verdict log, and when no fast-tier verdict of the
last DAILY_HOURS (24) ran with none left out (its pass line tagged `[quarantine: none left out]` by the hook), every
quarantined module runs -- the backstop for a read no trigger names. The log is shared by every worktree of the
repository, so a full run in any of them counts.

Exit: 0; `--check` 1 when a refusal stands; `--select` writes the modules to leave out (one a line) and exits 0, or
exits 2 when it cannot decide (the hook then runs everything). Light: the standard library, git and records_scan.
"""
from __future__ import annotations

import argparse
import ast
import fnmatch
import os
import re
import subprocess
import sys
from datetime import datetime, timedelta, timezone
from functools import lru_cache
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent

QUARANTINE = "tests/quarantine.txt"
TIES = "tests/quarantine_ties.txt"
#: files whose change can change any test's run: every quarantined module runs when one is in the diff
ALWAYS_TRIGGERS = ("conftest.py", "pyproject.toml", "scripts/quarantine.py", QUARANTINE, TIES,
                   "scripts/fasttier_xdist.py", "extended/__init__.py")
ALWAYS_PREFIXES = ("vendor/",)
#: never-quarantined classes, by the module's name (a substring of `test_<name>.py`)
NEVER_NAMES = ("integrity", "vendor", "seed", "reader", "heldout", "held_out", "declaration", "decl_", "identity",
               "records", "no_price", "price_level", "hook", "lock", "fasttier", "verdict", "quarantine",
               "draft_ties", "draft_tier", "git_scan", "trace_check", "heavy_marker", "heavy_guard")
#: live items (the brief: F-14, Q-203c, Q-282, Q-188e/H4, Q-189/W42-R2, the supply probe, the calendars; and the
#: running F-13 survey and Mac work), by the module's name
LIVE_NAMES = ("ts_", "trigger", "f14", "topstep", "route", "dll", "h4", "w42", "wave42", "supply", "calendar",
              "news", "survey", "f13", "mac_", "lever")
#: the live items' own code (the brief's list and the running survey and Mac work): it and everything it reaches is the
#: code a live item uses (`live_code`); a module whose subject (`subject`) includes any of it is never quarantined
LIVE_CODE = ("extended/calendar*.py", "extended/day_calendar.py", "extended/search_calendar.py", "extended/h4*.py",
             "extended/lever*.py", "extended/mac_*.py", "extended/modes_news.py", "extended/news*.py",
             "extended/route*.py", "extended/router.py", "extended/supply*.py", "extended/survey*.py",
             "extended/tier1_window.py", "extended/topstep*.py", "extended/trigger*.py", "extended/wave42*.py",
             "extended/f13*.py", "extended/f14*.py", "extended/ts_*.py", "identity/h4*.py",
             "identity/screen_identity.py", "identity/survey*.py", "identity/topstep*.py",
             "scripts/build_calendar*.py", "scripts/*calendar*.py", "scripts/f13_*.py", "scripts/f14_*.py",
             "scripts/ts_*.py", "scripts/h4_*.py", "scripts/lever*.py", "scripts/mac_*.py", "scripts/supply*.py",
             "scripts/survey*.py", "scripts/topstep*.py", "scripts/wave42*.py", "scripts/*trigger*.py",
             "scripts/*route*.py", "scripts/*dll*.py")
LINE = re.compile(r"tests/test_[A-Za-z0-9_]+\.py")
#: a tie's key: a quarantined module, or a code file of some module's reach (a file tie: every module whose reach holds
#: that file is run by a change the glob matches)
#: a file glob as code writes one (`prereg/F-*.md`, `h4_*.csv`, `results/*`): path characters and wildcards only, its
#: last part with an extension or the whole folder; anything else with a wildcard is a pattern of something else
GLOB = re.compile(r"[A-Za-z0-9_.*?/\[\]-]+")
#: characters of a regular expression that no path or glob of this repository holds: such a constant is not a path
REGEX_CHARS = ("(", ")", "^", "$", "|", "{", "}", "+", "\\d", "\\w", "\\s", "\x00")
TIE_KEY = re.compile(r"[A-Za-z0-9_][A-Za-z0-9_./-]*\.py")
EXIT_OK, EXIT_REFUSED, EXIT_UNDECIDED = 0, 1, 2


def _rs():
    sys.path.insert(0, str(HERE))
    try:
        import records_scan as RS
    finally:
        sys.path.pop(0)
    return RS


def _read_lines(path: Path) -> list[list[str]]:
    if not path.is_file():
        return []
    out = []
    for raw in path.read_text(encoding="utf-8").replace("\r\n", "\n").split("\n"):
        if raw.strip() and not raw.startswith("#"):
            out.append(raw.split("\t"))
    return out


def quarantined(root: Path = ROOT) -> dict[str, str]:
    """{module: reason} from tests/quarantine.txt; a malformed line raises ValueError."""
    out: dict[str, str] = {}
    for parts in _read_lines(Path(root) / QUARANTINE):
        if len(parts) != 2 or not LINE.fullmatch(parts[0]) or not parts[1].strip():
            raise ValueError(f"{QUARANTINE}: a line is not `<tests/test_x.py> TAB <reason>`: {parts!r}")
        if parts[0] in out:
            raise ValueError(f"{QUARANTINE}: {parts[0]} is listed twice")
        out[parts[0]] = parts[1].strip()
    return out


def ties(root: Path = ROOT) -> dict[str, list[str]]:
    """{module or code file: the paths or globs it reads} from tests/quarantine_ties.txt; a malformed line raises
    ValueError. A quarantined module's tie runs it; a code file's tie (a file that lists a folder, `listings`) runs every
    quarantined module whose reach holds that file."""
    out: dict[str, list[str]] = {}
    for parts in _read_lines(Path(root) / TIES):
        if len(parts) != 2 or not TIE_KEY.fullmatch(parts[0]) or not parts[1].strip() or parts[1].startswith("/") \
                or "\\" in parts[1] or ".." in parts[0].split("/") or ".." in parts[1].split("/"):
            raise ValueError(f"{TIES}: a line is not `<tests/test_x.py or a code file> TAB <relative path or glob>`: "
                             f"{parts!r}")
        out.setdefault(parts[0], []).append(parts[1].strip())
    return out


@lru_cache(maxsize=None)
def _tracked(root: str) -> tuple[str, ...]:
    p = subprocess.run(["git", "-C", root, "ls-files", "-z"], capture_output=True, env=_env(None))
    if p.returncode:
        raise OSError(p.stderr.decode("utf-8", "replace"))
    return tuple(sorted(x for x in p.stdout.decode("utf-8", "surrogateescape").split("\0") if x))


#: a directory listing or whole-tree scan by attribute: a file found this way is in no trigger unless a tie names it
LISTING_ATTRS = ("rglob", "glob", "iterdir", "listdir", "scandir")
#: ... and by a git command's name in a string constant
LISTING_GIT = ("ls-files", "ls-tree", "grep")
_FACTS: dict[tuple, tuple[set[str], list[str], set[str] | None]] = {}


def _facts(path: Path) -> tuple[set[str], list[str], set[str] | None]:
    """(the names a file imports, its one-line string constants, how it lists a folder -- None when it cannot be
    parsed), worked out once per version of the file (the key holds its size and modification time: a file rewritten
    is read again). No tree is kept (memory: the guard reads every file of the package)."""
    path = Path(path)
    try:
        st = path.stat()
        key = (str(path), st.st_mtime_ns, st.st_size)
    except OSError:
        return set(), [], None
    if key not in _FACTS:
        try:
            tree = ast.parse(path.read_text(encoding="utf-8-sig"))
        except (OSError, SyntaxError, UnicodeDecodeError, ValueError):
            _FACTS[key] = (set(), [], None)
            return _FACTS[key]
        names: set[str] = set()
        consts: list[str] = []
        how: set[str] = set()
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                names |= {a.name.split(".")[-1] for a in node.names} | {a.name.split(".")[0] for a in node.names}
            elif isinstance(node, ast.ImportFrom) and node.module:
                names |= {node.module.split(".")[-1], node.module.split(".")[0]}
                names |= {a.name for a in node.names}
            elif isinstance(node, ast.Constant) and isinstance(node.value, str):
                if len(node.value) < 300 and "\n" not in node.value:
                    consts.append(node.value)
                if node.value in LISTING_GIT:
                    how.add(f"git {node.value}")
            elif isinstance(node, ast.Attribute) and (node.attr in LISTING_ATTRS or (
                    node.attr == "walk" and isinstance(node.value, ast.Name) and node.value.id == "os")):
                how.add(f".{node.attr}")
        del tree
        _FACTS[key] = (names, consts, how)
    return _FACTS[key]


def _constants(path: Path) -> list[str]:
    return _facts(path)[1]


def named_files(files: list[str], root: Path = ROOT) -> set[str]:
    """Every tracked file named by a string constant of `files` -- an exact relative path, or a path's tail
    (`F-03_x.md` found as `prereg/F-03_x.md`) -- and every glob such a constant holds, kept as a pattern so that a file
    added later matches it too: a glob with a folder as it is (`prereg/F-*.md`), a bare one (`F-*.md`, `*.md`) widened
    to any folder (`*F-*.md`, `*.md`: a change of any such file anywhere runs the module -- conservative)."""
    root = Path(root)
    out: set[str] = set()
    for rel in files:
        if rel.endswith(".py"):
            out |= _named_by(root / rel, root)
    return out


_NAMED: dict[tuple, frozenset[str]] = {}


def _tails(root: str) -> dict[str, tuple[str, ...]]:
    """{a tracked file's every path tail (`x.md`, `docs/x.md`, ...): the tracked files ending so}."""
    return _tails_of(_tracked(root))


@lru_cache(maxsize=4)
def _tails_of(tracked: tuple[str, ...]) -> dict[str, tuple[str, ...]]:
    out: dict[str, list[str]] = {}
    for t in tracked:
        parts = t.split("/")
        for i in range(len(parts)):
            out.setdefault("/".join(parts[i:]), []).append(t)
    return {k: tuple(v) for k, v in out.items()}


def _named_by(path: Path, root: Path) -> frozenset[str]:
    """named_files of one file, kept per version of the file and of the tracked list."""
    try:
        st = path.stat()
    except OSError:
        return frozenset()
    key = (str(path), st.st_mtime_ns, st.st_size, str(root), hash(_tracked(str(root))))
    if key in _NAMED:
        return _NAMED[key]
    tails = _tails(str(root))
    out: set[str] = set()
    for s in _constants(path):
        if any(c in s for c in REGEX_CHARS):
            continue                                     # a pattern for re, not a path (a listing is `listings`')
        s = s.replace("\\", "/").strip()
        if not s or s.startswith(("-", "/")) or " " in s or len(s) < 4:
            continue
        if any(c in s for c in "*?["):
            if GLOB.fullmatch(s) and any(c in s for c in "*?") and (
                    "." in s.rsplit("/", 1)[-1] or s.endswith("/*")):
                out.add(s if "/" in s or s.startswith("*") else "*" + s)
            continue                                     # a pattern of something else (a class, a regex)
        if "." not in s.rsplit("/", 1)[-1]:
            continue
        out |= set(tails.get(s, ()))
    _NAMED[key] = frozenset(out)
    return _NAMED[key]


def full_reach(module: str, root: Path = ROOT) -> list[str]:
    """records_scan's reach of the module, widened by every tracked .py file a file of that reach names in a string
    constant (a child process's script under tests/, a plan's script under docs/: `ROOT / "tests" / "x_synthetic.py"`)
    and by that file's own reach, transitively -- the code a test runs in a child process is in its reach too."""
    root = Path(root)
    seen: set[str] = set()
    stack = [module]
    done: set[str] = set()
    with _pinned(root):
        while stack:
            f = stack.pop()
            if f in done or not (root / f).is_file():
                continue
            done.add(f)
            r = _reach_of(root / f, root)
            new = set(r) - seen
            seen |= set(r) | {f}
            for n in sorted(named_files(sorted(new | {f}), root)):
                if n.endswith(".py") and not any(c in n for c in "*?[") and n not in done:
                    stack.append(n)
    return sorted(seen)


def subject(module: str, root: Path = ROOT) -> list[str]:
    """The code a module tests: the package files it imports or names as a script itself (records_scan.code_imports)
    -- what it calls and asserts on. The code those run in turn (a child script's imports, the walker under a family's
    runner) is in its reach, so a change to it runs the module, but it is not the module's subject."""
    RS = _rs()
    root = Path(root)
    return sorted(c.relative_to(root).as_posix() for c in RS.code_imports(root / module))


def live_code(root: Path = ROOT) -> set[str]:
    """The code a live item uses: the tracked files matching LIVE_CODE (the live items' own code) and everything they
    reach (`full_reach`, transitively: the walker, the reader, the features and the shared measures among it)."""
    root = Path(root)
    with _pinned(root):
        key = (str(_rs().ROOT), str(root), _FP[str(root)], hash(_tracked(str(root))))
        if key not in _LIVE:
            out: set[str] = set()
            for t in _tracked(str(root)):
                if any(fnmatch.fnmatchcase(t, g) for g in LIVE_CODE) and (root / t).is_file():
                    out |= set(full_reach(t, root)) | {t}
            _LIVE[key] = frozenset(out)
        return set(_LIVE[key])


_LIVE: dict[tuple, frozenset[str]] = {}


def triggers(module: str, root: Path = ROOT, declared: dict[str, list[str]] | None = None) -> list[str]:
    """The files (and globs) whose change runs a quarantined module: its reach, the files its reach names, its
    declared ties and ALWAYS_TRIGGERS."""
    RS = _rs()
    root = Path(root)
    if Path(root).resolve() != RS.ROOT.resolve():
        raise ValueError(f"records_scan reads {RS.ROOT}, not {root}: the reach would be another tree's")
    reach = full_reach(module, root)
    out = set(reach) | named_files(reach, root) | set(ALWAYS_TRIGGERS)
    decl = ties(root) if declared is None else declared
    for key in [module, *reach]:
        out |= set(decl.get(key, []))
    return sorted(out)


def _env(index: str | None) -> dict[str, str]:
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    env["GIT_NO_REPLACE_OBJECTS"] = "1"
    if index:
        env["GIT_INDEX_FILE"] = index
    return env


def _git_names(root: Path, args: list[str], index: str | None) -> list[str]:
    p = subprocess.run(["git", "-C", str(root), *args], capture_output=True, env=_env(index))
    if p.returncode:
        raise OSError(f"git {' '.join(args)}: {p.stderr.decode('utf-8', 'replace').strip()}")
    return [x for x in p.stdout.decode("utf-8", "surrogateescape").split("\0") if x]


def changed_paths(root: Path = ROOT, index: str | None = None) -> set[str] | None:
    """The paths a commit's tests can see changed: the index against HEAD (the commit), the work tree against the
    index, and every untracked file. None when there is no HEAD (everything runs)."""
    root = Path(root)
    head = subprocess.run(["git", "-C", str(root), "rev-parse", "-q", "--verify", "HEAD^{commit}"], capture_output=True,
                          env=_env(index))
    if head.returncode:
        return None
    out = set(_git_names(root, ["diff-index", "--cached", "--name-only", "--no-renames", "-z", "HEAD", "--"], index))
    # the work tree against the index by content (a file only touched, its bytes the index's, is not changed); the
    # porcelain diff refreshes the stat data in memory only: --no-optional-locks keeps it from writing the index
    out |= set(_git_names(root, ["--no-optional-locks", "diff", "--name-only", "--no-renames", "--no-ext-diff",
                                 "--no-textconv", "-z", "--"], index))
    out |= set(_git_names(root, ["ls-files", "--others", "--exclude-standard", "-z"], index))
    return out


def hit(trigger_set: list[str], changed: set[str]) -> list[str]:
    """The changed paths a module's triggers match (an exact path, a glob, or a path under an ALWAYS_PREFIXES)."""
    out = set()
    for c in changed:
        if c.startswith(ALWAYS_PREFIXES):
            out.add(c)
            continue
        for t in trigger_set:
            if c == t or (any(x in t for x in "*?[") and fnmatch.fnmatchcase(c, t)):
                out.add(c)
                break
    return sorted(out)


#: the daily full run: the fast tier runs every quarantined module when no verdict of the last DAILY_HOURS was made with
#: none left out (the hook tags each verdict's pass line with QUARANTINE_TAG; scripts/pre-commit)
DAILY_HOURS = 24.0
QUARANTINE_TAG = "[quarantine: "
NONE_LEFT_OUT = "[quarantine: none left out"


def last_full_run(log: Path | None) -> datetime | None:
    """The newest verdict (UTC) of `log` (`<git-common-dir>/fasttier-verdicts.log`) whose pass line says no
    quarantined module was left out; None when there is none or no log."""
    if log is None or not Path(log).is_file():
        return None
    best = None
    for ln in Path(log).read_text(encoding="utf-8", errors="replace").splitlines():
        f = ln.split("\t")
        if len(f) >= 4 and NONE_LEFT_OUT in f[3] and not f[3].startswith("tier="):
            try:
                when = datetime.strptime(f[1], "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)
            except ValueError:
                continue
            best = when if best is None or when > best else best
    return best


def select(root: Path = ROOT, index: str | None = None, verdicts: Path | None = None,
           now: datetime | None = None, daily_hours: float = DAILY_HOURS) -> tuple[list[str], dict[str, list[str]]]:
    """(the quarantined modules to leave out of this commit's fast tier, {the modules that run: the changed files that
    triggered them}). With `verdicts` (the hook's log), the daily full run: when no verdict of the last `daily_hours`
    left none out, everything runs."""
    root = Path(root)
    q = quarantined(root)
    changed = changed_paths(root, index)
    if changed is None:
        return [], {m: ["(no HEAD: everything runs)"] for m in q}
    if verdicts is not None:
        last = last_full_run(verdicts)
        now = datetime.now(timezone.utc) if now is None else now
        if last is None or (now - last).total_seconds() > daily_hours * 3600:
            why = (f"(the daily full run: no verdict without the quarantine since "
                   f"{'ever' if last is None else last.strftime('%Y-%m-%dT%H:%M:%SZ')})")
            return [], {m: [why] for m in q}
    decl = ties(root)
    out, ran = [], {}
    RS = _rs()
    with RS._memo(), _pinned(root):
        for m in sorted(q):
            if not (root / m).is_file():
                continue                                 # gone: nothing to leave out (the check names it)
            h = hit(triggers(m, root, decl), changed)
            if h:
                ran[m] = h
            else:
                out.append(m)
    return out, ran


# ------------------------------------------------------------------------------------------------ the refusals

_REACH: dict[tuple, list[str]] = {}
#: the fingerprint of the call in progress (`_pinned`): one walk of the folders a top-level call, not one a reach
_FP: dict[str, int] = {}


def _fingerprint(root: Path) -> tuple:
    """Every .py file of the folders a reach can cross, with its size and modification time: a reach worked out under
    one fingerprint holds while it is unchanged (an edited, added or removed file changes it)."""
    out = []
    for d in ("tests", "extended", "scripts", "identity"):
        base = Path(root) / d
        if not base.is_dir():
            continue
        for f in sorted(base.rglob("*.py")):
            try:
                st = f.stat()
            except OSError:
                continue
            out.append((f.as_posix(), st.st_mtime_ns, st.st_size))
    return tuple(out)


def _reach_of(path: Path, root: Path) -> list[str]:
    """records_scan.reach, kept for the process while no .py file of the reach's folders changed (`_fingerprint`):
    the refusals and the selection ask for the same reaches many times."""
    RS = _rs()
    fp = _FP.get(str(root))
    key = (str(RS.ROOT), str(Path(path)), fp if fp is not None else hash(_fingerprint(root)))
    if key not in _REACH:
        _REACH[key] = RS.reach(Path(path))
    return _REACH[key]


class _pinned:
    """Within a top-level call (`select`, `refusals`) the folders are walked once for the fingerprint."""

    def __init__(self, root: Path) -> None:
        self.key = str(root)

    def __enter__(self):
        self.outer = self.key in _FP
        if not self.outer:
            _FP[self.key] = hash(_fingerprint(Path(self.key)))
        return self

    def __exit__(self, *exc) -> None:
        if not self.outer:
            _FP.pop(self.key, None)


def listings(module: str, root: Path = ROOT) -> list[str]:
    """Every `file: how` of a quarantined module's reach that lists a folder or scans the tree (E-280's lesson: a file
    found by a listing is read without being named, so no trigger sees a change to it, or a new one). Such a module is
    quarantined only with a declared tie (tests/quarantine_ties.txt) naming what it lists."""
    RS = _rs()
    root = Path(root)
    out = []
    for rel in full_reach(module, root):
        if not rel.endswith(".py"):
            continue
        how = _facts(root / rel)[2]
        if how is None:
            out.append(f"{rel}: unparsable")
            continue
        out += [f"{rel}: {h}" for h in sorted(how)]
    return out


def _imports_of(path: Path) -> set[str]:
    return _facts(path)[0]


def importers(module: str, root: Path = ROOT, skip: set[str] = frozenset()) -> list[str]:
    """Every .py file of tests/, extended/, scripts/, identity/ (or the root conftest.py) outside `skip` that imports
    `module` by its name or names its file in a string constant."""
    root = Path(root)
    stem = Path(module).stem
    out = []
    files = [root / "conftest.py"] + [p for d in ("tests", "extended", "scripts", "identity")
                                      for p in sorted((root / d).rglob("*.py"))]
    for p in files:
        if not p.is_file():
            continue
        rel = p.relative_to(root).as_posix()
        if rel == module or rel in skip:
            continue
        if stem in _imports_of(p) or any(c.replace("\\", "/").endswith(f"{stem}.py") for c in _constants(p)):
            out.append(rel)
    return out


def refusals(root: Path = ROOT) -> list[str]:
    """Every reason the quarantine list does not hold (empty: it holds)."""
    RS = _rs()
    with RS._memo(), _pinned(Path(root)):
        return _refusals(Path(root), RS)


def _refusals(root: Path, RS) -> list[str]:
    try:
        q = quarantined(root)
        decl = ties(root)
    except ValueError as e:
        return [str(e)]
    out = []
    for m in decl:
        if LINE.fullmatch(m) and m not in q:
            out.append(f"{TIES} ties {m}, which is not quarantined")
        elif not LINE.fullmatch(m) and not (root / m).is_file():
            out.append(f"{TIES} ties {m}, which is no file of this tree")
    guards: set[str] = set()
    sys.path.insert(0, str(HERE))
    try:
        import draft_tier as DT
        import hook_preflight as HP
        guards |= set(DT.GUARDS) | {t.split("::")[0] for t in HP.targets(root)}
    finally:
        sys.path.pop(0)
    skip = set(q)
    live_set = live_code(root) if q else set()
    for m, why in sorted(q.items()):
        p = root / m
        name = Path(m).name
        if not p.is_file():
            out.append(f"{m}: no such module")
            continue
        if RS.has_marker(p):
            out.append(f"{m}: it carries the records marker (records tests are never quarantined)")
        if m in guards:
            out.append(f"{m}: a guard of the draft tier or a preflight target")
        for n in NEVER_NAMES:
            if n in name:
                out.append(f"{m}: its name names a never-quarantined class ({n})")
        for n in LIVE_NAMES:
            if n in name:
                out.append(f"{m}: its name names a live item ({n})")
        live = sorted(set(subject(m, root)) & live_set)
        if live:
            out.append(f"{m}: it tests live code ({', '.join(live)})")
        if m not in decl:
            lst = [x for x in listings(m, root) if x.split(": ", 1)[0] not in decl]
            if lst:
                out.append(f"{m}: its reach lists a folder or scans the tree, and {TIES} declares no tie for it "
                           f"({'; '.join(lst[:4])}{' ...' if len(lst) > 4 else ''})")
        imp = importers(m, root, skip)
        if imp:
            out.append(f"{m}: imported or named by a file that is not quarantined ({', '.join(imp[:5])})")
    return out


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--list", action="store_true")
    g.add_argument("--why", default=None)
    g.add_argument("--select", action="store_true")
    g.add_argument("--check", action="store_true")
    ap.add_argument("--index", default="")
    ap.add_argument("--verdicts", type=Path, default=None,
                    help="the hook's verdict log: with it, the daily full run (DAILY_HOURS)")
    ap.add_argument("--out", type=Path, default=None)
    ap.add_argument("--root", default=str(ROOT))
    a = ap.parse_args(argv)
    root = Path(a.root)
    for s in (sys.stdout, sys.stderr):
        try:
            s.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass
    if a.list:
        for m, why in sorted(quarantined(root).items()):
            print(f"{m}\t{why}")
        return EXIT_OK
    if a.why:
        for t in triggers(a.why, root):
            print(t)
        return EXIT_OK
    if a.check:
        probs = refusals(root)
        for p in probs:
            print(f"quarantine: REFUSED -- {p}")
        print(f"quarantine: {len(quarantined(root))} modules quarantined, {len(probs)} refusal(s)")
        return EXIT_REFUSED if probs else EXIT_OK
    try:
        out, ran = select(root, a.index or None, a.verdicts)
    except (OSError, ValueError) as e:
        print(f"quarantine: CANNOT DECIDE ({e}); every quarantined module runs", flush=True)
        return EXIT_UNDECIDED
    if a.out is not None:
        a.out.write_text("".join(f"{m}\n" for m in out), encoding="utf-8", newline="\n")
    print(f"quarantine: {len(out)} frozen-study module(s) left out of this commit's fast tier (no file of their reach "
          f"in its diff); {len(ran)} run because the diff touches their reach", flush=True)
    for m, h in sorted(ran.items()):
        print(f"quarantine:   runs {m} ({', '.join(h[:3])}{' ...' if len(h) > 3 else ''})", flush=True)
    return EXIT_OK


if __name__ == "__main__":
    raise SystemExit(main())
