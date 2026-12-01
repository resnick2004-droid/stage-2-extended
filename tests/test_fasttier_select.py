"""Q-236 (E-326, E-329): the commit's test scope -- scripts/fasttier_select.py's tiers, base and records set, on
synthetic repositories, and end to end through the real pre-commit, pre-merge-commit and reference-transaction hooks.

The import graph is Q-209's (wt/wt-report a3a5b84), its tests carried over; what is new:

* end to end (E-329): every master commit and merge runs the untraced full tier (T2), the selector not run there, a
  records-only commit included (T0 off, m1); a wt/* commit is T1 with a scoped verdict; a selector that exits non-zero
  gets the full tier (R3); a merge on a worker branch runs no hook;
* the planted miss: a module loaded by a computed name is missed by T1 (the worker's commit passes) and caught by the
  full tier at the merge on master, which refuses the merge;
* the selector's own rules, by unit tests: T1 selection, fallbacks, the red team's F2 on Q-209 (`git grep` and
  git_scan's scans are wide; only Markdown under docs/ and prereg/ is a record), the base (a full verdict, on master
  the same work tree), and the study's records-set code (unreachable from the hook since E-329; kept as the study).
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
import textwrap
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
SCRIPTS = ROOT / "scripts"
sys.path.insert(0, str(SCRIPTS))

import fasttier_select as S  # noqa: E402

LIMIT = 600

FILES = {
    "extended/__init__.py": "",
    "extended/core.py": "def f():\n    return 1\n",
    "extended/mid.py": "from extended import core\n\n\ndef g():\n    return core.f()\n",
    "extended/deep.py": "def h():\n    return 'ok'\n",
    "extended/unrelated.py": "def u():\n    return 0\n",
    "extended/dyn.py": "def v():\n    return 1\n",
    "extended/cfg.py": textwrap.dedent('''\
        from pathlib import Path
        ROOT = Path(__file__).resolve().parent.parent


        def load():
            return (ROOT / "config" / "known.yaml").read_text(encoding="utf-8")
        '''),
    "scripts/tool.py": textwrap.dedent('''\
        import sys
        from pathlib import Path
        sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
        from extended import deep
        print(deep.h())
        '''),
    "tests/test_direct.py": "from extended import core\n\n\ndef test_f():\n    assert core.f() == 1\n",
    "tests/test_via_mid.py": "from extended import mid\n\n\ndef test_g():\n    assert mid.g() == 1\n",
    "tests/test_indirect.py": textwrap.dedent('''\
        import subprocess
        import sys
        from pathlib import Path
        ROOT = Path(__file__).resolve().parent.parent


        def test_the_tool_says_ok():
            out = subprocess.run([sys.executable, str(ROOT / "scripts" / "tool.py")], capture_output=True, text=True)
            assert out.stdout.strip() == "ok", out.stdout + out.stderr
        '''),
    # the planted miss: a module loaded by a name built at run time, which no static graph sees
    "tests/test_dyn_load.py": textwrap.dedent('''\
        import importlib

        NAME = "".join(["extended", ".", "d", "yn"])


        def test_v_is_one():
            assert importlib.import_module(NAME).v() == 1
        '''),
    "tests/test_other.py": "import helper_x\n\n\ndef test_u():\n    assert helper_x.X == 1\n",
    "tests/helper_x.py": "X = 1\n",
    "tests/test_cfg.py": "from extended import cfg\n\n\ndef test_load():\n    assert cfg.load()\n",
    # a record reader: the guard the records tier must run
    "tests/test_identity_tokens.py": textwrap.dedent('''\
        from pathlib import Path
        ROOT = Path(__file__).resolve().parent.parent


        def test_the_log_has_no_broken_token():
            assert "identity: BROKEN" not in (ROOT / "DECISIONS.md").read_text(encoding="utf-8")
        '''),
    # a record reader through a cached helper in another module (the trace's `where` reach)
    "extended/rowcount.py": textwrap.dedent('''\
        import functools
        from pathlib import Path
        ROOT = Path(__file__).resolve().parent.parent


        @functools.lru_cache(maxsize=None)
        def rows():
            return (ROOT / "STATUS.md").read_text(encoding="utf-8").count("\\n")
        '''),
    "tests/test_rows_a.py": "from extended import rowcount\n\n\ndef test_a():\n    assert rowcount.rows() >= 1\n",
    "tests/test_rows_b.py": "from extended import rowcount\n\n\ndef test_b():\n    assert rowcount.rows() < 50\n",
    "config/known.yaml": "a: 1\n",
    "extended/solo.py": "def s():\n    return 0\n",
    "scripts/tool2.py": "import sys\nsys.path.insert(0, '..')\nfrom extended import solo\nprint(solo.s())\n",
    "tests/test_by_name.py": textwrap.dedent('''\
        import subprocess
        import sys
        from pathlib import Path
        HERE = Path(__file__).resolve().parent.parent


        def test_tool2_prints_zero():
            out = subprocess.run([sys.executable, "tool2.py"], cwd=HERE / "scripts", capture_output=True, text=True)
            assert out.stdout.strip() == "0", out.stdout + out.stderr
        '''),
    "extended/sub/__init__.py": "",
    "extended/sub/leaf.py": "V = 3\n",
    "tests/test_leaf.py": "import extended.sub.leaf as L\n\n\ndef test_v():\n    assert L.V == 3\n",
    "extended/price_levels.py": "def tracked():\n    return ['git', 'ls-files']\n",
    "tests/test_levels.py": "from extended import price_levels\n\n\ndef test_t():\n    assert price_levels.tracked()\n",
    "DECISIONS.md": "# log\n| E-001 | 2026-11-21 | a row | basis |\n",
    "docs/reviews/R1.md": "a review\n",
    "STATUS.md": "status\n",
    "pyproject.toml": "[tool.pytest.ini_options]\nmarkers = [\"slow\", \"heavy\"]\n",
    "conftest.py": textwrap.dedent('''\
        import os
        import sys
        from pathlib import Path
        sys.path.insert(0, str(Path(__file__).resolve().parent))
        if os.environ.get("S2X_RECORDS_TRACE"):
            pytest_plugins = ("extended.records_trace",)
        '''),
}
#: the always-on guards as trivial passing tests in the synthetic repository (test_identity_tokens is real above)
GUARDS = sorted(p for p in S.ALWAYS if "*" not in p)
PASS = "def test_ok():\n    assert True\n"


def clean_env(**extra) -> dict:
    env = {k: v for k, v in os.environ.items() if not k.upper().startswith("GIT_") and not k.startswith("S2X_")}
    env.pop("PYTHONPATH", None)
    env.update({"PYTHONDONTWRITEBYTECODE": "1", "OMP_NUM_THREADS": "1", "GIT_TERMINAL_PROMPT": "0"})
    env.update({k: str(v) for k, v in extra.items()})
    return env


def git(cwd: Path, *args: str, check: bool = True, env: dict | None = None) -> subprocess.CompletedProcess:
    p = subprocess.run(["git", "-c", "user.name=q236", "-c", "user.email=q236@example.invalid", *args], cwd=cwd,
                       capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=LIMIT,
                       env=env or clean_env())
    if check and p.returncode != 0:
        raise AssertionError(f"git {' '.join(args)}: {p.stdout}{p.stderr}")
    return p


def build(root: Path, files: dict[str, str] = FILES) -> Path:
    for rel, text in files.items():
        (root / rel).parent.mkdir(parents=True, exist_ok=True)
        (root / rel).write_text(text, encoding="utf-8", newline="\n")
    for rel in GUARDS + ["tests/test_reader.py"]:
        if not (root / rel).exists():
            (root / rel).parent.mkdir(parents=True, exist_ok=True)
            (root / rel).write_text(PASS, encoding="utf-8", newline="\n")
    return root


@pytest.fixture()
def repo(tmp_path, monkeypatch) -> Path:
    monkeypatch.setattr(S, "FULL_FRACTION", 1.0)            # a small repository: the share rule has its own test
    return build(tmp_path / "r")


def decide(repo: Path, changed, kind="worker", merging=False, records_set=None) -> S.Decision:
    return S.decide(list(changed), kind=kind, merging=merging, root=repo, records_set=records_set)


def guards(repo: Path) -> set[str]:
    return set(S._expand(repo, S.ALWAYS))


# ------------------------------------------------------------------------------------------------ T1: the graph

def test_t1_selects_direct_importers_importers_through_extended_and_runners_of_an_importing_script(repo):
    d = decide(repo, ["extended/core.py"])
    assert d.tier == "T1", d
    assert set(d.tests) == {"tests/test_direct.py", "tests/test_via_mid.py"} | guards(repo), d.tests
    d = decide(repo, ["extended/deep.py"])                    # imported only by a script that a test runs
    assert set(d.tests) == {"tests/test_indirect.py"} | guards(repo), d.tests
    d = decide(repo, ["scripts/tool.py"])
    assert set(d.tests) == {"tests/test_indirect.py"} | guards(repo), d.tests


def test_t1_selects_a_changed_test_its_helpers_importers_and_the_readers_of_a_named_file(repo):
    assert set(decide(repo, ["tests/test_other.py"]).tests) == {"tests/test_other.py"} | guards(repo)
    assert set(decide(repo, ["tests/helper_x.py"]).tests) == {"tests/test_other.py"} | guards(repo)
    assert set(decide(repo, ["config/known.yaml"]).tests) == {"tests/test_cfg.py"} | guards(repo)
    assert set(decide(repo, ["extended/unrelated.py"]).tests) == guards(repo)


def test_t1_names_a_script_by_its_file_name_alone_and_follows_dotted_imports(repo):
    assert "tests/test_by_name.py" in decide(repo, ["scripts/tool2.py"]).tests
    assert "tests/test_leaf.py" in decide(repo, ["extended/sub/__init__.py"]).tests
    assert "tests/test_leaf.py" in decide(repo, ["extended/sub/leaf.py"]).tests
    d = decide(repo, ["extended/__init__.py"])
    assert {"tests/test_direct.py", "tests/test_via_mid.py", "tests/test_cfg.py", "tests/test_indirect.py"} <= set(
        d.tests), d.tests


def test_a_declared_walk_scope_bounds_the_walker(repo):
    assert "extended/price_levels.py" in S.WALK_SCOPES and S.Graph(repo).sources["extended/price_levels.py"].wide
    assert "tests/test_levels.py" not in decide(repo, ["extended/core.py"]).tests       # outside its scope
    (repo / "results").mkdir()
    (repo / "results" / "x.csv").write_text("a\n1\n", encoding="utf-8")
    d = decide(repo, ["results/x.csv"])                                                 # inside it: selected, placed
    assert d.tier == "T1" and "tests/test_levels.py" in d.tests, d


def test_f2_git_grep_and_git_scan_are_wide(repo):
    """The red team's F2 on Q-209: a `git grep` (as an argv or through git_scan) sees every file."""
    (repo / "tests" / "test_grep_scan.py").write_text(textwrap.dedent('''\
        import subprocess


        def test_no_seed_anywhere():
            argv = ["git", "grep", "-l", "SEED 2026"]          # a synthetic scan, parsed by the graph, never run
            out = subprocess.run(argv, capture_output=True, text=True)
            assert out.returncode == 1
        '''), encoding="utf-8")
    (repo / "tests" / "test_refs_scan.py").write_text(textwrap.dedent('''\
        from extended import git_scan as GS


        def test_refs():
            assert GS.grep_refs(".", ["-l", "x"], ["HEAD"]) is not None
        '''), encoding="utf-8")
    g = S.Graph(repo)
    assert g.sources["tests/test_grep_scan.py"].wide and g.sources["tests/test_refs_scan.py"].wide
    d = decide(repo, ["docs/plans/ZZ_plan.md", "extended/unrelated.py"])                 # a plan beside code
    assert {"tests/test_grep_scan.py", "tests/test_refs_scan.py"} <= set(d.tests), d.tests


