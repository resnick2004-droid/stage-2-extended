"""Q-297: the combined survey's draft (`prereg/DRAFT_F-XX_combined_survey.md`) -- its form, its count, its cost, its
funded dollars, its seed block and its never-lines, read from the text alone (F-15's guard pattern,
`tests/test_ts15_draft.py`; F-13's seed scans and fold, `tests/test_f13_draft.py`).

* **The form:** the design-search template's sixteen headings in order, its marker, the template's pinned LF sha256;
  the reader's `design_search_problems` empty (one market line, one firm line, one deciding-files line), with planted
  controls; every one of E-410's rulings mapped to a section; every finding of the first read (B-1 to B-4, m-1 to
  m-13, C1 to C7) answered in the head's table; the gate this family's own, the H3-D draft named once, as no source.
* **The count (section 13, E-410 (9) as E-411 (1) re-rules it):** each searched lever's level count read from section
  3's table and the text equals the product's factor, T1 fixed at `p14` with `rl3` a probe; `k_cells` =
  3 x 4 x 2 x 2 = 48 written as a product and a number in sections 0, 6 and 13; the probe bound 48 + 6 = 54; F-15's
  124 and F-14's 372 carried (each held to F-15's own pinned text), in all 550; a planted miscount is found.
* **The cost (section 6, E-333, E-411 (3)):** every arm's hours, S, T(1), T(2), I(2), the chain and the fallbacks'
  savings recomputed from `results/f13_pilot_cost_r10.csv` by the formulas the text writes, each within 0.005 hours
  of the text; **every arm the text reads has a row** (each size's design and baseline arms, zero-edge and real path,
  the probes, the stresses, the pre-gate reading) and no row lacks a formula; the staged fallback's selection the
  arithmetic's; the cost file's raw sha256 the cited one; planted figures, a planted extra arm and a dropped arm are
  found.
* **The funded dollars and the archetypes (section 3, E-411 (2)):** S4's opening and after-opening dollars and R's
  read from P-16's registered state table (the policy file at the LF sha256 the vendored `a3_brk30_cb20` fixes) at
  the declared states, by walking its tiers, no outcome file read; the fresh legs equal `fv3_corrected_portfolio.yaml`'s;
  the `table` archetype the registered R's; every archetype w a point of RD-05's grid; the risk levels' middle and
  low ends the stop band's Combine and funded rows; the best-day products and line; the lift's power figures.
* **The seed block:** the text's only seed-shaped literals are section 12's ten rows, in order; no other declaration
  and no other tracked or committable file holds one, or ever did in any ref's history (the red team's
  review that quotes it excepted by name); not a three-way block; the fold over every tracked `.py` finds the
  arithmetic only here; planted literals and constructions are found, a near miss is not.
* **The cited hashes:** F-13's blob and LF sha256, H4's LF sha256, the raw sha256 of W42-R2's values, the search
  calendar, H4's registered constants and (where present) S1's range.
* **The never-lines:** LF text; no reader purpose and no `Judged-block reads:` line; no held-out marker; every
  held-out or confirmation-window date in a sentence that refuses or never reads it.
* **The deciding files:** every file present; the static import closure of every listed `extended` module on the line.

Text only: no bar, no engine run, no outcome.
"""
from __future__ import annotations

import ast
import csv
import hashlib
import importlib.util
import math
import re
import subprocess
import warnings
from pathlib import Path
from statistics import NormalDist

import pytest

pytestmark = pytest.mark.records  # Q-240: reads a records file (scripts/records_scan.py)

ROOT = Path(__file__).resolve().parent.parent
DECLARATION = ROOT / "prereg" / "DRAFT_F-XX_combined_survey.md"
TEMPLATE = ROOT / "prereg" / "TEMPLATE_design_search.md"
F15 = ROOT / "prereg" / "F-15_trigger_screen_w1.md"
COST_FILE = ROOT / "results" / "f13_pilot_cost_r10.csv"
POLICY_FILE = ROOT / "vendor" / "stage2" / "results" / "state_policy_v12_noclose_policies.json"
POLICY_ID = "state_dp_e-0.050_lamstar_noclose"
POLICY_PIN = ROOT / "vendor" / "stage2" / "scripts" / "a3_brk30_cb20.py"
PORTFOLIO = ROOT / "vendor" / "stage2" / "config" / "fv3_corrected_portfolio.yaml"
RULES = ROOT / "vendor" / "stage2" / "config" / "rules.yaml"
STOP_BAND_FILE = ROOT / "vendor" / "stage2" / "results" / "stop_band.csv"
THREE_WAY_TEST = ROOT / "tests" / "test_three_way_design.py"
H4_TEST = ROOT / "tests" / "test_h4_draft.py"
TIES = ROOT / "tests" / "draft_ties.txt"
VENDOR_DATA = ROOT / "vendor" / "stage2" / "data"
THIS = Path(__file__).resolve().relative_to(ROOT).as_posix()

#: section 12's block, built by arithmetic so that this file holds no literal of it
_PREFIX = 2026 * 1000 + 370
SEED_BLOCK = tuple(_PREFIX * 10 + i for i in range(10))
#: the files allowed to hold a literal of the block: the declaration only (the build's seed module joins at the build)
DECLARED_USES: tuple[str, ...] = ("prereg/DRAFT_F-XX_combined_survey.md",)
#: the review that quotes the block (its m-1), drawing nothing from it: allowed by name, never as a use
QUOTED_USES: tuple[str, ...] = ("docs/reviews/COMBINED_DRAFT_REDTEAM_2026-12-12.md",)
#: the files the fold finds the block's arithmetic in: this test only
DERIVED_USES: tuple[str, ...] = (THIS,)

TEMPLATE_LF_SHA = "876be096402fc7d024037a9a81a2bef1fd2852f7ba1714c3389c23007b4ddc09"      # E-284's pin
COST_RAW_SHA = "e4245972392fa24b78b0a391ec43ceb452b8fc872fe0cd17f4ebf4280ae49d45"          # r10, E-368
MARK = "**Declaration kind: design search.**"
MARK_HT = "Declaration kind: held-out test"
SKIP_DIRS = {".git", "data", "__pycache__", ".pytest_cache", "node_modules"}
HELD_FIRST, HELD_LAST, CONFIRM, SEARCH_LAST = "2024-01-02", "2026-07-16", "2026-07-17", "2023-12-29"
RECORD_DATES_FROM = "2026-11-01"
UNREAD = re.compile(r"never read|refus|unread|held-out years|confirmation window|read ledger|written after|never")

