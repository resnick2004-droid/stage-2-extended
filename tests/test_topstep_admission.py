"""Q-237 step (b) (E-319 (2)(b), E-320 (3)): the vectorised Topstep path's admission checks on synthetic Topstep jobs
(`tests/topstep_admission_checks.py`, its own process: both paths import the vendored engine). No bar, no result.

- **Coverage**: every option of TB's call, the vendored `SharedDayDraws` and `simulate_lockstep_path`, the protocol,
  its params, the legs' policies, the sizing rule, the rules, the conduct model, the risk policy's leaves, the arms and
  the trades' facts is a row of `extended/topstep_coverage.py` (implemented, inert, supplied or refused); each refused
  option refuses by name, and an option in no row refuses; the options at their inert values run.
- **The real jobs' options (E-323 F-1)**: the four registered jobs' own option sets, built without bars as their
  builders build them (`scripts/topstep_fast_identity.py`'s `job_options` and `preflight`), each a row and each admitted
  under H4-B's race arms -- the cross-account rule, the holding, the same-evening seat, the inputs to the cent and the
  room cap among them -- and the pre-flight refuses them by name under the table as it stood at 8f670fd (its positive
  control: the failed run's refusal, found before any build).
- **Branch fixtures** (`tests/topstep_fast_fixture.py`'s `BRANCH_FIXTURES`): each equals TB lane for lane at tolerance
  zero, its declared branches fire on TB's side, and every compared branch count (`TB_EQUAL`: TB's records, its race
  log and its draws' reports against the fast path's own counters) is equal.
- **Logic mutants** (`topstep_fast.LOGIC_MUTANTS`): each changes some lane against TB on its fixtures, with no
  exception -- killed by the identity, not by a crash.
- **Option mutants** (E-323 B-2, `topstep_admission_checks.OPTION_MUTANTS`): the fast path reading one changed option
  (the inputs off the cent, the holding off without the strict rule, the four ledger fields, the seat rule, the
  cross-account rule), TB the true job: each killed on its fixtures.
- **The second rung of one alert** without the strict rule: both paths refuse alike.
- **The standing sampled TB audit** (`extended/topstep_audit.py`): a clean run passes and audits lanes; each mutant
  planted in the fast path is refused by the audit (its difference from TB); a literal seed and a run auditing fewer
  lanes than declared are refused.

The fixtures, the mutants and the audit run TB, Stage 2's engine, for a few minutes: marked `slow` (pyproject's
"runs Stage 2's engine"); the coverage checks are quick and stay in the fast tier.
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
CHECKS = ROOT / "tests" / "topstep_admission_checks.py"
sys.path.insert(0, str(ROOT / "tests"))


def _checks(*argv: str, timeout: int = 1500) -> dict:
    env = dict(os.environ, OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1", MKL_NUM_THREADS="1")
    out = subprocess.run([sys.executable, str(CHECKS), *argv], capture_output=True, text=True, timeout=timeout,
                         cwd=str(ROOT), env=env)
    assert out.returncode == 0, out.stderr[-3000:]
    return json.loads(out.stdout.strip().splitlines()[-1])


@pytest.fixture(scope="module")
def cov() -> dict:
    return _checks("coverage")


@pytest.fixture(scope="module")
def fx() -> dict:
    return _checks("fixtures", "numpy")


@pytest.fixture(scope="module")
def fx_numba() -> dict:
    pytest.importorskip("numba")
    return _checks("fixtures", "numba")


def _fixture_names() -> list[str]:
    import ast

    src = (ROOT / "tests" / "topstep_fast_fixture.py").read_text(encoding="utf-8")
    tree = ast.parse(src)
    for node in tree.body:
        if isinstance(node, ast.AnnAssign) and getattr(node.target, "id", "") == "BRANCH_FIXTURES":
            return [k.value for k in node.value.keys]
    raise AssertionError("BRANCH_FIXTURES not found")


def _dict_keys(rel: str, name: str) -> list[str]:
    import ast

    src = (ROOT / rel).read_text(encoding="utf-8")
    for node in ast.parse(src).body:
        if isinstance(node, ast.AnnAssign) and getattr(node.target, "id", "") == name:
            return [k.value for k in node.value.keys]
    raise AssertionError(f"{name} not found in {rel}")


def _q238_mutants() -> set[str]:
    """Q-238's logic mutants: killed on its lever fixtures (`tests/topstep_lever_checks.py`'s `MUTANT_FIXTURES`,
    `tests/test_topstep_levers.py`), not on Q-237's."""
    return set(_dict_keys("tests/topstep_lever_checks.py", "MUTANT_FIXTURES"))


