"""The records trace (Q-236): which tests read a record or a document, observed while the suite runs.

    S2X_RECORDS_TRACE=<dir> python -m pytest -p extended.records_trace ...      # every pytest process, and its children

**What it observes.** With `S2X_RECORDS_TRACE` naming a folder, this plugin puts an audit hook (`sys.addaudithook`)
in the pytest process -- and, through `extended/records_trace_site/sitecustomize.py` on `PYTHONPATH`, in every Python
child of a test -- and wraps the path-existence calls Python does not audit (`os.stat`, `os.lstat`, `os.path.exists`,
`isfile`, `isdir`, `lexists`, `islink`). Each observation that can see a record is written once per owner to
`<dir>/trace-<pid>.jsonl`, as `{"owner": <node id, or "collect:<file>">, "kind": ..., "what": ...}`:

* `open`, `copy`: a file opened or copied that is a record path (`scripts/records_scope.is_record_path`, relative to
  the tree this module is in);
* `list`: a folder listed (`os.listdir`, `os.scandir`, `glob`) that is, or lies under, `docs/` or `prereg/`;
* `stat`: an existence or type check of such a path, or of a record file;
* `git`: a git command (not one of the inert ones, `scripts/records_scope.GIT_INERT`) run in this tree, which sees its
  index, work tree or history;
* `child-untraced`, `child-shell`: a Python child that cannot carry the trace (`-I`, `-E`, `-S`, or an environment
  without it) or a shell child, run with this tree as its working directory or naming a file in it -- what it reads
  is not seen, so it is counted as a read.

The owner is the test running (setup, call and teardown) or, at collection, the test file being collected; a child
inherits its parent's owner (`S2X_RECORDS_OWNER`). Nothing is observed outside a trace folder: without the variable
the plugin does nothing, and it never changes what a test sees except the two variables a child inherits.

Measurement only (Q-236's measured check); nothing selects or deselects a test.
"""
from __future__ import annotations

import json
import os
import sys
import threading
from pathlib import Path

ENV_DIR = "S2X_RECORDS_TRACE"
ENV_OWNER = "S2X_RECORDS_OWNER"
ROOT = Path(__file__).resolve().parent.parent
SITE_DIR = Path(__file__).resolve().parent / "records_trace_site"
RECORD_FILES = ("DECISIONS.md", "STATUS.md", "TASK_QUEUE.md", "PROGRESS.md")
RECORD_DIRS = ("docs", "prereg")
_RECORD_FILES_LOW = frozenset(r.lower() for r in RECORD_FILES)
GIT_INERT = frozenset({"init", "var", "--exec-path", "--version", "version", "config", "hash-object", "help", "clone"})
REV_PARSE_PLACES = frozenset({"--show-toplevel", "--git-dir", "--git-common-dir", "--absolute-git-dir",
                              "--path-format=absolute", "--show-prefix", "--is-inside-work-tree", "--show-cdup"})
_EVENTS = frozenset({"open", "os.listdir", "os.scandir", "glob.glob", "glob.glob/2", "shutil.copyfile",
                     "shutil.copytree", "subprocess.Popen"})
_SHELLS = ("sh", "bash", "cmd", "powershell", "pwsh")


def _split(line: str) -> list[str]:
    """A command line's words (Windows quoting: shlex's non-POSIX split, each word's quotes removed)."""
    import shlex

    try:
        return [w[1:-1] if len(w) >= 2 and w[0] == w[-1] == '"' else w for w in shlex.split(line, posix=False)]
    except ValueError:
        return line.split()


def _norm(p: str) -> str:
    return os.path.normcase(os.path.abspath(p))


