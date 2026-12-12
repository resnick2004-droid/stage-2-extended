"""Q-296: F-15's pinned text (`prereg/F-15_trigger_screen_w1.md`, E-400) -- its counts, its power arithmetic, its
calibration's teeth and its seed block, read from the text alone (section 17a item 9: "a new draft test of this text,
section 10's figures and section 8's counts recomputed from the formulas, the seed block found nowhere else").
`tests/test_ts_draft.py` stays F-14's, on F-14's unchanged pinned text; this file takes over the seed guard the
gatekeeper wrote at the pin (`tests/test_ts15_seed.py`, removed: its four tests are here, unchanged in substance).

* **The count (section 8, change 2):** each category's settings equal the product of its axes' level counts, and its
  variants its settings times the **two** brackets (k {k_1, k_2} x w {1}), both as section 6.9's table writes them and
  as each section's `**a x b = n settings; x 2 brackets = N variants.**` line; the totals 62 and 124, the plain words,
  section 8's k_cells and the exposure (every variant exposed) equal the sums; the build's grid
  (`extended.ts_screen.declared_grid`) is the table's; a planted miscount is found.
* **The calibration's counts (change 2):** four (world, bracket) cells, 4 x 2,000 replicates, stream 6's three cells on
  disjoint index ranges (3 x 2,000 indices), eight streams, 7 pass-line checks and 6 mutation reads -- each recomputed
  from the build's own lists (`extended.ts_calibration`), so the text and the build agree; W4's sizes are the build's.
* **The power arithmetic (section 10):** every n_req, z, MDE and power figure equals the formula, recomputed with the
  standard library's normal law; the scaling sentences (11,988 / 4,906, the 0.76 ratio) and the later exam's figures;
  section 15's bound (62 x 2 x 500 seconds); a planted wrong figure is found.
* **The calibration's teeth (section 17):** mutations (i) and (ii) fail the band by the declared argument (the design
  effect, the shifted week clusters), the thresholds and mu0's error as written; a right SE sits inside the band.
* **The seed block:** the text's only seed-shaped literal is section 14's one row in the form `ts_screen._block_from`
  reads; no other declaration and no other tracked file holds it; it is neither F-14's block nor a three-way block; a
  planted second literal is found.
* **The never lines:** LF text; no six- or seven-digit number, no dollar figure, no declared reader purpose, no
  design-search marker or heading; every held-out or confirmation-window date sits in a sentence that refuses or never
  reads it.

Text only: no bar, no engine, no outcome.
"""
from __future__ import annotations

import math
import re
import shutil
from pathlib import Path
from statistics import NormalDist

import pytest

pytestmark = pytest.mark.records  # Q-240: reads a records file (scripts/records_scan.py)

ROOT = Path(__file__).resolve().parents[1]
DECLARATION = ROOT / "prereg" / "F-15_trigger_screen_w1.md"
F14 = ROOT / "prereg" / "F-14_trigger_screen.md"

#: the seed block the gatekeeper wrote at the pin (section 14), by arithmetic: no literal of it in this file
_PREFIX = 2026 * 1000 + 227
SEED_BLOCK = (_PREFIX * 10 + 5,)
#: the files besides the declaration that may hold a literal of the block (none: the code reads it from the text)
DECLARED_USES: tuple[str, ...] = ()
#: E-408: the variants ledger may hold the block only as an F-15 row's top-level `seed` (checked field by field in
#: `test_the_block_nowhere_else_tracked`); named here so the declaration lint reads it as a declared use
LEDGER_USE = "results/variants.jsonl"

CATEGORIES = ("pdhl", "vwap", "sweep", "p14", "rl3", "gap", "ext", "vsurge")
BRACKETS = 2 * 1                                       # k {k_1, k_2} x w {1}
LEVEL, POWER, DELTA = 0.025, 0.80, 0.04
N_LIST = 4
R_REPS, LEVELS, BAND_Z = 2000, (0.05, 0.01), 2.576
W1_TRADES, W1_RHO, W2_WEEK_SHARE, W2_WEEKS = 5, 0.3, 0.5, 104

_ROW = r"^\|\s*(\d{8})\s*\|\s*the screen's one block"


