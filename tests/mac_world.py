"""Q-229's synthetic world for the Mac run agent's tests: a fake origin (`git init --bare` in a temporary folder), the
lead's seed tree that pushes master to it, the Mac's clone (the agent's tree) and the PC's clone (the collect's), and a
fake run command (`scripts/fake_run.py` in the fake repository) that writes result files with sidecar manifests in the
vendored writer's form. No real bars, no engine, no run lock of this machine (the lock is a temporary file)."""
from __future__ import annotations

import atexit
import contextlib
import dataclasses
import gzip
import importlib.util
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from dataclasses import dataclass
from pathlib import Path
from typing import Callable

ROOT = Path(__file__).resolve().parent.parent
SCRIPTS = ROOT / "scripts"
if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))

FAKE_RUN = r'''"""A fake run (Q-229 tests): writes each --out CSV and a manifest in the vendored writer's form."""
import hashlib, json, os, subprocess, sys
from pathlib import Path

args = sys.argv[1:]
mode = args[args.index("--mode") + 1]
outs = [args[i + 1] for i, a in enumerate(args) if a == "--out"]
print("fake run", mode, flush=True)
if mode == "fail":
    print("Traceback (most recent call last): a planted failure", flush=True)
    sys.exit(1)
head = subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
for o in outs:
    p = Path(o)
    p.parent.mkdir(parents=True, exist_ok=True)
    if mode == "price":
        body = "row,close\n" + "".join(f"{i},{15000 + i * 0.25}\n" for i in range(10))
    elif mode == "pair":                                  # Q-262: only the pair 100*G/R is on the price grid
        body = "G,R\n" + "".join(f"{(1500000 + i * 25) / 10000:.4f},1\n" for i in range(10))
    elif mode == "big":                                   # Q-258: over the test origin's size limit, compressible
        body = "unit,value\n" + "".join(f"{i},{(i % 10) * 3}\n" for i in range(6000))
    else:
        body = "unit,value\n" + "".join(f"{i},{i * 3}\n" for i in range(10))
    p.write_bytes(body.encode())
    commit = "0" * 40 if mode == "wrongcommit" else head
    # as extended/results.py writes it (no host: the file is frozen), the checkout as the Mac's would be named
    clean = {"name": os.environ["S2X_CLEAN_RUN"], "marker": "S2X_CLEAN_RUN",
             "checkout": "/Users/op/stage2-extended-runs/" + os.environ["S2X_CLEAN_RUN"]}
    m = {"result_file": p.name, "script": "scripts/fake_run.py", "seed": None, "parameters": {"mode": mode},
         "timestamp": "2026-11-27T00:00:00+00:00", "rows": body.count("\n") - 1, "columns": body.split("\n")[0].split(","),
         "git_commit": commit + ("-dirty" if mode == "dirty" else ""), "git_dirty": mode == "dirty",
         "sha256": hashlib.sha256(b"tampered" if mode == "badsha" else p.read_bytes()).hexdigest(),
         "provenance": {"clean_run": clean}}
    Path(o + ".manifest.json").write_text(json.dumps(m, indent=2, sort_keys=True) + "\n")
if mode == "extra":
    Path("results/not_assigned.csv").write_text("a\n1\n")
'''

