"""Q-280: the trigger screen's draft declaration (`prereg/DRAFT_F-TS_trigger_screen.md`) -- its form, its count and its
power arithmetic, read from the text alone.

* **The count:** every category's settings equal the product of its axes' level counts, and its variants its settings
  times the six brackets (k {k_1, k_2} x w {1, 1.5, 2}), both as the table writes them and as its section's
  `**a x b = n settings; x 6 brackets = N variants.**` line writes them; the totals with and without `orb` and section
  8's k_cells equal the sums; a planted miscount is found (a positive control).
* **The power arithmetic:** every figure of section 10 equals the formula n_req(m, w) = (z_{1-0.025/m} + z_{0.80})^2 w /
  ((1 + w)^2 0.02^2) (at w = 1, ((z + z_{0.80}) / 0.04)^2), MDE = (z_{1-0.025/m} + z_{0.80}) / sqrt(n) and power =
  Phi(0.04 sqrt(n) - z_{1-0.025/m}), recomputed with the standard library's normal law; a planted wrong figure is
  found; the plain-words figures are the same arithmetic, rounded.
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
CATEGORIES = ("orb", "pdhl", "vwap", "sweep", "p14", "rl3", "gap", "ext", "vsurge")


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


def _z(m: int) -> float:
    return NormalDist().inv_cdf(1 - LEVEL / m)


def n_req(m: int) -> float:
    return ((_z(m) + NormalDist().inv_cdf(POWER)) * SIGMA / DELTA) ** 2


def mde(m: int, n: float) -> float:
    return (_z(m) + NormalDist().inv_cdf(POWER)) * SIGMA / math.sqrt(n)


def power(m: int, n: float) -> float:
    return NormalDist().cdf(DELTA * math.sqrt(n) / SIGMA - _z(m))


# ------------------------------------------------------------------------------------------------ the count


TABLE_ROW = re.compile(r"^\| `(\w+)` \| ([^|]+) \| ([\d x ]+) \| (\d+) \| (\d+) \|", re.M)
GRID_LINE = re.compile(r"\*\*([\d x ]+) = (\d+) settings; x (\d+) brackets = (\d+) variants\.\*\*")
#: the brackets: k {k_1, k_2} x w {1, 1.5, 2} (section 5)
BRACKETS = 2 * 3


def count_problems(text: str) -> list[str]:
    """Every disagreement between a category's axes, its product, its settings, its variants (settings x the six
    brackets), its section line and the totals."""
    out = []
    table = _section(text, "### 6.10 The table")
    rows = {m.group(1): m for m in TABLE_ROW.finditer(table)}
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
        sec = _subsection(text, f"### 6.{k} `{name}`")
        g = GRID_LINE.findall(_flat(sec))
        if len(g) != 1:
            out.append(f"{name}: its section has {len(g)} grid lines")
            continue
        prod, s, b, v = g[0]
        if (math.prod(int(x) for x in prod.split("x")) != int(s) or int(b) != BRACKETS or int(s) * int(b) != int(v)
                or int(s) != settings.get(name) or int(v) != variants.get(name)):
            out.append(f"{name}: its section's {prod.strip()} = {s} settings, {v} variants disagrees with the table")
    st, vt = sum(settings.values()), sum(variants.values())
    sw = sum(x for c, x in settings.items() if c != "orb")
    vw = sum(x for c, x in variants.items() if c != "orb")
    flat = _flat(text)
    want = f"**The totals: {st} settings and m = {vt} variants** with `orb`; **{sw} settings and m = {vw}** without"
    if want not in flat:
        out.append(f"the totals are not stated as {st}/{vt} and {sw}/{vw}")
    s8 = _flat(_section(text, "## 8."))
    if (f"= {st} x {BRACKETS} = **{vt}** (with `orb`)" not in s8
            or f"; {sw} x {BRACKETS} = **{vw}** (without)" not in s8):
        out.append("section 8's k_cells do not carry the totals")
    return out


def _flat(s: str) -> str:
    return re.sub(r"\s+", " ", s)


def test_the_count_holds():
    assert count_problems(_text()) == []


def test_the_count_check_finds_a_planted_miscount():
    t = _text()
    assert count_problems(t.replace("| 2 x 3 x 2 x 2 | 24 | 144 |", "| 2 x 3 x 2 x 2 | 24 | 140 |"))
    assert count_problems(t.replace("| 2 x 3 x 2 x 2 | 24 | 144 |", "| 2 x 3 x 2 x 2 | 23 | 138 |"))
    assert count_problems(t.replace("**2 x 3 x 2 x 2 = 24 settings; x 6 brackets = 144",
                                    "**2 x 3 x 2 x 2 = 24 settings; x 6 brackets = 140"))
    assert count_problems(t.replace("b {1, 2, 3}; event {beyond", "b {1, 2, 3, 4}; event {beyond"))
    assert count_problems(t.replace("= 70 x 6 = **420**", "= 70 x 6 = **410**"))
    assert count_problems(t.replace("; 62 x 6 = **372**", "; 62 x 6 = **370**"))


# ------------------------------------------------------------------------------------------------ the power arithmetic

#: the brackets' targets
WS = (1.0, 1.5, 2.0)
#: the size: two points of win rate at every w (0.02 x (1 + w) R; 0.04 R at w = 1)
DP = 0.02


def n_req_w(m: int, w: float) -> float:
    """((z + z_power) sigma_w / Delta_w)^2 with sigma_w = sqrt(w) R and Delta_w = DP (1 + w) R."""
    return (_z(m) + NormalDist().inv_cdf(POWER)) ** 2 * w / ((1 + w) ** 2 * DP ** 2)


def power_problems(text: str) -> list[str]:
    s10 = _section(text, "## 10.")
    out = []
    rows = re.findall(r"^\| (\d+)[^|]* \| (\d\.\d{3}) \| ([\d,]+) \| ([\d,]+) \| ([\d,]+) \|", s10, re.M)
    if [int(r[0]) for r in rows] != [1, 9, 372, 420]:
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
        for m, v in ((1, a), (9, b), (420, c)):
            if f"{mde(m, nn):.4f}" != v:
                out.append(f"MDE(m = {m}, n = {nn}) = {v}, not {mde(m, nn):.4f}")
        if f"{power(420, nn):.4f}" != p:
            out.append(f"power(420, {nn}) = {p}, not {power(420, nn):.4f}")
    return out


def test_n_req_at_w1_is_the_brief_formula():
    for m in (1, 9, 372, 420):
        assert n_req_w(m, 1.0) == pytest.approx(n_req(m))


def test_the_power_arithmetic_holds():
    assert power_problems(_text()) == []
    # the plain-words figures are the same arithmetic, rounded
    s0 = _flat(_section(_text(), "## 0."))
    assert "about 4,900 independent trades" in s0 and round(n_req(1), -2) == 4900
    assert "about 13,700 at the margin for 420 variants" in s0 and round(n_req(420), -2) == 13700
    assert "70 settings, 420 variants in all (372" in s0
    # "five to eleven points": half the MDE in R at m = 420, five a session and one a session
    assert round(mde(420, 2440) / 2 * 100) == 5 and round(mde(420, 488) / 2 * 100) == 11


def test_the_power_check_finds_a_planted_figure():
    t = _text()
    assert power_problems(t.replace("| 13,746 |", "| 13,000 |"))
    assert power_problems(t.replace("0.2123 R", "0.1500 R"))
    assert power_problems(t.replace("| 3.818 |", "| 3.800 |"))
    assert power_problems(t.replace("| 4,361 |", "| 4,906 |"))


def test_no_grid_makes_the_operators_size_detectable_on_the_supply():
    """Section 10's claims, as arithmetic: at the book's ceiling (five trades a session, all independent) over about 490
    sessions, even one variant alone is below 80 % power at the size; from 1 to 420 variants the trades needed rise by
    less than three times; option (b)'s margin is about a quarter smaller."""
    assert power(1, 5 * 488) < POWER
    assert n_req(1) > 5 * 488
    assert n_req(420) / n_req(1) < 3
    ratio = mde(9, 1000) / mde(420, 1000)
    assert 0.7 < ratio < 0.8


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