def _text(path: Path = DECLARATION) -> str:
    return path.read_text(encoding="utf-8")   # universal newlines (a CRLF checkout reads as LF)


def _section(t: str, head: str) -> str:
    i = t.index(head)
    j = t.find("\n## ", i + 1)
    return t[i:] if j < 0 else t[i:j]


def _subsection(t: str, head: str) -> str:
    i = t.index(head)
    j = min(x for x in (t.find("\n### ", i + 1), t.find("\n## ", i + 1), len(t)) if x >= 0)
    return t[i:j]


def _flat(s: str) -> str:
    return re.sub(r"\s+", " ", s)


def _z(m: int) -> float:
    return NormalDist().inv_cdf(1 - LEVEL / m)


def n_req(m: int) -> float:
    return ((_z(m) + NormalDist().inv_cdf(POWER)) / DELTA) ** 2


def mde(m: int, n: float) -> float:
    return (_z(m) + NormalDist().inv_cdf(POWER)) / math.sqrt(n)


def power(m: int, n: float) -> float:
    return NormalDist().cdf(DELTA * math.sqrt(n) - _z(m))


# ------------------------------------------------------------------------------------------------ the count

TABLE_ROW = re.compile(r"^\| `(\w+)` \| ([^|]+) \| ([\d x ]+) \| (\d+) \| (\d+) \| (\d+) \|", re.M)
GRID_LINE = re.compile(r"\*\*([\d x ]+) = (\d+) settings; x (\d+) brackets = (\d+) variants\.\*\*")


def count_problems(t: str) -> list[str]:
    out = []
    rows = {m.group(1): m for m in TABLE_ROW.finditer(_section(t, "### 6.9 The table"))}
    if tuple(rows) != CATEGORIES:
        out.append(f"the table's categories are {tuple(rows)}")
    settings, variants = {}, {}
    for name, m in rows.items():
        levels = [len([x for x in re.search(r"\{([^}]*)\}", a).group(1).split(",") if x.strip()])
                  for a in m.group(2).split(";") if a.strip()]
        factors = [int(x) for x in m.group(3).split("x")]
        s, v, e = int(m.group(4)), int(m.group(5)), int(m.group(6))
        if levels != factors or math.prod(factors) != s or s * BRACKETS != v or e != v:
            out.append(f"{name}: axes {levels}, product {factors}, {s} settings, {v} variants, {e} exposed")
        settings[name], variants[name] = s, v
    for k, name in enumerate(CATEGORIES, start=1):
        g = GRID_LINE.findall(_flat(_subsection(t, f"### 6.{k} `{name}`")))
        if len(g) != 1:
            out.append(f"{name}: its section has {len(g)} grid lines")
            continue
        prod, s, b, v = g[0]
        if (math.prod(int(x) for x in prod.split("x")) != int(s) or int(b) != BRACKETS or int(s) * int(b) != int(v)
                or int(s) != settings.get(name) or int(v) != variants.get(name)):
            out.append(f"{name}: its section's line disagrees with the table")
    st, vt = sum(settings.values()), sum(variants.values())
    flat = _flat(t)
    want = [f"**The totals: {st} settings and {vt} variants in eight categories ({st} x {BRACKETS} = {vt}); {vt} "
            f"exposed and 0 confirmable",
            f"eight categories, {st} settings, {vt} variants in all",
            f"for every variant -- all {vt} of the {vt} --",
            f"**k_cells** = {st} x {BRACKETS} = **{vt}** --",
            f"in all 8 + 48 + 16 + 16 + 12 + 8 + 8 + 8 = {st} x {BRACKETS} = **{vt}** (F-14: {st} x 6 = 372)"]
    for w in want:
        if w not in flat:
            out.append(f"the text lacks {w!r}")
    per = {n: f"`{n}` {settings.get(n)} x 2 = {variants.get(n)}" for n in CATEGORIES}
    s2 = _flat(_section(t, "## Changes from F-14"))
    for n, w in per.items():
        if w not in s2:
            out.append(f"change 2 lacks {w!r}")
    return out


def test_the_count_holds():
    assert count_problems(_text()) == []