def _mutant_names() -> list[str]:
    return [m for m in _dict_keys("extended/topstep_fast.py", "LOGIC_MUTANTS") if m not in _q238_mutants()]


def test_every_logic_mutant_has_one_suite():
    """Every logic mutant is held by exactly one suite's fixtures: Q-237's here, or Q-238's lever fixtures."""
    q237 = set(_dict_keys("tests/topstep_admission_checks.py", "MUTANT_FIXTURES"))
    q238 = _q238_mutants()
    every = set(_dict_keys("extended/topstep_fast.py", "LOGIC_MUTANTS"))
    assert not (q237 & q238), sorted(q237 & q238)
    assert q237 | q238 == every, sorted(every ^ (q237 | q238))


# ------------------------------------------------------------------------------------------------ coverage


def test_every_vendored_option_is_a_row_of_the_coverage_table(cov):
    assert cov["missing"] == {}, cov["missing"]


def test_every_option_the_registered_jobs_carry_is_a_row_and_admitted(cov):
    assert cov["builder_missing"] == [], cov["builder_missing"]
    real = {k: v for k, v in cov["real_jobs"].items() if k != "control_old_table"}
    assert set(real) == {"p14", "p15", "p16", "naive_coin"}
    for name, job in real.items():
        assert job["preflight"] == "admitted", (name, job["preflight"])
        assert {"purchase_budget", "risk_policy", "conduct", "rules"} <= set(job["path"]), name
        v = job["values"]
        # the options the failed run met, captured from the builders themselves (not a hand-made set)
        assert v["draws"]["cross_account"] is True and v["draws"]["hold_to_own_exit"] is True, name
        assert v["params"]["seat_frees"] == "same_evening" and v["params"]["decision_inputs_cents"] is True, name
        assert v["room_cap"] == ["combine"], name


def test_the_preflight_refuses_by_name_under_the_old_table(cov):
    ctl = cov["real_jobs"]["control_old_table"]
    assert set(ctl) == {"p14", "p15", "p16", "naive_coin"} and set(ctl.values()) == {"refused-by-name"}, ctl


def test_every_refused_option_refuses_by_name(cov):
    # Q-238: the lever rows (`levers.*`) are tried by name by `tests/test_topstep_levers.py` (its REFUSALS, which holds
    # every refused lever row), on a job that carries levers
    refused_rows = {k for k, v in cov["rows"].items() if v[0] == "refused" and not k.startswith("levers.")}
    tried = set(cov["refused"])
    assert refused_rows <= tried, sorted(refused_rows - tried)          # every refused row has its trial
    bad = {k: v for k, v in cov["refused"].items() if v != "refused-by-name"}
    assert not bad, bad


def test_the_inert_values_of_refused_options_are_admitted(cov):
    assert cov["inert_admitted"] == "ran", cov["inert_admitted"]


def test_the_coverage_rows_carry_a_status_and_a_reason(cov):
    assert all(v[0] in ("implemented", "refused", "inert", "supplied") and v[1] for v in cov["rows"].values())


# ------------------------------------------------------------------------------------------------ branch fixtures


def test_there_are_about_forty_branch_fixtures():
    assert len(_fixture_names()) >= 40


@pytest.mark.slow
@pytest.mark.parametrize("name", _fixture_names())
def test_each_branch_fixture_equals_tb_with_every_branch_count_equal(fx, name):
    r = fx["fixtures"][name]
    assert r["diff_lanes"] == 0, (r["diff_by_branch"], r["examples"])
    unequal = {k: v for k, v in r["count_pairs"].items() if v[0] != v[1]}
    assert not unequal, unequal
    assert r["derived_equal"]
    silent = [b for b, v in r["must_fire"].items() if v <= 0]
    assert not silent, silent
    assert r["lane_trades"] > 0


