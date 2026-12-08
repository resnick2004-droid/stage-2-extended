"""Q-04: this repository's results writer (`extended/results.py`) over the vendored `propedge.reporting.results`.

Each check runs in a child process (CLAUDE.md: anything that imports the vendored engine runs in its own process --
the vendored `sha256_of` puts `vendor/stage2/scripts` on `sys.path`, whose `run_clean.py` and `status.py` would shadow
this repository's). Every write goes to a temporary folder or is refused before it writes.
"""
from __future__ import annotations

import json
import os
import re
import subprocess
import sys
import textwrap
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PRELUDE = f"""
import json, os, sys
from pathlib import Path
sys.path.insert(0, {str(ROOT)!r})
"""


def child(code: str, tmp: Path, env: dict[str, str] | None = None, drop: tuple[str, ...] = ()) -> dict:
    """Run `code` in its own interpreter (cwd this tree); it prints one JSON object last."""
    e = {k: v for k, v in os.environ.items() if k not in ("S2X_CLEAN_RUN", *drop)}
    e.update(env or {})
    e["S2X_TMP"] = str(tmp)
    r = subprocess.run([sys.executable, "-c", PRELUDE + textwrap.dedent(code)], cwd=ROOT, capture_output=True,
                       text=True, timeout=300, env=e)
    assert r.returncode == 0, r.stdout[-3000:] + r.stderr[-3000:]
    return json.loads(r.stdout.strip().splitlines()[-1])


def head() -> str:
    return subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT, capture_output=True, text=True,
                          check=True).stdout.strip()


def test_importing_the_package_leaves_sys_path_alone(tmp_path):
    out = child("""
        before = list(sys.path)
        import extended
        same = sys.path == before
        root = extended.use_vendored_stage2()
        print(json.dumps({"same": same, "vendor": str(root), "path0": sys.path[0], "path1": sys.path[1],
                          "blas": os.environ.get("OPENBLAS_NUM_THREADS"), "omp": os.environ.get("OMP_NUM_THREADS"),
                          "results": str(extended.RESULTS_DIR), "root": str(extended.ROOT)}))
    """, tmp_path, drop=("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"))
    assert out["same"], "importing extended must not touch sys.path (the vendored path is put on only by the function)"
    assert Path(out["vendor"]) == ROOT / "vendor" / "stage2"
    assert Path(out["path0"]) == ROOT / "vendor" / "stage2" / "scripts" and Path(out["path1"]) == ROOT / "vendor" / "stage2"
    assert out["blas"] == "1" and out["omp"] == "1", "one BLAS thread"
    assert Path(out["results"]) == ROOT / "results" and Path(out["root"]) == ROOT


def test_write_read_verify_list_in_a_temporary_folder(tmp_path):
    out = child("""
        import pandas as pd
        import extended.results as X
        d = Path(os.environ["S2X_TMP"]) / "res"
        df = pd.DataFrame({"a": [1, 2], "b": [0.5, 1.25], "t": ["x", "y y"]})
        csv, man = X.write_result(df, "t_one", script="tests/test_extended_results.py", seed=1, parameters={"k": 1},
                                  results_dir=d)
        m = json.loads(Path(man).read_text(encoding="utf-8"))
        back = X.read_result(csv)
        text = X.read_result(csv, text=True)
        ok, msg = X.verify_result(csv)
        listed = X.list_results(d)
        Path(csv).write_text("a,b,t\\n9,9,z\\n", encoding="utf-8")
        ok2, _ = X.verify_result(csv)
        try:
            X.read_result(csv)
            raised = False
        except ValueError:
            raised = True
        print(json.dumps({"commit": m["git_commit"], "seed": m["seed"], "rows": m["rows"], "ok": ok,
                          "back": back.to_dict("list"), "text_t": list(text["t"]), "text_a": list(text["a"]),
                          "listed": [(r["file"], r["verified"]) for r in listed], "ok_after_edit": ok2,
                          "raised": raised, "clean_run": (m.get("provenance") or {}).get("clean_run")}))
    """, tmp_path)
    assert out["commit"].split("-")[0] == head(), "the manifest records this repository's commit (repo=ROOT)"
    assert out["seed"] == 1 and out["rows"] == 2 and out["ok"]
    assert out["back"] == {"a": [1, 2], "b": [0.5, 1.25], "t": ["x", "y y"]}
    assert out["text_a"] == ["1", "2"] and out["text_t"] == ["x", "y y"]
    assert out["listed"] == [["t_one.csv", True]]
    assert not out["ok_after_edit"] and out["raised"], "an edited result fails its manifest and is not read"
    assert out["clean_run"] is None, "a write outside results/ is not stamped as a clean run"


