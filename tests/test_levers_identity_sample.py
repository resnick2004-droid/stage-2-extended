"""Q-238b: the real-bar levers identity's sample rule (`identity/topstep_fast_levers_identity.py`), light -- the heavy
script is never run here.

- **The sample**: the year units (each search year's first session, min(YEAR, sessions left): the survey's shape,
  ending inside the history; the red team's m-1), then a unit every `journey_measures.MONTH` sessions from the first,
  each window to the history's end, `IDENTITY_SEEDS` (64, contiguous) a unit; its lane-sessions under the declared budget on the search years' sessions
  (the verified calendar's), refused above it; the indices outside every range the survey reads, a planted one refused.
- **The levers must act**: `REQUIRED` against an independent table of each variant's lever branches, every name one the
  fast path counts; `acted`, `job_holds` and `verdict` on hand-made counts; A8 `on`'s reach setting read from the space,
  its scope named (`SCOPES`, m-2); the peak memory read (`peak_mb`, m-3).
- **The mutants** (the source rewritten, the module run): a dropped required group, an idle lever counted as acted, a
  check of the first group only, a job that holds while idle, a vacuous verdict reported as holding, the first rule's
  yearly starts and one-year windows, seed indices inside the screen's range -- each killed by the checks above.
- **The pre-flight** refuses a sample over its budget within seconds (its own child, `tests/preflight_child.py budget`).
- **The synthetic reach** (slow): the identity's own body on a synthetic world under the tests' role and share-one spec
  (`tests/levers_identity_reach_child.py`): every job compares every lane, and every required group of every variant
  counts at least once under the new sample rule.
"""
from __future__ import annotations

import json
import subprocess
import sys
import time
import types
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
HERE = ROOT / "tests"
SCRIPT = ROOT / "identity" / "topstep_fast_levers_identity.py"
REACH = HERE / "levers_identity_reach_child.py"
PREFLIGHT = HERE / "preflight_child.py"

#: each variant's required groups, written from the fast path's counters (extended/topstep_fast.py's `fire` names), not
#: read from the script: the room cap in every variant, then the variant's own lever
ROOM = frozenset({"combine room capped"})
HOUSE_WITHHOLDS = frozenset({"house money withholds a purchase day", "house money withholds a rebill",
                             "house money withholds an activation"})
EXPECTED: dict[str, set] = {
    "off": {ROOM},
    "A10_stop": {ROOM, frozenset({"house money triggered"}), HOUSE_WITHHOLDS},
    "A10_zero": {ROOM, frozenset({"house money triggered"}), HOUSE_WITHHOLDS},
    "A12_1": {ROOM, frozenset({"reactivation: an eligible loss"}), frozenset({"reactivation"})},
    "A12_2": {ROOM, frozenset({"reactivation: an eligible loss"}), frozenset({"reactivation"})},
    "A3_cap": {ROOM, frozenset({"combine consistency allowance used (stop)",
                                "combine consistency allowance used (no trade)"})},
    "A8_on": {ROOM, frozenset({"purchase while a pass waits"})},
    "A5_consistency": {ROOM, frozenset({"funded payout"})},
}
#: each variant's own lever and its value (A8 `on` with its reach setting: A6 at its least)
LEVER: dict[str, dict] = {"off": {}, "A10_stop": {"A10": "house_stop"}, "A10_zero": {"A10": "house_zero"},
                          "A12_1": {"A12": 1}, "A12_2": {"A12": 2}, "A3_cap": {"A3": "cap"},
                          "A8_on": {"A8": "on", "A6": "least"}, "A5_consistency": {"A5": "consistency"}}


def load(src: str | None = None, name: str = "q238b_levers_identity"):
    """The identity module, from its file or from `src` (a mutant of it), never run as main."""
    text = SCRIPT.read_text(encoding="utf-8") if src is None else src
    m = types.ModuleType(name)
    m.__file__ = str(SCRIPT)
    exec(compile(text, str(SCRIPT), "exec"), m.__dict__)
    return m


class Dim:
    def __init__(self, kind, lo):
        self.kind, self.lo = kind, lo


class FakeSpace:
    """A space's `dim` only: A6 an integer lever from 1, S2 a real one, A8 a categorical."""

    def dim(self, name):
        from extended import search_space as SS

        return {"A6": Dim(SS.INT, 1.0), "S2": Dim(SS.REAL, 1.0), "A8": Dim(SS.CAT, None)}[name]


def refuses(fn, exc) -> bool:
    """Whether `fn()` raises `exc` (an AssertionError of the caller's when it does not: a mutant is killed by the
    checks' own assertion, never by pytest's outcome)."""
    try:
        fn()
    except exc:
        return True
    return False