def test_only_markdown_under_docs_and_prereg_is_a_record():
    for p in ("DECISIONS.md", "STATUS.md", "TASK_QUEUE.md", "PROGRESS.md", "docs/MEASURES.md", "docs/plans/x/y.md",
              "prereg/F-13_x.md", "docs/reviews/R.md"):
        assert S.is_record(p), p
    for p in ("PARKING_LOT.md", "CHARTER.md", "docs/reviews/scripts/redteam/rt.py", "docs/audits/a.json",
              "docs/x.txt", "prereg/x.json", "extended/x.md", "docsx/a.md"):
        assert not S.is_record(p), p


@pytest.mark.parametrize("path", ["conftest.py", "tests/conftest.py", "pyproject.toml", ".gitattributes",
                                  "scripts/pre-commit", "scripts/commit-msg", "scripts/post-commit",
                                  "scripts/pre-merge-commit", "scripts/install_hooks.py", "scripts/hooks/guard.py",
                                  "scripts/fasttier_lock.py", "scripts/fasttier_select.py", "extended/fasttier_report.py",
                                  "scripts/hook_preflight.py", "extended/records_trace.py", "vendor/stage2/x.py",
                                  ".claude/settings.json", "CLAUDE.md.bak", "somewhere/else.py"])
def test_each_fallback_path_runs_the_full_tier(repo, path):
    d = decide(repo, ["extended/core.py", path])
    assert d.tier == "T2" and d.reason.startswith("fallback"), d


