"""Q-280: the trigger screen's draft declaration (`prereg/DRAFT_F-TS_trigger_screen.md`) -- its form, its count, its
exposure and its power arithmetic, read from the text alone.

* **The count:** every category's settings equal the product of its axes' level counts, and its variants its settings
  times the six brackets (k {k_1, k_2} x w {1, 1.5, 2}), both as the table writes them and as its section's
  `**a x b = n settings; x 6 brackets = N variants.**` line writes them; the totals, the plain words and section 8's
  k_cells equal the sums; `orb` is out of the grid (the lead's ruling); a planted miscount is found (a positive
  control).
* **The exposure:** each category's exposed variants are whole settings, agree between section 2's ledger and section
  6.9's table, and sum to the stated totals; the categories with a confirmable variant number the declared bound on
  m_conf; a planted disagreement is found.
* **The power arithmetic:** every figure of section 10 equals the formula n_req(m, w) = (z_{1-0.025/m} + z_{0.80})^2 w /
  ((1 + w)^2 0.02^2) (at w = 1, ((z + z_{0.80}) / 0.04)^2), MDE = (z_{1-0.025/m} + z_{0.80}) / sqrt(n) and power =
  Phi(0.04 sqrt(n) - z_{1-0.025/m}), recomputed with the standard library's normal law; a planted wrong figure is
  found; the plain-words figures, section 18's more-years figures, section 15's hours and section 17's band are the same
  arithmetic, rounded.
* **The rules the red team's read asked for are in the text:** the exposed set never holds, the confirmation's count
  is the picks', its quantile Student's t, the once rule and the run-1 manifest checks, the calibration's mutations.
* **The never lines:** LF text; no seed-shaped literal; no dollar figure; no `Judged-block reads:` line and no
  design-search marker or heading (the screen is never a member search); every held-out or confirmation-window date
  sits in a sentence that refuses or never reads it.

Text only: no bar, no engine, no outcome.
"""
from __future__ import annotations

import math
import re
from pathlib import Path
from statistics import NormalDist

import pytest

ROOT = Path(__file__).resolve().parents[1]
DRAFT = ROOT / "prereg" / "DRAFT_F-TS_trigger_screen.md"

#: the declared parameters of section 10
LEVEL, POWER, DELTA, SIGMA = 0.025, 0.80, 0.04, 1.0
CATEGORIES = ("pdhl", "vwap", "sweep", "p14", "rl3", "gap", "ext", "vsurge")
#: the declared bound on the confirmation's count (section 8): one pick a category with a confirmable variant
M_CONF = 3
#: the same count in words, as the text writes it
M_CONF_WORD = "three"


def _text() -> str:
    return DRAFT.read_text(encoding="utf-8")


def _section(text: str, head: str) -> str:
    i = text.index(head)
    j = text.find("\n## ", i + 1)
    return text[i:] if j < 0 else text[i:j]


def _subsection(text: str, head: str) -> str:
    i = text.index(head)
    j = min(x for x in (text.find("\n### ", i + 1), text.find("\n## ", i + 1), len(text)) if x >= 0)
    return text[i:j]


def _flat(s: str) -> str:
    return re.sub(r"\s+", " ", s)


def _z(m: int) -> float:
    return NormalDist().inv_cdf(1 - LEVEL / m)


def n_req(m: int) -> float:
    return ((_z(m) + NormalDist().inv_cdf(POWER)) * SIGMA / DELTA) ** 2


def mde(m: int, n: float) -> float:
    return (_z(m) + NormalDist().inv_cdf(POWER)) * SIGMA / math.sqrt(n)


def power(m: int, n: float) -> float:
    return NormalDist().cdf(DELTA * math.sqrt(n) / SIGMA - _z(m))


# ------------------------------------------------------------------------------------------------ the count