def checks(m) -> None:
    """Every light assertion on the module `m` (an AssertionError on the first that fails)."""
    from extended import journey_measures as JM
    from extended import search_space as SS
    from extended import survey_seeds as SVS

    # the seeds: 64 contiguous indices, outside every survey range (the screen's widest included)
    seeds = tuple(m.IDENTITY_SEEDS)
    assert len(seeds) == 64 and all(b - a == 1 for a, b in zip(seeds, seeds[1:])), seeds
    ranges = dict(SVS.INDEX_RANGES)
    scr = SVS.screen_range(int(SVS.SCREEN_SEED_COUNT[1]))
    ranges["screen"] = (min(scr), max(scr))
    assert all(not (lo <= c <= hi) for c in seeds for lo, hi in ranges.values()), "a seed index in a survey range"
    try:
        m.check_seeds()
    except SystemExit as e:
        raise AssertionError(f"check_seeds refused the declared indices: {e}") from None

    # the sample rule (m-1): the year units first -- each year's first session, min(YEAR, left) -- then a unit every
    # MONTH sessions from the first to the history's end; a window under two sessions dropped
    k, y = int(JM.MONTH), int(JM.YEAR)
    assert m.stride() == k and m.year_window() == y
    cal = m.search_days()
    assert cal[0] == "2020-01-02" and cal[-1] == m.LAST and len(set(c[:4] for c in cal)) == 4
    toy = [f"2021-12-{d:02d}" for d in range(1, 31)] + [f"2022-01-{d:02d}" for d in range(3, 7)]   # a year turn
    for days in [cal[:n] for n in (0, 1, 2, 3, k - 1, k, k + 1, k + 2, 250, 260, 400, len(cal))] + [toy, toy[:31]]:
        n = len(days)
        units = m.sample_units(days)
        firsts = [i for i in range(n) if i == 0 or days[i][:4] != days[i - 1][:4]]
        years = [(s, min(y, n - s)) for s in firsts if n - s >= 2]
        months = [(s, n - s) for s in range(n) if s % k == 0 and n - s >= 2]
        assert [(s, h) for s, _, h in units] == years + months, (n, [(s, h) for s, _, h in units])
        assert all(tuple(sd) == seeds for _, sd, _ in units), n
        assert m.lane_sessions(units) == 64 * sum(h for _, h in years + months), n
    units = m.sample_units(cal)
    n = len(cal)
    yu = units[:4]
    assert [s for s, _, _ in yu] == [min(i for i, c in enumerate(cal) if c[:4] == str(yr)) for yr in range(2020, 2024)]
    # the survey's shape is compared: year windows that end inside the history, beside the monthly ones to its end
    assert sum(1 for s, _, h in yu if s + h < n) >= 3 and all(h == y for _, _, h in yu[:3]), yu
    assert all(s + h == n for s, _, h in units[4:]) and len(units) == 4 + len(range(0, n - 1, k)), len(units)
    ls = m.check_budget(cal)
    assert ls == m.lane_sessions(units) <= m.MAX_LANE_SESSIONS, (ls, m.MAX_LANE_SESSIONS)
    # the widening: at least a hundredfold the first rule's lane-sessions (four year-first units of 16 indices, a year)
    assert ls >= 100 * (4 * 16 * y), ls
    keep = m.MAX_LANE_SESSIONS
    try:                                             # the budget refuses a sample one lane-session over it
        m.MAX_LANE_SESSIONS = ls - 1
        assert refuses(lambda: m.check_budget(cal), SystemExit), "the budget let a sample over it through"
        m.MAX_LANE_SESSIONS = ls
        assert m.check_budget(cal) == ls
    finally:
        m.MAX_LANE_SESSIONS = keep

    # the levers must act: REQUIRED is the independent table, each name a branch the fast path counts
    assert set(m.REQUIRED) == set(m.VARIANTS) == set(EXPECTED), sorted(m.REQUIRED)
    for name, groups in m.REQUIRED.items():
        assert {frozenset(g) for g in groups} == EXPECTED[name] and len(groups) == len(EXPECTED[name]), name
    fast = (ROOT / "extended" / "topstep_fast.py").read_text(encoding="utf-8")
    for g in {b for gs in EXPECTED.values() for gr in gs for b in gr}:
        assert f'fire("{g}"' in fast or g.replace("combine ", "{kind} ") in fast, f"no fast-path counter {g!r}"
    assert {n_: dict(v) for n_, v in m.VARIANTS.items()} == {n_: dict(v) for n_, v in LEVER.items()}
    assert m.LEAST == "least" and m.resolve(FakeSpace(), m.VARIANTS["A8_on"]) == {"A8": "on", "A6": 1}
    assert m.resolve(FakeSpace(), {"S2": m.LEAST}) == {"S2": 1.0}
    assert refuses(lambda: m.resolve(FakeSpace(), {"A8": m.LEAST}), ValueError)
    assert set(m.STRESS) <= set(m.VARIANTS)
    # m-2: the A8 variant's scope named; m-3: the peak reads a number on this platform
    assert m.SCOPES == {"A8_on": "A8 on at A6's least"}, m.SCOPES
    pk = m.peak_mb()
    assert isinstance(pk, float) and (pk > 0 or sys.platform not in ("win32", "darwin", "linux")), pk
    assert SS.INT  # the space's kinds load

    # acted: every group idle on no counts; each group cleared only by a count above zero
    for name, groups in EXPECTED.items():
        assert len(m.acted(name, {})) == len(groups), name
        zero = {b: 0 for g in groups for b in g}
        assert len(m.acted(name, zero)) == len(groups), name
        every = {b: 1 for g in groups for b in g}
        assert m.acted(name, every) == [], name
        for g in groups:                             # one group idle, the rest counted: exactly that group reported
            some = {b: 1 for h in groups if h != g for b in h}
            assert m.acted(name, some) == [" or ".join(t for t in next(x for x in m.REQUIRED[name]
                                                                         if frozenset(x) == g))], (name, g)
    # one branch of a group is enough
    assert m.acted("A10_stop", {"combine room capped": 1, "house money triggered": 2,
                                "house money withholds a rebill": 1}) == []

    # a job holds only when every lane was compared, a lane ran, and no group is idle; the verdict over the jobs
    assert m.job_holds(64, 64, []) is True
    assert not m.job_holds(64, 64, ["funded payout"]) and not m.job_holds(63, 64, []) and not m.job_holds(0, 0, [])
    ok = {"variant": "off", "holds": True, "vacuous": [], "differing_lanes": 0}
    idle = {"variant": "A5_consistency", "holds": False, "vacuous": ["funded payout"], "differing_lanes": 0}
    bad = {"variant": "A12_1", "holds": False, "vacuous": [], "differing_lanes": 1, "refused": "differs from TB"}
    assert m.verdict([ok, dict(ok, variant="A3_cap")]) == (True, "HOLDS", [])
    assert m.verdict([ok, idle]) == (False, "VACUOUS", ["A5_consistency"])
    assert m.verdict([ok, idle, bad])[:2] == (False, "DIFFERS")
    assert m.verdict([])[0] is False