#: the grid's factors, in section 6's order, with the count section 3 and the text must give each (E-411 (1): T1 a probe)
FACTORS = (("S3", 3), ("archetype", 4), ("A14", 2), ("A15/A17", 2))
#: the probe cells' bound: at most C finalists, each read with `rl3` and at two shorter latencies
C_FINALISTS, PROBES = 2, 3
F15_VARIANTS, F14_VARIANTS = 124, 372
#: the cost's declared counts (section 6) and the lines (E-326: 48 hours; T(2) at most 48 less a fifth)
G, M, C, N_PLATEAU, SEEDS_SCREEN, SEEDS_DECIDING, SEEDS_REREAD = 48, 8, 2, 3, 16, 16, 64
#: the six baselines (the registered four, P-14e, P-16e) against r10's call, which timed the four
N_BASELINES, N_BASELINES_TIMED = 6, 4
STRIDE_SCREEN, STRIDE_DECIDING = 10, 5
COST_LINE_H, CHAIN_LINE_H, TOL_H = 40.0, 48.0, 0.005
#: the arm the text charges before the gate (in I, not in S)
PRE_GATE = "before the gate: the pre-gate baseline reading"
#: section 10 (b)'s arms at each size, each of which must be a cost row (E-411 (3); the red team's B-2)
SIZES = ("the screen", "the deciding size", "the re-read")
READ_ARMS = tuple(f"{s}: {a}" for s in SIZES for a in ("the baselines", "the baselines' real paths")) + (
    "the screen: the cells", "the screen: the cells' real paths", "the deciding size: the promoted cells",
    "the deciding size: their real paths", "the re-read: the candidates", "the re-read: their real paths",
    "the `rl3` probes", "the latency probes", "the plateau", "the stress arms", "the flatten stress", PRE_GATE)


def _lf(p: Path) -> str:
    return p.read_bytes().decode("utf-8").replace("\r\n", "\n")


def _flat(s: str) -> str:
    return " ".join(s.split())


def _section(t: str, n: int) -> str:
    i = t.index(f"\n## {n}. ")
    j = t.find("\n## ", i + 1)
    return t[i:] if j < 0 else t[i:j]


def _unfenced(t: str) -> str:
    return re.sub(r"^```.*?^```[ \t]*$", " ", t, flags=re.M | re.S)


def _git(*args: str, cwd: Path = ROOT, check: bool = True) -> subprocess.CompletedProcess:
    return subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True, encoding="utf-8", errors="replace",
                          check=check)


def _load(path: Path, name: str):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


@pytest.fixture(scope="module")
def text() -> str:
    return _lf(DECLARATION)


# ------------------------------------------------------------------------------------------------ the form


def test_the_text_carries_the_templates_headings_in_order(text: str) -> None:
    tpl = _lf(TEMPLATE)
    assert hashlib.sha256(tpl.encode("utf-8")).hexdigest() == TEMPLATE_LF_SHA
    assert TEMPLATE_LF_SHA in text
    want = re.findall(r"^## \d+\. .*$", tpl, flags=re.M)
    got = re.findall(r"^## \d+\. .*$", text, flags=re.M)
    assert got == want, (got, want)
    assert re.search(r"^" + re.escape(MARK) + r"$", text, flags=re.M)
    assert MARK_HT not in text
    assert "<...> (awaiting" in _section(text, 6) and "Q-297a" in _section(text, 6)   # the lead's placeholder
    assert text.count("<...>") == 1, "Q-297a's is the one placeholder left (section 9's H3-D placeholder withdrawn)"


#: every finding of the first read (the red team's and the challenger's), each answered in the head's table
FINDINGS = (tuple(f"B-{i}" for i in range(1, 5)) + tuple(f"m-{i}" for i in range(1, 14))
            + tuple(f"C{i}" for i in range(1, 8)))


def test_every_finding_of_the_first_read_is_answered(text: str) -> None:
    head = text[:text.index("\n## 0. ")]
    rows = re.findall(r"^\| ((?:B|m)-\d+|C\d) \| [^|]+ \| ([^|]+) \|$", head, flags=re.M)
    assert [r for r, _ in rows] == list(FINDINGS)
    for rid, answer in rows:
        assert len(answer.strip()) > 20, rid
    assert "**E-411 (lead's fix-1 rulings)**" in _flat(text)


def test_the_gate_is_this_familys_own(text: str) -> None:
    s9 = _flat(_section(text, 9))
    assert "This family's own (E-411 (6)" in s9 and "**It depends on no H3-D text:**" in s9
    # the shelved H3-D draft is named once, in the sentence that disowns it, and none of H3's deciding roles is drawn
    assert text.count("prereg/DRAFT_H3_three_way_deciding.md") == 1
    assert "no rule here is drawn from it" in s9
    for role in ("h3d_histories", "h3d_coins", "h3d2_history_null", "h3d3_plants", "h3d_seeds"):
        assert role not in text, role
    from extended import h3d_rules as RU

    assert RU.GATE_POWER_LINES == 11 and "**11 power lines** in all (`h3d_rules.GATE_POWER_LINES`)" in s9
    assert RU.least_histories() >= RU.SIZE_FLOOR and RU.least_histories(margin=RU.SIZE_MARGIN_FALLBACK) >= RU.SIZE_FLOOR
    assert "**The pre-gate baseline reading**" in s9 and "**else the search closes by exit (B)**" in s9
    assert "the lead's default; the lead may revisit before the pin" in s9
    # the pipeline planted among the grid's other cells: G - 1 synthetic cells
    assert f"among {G - 1} synthetic cells equal to the best baseline" in s9