#: Q-265: a fake supply builder -- writes `--out` (git-ignored in the fake repository) with its manifest in the
#: vendored writer's form, its bytes `supply_body(out, eol)`; each `--needs` file must exist first; `--mode` plants a
#: defect (lf, the default; crlf; native -- the line ending `os.linesep` holds when it writes, as pandas' `to_csv`;
#: fail; nomanifest; wrongcommit; dirty; badsha, wrongname, wrongrun -- its manifest's sha256, file name or clean run
#: not the file's or this run's; Q-272: wrongscript -- its manifest's script not the builder; otherclean -- its clean
#: run's record naming this run but another checkout, so only a comparison of one run's manifests can see it). Q-271: each `--also` file is written by the same run after `--out`, in the same form
#: (its bytes `supply_body(also, eol)`, its own manifest), its defect `--also-mode` (default: `--mode`'s)
FAKE_BUILD = r'''"""A fake supply builder (Q-265 tests; Q-271: one run writing several files)."""
import hashlib, json, os, subprocess, sys
from pathlib import Path

args = sys.argv[1:]
out = args[args.index("--out") + 1]
mode = args[args.index("--mode") + 1] if "--mode" in args else "lf"
also_mode = args[args.index("--also-mode") + 1] if "--also-mode" in args else mode
needs = [args[i + 1] for i, a in enumerate(args) if a == "--needs"]
also = [args[i + 1] for i, a in enumerate(args) if a == "--also"]
print("fake build", out, mode, flush=True)
for n in needs:
    if not Path(n).is_file():
        print("fake build: a needed file is missing", flush=True)
        sys.exit(4)
if mode == "fail":
    sys.exit(3)
head = subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()


def write(out, mode):
    eol = {"crlf": "\r\n", "native": os.linesep}.get(mode, "\n")      # native: as pandas' to_csv, os.linesep at write
    body = eol.join(["session,k_lo,k_hi", "ny,1.25,3.5", "london,1.5,4.0", Path(out).name]) + eol
    p = Path(out)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_bytes(body.encode())
    if mode == "nomanifest":
        return
    clean = {"name": "another-run" if mode == "wrongrun" else os.environ["S2X_CLEAN_RUN"], "marker": "S2X_CLEAN_RUN"}
    if mode == "otherclean":
        clean["checkout"] = "another-checkout"
    m = {"result_file": "other.csv" if mode == "wrongname" else p.name,
         "script": "scripts/other_build.py" if mode == "wrongscript" else "scripts/fake_build.py",
         "git_commit": "0" * 40 if mode == "wrongcommit" else head, "git_dirty": mode == "dirty",
         "sha256": "0" * 64 if mode == "badsha" else hashlib.sha256(p.read_bytes()).hexdigest(),
         "provenance": {"clean_run": clean}}
    Path(out + ".manifest.json").write_text(json.dumps(m, indent=2, sort_keys=True) + "\n")


write(out, mode)
for a in also:
    write(a, also_mode)
'''

#: Q-265: a fake check (`identity/fake_check.py`): JSON verdict lines and no file; each `--need` file must be there;
#: `--mode` ok, price (a planted level in its log and verdict), fail (exit 1), write (writes a file), ledger / ledgerfail (append a read-ledger line, then hold / exit 1), preflight (only
#: its preflight line, exit 0)
FAKE_CHECK = r'''"""A fake check run (Q-265 tests): prints its verdict lines, writes no file."""
import json, sys
from pathlib import Path

args = sys.argv[1:]
mode = args[args.index("--mode") + 1]
need = [args[i + 1] for i, a in enumerate(args) if a == "--need"]
print("fake check", mode, flush=True)
for n in need:
    if not Path(n).is_file():
        print(json.dumps({"identity": "fake", "holds": False, "why": "REFUSED: a supplied input is absent"}), flush=True)
        sys.exit(1)
    print("supplied input present:", n, flush=True)
if mode == "preflight":
    print(json.dumps({"preflight": "fake check", "holds": True}), flush=True)
    sys.exit(0)
for i in range(70):
    print(f"progress line {i}", flush=True)
if mode == "price":
    print("a planted level 15000.25 beside a count 7 and a date 2023-12-29", flush=True)
    print(json.dumps({"identity": "fake", "holds": True, "verdict": "HOLDS", "lanes": 7, "level": 17500.5,
                      "note": "at 21000 points"}), flush=True)
    sys.exit(0)
if mode == "fail":
    print(json.dumps({"identity": "fake", "holds": False, "verdict": "DIFFERS", "lanes": 7, "at": 15000.25}), flush=True)
    sys.exit(1)
if mode in ("ledger", "ledgerfail"):          # Q-268 m-7: an identity read ledgered in the checkout, as extended.reader does
    Path("results").mkdir(exist_ok=True)
    with open("results/read_ledger.jsonl", "a", encoding="utf-8", newline="\n") as fh:
        fh.write(json.dumps({"ledger": 1, "when": "2026-12-04T10:00:00+00:00", "who": {"run_id": "t-check", "script": "identity/fake_check.py"},
                             "what": "bars NQ", "dates": ["2024-01-02", "2026-07-16"], "declaration": "E-004",
                             "purpose": "identity", "repeat": False}, sort_keys=True) + "\n")
    if mode == "ledgerfail":
        print(json.dumps({"identity": "fake", "holds": False, "verdict": "DIFFERS", "lanes": 7}), flush=True)
        sys.exit(1)
if mode == "write":
    Path("results").mkdir(exist_ok=True)
    Path("results/check_wrote.csv").write_text("a\n1\n")
print(json.dumps({"identity": "fake", "holds": True, "verdict": "HOLDS", "lanes": 12}), flush=True)
'''