def test_a_python_file_that_does_not_parse_and_an_unplaced_helper_fall_back(repo):
    (repo / "tests" / "helper_new.py").write_text("Y = 2\n", encoding="utf-8")
    d = decide(repo, ["tests/helper_new.py"])
    assert d.tier == "T2" and "cannot place" in d.reason
    (repo / "extended" / "core.py").write_text("def f(:\n", encoding="utf-8")
    d = decide(repo, ["extended/core.py"])
    assert d.tier == "T2" and "does not parse" in d.reason


def test_an_unnamed_config_identity_or_non_markdown_prereg_file_falls_back(repo):
    for rel in ("config/unnamed.yaml", "prereg/F-99_x.json", "identity/nothing.txt"):
        (repo / rel).parent.mkdir(parents=True, exist_ok=True)
        (repo / rel).write_text("x\n", encoding="utf-8")
        d = decide(repo, [rel])
        assert d.tier == "T2" and "cannot place" in d.reason, (rel, d)


def test_a_selection_over_the_share_runs_the_full_tier(repo, monkeypatch):
    monkeypatch.setattr(S, "FULL_FRACTION", 0.1)
    d = decide(repo, ["extended/core.py"])
    assert d.tier == "T2" and "over" in d.reason


# ------------------------------------------------------------------------------------------------ the tiers by branch