def test_the_reader_reads_one_market_one_firm_and_one_deciding_line(text: str) -> None:
    from extended import reader as R

    assert R.design_search_problems(text) == []
    assert R.declared_purposes(text) == frozenset()
    assert R.design_search_problems(text.replace(MARK, "**A search.**"))                        # no marker
    assert R.design_search_problems(text.replace("Topstep, combine50k --", "Topstep, combine50k -- and Lucid,"))
    assert R.design_search_problems(text.replace("- **The deciding files:**", "- **Deciding:**"))
    assert R.design_search_problems(text.replace("- **The market:** NQ --", "- **The market:** ES --"))


def test_every_e410_ruling_is_mapped_to_a_section(text: str) -> None:
    head = text[:text.index("\n## 0. ")]
    rows = re.findall(r"^\| \((\d+)\) \| [^|]+ \| ([^|]+) \|$", head, flags=re.M)
    assert [int(n) for n, _ in rows] == list(range(1, 11))
    for _, where in rows:
        for n in re.findall(r"\b(?:section|sections) (\d+)|, (\d+)\b", where):
            k = int(next(x for x in n if x))
            assert f"\n## {k}. " in text, where


def test_the_pd_kind_is_the_codes(text: str) -> None:
    from extended import triggers as T, walker as W

    assert T.RL3_KINDS[0] == "pd" and W.slot(14, 30) in T.RL3_CUTOFFS
    s3 = _flat(_section(text, 3))
    assert "`triggers.RL3Tickets(\"pd\", cutoff)`" in s3 and "`triggers.rl3_levels(kind=\"pd\")`" in s3
    assert "**the prior regular session's high and low**, the bars stamped 08:30 to 14:59 CT" in s3
    assert "this family's `rl3` is F-15's `pdhl:ticket:fade`" in s3
    assert "`ticket` -- RL3's `pd` tickets exactly" in _flat(_lf(F15))


# ------------------------------------------------------------------------------------------------ the count


def _levels(text: str) -> dict[str, int]:
    """Each searched lever's level count, read from section 3's table as the text writes the levels."""
    rows = {r.split("|")[1].strip(): r for r in (x.strip() for x in _section(text, 3).splitlines())
            if r.startswith("| ")}
    out = {}
    if "**fixed at `p14` in the grid; `rl3` a counted paired probe on each finalist**" in rows["T1"]:
        out["T1 fixed"] = 1
    s3 = rows["S3"]
    out["S3"] = len(set(re.findall(r"\$\d,\d{3}", s3.split("|")[5])))
    s2 = rows["S2"]
    out["archetype"] = len(re.findall(r"`\w+` \d(?:\.\d)? / \d(?:\.\d)? / \d(?:\.\d)?", s2))
    a14 = rows["A14"]
    out["A14"] = len(re.findall(r"`(off|elected)`", a14.split("|")[5]))
    a1517 = rows["A15, A17"]
    out["A15/A17"] = len(re.findall(r"\*\*setting \d\*\*", a1517))
    return out


def count_problems(t: str) -> list[str]:
    out = []
    lv = _levels(t)
    if lv.get("T1 fixed") != 1:
        out.append("T1: section 3 must fix it at `p14` in the grid, `rl3` a probe (E-411 (1))")
    for name, n in FACTORS:
        if lv.get(name) != n:
            out.append(f"{name}: section 3 gives {lv.get(name)} levels, the factor is {n}")
    prod = math.prod(n for _, n in FACTORS)
    line = " x ".join(str(n) for _, n in FACTORS)
    flat = _flat(t)
    if f"**k_cells** = {line} = **{prod}**" not in _flat(_section(t, 13)):
        out.append("section 13's k_cells line")
    if f"**{line} = {prod}**" not in _flat(_section(t, 6)) or f"**The survey size {prod} designs**" not in flat:
        out.append("section 6's grid line")
    if f"That is {line} = {prod} designs." not in _flat(_section(t, 0)):
        out.append("section 0's plain line")
    probes = C_FINALISTS * PROBES
    bound = prod + probes
    if (f"{prod} + {probes} = {bound}, the probe cells at most {C_FINALISTS} x {PROBES} = {probes}"
            not in _flat(_section(t, 13))):
        out.append("the probe bound")
    total = bound + F15_VARIANTS + F14_VARIANTS
    if f"**in all {bound} + {F15_VARIANTS} + {F14_VARIANTS} = {total}**" not in flat:
        out.append("the carried sum")
    for want in (f"62 x 2 = {F15_VARIANTS}", f"62 x 6 = {F14_VARIANTS}", f"{line} = {prod} cells"):
        if want not in flat:
            out.append(f"the text lacks {want!r}")
    return out


def test_the_count_holds(text: str) -> None:
    assert count_problems(text) == []


def test_the_carried_counts_are_f15s_own(text: str) -> None:
    f15 = _flat(_lf(F15))
    assert f"**k_cells** = 62 x 2 = **{F15_VARIANTS}** --" in f15
    assert f"(F-14: 62 x 6 = {F14_VARIANTS})" in f15


def test_the_count_check_finds_a_planted_miscount(text: str) -> None:
    assert count_problems(text.replace("**k_cells** = 3 x 4 x 2 x 2 = **48**", "**k_cells** = 3 x 4 x 2 x 2 = **49**"))
    assert count_problems(text.replace("`flat_open` 1.5 / 1 / 1", "`flat_open`"))          # an archetype dropped
    assert count_problems(text.replace("54 + 124 + 372 = 550", "54 + 124 + 372 = 540"))
    uncounted, n = re.subn(r"48 \+ 6 = 54, the probe cells at most\s+2 x 3 = 6",
                           "48 + 4 = 52, the probe cells at most 2 x 2 = 4", text)
    assert n == 1 and count_problems(uncounted)                                               # the `rl3` probe uncounted
    assert count_problems(text.replace("**fixed at `p14` in the grid;", "**searched, 2 levels;"))  # T1 back as a factor


# ------------------------------------------------------------------------------------------------ the cost