class Tracer:
    def __init__(self, folder: Path, root: Path = ROOT):
        self.root = _norm(str(root))
        self.root_sep = self.root + os.sep
        self.folder = Path(folder)
        self.folder.mkdir(parents=True, exist_ok=True)
        self.out = open(self.folder / f"trace-{os.getpid()}.jsonl", "a", encoding="utf-8", buffering=1)
        self.seen: set[tuple[str, str, str, str]] = set()
        self.lock = threading.Lock()
        self.local = threading.local()
        self.owner = os.environ.get(ENV_OWNER, "") or f"process:{os.getpid()}"
        self.current: str | None = None
        self.site = _norm(str(SITE_DIR))

    # -------------------------------------------------------------------------------------------- classification
    def rel(self, path) -> str | None:
        """The tree-relative path (forward slashes) of a path inside this tree, else None."""
        try:
            if isinstance(path, int):
                return None
            p = os.fsdecode(os.fspath(path))
        except (TypeError, ValueError):
            return None
        if not p:
            return None
        a = os.path.abspath(p)
        n = os.path.normcase(a)
        if n == self.root:
            return ""
        if not n.startswith(self.root_sep):
            return None
        return a[len(self.root_sep):].replace("\\", "/")

    @staticmethod
    def is_record(rel: str) -> bool:
        if rel.lower() in _RECORD_FILES_LOW:
            return True
        low = rel.lower()
        return low.startswith(tuple(d + "/" for d in RECORD_DIRS)) and low.endswith(".md")

    @staticmethod
    def under_record_dir(rel: str) -> bool:
        low = rel.lower()
        if low in RECORD_DIRS:
            return True
        if not low.startswith(tuple(d + "/" for d in RECORD_DIRS)):
            return False
        last = low.rsplit("/", 1)[-1]
        return low.endswith(".md") or "." not in last        # a Markdown file, or a folder

    def git_read(self, argv: list[str]) -> str | None:
        words = argv[1:]
        i = 0
        while i < len(words):
            w = words[i]
            if w in ("-c", "-C"):
                i += 2
                continue
            if w.startswith("-") and w not in GIT_INERT:
                i += 1
                continue
            break
        if i >= len(words):
            return None
        sub = words[i]
        if sub == "rev-parse" and words[i + 1:] and all(x in REV_PARSE_PLACES for x in words[i + 1:]):
            return None
        if sub in GIT_INERT:
            return None
        return " ".join(argv[: i + 2 + 2])

    # -------------------------------------------------------------------------------------------- recording
    def owner_now(self) -> str:
        return self.current or self.owner        # one test at a time in a pytest process; its threads included

    def where(self) -> str:
        """The innermost frame whose code is a file of this tree (other than this module): the module that read."""
        f = sys._getframe(2)
        while f is not None:
            fn = f.f_code.co_filename
            if fn and fn.endswith(".py") and "records_trace" not in fn:
                r = self.rel(fn)
                if r:
                    return r
            f = f.f_back
        return "-"

    def hit(self, kind: str, what: str) -> None:
        where = self.where()
        key = (self.owner_now(), kind, what, where)
        if key in self.seen:
            return
        with self.lock:
            if key in self.seen:
                return
            self.seen.add(key)
            self.local.busy = True
            try:
                self.out.write(json.dumps({"owner": key[0], "kind": kind, "what": what, "where": where,
                                           "pid": os.getpid()}) + "\n")
            finally:
                self.local.busy = False

    def audit(self, event: str, args) -> None:
        if event not in _EVENTS or getattr(self.local, "busy", False):
            return
        self.local.busy = True
        try:
            self._audit(event, args)
        except Exception:                                  # an observer never breaks what it observes
            pass
        finally:
            self.local.busy = False

    def _audit(self, event: str, args) -> None:
        if event == "open":
            r = self.rel(args[0])
            if r is not None and self.is_record(r):
                self.local.busy = False
                self.hit("open", r)
        elif event in ("os.listdir", "os.scandir"):
            path = args[0] if args and args[0] is not None else "."
            r = self.rel(path)
            if r is not None and self.under_record_dir(r):
                self.local.busy = False
                self.hit("list", r)
        elif event in ("glob.glob", "glob.glob/2"):
            pat, root_dir = args[0], (args[2] if len(args) > 2 else None)
            full = os.path.join(os.fspath(root_dir), os.fspath(pat)) if root_dir else os.fspath(pat)
            r = self.rel(full)
            if r is not None and any(r.lower().startswith(d) for d in RECORD_DIRS):
                self.local.busy = False
                self.hit("list", r)
        elif event in ("shutil.copyfile", "shutil.copytree"):
            r = self.rel(args[0])
            if r is not None and (self.is_record(r) or self.under_record_dir(r) or r == ""):
                self.local.busy = False
                self.hit("copy", r or ".")
        elif event == "subprocess.Popen":
            self._popen(*args[:4])

    def _popen(self, executable, argv, cwd, env) -> None:
        if isinstance(argv, (str, bytes)):
            words = _split(os.fsdecode(argv))                # Windows: the audit event carries the command line
        else:
            words = [os.fsdecode(os.fspath(a)) if not isinstance(a, str) else a for a in (argv or [])]
        exe = os.fsdecode(os.fspath(executable)) if executable is not None else (words[0] if words else "")
        base = os.path.basename(exe).lower()
        if base.endswith(".exe"):
            base = base[:-4]
        here = cwd if cwd is not None else os.getcwd()
        in_tree = self.rel(here) is not None
        names_tree = any(self.rel(w) is not None for w in words[1:] if w and not w.startswith("-") and len(w) < 400)
        self.local.busy = False
        if base == "git":
            c = here
            ws = words
            if "-C" in ws:
                k = ws.index("-C")
                if k + 1 < len(ws):
                    c = os.path.join(here, ws[k + 1])
            if self.rel(c) is not None:
                why = self.git_read(ws)
                if why:
                    self.hit("git", why)
        elif base.startswith("python") or (exe and _norm(exe) == _norm(sys.executable)):
            e = env if env is not None else os.environ
            flags = set()
            for w in words[1:]:
                if not w.startswith("-") or w in ("-c", "-m"):
                    break
                flags.update(ch for ch in w[1:] if ch.isalpha())
            carried = bool(e.get(ENV_DIR)) and self.site in [_norm(x) for x in e.get("PYTHONPATH", "").split(os.pathsep) if x]
            if (flags & {"I", "E", "S"} or not carried) and (in_tree or names_tree):
                self.hit("child-untraced", " ".join(words[:6]))
        elif base in _SHELLS and (in_tree or names_tree):
            self.hit("child-shell", " ".join(words[:6]))

    # -------------------------------------------------------------------------------------------- the unaudited checks
    def wrap_stats(self) -> None:
        import ntpath
        import posixpath

        tracer = self

        def wrap(fn, kind):
            def inner(path, *a, **k):
                if not getattr(tracer.local, "busy", False):
                    tracer.local.busy = True
                    try:
                        r = tracer.rel(path)
                        hit = r is not None and (tracer.is_record(r) or tracer.under_record_dir(r))
                    except Exception:
                        hit = False
                    finally:
                        tracer.local.busy = False
                    if hit:
                        tracer.hit(kind, r)
                return fn(path, *a, **k)
            inner.__wrapped__ = fn
            inner.__name__ = getattr(fn, "__name__", "wrapped")
            return inner

        os.stat = wrap(os.stat, "stat")
        os.lstat = wrap(os.lstat, "stat")
        mod = ntpath if os.name == "nt" else posixpath
        for name in ("exists", "isfile", "isdir", "lexists", "islink"):
            if hasattr(mod, name):
                setattr(mod, name, wrap(getattr(mod, name), "stat"))

    def child_env(self) -> None:
        """What a child inherits: the trace folder, the site folder first on PYTHONPATH."""
        os.environ[ENV_DIR] = str(self.folder)
        pp = [x for x in os.environ.get("PYTHONPATH", "").split(os.pathsep) if x]
        if self.site not in [_norm(x) for x in pp]:
            os.environ["PYTHONPATH"] = os.pathsep.join([str(SITE_DIR), *pp])


