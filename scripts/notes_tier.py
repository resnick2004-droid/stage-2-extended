"""The quick check for a commit that changes only notes: run the tests that read the notes being saved, and no others.

    python scripts/notes_tier.py --measure                 find out which test reads which note (about half an hour, in
                                                           the background; run it after code changes are merged)
    python scripts/notes_tier.py --run -m "<selection>"    what the pre-commit hook's records tier runs

Why it is safe. The code under a notes commit was passed in full (the hook's own condition), so a test's answer can change
only if the test reads a note that changed. `--measure` watches every test marked `records` while it runs (scripts/
notes_trace: each file opened or copied, folder listed, git command and child program, in the test and its Python
children) and writes what each one read, and the exact text (blob id) of every note at that moment. A notes commit then runs:
  - every test that read a note whose text is not the one recorded, whichever commit changed it;
  - when a note is new since the list, also every test that listed this tree's root or docs/, or asked `git status`: that
    shows which files differ, never what is in them, and every gate already runs with the commit's own files staged;
  - when any other branch has moved since the measurement, also every test that read code or results on another branch;
  - always, every test whose reading could not be seen in full (a git command that shows changing content, a program that
    is not Python, a child the watcher did not enter) and every test that failed or was skipped while being measured.
  - every new test of a file that reads such a note while it is loaded: a note can create tests (one for each declaration
    pinned in DECISIONS.md). pytest lists those files' tests anew, and a test that is gone leaves the list.
A note read while a test file is loaded counts for all of its tests. The tests a commit runs are watched again, and when all
pass the list takes their new readings and the notes' new texts. So the list always describes the notes last checked: a skipped
test read nothing that differs from what it read when it last passed.

When it does not apply. The list is kept under the exact code it was measured on (every tracked or untracked file that
is not a note, and the Python version). Any other code has no list, and the whole records tier runs as before: a stale list
is never used. The hook's other checks (vendor, licence, form gate, the tree is the index, the base has a verdict) are
untouched, and so is the full tier for anything that is not a note.

A file whose every test a note could remove would leave the list; none can today (parametrize keeps a placeholder test).

What it cannot see: a shared module that keeps a note's text in a variable of its own (functools caches are cleared before
each test, such a variable is not; none is known), and files git ignores, which a notes commit does not change either.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import platform
import re
import shutil
import subprocess
import sys
import tempfile
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
TOP = ("DECISIONS.md", "STATUS.md", "TASK_QUEUE.md", "PROGRESS.md", "ROADMAP.md", "config/mac_assignments.json")
LOW = {p.lower() for p in TOP}
MEASURED = "records and (not slow and not heavy)"
SHA = r"[0-9a-f]{7,40}"
#: git commands that show nothing a notes commit can change: a fixed commit's content, the ignore rules
FIXED_GIT = re.compile(rf"^(-C \S+ )?(cat-file (-e|-t|-p) {SHA}(\^\{{commit\}})?$|show {SHA}:\S+$|check-ignore )")
#: names only: a listing without blob ids (-s, --stage) or change marks (-m, --modified, -t, -v), and the plain status
LIST_GIT = re.compile(r"^(-C \S+ )?(ls-files\b(?!.* (-[a-z]*[smtvf][a-z]*|--(stage|modified|format\S*|debug|eol))( |$))"
                      r"|status --porcelain( -z)?( --untracked-files=\w+)?$)")
SHOW_GIT = re.compile(r"^(?:-C \S+ )?show ([\w./-]+):(\S+)$")


def shown(what: str) -> str:
    """What `git show <name>:<path>` depends on: "" (nothing a notes commit changes: the code at HEAD is the measured code),
    "refs" (another branch's code or results), or "always" (a note, or any other command)."""
    m = SHOW_GIT.match(what)
    if not m or is_note(m[2]) or m[2].endswith("/"):
        return "always"
    return "" if m[1] == "HEAD" else "refs"


def is_note(path: str) -> bool:
    return path in TOP or (path.startswith("docs/") and path.endswith(".md"))


def git(*a: str, stdin: str | None = None) -> str:
    return subprocess.run(["git", *a], cwd=ROOT, capture_output=True, text=True, encoding="utf-8", input=stdin, check=True).stdout


def tree() -> dict[str, str]:
    """{path: mode and blob id} of the work tree: every file git would track, as it is on disk."""
    files = {}
    for ln in git("ls-files", "-s", "-z").split("\0"):
        if ln:
            meta, path = ln.split("\t", 1)
            files[path] = " ".join(meta.split()[:2])
    dirty = [p for p in (git("diff", "--name-only", "--no-ext-diff", "-z") + git("ls-files", "-o", "--exclude-standard", "-z")).split("\0") if p]
    here = [p for p in dirty if (ROOT / p).is_file()]
    if here:
        for p, h in zip(here, git("hash-object", "--stdin-paths", stdin="\n".join(here) + "\n").split()):
            files[p] = "work " + h
    for p in dirty:
        if not (ROOT / p).exists():
            files.pop(p, None)
    return files


def notes_of(files: dict[str, str]) -> dict[str, str]:
    """{note: blob id}"""
    return {k: v.split()[1] for k, v in files.items() if is_note(k)}


def code_digest(files: dict[str, str] | None = None) -> str:
    """One hash for all code in the work tree: every file but the notes, and the Python version."""
    text = "\n".join(f"{v}\t{k}" for k, v in sorted((tree() if files is None else files).items()) if not is_note(k))
    return hashlib.sha256(f"{platform.python_version()} {sys.platform}\n{text}".encode()).hexdigest()


def refs_digest() -> str:
    """Every branch and tag but the one being committed to and its copy on a remote."""
    me = subprocess.run(["git", "symbolic-ref", "-q", "--short", "HEAD"], cwd=ROOT, capture_output=True, text=True).stdout.strip()
    rows = [ln for ln in git("for-each-ref", "--format=%(refname) %(objectname)").splitlines()
            if not me or not re.fullmatch(rf"refs/(heads|remotes/[^/]+)/{re.escape(me)}", ln.split(" ")[0])]
    return hashlib.sha256("\n".join(rows).encode()).hexdigest()


def store() -> Path:
    return Path(git("rev-parse", "--path-format=absolute", "--git-common-dir").strip()) / "notes-tier"


# ---- measuring -----------------------------------------------------------------------------------------------------
def read_trace(folder: Path) -> dict:
    """{id: {"files": [...], "lists": bool, "refs": bool, "always": why or "", "load": bool}} from the watcher's files; `load`: its
    file reads something a notes commit can change while it is loaded, so the notes may decide which tests it holds."""
    files, lists, refs, always = defaultdict(set), set(), set(), {}
    start, seen = defaultdict(int), defaultdict(int)
    outcome, seconds, phases = {}, defaultdict(float), defaultdict(set)
    for f in sorted(folder.glob("t.*")):
        for ln in f.read_text(encoding="utf-8").splitlines():
            name, kind, what = ln.split("\t", 2)
            if kind == "time":
                phase, sec, out, node = what.split(" ", 3)
                seconds[node] += float(sec)
                phases[node].add(phase)
                outcome[node] = out if out != "passed" else outcome.get(node, "passed")
            elif kind == "open":
                w = what[5:] if what.startswith("copy ") else what.rsplit(" ", 1)[0]
                p = os.path.normcase(w).replace("\\", "/")
                root = os.path.normcase(str(ROOT)).replace("\\", "/") + "/"
                files[name].add(p[len(root):] if p.startswith(root) else p)
            elif kind == "list":
                (always.__setitem__(name, "copies the tree") if what.startswith("copytree") else lists.add(name))
            elif kind == "git":
                if LIST_GIT.match(what):
                    lists.add(name)
                elif what.startswith("clone ") and os.path.normcase(str(ROOT)) not in os.path.normcase(what):
                    pass                                       # a test's own temporary repository
                elif not FIXED_GIT.match(what):
                    k = shown(what)
                    if k == "refs":
                        refs.add(name)
                    elif k:
                        always[name] = f"git {what[:60]}"
            elif kind == "child":
                if not what.lower().startswith("cmd /c mklink"):
                    always[name] = f"runs {what[:60]}"
            elif kind == "pystart":
                start[name] += 1
            elif kind == "pyloaded":
                seen[name] += 1
    for name, k in start.items():
        if k > seen[name]:
            always.setdefault(name, "a Python child the watcher did not enter")
    tests = {}
    for node in sorted(outcome):
        mod = "MODULE " + node.split("::")[0]
        whole = {"setup", "call", "teardown"} <= phases[node]
        why = ("" if whole or outcome[node] != "passed" else "it did not finish while being measured") or always.get(node) or always.get(mod) or ("" if outcome[node] == "passed" else f"it {outcome[node]} while being measured")
        tests[node] = {"files": sorted(files[node] | files[mod]), "lists": node in lists or mod in lists,
                       "refs": node in refs or mod in refs, "always": why,
                       "load": mod in lists or mod in refs or mod in always or any(p.endswith(".md") or p in LOW for p in files[mod]),
                       "s": round(seconds[node], 3)}
    return tests


def settled(before: dict[str, str]) -> dict[str, str]:
    """The notes whose text did not change while the tests ran; one that did counts as new next time."""
    after = notes_of(tree())
    return {p: h for p, h in before.items() if after.get(p) == h}


def save(tests: dict, digest: str, refs: str, notes: dict[str, str]) -> Path:
    d = store()
    d.mkdir(exist_ok=True)
    out = d / f"{digest}.json"
    tmp = out.with_suffix(f".{os.getpid()}.tmp")
    tmp.write_text(json.dumps({"code": digest, "refs": refs, "notes": notes, "selection": MEASURED, "tests": tests}, indent=0), encoding="utf-8", newline="\n")
    os.replace(tmp, out)
    return out


def watched(work: Path) -> dict[str, str]:
    """The environment of a pytest run whose tests are watched (with `-p plugin`)."""
    return dict(os.environ, S2X_NOTES_TRACE=str(work / "t"), PYTHONDONTWRITEBYTECODE="1", OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1",
                PYTHONPATH=os.pathsep.join(x for x in (str(HERE / "notes_trace"), os.environ.get("PYTHONPATH", "")) if x))


def collected(only: list[str] = ()) -> set[str]:
    """The tests the records tier holds now (in these files), by pytest's own list."""
    p = subprocess.run([sys.executable, "-m", "pytest", "--collect-only", "-q", "-o", "addopts=", "-p", "no:cacheprovider", "-m", MEASURED, *only],
                       cwd=ROOT, capture_output=True, text=True, encoding="utf-8", errors="replace")
    ids = {ln.rstrip() for ln in p.stdout.splitlines() if re.match(r"\S+\.py::", ln)}
    if p.returncode or not ids:
        raise SystemExit(f"REFUSED: pytest could not list the tests (exit {p.returncode})")
    return ids


def measure(workers: int) -> int:
    files, refs, want = tree(), refs_digest(), collected()
    digest = code_digest(files)
    work = Path(tempfile.mkdtemp(prefix="s2x-notes-trace-"))
    rc = subprocess.run([sys.executable, str(HERE / "fasttier_lock.py"), "run", "--", sys.executable, "-m", "pytest", "-q", "-o", "addopts=",
                         "-n", str(workers), "--dist", "loadfile", "-p", "plugin", "-p", "no:cacheprovider", "-m", MEASURED], cwd=ROOT,
                        env=watched(work)).returncode
    if code_digest() != digest:
        raise SystemExit("REFUSED: the code changed while it was being measured; measure again")
    tests = read_trace(work)
    if rc not in (0, 1) or set(tests) != want:
        raise SystemExit(f"REFUSED: the measurement is not whole (exit {rc}; {len(want - set(tests))} tests missing, "
                         f"{len(set(tests) - want)} unknown); nothing saved, the trace is in {work}")
    out = save(tests, digest, refs, settled(notes_of(files)))
    print(f"notes tier: {len(tests)} tests measured, {sum(bool(t['always']) for t in tests.values())} of them always run; wrote {out}")
    shutil.rmtree(work, ignore_errors=True)
    return 0


# ---- the check -----------------------------------------------------------------------------------------------------
def differ(then: dict[str, str], now: dict[str, str]) -> list[tuple[str, str]]:
    """(M, A or D; note) for every note whose text is not the recorded one."""
    return [("M" if p in then and p in now else "A" if p in now else "D", p) for p in sorted({**then, **now}) if then.get(p) != now.get(p)]


def select(tests: dict, changed: list[tuple[str, str]], moved: bool = True) -> list[str]:
    """The tests to run when these (status, path) notes differ from the recorded ones; `moved`: another branch moved since the measurement."""
    paths = {os.path.normcase(p).replace("\\", "/") for _, p in changed}
    added = any(s != "M" for s, _ in changed)
    return [n for n, t in tests.items() if t["always"] or (added and t["lists"]) or (moved and t["refs"]) or paths & set(t["files"])]


def whole_tier(o) -> int:
    return subprocess.run([sys.executable, str(HERE / "fasttier_xdist.py"), "--work", str(o.work), "-m", o.selection], cwd=ROOT).returncode


def run(o) -> int:
    say = lambda s: print(s, flush=True)  # noqa: E731
    if o.index:
        os.environ["GIT_INDEX_FILE"] = o.index
    try:
        changed = [(a[0], b) for a, b in _pairs(git("diff-index", "--cached", "--name-status", "--no-renames", "-z", "HEAD", "--"))]
        files = tree()
        digest = code_digest(files)
    finally:
        os.environ.pop("GIT_INDEX_FILE", None)               # the tests' own git must never inherit the commit's index
    f = store() / f"{digest}.json"
    if o.selection != MEASURED or not changed or not all(is_note(p) and s in "AM" for s, p in changed) or not f.exists():
        say("notes tier: no measured list for this code (python scripts/notes_tier.py --measure makes one, in the background); "
            "the whole records tier runs")
        return whole_tier(o)
    kept = json.loads(f.read_text(encoding="utf-8"))
    tests, refs = kept["tests"], refs_digest()
    ids = select(tests, sorted({*changed, *differ(kept["notes"], notes_of(files))}), kept["refs"] != refs)
    again = sorted({n.split("::")[0] for n in ids if tests[n].get("load")})
    if again:
        now = collected(again)
        tests = {n: t for n, t in tests.items() if n in now or n.split("::")[0] not in again}
        ids = [n for n in ids if n in tests] + sorted(now - set(tests))
    if not ids:
        say("notes tier: the list selects nothing, which cannot be right; the whole records tier runs")
        return whole_tier(o)
    import fasttier_xdist as X
    X.join_kill_on_close_job()
    n = X.choose_workers(X.available_gb(), reserve_gb=X.reserve_for(X.run_lock_held()), cap=X.cap_from_env()) if X.xdist_available() else 1
    o.work.mkdir(parents=True, exist_ok=True)
    trace = Path(tempfile.mkdtemp(prefix="trace-", dir=o.work))
    args = o.work / "notes-tests.txt"
    args.write_text("\n".join(ids) + "\n", encoding="utf-8", newline="\n")
    say(f"notes tier: {len(ids)} of {len(tests)} records tests read what this commit changes ({', '.join(p for _, p in changed)[:200]}); "
        f"{n} at a time")
    more = ["-n", str(n), "--dist", "loadfile"] if n > 1 else []
    p = subprocess.run([sys.executable, "-m", "pytest", "-o", "addopts=", "-q", "-p", "plugin", *more, f"@{args}"], cwd=ROOT,
                       env=watched(trace), stdout=subprocess.PIPE,
                       stderr=subprocess.STDOUT, text=True, encoding="utf-8", errors="replace")
    say(p.stdout)
    if p.returncode:
        shutil.rmtree(trace, ignore_errors=True)
        return p.returncode
    done = sum(int(k) for k, _ in re.findall(r"(\d+) (passed|skipped|xfailed|xpassed)", p.stdout.strip().splitlines()[-1]))
    again = read_trace(trace)
    if done != len(ids) or set(again) != set(ids):
        say(f"notes tier REFUSED: {len(ids)} tests selected, {done} reported")
        return 2
    save({**tests, **again}, digest, refs, settled(notes_of(files)))
    shutil.rmtree(trace, ignore_errors=True)
    say(f"{done} passed [notes tier: the tests that read these notes, of {len(tests)}; code {digest[:12]}]")
    return 0


def _pairs(z: str):
    x = [p for p in z.split("\0") if p]
    return list(zip(x[::2], x[1::2]))


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--measure", action="store_true")
    ap.add_argument("--run", action="store_true")
    ap.add_argument("--workers", type=int, default=3)
    ap.add_argument("--index", default="")
    ap.add_argument("--work", type=Path, default=Path(tempfile.gettempdir()) / "s2x-notes-tier")
    ap.add_argument("-m", dest="selection", default=MEASURED)
    o = ap.parse_args(argv)
    if o.measure == o.run:
        ap.error("one of --measure and --run")
    return measure(o.workers) if o.measure else run(o)


if __name__ == "__main__":
    sys.exit(main())