def test_the_count_check_finds_a_planted_miscount():
    t = _text()
    for a, b in (("| 2 x 3 x 2 x 2 | 24 | 48 | 48 |", "| 2 x 3 x 2 x 2 | 24 | 46 | 46 |"),
                 ("| 2 x 3 x 2 x 2 | 24 | 48 | 48 |", "| 2 x 3 x 2 x 2 | 24 | 144 | 144 |"),
                 ("b {1, 2, 3}; event {beyond", "b {1, 2, 3, 4}; event {beyond"),
                 ("**k_cells** = 62 x 2 = **124**", "**k_cells** = 62 x 2 = **122**"),
                 ("| 3 x 2 | 6 | 12 | 12 |", "| 3 x 2 | 6 | 12 | 10 |")):
        assert t.count(a) == 1, a
        assert count_problems(t.replace(a, b)), b


def test_the_builds_grid_is_the_tables():
    from extended import ts_screen as TSS

    grid = TSS.declared_grid(_text())
    assert tuple(c for c, _ in grid) == CATEGORIES and len(TSS.variants(grid)) == 124 == len(TSS.variants())
    assert TSS.WS == (1.0,) and len(TSS.K_NAMES) * len(TSS.WS) == BRACKETS


def test_the_calibrations_counts_are_the_builds():
    """Change 2's calibration counts, each recomputed from the build's lists."""
    from extended import ts_calibration as CAL
    from extended import ts_screen as TSS

    s2 = _flat(_section(_text(), "## Changes from F-14"))
    cells = sum(len(CAL.BRACKETS[w]) for w in CAL.WORLDS)
    assert cells == 4 and "W4 x {1} = **4** (F-14: 2 + 2 + 1 = 5)" in s2
    assert f"replicates 4 x 2,000 = **{cells * R_REPS:,}**" in s2
    n0 = len(TSS.NULL_MEAN_CELLS)
    assert n0 == 3 and f"over 3 x 2,000 = {n0 * R_REPS:,} indices" in s2
    assert len(TSS.STREAMS) == 8 and "**streams 8** (F-14:" in s2
    checks = sum(3 if v == "both" else 1 for v in CAL.DECLARED_CHECKS.values())
    assert checks == 7 and "= 3 + 3 + 1 = **7 checks**" in s2
    reads = sum(len(ws) for _, ws in CAL.MUTATIONS.values())
    assert reads == 6 and "each at w = 1 = 2 + 1 + 1 + 2 = **6**" in s2
    # W4's sizes: the text's, the build's
    s17 = _flat(_section(_text(), "## 17. The build"))
    assert CAL.W4_DRIFT == 0.2 and CAL.SIGMA_CALM / 20 == CAL.W4_DRIFT
    assert "**a drift of +0.2 ticks a minute in every session and every minute of 2020, and of -0.2 in" in s17
    assert "**its side drawn long with probability 0.7 in 2020 and 0.3 in 2021, one" in s17
    assert CAL.W4_LONG == 0.7 and CAL.W4_SIGN == {"2020": 1, "2021": -1}
    # stream 6's cells: c = 0 to 2, each on its own disjoint range of R_0 indices
    ranges = [range(c * R_REPS, (c + 1) * R_REPS) for c in range(n0)]
    assert all(set(a).isdisjoint(b) for k, a in enumerate(ranges) for b in ranges[k + 1:])
    s14 = _flat(_section(_text(), "## 14. Seeds"))
    assert "the order W1 at w = 1, W2 at w = 1, W3 at w = 1 (c = 0 to 2;" in s14
    assert "**stream 8 W4's replicates** (i = j, j = 0 to R - 1; W4 has no pilot and no null-mean cell)" in s14


# ------------------------------------------------------------------------------------------------ the power arithmetic

N_REQ_M = (1, N_LIST, 124)


