"""Q-240's measurement of the `records` marker: mutate every records file of a worktree, stage the mutation as a
records commit's hook would see it, run the fast tier against it, read each test's outcome, restore.

    python scripts/records_measure.py apply   --tree <worktree> --kind decoy|row|rewrite --manifest <file.json>
    python scripts/records_measure.py restore --tree <worktree> --manifest <file.json>
    python scripts/records_measure.py outcomes <junit.xml> <out.tsv> [--manifest <run>.manifest.json]
    python scripts/records_measure.py changed <out.tsv> [<out.tsv> ...] [--clean <out.tsv>]
    python scripts/records_measure.py stamp   --tree <worktree> --manifest <clean.manifest.json>

**One measurement, one commit, one folder** (Q-270, the red team's B-1 and m2-1). Every manifest names the commit its
run was made at and when the run started (`apply` writes HEAD's; `stamp`, run just before the unmutated clean run,
writes the clean run's) and the tree's state before it. Keep the four runs of one measurement in one fresh folder --
`<run>.manifest.json`, `<run>.xml`, `<run>.tsv` for decoy, row, rewrite and clean: `stamp` and `apply` refuse a folder
that already holds that run's manifest, report or outcome file (`single_use`), and `outcomes --manifest` binds the
outcome file to its manifest (its sha256 and the junit report's start, refused when the report started before the
run: an old report). **A manifest is never edited after its run** -- bound once by `outcomes --manifest`; the one
recorded exception is Q-270's 77de52b measurement, whose commit field was added from the reflog (`commit_source`).
`python scripts/records_scan.py --exempt ... --measurement <folder>` refuses unbound outcome files, runs at different
commits and any module whose digested files changed since that commit (but for the marker line).

**The procedure** (Q-240, recorded in `docs/reviews/Q240_RECORDS_MARKER_MEASUREMENT_2026-12-03.md`). On a clean
worktree at a commit, `apply --kind decoy` gives every records file (`scripts/records_scan.py`'s list: DECISIONS.md,
STATUS.md, TASK_QUEUE.md, PROGRESS.md, config/mac_assignments.json and every tracked docs/**/*.md) a decoy that breaks
its form -- a line of invalid UTF-8 after its first line and a table row of the wrong form at its end (invalid JSON for
the assignment file) -- and adds one decoy note to each docs/ folder; `apply --kind row` gives each a valid new row
(a decision row, a queue row, a progress line, a paragraph; one more run in the assignment file) and one valid new note
a folder; `apply --kind rewrite` (the red team's B-1 (2)) rewrites each file's existing content and adds nothing --
every digit rotated (d -> d + 1 mod 10) and one existing row deleted (the assignment file: every string's digits
rotated, every integer plus one) -- which a tolerant reader (`errors="replace"`, a search for a number already on the
page) sees where an insert or an append does not. Each kind stages everything (`git add`), as the hook sees a records
commit. The fast tier is then run once,
through the fast-tier lock, with `--junitxml`; `outcomes` reads each test's outcome; `restore` puts the tree back and
refuses unless `git status` is empty. `changed` prints the test modules with a test that failed, errored, or whose
outcome differs between the runs (or from the `--clean` run): the modules the marker must cover.

Never commits; writes only in the worktree it is given (its records files, the new notes, its index), and restores it.
Light: the standard library and git.
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
import time
import xml.etree.ElementTree as ET
from collections import defaultdict
from pathlib import Path

TOP = ("DECISIONS.md", "STATUS.md", "TASK_QUEUE.md", "PROGRESS.md")
MAC = "config/mac_assignments.json"
PROBE = "Q240_PROBE_2026-12-03.md"
KINDS = ("decoy", "row", "rewrite")
BAD = ("failed", "error")


def git(tree: Path, *args: str, check: bool = True) -> str:
    p = subprocess.run(["git", "-C", str(tree), *args], capture_output=True, text=True, encoding="utf-8")
    if check and p.returncode:
        raise SystemExit(f"git {' '.join(args)}: {p.stderr}")
    return p.stdout


def is_record(rel: str) -> bool:
    """The pre-commit hook's allow-list (`is_record_path`), in Python."""
    return rel in TOP or rel == MAC or (rel.startswith("docs/") and rel.endswith(".md"))


def records(tree: Path) -> list[str]:
    return sorted(f for f in git(tree, "ls-files", "-z").split("\0") if f and is_record(f))


ROTATE = bytes.maketrans(b"0123456789", b"1234567890")