_TRACER: Tracer | None = None
_ACTIVE = False                       # this process's pytest is the tree's own run (not a nested one in a temporary tree)


def start(folder: str | os.PathLike | None = None) -> Tracer | None:
    """Start the trace in this process (once, whichever copy of this module asks first: the plugin, or a child's
    sitecustomize, which loads it under another name): the audit hook, the wrapped checks, the children's environment."""
    global _TRACER
    t = getattr(sys, "_s2x_records_tracer", None)
    if t is not None:
        _TRACER = t
        return t
    folder = folder or os.environ.get(ENV_DIR)
    if not folder:
        return None
    t = Tracer(Path(folder))
    sys.addaudithook(t.audit)
    t.wrap_stats()
    t.child_env()
    sys._s2x_records_tracer = t
    _TRACER = t
    return t


# ------------------------------------------------------------------------------------------------ the pytest plugin
def pytest_configure(config):
    global _ACTIVE
    # A pytest started by a test (it inherits the test's S2X_RECORDS_OWNER) is that test's child: its reads stay the
    # test's, so it never names owners of its own.
    inherited = bool(os.environ.get(ENV_OWNER))
    if os.environ.get(ENV_DIR) and Path(str(config.rootpath)).resolve() == ROOT:
        _ACTIVE = start() is not None and not inherited


def _set_owner(owner: str | None) -> None:
    if _TRACER is None or not _ACTIVE:
        return
    _TRACER.current = owner
    if owner:
        os.environ[ENV_OWNER] = owner
    else:
        os.environ.pop(ENV_OWNER, None)


try:
    import pytest

    @pytest.hookimpl(wrapper=True)
    def pytest_runtest_protocol(item, nextitem):
        _set_owner(item.nodeid)
        try:
            return (yield)
        finally:
            _set_owner(None)

    @pytest.hookimpl(wrapper=True)
    def pytest_make_collect_report(collector):
        path = getattr(collector, "path", None)
        is_module = path is not None and str(path).endswith(".py")
        if is_module:
            r = _TRACER.rel(path) if (_TRACER and _ACTIVE) else None
            _set_owner(f"collect:{r if r is not None else path}")
        try:
            return (yield)
        finally:
            if is_module:
                _set_owner(None)
except ImportError:                                         # a child without pytest: only `start` is used
    pass