def power_problems(t: str) -> list[str]:
    s10 = _section(t, "## 10.")
    out = []
    rows = re.findall(r"^\| (\d+)[^|]* \| (\d\.\d{3}) \| ([\d,]+) \| [^|]+ \|$", s10, re.M)
    if tuple(int(r[0]) for r in rows) != N_REQ_M:
        out.append(f"the n_req table's m are {[r[0] for r in rows]}")
    for m, z, n in rows:
        if f"{_z(int(m)):.3f}" != z:
            out.append(f"z at m = {m}: {z}, not {_z(int(m)):.3f}")
        if math.ceil(n_req(int(m))) != int(n.replace(",", "")):
            out.append(f"n_req({m}) = {n}, not {math.ceil(n_req(int(m)))}")
    mrows = re.findall(r"^\| ([\d,]+) \([^|]*\) \| (\S+) R \| (\S+) R \| (\S+) R \| (\S+) \|", s10, re.M)
    if len(mrows) != 4:
        out.append(f"the MDE table has {len(mrows)} rows")
    for n, a, b, c, p in mrows:
        nn = int(n.replace(",", ""))
        for m, v in zip(N_REQ_M, (a, b, c)):
            if f"{mde(m, nn):.4f}" != v:
                out.append(f"MDE(m = {m}, n = {nn}) = {v}, not {mde(m, nn):.4f}")
        if f"{power(N_LIST, nn):.4f}" != p:
            out.append(f"power({N_LIST}, {nn}) = {p}, not {power(N_LIST, nn):.4f}")
    flat = _flat(s10)
    f14 = f"(F-14's row at m = 372: {_z(372):.3f} and {math.ceil(n_req(372)):,})"
    if f14 not in flat:
        out.append(f"section 10 lacks {f14!r}")
    if f"({math.ceil(n_req(124)):,} / {math.ceil(n_req(1)):,})" not in flat or not n_req(124) / n_req(1) < 2.5:
        out.append("the scaling sentence is not the arithmetic")
    ratio = (round(_z(4), 3) + 0.842) / (round(_z(124), 3) + 0.842)
    if f"= {ratio:.2f}" not in flat or f"({_z(4):.3f} + 0.842) / ({_z(124):.3f} + 0.842)" not in flat:
        out.append("the MDE ratio is not the arithmetic")
    for n, r, pts in ((2440, "about 0.068 R", "about 3.4 points"), (488, "about 0.151 R", "about 7.6 points")):
        if f"{mde(N_LIST, n):.3f}" not in r or r not in flat:
            out.append(f"the later exam's {r} is not MDE({N_LIST}, {n})")
        if f"{mde(N_LIST, n) / 2 * 100:.1f}" not in pts or pts not in flat:
            out.append(f"the later exam's {pts} is not half of MDE({N_LIST}, {n}) in points")
    return out


def test_the_power_arithmetic_holds():
    assert power_problems(_text()) == []
    s0 = _flat(_section(_text(), "## 0."))
    assert "about 4,900 independent trades" in s0 and round(n_req(1), -2) == 4900
    assert "2,440 independent trades would detect about 3.4 points of win rate and 488 about 7.6" in s0


def test_the_power_check_finds_a_planted_figure():
    t = _text()
    for a, b in (("| 11,988 |", "| 11,900 |"), ("| 3.538 |", "| 3.818 |"), ("0.1512 R", "0.1500 R"),
                 ("| 0.3009 |", "| 0.3379 |"), ("about 0.151 R", "about 0.146 R"), ("= 0.76", "= 0.70")):
        assert a in t, a
        assert power_problems(t.replace(a, b)), b


def test_the_bound_and_the_band_are_the_arithmetic():
    s15 = _flat(_section(_text(), "## 15."))
    assert "62 x 2 x 500 = 62,000 seconds, about 17 hours in one process and about 9 hours at two workers" in s15
    assert 62 * 2 * 500 == 62000 and round(62000 / 3600) == 17 and round(62000 / 3600 / 2) == 9
    assert "(F-14's 372 x 500 seconds, about 52 hours, did not)" in s15 and round(372 * 500 / 3600) == 52
    assert "p + 2.576 sqrt(p (1 - p) / R)" in _flat(_section(_text(), "## 17. The build"))
    assert f"{NormalDist().inv_cdf(0.995):.3f}" == "2.576"


# ------------------------------------------------------------------------------------------------ the teeth


def band_edge(p: float) -> float:
    return p + BAND_Z * math.sqrt(p * (1 - p) / R_REPS)