def test_the_sample_rule_and_the_levers_checks_hold():
    checks(load())


def test_check_seeds_refuses_an_index_in_any_survey_range():
    """The run-time guard itself (a positive control): an index planted in the deciding, the re-read or the screen's
    widest range is refused by `check_seeds`, naming that range."""
    from extended import survey_seeds as SVS

    scr = SVS.screen_range(int(SVS.SCREEN_SEED_COUNT[1]))
    for name, c in (("deciding", SVS.INDEX_RANGES["deciding"][0]), ("reread", SVS.INDEX_RANGES["reread"][1]),
                    ("screen", max(scr))):
        m = load()
        m.IDENTITY_SEEDS = tuple(m.IDENTITY_SEEDS[1:]) + (c,)
        try:
            m.check_seeds()
        except SystemExit as e:
            assert f"the survey's {name} range" in str(e), (name, str(e))
        else:
            raise AssertionError(f"check_seeds let index {c} of the {name} range through")


#: (label, old text, new text): each a defect the checks must kill
MUTANTS = (
    ("a required group dropped", '"A10_stop": (("combine room capped",), ("house money triggered",),',
     '"A10_stop": (("combine room capped",),'),
    ("an idle lever counted as acted", "int(branches.get(b, 0)) > 0", "int(branches.get(b, 0)) >= 0"),
    ("only the first group checked", "for g in REQUIRED[name] if not", "for g in REQUIRED[name][:1] if not"),
    ("a job holds while idle", "and int(lanes) > 0 and not idle", "and int(lanes) > 0"),
    ("a vacuous verdict reported as holding", 'all(r.get("holds") for r in results)',
     'all(r.get("holds") or r.get("vacuous") for r in results)'),
    ("the first rule's yearly starts", "for s in range(0, n, k)", "for s in range(0, n, 12 * k)"),
    ("the first rule's one-year windows", "(s, tuple(IDENTITY_SEEDS), n - s)", "(s, tuple(IDENTITY_SEEDS), min(n - s, 252))"),
    ("seed indices inside the screen's range", "IDENTITY_SEEDS = tuple(range(900, 964))",
     "IDENTITY_SEEDS = tuple(range(100, 164))"),
    ("the first rule's sixteen indices", "IDENTITY_SEEDS = tuple(range(900, 964))",
     "IDENTITY_SEEDS = tuple(range(900, 916))"),
    ("A8's reach setting dropped", '"A8_on": {"A8": "on", "A6": LEAST}', '"A8_on": {"A8": "on"}'),
    ("the budget never refuses", "if ls > MAX_LANE_SESSIONS:", "if ls > 10 * MAX_LANE_SESSIONS:"),
    ("the year units dropped (m-1)", "return years + months", "return months"),
    ("the year units' windows to the end (m-1)", "min(y, n - s)) for s in firsts", "n - s) for s in firsts"),
    ("the A8 scope dropped (m-2)", "SCOPES: dict[str, str] = {\"A8_on\": \"A8 on at A6's least\"}",
     "SCOPES: dict[str, str] = {}"),
)