def test_master_runs_the_full_tier_for_any_code_path_and_for_a_merge(repo):
    """The brief's test: a code path in the staged diff forces the full tier, records beside it or not."""
    rs = ["tests/test_identity_tokens.py"]
    assert decide(repo, ["extended/core.py"], kind="master", records_set=rs).tier == "T2"
    d = decide(repo, ["DECISIONS.md", "STATUS.md", "extended/core.py"], kind="master", records_set=rs)
    assert d.tier == "T2" and "extended/core.py" in d.reason, d
    d = decide(repo, ["DECISIONS.md", "docs/reviews/rt.py"], kind="master", records_set=rs)
    assert d.tier == "T2", d                                   # a .py under docs/ is code
    assert decide(repo, ["DECISIONS.md"], kind="master", merging=True, records_set=rs).tier == "T2"
    assert decide(repo, [], kind="master", records_set=rs).tier == "T2"


def test_master_records_only_runs_the_base_set_and_the_guards_or_the_full_tier_without_a_set(repo):
    rs = ["tests/test_identity_tokens.py", "tests/test_rows_a.py", "tests/test_gone.py"]
    d = decide(repo, ["DECISIONS.md", "docs/reviews/R1.md", "prereg/F-01_x.md"], kind="master", records_set=rs)
    assert d.tier == "T0", d
    assert set(d.tests) == {"tests/test_identity_tokens.py", "tests/test_rows_a.py"} | guards(repo), d.tests
    assert decide(repo, ["DECISIONS.md"], kind="master", records_set=None).tier == "T2"


def test_a_worker_records_only_commit_is_t0_with_a_set_and_t1_by_the_graph_without(repo):
    rs = ["tests/test_identity_tokens.py"]
    assert decide(repo, ["DECISIONS.md"], records_set=rs).tier == "T0"
    d = decide(repo, ["DECISIONS.md"])
    assert d.tier == "T1" and "tests/test_identity_tokens.py" in d.tests, d   # named by the reader
    d = decide(repo, ["DECISIONS.md", "extended/core.py"], records_set=rs)
    assert d.tier == "T1" and {"tests/test_direct.py", "tests/test_identity_tokens.py"} <= set(d.tests)


def test_other_branches_and_detached_heads_are_t2(repo):
    assert decide(repo, ["DECISIONS.md"], kind="other", records_set=["tests/test_identity_tokens.py"]).tier == "T2"


def test_the_preflights_own_files_are_not_run_twice_but_never_dropped_from_a_selection(repo):
    skip = {"tests/test_vendor_integrity.py", "tests/test_direct.py"}
    d = S.decide(["extended/core.py"], kind="worker", root=repo, skip=skip)
    assert "tests/test_vendor_integrity.py" not in d.tests             # a guard the preflight ran
    assert "tests/test_direct.py" in d.tests                           # selected by the change: kept


# ------------------------------------------------------------------------------------------------ the planted miss

def _pytest(repo: Path, tests: list[str]) -> subprocess.CompletedProcess:
    return subprocess.run([sys.executable, "-m", "pytest", "-q", "-o", "addopts=", "-p", "no:cacheprovider",
                           "-m", "not slow and not heavy", *tests], cwd=repo, capture_output=True, text=True,
                          timeout=LIMIT, env=clean_env())


def test_a_module_loaded_by_a_computed_name_is_missed_by_t1_and_caught_by_the_full_tier(repo):
    """The graph's stated blind spot, planted: T1 misses the dependent test (so the worker's commit would pass) and the
    full tier fails it (so the merge on master is refused; end to end below)."""
    (repo / "extended" / "dyn.py").write_text("def v():\n    return 2\n", encoding="utf-8")
    d = decide(repo, ["extended/dyn.py"])
    assert d.tier == "T1" and "tests/test_dyn_load.py" not in d.tests, d
    assert _pytest(repo, d.tests).returncode == 0
    full = _pytest(repo, ["tests"])
    assert full.returncode == 1 and "test_v_is_one" in full.stdout, full.stdout


def test_a_break_in_a_module_only_an_indirect_importer_tests_is_caught_by_t1(repo):
    (repo / "extended" / "deep.py").write_text("def h():\n    return 'broken'\n", encoding="utf-8")
    d = decide(repo, ["extended/deep.py"])
    assert d.tier == "T1" and "tests/test_indirect.py" in d.tests
    p = _pytest(repo, d.tests)
    assert p.returncode == 1 and "test_the_tool_says_ok" in p.stdout, p.stdout + p.stderr


# ------------------------------------------------------------------------------------------------ verdicts, base, set

def _log(path: Path, rows: list[tuple[str, str, str]]) -> Path:
    with open(path, "a", encoding="utf-8") as f:
        f.write("".join(f"{t}\t2026-12-01T00:00:00Z\t{root}\t{line}\n" for t, root, line in rows))
    return path


def test_only_full_verdicts_count_as_a_base(tmp_path):
    a, b, c, d = ("a" * 40, "b" * 40, "c" * 40, "d" * 40)
    log = _log(tmp_path / "v.log", [(a, "C:/m", "5283 passed"), (b, "C:/m", "tier=T0 base=x 40 passed"),
                                    (c, "C:/w", "tier=T1 base=x 9 passed")])
    with open(log, "a", encoding="utf-8") as f:
        f.write(f"NO VERDICT wt/x {d} at now\n{d}\t2026\tC:/m\t1 passed\ttier=T1\n")
    full = S.full_verdicts(log)
    assert set(full) == {a} and full[a] == {S._same("C:/m")}