@pytest.mark.slow
def test_every_compared_branch_fires_somewhere(fx):
    """Each branch TB counts is hit (count above zero) in at least one fixture, unless it is unreachable under the
    covered options: RaceOver's day end (a take refused at the fill while the floor's room exceeds the room handed in)
    needs a daily loss limit, which only the RTP sets (refused), so without it the two rooms are one."""
    unreachable = {"combine after the day ended (RaceOver)", "funded after the day ended (RaceOver)"}
    hit: dict = {}
    for r in fx["fixtures"].values():
        for k, (tb, _) in r["count_pairs"].items():
            hit[k] = hit.get(k, 0) + tb
    silent = sorted(k for k, v in hit.items() if v == 0 and k.replace(" [derived]", "") not in unreachable)
    assert not silent, silent


# ------------------------------------------------------------------------------------------------ logic mutants


def test_there_are_about_twenty_five_logic_mutants():
    assert len(_mutant_names()) >= 25


@pytest.mark.slow
@pytest.mark.parametrize("mutant", _mutant_names())
def test_each_logic_mutant_is_killed_by_the_identity_not_by_a_crash(fx, mutant):
    r = fx["mutants"][mutant]
    assert r["error"] is None, r["error"]
    assert any(v > 0 for v in r["fixtures"].values()), r


def _option_mutant_names() -> list[str]:
    import ast

    src = (ROOT / "tests" / "topstep_admission_checks.py").read_text(encoding="utf-8")
    for node in ast.parse(src).body:
        if isinstance(node, ast.AnnAssign) and getattr(node.target, "id", "") == "OPTION_MUTANTS":
            return [k.value for k in node.value.keys]
    raise AssertionError("OPTION_MUTANTS not found")


def test_there_are_option_mutants_for_cents_holding_and_the_four_ledger_fields():
    names = _option_mutant_names()
    for want in ("cents off", "exits at R ignored", "cons_cap", "cons_min_days", "payout_fee",
                 "require_profit_since_payout"):
        assert any(want in n for n in names), want


@pytest.mark.slow
@pytest.mark.parametrize("mutant", _option_mutant_names())
def test_each_option_mutant_is_killed_by_the_identity_not_by_a_crash(fx, mutant):
    r = fx["option_mutants"][mutant]
    assert r["error"] is None, r["error"]
    assert any(v > 0 for v in r["fixtures"].values()), r


@pytest.mark.slow
def test_a_second_rung_of_one_alert_is_refused_by_both_paths_alike(fx):
    r = fx["second_rung"]
    assert r["tb"] == r["fast"], r
    assert r["tb"] in ("refused: second rung", "ran"), r


# ------------------------------------------------------------------------------------------------ the standing audit


@pytest.fixture(scope="module")
def au() -> dict:
    return _checks("audit")


@pytest.mark.slow
def test_the_audit_passes_a_clean_run_and_audits_lanes(au):
    assert au["clean"]["audited"] >= 2 and au["clean_units"] == au["clean"]["audited"]
    assert au["clean"]["spec"] == "tests"
    assert au["clean_results"] == [8, 6]                 # every run's fast lanes, handed out after the clean exit


@pytest.mark.slow
@pytest.mark.parametrize("m", ["activation_free", "fee_log", "pass_strict"])
def test_the_audit_refuses_a_planted_defect(au, m):
    assert au[f"mutant {m}"] == "refused", au


@pytest.mark.slow
def test_the_audit_refuses_an_undeclared_spec_too_few_lanes_and_a_run_outside_its_block(au):
    assert au["literal seed"] == "refused" and au["undeclared spec"] == "refused"
    assert au["too few audited"] == "refused"
    assert au["run outside the block"] == "refused"


@pytest.mark.slow
def test_a_non_tests_audit_names_where_never_a_value(au):
    assert "differs from TB" in au["non-tests spec message"], au["non-tests spec message"]
    assert au["non-tests spec carries a value"] is False, au["non-tests spec message"]
    assert "trade law" not in au["non-tests spec message"] and " exit " not in au["non-tests spec message"]   # m2-6


@pytest.mark.slow
def test_the_compiled_kernel_path_equals_tb_on_every_branch_fixture(fx_numba):
    """The production configuration (E-320 (2): the numba walk kernel) on every branch fixture, the same checks."""
    assert fx_numba["kernel"] == "numba"
    for name, r in fx_numba["fixtures"].items():
        assert r["diff_lanes"] == 0, (name, r["diff_by_branch"], r["examples"])
        assert all(v[0] == v[1] for v in r["count_pairs"].values()), name
        assert all(v > 0 for v in r["must_fire"].values()), name
    assert all(v["error"] is None and any(x > 0 for x in v["fixtures"].values()) for v in fx_numba["mutants"].values())
    assert all(v["error"] is None and any(x > 0 for x in v["fixtures"].values())
               for v in fx_numba["option_mutants"].values())