def understated_rates(c: float, df: int | None = None) -> tuple[float, ...]:
    if df is None:
        q = [NormalDist().inv_cdf(1 - a) for a in LEVELS]
    else:
        from scipy.stats import t as student

        q = [float(student.ppf(1 - a, df)) for a in LEVELS]
    return tuple(1 - NormalDist().cdf(c * x) for x in q)


def mutation_problems(t: str) -> list[str]:
    out = []
    s17 = _flat(_section(t, "## 17. The build"))
    edges = tuple(band_edge(p) for p in LEVELS)
    ci = 1 / math.sqrt(1 + (W1_TRADES - 1) * W1_RHO)
    a, b = W2_WEEK_SHARE, 1 - W2_WEEK_SHARE
    cii = math.sqrt((16 * a + a + 5 * b) / (25 * a + 5 * b))
    ri, rii, rii_t = understated_rates(ci), understated_rates(cii), understated_rates(cii, W2_WEEKS - 1)
    for name, rates in (("(i)", ri), ("(ii)", rii), ("(ii) at t", rii_t)):
        if not all(r > e for r, e in zip(rates, edges)):
            out.append(f"mutation {name} at {rates} does not fail the band's edges {edges}")
    want = ["sqrt(1 + 4 x 0.3) = sqrt(2.2)",
            f"the rates are about {ri[0]:.3f} and {ri[1]:.3f} at levels 0.05 and 0.01, above the band's upper edges "
            f"{edges[0]:.3f} and {edges[1]:.3f}",
            "(16 a + a + 5 b) / (25 a + 5 b) = 22 / 30 of the true one, c = sqrt(22 / 30)",
            f"the rates are about {rii[0]:.3f} and {rii[1]:.3f} at the normal law (about {rii_t[0]:.3f} and "
            f"{rii_t[1]:.3f} at Student's t",
            f"1 / sqrt(R_0) = {1 / math.sqrt(R_REPS):.3f} of its standard deviation"]
    for w in want:
        if w not in s17:
            out.append(f"section 17 lacks {w!r}")
    return out


def test_mutations_i_and_ii_fail_once_centred():
    assert mutation_problems(_text()) == []
    assert all(r <= band_edge(p) for r, p in zip(understated_rates(1.0), LEVELS))       # a right SE passes
    de_min = max((NormalDist().inv_cdf(1 - p) / NormalDist().inv_cdf(1 - band_edge(p))) ** 2 for p in LEVELS)
    de_either = min((NormalDist().inv_cdf(1 - p) / NormalDist().inv_cdf(1 - band_edge(p))) ** 2 for p in LEVELS)
    assert round(de_min, 2) == 1.17 and round(1 + (de_min - 1) / W1_RHO, 1) == 1.6
    assert round(de_either, 2) == 1.15 and round(1 + (de_either - 1) / W1_RHO, 1) == 1.5
    s17 = _flat(_section(_text(), "## 17. The build"))
    assert "any design effect above about 1.17, so for any book of more than about 1.6 trades a session" in s17
    assert "fails from a design effect of about 1.15 (a book of more than about 1.5 trades a session" in s17
    for p in LEVELS:                                     # mu0's error: under a fifth of the band's half-width
        assert NormalDist().pdf(NormalDist().inv_cdf(1 - p)) / math.sqrt(R_REPS) < (band_edge(p) - p) / 5
    assert round(1 - NormalDist().cdf(BAND_Z), 3) == 0.005


def test_the_mutation_check_finds_a_planted_figure():
    t = _text()
    for a, b in (("22 / 30 of the true one", "24 / 30 of the true one"),
                 ("sqrt(1 + 4 x 0.3) = sqrt(2.2)", "sqrt(1 + 4 x 0.3) = sqrt(2.0)"),
                 ("the rates are about 0.134 and", "the rates are about 0.143 and")):
        assert a in t, a
        assert mutation_problems(t.replace(a, b)), b