def test_results_dir_refused_outside_a_clean_run(tmp_path):
    out = child("""
        import pandas as pd
        import extended.results as X
        df = pd.DataFrame({"a": [1]})
        got = {}
        for label, d in (("default", None), ("explicit", X.RESULTS_DIR), ("below", X.RESULTS_DIR / "sub")):
            try:
                X.write_result(df, "t_refused_q04", script="t", seed=1, parameters={}, results_dir=d)
                got[label] = "written"
            except X.CleanRunRequired as e:
                got[label] = "refused: " + str(e)[:200]
        exists = (X.RESULTS_DIR / "t_refused_q04.csv").exists() or (X.RESULTS_DIR / "sub").exists()
        print(json.dumps({"got": got, "exists": exists}))
    """, tmp_path)
    assert all(v.startswith("refused") for v in out["got"].values()), out
    assert not out["exists"], "a refused write leaves nothing behind"


def test_marker_alone_is_not_a_clean_run(tmp_path):
    """The marker names the tree, but the tree is not the checkout run_clean.py made under the runs folder: refused.

    Q-266 (E-376 (3)): the condition is built, never assumed of this tree -- run from a clean checkout (the parity
    route, on both machines) this tree IS `RUNS_DIR/<its name>`, and the earlier form, the marker set to this tree's
    own name, wrote `results/t_marker_q04.csv` into it. Here the writer's tree is a synthetic one under `tmp_path`,
    outside a synthetic runs folder; the positive control is the same marker on a tree at the runs folder's `<name>`,
    which writes (into `tmp_path`). This tree's `results/` is never the target."""
    real = ROOT / "results" / "t_marker_q04.csv"
    had = real.exists()
    out = child("""
        import pandas as pd
        import extended.results as X
        tmp = Path(os.environ["S2X_TMP"])
        name = os.environ["S2X_CLEAN_RUN"]
        X.RUNS_DIR = tmp / "runs"
        got = {}
        for label, tree in (("elsewhere", tmp / "elsewhere" / name), ("at_runs", tmp / "runs" / name)):
            X.ROOT, X.RESULTS_DIR = tree, tree / "results"
            tree.mkdir(parents=True)
            try:
                csv, _ = X.write_result(pd.DataFrame({"a": [1]}), "t_marker_q04", script="t", seed=1, parameters={})
                got[label] = {"got": "written", "csv": str(csv)}
            except X.CleanRunRequired as e:
                got[label] = {"got": "refused", "why": str(e)}
            res = tree / "results"
            got[label]["files"] = sorted(p.name for p in res.glob("*")) if res.is_dir() else []
        print(json.dumps(got))
    """, tmp_path, env={"S2X_CLEAN_RUN": "q04-marker"})
    assert out["elsewhere"]["got"] == "refused", out
    assert "not the clean checkout" in out["elsewhere"]["why"] and out["elsewhere"]["files"] == [], out
    # the positive control: the same marker at the runs folder's <name> is a clean run, and writes there
    assert out["at_runs"]["got"] == "written", out
    assert Path(out["at_runs"]["csv"]) == tmp_path / "runs" / "q04-marker" / "results" / "t_marker_q04.csv"
    assert real.exists() == had, "this tree's results/ is never written by this test"


#: a clean-run marker set to this tree's own name on one line (Q-266): from a clean checkout that is a clean run
_OWN_NAME_MARKER = re.compile(r"(?:S2X_CLEAN_RUN|CLEAN_RUN_ENV).{0,60}\b(?:ROOT|REPO)\.name\b")


def test_no_test_names_this_tree_as_its_clean_run():
    """Q-266 (E-376 (3)): a test that sets the clean-run marker to this tree's own name turns a run from a clean
    checkout -- where the tree IS `RUNS_DIR/<its name>` -- into a clean run that writes into its `results/`. No test
    file does; planted lines are found (the positive control)."""
    marker = "S2X_CLEAN" + "_RUN"
    for planted in (f'env={{"{marker}": ROOT.name}}', f"monkeypatch.setenv({marker!r}, REPO.name)",
                    "monkeypatch.setenv(CLEAN_RUN" + "_ENV, ROOT.name)"):
        assert _OWN_NAME_MARKER.search(planted), planted
    assert not _OWN_NAME_MARKER.search(f'env={{"{marker}": "q04-marker"}}')
    found = [f"{p.name}:{i}: {line.strip()}" for p in sorted((ROOT / "tests").glob("*.py"))
             for i, line in enumerate(p.read_text(encoding="utf-8", errors="replace").splitlines(), 1)
             if _OWN_NAME_MARKER.search(line)]
    assert found == [], found