TABLE_ROW = re.compile(r"^\| `(\w+)` \| ([^|]+) \| ([\d x ]+) \| (\d+) \| (\d+) \| (\d+) \|", re.M)
GRID_LINE = re.compile(r"\*\*([\d x ]+) = (\d+) settings; x (\d+) brackets = (\d+) variants\.\*\*")
#: the brackets: k {k_1, k_2} x w {1, 1.5, 2} (section 5)
BRACKETS = 2 * 3


def _table(text: str) -> dict[str, re.Match]:
    return {m.group(1): m for m in TABLE_ROW.finditer(_section(text, "### 6.9 The table"))}


def count_problems(text: str) -> list[str]:
    """Every disagreement between a category's axes, its product, its settings, its variants (settings x the six
    brackets), its section line and the totals."""
    out = []
    rows = _table(text)
    if tuple(rows) != CATEGORIES:
        out.append(f"the table's categories are {tuple(rows)}")
    settings, variants = {}, {}
    for name, m in rows.items():
        axes = [a for a in m.group(2).split(";") if a.strip()]
        levels = [len([x for x in re.search(r"\{([^}]*)\}", a).group(1).split(",") if x.strip()]) for a in axes]
        factors = [int(x) for x in m.group(3).split("x")]
        s, v = int(m.group(4)), int(m.group(5))
        if levels != factors:
            out.append(f"{name}: the axes have {levels} levels, the product says {factors}")
        if math.prod(factors) != s:
            out.append(f"{name}: {m.group(3).strip()} is not {s}")
        if s * BRACKETS != v:
            out.append(f"{name}: {s} settings x {BRACKETS} brackets is not {v}")
        settings[name], variants[name] = s, v
    for k, name in enumerate(CATEGORIES, start=1):
        try:
            sec = _subsection(text, f"### 6.{k} `{name}`")
        except ValueError:
            out.append(f"{name}: no section 6.{k}")
            continue
        g = GRID_LINE.findall(_flat(sec))
        if len(g) != 1:
            out.append(f"{name}: its section has {len(g)} grid lines")
            continue
        prod, s, b, v = g[0]
        if (math.prod(int(x) for x in prod.split("x")) != int(s) or int(b) != BRACKETS or int(s) * int(b) != int(v)
                or int(s) != settings.get(name) or int(v) != variants.get(name)):
            out.append(f"{name}: its section's {prod.strip()} = {s} settings, {v} variants disagrees with the table")
    st, vt = sum(settings.values()), sum(variants.values())
    flat = _flat(text)
    if f"**The totals: {st} settings and {vt} variants in eight categories;" not in flat or len(rows) != 8:
        out.append(f"the totals are not stated as {st} settings and {vt} variants in eight categories")
    if f"eight categories, {st} settings, {vt} variants in all" not in _flat(_section(text, "## 0.")):
        out.append("the plain words do not carry the totals")
    s8 = _flat(_section(text, "## 8."))
    if f"**k_cells** = {st} x {BRACKETS} = **{vt}** --" not in s8:
        out.append("section 8's k_cells do not carry the totals")
    if "`orb` --" in text or "| `orb` |" in text:
        out.append("orb is in the grid")
    return out


def test_the_count_holds():
    assert count_problems(_text()) == []


def test_the_count_check_finds_a_planted_miscount():
    t = _text()
    assert count_problems(t.replace("| 2 x 3 x 2 x 2 | 24 | 144 |", "| 2 x 3 x 2 x 2 | 24 | 140 |"))
    assert count_problems(t.replace("| 2 x 3 x 2 x 2 | 24 | 144 |", "| 2 x 3 x 2 x 2 | 23 | 138 |"))
    assert count_problems(t.replace("brackets = 144 variants.**", "brackets = 140 variants.**"))
    assert count_problems(t.replace("b {1, 2, 3}; event {beyond", "b {1, 2, 3, 4}; event {beyond"))
    assert count_problems(t.replace("= 62 x 6 = **372**", "= 62 x 6 = **370**"))
    assert count_problems(t.replace("eight categories, 62\nsettings, 372 variants", "eight categories, 62\nsettings, 370 variants"))
    orb = "| `orb` | n {15, 30}; side {break, fade} | 2 x 2 | 4 | 24 | 24 | market (L = 5) | 1 | new source |\n"
    assert count_problems(t.replace("| `ext` | q {0.90", orb + "| `ext` | q {0.90"))


