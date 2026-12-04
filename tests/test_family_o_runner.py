"""F-03 (family O, `prereg/F-03_opening_timing.md`) the runs' refusing guards, T-9, T-11 and the reads (sections 9 A1,
12, 16, 19; E-052, E-094, E-095, E-098, E-104). Engine-free parts in this process; the guards that read Q-83's result file
through `extended.results` and the runner's command line in a process of their own.
"""
from __future__ import annotations

import json
import os
import re
import subprocess
import sys
from pathlib import Path

import numpy as np
import pytest

from extended import git_scan as GS
from extended import lift_bound as LB
from extended import opening_run as R
from extended import opening_states as OS
from extended import reader
from extended import seed_literal as SL

pytestmark = pytest.mark.records  # Q-240: reads a records file (scripts/records_scan.py)

ROOT = Path(__file__).resolve().parent.parent
DECISIONS = (ROOT / "DECISIONS.md").read_text(encoding="utf-8")
ENV = {**os.environ, "OMP_NUM_THREADS": "1", "OPENBLAS_NUM_THREADS": "1", "MKL_NUM_THREADS": "1"}
for _k in ("S2X_CLEAN_RUN", "S2X_RUN_ID"):
    ENV.pop(_k, None)


#: the token's lead-in (E-104); every token below is built at run time as `identity-holds: <id> @ <sha>`
LEAD = "identity-holds:"


def token_row(e: str, ident: str, sha: str, text: str = "the identity holds", date: str = "2026-11-17") -> str:
    """A row in E-104's positional form, built from its parts."""
    return f"| {e} | {date} | {LEAD} {ident} @ {sha} -- {text} | basis |"


def _git(repo: Path, *a: str) -> str:
    r = subprocess.run(["git", "-C", str(repo), *a], capture_output=True, text=True, check=True,
                       env={**ENV, "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@t", "GIT_COMMITTER_NAME": "t",
                            "GIT_COMMITTER_EMAIL": "t@t"})
    return r.stdout.strip()


@pytest.fixture(scope="module")
def history(tmp_path_factory):
    """A toy repository: c1 (a.py, b.py), c2 (b.py changed), c3 (a.py changed) on main; a side commit off c1."""
    repo = tmp_path_factory.mktemp("tokens")
    _git(repo, "init", "-q", "-b", "main")
    (repo / "a.py").write_text("a = 1\n")
    (repo / "b.py").write_text("b = 1\n")
    _git(repo, "add", "-A")
    _git(repo, "commit", "-q", "-m", "c1")
    c1 = _git(repo, "rev-parse", "HEAD")
    (repo / "b.py").write_text("b = 2\n")
    _git(repo, "commit", "-q", "-am", "c2")
    c2 = _git(repo, "rev-parse", "HEAD")
    (repo / "a.py").write_text("a = 3\n")
    _git(repo, "commit", "-q", "-am", "c3")
    c3 = _git(repo, "rev-parse", "HEAD")
    _git(repo, "checkout", "-q", "-b", "side", c1)
    (repo / "c.py").write_text("c = 1\n")
    _git(repo, "add", "-A")
    _git(repo, "commit", "-q", "-m", "side")
    side = _git(repo, "rev-parse", "HEAD")
    _git(repo, "checkout", "-q", "main")
    return {"repo": repo, "c1": c1, "c2": c2, "c3": c3, "side": side}


def test_the_pinned_constants_are_e095s_and_e052s():
    assert R.K == 12 and R.LEVEL == LB.family_level(12) == 0.05 / 156
    assert R.DECLARATION_SHA256 == "fc64ae3cccf648ff5bf90f8cc7772ebb351c78763064ec0f856edb789860898a"
    assert R.PINNED_BLOBS == {"extended/lift_bound.py": "984f3467a4a05aa790d3ea43e94ac7761f0725b2",
                              "extended/p_bound.py": "f5b29710e243f97a2795e57f6458512fea99199b"}
    assert R.WAITED == ("Q-89", "Q-93", "Q-101", "Q-80")
    assert R.CELL_COUNTS == {"cells": 4, "dropped_at_pin": ["s3"], "searched": 0, "fitted_values": 11}


def test_the_pass_line_blobs_hold_at_head_and_a_changed_module_is_refused(tmp_path):
    assert R.blob_problems(ROOT) == []
    bad = R.blob_problems(ROOT, {"extended/lift_bound.py": "0" * 40})
    assert bad and "not the pinned" in bad[0]


def test_the_level_must_be_family_level_12():
    assert R.level_problems(R.LEVEL) == []
    assert R.level_problems(LB.family_level(13))
    assert R.level_problems(0.05 / 156 + 1e-15)


