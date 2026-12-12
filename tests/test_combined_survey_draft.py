"""Q-297: the combined survey's draft (`prereg/DRAFT_F-XX_combined_survey.md`) -- its form, its count, its cost, its
funded dollars, its seed block and its never-lines, read from the text alone (F-15's guard pattern,
`tests/test_ts15_draft.py`; F-13's seed scans and fold, `tests/test_f13_draft.py`).

* **The form:** the design-search template's sixteen headings in order, its marker, the template's pinned LF sha256;
  the reader's `design_search_problems` empty (one market line, one firm line, one deciding-files line), with planted
  controls; every one of E-410's rulings mapped to a section.
* **The count (section 13, E-410 (9)):** each searched lever's level count read from section 3's table and the text
  equals the product's factor; `k_cells` = 2 x 3 x 4 x 2 x 2 = 96 written as a product and a number in sections 0, 6
  and 13; the latency bound 96 + 4 = 100; F-15's 124 and F-14's 372 carried (each held to F-15's own pinned text), in
  all 596; a planted miscount is found.
* **The cost (section 6, E-333):** every phase's hours, S, T(1), T(2), I(2), the chain and the fallbacks' savings
  recomputed from `results/f13_pilot_cost_r10.csv` by the formulas the text writes, each within 0.005 hours of the
  text; T(2) under the 40-hour line and the chain under 48; the cost file's raw sha256 the cited one; a planted
  figure is found.
* **The funded dollars and the archetypes (section 3):** S4's opening and after-opening dollars recomputed from P-16's
  rows of `vendor/stage2/results/u_xfa_day_budget.csv`; the state-table archetype's opening and after w equal P-16's
  opening R and its modal leaf's R; every archetype w a point of RD-05's grid; the risk levels' middle and low ends
  the stop band's Combine and funded rows; the lift's power figures.
* **The seed block:** the text's only seed-shaped literals are section 12's ten rows, in order; no other declaration
  and no other tracked or committable file holds one; not a three-way block; the fold over every tracked `.py` finds
  the arithmetic only here; planted literals and constructions are found, a near miss is not.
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
BUDGET_FILE = ROOT / "vendor" / "stage2" / "results" / "u_xfa_day_budget.csv"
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

#: the grid's factors, in section 6's order, with the count section 3 and the text must give each
FACTORS = (("T1", 2), ("S3", 3), ("archetype", 4), ("A14", 2), ("A15/A17", 2))
#: the latency cells' bound: at most C finalists, each at two shorter latencies
C_FINALISTS, LATENCIES = 2, 2
F15_VARIANTS, F14_VARIANTS = 124, 372
#: the cost's declared counts (section 6) and the lines (E-326: 48 hours; T(2) at most 48 less a fifth)
G, M, C, N_PLATEAU, SEEDS_SCREEN, SEEDS_DECIDING, SEEDS_REREAD = 96, 8, 2, 3, 16, 16, 64
STRIDE_SCREEN, STRIDE_DECIDING = 10, 5
COST_LINE_H, CHAIN_LINE_H, TOL_H = 40.0, 48.0, 0.005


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
    assert "**the H3-D placeholder**" in _section(text, 9)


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
    t1 = rows["T1"]
    out["T1"] = len(re.findall(r"`(p14|rl3)`: ", t1))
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
    lat = C_FINALISTS * LATENCIES
    bound = prod + lat
    if (f"{prod} + {lat} = {bound}, the latency cells at most {C_FINALISTS} x {LATENCIES} = {lat}"
            not in _flat(_section(t, 13))):
        out.append("the latency bound")
    total = bound + F15_VARIANTS + F14_VARIANTS
    if f"**in all {bound} + {F15_VARIANTS} + {F14_VARIANTS} = {total}**" not in flat:
        out.append("the carried sum")
    for want in (f"62 x 2 = {F15_VARIANTS}", f"62 x 6 = {F14_VARIANTS}", f"2 x 3 x 4 x 2 x 2 = {prod} cells"):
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
    assert count_problems(text.replace("**k_cells** = 2 x 3 x 4 x 2 x 2 = **96**", "**k_cells** = 2 x 3 x 4 x 2 x 2 = **97**"))
    assert count_problems(text.replace("`flat_open` 1.5 / 1 / 1", "`flat_open`"))          # an archetype dropped
    assert count_problems(text.replace("100 + 124 + 372 = 596", "100 + 124 + 372 = 586"))


# ------------------------------------------------------------------------------------------------ the cost


def _cost() -> dict[str, float]:
    rows = {}
    with COST_FILE.open(encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f):
            rows[(r["kind"], r["label"], r["metric"])] = float(r["value"]) if r["value"] else None

    def pu(label: str) -> float:
        return rows[("call", label, "wall_s")] / rows[("call", label, "units")]

    d_s, r_s, b_s = pu("design:screen"), pu("real:screen"), pu("baselines:screen")
    d_d, r_d, b_d = pu("design:deciding"), pu("real:deciding"), pu("baselines:deciding")
    t = rows[("call", "table:design", "wall_s")] + rows[("call", "prune:screen", "wall_s")]
    w_ = rows[("call", "world", "wall_s")]
    import json

    n = int(json.loads((COST_FILE.parent / (COST_FILE.name + ".manifest.json")).read_text("utf-8"))
            ["parameters"]["all_starts"])
    n10, n5 = math.ceil(n / STRIDE_SCREEN), math.ceil(n / STRIDE_DECIDING)
    u_s, u_d, u_r = SEEDS_SCREEN * n10, SEEDS_DECIDING * n5, SEEDS_REREAD * n5
    u_p = u_d
    ph = {
        "the screen": G * (t + u_s * (d_s + r_s)),
        "the baselines at the screen": u_s * b_s,
        "the baselines' real path": u_s * b_s * r_s / d_s,
        "the deciding size": M * u_d * (d_d + r_d) + u_d * b_d,
        "the re-read": C * u_r * (d_d + r_d) + u_r * b_d,
        "the latency probes": C * 2 * (t + u_r * (d_d + r_d)),
        "the plateau": C * N_PLATEAU * (t + u_p * d_d) + u_p * b_d,
        "the stress arms": C * 2 * u_d * d_d,
        "the flatten stress": C * u_d * d_d + u_d * b_d,
    }
    s = sum(ph.values())

    def tw(total: float, w: int) -> float:
        return (total / w + w_ * (w + 3) / 2) / 3600

    from extended import h4_audit as HA, resolution_range as RR

    n_i = _sample("identity/screen_identity.py")
    n_c = _sample("identity/stop_column_check.py")
    checks = [w_, n10 * HA.H4_J * b_d, (n_i + 2) * (t + u_s * d_s), (n_c + 2) * t, 5 * RR.MAP_K_POINTS * t]
    i2 = sum(v / 2 + w_ * (2 + 3) / 2 for v in checks) / 3600
    f1 = G * u_s * r_s
    f2 = C * 2 * (u_r - u_d) * (d_d + r_d)
    out = {f"phase:{k}": v / 3600 for k, v in ph.items()}
    out.update({"S": s / 3600, "T1": tw(s, 1), "T2": tw(s, 2), "I2": i2, "chain": tw(s, 2) + i2,
                "F1": f1 / 3600, "T2_F1": tw(s - f1, 2), "F2": f2 / 3600, "T2_F1F2": tw(s - f1 - f2, 2), "N": n})
    return out


def _sample(rel: str) -> int:
    tree = ast.parse((ROOT / rel).read_text(encoding="utf-8"))
    for node in tree.body:
        if isinstance(node, ast.Assign) and any(getattr(x, "id", "") == "SAMPLE" for x in node.targets):
            return int(ast.literal_eval(node.value))
    raise AssertionError(f"{rel}: no SAMPLE")


def cost_problems(t: str) -> list[str]:
    c = _cost()
    s6 = _section(t, 6)
    flat = _flat(s6)
    out = []
    for key, v in c.items():
        if not key.startswith("phase:"):
            continue
        m = re.search(r"^\s*\| " + re.escape(key[6:]) + r" \| [^|]+ \| [^|]+ \| ([\d.]+) \|$", s6, flags=re.M)
        if not m or abs(float(m.group(1)) - v) > TOL_H:
            out.append(f"{key}: {m.group(1) if m else None} against {v:.4f}")
    pats = {
        "S": r"S = ([\d.]+) hours serial",
        "T1": r"T\(1\) = ([\d.]+) hours",
        "T2": r"(?<!\+ )T\(2\) = ([\d.]+) hours",
        "I2": r"I\(2\) = ([\d.]+) hours",
        "chain": r"I\(2\) \+ T\(2\) = ([\d.]+) hours",
        "F1": r"G u_s r_s = ([\d.]+) hours serial",
        "T2_F1": r"puts T\(2\) at ([\d.]+) hours; \*\*what it costs:\*\* the screen",
        "F2": r"\(d_d \+ r_d\) = ([\d.]+) hours serial",
        "T2_F1F2": r"after F1, puts T\(2\) at ([\d.]+) hours",
    }
    for key, pat in pats.items():
        m = re.findall(pat, flat)
        if len(m) != 1 or abs(float(m[0]) - c[key]) > TOL_H:
            out.append(f"{key}: {m} against {c[key]:.4f}")
    if f"the calendar's {c['N']} starts" not in flat:
        out.append("the start count")
    return out


def test_the_cost_projection_is_the_files_arithmetic(text: str) -> None:
    assert hashlib.sha256(COST_FILE.read_bytes()).hexdigest() == COST_RAW_SHA
    assert COST_RAW_SHA in text
    assert cost_problems(text) == []
    c = _cost()
    assert c["T2"] <= COST_LINE_H, c["T2"]
    assert c["chain"] <= CHAIN_LINE_H, c["chain"]
    assert c["T2_F1F2"] < c["T2_F1"] < c["T2"]


def test_the_cost_check_finds_a_planted_figure(text: str) -> None:
    assert cost_problems(text.replace("T(2) = 39.10 hours", "T(2) = 39.20 hours"))
    assert cost_problems(text.replace("| 38.46 |", "| 38.56 |"))
    assert cost_problems(text.replace("I(2) + T(2) = 45.78 hours", "I(2) + T(2) = 44.78 hours"))


# ------------------------------------------------------------------------- the funded dollars and the archetypes


def _p16(section: str) -> list[dict[str, str]]:
    with BUDGET_FILE.open(encoding="utf-8", newline="") as f:
        return [r for r in csv.DictReader(f) if r["design"] == "p16" and r["arm"] == "verdict"
                and r["section"] == section]


def _leaf(name: str) -> tuple[float, float]:
    m = re.fullmatch(r"(?:funded|paid) \$([\d,]+) ([\d.]+)R", name)
    assert m, name
    return float(m.group(1).replace(",", "")), float(m.group(2))


def funded_dollars() -> dict[str, float]:
    op = {r["measure"]: float(r["value"]) for r in _p16("opening_trade") if r["group"] == "opened"}
    risk, rr = op["policy_risk_p50"], op["policy_rr_p50"]
    assert op["policy_risk_p10"] == risk == op["policy_risk_p90"]
    leaves = {r["group"]: float(r["value"]) for r in _p16("table_leaves") if r["measure"] == "share_of_funded_days"}
    opening = next(k for k in leaves if k.startswith("funded ") and _leaf(k) == (risk, rr))
    funded = max((k for k in leaves if k.startswith("funded ") and k != opening), key=leaves.get)
    paid = max((k for k in leaves if k.startswith("paid ") and k != "paid no trade"), key=leaves.get)
    return {"opening": risk, "opening_rr": rr, "after": _leaf(funded)[0], "after_rr": _leaf(funded)[1],
            "paid": _leaf(paid)[0]}


def test_s4s_dollars_are_p16s_state_table(text: str) -> None:
    f = funded_dollars()
    assert f["after"] == f["paid"]
    row = _flat(next(r.strip() for r in _section(text, 3).splitlines() if r.strip().startswith("| S4 |")))
    assert f"`policy_risk_p50` of P-16's `verdict` rows, ${f['opening']:,.0f})" in row
    assert f"both ${f['after']:,.0f}" in row


def test_the_archetypes_are_grid_points_and_the_state_tables_triple(text: str) -> None:
    from extended import modes_terms as MT

    row = next(r.strip() for r in _section(text, 3).splitlines() if r.strip().startswith("| S2 |"))
    trip = {n: tuple(float(x) for x in (a, b, c)) for n, a, b, c in
            re.findall(r"`(\w+)` (\d(?:\.\d)?) / (\d(?:\.\d)?) / (\d(?:\.\d)?)", row)}
    assert list(trip) == ["flat", "table", "wide_eval", "flat_open"]
    grid = set(MT.grid_w())
    assert all(w in grid for t3 in trip.values() for w in t3)
    f = funded_dollars()
    assert trip["table"][1] == f["opening_rr"] and trip["table"][2] == f["after_rr"]
    assert max(w for t3 in trip.values() for w in t3) == 3.0          # S1's w_ref is the largest asked w
    assert "w_ref,s = min(3, w_max,s)" in row.replace("|", " ") or "w_ref,s = min(3, w_max,s)" in _section(text, 3)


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
    tracked, working = _git_hits(ROOT), _working_hits(ROOT)
    assert tracked <= set(DECLARED_USES), sorted(tracked)
    assert working <= set(DECLARED_USES), sorted(working)
    assert DECLARED_USES[0] in working, "the scan must find the draft's own table (positive control)"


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
                 "vendor/stage2/results/u_xfa_day_budget.csv", "results/w42_r2_values.csv",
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