# ------------------------------------------------------------------------------------------------ the exposure

#: section 2's ledger rows: the category, then the last cell (the exposed variants in words)
LEDGER_ROW = re.compile(r"^\| `(\w+)` \|.*\| ([^|]+) \|$", re.M)


def _ledger_count(cell: str, variants: int) -> int:
    cell = cell.strip()
    if cell == "none":
        return 0
    m = re.fullmatch(r"all (\d+)", cell)
    if m:
        return int(m.group(1)) if int(m.group(1)) == variants else -1
    m = re.match(r"the (\d+) at ", cell)
    return int(m.group(1)) if m else -1


def exposure_problems(text: str) -> list[str]:
    out = []
    rows = _table(text)
    ledger = {m.group(1): m.group(2) for m in LEDGER_ROW.finditer(_section(text, "## 2."))}
    if sorted(ledger) != sorted(CATEGORIES):
        out.append(f"section 2's ledger rows are {tuple(ledger)}")
    exposed = {}
    for name, m in rows.items():
        v, e = int(m.group(5)), int(m.group(6))
        if not 0 <= e <= v or e % BRACKETS:
            out.append(f"{name}: {e} exposed of {v} is not whole settings")
        if _ledger_count(ledger.get(name, ""), v) != e:
            out.append(f"{name}: the table's {e} exposed disagrees with section 2's {ledger.get(name)!r}")
        exposed[name] = (v, e)
    te = sum(e for v, e in exposed.values())
    tc = sum(v - e for v, e in exposed.values())
    confirmable = [c for c, (v, e) in exposed.items() if v > e]
    flat = _flat(text)
    if f"{te} exposed and {tc} confirmable, in {M_CONF_WORD} categories with a confirmable variant" not in flat:
        out.append(f"section 6.9 does not state {te} exposed and {tc} confirmable in {M_CONF_WORD} categories")
    if f"**Totals:** {te} exposed variants, {tc} confirmable, in {M_CONF_WORD} categories" not in flat:
        out.append("section 2 does not state the totals")
    if len(confirmable) != M_CONF or f"m_conf, the number of confirmable picks the freeze file holds -- at most {M_CONF}**" \
            not in _flat(_section(text, "## 8.")):
        out.append(f"the confirmable categories {confirmable} do not match the bound m_conf <= {M_CONF}")
    if f"for those variants -- {te} of the" not in flat.lower():
        out.append("the plain words do not carry the exposed count")
    return out


def test_the_exposure_holds():
    assert exposure_problems(_text()) == []


def test_the_exposure_check_finds_a_planted_disagreement():
    t = _text()
    assert exposure_problems(t.replace("| 3 x 2 | 6 | 36 | 24 |", "| 3 x 2 | 6 | 36 | 30 |"))
    assert exposure_problems(t.replace("| 2 x 2 | 4 | 24 | 24 | market (L = 5) | 5 | `features` |\n| `vsurge`",
                                       "| 2 x 2 | 4 | 24 | 21 | market (L = 5) | 5 | `features` |\n| `vsurge`"))
    assert exposure_problems(t.replace("| all 24 |\n| `rl3`", "| none |\n| `rl3`"))
    assert exposure_problems(t.replace("at most 3** (one a category", "at most 4** (one a category"))
    # a category made wholly confirmable again (ext, as the second text had it) breaks the bound and the totals
    assert exposure_problems(t.replace("| 2 x 2 | 4 | 24 | 24 | market (L = 5) | 5 | `features` |\n| `vsurge`",
                                       "| 2 x 2 | 4 | 24 | 0 | market (L = 5) | 5 | `features` |\n| `vsurge`"))