def test_the_base_on_master_is_this_trees_and_a_workers_the_closest(tmp_path):
    r = tmp_path / "g"
    r.mkdir()
    git(r, "init", "-q", "-b", "master")
    trees = []
    for k in range(4):
        (r / f"f{k}.txt").write_text(str(k), encoding="utf-8")
        git(r, "add", "-A")
        git(r, "commit", "-q", "--no-verify", "-m", str(k))
        trees.append(git(r, "rev-parse", "HEAD^{tree}").stdout.strip())
    here = str(r)
    log = _log(tmp_path / "v.log", [(trees[0], here, "9 passed"), (trees[2], "C:/other", "9 passed")])
    assert S.pick_base(r, trees[3], "master", log, here, None) == trees[0]           # trees[2]: another work tree
    assert S.pick_base(r, trees[3], "worker", log, here, None) == trees[2]           # the closest full tree
    log2 = _log(tmp_path / "v2.log", [(trees[1], here, "tier=T0 base=x 9 passed")])
    assert S.pick_base(r, trees[3], "master", log2, here, None) is None              # a scoped verdict is no base


def test_a_records_set_is_used_only_for_its_tree_its_work_tree_on_master_and_without_a_global_read(tmp_path):
    t = "e" * 40
    d = S.sets_dir(tmp_path)
    d.mkdir()
    rec = {"tree": t, "root": "C:/m", "files": ["tests/test_a.py"], "global": None}
    (d / f"{t}.json").write_text(json.dumps(rec), encoding="utf-8")
    assert S.load_set(tmp_path, t, "master", "C:/m") == ["tests/test_a.py"]
    assert S.load_set(tmp_path, t, "master", "C:/w") is None
    assert S.load_set(tmp_path, t, "worker", "C:/w") == ["tests/test_a.py"]
    assert S.load_set(tmp_path, "f" * 40, "worker", "C:/w") is None
    (d / f"{t}.json").write_text(json.dumps(dict(rec, **{"global": ["process:1 open DECISIONS.md at x.py"]})),
                                 encoding="utf-8")
    assert S.load_set(tmp_path, t, "worker", "C:/w") is None


def test_the_records_set_takes_owners_collections_and_the_tests_reaching_a_reading_module(repo):
    hits = [
        {"owner": "tests/test_identity_tokens.py::test_the_log_has_no_broken_token", "kind": "open",
         "what": "DECISIONS.md", "where": "tests/test_identity_tokens.py"},
        {"owner": "tests/test_rows_a.py::test_a", "kind": "open", "what": "STATUS.md", "where": "extended/rowcount.py"},
        {"owner": "collect:tests/test_cfg.py", "kind": "stat", "what": "docs", "where": "-"},
        {"owner": "process:9", "kind": "stat", "what": "DECISIONS.md", "where": "-"},      # pytest's own: not global
        {"owner": "tests/tmp_elsewhere.py::t", "kind": "open", "what": "STATUS.md", "where": "-"},
    ]
    files, glob_reads = S.records_set(hits, repo)
    # test_rows_b read nothing (its value came from rowcount's cache) and is in the set by the reach
    assert set(files) == {"tests/test_identity_tokens.py", "tests/test_rows_a.py", "tests/test_rows_b.py",
                          "tests/test_cfg.py"}, files
    assert glob_reads == []
    files, glob_reads = S.records_set(hits + [{"owner": "process:9", "kind": "open", "what": "DECISIONS.md",
                                               "where": "extended/rowcount.py"}], repo)
    assert glob_reads and "rowcount" in glob_reads[0]


# ------------------------------------------------------------------------------------------------ end to end

STUB_OK = "import sys\nsys.exit(0)\n"
#: the fast-tier lock's stand-in: no lock, no memory wait -- it runs the command, copies its output to the tee, and logs
#: the command (which tier ran is read from it)
STUB_LOCK = textwrap.dedent('''\
    import os, subprocess, sys
    cmd = sys.argv[sys.argv.index("--") + 1:]
    p = subprocess.run(cmd, capture_output=True, text=True)
    out = p.stdout + p.stderr
    sys.stdout.write(out)
    tee = os.environ.get("S2X_FASTTIER_TEE")
    if tee:
        with open(tee, "a", encoding="utf-8") as f:
            f.write(out)
    log = os.environ.get("STUB_LOG")
    if log:
        with open(log, "a", encoding="utf-8") as f:
            f.write(" ".join(cmd) + "\\n")
    sys.exit(p.returncode)
    ''')


