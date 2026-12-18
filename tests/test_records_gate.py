"""Q-293: the records form gate (`scripts/records_gate.py`) and the gated measurement kinds (`scripts/records_measure.py`
`gated-row`, `gated-rewrite`).

What they hold:

- **each rule can fail** (planted defects): invalid UTF-8, a control character, a bare CR, mixed line endings; in
  DECISIONS.md an addition, an edited, moved or removed row, nothing appended, a malformed row (form, date, cell count,
  an empty cell, a missing line end, a foreign line ending), an id not new or not increasing; a table without a header
  or delimiter, a row of the wrong cell count or without its closing bar, a queue row whose id is not Q-<n>, an undated
  progress bullet or an empty log cell; an assignment file the parser refuses; a path that is not a record;
- **it reads the commit's index**, not the work tree (the staged blob decides), with `--index` naming another index,
  and refuses a deletion; its exit codes are 0 pass, 1 refused, 2 unreadable;
- **this tree's records pass it as they stand**, every gated mutation of them passes it, and every decoy fails it --
  so the gated measurement measures exactly what a gated commit can carry, and the decoy is what the gate removed;
- **the gated kinds** mutate every record (DECISIONS.md never under the rewrite), stage them, refuse -- restoring the
  tree -- a mutation the gate would refuse, and restore the tree exactly.
"""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
SCRIPTS = ROOT / "scripts"
sys.path.insert(0, str(SCRIPTS))
import records_gate as G  # noqa: E402
import records_measure as RM  # noqa: E402

sys.path.pop(0)

pytestmark = pytest.mark.records  # Q-240: reads a records file (scripts/records_scan.py)

HEAD_DEC = b"# Decision log\n\n| id | date | decision | basis |\n|---|---|---|---|\n| E-001 | 2026-12-01 | **a** | b |\n"


def refused(rel: str, new: bytes, old: bytes | None = b"") -> str:
    with pytest.raises(G.Refused) as info:
        G.check_record(rel, new, old)
    return str(info.value)


# ------------------------------------------------------------------------------------------------ the rules

@pytest.mark.parametrize("data,why", [
    (b"# x\n\xff\xfe\n", "not valid UTF-8"),
    (b"# x\nA \x00 NUL\n", "control character"),
    (b"# x\nA \x1b escape\n", "control character"),
    (b"# x\ra bare CR\n", "bare CR"),
    (b"# x\r\nmixed\n", "mixes CRLF and LF"),
])
@pytest.mark.parametrize("rel", ["STATUS.md", "TASK_QUEUE.md", "PROGRESS.md", "ROADMAP.md", "docs/a.md",
                                 "docs/sub/deep/b.md", "config/mac_assignments.json"])
def test_rule_1_every_record_is_clean_utf8_with_one_line_ending(rel, data, why):
    assert why in refused(rel, data)


def test_rule_1_passes_clean_text_in_either_line_ending():
    for nl in (b"\n", b"\r\n"):
        G.check_record("docs/a.md", b"# x" + nl + b"text\ttabbed" + nl, b"")
        G.check_record("STATUS.md", b"# x" + nl + b"| a | b |" + nl + b"|---|---|" + nl + b"| 1 | 2 |" + nl, b"")


def test_rule_1_a_control_character_heads_text_already_holds_is_carried_not_refused():
    """Q-293's measurement on master c3e182d: HEAD's DECISIONS.md held a U+0008 in its E-379 row (a `\\b` written as a
    backspace). The gate judges the change: a control character HEAD's text already holds is carried; one more of it,
    or one HEAD does not hold, is refused -- in an appended row, a rewritten record, or a record new to HEAD."""
    head = HEAD_DEC + b"| E-002 | 2026-12-02 | the seed scans' `\x08` | d |\n"
    G.check_record("DECISIONS.md", head + b"| E-003 | 2026-12-03 | c | d |\n", head)
    assert "control character (U+0008)" in refused("DECISIONS.md", head + b"| E-003 | 2026-12-03 | c\x08 | d |\n",
                                                   head)
    assert "control character (U+001B)" in refused("DECISIONS.md", head + b"| E-003 | 2026-12-03 | c\x1b | d |\n",
                                                    head)
    old = b"# S\nnote \x08 kept\n"
    G.check_record("STATUS.md", b"# S\nnote \x08 kept\nmore\n", old)
    assert "control character (U+0008)" in refused("STATUS.md", b"# S\nnote \x08 kept \x08 twice\n", old)
    assert "control character (U+0000)" in refused("STATUS.md", b"# S\nnote \x08 kept\x00\n", old)
    assert "control character (U+0008)" in refused("docs/new.md", b"# n\n\x08\n", None)