def _cost() -> dict[str, float]:
    """Every arm's seconds by section 6's formulas, from r10's rows; the totals and the staged fallback's figures."""
    rows = {}
    with COST_FILE.open(encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f):
            rows[(r["kind"], r["label"], r["metric"])] = float(r["value"]) if r["value"] else None

    def pu(label: str) -> float:
        return rows[("call", label, "wall_s")] / rows[("call", label, "units")]

    d_s, r_s, b_s = pu("design:screen"), pu("real:screen"), pu("baselines:screen")
    d_d, r_d, b_d = pu("design:deciding"), pu("real:deciding"), pu("baselines:deciding")
    beta_s, beta_d = N_BASELINES * b_s / N_BASELINES_TIMED, N_BASELINES * b_d / N_BASELINES_TIMED
    t = rows[("call", "table:design", "wall_s")] + rows[("call", "prune:screen", "wall_s")]
    w_ = rows[("call", "world", "wall_s")]
    import json

    n = int(json.loads((COST_FILE.parent / (COST_FILE.name + ".manifest.json")).read_text("utf-8"))
            ["parameters"]["all_starts"])
    n10, n5 = math.ceil(n / STRIDE_SCREEN), math.ceil(n / STRIDE_DECIDING)
    u_s, u_d, u_r = SEEDS_SCREEN * n10, SEEDS_DECIDING * n5, SEEDS_REREAD * n5
    u_p = u_d
    arms = {
        "the screen: the cells": G * (t + u_s * d_s),
        "the screen: the cells' real paths": G * u_s * r_s,
        "the screen: the baselines": u_s * beta_s,
        "the screen: the baselines' real paths": u_s * beta_s * r_s / d_s,
        "the deciding size: the promoted cells": M * u_d * d_d,
        "the deciding size: their real paths": M * u_d * r_d,
        "the deciding size: the baselines": u_d * beta_d,
        "the deciding size: the baselines' real paths": u_d * beta_d * r_d / d_d,
        "the re-read: the candidates": C * u_r * d_d,
        "the re-read: their real paths": C * u_r * r_d,
        "the re-read: the baselines": u_r * beta_d,
        "the re-read: the baselines' real paths": u_r * beta_d * r_d / d_d,
        "the `rl3` probes": C * (t + u_r * (d_d + r_d)),
        "the latency probes": C * 2 * (t + u_r * (d_d + r_d)),
        "the plateau": C * N_PLATEAU * (t + u_p * d_d) + u_p * beta_d,
        "the stress arms": C * 2 * u_d * d_d,
        "the flatten stress": C * u_d * d_d + u_d * beta_d,
        PRE_GATE: u_d * beta_d,
    }
    s = sum(v for k, v in arms.items() if k != PRE_GATE)

    def tw(total: float, w: int) -> float:
        return (total / w + w_ * (w + 3) / 2) / 3600

    from extended import h4_audit as HA, resolution_range as RR

    n_i = _sample("identity/screen_identity.py")
    n_c = _sample("identity/stop_column_check.py")
    checks = [w_, n10 * HA.H4_J * b_d, (n_i + 2) * (t + u_s * d_s), (n_c + 2) * t, 5 * RR.MAP_K_POINTS * t,
              arms[PRE_GATE]]
    i2 = sum(v / 2 + w_ * (2 + 3) / 2 for v in checks) / 3600
    f1 = G * u_s * r_s + u_s * beta_s * r_s / d_s
    f2 = C * PROBES * (u_r - u_d) * (d_d + r_d)
    out = {f"arm:{k}": v / 3600 for k, v in arms.items()}
    out.update({"S": s / 3600, "T1": tw(s, 1), "T2": tw(s, 2), "I2": i2, "chain": tw(s, 2) + i2,
                "F1": f1 / 3600, "T2_F1": tw(s - f1, 2), "chain_F1": tw(s - f1, 2) + i2,
                "F2": f2 / 3600, "T2_F1F2": tw(s - f1 - f2, 2), "chain_F1F2": tw(s - f1 - f2, 2) + i2, "N": n})
    return out


def _sample(rel: str) -> int:
    tree = ast.parse((ROOT / rel).read_text(encoding="utf-8"))
    for node in tree.body:
        if isinstance(node, ast.Assign) and any(getattr(x, "id", "") == "SAMPLE" for x in node.targets):
            return int(ast.literal_eval(node.value))
    raise AssertionError(f"{rel}: no SAMPLE")


def _over(c: dict[str, float], t2: str, chain: str) -> bool:
    return c[t2] > COST_LINE_H or c[chain] > CHAIN_LINE_H


def _cost_rows(t: str) -> dict[str, tuple[str, float]]:
    """Section 6's cost table: arm -> (its counts, its hours)."""
    out = {}
    for m in re.finditer(r"^\s*\| ([^|]+?) \| [^|]+ \| ([^|]+?) \| ([\d.]+) \|$", _section(t, 6), flags=re.M):
        out[m.group(1)] = (m.group(2), float(m.group(3)))
    return out


def cost_problems(t: str) -> list[str]:
    c = _cost()
    s6 = _section(t, 6)
    flat = _flat(s6)
    out = []
    table = _cost_rows(t)
    want = {k[4:] for k in c if k.startswith("arm:")}
    for extra in sorted(set(table) - want):
        out.append(f"a cost row with no formula: {extra!r}")
    for missing in sorted(want - set(table)):
        out.append(f"an arm the text reads with no cost row: {missing!r}")
    for arm in READ_ARMS:
        if arm not in want:
            out.append(f"section 10 (b)'s arm {arm!r} has no formula")
    for arm, (counts, hours) in table.items():
        if arm in want and abs(hours - c["arm:" + arm]) > TOL_H:
            out.append(f"{arm}: {hours} against {c['arm:' + arm]:.4f}")
        if "the baselines" in arm and "six baselines" not in counts:
            out.append(f"{arm}: the counts must name the six baselines")
    pats = {
        "S": r"S = ([\d.]+) hours serial",
        "T1": r"T\(1\) = ([\d.]+) hours",
        "T2": r"(?<!\+ )T\(2\) = ([\d.]+) hours",
        "I2": r"I\(2\) = ([\d.]+) hours",
        "chain": r"I\(2\) \+ T\(2\) = ([\d.]+) hours",
        "F1": r"r_s / d_s = ([\d.]+) hours serial",
        "T2_F1": r"puts T\(2\) at ([\d.]+) hours and the chain at",
        "chain_F1": r"and the chain at ([\d.]+) hours; \*\*what it costs",
        "F2": r"\(d_d \+ r_d\) = ([\d.]+) hours serial",
        "T2_F1F2": r"after F1, puts T\(2\) at ([\d.]+) hours",
    }
    for key, pat in pats.items():
        m = re.findall(pat, flat)
        if len(m) != 1 or abs(float(m[0]) - c[key]) > TOL_H:
            out.append(f"{key}: {m} against {c[key]:.4f}")
    if f"the calendar's {c['N']} starts" not in flat:
        out.append("the start count")
    # the staged fallback's selection is the arithmetic's (E-411 (3)): a step in force when the totals before it cross
    f1_on = _over(c, "T2", "chain")
    f2_on = f1_on and _over(c, "T2_F1", "chain_F1")
    if ("**At r10's rates F1 is in force**" in flat) != f1_on:
        out.append(f"F1's selection: the arithmetic says {'in' if f1_on else 'not in'} force")
    if f1_on and ("**F2 is not in force**" in flat) == f2_on:
        out.append(f"F2's selection: the arithmetic says {'in' if f2_on else 'not in'} force")
    return out


