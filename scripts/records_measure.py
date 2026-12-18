"""Q-240's measurement of the `records` marker: mutate every records file of a worktree, stage the mutation as a
records commit's hook would see it, run the fast tier against it, read each test's outcome, restore.

    python scripts/records_measure.py apply   --tree <worktree> --kind decoy|row|rewrite|gated-row|gated-rewrite --manifest <file.json>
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

**The gated measurement** (Q-293). Behind the records form gate (`scripts/records_gate.py`) a records commit can no
longer carry a decoy or a rewrite of DECISIONS.md: the gate sends either to the full fast tier. The marker then needs to
cover only the modules whose outcome changes under what a gated commit can still carry -- `apply --kind gated-row` (a
valid row in every record: DECISIONS.md a row of the next id, TASK_QUEUE.md a row inside its queue table, PROGRESS.md a
dated line, each other record a paragraph; one more run in the assignment file) and `apply --kind gated-rewrite` (the
rewrite on every record but DECISIONS.md; the assignment file's digits rotated only where its parser still accepts it)
-- gated-row with one new note a docs/ folder (`Q293_PROBE_...`), each run through the gate before it is kept (`apply` restores
the tree and refuses when the gate would refuse it). Three runs in one folder: gated-row, gated-rewrite, clean.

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
BOARD = "ROADMAP.md"  # E-384 (5)'s progress board (E-456)
PROBE = "Q240_PROBE_2026-12-03.md"
#: Q-293: the two kinds a records commit that passed the form gate (scripts/records_gate.py) can still carry -- a valid
#: row everywhere (`gated-row`: DECISIONS.md a new, increasing id; the queue's row inside its table), and the rewrite
#: on every record but DECISIONS.md (`gated-rewrite`: the gate holds DECISIONS.md to HEAD's text plus rows; the
#: assignment file rewritten so that its parser still accepts it). `apply` refuses a gated kind the gate would refuse.
GATED_KINDS = ("gated-row", "gated-rewrite")
KINDS = ("decoy", "row", "rewrite") + GATED_KINDS
GATED_PROBE = "Q293_PROBE_2026-12-09.md"
BAD = ("failed", "error")


def git(tree: Path, *args: str, check: bool = True) -> str:
    p = subprocess.run(["git", "-C", str(tree), *args], capture_output=True, text=True, encoding="utf-8")
    if check and p.returncode:
        raise SystemExit(f"git {' '.join(args)}: {p.stderr}")
    return p.stdout


def is_record(rel: str) -> bool:
    """The pre-commit hook's allow-list (`is_record_path`), in Python."""
    return rel in TOP or rel in (MAC, BOARD) or (rel.startswith("docs/") and rel.endswith(".md"))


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


def _gated_decisions_row(data: bytes, nl: bytes) -> bytes:
    """Q-293's `gated-row` for DECISIONS.md: HEAD's bytes and one appended row whose id is the highest plus one, dated
    as the last row is (the form gate's rule 2)."""
    import re
    text = data.decode("utf-8")
    rows = re.findall(r"^\| E-(\d+) \| (\d{4}-\d{2}-\d{2}) \|", text, re.MULTILINE)
    top = max((int(i) for i, _ in rows), default=0)
    when = rows[-1][1] if rows else "2026-12-09"
    if not data.endswith(nl):
        data += nl
    return data + (f"| E-{top + 1:03d} | {when} | **A probe row for Q-293's measurement.** It decides nothing. | "
                   f"Q-293's brief. |").encode("utf-8") + nl


QUEUE_HEADER = b"| id | task | owner | state | depends on | weight | retries | row |"


def _gated_queue_row(data: bytes, nl: bytes) -> bytes:
    """Q-293's `gated-row` for TASK_QUEUE.md: one row inside the last queue table (after its last line), its id the
    highest Q-number plus one -- a row the form gate's table rule accepts (an appended line after the file's closing
    checklist would be a table without a header)."""
    import re
    lines = data.split(nl)
    ids = [int(x) for x in re.findall(rb"^\| Q-(\d+)[a-z]? \|", data, re.MULTILINE)]
    heads = [i for i, ln in enumerate(lines) if ln.strip() == QUEUE_HEADER]
    if not heads:
        raise SystemExit("TASK_QUEUE.md holds no queue table for the gated row")
    end = heads[-1]
    while end < len(lines) and lines[end].startswith(b"|"):
        end += 1
    row = (f"| Q-{max(ids, default=0) + 1} | A probe row for Q-293's measurement | wt-verify | queued | - | light | 0 "
           f"| E-382 |").encode("utf-8")
    lines.insert(end, row)
    return nl.join(lines)