def rewrite_md(data: bytes, nl: bytes) -> bytes:
    """The third kind (the red team's B-1 (2)): the existing content rewritten, nothing inserted -- every digit rotated
    (d -> d + 1 mod 10: every number, date, id and hash on the page changes) and one existing row deleted (the last
    table row that is not a header rule; a file without a table loses its last non-empty line)."""
    lines = data.translate(ROTATE).split(nl)
    rows = [i for i, ln in enumerate(lines) if ln.lstrip().startswith(b"|") and not set(ln.strip()) <= set(b"|-: ")]
    body = [i for i, ln in enumerate(lines) if ln.strip()]
    drop = rows[-1] if rows else (body[-1] if body else None)
    if drop is not None:
        del lines[drop]
    return nl.join(lines)


def mutate_md(data: bytes, kind: str, name: str) -> bytes:
    """A Markdown record mutated: `decoy` breaks its form (invalid UTF-8 after its first line, a malformed row at its
    end); `row` adds a valid row or paragraph of the file's kind; `rewrite` alters its existing content
    (`rewrite_md`). Line endings follow the file's."""
    nl = b"\r\n" if b"\r\n" in data[:4096] else b"\n"
    if kind == "rewrite":
        return rewrite_md(data, nl)
    if kind == "decoy":
        lines = data.split(nl)
        lines.insert(1, b"\xff\xfe\xfa decoy line (Q-240) \xc3\x28")
        out = nl.join(lines)
        if not out.endswith(nl):
            out += nl
        return out + b"| E-0 | not a date | a decoy row of the wrong form" + nl
    if kind != "row":
        raise ValueError(kind)
    if not data.endswith(nl):
        data += nl
    base = name.rsplit("/", 1)[-1]
    if base == "DECISIONS.md":
        row = b"| E-344 | 2026-12-03 | **A probe row for Q-240's measurement.** It decides nothing. | Q-240's brief. |"
    elif base == "TASK_QUEUE.md":
        row = b"| Q-299 | A probe row for Q-240's measurement | wt-verify | queued | - | light | 0 | E-343 |"
    elif base == "PROGRESS.md":
        row = b"- 2026-12-03: a probe line for Q-240's measurement."
    else:
        row = nl + b"A probe paragraph for Q-240's measurement; it says nothing new."
    return data + row + nl


def _rewrite_json(v):
    """Every existing value changed, the form kept: a string's digits rotated, an integer plus one."""
    if isinstance(v, dict):
        return {k: _rewrite_json(x) for k, x in v.items()}
    if isinstance(v, list):
        return [_rewrite_json(x) for x in v]
    if isinstance(v, str):
        return v.translate(str.maketrans("0123456789", "1234567890"))
    if isinstance(v, int) and not isinstance(v, bool):
        return v + 1
    return v


def mutate_mac(data: bytes, kind: str) -> bytes:
    if kind == "decoy":
        return data + b"}{ decoy (Q-240)\n"
    if kind == "rewrite":
        return (json.dumps(_rewrite_json(json.loads(data.decode("utf-8"))), indent=2) + "\n").encode("utf-8")
    doc = json.loads(data.decode("utf-8"))
    run = dict(doc["runs"][-1]) if doc.get("runs") else {}
    run.update(name="q240-probe", task="Q-240", outputs=["results/q240_probe.csv"], command="python scripts/status.py")
    doc.setdefault("runs", []).append(run)
    return (json.dumps(doc, indent=2) + "\n").encode("utf-8")


def _status(tree: Path) -> str:
    return git(tree, "status", "--porcelain", "--untracked-files=all")


def apply(tree: Path, kind: str, manifest: Path, allow_dirty: bool = False) -> dict:
    """Mutate and stage every tracked record. The tree must be clean -- or, with `allow_dirty` (a build's own
    uncommitted modules measured in place), hold no staged change and no change to a tracked record; `restore` then
    checks the tree is back to that state exactly."""
    single_use(manifest)
    before = _status(tree)
    if before.strip() and not allow_dirty:
        raise SystemExit("the tree is not clean; refusing to mutate it")
    recs = records(tree)
    for ln in before.splitlines():
        path = ln[3:]
        if ln[0] not in " ?" or path in recs:
            raise SystemExit(f"a staged change or a changed record in the tree ({ln!r}); refusing to mutate it")
    changed, created = [], []
    for rel in recs:
        p = tree / rel
        data = p.read_bytes()
        p.write_bytes(mutate_mac(data, kind) if rel == MAC else mutate_md(data, kind, rel))
        changed.append(rel)
    for d in [] if kind == "rewrite" else sorted({r.rsplit("/", 1)[0] for r in recs if r.startswith("docs/")}):
        rel = f"{d}/{PROBE}"
        body = (b"# \xff\xfe decoy\n| E-0 | not a date | a decoy row of the wrong form\n" if kind == "decoy" else
                b"# A probe note (Q-240)\n\nA probe note for Q-240's measurement; it says nothing new.\n")
        (tree / rel).write_bytes(body)
        created.append(rel)
    if changed or created:
        git(tree, "add", "--", *changed, *created)
    m = {"kind": kind, "commit": head(tree), "started": time.time(), "changed": changed, "created": created,
         "status_before": before}
    manifest.write_text(json.dumps(m, indent=1), encoding="utf-8")
    return m