@pytest.mark.slow
def test_the_real_job_identity_script_runs_on_a_synthetic_job():
    """`scripts/topstep_fast_identity.py`'s per-job loop (H4's audit sample, the race arms, the comparison, the law
    mix and the rate at H4-B's width) on a synthetic job under the tests' role: it compares lanes, finds no
    difference, and reports the mix and the rates."""
    env = dict(os.environ, OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1", MKL_NUM_THREADS="1")
    out = subprocess.run([sys.executable, str(ROOT / "tests" / "topstep_identity_smoke.py"), "40"],
                         capture_output=True, text=True, timeout=900, cwd=str(ROOT), env=env)
    assert out.returncode == 0, out.stderr[-3000:]
    r = json.loads(out.stdout.strip().splitlines()[-1])
    idt, rate = r["identity"], r["rate"]
    assert idt["compared_lanes"] > 0 and idt["differing_lanes"] == 0, idt
    assert all(v["compared"] > 0 and v["differ"] == 0 for v in idt["per_arm"].values()), idt["per_arm"]
    assert idt["share_move"] is not None and idt["share_walk"] is not None
    assert rate["lanes"] == 128 and rate["fast_us_lane_session"] > 0 and rate["fast_us_lane_trade"] > 0
    assert rate["audit"]["spec"] == "q237_identity_rate" and rate["audit"]["audited"] >= 1
    assert sum(rate["laws_audited_tb"].values()) > 0


def test_the_identity_scripts_verdict_needs_every_baseline_and_arm_compared():
    """m-2: HOLDS only when every requested baseline x arm compared more than zero lanes and none differ."""
    sys.path.insert(0, str(ROOT / "scripts"))
    import topstep_fast_identity as TI

    def res(name, **arms):
        return {"baseline": name,
                "identity": {"per_arm": {a: {"compared": c, "differ": d} for a, (c, d) in arms.items()}}}

    arms = ("off", "worse_1")
    assert TI.verdict([res("p14", off=(3, 0), worse_1=(3, 0))], ["p14"], arms) == "HOLDS"
    assert TI.verdict([res("p14", off=(3, 0), worse_1=(0, 0))], ["p14"], arms) == "REFUSED"
    assert TI.verdict([res("p14", off=(3, 0))], ["p14"], arms) == "REFUSED"
    assert TI.verdict([res("p14", off=(3, 1), worse_1=(3, 0))], ["p14"], arms) == "DIFFERS"
    assert TI.verdict([res("p14", off=(3, 0), worse_1=(3, 0))], ["p14", "p15"], arms) == "REFUSED"
    assert TI.verdict([{"baseline": "p14", "refused": "x"}], ["p14"], arms) == "REFUSED"


def test_the_identity_script_refuses_an_unknown_or_an_as_walked_arm():
    env = dict(os.environ, OMP_NUM_THREADS="1")
    for arms in ("off,wrose_1", "off_as_walked", ""):
        out = subprocess.run([sys.executable, str(ROOT / "scripts" / "topstep_fast_identity.py"), "--arms", arms],
                             capture_output=True, text=True, timeout=600, cwd=str(ROOT), env=env)
        assert out.returncode != 0 and "REFUSED" in (out.stderr + out.stdout), (arms, out.stdout[-500:])
        assert "preflight" not in out.stdout                       # refused before the pre-flight, before any build


# ------------------------------------------------------------------------------------------------ E-328 m2-7

#: `scripts/h4_rebaseline.py`'s job builders as the pre-flight (`scripts/topstep_fast_identity.job_options`) re-derives
#: them: each builder's job-making statements and its module aliases, in source order. A change to any of them fails
#: here, so `job_options` is re-checked against the builder before the identity runs again.
H4_BUILDER_PINS = {
    "build_registered_bundle": (
        "I_in = RS.inputs()",
        "jobs_d518, _ = UJ.build_d518(vroot / 'results', ['p14'])",
        "job = jobs_d518['p14']['point']",
        "I_in, b_p15 = D.build_cells()",
        "camp = UJ._rc_campaign(I_in, b_p15, D.P15.cell, D.P15)",
        "job = UJ._single_jobs(camp, I_in['plan'], C.BUDGET)['point']",
        "I_in, b_p16 = R150.build_cells()",
        "camp = UJ._rc_campaign(I_in, b_p16, R150.SPEC.cell, R150.SPEC)",
        "job = UJ._single_jobs(camp, I_in['plan'], C.BUDGET)['point']",
    ),
    "build_naive_coin_bundle": (
        "I_in = RS.inputs()",
        "cap = max(int(reg['p16']['capacity']), int(B.capacity(t_pad, fcfg)))",
        "camp = D.rc_campaign(I_in, t_pad, days, e_by, lb_by, cap, R150.SPEC)",
        "job = UJ._single_jobs(camp, I_in['plan'], C.BUDGET)['point']",
    ),
    "build_bundle": (
        "return build_naive_coin_bundle(last_day=last_day, root=root)",
        "return build_registered_bundle(baseline, last_day=last_day, root=root)",
    ),
}
H4_BUILDER_ALIASES = {
    "build_registered_bundle": (("a3_brk30", "B"), ("a3_brk30_cb20", "C"), ("atlas_a3", "A"), ("customer_slices", "cs"),
                                ("rc150_dev_test", "R150"), ("rc_dev_test", "D"), ("rc_screen", "RS"),
                                ("score_fv3_grid", "gf"), ("user_journey", "UJ")),
    "build_naive_coin_bundle": (("a3_brk30", "B"), ("a3_brk30_cb20", "C"), ("atlas_a3", "A"), ("rc150_dev_test", "R150"),
                                ("rc_dev_test", "D"), ("rc_screen", "RS"), ("user_journey", "UJ"),
                                ("zero_edge_decomposition", "zd")),
    "build_bundle": (),
}
_PINNED_NAMES = {"job", "jobs_d518", "camp", "cap", "I_in", "b_p15", "b_p16"}


def _builder_statements(src: str) -> tuple[dict, dict]:
    import ast

    stmts, aliases = {}, {}
    for fn in ast.parse(src).body:
        if not (isinstance(fn, ast.FunctionDef) and fn.name in H4_BUILDER_PINS):
            continue
        nodes = sorted((n for n in ast.walk(fn) if isinstance(n, (ast.Assign, ast.Return, ast.Import))),
                       key=lambda n: (n.lineno, n.col_offset))
        out = []
        for n in nodes:
            if isinstance(n, ast.Assign):
                names = {x.id for x in ast.walk(n) if isinstance(x, ast.Name) and isinstance(x.ctx, ast.Store)}
                if names & _PINNED_NAMES:
                    out.append(ast.unparse(n))
            elif isinstance(n, ast.Return) and fn.name == "build_bundle":
                out.append(ast.unparse(n))
        stmts[fn.name] = tuple(out)
        aliases[fn.name] = tuple((a.name, a.asname) for n in nodes if isinstance(n, ast.Import) for a in n.names)
    return stmts, aliases


def test_the_preflights_builder_calls_are_pinned_against_h4_rebaseline():
    """E-328 m2-7: the pre-flight re-derives the registered jobs' builder calls; their one drift surface,
    `scripts/h4_rebaseline.py`'s builders, is pinned statement by statement (the vendored builders are frozen)."""
    stmts, aliases = _builder_statements((ROOT / "scripts" / "h4_rebaseline.py").read_text(encoding="utf-8"))
    assert stmts == H4_BUILDER_PINS, stmts
    assert aliases == H4_BUILDER_ALIASES, aliases


def test_the_builder_pin_fails_on_a_changed_call():
    """The pin's positive control: one argument of one builder call changed (the budget), and an alias swapped."""
    src = (ROOT / "scripts" / "h4_rebaseline.py").read_text(encoding="utf-8")
    bad = src.replace("job = UJ._single_jobs(camp, I_in[\"plan\"], C.BUDGET)[\"point\"]",
                      "job = UJ._single_jobs(camp, I_in[\"plan\"], None)[\"point\"]", 1)
    assert bad != src
    assert _builder_statements(bad)[0] != H4_BUILDER_PINS
    bad2 = src.replace("import rc_dev_test as D", "import rc150_dev_test as D", 1)
    assert bad2 != src and _builder_statements(bad2)[1] != H4_BUILDER_ALIASES
