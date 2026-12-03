"""Q-245 (e): `scripts/pc_chain.py`, the PC's chain of heavy runs, on a fake `run_clean.py` (never the real one, never
the lock, never a heavy job).

The fake is a real process launched by the chain exactly as the real one would be (an argument list, no shell); it
records its argv and exits as its scenario says, making the checkout and the log only when "its command ran". The
lock and memory readings, the sleep and the clock are the test's.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
SCRIPTS = ROOT / "scripts"
if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))

import pc_chain as PC  # noqa: E402

FAKE = r'''
"""A fake run_clean: records argv; exits per the scenario; makes <runs>/<name> and its log only when it "ran"."""
import json, os, sys
from pathlib import Path
d = Path(os.environ["FAKE_DIR"])
argv = sys.argv[1:]
with open(d / "calls.jsonl", "a", encoding="utf-8") as f:
    f.write(json.dumps(argv) + "\n")
name = argv[argv.index("--name") + 1]
runs = Path(os.environ["FAKE_RUNS"])
if "--remove" in argv:
    import shutil
    shutil.rmtree(runs / name, ignore_errors=True)
    raise SystemExit(0)
sc = json.loads((d / "scenario.json").read_text(encoding="utf-8"))
steps = sc.get(name, [[0, True]])
k = sum(1 for x in (d / "calls.jsonl").read_text(encoding="utf-8").splitlines()
        if json.loads(x)[json.loads(x).index("--name") + 1] == name and "--remove" not in json.loads(x)) - 1
code, ran = steps[min(k, len(steps) - 1)]
if ran:
    (runs / name).mkdir(parents=True, exist_ok=True)
    (runs / (name + ".log")).write_text("host: fake\nEXIT " + str(code) + "\n", encoding="utf-8")
print("fake run_clean", name, "exit", code)
raise SystemExit(code)
'''

COMMIT = "a73a04d9c6e7941b4c850caa616212137775a966"
SUPPLY = "15459135e8bb93aa105bf703a346931617eef35e=results/s1_range.csv"


def run(name: str, **kw) -> dict:
    d = {"name": name, "commit": COMMIT, "hours": 2, "mem_gb": 4, "task": "Q-234",
         "command": ["python", "identity/stop_column_check.py"]}
    d.update(kw)
    return d


@pytest.fixture()
def world(tmp_path, monkeypatch):
    fake = tmp_path / "fake"
    fake.mkdir()
    (fake / "run_clean.py").write_text(FAKE, encoding="utf-8")
    runs = tmp_path / "runs"
    runs.mkdir()
    monkeypatch.setenv("FAKE_DIR", str(fake))
    monkeypatch.setenv("FAKE_RUNS", str(runs))
    state = {"lock": [None], "mem": [8.0], "slept": [], "t": [0.0]}

    def pop(key):
        xs = state[key]
        return xs.pop(0) if len(xs) > 1 else xs[0]

    def sleep(s):
        state["slept"].append(s)
        state["t"][0] += s

    env = PC.Env(runs_dir=runs, run_clean=fake / "run_clean.py", python=sys.executable, cwd=tmp_path,
                 log=tmp_path / "chain.log", lock_read=lambda: pop("lock"), free_gb=lambda: pop("mem"), sleep=sleep,
                 clock=lambda: state["t"][0], poll_s=60, say_every_s=600, max_wait_s=3600)

    def scenario(sc: dict) -> None:
        (fake / "scenario.json").write_text(json.dumps(sc), encoding="utf-8")

    def calls() -> list[list[str]]:
        p = fake / "calls.jsonl"
        return [json.loads(x) for x in p.read_text(encoding="utf-8").splitlines()] if p.exists() else []

    def plan(*runs_: dict) -> list:
        p = tmp_path / "plan.json"
        p.write_text(json.dumps({"runs": list(runs_)}), encoding="utf-8")
        return PC.load_plan(p)

    scenario({})
    return {"env": env, "state": state, "scenario": scenario, "calls": calls, "plan": plan, "runs": runs,
            "tmp": tmp_path}


# ------------------------------------------------------------------------------------------------ the plan


@pytest.mark.parametrize("bad, why", [
    ({"command": "python identity/stop_column_check.py"}, "is a string"),
    ({"command": ["python", "identity/stop_column_check.py\r"]}, "carriage return"),
    ({"command": ["python", "a\nb"]}, "line feed"),
    ({"command": []}, "non-empty list"),
    ({"commit": "a73a04d\r"}, "carriage return"),
    ({"commit": "not-a-sha"}, "hex digits"),
    ({"hours": 0}, "above 0"),
    ({"mem_gb": "4"}, "above 0"),
    ({"mem_gb": True}, "above 0"),
    ({"supply": "nocommit"}, "<commit>=<path>"),
    ({"supply": [SUPPLY + "\r"]}, "carriage return"),
    ({"preflight": "yes"}, "true or false"),
    ({"shell": True}, "unknown keys"),
    ({"name": "a b"}, "letters, digits"),
    ({"name": "x-preflight"}, "letters, digits"),
])
def test_a_bad_run_refuses_the_whole_plan(world, bad, why):
    with pytest.raises(PC.PlanRefused, match=why):
        world["plan"](run("ok"), {**run("r"), **bad})


def test_missing_keys_twice_a_name_and_a_bad_file_are_refused(world, tmp_path):
    with pytest.raises(PC.PlanRefused, match="missing"):
        world["plan"]({k: v for k, v in run("r").items() if k != "task"})
    with pytest.raises(PC.PlanRefused, match="names used twice"):
        world["plan"](run("r"), run("r"))
    p = tmp_path / "bad.json"
    p.write_text('{"runs": []}', encoding="utf-8")
    with pytest.raises(PC.PlanRefused, match="at least one run"):
        PC.load_plan(p)
    p.write_text("not json", encoding="utf-8")
    with pytest.raises(PC.PlanRefused, match="not readable JSON"):
        PC.load_plan(p)


def test_a_crlf_plan_file_parses_clean(world, tmp_path):
    """E-338 (1)'s fault: a plan written with CRLF line endings. JSON's whitespace absorbs them; no argument carries
    a carriage return."""
    p = tmp_path / "crlf.json"
    p.write_bytes(json.dumps({"runs": [run("r", supply=SUPPLY)]}, indent=1).replace("\n", "\r\n").encode("utf-8"))
    (r,) = PC.load_plan(p)
    assert r.command == ("python", "identity/stop_column_check.py") and r.supply == (SUPPLY,)
    assert not any("\r" in a for a in r.argv("python", "rc.py"))


# ------------------------------------------------------------------------------------------------ the chain


def test_each_run_is_launched_by_argument_list_in_order_and_logged(world):
    """The argv run_clean receives is exactly the plan's -- an argument with spaces, quotes, a dollar sign and a
    semicolon arrives whole, nothing split or expanded (no shell)."""
    odd = 'a b "c" $HOME; echo x'
    runs = world["plan"](run("a", supply=[SUPPLY, SUPPLY.replace("s1_range", "s2")]),
                         run("b", command=["python", "-c", odd], hours=7.5, mem_gb=3))
    assert PC.run_chain(runs, world["env"]) == 0
    calls = world["calls"]()
    assert calls == [
        ["--name", "a", "--commit", COMMIT, "--hours", "2", "--mem-gb", "4", "--task", "Q-234", "--supply", SUPPLY,
         "--supply", SUPPLY.replace("s1_range", "s2"), "--", "python", "identity/stop_column_check.py"],
        ["--name", "b", "--commit", COMMIT, "--hours", "7.5", "--mem-gb", "3", "--task", "Q-234", "--",
         "python", "-c", odd]]
    log = (world["tmp"] / "chain.log").read_text(encoding="utf-8")
    for word in ("CHAIN START", "START a", "DONE a exit 0", "START b", "DONE b exit 0", "CHAIN COMPLETE",
                 "fake run_clean a exit 0"):
        assert word in log, word


def test_a_run_whose_name_exists_is_skipped(world):
    (world["runs"] / "a.log").write_text("EXIT 1\n", encoding="utf-8")       # a failed run stays on record
    (world["runs"] / "b").mkdir()
    (world["runs"] / "c.supply.json").write_text("{}", encoding="utf-8")
    assert PC.run_chain(world["plan"](run("a"), run("b"), run("c"), run("d")), world["env"]) == 0
    assert [c[1] for c in world["calls"]()] == ["d"]
    assert "SKIP a" in "\n".join(world["env"].lines)


@pytest.mark.parametrize("code", [PC.LOCK_HELD, PC.MEMORY_SHORT])
def test_exit_3_or_4_with_nothing_made_waits_and_launches_again(world, code):
    world["scenario"]({"a": [[code, False], [code, False], [0, True]]})
    assert PC.run_chain(world["plan"](run("a"), run("b")), world["env"]) == 0
    assert [c[1] for c in world["calls"]()] == ["a", "a", "a", "b"]
    assert sum("RETRY a" in x for x in world["env"].lines) == 2
    assert "DONE a exit 0" in "\n".join(world["env"].lines)


@pytest.mark.parametrize("code", [PC.LOCK_HELD, PC.MEMORY_SHORT])
def test_exit_3_or_4_after_the_command_ran_stops_the_chain(world, code):
    """The command's own exit 3 or 4 (its log exists) is a failure like any other: no relaunch."""
    world["scenario"]({"a": [[code, True], [0, True]]})
    assert PC.run_chain(world["plan"](run("a"), run("b")), world["env"]) == code
    assert [c[1] for c in world["calls"]()] == ["a"]
    assert f"FAILED a exit {code}" in "\n".join(world["env"].lines)