@pytest.fixture()
def hooked(tmp_path):
    """A synthetic main repository (on master) and a linked worktree (wt/x), with this tree's real pre-commit,
    commit-msg, pre-merge-commit and reference-transaction hooks, the real selector and records trace, stub vendor and
    licence checks, and a stand-in lock that runs the command it is given (the real pytest of the synthetic suite)."""
    main = build(tmp_path / "main")
    (main / "scripts" / "fasttier_select.py").write_bytes((SCRIPTS / "fasttier_select.py").read_bytes())
    sel = main / "scripts" / "fasttier_select.py"
    sel.write_text(sel.read_text(encoding="utf-8").replace("FULL_FRACTION = 0.6", "FULL_FRACTION = 1.0"),
                   encoding="utf-8", newline="\n")
    (main / "extended" / "records_trace.py").write_bytes((ROOT / "extended" / "records_trace.py").read_bytes())
    (main / "extended" / "records_trace_site").mkdir()
    (main / "extended" / "records_trace_site" / "sitecustomize.py").write_bytes(
        (ROOT / "extended" / "records_trace_site" / "sitecustomize.py").read_bytes())
    (main / "scripts" / "fasttier_lock.py").write_text(STUB_LOCK, encoding="utf-8")
    (main / "scripts" / "vendor_stage2.py").write_text(STUB_OK, encoding="utf-8")
    (main / "scripts" / "check_price_levels.py").write_text(STUB_OK, encoding="utf-8")
    (main / ".gitignore").write_text("__pycache__/\n.pytest_cache/\n", encoding="utf-8")
    git(main, "init", "-q", "-b", "master")
    git(main, "config", "core.autocrlf", "false")
    git(main, "add", "-A")
    git(main, "commit", "-q", "--no-verify", "-m", "base")
    hooks = main / ".git" / "hooks"
    for name in ("pre-commit", "commit-msg", "pre-merge-commit", "reference-transaction"):
        (hooks / name).write_bytes((SCRIPTS / name).read_bytes())
    wt = tmp_path / "wt-x"
    git(main, "worktree", "add", "-q", "-b", "wt/x", str(wt))
    env = clean_env(PYTHON=sys.executable, GIT_PUSH_ON_COMMIT="0", STUB_LOG=tmp_path / "lock.log")
    return main, wt, env, tmp_path / "lock.log"


def _commit(tree: Path, env: dict, msg: str, *args: str) -> subprocess.CompletedProcess:
    return git(tree, "commit", "-q", "-m", msg, *args, check=False, env=env)


def _verdict(main: Path, tree: str) -> list[str]:
    log = main / ".git" / "fasttier-verdicts.log"
    rows = [ln.split("\t") for ln in log.read_text(encoding="utf-8").splitlines()] if log.is_file() else []
    mine = [r for r in rows if r[0] == tree]
    return mine[-1] if mine else []


def _touch(p: Path, text: str) -> None:
    p.write_text(text, encoding="utf-8", newline="\n")


def _git_sh() -> bool:
    try:
        return subprocess.run(["git", "var", "GIT_SHELL_PATH"], capture_output=True, timeout=30).returncode == 0
    except (OSError, subprocess.SubprocessError):
        return False


needs_sh = pytest.mark.skipif(not _git_sh(), reason="git's own sh not found")


def _master_full(main: Path, env: dict) -> str:
    _touch(main / "extended" / "unrelated.py", "def u():\n    return 0  # touched\n")
    git(main, "add", "extended/unrelated.py")
    p = _commit(main, env, "a code commit on master")
    assert p.returncode == 0 and "tier T2" in p.stdout + p.stderr, p.stdout + p.stderr
    return git(main, "rev-parse", "HEAD^{tree}").stdout.strip()


def _last_run(lock_log: Path) -> str:
    return lock_log.read_text(encoding="utf-8").splitlines()[-1]


@needs_sh
def test_end_to_end_every_master_commit_is_the_untraced_full_tier_records_only_included(hooked):
    """E-329 m1: on master the selector is not run, the tier is T2 and the command is today's (no trace, no selection),
    even for a records-only commit whose base has a records set on disk."""
    main, _, env, lock_log = hooked
    base = _master_full(main, env)
    assert "fasttier-selection.txt" not in _last_run(lock_log)
    assert not (main / ".git" / "records-sets").exists() and not (main / ".git" / "records-trace").exists()
    assert not (main / ".git" / "fasttier-selector.log").exists()               # the selector never ran on master
    sets = main / ".git" / "records-sets"                                       # a records set planted for the base
    sets.mkdir()
    (sets / f"{base}.json").write_text(json.dumps({"tree": base, "root": str(main), "files": [
        "tests/test_identity_tokens.py"], "global": None}), encoding="utf-8")
    with open(main / "DECISIONS.md", "a", encoding="utf-8", newline="\n") as f:
        f.write("| E-002 | 2026-11-21 | identity: BROKEN | basis |\n")
    git(main, "add", "DECISIONS.md")
    head = git(main, "rev-parse", "HEAD").stdout.strip()
    p = _commit(main, env, "a broken record")
    out = p.stdout + p.stderr
    assert p.returncode != 0 and "tier T2" in out and "T0 off" in out and "test_the_log_has_no_broken_token" in out, out
    assert git(main, "rev-parse", "HEAD").stdout.strip() == head
    _touch(main / "DECISIONS.md", FILES["DECISIONS.md"] + "| E-002 | 2026-11-21 | a clean row | basis |\n")
    git(main, "add", "DECISIONS.md")
    p = _commit(main, env, "a clean record")
    assert p.returncode == 0 and "tier T2" in p.stdout + p.stderr, p.stdout + p.stderr
    tree = git(main, "rev-parse", "HEAD^{tree}").stdout.strip()
    v = _verdict(main, tree)
    assert v and not v[3].startswith("tier="), v                                # a full verdict
    last = _last_run(lock_log)
    assert "@" not in last and "--select" not in last and last.rstrip().endswith('-m not slow and not heavy'), last