def test_the_six_mutations_and_the_gate_are_declared():
    s17 = _flat(_section(_text(), "## 17. The build"))
    for m in ("**the unclustered SE** -- the whole deciding SE replaced", "**the week key shifted by -1 day**",
              "**the normal z in place of Student's t** -- in W3 at w = 1", "**r0 charging the costs twice**",
              "**(v) the pooled e_bar in place of e_bal**", "**(vi) e_bal balanced over the half instead of year by"):
        assert m in s17, m
    s17a = _flat(_section(_text(), "## 17a."))
    assert "run 1 refuses unless `results/ts15_screen_calibration.csv` verifies by its manifest" in s17a
    assert "plants a failed record (a verifying manifest with `passed` false) and is refused" in s17a


# ------------------------------------------------------------------------------------------------ the seed block


def test_the_block_is_the_texts_one_seed_literal_and_no_other_declaration_holds_it():
    t = _text()
    assert "\r\n" not in t
    assert set(re.findall(r"\b20\d{6}\b", t)) == {str(s) for s in SEED_BLOCK}
    lit = re.compile(r"\b(?:" + "|".join(str(s) for s in SEED_BLOCK) + r")\b")
    others = [f.relative_to(ROOT).as_posix() for f in sorted((ROOT / "prereg").glob("*.md"))
              if f != DECLARATION and lit.search(_text(f))]
    assert others == [], others


def test_the_block_is_section_14s_one_row_in_the_form_the_screen_reads():
    rows = re.findall(_ROW, _section(_text(), "## 14. Seeds"), flags=re.M)
    assert rows == [str(SEED_BLOCK[0])] and len(rows[0]) == 8
    from extended import ts_screen as TSS

    assert TSS.seed_block() == SEED_BLOCK[0]


def test_the_block_is_not_f14s_nor_a_three_way_block():
    from extended import three_way_seeds as TWS

    f14 = re.findall(_ROW, _section(_text(F14), "## 14. Seeds"), flags=re.M)
    assert len(f14) == 1 and int(f14[0]) not in SEED_BLOCK
    assert not any(TWS.in_block(s) for s in SEED_BLOCK)


def test_the_block_nowhere_else_tracked():
    """No tracked file but the declaration (and its declared uses, none) holds a literal of the block."""
    if shutil.which("git") is None or not (ROOT / ".git").exists():
        pytest.skip("no git here")
    core = "|".join(str(s) for s in SEED_BLOCK)
    from extended import git_scan as GS     # the suite's time-limited scan (Q-156, E-217)

    r = GS.run(["git", "grep", "-IlwE", f"({core})"], cwd=ROOT, text=True)
    assert r.returncode in (0, 1), r.stderr
    hits = {ln.strip() for ln in r.stdout.splitlines() if ln.strip()}
    assert "prereg/F-15_trigger_screen_w1.md" in hits                          # the scan finds the declaration
    # E-404: a result's manifest must record its seed (the results contract), so an F-15 result manifest may hold the
    # block -- only as the value of its own `seed` field, with `prereg_id` F-15; a literal anywhere else in it still fails.
    manifests = {h for h in hits if h.startswith("results/") and h.endswith(".manifest.json")}
    for h in sorted(manifests):
        assert _seed_only_in_manifest(ROOT / h, core), h
    # E-408: the variants ledger records each variant's seed (the results contract, like a manifest's), so it may hold
    # the block -- only as the top-level `seed` of an F-15 row; a literal anywhere else in it still fails
    ledger = {h for h in hits if h == LEDGER_USE}
    for h in sorted(ledger):
        assert _seed_only_in_ledger(ROOT / h, core), h
    assert hits - manifests - ledger <= {"prereg/F-15_trigger_screen_w1.md", *DECLARED_USES}, sorted(hits)


def _seed_only_in_ledger(path: Path, core: str) -> bool:
    """True when every line of the variants ledger holding a literal of the block is an F-15 row with the block only as
    its top-level `seed` value."""
    import json

    for ln in path.read_text(encoding="utf-8").splitlines():
        if not re.search(rf"\b({core})\b", ln):
            continue
        row = json.loads(ln)
        if row.get("prereg_id") != "F-15" or not re.fullmatch(f"({core})", str(row.get("seed"))):
            return False
        rest = dict(row)
        rest.pop("seed")
        if re.search(rf"\b({core})\b", json.dumps(rest)):
            return False
    return True