@pytest.mark.parametrize("code", [1, 2, 7, 9])
def test_any_other_failure_stops_the_chain(world, code):
    world["scenario"]({"a": [[code, code != 2]]})                 # 2: an argparse refusal, nothing made
    assert PC.run_chain(world["plan"](run("a"), run("b")), world["env"]) == code
    assert [c[1] for c in world["calls"]()] == ["a"]
    lines = "\n".join(world["env"].lines)
    assert "CHAIN STOPPED at a" in lines and "START b" not in lines


def test_it_waits_for_the_lock_and_the_memory_from_run_locks_readings(world):
    world["state"]["lock"] = [{"job": "h4-b-p16-p7pc"}, {"job": "h4-b-p16-p7pc"}, None]
    world["state"]["mem"] = [2.0, 3.9, 4.0]                           # the job needs 4 GB: 3.9 waits, 4.0 starts
    assert PC.run_chain(world["plan"](run("a")), world["env"]) == 0
    assert len(world["state"]["slept"]) == 4 and [c[1] for c in world["calls"]()] == ["a"]
    lines = "\n".join(world["env"].lines)
    assert "WAIT a: run.lock held by h4-b-p16-p7pc" in lines
    world["state"]["mem"] = [None, 8.0]                               # unreadable memory waits too
    assert PC.room_problem(world["env"], PC.parse_run(run("z"), 0)) == "available memory unreadable"
    assert PC.Env.__dataclass_fields__["lock_read"].default is PC.RL.read
    assert PC.Env.__dataclass_fields__["free_gb"].default is PC.RL.available_gb