def test_the_cost_projection_is_the_files_arithmetic(text: str) -> None:
    assert hashlib.sha256(COST_FILE.read_bytes()).hexdigest() == COST_RAW_SHA
    assert COST_RAW_SHA in text
    assert cost_problems(text) == []
    c = _cost()
    assert c["T2_F1F2"] < c["T2_F1"] < c["T2"]
    # the plan the arithmetic selects fits both lines: F1 alone, or F1 and F2
    if _over(c, "T2", "chain"):
        fits = not _over(c, "T2_F1", "chain_F1") or not _over(c, "T2_F1F2", "chain_F1F2")
    else:
        fits = True
    assert fits, "no declared fallback brings the plan under E-326's lines: the text must be re-declared"


def test_the_per_phase_stand_in_and_its_re_check_are_declared(text: str) -> None:
    """The lead's addition to fix round 1 (B-2): Q-297a cannot time a per-phase cell until the screen reads per-phase
    w, so those cells are costed at a declared conservative stand-in and re-checked against the lines before the
    screen runs."""
    s6 = _flat(_section(text, 6))
    n_per_phase = G // 4 * 3                                   # every archetype but `flat`: 3 of 4, at every level
    assert f"is not `flat` ({n_per_phase} of the {G})" in s6
    assert "**the most expensive measured cell's per-unit rate in Q-297a's re-run, per arm, times a margin of 1.5**" in s6
    assert "**The re-check, before the screen runs:**" in s6 and "goes to the operator under E-326" in s6


def test_the_cost_check_finds_a_planted_figure(text: str) -> None:
    assert cost_problems(text.replace("T(2) = 44.29 hours", "T(2) = 44.39 hours"))
    assert cost_problems(text.replace("| 7.60 |", "| 7.70 |"))
    assert cost_problems(text.replace("I(2) + T(2) = 52.45 hours", "I(2) + T(2) = 51.45 hours"))
    assert cost_problems(text.replace("**At r10's rates F1 is in force**", "**At r10's rates F1 is not needed**"))


def test_the_cost_check_finds_a_dropped_or_an_extra_arm(text: str) -> None:
    rows = [ln for ln in _section(text, 6).splitlines() if ln.strip().startswith("| the re-read: the baselines' real")]
    assert len(rows) == 1
    assert any("no cost row" in p for p in cost_problems(text.replace(rows[0] + "\n", "")))
    extra = "  | the re-read: the stress arms' real paths | C u_r r_d | the finalists | 1.00 |\n"
    assert any("no formula" in p for p in cost_problems(text.replace(rows[0] + "\n", rows[0] + "\n" + extra)))
    counts = rows[0].replace("the six baselines", "the four baselines")
    assert any("six baselines" in p for p in cost_problems(text.replace(rows[0], counts)))


# ------------------------------------------------------------------------- the funded dollars and the archetypes


def _policy_root() -> dict:
    """P-16's registered state table, its file checked against the LF sha256 the vendored D-509 script fixes."""
    import json

    pin = re.search(r'^NOCLOSE_POLICIES_SHA256 = "([0-9a-f]{64})"', POLICY_PIN.read_text(encoding="utf-8"), re.M)
    assert pin, "a3_brk30_cb20.NOCLOSE_POLICIES_SHA256"
    raw = POLICY_FILE.read_bytes().replace(b"\r\n", b"\n")
    assert hashlib.sha256(raw).hexdigest() == pin.group(1), "the policy file is not the one D-509 fixes"
    return json.loads(raw.decode("utf-8"))[POLICY_ID]["root"]


def _decide(node: dict, state: dict) -> dict:
    """The table's leaf at `state`: each tier node takes its last tier whose threshold the state's value reaches, else
    its first (the vendored `RiskPolicy._leaf_at`'s walk, re-read here so that no vendored code is imported)."""
    while True:
        kind = node.get("type")
        if kind == "phase":
            node = node[state["phase"]] if state["phase"] in node else node["funded"]
        elif kind == "tiers":
            chosen = node["tiers"][0]["policy"]
            for tier in node["tiers"]:
                if float(state[node["on"]]) >= float(tier["from"]):
                    chosen = tier["policy"]
            node = chosen
        else:
            return node


#: the states section 3's S4 rule names: a fresh funded account, and every state a won opening enters
DRAWDOWN = 2000.0


def _fresh() -> dict:
    return {"phase": "funded", "balance": 0.0, "cushion": DRAWDOWN, "cushion_frac": 1.0, "days_in_state": 0,
            "win_days": 0, "line_gap": 1e12, "request_day": 0}


def funded_dollars() -> dict[str, float]:
    root = _policy_root()
    fresh = _decide(root, _fresh())
    opening, opening_rr = float(fresh["risk"]), float(fresh["rr"])
    won = 3 * opening                                      # the opening's gross win at its R
    afters = set()
    for bal in range(int(won) - 500, int(won) + 1, 50):    # every cost up to $500
        for cushion in (DRAWDOWN, float(bal)):
            for wd in (0, 1):
                st = dict(_fresh(), balance=float(bal), cushion=cushion, cushion_frac=cushion / DRAWDOWN,
                          days_in_state=1, win_days=wd)
                leaf = _decide(root, st)
                afters.add((float(leaf["risk"]), float(leaf["rr"])))
    assert len(afters) == 1, f"the after-opening decision is not one leaf over the declared states: {afters}"
    after, after_rr = afters.pop()
    return {"opening": opening, "opening_rr": opening_rr, "after": after, "after_rr": after_rr, "won": won}