def single_use(manifest: Path) -> None:
    """A measurement folder serves one measurement (Q-270, the red team's m2-1): refuse to start a run whose manifest,
    junit report or outcome file is already there (`<run>.manifest.json`, `<run>.xml`, `<run>.tsv`), so a killed
    re-measure can never leave an old report beside a fresh manifest."""
    stem = manifest.name[:-len(".manifest.json")] if manifest.name.endswith(".manifest.json") else manifest.stem
    there = [p.name for p in (manifest, manifest.with_name(f"{stem}.xml"), manifest.with_name(f"{stem}.tsv"))
             if p.exists()]
    if there:
        raise SystemExit(f"the measurement folder already holds {there}: one folder serves one measurement")


def bind(manifest: Path, junit: Path, tsv: Path) -> dict:
    """Tie a run's outcome file to its manifest (m2-1): the manifest gains the outcome file's sha256 and the junit
    report's own start (its `testsuite` timestamp, in epoch seconds); refused when the report started before the
    manifest's run did (an old report beside a fresh manifest) or when the manifest is already bound. Written once,
    by `outcomes --manifest`, right after the run; a manifest is never edited after that."""
    import hashlib
    from datetime import datetime
    m = json.loads(manifest.read_text(encoding="utf-8"))
    if "outcomes_sha256" in m:
        raise SystemExit(f"{manifest.name} is already bound to an outcome file")
    if "started" not in m:
        raise SystemExit(f"{manifest.name} records no start: it was not made by this tool's apply or stamp")
    stamps = [ts.get("timestamp") for ts in ET.parse(junit).getroot().iter("testsuite")]
    if not stamps or not all(stamps):
        raise SystemExit(f"{junit.name} carries no testsuite timestamp")
    junit_start = min(datetime.fromisoformat(s).timestamp() for s in stamps)
    if junit_start < m["started"]:
        raise SystemExit(f"{junit.name} started before its manifest's run: an old report, refused")
    m["junit_start"] = junit_start
    m["outcomes_sha256"] = hashlib.sha256(tsv.read_bytes()).hexdigest()
    manifest.write_text(json.dumps(m, indent=1), encoding="utf-8")
    return m


def head(tree: Path) -> str:
    """The commit the tree's HEAD names (Q-270: every run of a measurement records it)."""
    return git(tree, "rev-parse", "HEAD").strip()


def stamp(tree: Path, manifest: Path, allow_dirty: bool = False) -> dict:
    """The clean run's manifest (Q-270): the commit and the state of the tree the unmutated run is made on, written
    just before that run, so the exemption writer can tie the clean outcomes to the same commit as the three kinds.
    The same tree rule as `apply`: clean, or with `allow_dirty` no staged change and no changed record."""
    single_use(manifest)
    before = _status(tree)
    if before.strip() and not allow_dirty:
        raise SystemExit("the tree is not clean; refusing to stamp it")
    recs = records(tree)
    for ln in before.splitlines():
        if ln[0] not in " ?" or ln[3:] in recs:
            raise SystemExit(f"a staged change or a changed record in the tree ({ln!r}); refusing to stamp it")
    m = {"kind": "clean", "commit": head(tree), "started": time.time(), "changed": [], "created": [],
         "status_before": before}
    manifest.write_text(json.dumps(m, indent=1), encoding="utf-8")
    return m


def junit_id(nodeid: str) -> str:
    """A pytest node id (`tests/test_x.py::Cls::test_a[p]`) as `outcomes` names it (`tests.test_x.Cls::test_a[p]`);
    a `::` inside a parametrisation's brackets is kept."""
    path, _, rest = nodeid.partition("::")
    parts, depth, cur, i = [], 0, "", 0
    while i < len(rest):
        c = rest[i]
        depth += (c == "[") - (c == "]")
        if depth == 0 and rest.startswith("::", i):
            parts.append(cur)
            cur, i = "", i + 2
            continue
        cur, i = cur + c, i + 1
    parts.append(cur)
    mod = (path[:-3] if path.endswith(".py") else path).replace("/", ".").replace("\\", ".")
    return ".".join([mod] + parts[:-1]) + "::" + parts[-1]