def mutate_gated_md(data: bytes, kind: str, name: str) -> bytes:
    """Q-293: a Markdown record under a gated kind. `gated-row`: DECISIONS.md and TASK_QUEUE.md by their own rules
    above; PROGRESS.md, STATUS.md and every docs/ note as the `row` kind does (a dated bullet, a paragraph).
    `gated-rewrite`: `rewrite_md` (never given DECISIONS.md: `apply` leaves it out)."""
    nl = b"\r\n" if b"\r\n" in data[:4096] else b"\n"
    if kind == "gated-rewrite":
        if name == "DECISIONS.md":
            raise ValueError("the form gate holds DECISIONS.md to HEAD's text plus rows: no rewrite")
        return rewrite_md(data, nl)
    if kind != "gated-row":
        raise ValueError(kind)
    if name == "DECISIONS.md":
        return _gated_decisions_row(data, nl)
    if name == "TASK_QUEUE.md":
        return _gated_queue_row(data, nl)
    if not data.endswith(nl):
        data += nl
    if name == "PROGRESS.md":
        return data + b"- 2026-12-09: a probe line for Q-293's measurement." + nl
    return data + nl + b"A probe paragraph for Q-293's measurement; it says nothing new." + nl


def _gated_rewrite_json(doc: dict) -> dict:
    """Q-293's `gated-rewrite` of the assignment file: every existing value changed where its schema lets it change --
    the digits of every run's name, commit, task, note and outputs and of the command's arguments rotated (d -> d + 1
    mod 10; the names in `failures_acknowledged` and `guard_recheck` with them), hours and mem_gb moved by one inside
    their bounds, the `about` text's digits rotated -- and the form kept: version, the command's script and the
    supply lists as they are (the parser accepts only known scripts and supplied files)."""
    rot = str.maketrans("0123456789", "1234567890")

    def num(v, hi):
        return v + 1 if v + 1 <= hi else max(v - 1, 0.5)

    out = dict(doc)
    if isinstance(out.get("about"), str):
        out["about"] = out["about"].translate(rot)
    runs = []
    for r in doc.get("runs", []):
        r = dict(r)
        for k in ("name", "commit", "task", "note"):
            if isinstance(r.get(k), str):
                r[k] = r[k].translate(rot)
        if isinstance(r.get("command"), str):
            parts = r["command"].split(" ", 2)
            r["command"] = " ".join(parts[:2] + [p.translate(rot) for p in parts[2:]])
        if isinstance(r.get("outputs"), list):
            r["outputs"] = [o.translate(rot) if isinstance(o, str) else o for o in r["outputs"]]
        if isinstance(r.get("hours"), (int, float)):
            r["hours"] = num(r["hours"], 24)
        if isinstance(r.get("mem_gb"), (int, float)):
            r["mem_gb"] = num(r["mem_gb"], 64)
        runs.append(r)
    out["runs"] = runs
    for k in ("failures_acknowledged", "guard_recheck"):
        if isinstance(out.get(k), list):
            out[k] = [a.translate(rot) if isinstance(a, str) else a for a in out[k]]
    return out


def mutate_gated_mac(data: bytes, kind: str) -> bytes:
    if kind == "gated-row":
        return mutate_mac(data, "row")
    if kind != "gated-rewrite":
        raise ValueError(kind)
    return (json.dumps(_gated_rewrite_json(json.loads(data.decode("utf-8"))), indent=2) + "\n").encode("utf-8")


def gate_problems(tree: Path) -> list[str]:
    """The form gate (scripts/records_gate.py, the tree's own) on the tree's staged index: [] when it passes."""
    import importlib.util
    spec = importlib.util.spec_from_file_location("records_gate_measure", Path(tree) / "scripts" / "records_gate.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.check_index(Path(tree))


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
    gated = kind in GATED_KINDS
    new: dict[str, bytes] = {}                          # every mutation made before any is written (Q-293)
    for rel in recs:
        if kind == "gated-rewrite" and rel == "DECISIONS.md":
            continue                                    # the gate holds it to HEAD's text plus rows (Q-293)
        data = (tree / rel).read_bytes()
        if gated:
            new[rel] = mutate_gated_mac(data, kind) if rel == MAC else mutate_gated_md(data, kind, rel)
        else:
            new[rel] = mutate_mac(data, kind) if rel == MAC else mutate_md(data, kind, rel)
    for rel, data in new.items():
        (tree / rel).write_bytes(data)
        changed.append(rel)
    adds = kind not in ("rewrite", "gated-rewrite")
    for d in sorted({r.rsplit("/", 1)[0] for r in recs if r.startswith("docs/")}) if adds else []:
        rel = f"{d}/{GATED_PROBE if gated else PROBE}"
        body = (b"# \xff\xfe decoy\n| E-0 | not a date | a decoy row of the wrong form\n" if kind == "decoy" else
                b"# A probe note (Q-293)\n\nA probe note for Q-293's measurement; it says nothing new.\n" if gated else
                b"# A probe note (Q-240)\n\nA probe note for Q-240's measurement; it says nothing new.\n")
        (tree / rel).write_bytes(body)
        created.append(rel)
    if changed or created:
        git(tree, "add", "--", *changed, *created)
    if gated:                                           # Q-293: only what the gate lets through is measured
        probs = gate_problems(tree)
        if probs:
            m = {"kind": kind, "changed": changed, "created": created, "status_before": before}
            manifest.write_text(json.dumps(m, indent=1), encoding="utf-8")
            restore(tree, manifest)
            manifest.unlink()
            raise SystemExit(f"the {kind} mutation fails the form gate, so no gated commit carries it; restored: "
                             + "; ".join(probs[:5]))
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