def _fresh_legs() -> dict:
    import yaml

    return yaml.safe_load(PORTFOLIO.read_text(encoding="utf-8"))["state_policy"]["fresh"]


def test_s4s_dollars_are_the_registered_tables_rule(text: str) -> None:
    f = funded_dollars()
    legs = _fresh_legs()
    assert (f["opening"], f["opening_rr"]) == (float(legs["funded_risk"]), float(legs["funded_rr"]))
    assert f["opening_rr"] == 3 and f["won"] == 3 * f["opening"]           # the rule's "3 x $2,000"
    row = _flat(next(r.strip() for r in _section(text, 3).splitlines() if r.strip().startswith("| S4 |")))
    assert f"-- ${f['opening']:,.0f} at {f['opening_rr']:g}R, equal to `fv3_corrected_portfolio.yaml`'s" in row
    assert f"-- ${f['after']:,.0f} at {f['after_rr']:g}R at every such state" in row
    assert f"every balance from ${f['won'] - 500:,.0f} to ${f['won']:,.0f}" in row
    assert "u_xfa_day_budget" not in row and "modal" not in row, "no outcome statistic sets S4 (E-411 (2))"


def test_no_rule_reads_the_whole_window_budget_file(text: str) -> None:
    from extended import reader as R

    assert "vendor/stage2/results/u_xfa_day_budget.csv" not in R._deciding_files(text)
    for n in (3, 6, 7, 9, 10):
        assert "u_xfa_day_budget" not in _section(text, n), n
    ledger = _flat(_section(text, 2))
    for d in ("D-527", "D-423", "D-542", "D-598"):
        assert d in ledger, d
    assert "**chosen with the whole-window state table in view**" in ledger


def test_the_archetypes_are_grid_points_and_the_registered_triple(text: str) -> None:
    from extended import modes_terms as MT

    row = next(r.strip() for r in _section(text, 3).splitlines() if r.strip().startswith("| S2 |"))
    trip = {n: tuple(float(x) for x in (a, b, c)) for n, a, b, c in
            re.findall(r"`(\w+)` (\d(?:\.\d)?) / (\d(?:\.\d)?) / (\d(?:\.\d)?)", row)}
    assert list(trip) == ["flat", "table", "wide_eval", "flat_open"]
    grid = set(MT.grid_w())
    assert all(w in grid for t3 in trip.values() for w in t3)
    f = funded_dollars()
    assert trip["table"] == (float(_fresh_legs()["combine_rr"]), f["opening_rr"], f["after_rr"])
    assert max(w for t3 in trip.values() for w in t3) == 3.0          # S1's w_ref is the largest asked w
    assert "w_ref,s = min(3, w_max,s)" in _section(text, 3)
    assert "the opening the trade taken at exactly" in row          # m-12


def test_the_best_day_products_and_line(text: str) -> None:
    import yaml

    def find(d, key):
        if isinstance(d, dict):
            if key in d:
                return d[key]
            for v in d.values():
                got = find(v, key)
                if got is not None:
                    return got
        return None

    rules = yaml.safe_load(RULES.read_text(encoding="utf-8"))
    frac = float(find(rules, "combine_consistency_max_day_frac")["value"])
    target = float(find(rules, "combine_profit_target")["value"])
    s3 = _flat(_section(text, 3))
    line = frac * target
    assert f"0.55 x $3,000 = ${line:,.0f}" in s3 and (frac, target) == (0.55, 3000.0)
    row = next(r.strip() for r in _section(text, 3).splitlines() if r.strip().startswith("| S2 |"))
    w_eval = [float(a) for _, a in re.findall(r"`(\w+)` (\d(?:\.\d)?) / ", row)]
    for risk in (1000, 1500, 2000):
        prods = ", ".join(f"${risk * w:,.0f}" for w in w_eval)
        assert f"{prods} at ${risk:,.0f}" in s3, (risk, prods)
    below = sorted((risk, w) for risk in (1000, 1500, 2000) for w in set(w_eval) if risk * w <= line)
    assert below == [(1000, 1.0), (1000, 1.5), (1500, 1.0)]       # the text's "only ... sit at or below it"
    assert "`vendor/stage2/propedge/campaign/lockstep.py`" in s3 and "`survey_runner.PROTOCOL_PARAMS`" in s3


def test_the_risk_levels_sit_on_the_stop_bands_rows(text: str) -> None:
    with STOP_BAND_FILE.open(encoding="utf-8", newline="") as f:
        rows = [r for r in csv.DictReader(f) if r.get("market") == "NQ"]
    risks = {r["state"]: float(r["risk"]) for r in rows}
    row = next(r.strip() for r in _section(text, 3).splitlines() if r.strip().startswith("| S3 |"))
    levels = sorted({float(x.replace(",", "")) for x in re.findall(r"\$(\d,\d{3})", row.split("|")[5])})
    assert len(levels) == 3
    assert risks["combine"] in levels and risks["funded_below_2000"] == levels[0]
    assert levels[-1] == funded_dollars()["opening"]


def test_the_lifts_power_figures(text: str) -> None:
    z = NormalDist().inv_cdf
    w = 0.46
    one = (z(1 - 0.025) + z(0.8)) ** 2 * w * (1 - w) / 0.02 ** 2
    s10 = _flat(_section(text, 10))
    assert f"**{math.ceil(one)} independent trades for one trigger" in s10
    assert f"**{math.ceil(2 * one)} trades each to compare two triggers**" in s10


def test_the_plateaus_tolerance_is_computable() -> None:
    from extended import plateau as PL

    assert math.isfinite(PL.critical_value(0.05, 2, 16))


# ------------------------------------------------------------------------------------------------ the seed block