def test_the_red_teams_rules_are_written():
    """B-1, B-2 and B-3 of the red team's read, each as the rule the lead ruled, found in its section."""
    t = _text()
    s2, s9, s13 = (_flat(_section(t, h)) for h in ("## 2.", "## 9.", "## 13."))
    s16, s17 = _flat(_section(t, "## 16.")), _flat(_section(t, "## 17."))
    # B-1: an exposed variant never holds, takes no slot and credits nothing; the pin-order condition
    assert "it can never hold, never takes a forward slot and has no creditable bound" in s2
    assert "exposed: not a confirmation" in s9 and "it never holds, whatever its LB" in s9
    assert "An exposed pick never goes forward from this screen" in s13
    assert "Q-279's practice round included" in s2
    # B-2: Student's t at the clusters' degrees of freedom, the replicated calibration and its named mutations
    assert "Student's t with G - 1 degrees of freedom" in s9
    assert "R = 2,000 replicates" in s17
    for mutation in ("**the unclustered SE** -- the whole deciding SE replaced", "**the week key shifted by -1 day**",
                     "**the normal z in place of Student's t** -- in W3 at w = 1", "**r0 charging the costs twice**"):
        assert mutation in s17, mutation
    assert "W3, few clusters, a mutation-detection world" in s17 and "in W1 and W2, at w = 1 and at w = 2" in s17
    assert "**the mean check, one-sided:**" in s17
    # RB-2: r0 takes no volatility input; sigma's lookback is pinned where sigma is still used (beside)
    assert "No volatility, no time to the flatten and no walk enter r0" in s9
    assert "`h4_coin_source.SIGMA_LOOKBACK_BARS` bars (60)" in s9
    assert "E[e] <= 0 under the null, whatever the volatility" in s9
    # r-4, r-5: the manifest pinned, every field recomputed, the once rule by category
    assert "run 1's result file, its manifest and the freeze file, each by its sha256" in s16
    assert "every field of the freeze file is recomputed and equal" in s16
    assert "the once rule, by declaration and by category" in s16
    # r-6: a reading of a kind exposes that kind
    assert "A reading of a kind exposes that kind" in s2
    # r-8, r-9: the reference design, the cost profile and the streams pinned
    s5, s14 = _flat(_section(t, "## 5.")), _flat(_section(t, "## 14."))
    assert "pinned now as `resolution_range.reference_design`" in s5 and "profile `assumed`" in s5
    assert "stream 2 W1's pilot" in s14 and "streams 3, 4 and 5 the replicates of W1, W2 and W3" in s14
    # B-3: the once rule, a crash spends it, the run-1 manifest and the recomputed picks, the sources' refusal
    assert "a crash spends the confirmation" in s16 and "no `repeat=` row is honoured" in s16
    assert "the freeze file's sha256 equals the one in run 1's result manifest" in s16
    assert "the picks recomputed from run 1's result file by section 9's choice rule equal the freeze file's" in s16
    assert "refuses a session from 2022-01-03 on under any purpose but `ts_confirm`" in s16
    # m-2: the count's origin is the lead's, not the operator's
    assert "**The count's origin is the lead's**" in _flat(_section(t, "## 8."))
    assert "as the operator ruled" not in _flat(t)


def test_the_band_and_hours_are_the_arithmetic():
    """Section 17's band edge is p + 2.576 sqrt(p (1 - p) / R) at R = 2,000; section 15's hours are 372 x 500 seconds."""
    s15 = _flat(_section(_text(), "## 15."))
    assert "372 x 500 seconds, about 52 hours in one process, about 26 hours at two workers" in s15
    assert round(372 * 500 / 3600) == 52 and round(372 * 500 / 3600 / 2) == 26
    assert "p + 2.576 sqrt(p (1 - p) / R)" in _flat(_section(_text(), "## 17."))
    assert f"{NormalDist().inv_cdf(0.995):.3f}" == "2.576"