def restore(tree: Path, manifest: Path) -> None:
    m = json.loads(manifest.read_text(encoding="utf-8"))
    if m["created"]:
        git(tree, "rm", "-q", "--cached", "-f", "--", *m["created"], check=False)
        for rel in m["created"]:
            (tree / rel).unlink(missing_ok=True)
    if m["changed"]:
        git(tree, "reset", "-q", "--", *m["changed"])
        git(tree, "checkout", "--", *m["changed"])
    left = _status(tree)
    if left != m.get("status_before", ""):
        raise SystemExit(f"the tree is not as it was before the mutation:\n{left}")


def outcomes(junit: Path) -> dict[str, str]:
    """{`<classname>::<name>`: passed | failed | error | skipped | xfailed} from a pytest junit file."""
    out = {}
    for tc in ET.parse(junit).getroot().iter("testcase"):
        kind = "passed"
        for child in tc:
            if child.tag in ("failure", "error", "skipped"):
                kind = {"failure": "failed", "error": "error", "skipped": "skipped"}[child.tag]
                if kind == "skipped" and (child.get("type") or "").endswith("xfail"):
                    kind = "xfailed"
                break
        out[f"{tc.get('classname', '')}::{tc.get('name', '')}"] = kind
    return out


def module_of(test_id: str) -> str:
    """`tests.test_x::name` (junit's classname, a class or not) -> `tests/test_x.py`."""
    cls, _, name = test_id.partition("::")
    if not cls:                                         # a collection error: junit names the module as the test
        cls = name
    parts = cls.split(".")
    for i in range(len(parts), 0, -1):
        if parts[i - 1].startswith("test_"):
            return "/".join(parts[:i]) + ".py"
    return cls.replace(".", "/") + ".py"


def changed(runs: list[dict[str, str]], clean: dict[str, str] | None = None) -> dict[str, list[str]]:
    """{test module: the tests in it that failed or errored in a run, or whose outcome differs between the runs or
    from the clean run}."""
    out: dict[str, list[str]] = defaultdict(list)
    ids = set().union(*runs) | set(clean or {})
    for t in sorted(ids):
        seen = [r.get(t, "absent") for r in runs] + ([clean.get(t, "absent")] if clean is not None else [])
        if any(s in BAD for s in seen[:len(runs)]) or len(set(seen)) > 1:
            out[module_of(t)].append(t)
    return dict(out)


def read_tsv(p: Path) -> dict[str, str]:
    rows = [ln.split("\t") for ln in p.read_text(encoding="utf-8").splitlines() if ln.strip()]
    return {a: b for a, b in rows}


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    a = sub.add_parser("apply")
    a.add_argument("--tree", type=Path, required=True)
    a.add_argument("--kind", choices=KINDS, required=True)
    a.add_argument("--manifest", type=Path, required=True)
    a.add_argument("--allow-dirty", action="store_true", help="measure a build's uncommitted modules in place")
    st = sub.add_parser("stamp", help="Q-270: the clean run's manifest (its commit and tree state), before that run")
    st.add_argument("--tree", type=Path, required=True)
    st.add_argument("--manifest", type=Path, required=True)
    st.add_argument("--allow-dirty", action="store_true")
    r = sub.add_parser("restore")
    r.add_argument("--tree", type=Path, required=True)
    r.add_argument("--manifest", type=Path, required=True)
    o = sub.add_parser("outcomes")
    o.add_argument("junit", type=Path)
    o.add_argument("out", type=Path)
    o.add_argument("--manifest", type=Path, default=None,
                   help="m2-1: bind the outcome file to its run's manifest (its sha256 and the report's start)")
    c = sub.add_parser("changed")
    c.add_argument("tsv", type=Path, nargs="+")
    c.add_argument("--clean", type=Path, default=None)
    x = ap.parse_args(argv)
    if x.cmd == "apply":
        m = apply(x.tree, x.kind, x.manifest, x.allow_dirty)
        print(f"{x.kind}: {len(m['changed'])} records mutated, {len(m['created'])} notes added, staged")
    elif x.cmd == "stamp":
        m = stamp(x.tree, x.manifest, x.allow_dirty)
        print(f"clean run stamped at {m['commit']}")
    elif x.cmd == "restore":
        restore(x.tree, x.manifest)
        print("restored; the tree is as it was")
    elif x.cmd == "outcomes":
        res = outcomes(x.junit)
        if x.manifest is not None and x.out.exists():
            raise SystemExit(f"{x.out} exists: one folder serves one measurement")
        x.out.write_text("".join(f"{k}\t{v}\n" for k, v in sorted(res.items())), encoding="utf-8")
        if x.manifest is not None:
            bind(x.manifest, x.junit, x.out)
            print(f"{x.out.name} bound to {x.manifest.name}")
    else:
        res = changed([read_tsv(p) for p in x.tsv], read_tsv(x.clean) if x.clean else None)
        for mod, tests in sorted(res.items()):
            print(f"{mod}\t{len(tests)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