def test_the_block_is_the_texts_only_seed_literal_in_section_12s_rows(text: str) -> None:
    assert set(re.findall(r"\b20\d{6}\b", text)) == {str(s) for s in SEED_BLOCK}
    s12 = _section(text, 12)
    assert re.findall(r"^\| (\d{8}) \|", s12, flags=re.M) == [str(s) for s in SEED_BLOCK]
    rest = text.replace(s12, "")
    assert not re.search(r"\b20\d{6}\b", rest), "a seed literal outside section 12's table"


def test_no_other_declaration_holds_the_block() -> None:
    lit = re.compile(r"\b(?:" + "|".join(str(s) for s in SEED_BLOCK) + r")\b")
    others = [f.relative_to(ROOT).as_posix() for f in sorted((ROOT / "prereg").glob("*.md"))
              if f != DECLARATION and lit.search(_lf(f))]
    assert others == [], others


def test_the_block_is_not_a_three_way_block() -> None:
    from extended import three_way_seeds as TWS

    assert not any(TWS.in_block(s) for s in SEED_BLOCK)


_BLOCK_RE = r"(" + "|".join(str(s) for s in SEED_BLOCK) + r")"
_BLOCK_BYTES = re.compile(rb"(?<![0-9])(" + "|".join(str(s) for s in SEED_BLOCK).encode() + rb")(?![0-9])")


def _git_hits(repo: Path) -> set[str]:
    out = _git("grep", "-IlwE", _BLOCK_RE, cwd=repo, check=False).stdout
    return {ln.strip() for ln in out.splitlines() if ln.strip()}


def _working_hits(base: Path) -> set[str]:
    """Every file git can commit: tracked, and untracked files not git-ignored; binaries skipped."""
    out = _git("ls-files", "-z", "--cached", "--others", "--exclude-standard", cwd=base).stdout
    found = set()
    for rel_s in sorted({r for r in out.split("\0") if r}):
        p, rel = base / rel_s, Path(rel_s)
        if not p.is_file() or SKIP_DIRS & set(rel.parts[:-1]) or VENDOR_DATA in p.parents:
            continue
        try:
            data = p.read_bytes()
        except OSError:
            continue
        if b"\0" not in data[:8192] and _BLOCK_BYTES.search(data):
            found.add(rel.as_posix())
    return found


def test_the_block_nowhere_else() -> None:
    if not (ROOT / ".git").exists():
        pytest.skip("no git here")
    allowed = set(DECLARED_USES) | set(QUOTED_USES)
    tracked, working = _git_hits(ROOT), _working_hits(ROOT)
    assert tracked <= allowed, sorted(tracked)
    assert working <= allowed, sorted(working)
    assert DECLARED_USES[0] in working, "the scan must find the draft's own table (positive control)"


_BLOCK_GIT_RE = r"(^|[^0-9])(" + "|".join(str(s) for s in SEED_BLOCK) + r")([^0-9]|$)"


def _history_hits(repo: Path) -> set[str]:
    """Every path whose change adds or removes a literal of the block, in any ref's history (`git log --all -G`)."""
    out = _git("log", "--all", "-G", _BLOCK_GIT_RE, "--name-only", "--format=", cwd=repo, check=False).stdout
    return {ln.strip() for ln in out.splitlines() if ln.strip()}


def test_the_block_in_no_refs_history_but_its_uses() -> None:
    """Every commit of every ref (each branch tip's literals were added by some such commit, a root commit's too)."""
    if not (ROOT / ".git").exists():
        pytest.skip("no git here")
    allowed = set(DECLARED_USES) | set(QUOTED_USES)
    hits = _history_hits(ROOT)
    assert hits <= allowed, sorted(hits)


def test_the_history_scans_find_a_planted_seed(tmp_path: Path) -> None:
    _git("init", "-q", cwd=tmp_path)
    _git("config", "user.email", "t@example.invalid", cwd=tmp_path)
    _git("config", "user.name", "t", cwd=tmp_path)
    (tmp_path / "a.md").write_text("nothing here\n", encoding="utf-8")
    _git("add", "a.md", cwd=tmp_path)
    _git("commit", "-qm", "one", cwd=tmp_path)
    (tmp_path / "a.md").write_text(f"a seed {SEED_BLOCK[4]} here\n", encoding="utf-8")
    _git("commit", "-qam", "two", cwd=tmp_path)
    (tmp_path / "a.md").write_text("removed again\n", encoding="utf-8")
    _git("commit", "-qam", "three", cwd=tmp_path)
    assert _history_hits(tmp_path) == {"a.md"}                # added and removed again: the history still shows it
    (tmp_path / "b.md").write_text(f"a near miss {SEED_BLOCK[4]}1\n", encoding="utf-8")
    _git("add", "b.md", cwd=tmp_path)
    _git("commit", "-qm", "four", cwd=tmp_path)
    assert _history_hits(tmp_path) == {"a.md"}


def test_the_scans_find_a_planted_seed(tmp_path: Path) -> None:
    _git("init", "-q", cwd=tmp_path)
    (tmp_path / "x.md").write_text(f"a seed {SEED_BLOCK[3]} here\n", encoding="utf-8")
    (tmp_path / "y.txt").write_text(f"not a seed: {SEED_BLOCK[3]}1 nor 1{SEED_BLOCK[3]}\n", encoding="utf-8")
    (tmp_path / "run.log").write_text(f"an untracked log naming {SEED_BLOCK[5]}\n", encoding="utf-8")
    (tmp_path / ".gitignore").write_text("scratch/\n", encoding="utf-8")
    (tmp_path / "scratch").mkdir()
    (tmp_path / "scratch" / "backup.md").write_text(f"ignored {SEED_BLOCK[2]}\n", encoding="utf-8")
    _git("add", "x.md", "y.txt", cwd=tmp_path)
    assert _git_hits(tmp_path) == {"x.md"}
    assert _working_hits(tmp_path) == {"x.md", "run.log"}


def test_a_planted_second_literal_is_found(text: str) -> None:
    t = text + "\nA planted 20991234.\n"
    assert set(re.findall(r"\b20\d{6}\b", t)) != {str(s) for s in SEED_BLOCK}