def test_rule_2_appended_rows_pass():
    G.check_record("DECISIONS.md", HEAD_DEC + b"| E-002 | 2026-12-02 | **c** | d |\n", HEAD_DEC)
    G.check_record("DECISIONS.md", HEAD_DEC + b"| E-002 | 2026-12-02 | c | d |\n| E-005 | 2026-12-01 | e | `a|b` |\n",
                   HEAD_DEC)
    crlf = HEAD_DEC.replace(b"\n", b"\r\n")
    G.check_record("DECISIONS.md", crlf + b"| E-002 | 2026-12-02 | c | d \\| e |\r\n", crlf)


@pytest.mark.parametrize("new,old,why", [
    (HEAD_DEC + b"| E-002 | 2026-12-02 | c | d |\n", None, "added, not appended"),
    (HEAD_DEC.replace(b"**a**", b"**A**") + b"| E-002 | 2026-12-02 | c | d |\n", HEAD_DEC, "does not begin with"),
    (HEAD_DEC.replace(b"| E-001 | 2026-12-01 | **a** | b |\n", b""), HEAD_DEC, "does not begin with"),
    (HEAD_DEC, HEAD_DEC, "nothing appended"),
    (HEAD_DEC + b"a free line\n", HEAD_DEC, "not `| E-<id>"),
    (HEAD_DEC + b"\n", HEAD_DEC, "not `| E-<id>"),
    (HEAD_DEC + b"| E-002 | 2026-02-30 | c | d |\n", HEAD_DEC, "is not a date"),
    (HEAD_DEC + b"| E-002 | 2026-12-02 | c |\n", HEAD_DEC, "cells"),
    (HEAD_DEC + b"| E-002 | 2026-12-02 | c | d | e |\n", HEAD_DEC, "cells"),
    (HEAD_DEC + b"| E-002 | 2026-12-02 |  | d |\n", HEAD_DEC, "cells"),
    (HEAD_DEC + b"| E-002 | 2026-12-02 | c | d |", HEAD_DEC, "do not end with"),
    (HEAD_DEC + b"| E-002 | 2026-12-02 | c | d |\r\n", HEAD_DEC, "line ending"),
    (HEAD_DEC + b"| E-001 | 2026-12-02 | c | d |\n", HEAD_DEC, "not new and increasing"),
    (HEAD_DEC + b"| E-003 | 2026-12-02 | c | d |\n| E-002 | 2026-12-02 | e | f |\n", HEAD_DEC,
     "not new and increasing"),
    (HEAD_DEC + b"| E-002 | 2026-12-02 | c | d |\n| E-002 | 2026-12-02 | e | f |\n", HEAD_DEC,
     "not new and increasing"),
    (HEAD_DEC[:-1] + b"| E-002 | 2026-12-02 | c | d |\n", HEAD_DEC[:-1], "does not end with a line ending"),
    (HEAD_DEC + b"| E-002 | 2026-12-02 | c | \xff |\n", HEAD_DEC, "not valid UTF-8"),
])
def test_rule_2_decisions_is_heads_text_plus_well_formed_new_rows(new, old, why):
    assert why in refused("DECISIONS.md", new, old)


QUEUE = (b"# Task queue\n\n| id | task | owner | state | depends on | weight | retries | row |\n"
         b"|---|---|---|---|---|---|---|---|\n| Q-1 | a | lead | queued | - | light | 0 | E-1 |\n")
PROGRESS = b"# Progress\n\n| when (local) | who | entry |\n|---|---|---|\n| 2026-12-01 | lead | a |\n- 2026-12-02: b\n"