@pytest.mark.parametrize("label,old,new", MUTANTS, ids=[m[0] for m in MUTANTS])
def test_each_mutant_is_killed(label, old, new):
    src = SCRIPT.read_text(encoding="utf-8")
    assert src.count(old) >= 1, f"the mutant's text is gone from the script: {old!r}"
    mutant = load(src.replace(old, new, 1), name="q238b_mutant")
    with pytest.raises(AssertionError):
        checks(mutant)


def test_the_preflight_refuses_a_sample_over_its_budget_within_seconds():
    """`tests/preflight_child.py budget levers`: S1 stood in, the inputs present, the budget planted below the sample:
    the pre-flight names the sample, `--preflight` and a run each exit 1 before any stub (97), within seconds."""
    t = time.perf_counter()
    r = subprocess.run([sys.executable, str(PREFLIGHT), "budget", "levers"], cwd=ROOT, capture_output=True, text=True,
                       timeout=600)
    wall = time.perf_counter() - t
    assert r.returncode == 0, r.stderr[-2000:]
    out = json.loads(r.stdout.strip().splitlines()[-1])
    pf = out["pf"]
    assert pf["holds"] is False and any(w.startswith("REFUSED: the sample: SystemExit: REFUSED: the sample on")
                                        for w in pf["why"]), pf
    assert out["preflight_exit"] == 1 and out["run_exit"] == 1, out
    assert out["main_s"] < 20.0 and out["child_s"] < 90.0 and wall < 120.0, (out, wall)


@pytest.mark.slow
def test_every_required_group_counts_on_a_synthetic_world_under_the_sample_rule():
    """The identity's own body (its space, base point, variants and `run_variant` on `sample_units`) on a synthetic
    world, the tests' role and share-one spec: every job compares every lane with F-13's replay, and every required
    group of every variant x arm counts at least once (no job vacuous); the verdict HOLDS."""
    r = subprocess.run([sys.executable, str(REACH), "numba"], cwd=ROOT, capture_output=True, text=True, timeout=1500)
    assert r.returncode == 0, r.stderr[-3000:]
    out = json.loads(r.stdout.strip().splitlines()[-1])
    m = load()
    jobs = out["jobs"]
    want = {(v, a) for v in m.VARIANTS for a in (("off", "worse_1", "missed_0.1") if v in m.STRESS else ("off",))}
    assert {(j["variant"], j["arm"]) for j in jobs} == want and len(jobs) == len(want)
    for j in jobs:
        assert "refused" not in j, j
        assert j["lanes"] == j["compared_lanes"] == out["units"] * len(m.IDENTITY_SEEDS) > 0, j
        assert j["vacuous"] == [] and j["holds"] is True, j
        for g in m.REQUIRED[j["variant"]]:
            assert any(j["lever_counts"][b] > 0 for b in g), (j["variant"], j["arm"], g)
    assert out["verdict"] == "HOLDS" and out["holds"] is True and out["vacuous"] == []
    assert out["a8_seats"] == out["least_seats"]
    # m-2: the A8 variant's line names its scope, and only its; m-3: every job prints its seconds and peak memory
    for j in jobs:
        assert j.get("scope") == m.SCOPES.get(j["variant"]), j
        assert j["seconds"] > 0 and j["peak_mb"] > 0, j
    assert out["scopes"] == {"A8_on": "A8 on at A6's least"}, out["scopes"]