@pytest.fixture(scope="module")
def fold():
    """The three-way design test's folder and H4's widened evaluator, loaded from their files, never copied."""
    folder = _load(THREE_WAY_TEST, "three_way_design_folder_for_q297")._Folder
    widened = _load(H4_TEST, "h4_draft_widened_for_q297")._Widened
    targets = {_PREFIX, _PREFIX * 10, *SEED_BLOCK}

    def hits(source: str) -> list[int]:
        try:
            with warnings.catch_warnings():
                warnings.simplefilter("ignore")
                tree = ast.parse(source)
        except SyntaxError:
            return []
        f, w = folder(targets), widened(targets)
        f.visit(tree)
        w.visit(tree)
        return sorted(set(f.lines) | set(w.lines))

    return hits


def test_the_fold_finds_the_construction_only_here(fold) -> None:
    found = set()
    for f in _git("ls-files", "*.py").stdout.splitlines():
        p = ROOT / f
        if p.is_file() and VENDOR_DATA not in p.parents and fold(p.read_text("utf-8", errors="replace")):
            found.add(f)
    if _git("ls-files", THIS).stdout.strip():
        assert THIS in found, "the fold must find this file's own construction of the block (positive control)"
    assert found <= set(DERIVED_USES), f"the block is built by arithmetic outside its declared uses: {found}"


@pytest.mark.parametrize("src", [
    "P = 2026 * 1000 + 370\nS = P * 10 + 3\n",
    'S = int("2026370" + "3")\n',
    "S = sum([20263000, 702])\n",
])
def test_the_fold_sees_a_planted_construction(fold, src: str) -> None:
    assert fold(src), src


def test_the_fold_ignores_a_near_miss(fold) -> None:
    assert fold("Q = 2026 * 1000 + 371\nR = int('2026371' + '3')\nT = 'P = 2026 * 1000 + 370'\n") == []


# ------------------------------------------------------------------------------------------------ the cited hashes


def test_the_cited_hashes_hold(text: str) -> None:
    """The red team's m-6: every hash the text cites, checked against its file."""
    f13_blob, f13_lf = "61afea3", "a4b7b9fe18031f0c3994458a60da175e8b275dc141c133724251c36292459c07"
    h4_lf = "a2c1408e8f22a3d4926248a3bf53f311f65234ce1e15399dc378ed35d4aa913c"
    raw = {"results/w42_r2_values.csv": "9781e165e1e5840d7d5e8806dda962ec67c2df7ee2e25ede466aa92dbea8afb5",
           "results/search_calendar.csv": "dfd75dadb697349eea547fc88c1bb18b50828a2e60ac6496366e0e5f4da9a3ba",
           "results/h4_registered_constants.csv": "7c3884f5445f37be09a09dd838150d34ff468636775a24f96e894e76de1dc413",
           "results/s1_range.csv": "a9fb2b6ff616de4c9b1036ee016774313c684e6a7d8d4e26dbe04f9525feffe6"}
    for h in (f13_blob, f13_lf, h4_lf, *raw.values()):
        assert h in text, h
    if (ROOT / ".git").exists():
        blob = subprocess.run(["git", "cat-file", "-p", f13_blob], cwd=ROOT, capture_output=True, check=True).stdout
        assert hashlib.sha256(blob.replace(b"\r\n", b"\n")).hexdigest() == f13_lf
    h4 = (ROOT / "prereg" / "H4_rebaseline.md").read_bytes().replace(b"\r\n", b"\n")
    assert hashlib.sha256(h4).hexdigest() == h4_lf
    for rel, sha in raw.items():
        p = ROOT / rel
        if not p.is_file():
            assert rel == "results/s1_range.csv", f"{rel} is missing"   # git-ignored, written by a run
            continue
        assert hashlib.sha256(p.read_bytes()).hexdigest() == sha, rel


# ------------------------------------------------------------------------------------------------ the never-lines


def test_no_held_out_read(text: str) -> None:
    from extended import reader as R

    assert R.declared_purposes(text) == frozenset(), "a design search names no held-out purpose"
    assert not re.search(r"^\W*Judged-block reads:", text, re.M)
    body = _unfenced(text)
    seen = 0
    for sent in re.split(r"(?<=\.)\s+(?=[A-Z*(`])", _flat(body)):
        for d in re.findall(r"\b\d{4}-\d{2}-\d{2}\b", sent):
            if d >= RECORD_DATES_FROM or d <= SEARCH_LAST:
                continue
            seen += 1
            assert d in (HELD_FIRST, HELD_LAST, CONFIRM), f"a date after the search years that is no declared bound: {d}"
            assert UNREAD.search(sent), sent[:200]
    assert seen >= 3
    assert "Nothing of this search reads the held-out years." in _flat(text)


def test_a_planted_held_out_date_is_found(text: str) -> None:
    planted = text.replace("**The longest horizon read here:", "We read 2025-03-03 here. **The longest horizon read here:")
    with pytest.raises(AssertionError):
        test_no_held_out_read(planted)


# ------------------------------------------------------------------------------------------------ the deciding files


def test_the_deciding_files_are_present_and_cover_the_import_closure(text: str) -> None:
    from extended import reader as R, survey as SV

    files = R._deciding_files(text)
    assert files and len(files) == len(set(files))
    for f in files:
        assert (ROOT / f).is_file(), f
    fs = set(files)
    for need in ("extended/ts_news.py", "extended/tier1_window.py", "extended/dll_election.py",
                 "vendor/stage2/results/state_policy_v12_noclose_policies.json", "extended/h3d_rules.py",
                 "results/w42_r2_values.csv",
                 "extended/survey_route.py", "extended/triggers.py", "extended/plateau.py"):
        assert need in fs, need
    for f in sorted(fs):
        if f.startswith("extended/") and f.endswith(".py") and not f.endswith("__init__.py"):
            for src in SV.closure_files(f[:-3].replace("/", ".")).values():
                rel = Path(src).resolve().relative_to(ROOT.resolve()).as_posix()
                assert rel in fs, f"{f} imports {rel}, which the deciding-files line omits"


def test_the_draft_is_tied_to_this_test() -> None:
    lines = [ln.split("\t") for ln in _lf(TIES).splitlines() if ln and not ln.startswith("#")]
    assert ["prereg/DRAFT_F-XX_combined_survey.md", THIS] in lines
    assert DECLARATION.name in Path(__file__).read_text(encoding="utf-8")