#: the fake supplied files (git-ignored in the fake repository, as S1's and Q-121's are in this one)
SUPPLIED = ("results/t_dep.csv", "results/t_s1.csv")
#: Q-271: one fake builder run writing two supplied files (as `scripts/f13_resolution_map.py` writes F-13's resolution
#: map and stop reference), git-ignored like the others
MULTI = ("results/t_map.csv", "results/t_stops.csv")


def supply_body(out: str, eol: str = "\n") -> bytes:
    """The bytes `FAKE_BUILD` writes for `out` with the line ending `eol` (a test's pins are computed from it)."""
    return (eol.join(["session,k_lo,k_hi", "ny,1.25,3.5", "london,1.5,4.0", Path(out).name]) + eol).encode()


def lf_platform(folder: Path) -> Path:
    """A folder whose `sitecustomize.py` sets `os.linesep` to LF at interpreter start: a Python started with it on
    `PYTHONPATH` behaves, for pandas' `to_csv` and `FAKE_BUILD`'s native mode, as on the Mac (an LF-native
    platform) -- the emulation the Q-265 line-convention tests run under on the PC."""
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "sitecustomize.py").write_text('import os\nos.linesep = "\\n"   # the Mac emulated (Q-265 tests)\n',
                                             encoding="utf-8")
    return folder


#: Q-269: the agent's pinned package file, as committed (the fake origin's master carries a copy)
PACKAGES_FILE = ROOT / "config" / "mac_packages.txt"
PACKAGES_REL = "config/mac_packages.txt"
#: pip's own reading of a requirements file, re-made here independently of the agent's parser (Q-269 B-1): pip decodes
#: by a byte-order mark, else by a PEP 263 declaration on one of the first two lines when that line starts with `#`,
#: else as UTF-8 (`pip._internal.req.req_file`); it ends a continued line at a comment and strips `(^|\s+)#.*$`
_PIP_BOMS = ((b"\xef\xbb\xbf", "utf-8"), (b"\xff\xfe", "utf-16-le"), (b"\xfe\xff", "utf-16-be"))
_PIP_PEP263 = re.compile(rb"coding[:=]\s*([-\w.]+)")
_PIP_COMMENT = re.compile(r"(^|\s+)#.*$")


def pip_decode(data: bytes) -> str:
    for bom, enc in _PIP_BOMS:
        if data.startswith(bom):
            return data[len(bom):].decode(enc)
    for line in data.split(b"\n")[:2]:
        if line[:1] == b"#":
            m = _PIP_PEP263.search(line)
            if m:
                return data.decode(m.group(1).decode("ascii"))
    return data.decode("utf-8")