# ------------------------------------------------------------------------------------------------ the power arithmetic

#: the brackets' targets
WS = (1.0, 1.5, 2.0)
#: the size: two points of win rate at every w (0.02 x (1 + w) R; 0.04 R at w = 1)
DP = 0.02
#: section 10's tables: the n_req rows' m, and the MDE table's m columns and its power column's m
N_REQ_M = [1, M_CONF, 372]
MDE_M = (1, M_CONF, 372)


def n_req_w(m: int, w: float) -> float:
    """((z + z_power) sigma_w / Delta_w)^2 with sigma_w = sqrt(w) R and Delta_w = DP (1 + w) R."""
    return (_z(m) + NormalDist().inv_cdf(POWER)) ** 2 * w / ((1 + w) ** 2 * DP ** 2)


def power_problems(text: str) -> list[str]:
    s10 = _section(text, "## 10.")
    out = []
    rows = re.findall(r"^\| (\d+)[^|]* \| (\d\.\d{3}) \| ([\d,]+) \| ([\d,]+) \| ([\d,]+) \|", s10, re.M)
    if [int(r[0]) for r in rows] != N_REQ_M:
        out.append(f"the n_req table's m are {[r[0] for r in rows]}")
    for m, z, *ns in rows:
        if f"{_z(int(m)):.3f}" != z:
            out.append(f"z at m = {m}: {z}, not {_z(int(m)):.3f}")
        for w, n in zip(WS, ns):
            if math.ceil(n_req_w(int(m), w)) != int(n.replace(",", "")):
                out.append(f"n_req({m}, {w}) = {n}, not {math.ceil(n_req_w(int(m), w))}")
    mrows = re.findall(r"^\| ([\d,]+) \([^|]*\) \| (\S+) R \| (\S+) R \| (\S+) R \| (\S+) \|", s10, re.M)
    if len(mrows) != 4:
        out.append(f"the MDE table has {len(mrows)} rows")
    for n, a, b, c, p in mrows:
        nn = int(n.replace(",", ""))
        for m, v in zip(MDE_M, (a, b, c)):
            if f"{mde(m, nn):.4f}" != v:
                out.append(f"MDE(m = {m}, n = {nn}) = {v}, not {mde(m, nn):.4f}")
        if f"{power(M_CONF, nn):.4f}" != p:
            out.append(f"power({M_CONF}, {nn}) = {p}, not {power(M_CONF, nn):.4f}")
    flat = _flat(s10)
    for n, r in ((2440, "about 0.066 R"), (488, "about 0.146 R")):
        if f"{mde(M_CONF, n):.3f}" not in r:
            out.append(f"the closing sentence's {r} is not MDE({M_CONF}, {n})")
        if r not in flat:
            out.append(f"the closing sentence lacks {r}")
    return out


def test_n_req_at_w1_is_the_brief_formula():
    for m in (1, 5, 372):
        assert n_req_w(m, 1.0) == pytest.approx(n_req(m))


def test_the_power_arithmetic_holds():
    assert power_problems(_text()) == []
    # the plain-words figures are the same arithmetic, rounded
    s0 = _flat(_section(_text(), "## 0."))
    assert "about 4,900 independent trades" in s0 and round(n_req(1), -2) == 4900
    assert "about 6,500 at the margin for three picks" in s0 and round(n_req(M_CONF), -2) == 6500
    # "roughly three to seven points": half the MDE in R at m_conf, five a session and one a session
    assert "roughly three to seven points" in s0
    assert round(mde(M_CONF, 2440) / 2 * 100) == 3 and round(mde(M_CONF, 488) / 2 * 100) == 7
    s10 = _flat(_section(_text(), "## 10."))
    assert "(about three points of win rate)" in s10 and "(about seven points)" in s10
    assert "at most three" in s0 and "312 of the 372" in s0 and "Three categories have variants that are fresh" in s0