def test_the_ledger_may_hold_the_block_only_as_an_f15_rows_seed(tmp_path: Path) -> None:
    """E-408: the ledger check passes F-15 rows carrying the block as `seed`, and refuses it in another family's row,
    elsewhere in an F-15 row, or as a seed other than the block's."""
    import json

    core = "|".join(str(s) for s in SEED_BLOCK)
    s0 = SEED_BLOCK[0]
    cases = {
        "declared": ({"prereg_id": "F-15", "seed": s0, "params": {}}, True),
        "another family": ({"prereg_id": "F-14", "seed": s0}, False),
        "also in params": ({"prereg_id": "F-15", "seed": s0, "params": {"again": s0}}, False),
        "only in params": ({"prereg_id": "F-15", "seed": 1, "params": {"s": s0}}, False),
    }
    for name, (row, allowed) in cases.items():
        p = tmp_path / f"{name.replace(' ', '_')}.jsonl"
        p.write_text(json.dumps({"prereg_id": "Q-1", "seed": 7}) + "\n" + json.dumps(row) + "\n", encoding="utf-8")
        assert _seed_only_in_ledger(p, core) is allowed, name


def _seed_only_in_manifest(path: Path, core: str) -> bool:
    """True when the manifest is F-15's and the block appears only as its top-level `seed` value."""
    import json

    m = json.loads(path.read_text(encoding="utf-8"))
    if m.get("prereg_id") != "F-15" or not re.fullmatch(f"({core})", str(m.get("seed"))):
        return False
    rest = dict(m)
    rest.pop("seed")
    return re.search(rf"\b({core})\b", json.dumps(rest)) is None


def test_a_manifest_holding_the_block_outside_its_seed_field_is_refused(tmp_path):
    core = "|".join(str(s) for s in SEED_BLOCK)
    s0 = str(SEED_BLOCK[0])
    ok = tmp_path / "ok.manifest.json"
    ok.write_text('{"prereg_id": "F-15", "seed": ' + s0 + ', "parameters": {}}', encoding="utf-8")
    assert _seed_only_in_manifest(ok, core)
    for bad in ('{"prereg_id": "F-15", "seed": ' + s0 + ', "parameters": {"k": ' + s0 + '}}',
                '{"prereg_id": "F-14", "seed": ' + s0 + '}',
                '{"prereg_id": "F-15", "seed": 1, "note": "' + s0 + '"}'):
        p = tmp_path / "bad.manifest.json"
        p.write_text(bad, encoding="utf-8")
        assert not _seed_only_in_manifest(p, core), bad


def test_a_planted_second_literal_is_found():
    t = _text() + "\nA planted 20991234.\n"
    assert set(re.findall(r"\b20\d{6}\b", t)) != {str(s) for s in SEED_BLOCK}


# ------------------------------------------------------------------------------------------------ the never lines


def test_the_never_lines():
    from extended import reader as RD

    t = _text()
    assert not re.search(r"\b\d{6,7}\b", t), re.findall(r"\b\d{6,7}\b", t)
    assert not re.search(r"\$\s?\d", t)
    assert not RD.declared_purposes(t)
    assert not re.search(r"^\W*Declaration kind: (design search|held-out test)", t, re.M)
    assert not re.search(r"^\W*Judged-block reads:", t, re.M)               # mentioned in a sentence, never a line
    for h in ("## 5. The zero-edge convention", "## 6. The survey", "## 7. The pinning row"):
        assert h not in t


def test_every_held_out_or_confirmation_date_is_refused_or_never_read():
    t = _flat(_text())
    seen = 0
    for m in re.finditer(r"20(?:24|25|26)-\d\d-\d\d", t):
        if not "2024-01-02" <= m.group(0) <= "2026-07-17":
            continue
        seen += 1
        a = max(t.rfind(". ", 0, m.start()), t.rfind("**", 0, m.start() - 2), 0)
        b = t.find(". ", m.end())
        sent = t[a:b if b > 0 else len(t)]
        assert re.search(r"never|refus|nothing|not read|reads no|sealed", sent, re.I), sent
    assert seen >= 3