def test_the_declaration_is_pinned_unchanged_and_names_the_four_purposes():
    assert R.declaration_problems(ROOT, DECISIONS) == []
    assert reader.declared_purposes((ROOT / R.DECLARATION).read_text(encoding="utf-8")) == frozenset(R.PURPOSES)
    assert R.declaration_problems(ROOT, DECISIONS.replace(R.DECLARATION_SHA256, "f" * 64))
    for p in R.PURPOSES:
        assert not set(p.lower().split("_")) & reader.CHOICE_WORDS


def test_the_waits_read_the_one_parser_and_count_only_at_head_or_an_ancestor(history):
    from extended import identity_tokens as IT

    repo, c1, c2, c3, side = (history[k] for k in ("repo", "c1", "c2", "c3", "side"))
    head = "main"
    assert IT.held(token_row("E-1", "Q-89", c1), "Q-89", repo, head, ["a.py"]) is None   # a.py changed in c3
    assert IT.held(token_row("E-1", "Q-89", c2), "Q-89", repo, head, ["b.py"]).row == "E-1"
    assert IT.held(token_row("E-1", "Q-89", side), "Q-89", repo, head, ["b.py"]) is None  # not an ancestor
    two = "\n".join([token_row("E-1", "Q-89", c1), token_row("E-2", "Q-89", c2)])
    bad, rows = R.waited_problems(two, {"Q-89": ("b.py",), "Q-80": ("a.py",)}, repo, head)
    assert rows == {"Q-89": ["E-2"], "Q-80": []} and len(bad) == 1 and bad[0].startswith("Q-80 is not on record")
    lab = token_row("E-3", R.A0_ID, c3)
    assert R.waited_problems(lab, {R.A0_ID: ("a.py", "b.py")}, repo, head) == ([], {R.A0_ID: ["E-3"]})
    # a breach anywhere refuses before any wait is read; a covered path not at HEAD is refused
    quoted = f"| E-9 | 2026-11-17 | `{LEAD} Q-80 @ {c3}` -- quoted, held | b |"
    bad, rows = R.waited_problems(two + "\n" + quoted, {"Q-89": ("b.py",)}, repo, head)
    assert rows == {} and bad and "breaches the token rule" in bad[0]
    bad, _ = R.waited_problems(two, {"Q-89": ("nope.py",)}, repo, head)
    assert bad and "not in" in bad[0]
    assert R.A0_ID == "f03_a0" and IT.ID.fullmatch(R.A0_ID) and not IT.ID.fullmatch("f03-a0")


def test_every_wait_covers_the_base_its_script_and_every_module_it_imports():
    from extended import identity_cover as IC

    w = R.waits()
    assert set(w) == {*R.WAITED, R.A0_ID}
    for ident in R.WAITED:                                          # the shared covers are Q-111's, never less
        assert set(IC.cover(ident)) <= set(w[ident])
    for ident, covered in w.items():
        assert "config/" in covered and R.SCRIPTS[ident] in covered, ident
        assert IC.uncovered(R.SCRIPTS[ident], covered) == [], ident
    assert {"extended/opening_population.py", "extended/opening_wait.py", "extended/user_beside.py",
            "identity/user_beside_identity.py", "identity/stage2_identity.py"} <= set(w[R.A0_ID])


def test_a_change_under_config_fails_every_wait(history):
    """E-117: the folder `config/` is in every cover, so any change under it after a token re-requires every wait."""
    repo, c3 = history["repo"], history["c3"]
    (repo / "config").mkdir(exist_ok=True)
    (repo / "config" / "x.yaml").write_text("a: 1\n")
    _git(repo, "add", "-A")
    _git(repo, "commit", "-q", "-m", "c4 config")
    c4 = _git(repo, "rev-parse", "HEAD")
    (repo / "config" / "x.yaml").write_text("a: 2\n")
    _git(repo, "commit", "-q", "-am", "c5 config changed")
    for ident in (*R.WAITED, R.A0_ID):
        text = token_row("E-7", ident, c4)
        bad, rows = R.waited_problems(text, {ident: ("a.py", "config/")}, repo, "main")
        assert rows == {ident: []} and bad and "config/x.yaml" in bad[0], ident
        ok, rows = R.waited_problems(token_row("E-8", ident, _git(repo, "rev-parse", "HEAD")),
                                     {ident: ("a.py", "config/")}, repo, "main")
        assert ok == [] and rows == {ident: ["E-8"]}