@needs_sh
def test_end_to_end_a_worker_commit_is_t1_and_its_verdict_scoped(hooked):
    main, wt, env, lock_log = hooked
    _master_full(main, env)
    git(wt, "merge", "-q", "master", env=env)
    _touch(wt / "extended" / "core.py", "def f():\n    return 1  # a worker's change\n")
    git(wt, "add", "extended/core.py")
    p = _commit(wt, env, "a worker's change")
    assert p.returncode == 0 and "tier T1" in p.stdout + p.stderr, p.stdout + p.stderr
    tree = git(wt, "rev-parse", "HEAD^{tree}").stdout.strip()
    assert _verdict(main, tree)[3].startswith("tier=T1 base=")
    assert "fasttier-selection.txt" in _last_run(lock_log)


@needs_sh
def test_end_to_end_r3_a_selector_that_exits_non_zero_runs_the_full_tier(hooked):
    """The red team's R3: a selector printing T1 and writing a selection, then exiting 1, gets the full tier."""
    main, wt, env, lock_log = hooked
    _master_full(main, env)
    git(wt, "merge", "-q", "master", env=env)
    _touch(wt / "scripts" / "fasttier_select.py", textwrap.dedent('''\
        import sys
        out = sys.argv[sys.argv.index("--out") + 1]
        open(out, "w", encoding="utf-8").write("tests/test_direct.py\\n")
        print("T1\\na planted selector\\n-")
        sys.exit(1)
        '''))
    p = _commit(wt, env, "commit with a failing selector", "--allow-empty")
    out = p.stdout + p.stderr
    assert p.returncode == 0 and "tier T2" in out and "the selector exited 1" in out, out
    last = _last_run(lock_log)
    assert "fasttier-selection.txt" not in last and "@" not in last, last
    tree = git(wt, "write-tree").stdout.strip()
    v = _verdict(main, git(wt, "rev-parse", "HEAD^{tree}").stdout.strip())
    assert v and not v[3].startswith("tier="), (v, tree)


@needs_sh
def test_end_to_end_a_planted_miss_passes_the_workers_t1_and_is_refused_at_the_merge_on_master(hooked):
    main, wt, env, _ = hooked
    _master_full(main, env)
    git(wt, "merge", "-q", "master", env=env)                             # free on a worker branch (no hook runs)
    _touch(wt / "extended" / "dyn.py", "def v():\n    return 2\n")
    git(wt, "add", "extended/dyn.py")
    p = _commit(wt, env, "a change whose test the graph cannot see")
    out = p.stdout + p.stderr
    assert p.returncode == 0 and "tier T1" in out, out                      # the miss: T1 passes it
    tree = git(wt, "rev-parse", "HEAD^{tree}").stdout.strip()
    assert _verdict(main, tree)[3].startswith("tier=T1 ")
    head = git(main, "rev-parse", "HEAD").stdout.strip()
    p = git(main, "merge", "--no-ff", "-m", "merge wt/x", "wt/x", check=False, env=env)
    out = p.stdout + p.stderr
    assert p.returncode != 0 and "tier T2" in out and "test_v_is_one" in out, out      # caught at master
    assert git(main, "rev-parse", "HEAD").stdout.strip() == head
    git(main, "merge", "--abort", env=env)


@needs_sh
def test_end_to_end_a_clean_merge_on_master_runs_the_full_tier_and_the_next_records_commit_too(hooked):
    main, wt, env, _ = hooked
    _master_full(main, env)
    git(wt, "merge", "-q", "master", env=env)
    _touch(wt / "extended" / "core.py", "def f():\n    return 1  # a worker's change\n")
    git(wt, "add", "extended/core.py")
    p = _commit(wt, env, "a worker's change")
    assert p.returncode == 0 and "tier T1" in p.stdout + p.stderr, p.stdout + p.stderr
    p = git(main, "merge", "--no-ff", "-m", "merge wt/x", "wt/x", check=False, env=env)
    out = p.stdout + p.stderr
    assert p.returncode == 0 and "tier T2" in out, out
    merged = git(main, "rev-parse", "HEAD^{tree}").stdout.strip()
    assert len(git(main, "rev-list", "--parents", "-n", "1", "HEAD").stdout.split()) == 3   # a merge commit
    assert _verdict(main, merged) and not _verdict(main, merged)[3].startswith("tier=")
    _touch(main / "STATUS.md", "status\nafter the merge\n")
    git(main, "add", "STATUS.md")
    p = _commit(main, env, "records after the merge")
    assert p.returncode == 0 and "tier T2" in p.stdout + p.stderr, p.stdout + p.stderr