def pip_read(data: bytes) -> tuple[list[str], list[tuple[str, str, list[str]]]]:
    """A requirements file as pip reads it: (its option lines, its requirements as (name, version, sha256 digests)),
    names as written (lower-cased). Independent of `scripts/mac_agent.py`."""
    joined: list[str] = []
    buf: list[str] = []
    for line in pip_decode(data).splitlines():
        if not line.endswith("\\") or _PIP_COMMENT.search(line):
            joined.append("".join(buf + [line]))
            buf = []
        else:
            buf.append(line.strip("\\"))
    if buf:
        joined.append("".join(buf))
    options: list[str] = []
    reqs: list[tuple[str, str, list[str]]] = []
    for line in joined:
        line = _PIP_COMMENT.sub("", line).strip()
        if not line:
            continue
        if line.startswith("-"):
            options.append(line)
            continue
        words = line.split()
        name, _, version = words[0].partition("==")
        reqs.append((name.lower(), version, [w.split(":", 1)[1] for w in words[1:] if w.startswith("--hash=")]))
    return options, reqs


def file_pins(data: bytes | None = None) -> dict[str, str]:
    """The package file's pins {name: version} (default: the committed file), as pip itself would read them."""
    return {n: v for n, v, _ in pip_read(PACKAGES_FILE.read_bytes() if data is None else data)[1]}


def rendered(data: bytes | None = None, names=None) -> bytes:
    """The bytes the agent must give pip for these pins (B-1), re-made here by pip's reading: one line each, sorted."""
    reqs = sorted(r for r in pip_read(PACKAGES_FILE.read_bytes() if data is None else data)[1]
                  if names is None or r[0] in names)
    return "".join(f"{n}=={v} " + " ".join(f"--hash=sha256:{h}" for h in hs) + "\n" for n, v, hs in reqs).encode()


class FakePip:
    """Q-269: pip and importlib.metadata stood in for -- no network, no install. `installed` is the fake interpreter's
    distributions {name: version} (`version` reads it); a call records (argv, timeout, the -r file's bytes, cwd) and
    reads the -r file **as pip would** (`pip_read`, not the agent's parser), then by `mode`: ok (installs every
    requirement it read, at its version -- and, without `--no-deps`, a dependency outside the file, `numpy`, as pip's
    resolver would; an option line read, such as an extra index, is kept in `options`), mismatch (pip's hash refusal,
    nothing installed), timeout, noop (exit 0, nothing installed), late (installs, then exits 1), interrupt (installs,
    then the wake is interrupted inside pip: KeyboardInterrupt, as a stop of the agent would). When `pid` is set it is
    given to the agent's `on_start` first, as pip's own pid (n-1)."""

    def __init__(self, installed: dict[str, str] | None = None, mode: str = "ok"):
        self.installed = dict(installed or {})
        self.mode = mode
        self.calls: list[tuple[list[str], float, bytes, object]] = []
        self.added: list[str] = []
        self.options: list[str] = []
        self.during: Callable[[], None] | None = None      # called inside pip, as a run might start then (m-2)
        self.pid: int | None = None                         # pip's pid as given to the agent's on_start (n-1)

    def version(self, name: str) -> str | None:
        return self.installed.get(name.lower().replace("_", "-"))

    def __call__(self, argv: list[str], timeout: float, cwd=None, on_start=None) -> tuple[int | None, str]:
        data = Path(argv[argv.index("-r") + 1]).read_bytes()
        self.calls.append((list(argv), timeout, data, cwd))
        if on_start is not None and self.pid is not None:
            on_start(self.pid)
        if self.during is not None:
            self.during()
        if self.mode == "timeout":
            return None, f"pip timed out after {timeout:.0f} s (stopped)"
        if self.mode == "mismatch":
            return 1, ("ERROR: THESE PACKAGES DO NOT MATCH THE HASHES FROM THE REQUIREMENTS FILE. If you have updated "
                       "the package versions, please update the hashes. Otherwise, examine the package contents "
                       "carefully; someone may have tampered with them.\n    numba==0.68.1 from https://files.example/"
                       "numba.whl:\n        Expected sha256 " + "a" * 64 + "\n             Got        " + "b" * 64)
        if self.mode == "noop":
            return 0, "Successfully installed (a planted defect: nothing was)"
        options, reqs = pip_read(data)
        self.options += options
        for name, version, _ in reqs:
            self.installed[name] = version
            self.added.append(name)
        if "--no-deps" not in argv:                     # pip's resolver: a dependency the file does not name
            self.installed["numpy"] = "9.9.9"
            self.added.append("numpy")
        if self.mode == "interrupt":
            raise KeyboardInterrupt("a planted stop of the agent inside pip")
        if self.mode == "late":
            return 1, "ERROR: a planted failure after the install"
        return 0, "Successfully installed " + " ".join(self.added)