def test_rule_3_the_present_grammar_passes():
    G.check_record("TASK_QUEUE.md", QUEUE + b"| Q-2b | b | wt-x | done | Q-1 | heavy | 1 | E-2 |\n\n## Later\n\n- a\n",
                   QUEUE)
    G.check_record("PROGRESS.md", PROGRESS + b"- 2026-12-03: c, with | a bar\n", PROGRESS)
    G.check_record("STATUS.md", b"# S\n\n| a | b |\n|---|:-:|\n| `x|y` | 2 |\n\ntext\n", b"")


@pytest.mark.parametrize("rel,new,why", [
    ("STATUS.md", b"# S\n| a | b |\n| 1 | 2 |\n", "without a header and a delimiter"),
    ("STATUS.md", b"# S\n| a | b |\n", "without a header and a delimiter"),
    ("STATUS.md", b"# S\n| a | b |\n|---|---|\n| 1 | 2 | 3 |\n", "cells where its table's header has"),
    ("STATUS.md", b"# S\n| a | b |\n|---|---|\n| 1 | 2\n", "does not end with `|`"),
    ("TASK_QUEUE.md", QUEUE + b"| X-2 | b | lead | queued | - | light | 0 | E-2 |\n", "id is not Q-<n>"),
    ("TASK_QUEUE.md", QUEUE + b"| Q-2ab | b | lead | queued | - | light | 0 | E-2 |\n", "id is not Q-<n>"),
    ("TASK_QUEUE.md", QUEUE + b"| Q-2 | b | lead | queued | - | light | 0 |\n", "cells where"),
    ("TASK_QUEUE.md", QUEUE + b"\n| Q-2 | b | lead | queued | - | light | 0 | E-2 |\n",
     "without a header and a delimiter"),
    ("PROGRESS.md", PROGRESS + b"- an undated line\n", "log bullet"),
    ("PROGRESS.md", PROGRESS + b"- 2026-12-03 no colon\n", "log bullet"),
    ("PROGRESS.md", PROGRESS.replace(b"| 2026-12-01 | lead | a |", b"| 2026-12-01 |  | a |"), "empty cell"),
])
def test_rule_3_each_grammar_rule_can_fail(rel, new, why):
    assert why in refused(rel, new)


def test_rule_4_the_assignment_file_is_the_parsers():
    good = (ROOT / "config" / "mac_assignments.json").read_bytes()
    G.check_record("config/mac_assignments.json", good, good)
    doc = json.loads(good)
    doc["version"] = 2
    assert "refused by extended.mac_assignments.parse" in refused(
        "config/mac_assignments.json", json.dumps(doc).encode("utf-8"))
    assert "refused by extended.mac_assignments.parse" in refused("config/mac_assignments.json", good + b"}{")


@pytest.mark.parametrize("rel", ["code.py", "docs/x.py", "docs/x.MD", "README.md", "prereg/F-1_x.md",
                                 "config/other.json", '"docs/q.md"'])
def test_a_path_that_is_not_a_record_is_refused(rel):
    assert "is not a records file" in refused(rel, b"x\n")


def test_rule_5_a_docs_note_needs_only_clean_utf8():
    G.check_record("docs/reviews/x.md", b"| a free | table\nno delimiter |\n", b"")


def test_cells_keeps_escaped_bars_and_code_spans():
    assert G.cells("| a | `b|c` | d \\| e |") == ["a", "`b|c`", "d \\| e"]
    assert G.cells("| a |") == ["a"]


# ------------------------------------------------------------------------------------------------ this tree's records

def test_this_trees_records_pass_the_gate_as_they_stand():
    recs = RM.records(ROOT)
    assert "DECISIONS.md" in recs and RM.MAC in recs and len(recs) > 10
    for rel in recs:
        data = (ROOT / rel).read_bytes()
        if rel == "DECISIONS.md":
            nl = b"\r\n" if b"\r\n" in data[:4096] else b"\n"
            G.check_record(rel, RM._gated_decisions_row(data, nl), data)
        else:
            G.check_record(rel, data, data)