def test_another_trees_results_refused(tmp_path):
    tree = tmp_path / "tree"
    (tree / "results").mkdir(parents=True)
    (tree / ".git").write_text("gitdir: elsewhere\n", encoding="utf-8")
    (tree / "pyproject.toml").write_text('[project]\nname = "stage2-extended"\n', encoding="utf-8")
    out = child("""
        import pandas as pd
        import extended.results as X
        d = Path(os.environ["S2X_TMP"]) / "tree" / "results"
        try:
            X.write_result(pd.DataFrame({"a": [1]}), "t_other", script="t", seed=1, parameters={}, results_dir=d)
            print(json.dumps({"got": "written"}))
        except X.CleanRunRequired as e:
            print(json.dumps({"got": "refused"}))
    """, tmp_path, env={"S2X_CLEAN_RUN": "anything"})
    assert out["got"] == "refused"
    assert not (tree / "results" / "t_other.csv").exists()


def test_clean_run_writes_and_never_overwrites(tmp_path):
    # a simulated clean checkout: ROOT is <runs>/<name>, the marker names it
    out = child("""
        import pandas as pd
        import extended.results as X
        runs = Path(os.environ["S2X_TMP"]) / "runs"
        X.RUNS_DIR = runs
        X.ROOT = runs / "q04-sim"
        X.RESULTS_DIR = X.ROOT / "results"
        X.ROOT.mkdir(parents=True)
        df = pd.DataFrame({"a": [1, 2]})
        csv, man = X.write_result(df, "t_clean", script="t", seed=3, parameters={"p": 1})
        m = json.loads(Path(man).read_text(encoding="utf-8"))
        try:
            X.write_result(df, "t_clean", script="t", seed=3, parameters={"p": 1})
            again = "written"
        except X.ResultExists:
            again = "refused"
        print(json.dumps({"csv": str(csv), "prov": m.get("provenance"), "again": again}))
    """, tmp_path, env={"S2X_CLEAN_RUN": "q04-sim"})
    assert Path(out["csv"]) == tmp_path / "runs" / "q04-sim" / "results" / "t_clean.csv"
    assert out["prov"]["clean_run"]["name"] == "q04-sim"
    assert out["again"] == "refused", "a result file is never overwritten (DIRECTIVE Part 1)"


# ------------------------------------------------------------------------------------------------ Q-97: the ledger
#
# A clean run that reads through `extended.reader` appends its read's line to `results/read_ledger.jsonl` in its own
# checkout, before it writes any result; the vendored writer would count that as an uncommitted change and stamp the
# manifest `-dirty`. Inside a clean run the writer records the ledger as the run's own write (D-207's `note_written`)
# only when it differs from HEAD's copy by appended lines alone, each a ledger record -- any other change still marks
# the manifest. Each case is a simulated clean checkout: a temporary git repository at <runs>/<name>.

LEDGER_KEYS = ("ledger", "when", "who", "what", "dates", "declaration", "purpose", "repeat")


def _record(i: int) -> str:
    rec = {k: None for k in LEDGER_KEYS}
    rec.update({"ledger": 1, "when": f"2026-11-16T10:00:{i:02d}+00:00", "purpose": "registered_design",
                "who": {"run_id": f"sim@{i}"}, "declaration": {"ref": "E-035"}})
    return json.dumps(rec, sort_keys=True, separators=(",", ":"))


def _git(repo: Path, *a: str) -> str:
    r = subprocess.run(["git", *a], cwd=repo, capture_output=True, text=True)
    assert r.returncode == 0, r.stderr
    return r.stdout.strip()


def _checkout(runs: Path, name: str, committed: list[str] | None) -> Path:
    """A committed tree like a clean run's: the ledger's LF rule, a code file, and the ledger (or none)."""
    wt = runs / name
    (wt / "results").mkdir(parents=True)
    _git(wt, "init", "-q")
    _git(wt, "config", "user.email", "t@example.invalid")
    _git(wt, "config", "user.name", "t")
    (wt / ".gitattributes").write_bytes(b"* text=auto\nresults/read_ledger.jsonl text eol=lf\nresults/*.csv -text\n")
    (wt / "code.py").write_bytes(b"x = 1\n")
    if committed is not None:
        (wt / "results" / "read_ledger.jsonl").write_bytes("".join(f"{x}\n" for x in committed).encode())
    _git(wt, "add", "-A")
    _git(wt, "commit", "-q", "-m", "base")
    return wt