def satisfied_pip() -> FakePip:
    """A fake interpreter already holding every pin of the committed file (the default of the agent's tests)."""
    return FakePip(installed=file_pins())


ALLOWLIST = "file,rule,column,reason\n"
STATUS_REF = "refs/heads/mac/status"

#: Q-258: GitHub's GH001 in the fake origin -- a pre-receive hook refusing any new blob over `size_limit` bytes (the
#: limit read from the bare repository's own file; no file, no limit). Git runs it under its own sh.
PRE_RECEIVE = r'''#!/bin/sh
limit=$(cat "$GIT_DIR/size_limit" 2>/dev/null || echo 0)
[ "$limit" -gt 0 ] 2>/dev/null || exit 0
z=0000000000000000000000000000000000000000
while read old new ref; do
  [ "$new" = "$z" ] && continue
  if [ "$old" = "$z" ]; then set -- "$new" --not --all; else set -- "$old..$new"; fi
  big=$(git rev-list --objects "$@" | git cat-file --batch-check='%(objecttype) %(objectsize) %(rest)' | awk -v L="$limit" '$1=="blob" && $2>L {print $3 " is " $2 " bytes"; exit}')
  if [ -n "$big" ]; then
    echo "error: File $big; this exceeds GitHub's file size limit (the test's: $limit bytes)" >&2
    echo "error: GH001: Large files detected." >&2
    exit 1
  fi
done
exit 0
'''


def git(cwd: Path, *args: str) -> str:
    return subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True, check=True).stdout.strip()