@needs_sh
def test_end_to_end_a_merge_on_a_worker_branch_runs_no_hook(hooked):
    main, wt, env, lock_log = hooked
    _master_full(main, env)
    _touch(main / "STATUS.md", "status\nmaster moved\n")
    git(main, "add", "STATUS.md")
    assert _commit(main, env, "master moves").returncode == 0
    git(wt, "merge", "-q", "--ff-only", "HEAD", env=env)
    _touch(wt / "extended" / "core.py", "def f():\n    return 1  # w\n")
    git(wt, "add", "extended/core.py")
    git(wt, "commit", "-q", "--no-verify", "-m", "w", env=env)               # a worker branch: no gate on its ref
    before = lock_log.read_text(encoding="utf-8")
    p = git(wt, "merge", "--no-ff", "-m", "merge master", "master", check=False, env=env)
    assert p.returncode == 0, p.stdout + p.stderr
    assert lock_log.read_text(encoding="utf-8") == before                    # no fast tier ran


@needs_sh
def test_end_to_end_a_merge_on_master_of_records_alone_still_runs_the_full_tier(hooked):
    """E-326: the full tier runs at every merge on master, even one that brings only records."""
    main, wt, env, _ = hooked
    _master_full(main, env)
    git(wt, "merge", "-q", "master", env=env)
    _touch(wt / "STATUS.md", "status\na worker's record\n")
    git(wt, "add", "STATUS.md")
    assert _commit(wt, env, "a worker's record").returncode == 0
    p = git(main, "merge", "--no-ff", "-m", "merge wt/x", "wt/x", check=False, env=env)
    out = p.stdout + p.stderr
    assert p.returncode == 0 and "tier T2" in out and "master: the full fast tier" in out, out


@needs_sh
def test_end_to_end_a_conflicted_merge_concluded_by_commit_on_master_runs_the_full_tier(hooked):
    """A merge with conflicts runs no pre-merge-commit; its `git commit` on master is the full tier."""
    main, wt, env, _ = hooked
    _master_full(main, env)
    git(wt, "merge", "-q", "master", env=env)
    _touch(wt / "STATUS.md", "status\nthe worker's line\n")
    git(wt, "add", "STATUS.md")
    assert _commit(wt, env, "a worker's record").returncode == 0
    _touch(main / "STATUS.md", "status\nmaster's line\n")
    git(main, "add", "STATUS.md")
    assert _commit(main, env, "master's record").returncode == 0
    p = git(main, "merge", "--no-ff", "-m", "merge wt/x", "wt/x", check=False, env=env)
    assert p.returncode != 0 and "CONFLICT" in p.stdout + p.stderr, p.stdout + p.stderr
    _touch(main / "STATUS.md", "status\nboth lines\n")
    git(main, "add", "STATUS.md")
    p = _commit(main, env, "the merge, resolved")
    out = p.stdout + p.stderr
    assert p.returncode == 0 and "tier T2" in out, out


def test_the_selector_is_t2_for_a_merge_on_master_and_for_a_conflicted_merges_commit(repo):
    """The selector's own rules (unreachable from the hook on master since E-329, kept as the study's code)."""
    assert decide(repo, ["STATUS.md"], kind="master", merging=True, records_set=["tests/test_identity_tokens.py"]
                  ).tier == "T2"


# ------------------------------------------------------------------------------------------------ this repository

def test_every_walking_source_of_this_repository_has_a_declared_scope_or_reason():
    g = S.Graph(ROOT)
    wide = {r for r, s in g.sources.items() if s.wide and not S.is_test_file(r)}
    declared = set(S.WALK_SCOPES) | set(S.WALK_UNSCOPED)
    assert wide <= declared, f"a new walk the graph cannot bound: {sorted(wide - declared)}"
    assert all((ROOT / r).is_file() for r in declared), "a stale entry"
    assert not set(S.WALK_SCOPES) & set(S.WALK_UNSCOPED)


def test_on_this_repository_the_guards_exist_and_the_selector_is_t2_for_its_own_change():
    found = set(S._expand(ROOT, S.ALWAYS))
    for p in S.ALWAYS:
        assert any(Path(f).match(p.split("/")[-1]) for f in found), f"an always-on guard is missing: {p}"
    for own in ("scripts/fasttier_select.py", "extended/records_trace.py", "scripts/reference-transaction",
                "scripts/check_verdicts.py"):
        d = S.decide([own], kind="worker", root=ROOT)
        assert d.tier == "T2" and d.reason.startswith("fallback"), (own, d)


def test_the_hook_forces_t2_on_master_and_runs_neither_selector_nor_trace_there():
    """E-329 m1, by the hook's text: the selector is skipped on master, the red team's override line follows the tier's
    case, and nothing exports the trace or calls `collect`."""
    text = (SCRIPTS / "pre-commit").read_text(encoding="utf-8")
    assert 'if [ -f scripts/fasttier_select.py ] && [ "$BRANCH" != "master" ]; then' in text
    line = 'if [ "$BRANCH" = master ]; then TIER=T2; TIER_WHY="master: the full fast tier (T0 off, E-326 adoption)"; fi'
    assert line in text and text.index("esac\n" + line) > 0
    code = [ln for ln in text.splitlines() if not ln.lstrip().startswith("#")]
    assert not any("S2X_RECORDS_TRACE" in ln or " collect " in ln for ln in code)