def test_a_clean_runs_own_ledger_appends_do_not_dirty_its_manifests(tmp_path):
    runs = tmp_path / "runs"
    a, b, c = _record(1), _record(2), _record(3)
    cases = {
        # name: (the committed ledger, the ledger the run leaves (bytes; None = none), another file changed, clean?)
        "unchanged": ([a], f"{a}\n".encode(), False, True),
        "appended": ([a], f"{a}\n{b}\n{c}\n".encode(), False, True),
        "created": (None, f"{b}\n".encode(), False, True),               # Q-55's case: no ledger at the run's commit
        "no_ledger": (None, None, False, True),
        "edited": ([a, b], f"{a}\n{b.replace('10:00:02', '10:00:09')}\n{c}\n".encode(), False, False),
        "removed": ([a, b], f"{a}\n{c}\n".encode(), False, False),
        "emptied": ([a], b"", False, False),
        "deleted": ([a], None, False, False),
        "reordered": ([a, b], f"{b}\n{a}\n".encode(), False, False),
        "not_json": ([a], f"{a}\nnot a record\n".encode(), False, False),
        "not_a_record": ([a], f"{a}\n" + json.dumps({"ledger": 1}) + "\n", False, False),
        "blank_line": ([a], f"{a}\n\n{b}\n".encode(), False, False),
        "cut": ([a], f"{a}\n{b}".encode(), False, False),
        "other_file": ([a], f"{a}\n{b}\n".encode(), True, False),
    }
    for name, (committed, now, other, _) in cases.items():
        wt = _checkout(runs, name, committed)
        led = wt / "results" / "read_ledger.jsonl"
        if now is None:
            if led.exists():
                led.unlink()
        else:
            led.write_bytes(now if isinstance(now, bytes) else now.encode())
        if other:
            (wt / "code.py").write_bytes(b"x = 2\n")
    out = child("""
        import pandas as pd
        import extended.results as X
        runs = Path(os.environ["S2X_TMP"]) / "runs"
        X.RUNS_DIR = runs
        got = {}
        for wt in sorted(runs.iterdir()):
            os.environ["S2X_CLEAN_RUN"] = wt.name
            X.ROOT, X.RESULTS_DIR = wt, wt / "results"
            csv, man = X.write_result(pd.DataFrame({"a": [1]}), "t_ledger", script="t", seed=1, parameters={})
            m = json.loads(Path(man).read_text(encoding="utf-8"))
            head = __import__("subprocess").run(["git", "rev-parse", "HEAD"], cwd=wt, capture_output=True,
                                                text=True).stdout.strip()
            got[wt.name] = {"commit": m["git_commit"], "head": head, "ledger": m["provenance"].get("read_ledger")}
        print(json.dumps(got))
    """, tmp_path)
    for name, (_, _, _, clean) in cases.items():
        g = out[name]
        assert g["commit"].startswith(g["head"]), (name, g)
        assert g["commit"].endswith("-dirty") is (not clean), (name, g)
        assert g["ledger"], name                                         # the manifest says what the writer saw
    assert "2 line(s) appended" in out["appended"]["ledger"] and "1 line(s) appended" in out["created"]["ledger"]
    for name in ("edited", "removed", "reordered", "not_json", "not_a_record", "blank_line", "cut", "emptied",
                 "deleted"):
        assert "-dirty" in out[name]["ledger"], (name, out[name]["ledger"])


def test_a_ledger_noted_then_edited_marks_the_next_manifest(tmp_path):
    runs = tmp_path / "runs"
    a, b = _record(1), _record(2)
    wt = _checkout(runs, "later", [a])
    (wt / "results" / "read_ledger.jsonl").write_bytes(f"{a}\n{b}\n".encode())
    out = child("""
        import pandas as pd
        import extended.results as X
        runs = Path(os.environ["S2X_TMP"]) / "runs"
        X.RUNS_DIR, X.ROOT = runs, runs / "later"
        X.RESULTS_DIR = X.ROOT / "results"
        _, m1 = X.write_result(pd.DataFrame({"a": [1]}), "t_one", script="t", seed=1, parameters={})
        led = X.ROOT / "results" / "read_ledger.jsonl"
        led.write_bytes(led.read_bytes().replace(b"10:00:01", b"10:00:07"))      # an earlier line edited afterwards
        _, m2 = X.write_result(pd.DataFrame({"a": [2]}), "t_two", script="t", seed=1, parameters={})
        print(json.dumps({k: json.loads(Path(m).read_text(encoding="utf-8"))["git_commit"]
                          for k, m in (("first", m1), ("second", m2))}))
    """, tmp_path, env={"S2X_CLEAN_RUN": "later"})
    assert not out["first"].endswith("-dirty")
    assert out["second"].endswith("-dirty"), "a ledger recorded as the run's write is unrecorded once it is edited"