def load_run_clean():
    spec = importlib.util.spec_from_file_location("s2x_run_clean_q229", SCRIPTS / "run_clean.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


@dataclass
class World:
    tmp: Path
    origin: Path
    lead: Path          # the lead's tree: edits master, pushes
    mac: Path           # the agent's clone
    pc: Path            # the collect's clone
    runs: Path
    state: Path
    commit: str         # the commit the runs are made from

    def assign(self, runs: list[dict], acks: tuple[str, ...] = (), recheck: tuple[str, ...] | None = None) -> None:
        doc = {"version": 1, "about": "test", "runs": runs, "failures_acknowledged": list(acks)}
        if recheck is not None:                     # Q-243: the lead's explicit recheck of a guard refusal
            doc["guard_recheck"] = list(recheck)
        (self.lead / "config").mkdir(exist_ok=True)
        (self.lead / "config" / "mac_assignments.json").write_text(json.dumps(doc, indent=2) + "\n", encoding="utf-8")
        git(self.lead, "add", "-A")
        git(self.lead, "commit", "-q", "-m", "assignments")
        git(self.lead, "push", "-q", "origin", "master")

    def entry(self, name: str = "t-run", mode: str = "ok", outputs: tuple[str, ...] = ("results/t_units.csv",
                                                                                         "results/t_trades.csv"),
              **kw) -> dict:
        cmd = f"python scripts/fake_run.py --mode {mode}" + "".join(f" --out {o}" for o in outputs)
        e = {"name": name, "commit": self.commit, "command": cmd, "hours": 1.0, "mem_gb": 1.0, "task": "Q-229",
             "outputs": list(outputs)}
        e.update(kw)
        return e

    def remote_refs(self) -> dict[str, str]:
        out = git(self.origin, "for-each-ref", "--format=%(refname) %(objectname)")
        return dict(line.split(" ", 1) for line in out.splitlines() if line) if out else {}

    def mac_refs_on_origin(self) -> list[str]:
        """The result branches `mac/<run>` on origin (the heartbeat's `mac/status` is not one, the Mac self-report)."""
        return [r for r in self.remote_refs() if r.startswith("refs/heads/mac/") and r != STATUS_REF]

    def status(self) -> dict | None:
        """The status the agent last pushed to origin's `mac/status` (its one file), or None."""
        out = subprocess.run(["git", "show", f"{STATUS_REF}:status.json"], cwd=self.origin, capture_output=True)
        return json.loads(out.stdout) if out.returncode == 0 else None

    def status_files(self) -> list[str]:
        return git(self.origin, "ls-tree", "-r", "--name-only", STATUS_REF).splitlines()

    def limit_push(self, size: int) -> None:
        """Q-258: origin refuses any pushed blob over `size` bytes, as GitHub refuses one over 100 MB (GH001)."""
        from hook_file import install_hook        # beside this file (tests/)

        hook = self.origin / "hooks" / "pre-receive"
        hook.parent.mkdir(exist_ok=True)
        install_hook(hook, data=PRE_RECEIVE.encode())       # Q-266: executable, as git needs off Windows
        (self.origin / "size_limit").write_text(f"{size}\n", encoding="utf-8")

    def branch_files(self, ref: str, repo: Path | None = None) -> dict[str, bytes]:
        """Every file of `ref` (in `repo`, default origin), by path."""
        repo = repo or self.origin
        names = git(repo, "ls-tree", "-r", "--name-only", ref).splitlines()
        return {p: subprocess.run(["git", "show", f"{ref}:{p}"], cwd=repo, capture_output=True, check=True).stdout
                for p in names}

    def commit_files(self, repo: Path, ref: str, files: dict[str, bytes], parent: str | None = None) -> str:
        """`files` committed (plumbing, no hook) as `ref`'s new commit in `repo`, the ref moved; the commit's sha."""
        idx = self.tmp / f"craft.{repo.name}.index"
        if idx.exists():
            idx.unlink()
        env = {**os.environ, "GIT_INDEX_FILE": str(idx), "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@x.invalid",
               "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@x.invalid"}
        for p, data in files.items():
            blob = subprocess.run(["git", "hash-object", "-w", "--stdin"], cwd=repo, input=data, capture_output=True,
                                  check=True).stdout.decode().strip()
            subprocess.run(["git", "update-index", "--add", "--cacheinfo", f"100644,{blob},{p}"], cwd=repo, env=env,
                           check=True, capture_output=True)
        tree = subprocess.run(["git", "write-tree"], cwd=repo, env=env, capture_output=True,
                              check=True).stdout.decode().strip()
        c = subprocess.run(["git", "commit-tree", tree, "-m", "crafted", *(["-p", parent] if parent else [])],
                           cwd=repo, env=env, capture_output=True, check=True).stdout.decode().strip()
        git(repo, "update-ref", ref, c)
        return c

    def to_plain(self, ref: str, repo: Path | None = None) -> dict[str, bytes]:
        """`ref`'s compressed form (Q-258) rewritten in the plain form an agent before Q-258 made: each `.csv.gz`
        decompressed in place of itself, the record without its `compressed` and `gzip` entries. The files."""
        repo = repo or self.origin
        files = self.branch_files(ref, repo)
        out: dict[str, bytes] = {}
        for p, data in files.items():
            if p.endswith(".csv.gz"):
                out[p[:-3]] = gzip.decompress(data)
            elif p == "run.json":
                rec = json.loads(data)
                rec.pop("compressed", None)
                rec.pop("gzip", None)
                out[p] = (json.dumps(rec, indent=2, sort_keys=True) + "\n").encode()
            else:
                out[p] = data
        self.commit_files(repo, ref, out)
        return out


def make_world(tmp: Path) -> World:
    tmp.mkdir(parents=True, exist_ok=True)
    origin = tmp / "origin.git"
    subprocess.run(["git", "init", "-q", "--bare", "-b", "master", str(origin)], check=True, capture_output=True)
    lead = tmp / "lead"
    lead.mkdir()
    git(lead, "init", "-q", "-b", "master")
    for k, v in (("user.email", "t@example.invalid"), ("user.name", "t"), ("core.autocrlf", "false")):
        git(lead, "config", k, v)
    (lead / "scripts").mkdir()
    (lead / "scripts" / "fake_run.py").write_text(FAKE_RUN, encoding="utf-8")
    (lead / "scripts" / "fake_build.py").write_text(FAKE_BUILD, encoding="utf-8")       # Q-265
    (lead / "identity").mkdir()
    (lead / "identity" / "fake_check.py").write_text(FAKE_CHECK, encoding="utf-8")
    (lead / "tests").mkdir()
    (lead / "tests" / "price_level_allowlist.csv").write_text(ALLOWLIST, encoding="utf-8")
    (lead / "config").mkdir()                                                           # Q-269
    (lead / PACKAGES_REL).write_text(PACKAGES_FILE.read_text(encoding="utf-8"), encoding="utf-8")  # as every file here
    (lead / ".gitignore").write_text("__pycache__/\n" + "".join(f"{f}\n{f}.manifest.json\n" for f in SUPPLIED + MULTI),
                                     encoding="utf-8")
    git(lead, "add", "-A")
    git(lead, "commit", "-q", "-m", "code")
    commit = git(lead, "rev-parse", "HEAD")
    git(lead, "remote", "add", "origin", str(origin))
    git(lead, "push", "-q", "origin", "master")
    clones = []
    for name in ("mac", "pc"):
        subprocess.run(["git", "clone", "-q", str(origin), str(tmp / name)], check=True, capture_output=True)
        git(tmp / name, "config", "core.autocrlf", "false")
        clones.append(tmp / name)
    return World(tmp=tmp, origin=origin, lead=lead, mac=clones[0], pc=clones[1], runs=tmp / "runs",
                 state=tmp / "state", commit=commit)


PARTS = ("origin.git", "lead", "mac", "pc")
_BUILT: dict[str, "World"] = {}


def copy_world(src: "World", tmp: Path) -> "World":
    """A full copy of `src`'s four repositories under `tmp`, each clone's remote repointed at the copy's own origin
    (checked: no copy names the source's folder afterwards, so no test can push into a shared template)."""
    for part in PARTS:
        shutil.copytree(src.tmp / part, tmp / part, symlinks=True)
    new = (tmp / "origin.git").as_posix()
    for part in ("lead", "mac", "pc"):
        cfg = tmp / part / ".git" / "config"
        t = cfg.read_text(encoding="utf-8")
        for form in (str(src.origin).replace("\\", "\\\\"), str(src.origin), src.origin.as_posix()):
            t = t.replace(form, new)
        cfg.write_text(t, encoding="utf-8")
        here = cfg.read_text(encoding="utf-8")
        forms = (src.tmp.as_posix(), str(src.tmp), str(src.tmp).replace("\\", "\\\\"))
        assert not any(f in here for f in forms), f"{cfg} still names the template"
    return dataclasses.replace(src, tmp=tmp, origin=tmp / "origin.git", lead=tmp / "lead", mac=tmp / "mac",
                               pc=tmp / "pc", runs=tmp / "runs", state=tmp / "state")


def templated(key: str, build: Callable[[Path], "World"], tmp: Path) -> "World":
    """`build`'s world, made once a process for `key`, copied into `tmp` for each test (Q-226's method)."""
    src = _BUILT.get(key)
    if src is None:
        base = Path(tempfile.mkdtemp(prefix=f"s2x_mac_world_{key}_"))
        atexit.register(shutil.rmtree, base, True)
        src = _BUILT[key] = build(base / "w")
    return copy_world(src, tmp)


def in_process_run_clean(RC):
    """The real `scripts/run_clean.py`'s `main`, in this process (its module's tree and folders monkeypatched by the
    caller), its output captured: the agent's `run_clean` hook."""
    calls: list[list[str]] = []

    def call(args: list[str]) -> tuple[int, list[str]]:
        calls.append(list(args))
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            try:
                rc = RC.main(list(args))
            except SystemExit as exc:
                print(exc.code)
                rc = exc.code if isinstance(exc.code, int) else 1
        return int(rc), buf.getvalue().splitlines()

    call.calls = calls          # type: ignore[attr-defined]
    return call