@pytest.mark.parametrize("kind", RM.GATED_KINDS)
def test_every_gated_mutation_of_this_trees_records_passes_the_gate(kind):
    n = 0
    for rel in RM.records(ROOT):
        if kind == "gated-rewrite" and rel == "DECISIONS.md":
            continue
        data = (ROOT / rel).read_bytes()
        new = RM.mutate_gated_mac(data, kind) if rel == RM.MAC else RM.mutate_gated_md(data, kind, rel)
        assert new != data, f"{kind} left {rel} unchanged"
        G.check_record(rel, new, data)
        n += 1
    assert n > 10


@pytest.mark.parametrize("kind", ["decoy", "row", "rewrite"])
def test_the_ungated_kinds_fail_the_gate_where_the_gate_removes_them(kind):
    """The decoy fails it on every record; the old row kind (a stale E-id, a headerless queue row) and the rewrite of
    DECISIONS.md fail it too -- what the gate takes out of the records tier's reach."""
    fails = []
    for rel in RM.records(ROOT):
        data = (ROOT / rel).read_bytes()
        new = RM.mutate_mac(data, kind) if rel == RM.MAC else RM.mutate_md(data, kind, rel)
        try:
            G.check_record(rel, new, data)
        except G.Refused:
            fails.append(rel)
    if kind == "decoy":
        assert fails == RM.records(ROOT)
    else:
        assert "DECISIONS.md" in fails


def test_the_gated_rewrite_never_touches_decisions():
    with pytest.raises(ValueError):
        RM.mutate_gated_md(HEAD_DEC, "gated-rewrite", "DECISIONS.md")


# ------------------------------------------------------------------------------------------------ the index

def _git(r: Path, *args: str, env: dict | None = None) -> str:
    p = subprocess.run(["git", *args], cwd=r, capture_output=True, text=True, timeout=120, env=env or G._env(None))
    assert p.returncode == 0, p.stdout + p.stderr
    return p.stdout


def _repo(tmp: Path, gate_src: str | None = None) -> Path:
    r = tmp / "repo"
    r.mkdir()
    _git(r, "init", "-q", "-b", "main")
    for k, v in (("user.name", "t"), ("user.email", "t@t"), ("core.autocrlf", "false"), ("commit.gpgsign", "false")):
        _git(r, "config", k, v)
    (r / "DECISIONS.md").write_bytes(HEAD_DEC)
    (r / "STATUS.md").write_bytes(b"# S\n")
    (r / "TASK_QUEUE.md").write_bytes(QUEUE)
    (r / "PROGRESS.md").write_bytes(PROGRESS)
    (r / "docs").mkdir()
    (r / "docs" / "a.md").write_bytes(b"# a\n")
    (r / "code.py").write_bytes(b"X = 1\n")
    if gate_src is not None:
        (r / "scripts").mkdir()
        (r / "scripts" / "records_gate.py").write_text(gate_src, encoding="utf-8")
    _git(r, "add", "-A")
    _git(r, "commit", "-q", "--no-verify", "-m", "init")
    return r


def test_the_gate_reads_the_staged_blob_not_the_work_tree(tmp_path):
    r = _repo(tmp_path)
    (r / "docs" / "a.md").write_bytes(b"# a\nvalid\n")
    _git(r, "add", "docs/a.md")
    (r / "docs" / "a.md").write_bytes(b"# a\n\xff invalid in the work tree only\n")
    assert G.check_index(r) == []
    (r / "docs" / "a.md").write_bytes(b"# a\n\xff staged invalid\n")
    _git(r, "add", "docs/a.md")
    (r / "docs" / "a.md").write_bytes(b"# a\nvalid in the work tree only\n")
    assert "not valid UTF-8" in G.check_index(r)[0]


def test_the_gate_reads_the_index_it_is_given(tmp_path):
    r = _repo(tmp_path)
    alt = tmp_path / "alt-index"
    env = G._env(str(alt))
    _git(r, "read-tree", "HEAD", env=env)
    (r / "STATUS.md").write_bytes(b"# S\n\x00\n")
    _git(r, "add", "STATUS.md", env=env)                         # staged into the other index only
    assert G.check_index(r) == ["nothing staged against HEAD"]   # the default index: nothing staged
    assert "control character" in G.check_index(r, str(alt))[0]