def test_a_wait_past_its_bound_stops_the_chain(world):
    world["state"]["lock"] = [{"job": "forever"}]
    env, real = world["env"], world["env"].sleep

    def sleep(s):                                                    # an unbounded wait fails here instead of hanging
        if world["state"]["t"][0] > 4 * env.max_wait_s:
            raise AssertionError("the wait passed its bound and went on")
        real(s)

    env.sleep = sleep
    assert PC.run_chain(world["plan"](run("a"), run("b")), env) == PC.EXIT_WAIT
    assert world["calls"]() == [] and world["state"]["t"][0] >= 3600
    assert "WAIT OVER a" in "\n".join(world["env"].lines)


def test_retries_share_the_runs_wait_bound(world):
    world["scenario"]({"a": [[PC.LOCK_HELD, False]]})                 # refused forever, nothing made
    world["state"]["lock"] = [None, {"job": "x"}]                    # free once, then held (another taker won)
    assert PC.run_chain(world["plan"](run("a")), world["env"]) == PC.EXIT_WAIT
    assert [c[1] for c in world["calls"]()] == ["a"]


def test_a_retry_sleeps_before_relaunching_and_shares_the_wait_bound(world):
    """run_clean refuses (exit 4, nothing made) while the chain's own reading says there is room -- memory near the
    job's need, read at two instants: each relaunch comes one poll after the last, never at once, and the retries end
    at the run's wait bound (found by a mutant: the retry had neither, a hot loop of launches)."""
    world["scenario"]({"a": [[PC.MEMORY_SHORT, False]]})            # refused forever, nothing made; room always free
    env, real, launched = world["env"], world["env"].call, []

    def call(argv):                                                  # a hot loop fails here instead of hanging
        launched.append(argv)
        if len(launched) > 4 * (env.max_wait_s // env.poll_s + 1):
            raise AssertionError("relaunched with no wait between: a hot loop")
        return real(argv)

    env.call = call
    assert PC.run_chain(world["plan"](run("a"), run("b")), env) == PC.EXIT_WAIT
    n = len(world["calls"]())
    assert [c[1] for c in world["calls"]()] == ["a"] * n
    assert n == int(env.max_wait_s // env.poll_s) + 1                  # one launch a poll, up to the bound
    assert world["state"]["slept"] == [env.poll_s] * (n - 1)
    lines = "\n".join(env.lines)
    assert "WAIT OVER a" in lines and "START b" not in lines


def test_the_preflight_runs_light_first_and_gates_the_heavy_launch(world):
    runs = world["plan"](run("a", preflight=True, supply=SUPPLY), run("b"))
    assert PC.run_chain(runs, world["env"]) == 0
    calls = world["calls"]()
    assert calls[0] == ["--name", "a-preflight", "--commit", COMMIT, "--supply", SUPPLY, "--", "python",
                        "identity/stop_column_check.py", "--preflight"]
    assert "--hours" not in calls[0] and "--mem-gb" not in calls[0], "the pre-flight never takes the lock"
    assert calls[1] == ["--name", "a-preflight", "--remove"]
    assert [c[1] for c in calls[2:]] == ["a", "b"]
    assert not (world["runs"] / "a-preflight").exists() and (world["runs"] / "a-preflight.log").exists()


def test_a_failed_preflight_stops_before_the_heavy_run(world):
    world["scenario"]({"a-preflight": [[1, True]]})
    assert PC.run_chain(world["plan"](run("a", preflight=True), run("b")), world["env"]) == 1
    assert [c[1] for c in world["calls"]()] == ["a-preflight"]
    assert "its pre-flight a-preflight exit 1; the heavy run is not launched" in "\n".join(world["env"].lines)


def test_a_preflight_on_record_is_read_not_rerun(world):
    (world["runs"] / "a-preflight.log").write_text("host: x\nEXIT 0\n", encoding="utf-8")
    (world["runs"] / "b-preflight.log").write_text("host: x\nEXIT 1\n", encoding="utf-8")
    assert PC.run_chain(world["plan"](run("a", preflight=True), run("b", preflight=True)), world["env"]) == 1
    assert [c[1] for c in world["calls"]()] == ["a"]
    lines = "\n".join(world["env"].lines)
    assert "passed on record" in lines and "its pre-flight b-preflight is on record (exit 1" in lines


def test_main_refuses_a_bad_plan_and_checks_without_launching(world, tmp_path, capsys):
    p = tmp_path / "p.json"
    p.write_text(json.dumps({"runs": [run("a", command="python x.py")]}), encoding="utf-8")
    assert PC.main(["--plan", str(p), "--runs-dir", str(world["runs"])]) == PC.EXIT_PLAN
    assert "nothing launched" in capsys.readouterr().err and world["calls"]() == []
    p.write_text(json.dumps({"runs": [run("a", preflight=True)]}), encoding="utf-8")
    assert PC.main(["--plan", str(p), "--runs-dir", str(world["runs"]), "--check"]) == 0
    out = [json.loads(x) for x in capsys.readouterr().out.splitlines()]
    assert out[0]["preflight"][-1] == "--preflight" and out[1]["argv"][-2:] == ["python", "identity/stop_column_check.py"]
    assert world["calls"]() == [] and not (world["runs"] / "pc-chain.log").exists()


def test_no_shell_anywhere():
    """Every process the chain starts is `subprocess.run` with an argument list and `shell=False` written out; no
    other way to start one (read from the code's syntax tree, not its text: the docstring names `subprocess.run`)."""
    import ast

    src = (SCRIPTS / "pc_chain.py").read_text(encoding="utf-8")
    tree = ast.parse(src)
    calls = [n for n in ast.walk(tree) if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute)
             and isinstance(n.func.value, ast.Name) and n.func.value.id in ("subprocess", "os")]
    assert [c.func.attr for c in calls] == ["run", "run"], [ast.unparse(c) for c in calls]
    for c in calls:
        kw = {k.arg: k.value for k in c.keywords}
        assert isinstance(kw.get("shell"), ast.Constant) and kw["shell"].value is False, ast.unparse(c)
        assert isinstance(c.args[0], ast.Name) and c.args[0].id == "argv", ast.unparse(c)
    names = {a.name for n in ast.walk(tree) if isinstance(n, (ast.Import, ast.ImportFrom)) for a in n.names}
    assert not names & {"shlex", "pty"} and "Popen" not in src and "os.system" not in src