def test_the_more_years_figures_are_the_arithmetic():
    """Section 18 (d): at m = m_conf, half the MDE in points, five and one independent trades a session, over about 976
    and about 2,928 sessions."""
    s18 = _flat(_section(_text(), "## 18."))
    pts = lambda n: round(mde(M_CONF, n) / 2 * 100, 1)  # noqa: E731
    assert (pts(5 * 976), pts(976), pts(5 * 2928), pts(2928)) == (2.3, 5.2, 1.3, 3.0)
    assert f"m = {M_CONF} detects about 2.3 points of win rate for a five-a-session category" in s18
    assert "about 5.2 for a one-a-session category; about 2,928 sessions (twelve years) about 1.3 and 3.0" in s18


def test_the_power_check_finds_a_planted_figure():
    t = _text()
    assert power_problems(t.replace("| 6,544 |", "| 6,500 |"))
    assert power_problems(t.replace("0.1465 R", "0.1500 R"))
    assert power_problems(t.replace("| 3.818 |", "| 3.800 |"))
    assert power_problems(t.replace("| 4,361 |", "| 4,906 |"))
    assert power_problems(t.replace("| 0.3379 |", "| 0.2743 |"))
    assert power_problems(t.replace("about 0.146 R", "about 0.155 R"))


def test_no_grid_makes_the_operators_size_detectable_on_the_supply():
    """Section 10's claims, as arithmetic: at the book's ceiling (five trades a session, all independent) over about 490
    sessions, even one variant alone is below 80 % power at the size; from 1 to 372 hypotheses the trades needed rise by
    less than three times; counting the picks rather than the grid makes the margin about 30 % smaller."""
    assert power(1, 5 * 488) < POWER
    assert n_req(1) > 5 * 488
    assert n_req(372) / n_req(1) < 3
    ratio = mde(M_CONF, 1000) / mde(372, 1000)
    assert 0.65 < ratio < 0.75  # "about 30 % smaller"


# ------------------------------------------------------------------------------------------------ the never lines


def test_the_never_lines():
    from extended import reader as RD

    t = _text()
    assert "\r\n" not in t
    # no seed-shaped literal (the house's seeds are 20YYxxxx blocks; an article id is a citation, not a seed)
    assert not re.search(r"\b20\d{6}\b", t), re.findall(r"\b20\d{6}\b", t)
    assert not re.search(r"\b\d{6,7}\b", t), re.findall(r"\b\d{6,7}\b", t)
    assert not re.search(r"\$\s?\d", t)
    assert not RD.declared_purposes(t)
    assert "Declaration kind: design search" not in t and "Declaration kind: held-out test" not in t
    for h in ("## 5. The zero-edge convention", "## 6. The survey", "## 7. The pinning row"):
        assert h not in t


def test_every_held_out_or_confirmation_date_is_refused_or_never_read():
    """A date of market data from 2024-01-02 to 2026-07-17 sits in a sentence that never reads or refuses it; later
    dates (this text's own, a rule's reading date) are calendar dates, not data."""
    t = _flat(_text())
    seen = 0
    for m in re.finditer(r"20(?:24|25|26)-\d\d-\d\d", t):
        if not "2024-01-02" <= m.group(0) <= "2026-07-17":
            continue
        seen += 1
        a = max(t.rfind(". ", 0, m.start()), t.rfind("**", 0, m.start() - 2), 0)
        b = t.find(". ", m.end())
        sent = t[a:b if b > 0 else len(t)]
        assert re.search(r"never|refus|nothing|not read|reads no", sent, re.I), sent
    assert seen >= 3


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(pytest.main([__file__, "-q"]))