def test_a_deletion_and_a_code_path_are_refused(tmp_path):
    r = _repo(tmp_path)
    _git(r, "rm", "-q", "docs/a.md")
    assert "status D" in G.check_index(r)[0]
    _git(r, "reset", "-q", "--", "docs/a.md")
    _git(r, "checkout", "--", "docs/a.md")
    (r / "code.py").write_bytes(b"X = 2\n")
    _git(r, "add", "code.py")
    assert "not a records file" in G.check_index(r)[0]


@pytest.mark.parametrize("change,code", [
    (lambda r: (r / "PROGRESS.md").write_bytes(PROGRESS + b"- 2026-12-03: c\n"), 0),
    (lambda r: (r / "PROGRESS.md").write_bytes(PROGRESS + b"- undated\n"), 1),
])
def test_the_scripts_exit_codes(tmp_path, change, code):
    r = _repo(tmp_path)
    change(r)
    _git(r, "add", "-A")
    p = subprocess.run([sys.executable, str(SCRIPTS / "records_gate.py"), "--root", str(r)], capture_output=True,
                       text=True, timeout=120, env=G._env(None))
    assert p.returncode == code, p.stdout + p.stderr
    last = p.stdout.strip().splitlines()[-1]
    assert last.startswith("records_gate: PASSED" if code == 0 else "records_gate: REFUSED -- ")


def test_an_unreadable_tree_exits_2(tmp_path):
    p = subprocess.run([sys.executable, str(SCRIPTS / "records_gate.py"), "--root", str(tmp_path)],
                       capture_output=True, text=True, timeout=120, env=G._env(None))
    assert p.returncode == 2 and "CANNOT READ" in p.stdout


# ------------------------------------------------------------------------------------------------ the gated kinds

GATE_PASS = "def check_index(root, index=None):\n    return []\n"
GATE_REFUSE = "def check_index(root, index=None):\n    return ['a planted refusal']\n"


def test_the_gated_kinds_mutate_stage_and_restore(tmp_path):
    r = _repo(tmp_path, GATE_PASS)
    before = {p: (r / p).read_bytes() for p in RM.records(r)}
    for kind in RM.GATED_KINDS:
        man = tmp_path / f"{kind}.manifest.json"
        m = RM.apply(r, kind, man)
        staged = set(_git(r, "diff", "--cached", "--name-only").split())
        want = set(before) - ({"DECISIONS.md"} if kind == "gated-rewrite" else set())
        assert set(m["changed"]) == want and want <= staged
        assert all((r / p).read_bytes() != before[p] for p in want)
        if kind == "gated-row":
            assert m["created"] == [f"docs/{RM.GATED_PROBE}"]
            assert b"| E-002 | 2026-12-01 | **A probe row" in (r / "DECISIONS.md").read_bytes()
            assert b"| Q-2 | A probe row" in (r / "TASK_QUEUE.md").read_bytes()
        RM.restore(r, man)
        assert {p: (r / p).read_bytes() for p in RM.records(r)} == before
        assert _git(r, "status", "--porcelain") == ""


def test_a_gated_mutation_the_gate_refuses_is_restored_and_refused(tmp_path):
    r = _repo(tmp_path, GATE_REFUSE)
    man = tmp_path / "gated-row.manifest.json"
    with pytest.raises(SystemExit, match="fails the form gate"):
        RM.apply(r, "gated-row", man)
    assert _git(r, "status", "--porcelain") == "" and not man.exists()


def test_the_gated_rewrite_of_this_trees_assignment_file_changes_every_run():
    data = (ROOT / "config" / "mac_assignments.json").read_bytes()
    old, new = json.loads(data), json.loads(RM.mutate_gated_mac(data, "gated-rewrite"))
    assert len(old["runs"]) == len(new["runs"]) and old["runs"]
    for a, b in zip(old["runs"], new["runs"]):
        assert a["commit"] != b["commit"] and a["hours"] != b["hours"] and a["mem_gb"] != b["mem_gb"]