def test_the_waits_meet_only_what_a_holding_row_names():
    """State-independent (E-129): on this tree's log with every positional token row removed, no wait is met and the
    runs refuse; one synthetic holding row for one waited id at this repository's HEAD meets that wait only."""
    from extended import identity_tokens as IT

    stripped = "\n".join(line for line in DECISIONS.splitlines() if not IT.TOKEN.search(line))
    waits = R.waits()
    bad, rows = R.waited_problems(stripped, waits, ROOT)
    assert all(rows[k] == [] for k in waits) and all(any(b.startswith(k) for b in bad) for k in waits)
    head = subprocess.run(["git", "-C", str(ROOT), "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
    one = stripped + "\n" + token_row("E-999", "Q-80", head)
    bad, rows = R.waited_problems(one, waits, ROOT)
    assert rows["Q-80"] == ["E-999"] and not any(b.startswith("Q-80 ") for b in bad)
    assert all(rows[k] == [] for k in waits if k != "Q-80")


def test_t9_the_judge_reads_the_pick_and_forecast_by_their_pinned_hashes_and_cannot_fit():
    run1, fsha = "a" * 64, "b" * 64
    assert R.pinned_run1_problems("| E-400 | d | F-03's run 1 " + run1 + " forecast " + fsha + " | b |", run1, fsha) == []
    assert R.pinned_run1_problems("| E-400 | d | F-03's run 1 " + run1 + " | b |", run1, fsha)
    assert R.pinned_run1_problems("| E-400 | d | F-02 " + run1 + " " + fsha + " | b |", run1, fsha)
    from datetime import date

    from extended import features as F
    from extended import synthetic_bars as sb

    g = F.grid(sb.generate(sb.Spec(date(2020, 6, 1), date(2021, 2, 26), seed=20261988, holidays=frozenset(),
                                   early_closes=frozenset())))
    st = OS.compute(g)
    frozen = OS.compute(g, frozen=st.forecast.final, test_years=())
    assert frozen.forecast.folds == {} and frozen.forecast.final == st.forecast.final
    assert frozen.forecast.coefficients_sha256 == st.forecast.coefficients_sha256


def test_the_result_frame_refuses_a_section_the_run_does_not_write():
    with pytest.raises(R.RunRefused):
        R.frame([{"section": "judged", "x": 1}], R.RUN1_SECTIONS)
    df = R.frame(R.rows("choice", [{"kind": "pick", "cell": "s2", "killed": False}]), R.RUN1_SECTIONS)
    assert R.choice_pick(df) == {"pick": "s2", "killed": False}
    assert set(R.RUN1_SECTIONS) <= set(R.SECTIONS) and len(R.SECTIONS) == 15


#: T-11's seed digits (section 16's block), and the files allowed to hold them
T11_PATTERN = "2026198[0-9]"
T11_ALLOWED = re.compile(r"^(prereg/F-03_opening_timing\.md|DECISIONS\.md|STATUS\.md|TASK_QUEUE\.md|PROGRESS\.md|"
                         r"docs/(reviews|briefs|audits)/.*|extended/opening_[a-z]+\.py|scripts/fo_opening\.py|"
                         r"identity/family_o_identity\.py|tests/test_family_o_[a-z0-9_]+\.py|tests/fo_[a-z0-9_]+\.py|"
                         r"tests/test_family_r_band_exit\.py|"
                         # the family's own result manifests record the seeds they drew (E-192)
                         r"results/fo_opening[a-z0-9_]*\.csv\.manifest\.json)$")


def t11_strays(root: Path = ROOT) -> list[str]:
    """The files of `root` (tracked, and untracked not ignored; vendor/ excluded) holding a seed of the block outside
    T11_ALLOWED. Each file `git grep` finds is confirmed on its text by `extended.seed_literal` (Q-218): a match that is
    part of a decimal number (a digit adjacent, `digit.` before, `.digit` after) is not a seed."""
    hits = set()
    for extra in ([], ["--untracked"]):
        r = GS.run(["git", "-C", str(root), "grep", "-I", "-l", "-E", *extra, T11_PATTERN, "--", ".",  # Q-156: limited
                    ":(exclude)vendor"], text=True)
        hits |= set(r.stdout.split())
    stray = sorted(h for h in hits if not T11_ALLOWED.match(h.replace("\\", "/")))
    return [h for h in stray if SL.file_holds(Path(root) / h, T11_PATTERN)]


def test_t11_the_seeds_appear_only_in_the_familys_files_and_the_records_that_quote_them():
    stray = t11_strays(ROOT)
    assert stray == [], stray
    fr = (ROOT / "tests" / "test_family_r_band_exit.py").read_text(encoding="utf-8")
    assert set(re.findall(r"\b2026198\d\b", fr)) <= {"20261980"}       # family R's own range's exclusive end


def test_the_section_16_seed_table_is_the_codes():
    from extended import opening_stats as ST

    text = (ROOT / R.DECLARATION).read_text(encoding="utf-8")
    table = {int(s) for s in re.findall(r"^\| (2026198\d) \|", text, flags=re.MULTILINE)}
    assert table == set(ST.SEEDS) == set(range(20261980, 20261990))
    assert (ST.SEED_TWIN, ST.SEED_A10, ST.SEED_B2, ST.SEED_K0, ST.SEED_GATE) == (20261982, 20261984, 20261985,
                                                                                  20261989, 20261983)


def _script(*args: str, timeout: int = 600) -> subprocess.CompletedProcess:
    return subprocess.run([sys.executable, str(ROOT / "scripts" / "fo_opening.py"), *args], capture_output=True,
                          text=True, timeout=timeout, cwd=str(ROOT), env=ENV)


def _script_bare_log(*args: str, timeout: int = 600) -> subprocess.CompletedProcess:
    """The runner's `main`, its waits read from this tree's log with every token row removed (Q-109g, as Q-113)."""
    return subprocess.run([sys.executable, str(ROOT / "tests" / "fo_cli_bare_log.py"), str(ROOT), *args],
                          capture_output=True, text=True, timeout=timeout, cwd=str(ROOT), env=ENV)


def test_the_runner_refuses_without_the_waited_identities_and_reads_nothing():
    """State-independent (Q-109g): on the log as it stood before any token row, the command line refuses naming every
    waited identity, in the runner's order, as the runner prints it; nothing is authorised, read or ledgered."""
    led = ROOT / "results" / "read_ledger.jsonl"
    before = led.read_bytes() if led.is_file() else b""
    r = _script_bare_log("--run", "1", "--check-guards")
    assert r.returncode == 2, r.stdout + r.stderr
    assert "REFUSED (F-03)" in r.stdout and "guards HOLD" not in r.stdout
    said = [r.stdout.find(f"{k} is not on record as holding at HEAD") for k in R.waits(ROOT)]
    assert all(i >= 0 for i in said) and said == sorted(said), r.stdout
    assert r.stdout.strip().endswith("EXIT 2")
    assert "AUTHORISED" not in r.stdout
    assert (led.read_bytes() if led.is_file() else b"") == before


def test_the_runner_refuses_more_than_two_workers():
    r = _script("--run", "1", "--check-guards", "--workers", "3")
    assert r.returncode == 2 and "at most two workers" in r.stdout


GUARDS = r'''
import json, sys
from pathlib import Path
root = Path(sys.argv[1])
sys.path.insert(0, str(root))
from extended import opening_run as R
from extended import identity_tokens as IT
import subprocess
# the log as it stood before any token row (Q-109g), so the synthetic rows below are the only tokens, whatever is recorded
text = "".join(line + "\n" for line in (root / "DECISIONS.md").read_text(encoding="utf-8").splitlines()
               if not IT.parse(line))
assert IT.parse(text) == []
head = subprocess.run(["git", "-C", str(root), "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
lead = "identity-holds:"
tok = "\n".join(f"| E-{900 + i} | 2026-11-17 | {lead} {q} @ {head} -- held | b |" for i, q in enumerate(R.WAITS))
out = {}
try:
    pre = R.pre_run(root, need_clean=False, decisions_text=text + "\n" + tok)
    out["holds"] = True
    out["rows"] = pre.rows
    out["sessions"] = len(pre.judged_sessions)
    out["params"] = sorted(pre.parameters())
except R.RunRefused as exc:
    out["holds"] = False
    out["why"] = str(exc)
try:
    R.pre_run(root, need_clean=False, decisions_text=text + "\n" + tok, level=0.05 / 182)
    out["level_refused"] = False
except R.RunRefused as exc:
    out["level_refused"] = "family_level(12)" in str(exc)
try:
    R.pre_run(root, need_clean=True, decisions_text=text + "\n" + tok)
    out["clean_refused"] = False
except R.RunRefused:
    out["clean_refused"] = True
print(json.dumps(out))
'''


def test_the_guards_hold_with_the_tokens_and_refuse_a_wrong_level_or_an_unclean_tree():
    r = subprocess.run([sys.executable, "-c", GUARDS, str(ROOT)], capture_output=True, text=True, timeout=600,
                       cwd=str(ROOT), env=ENV)
    assert r.returncode == 0, r.stdout + r.stderr
    got = json.loads(r.stdout.strip().splitlines()[-1])
    assert got["holds"], got.get("why")
    assert got["sessions"] == 657 and got["rows"]["Q-89"] == ["E-900"]
    assert {"identity_rows", "identity_covered", "judged_sessions_sha256", "pinned_blobs", "level",
            "cells"} <= set(got["params"])
    assert got["level_refused"] and got["clean_refused"]


def test_run_2s_reads_are_the_four_purposes_through_the_reader():
    src = (ROOT / "scripts" / "fo_opening.py").read_text(encoding="utf-8")
    assert "reader.authorise(reader.JUDGED_START, reader.JUDGED_END, purpose=p, declaration=R.DECLARATION" in src
    assert "repeat=a.repeat" in src
    assert not re.search(r"read_parquet|pq\.read_table", src)
    assert np.isclose(R.LEVEL, 0.05 / 156)
