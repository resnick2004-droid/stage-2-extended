"""Q-280: the trigger screen's draft declaration (`prereg/DRAFT_F-TS_trigger_screen.md`) -- its form, its count, its
exposure and its power arithmetic, read from the text alone.

* **The count:** every category's settings equal the product of its axes' level counts, and its variants its settings
  times the six brackets (k {k_1, k_2} x w {1, 1.5, 2}), both as the table writes them and as its section's
  `**a x b = n settings; x 6 brackets = N variants.**` line writes them; the totals, the plain words and section 8's
  k_cells equal the sums; `orb` is out of the grid (the lead's ruling); a planted miscount is found (a positive
  control).
* **The exposure:** each category's exposed variants are whole settings, agree between section 2's ledger and section
  6.9's table, and sum to the stated totals; every variant is exposed, so no category has a confirmable variant and
  m_conf = 0 (the fix check's FB-1, the lead's ruling); S1's `glbx` and `pday` are in the ledger; a planted
  disagreement is found.
* **The power arithmetic:** every figure of section 10 equals the formula n_req(m, w) = (z_{1-0.025/m} + z_{0.80})^2 w /
  ((1 + w)^2 0.02^2) (at w = 1, ((z + z_{0.80}) / 0.04)^2), MDE = (z_{1-0.025/m} + z_{0.80}) / sqrt(n) and power =
  Phi(0.04 sqrt(n) - z_{1-0.025/m}), recomputed with the standard library's normal law; a planted wrong figure is
  found; the plain-words figures, section 10's later-exam figures (at the short list's size, N_list = 4), section 15's
  hours and section 17's band are the same arithmetic, rounded; the later exam's trade counts are a formula, not a
  typed estimate.
* **The calibration's teeth (FB-2):** with the rate checks centred on each world's null mean, mutations (i) and (ii)
  fail by the declared argument -- recomputed here from the design effect and the shifted week clusters, with no bar
  and no seed -- while an SE that is right sits inside the band (a negative control); mu0's own error moves a rate by
  under a fifth of the band's half-width.
* **The rules the red team's reads asked for are in the text:** the exposed set never holds, the screen ranks and
  confirms nothing, the short list's rule, Student's t, the once rule and the run-1 manifest checks, the separate
  ledgered recompute, the calibration's centring, mutations and streams, the reference design's blob ids.
* **The never lines:** LF text; no seed-shaped literal but the pinned block, which no other declaration holds; no
  dollar figure; no `Judged-block reads:` line and no design-search marker or heading (the screen is never a member
  search); every held-out or confirmation-window date sits in a sentence that refuses or never reads it.

Text only: no bar, no engine, no outcome.
"""
from __future__ import annotations

import math
import re
from pathlib import Path
from statistics import NormalDist

import pytest

pytestmark = pytest.mark.records  # Q-240: reads a records file (scripts/records_scan.py)

ROOT = Path(__file__).resolve().parents[1]
DRAFT = ROOT / "prereg" / "F-14_trigger_screen.md"

#: the seed block the gatekeeper wrote at the pin (section 14), by arithmetic: no literal of it in this file
_PREFIX = 2026 * 1000 + 773
SEED_BLOCK = (_PREFIX * 10 + 1,)
#: the files besides the declaration that may hold a literal of the block (none yet)
DECLARED_USES: tuple[str, ...] = ()

#: the declared parameters of section 10
LEVEL, POWER, DELTA, SIGMA = 0.025, 0.80, 0.04, 1.0
CATEGORIES = ("pdhl", "vwap", "sweep", "p14", "rl3", "gap", "ext", "vsurge")
#: the confirmation's count on 2022-2023 (section 8): every variant is exposed, so nothing is confirmable
M_CONF = 0
#: the short list's size (sections 8, 9 and 13): the later exam's count, the m section 10 plans at
N_LIST = 4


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
    vt = sum(v for v, e in exposed.values())
    tc = vt - te
    confirmable = [c for c, (v, e) in exposed.items() if v > e]
    flat = _flat(text)
    if f"{te} exposed and {tc} confirmable" not in _flat(_section(text, "### 6.9 The table")):
        out.append(f"section 6.9 does not state {te} exposed and {tc} confirmable")
    if f"**Totals:** {te} exposed variants, {tc} confirmable" not in _flat(_section(text, "## 2.")):
        out.append("section 2 does not state the totals")
    s8 = _flat(_section(text, "## 8."))
    if len(confirmable) != M_CONF or f"**The confirmation's count on 2022-2023 is m_conf = {M_CONF}**" not in s8:
        out.append(f"the confirmable categories {confirmable} do not match m_conf = {M_CONF}")
    if f"for every variant -- all {te} of the {vt} --" not in flat:
        out.append("the plain words do not carry the exposed count")
    s2 = _flat(_section(text, "## 2."))
    for rule in ("`glbx`", "`pday`"):
        if rule not in s2:
            out.append(f"section 2's ledger lacks S1's {rule}")
    return out


def test_the_exposure_holds():
    assert exposure_problems(_text()) == []


def test_the_exposure_check_finds_a_planted_disagreement():
    t = _text()
    assert exposure_problems(t.replace("| 3 x 2 | 6 | 36 | 36 |", "| 3 x 2 | 6 | 36 | 30 |"))
    assert exposure_problems(t.replace("| 2 x 2 | 4 | 24 | 24 | market (L = 5) | 5 | `features` |\n| `vsurge`",
                                       "| 2 x 2 | 4 | 24 | 21 | market (L = 5) | 5 | `features` |\n| `vsurge`"))
    assert exposure_problems(t.replace("| all 24 |\n| `rl3`", "| none |\n| `rl3`"))
    assert exposure_problems(t.replace("is m_conf = 0**", "is m_conf = 1**"))
    # the third text's confirmable mirrors restored (rl3's two fades) break the count and the totals
    assert exposure_problems(t.replace("| 3 x 2 | 6 | 36 | 36 |", "| 3 x 2 | 6 | 36 | 24 |"))
    # S1's glbx dropped from the ledger
    assert exposure_problems(t.replace("`glbx`", "`glbz`"))
    # a category made wholly confirmable again (ext, as the second text had it) breaks the count and the totals
    assert exposure_problems(t.replace("| 2 x 2 | 4 | 24 | 24 | market (L = 5) | 5 | `features` |\n| `vsurge`",
                                       "| 2 x 2 | 4 | 24 | 0 | market (L = 5) | 5 | `features` |\n| `vsurge`"))


def test_the_red_teams_rules_are_written():
    """B-1, B-2 and B-3 of the red team's read, RB-1, RB-2 and r-1 to r-9 of its re-read, and FB-1, FB-2 and f-1 to f-4
    of its fix check, each as the rule the lead ruled, found in its section."""
    t = _text()
    s2, s9, s13 = (_flat(_section(t, h)) for h in ("## 2.", "## 9.", "## 13."))
    s16, s17 = _flat(_section(t, "## 16.")), _flat(_section(t, "## 17."))
    # B-1, FB-1: an exposed variant never holds, takes no slot and credits nothing; every variant exposed; the
    # mirror's exception dropped; the pin-order condition
    assert "it can never hold, never takes a forward slot and has no creditable bound" in s2
    assert "it is every variant, so the confirmable set is empty." in s2
    assert "**The mirror's exception of the third text is dropped: it saves nothing here**" in s2
    assert "exposed: not a confirmation" in s9 and "it never holds, whatever its LB" in s9
    assert "An exposed pick never goes forward from this screen" in s13
    assert "Nothing on it is confirmed, credited or carried by this screen." in s13
    assert "Q-279's practice round included" in s2
    # the lead's ruling on FB-1: an exploratory ranking; the short list's size and rule pinned now
    assert "**The ranking rule (stage C, the ranking years only, read once; exploratory).**" in s9
    assert "K1 to K3 hold in each ranking year (K1: at least 100 trades in each of 2022 and 2023)" in s9
    assert "**e_bar > 0 pooled over 2022-2023**" in s9 and "the first **N_list = 4** are **the short list**" in s9
    assert "**(e_bar - SE) / (1 + w)** on 2022-2023, largest first" in s9
    # B-2: Student's t at the clusters' degrees of freedom, the replicated calibration and its named mutations
    assert "Student's t with G - 1 degrees of freedom" in s9
    assert "R = 2,000 replicates" in s17
    for mutation in ("**the unclustered SE** -- the whole deciding SE replaced", "**the week key shifted by -1 day**",
                     "**the normal z in place of Student's t** -- in W3 at w = 1", "**r0 charging the costs twice**"):
        assert mutation in s17, mutation
    assert "W3, few clusters, a mutation-detection world" in s17 and "in W1 and W2, at w = 1 and at w = 2" in s17
    assert "**the mean check, one-sided:**" in s17
    # FB-2: the rate checks centred on the null mean from its own stream; the mean check uncentred
    assert "rate check -- the declared statistic's and each mutation's -- reads the centred excess e_i - mu0**" in s17
    assert "**The one-sided mean check reads the uncentred e**" in s17 and "LB read on the centred excess" in s17
    assert "never from the replicates checked" in s17 and "stream 6 (section 14)" in s17
    # RB-2: r0 takes no volatility input; sigma's lookback is pinned where sigma is still used (beside)
    assert "No volatility, no time to the flatten and no walk enter r0" in s9
    assert "`h4_coin_source.SIGMA_LOOKBACK_BARS` bars (60)" in s9
    assert "E[e] <= 0 under the null, whatever the volatility" in s9
    # r-4, r-5, f-4: the manifest pinned, every field recomputed in a separate ledgered read, the once rule by category
    assert "run 1's result file, its manifest and the freeze file, each by its sha256" in s16
    assert "every field of the freeze file is recomputed and equal" in s16
    assert "That recompute is a separate read under `ts_choose`, ledgered as its own line, inside run 2" in s16
    assert "the once rule, by declaration and by category" in s16
    # r-6: a reading of a kind exposes that kind
    assert "A reading of a kind exposes that kind" in s2
    # r-8, f-1, r-9: the reference design by blob ids, the cost profile and the streams pinned
    s5, s14 = _flat(_section(t, "## 5.")), _flat(_section(t, "## 14."))
    assert "pinned now as `resolution_range.reference_design`" in s5 and "profile `assumed`" in s5
    assert "**both pinned by their git blob ids**" in s5
    assert "stream 2 W1's pilot" in s14 and "streams 3, 4 and 5 the replicates of W1, W2 and W3" in s14
    assert "**stream 6 the null-mean pilot**" in s14
    # B-3: the once rule, a crash spends it, the run-1 manifest and the recomputed picks, the sources' refusal
    assert "a crash spends the ranking read" in s16 and "no `repeat=` row is honoured" in s16
    assert "the freeze file's sha256 equals the one in run 1's result manifest" in s16
    assert "the picks recomputed from run 1's result file by section 9's choice rule equal the freeze file's" in s16
    assert "refuses a session from 2022-01-03 on under any purpose but `ts_rank`" in s16
    assert "ts_confirm" not in t
    # m-2: the count's origin is the lead's, not the operator's
    assert "**The count's origin is the lead's**" in _flat(_section(t, "## 8."))
    assert "as the operator ruled" not in _flat(t)


BLOB = re.compile(r"`(extended/resolution_range\.py|scripts/f13_resolution_map\.py)` at blob\s+`([0-9a-f]{40})`")


def test_the_reference_design_is_pinned_by_blob_ids():
    """f-1: both files of the reference design named by a 40-hex git blob id that exists in this repository's object
    store as a blob (a typo would not); the pin does not require today's file to match (a build at another blob
    refuses, section 5)."""
    import shutil
    import subprocess

    found = dict((p, h) for p, h in BLOB.findall(_flat(_section(_text(), "## 5."))))
    assert set(found) == {"extended/resolution_range.py", "scripts/f13_resolution_map.py"}, found
    if shutil.which("git") is None or not (ROOT / ".git").exists():
        pytest.skip("no git here")
    for h in found.values():
        r = subprocess.run(["git", "cat-file", "-t", h], cwd=ROOT, capture_output=True, text=True)
        assert r.returncode == 0 and r.stdout.strip() == "blob", (h, r.stderr)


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
N_REQ_M = [1, N_LIST, 372]
MDE_M = (1, N_LIST, 372)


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
        if f"{power(N_LIST, nn):.4f}" != p:
            out.append(f"power({N_LIST}, {nn}) = {p}, not {power(N_LIST, nn):.4f}")
    flat = _flat(s10)
    for n, r in ((2440, "about 0.068 R"), (488, "about 0.151 R")):
        if f"{mde(N_LIST, n):.3f}" not in r:
            out.append(f"the later exam's {r} is not MDE({N_LIST}, {n})")
        if r not in flat:
            out.append(f"the later exam's sentence lacks {r}")
    return out


def test_n_req_at_w1_is_the_brief_formula():
    for m in (1, 5, 372):
        assert n_req_w(m, 1.0) == pytest.approx(n_req(m))


def test_the_power_arithmetic_holds():
    assert power_problems(_text()) == []
    # the plain-words figures are the same arithmetic, rounded
    s0 = _flat(_section(_text(), "## 0."))
    assert "about 4,900 independent trades" in s0 and round(n_req(1), -2) == 4900
    assert "about 7,000 for each of four listed triggers" in s0 and round(n_req(N_LIST), -2) == 7000
    # the later exam at the list's size: half the MDE in R, in points, at 2,440 and at 488 effective trades
    pts = lambda n: round(mde(N_LIST, n) / 2 * 100, 1)  # noqa: E731
    assert (pts(2440), pts(488)) == (3.4, 7.6)
    assert "2,440 independent trades would detect about 3.4 points of win rate and 488 about 7.6" in s0
    s10 = _flat(_section(_text(), "## 10."))
    assert "(about 3.4 points of win rate) at 2,440 effective trades" in s10 and "(about 7.6 points) at 488" in s10
    assert "about 7,000 (n_req(4, 1) above)" in s10
    assert "the first four at most make **the short list**" in s0 and "Nothing on it is called confirmed" in s0
    # f-3: the plain words no longer say the earlier work made the fades look worse
    assert "made look worse" not in s0 and "so a fade could ride that era here" in s0


def test_the_later_exam_is_a_formula_and_an_upper_bound():
    """Section 10: the exam's trade counts left as a formula (no typed estimate), every figure an upper bound on power
    given r0's offset (f-2); section 18: the exam a later, separate declaration whose data source is open."""
    t = _text()
    s10, s18 = _flat(_section(t, "## 10.")), _flat(_section(t, "## 18."))
    assert "**n_eff,exam(c) = D_exam n_eff(c) / D(c)**" in s10
    assert "**The exam's trade counts are left as a formula, not a typed estimate**" in s10
    assert "**Each power figure is therefore an upper bound, and each n_req and MDE a lower bound**" in s10
    assert "a separate, later, read-once declaration, not drafted here**" in s18
    assert "**Its data source is open:** `docs/OPERATOR_SETUP.md` item 7" in s18
    assert "a purchase, not authorised" in s18 and "**If the list is empty, no older data is read.**" in s18
    assert "behaviour in R only, never a money step**" in s18 and "D-271" in s18 and "E-375 (1)" in s18


# ------------------------------------------------------------------------------------------------ the calibration's teeth

#: section 17's band: R replicates, the levels read, the 99 % band's z
R_REPS, LEVELS, BAND_Z = 2000, (0.05, 0.01), 2.576
#: W1: five trades a session at within-session correlation 0.3; W2: the week's share of the excess variance, its weeks
W1_TRADES, W1_RHO, W2_WEEK_SHARE, W2_WEEKS = 5, 0.3, 0.5, 104


def band_edge(p: float) -> float:
    return p + BAND_Z * math.sqrt(p * (1 - p) / R_REPS)


def understated_rates(c: float, df: int | None = None) -> tuple[float, ...]:
    """The centred statistic's one-sided rejection rate at each level when its SE is understated by c (true SE x c):
    P(Z > c q_alpha), q_alpha the declared quantile (the normal's, or Student's t at df)."""
    if df is None:
        q = [NormalDist().inv_cdf(1 - a) for a in LEVELS]
    else:
        from scipy.stats import t as student

        q = [float(student.ppf(1 - a, df)) for a in LEVELS]
    return tuple(1 - NormalDist().cdf(c * x) for x in q)


def c_unclustered(trades: int, rho: float) -> float:
    """Mutation (i): the trade-level SE over the session-clustered one, 1 / sqrt(the design effect)."""
    return 1 / math.sqrt(1 + (trades - 1) * rho)


def c_week_shift(week_share: float, sessions: int = 5) -> float:
    """Mutation (ii): one trade a session, a week variance a and a trade's own variance b (a / (a + b) the week's
    share); keyed a day early, a cluster holds four sessions of its week and the next week's Monday, so its sum's
    variance is ((s - 1)^2 a + a + s b) against the true week's (s^2 a + s b)."""
    a, b = week_share, 1 - week_share
    s = sessions
    return math.sqrt(((s - 1) ** 2 * a + a + s * b) / (s ** 2 * a + s * b))


def mutation_problems(text: str) -> list[str]:
    out = []
    s17 = _flat(_section(text, "## 17."))
    edges = tuple(band_edge(p) for p in LEVELS)
    ci, cii = c_unclustered(W1_TRADES, W1_RHO), c_week_shift(W2_WEEK_SHARE)
    ri, rii, rii_t = understated_rates(ci), understated_rates(cii), understated_rates(cii, W2_WEEKS - 1)
    for name, rates in (("(i)", ri), ("(ii)", rii), ("(ii) at t", rii_t)):
        if not all(r > e for r, e in zip(rates, edges)):
            out.append(f"mutation {name} at {rates} does not fail the band's edges {edges}")
    want = [
        "sqrt(1 + 4 x 0.3) = sqrt(2.2)",
        f"the rates are about {ri[0]:.3f} and {ri[1]:.3f} at levels 0.05 and 0.01, above the band's upper edges "
        f"{edges[0]:.3f} and {edges[1]:.3f}",
        "(16 a + a + 5 b) / (25 a + 5 b) = 22 / 30 of the true one, c = sqrt(22 / 30)",
        f"the rates are about {rii[0]:.3f} and {rii[1]:.3f} at the normal law (about {rii_t[0]:.3f} and {rii_t[1]:.3f} "
        f"at Student's t",
        f"1 / sqrt(R_0) = {1 / math.sqrt(R_REPS):.3f} of its standard deviation",
    ]
    for w in want:
        if w not in s17:
            out.append(f"section 17 lacks {w!r}")
    if abs(cii ** 2 - 22 / 30) > 1e-12 or abs(1 / ci ** 2 - 2.2) > 1e-12:
        out.append("the factors are not 22 / 30 and 2.2")
    return out


def test_mutations_i_and_ii_fail_once_centred():
    """FB-2: centred on the null mean, the declared statistic sits at its nominal rate and mutations (i) and (ii) reject
    above the band's upper edges at both levels, by the design effect and the shifted week clusters (no bar, no
    seed)."""
    assert mutation_problems(_text()) == []
    # the declared statistic, centred and with its SE right (c = 1), sits inside the band: the check can pass ...
    assert all(r <= band_edge(p) for r, p in zip(understated_rates(1.0), LEVELS))
    # ... and it can fail: the thresholds the text states (design effect about 1.17, about 1.6 trades a session)
    de_min = max((NormalDist().inv_cdf(1 - p) / NormalDist().inv_cdf(1 - band_edge(p))) ** 2 for p in LEVELS)
    assert round(de_min, 2) == 1.17 and round(1 + (de_min - 1) / W1_RHO, 1) == 1.6
    s17 = _flat(_section(_text(), "## 17."))
    assert "any design effect above about 1.17, so for any book of more than about 1.6 trades a session" in s17
    # t-5: the pass line fails at either level, so from the 0.05 level's threshold (about 1.15, about 1.5 trades)
    de_either = min((NormalDist().inv_cdf(1 - p) / NormalDist().inv_cdf(1 - band_edge(p))) ** 2 for p in LEVELS)
    assert round(de_either, 2) == 1.15 and round(1 + (de_either - 1) / W1_RHO, 1) == 1.5
    assert "fails from a design effect of about 1.15 (a book of more than about 1.5 trades a session" in s17
    # a book too thin for the mutation to show (one trade a session, or a correlation near zero) passes the band
    assert not all(r > band_edge(p) for r, p in zip(understated_rates(c_unclustered(1, W1_RHO)), LEVELS))
    assert not all(r > band_edge(p) for r, p in zip(understated_rates(c_unclustered(W1_TRADES, 0.03)), LEVELS))
    # mu0's own error (1 / sqrt(R_0) of a replicate's SD, R_0 = R) moves a rate by under a fifth of the half-width
    for p in LEVELS:
        z = NormalDist().inv_cdf(1 - p)
        assert NormalDist().pdf(z) / math.sqrt(R_REPS) < (band_edge(p) - p) / 5
    assert "under a fifth of the band's half-width at either level" in s17


#: stream 6's cells in their declared order, and its replicates a cell (section 14)
STREAM6_CELLS = ("W1 at w = 1", "W1 at w = 2", "W2 at w = 1", "W2 at w = 2", "W3 at w = 1")


def stream6_index_ranges(r0: int = R_REPS) -> list[range]:
    """t-6: cell c draws i = c R_0 + j, j = 0 to R_0 - 1."""
    return [range(c * r0, c * r0 + r0) for c in range(len(STREAM6_CELLS))]


def test_stream_6_cells_are_disjoint_and_the_week_law_is_pinned():
    """t-6: each (world, bracket) cell of stream 6 on its own index range, disjoint and of R_0 draws, the key length
    unchanged; t-4: W2's and W3's week drift Gaussian, its spread set on W2's own pilot (stream 7) by a declared rule
    before any replicate, never retuned; a planted overlap is found."""
    ranges = stream6_index_ranges()
    seen: set[int] = set()
    for r in ranges:
        assert len(r) == R_REPS and seen.isdisjoint(r)
        seen.update(r)
    assert seen == set(range(len(STREAM6_CELLS) * R_REPS))
    # a planted defect: every cell from i = 0 (common draws) overlaps
    common = [range(0, R_REPS) for _ in STREAM6_CELLS]
    assert not all(set(a).isdisjoint(b) for k, a in enumerate(common) for b in common[k + 1:])
    t = _text()
    s14, s17 = _flat(_section(t, "## 14.")), _flat(_section(t, "## 17."))
    assert "**each (world, bracket) cell on its own disjoint index range, i = c R_0 + j**" in s14
    assert "the order " + ", ".join(STREAM6_CELLS) + " (c = 0 to 4) and j = 0 to R_0 - 1" in s14
    assert "the key lengths are unchanged, every key `[seed, stream, i]`" in s14
    assert "**stream 7 W2's pilot**" in s14 and "no other stream is drawn" in s14
    assert "**The week drift is Gaussian**" in s17 and "W3 uses the same s_W" in s17
    assert "**s_W is set before any W2 or W3 replicate is drawn, on W2's own pilot (stream 7, section 14)**" in s17
    assert "never retuned to pass" in s17
    assert "**If the declared statistic still fails its pass line in W2, the build refuses**" in s17
    # the margin: the band's edge lies 2.576 Monte Carlo SDs above a nominal rate, a noise-only failure about 0.005
    assert round(1 - NormalDist().cdf(BAND_Z), 3) == 0.005
    assert "noise alone with probability about 0.005" in s17


def test_the_read_minors_are_written():
    """t-1 (any count, one included), t-2 (pooled e_bar; K1 in the ranking years) and t-3 (run 2 writes the list, and
    its recompute guard)."""
    t = _text()
    flat = _flat(t)
    assert "any count above 1" not in flat
    for h in ("## 10.", "## 18."):
        assert "at any count, one included, even were they fresh" in _flat(_section(t, h)), h
    s0, s11 = _flat(_section(t, "## 0.")), _flat(_section(t, "## 11."))
    assert "pooled over 2022 and 2023 together" in s0 and "(section 9's rule governs these words)" in s0
    assert "at least 100 trades in each ranking year" in s0 and "**K1** at least 100 trades in each ranking year" in s11
    assert "| 100 in each choice year; 100 in each ranking year |" in t
    s16, s17 = _flat(_section(t, "## 16.")), _flat(_section(t, "## 17."))
    assert "**Run 2 writes the short list into its own result file**" in s16
    assert "**The list's guard:** a short list in run 2's result file whose membership or order differs" in s17


def test_the_mutation_check_finds_a_planted_figure():
    t = _text()
    assert mutation_problems(t.replace("22 / 30 of the true one", "24 / 30 of the true one"))
    assert mutation_problems(t.replace("sqrt(1 + 4 x 0.3) = sqrt(2.2)", "sqrt(1 + 4 x 0.3) = sqrt(2.0)"))
    assert mutation_problems(t.replace("the rates are about 0.134 and", "the rates are about 0.143 and"))


def test_the_power_check_finds_a_planted_figure():
    t = _text()
    assert power_problems(t.replace("| 6,970 |", "| 6,900 |"))
    assert power_problems(t.replace("0.1512 R", "0.1500 R"))
    assert power_problems(t.replace("| 3.818 |", "| 3.800 |"))
    assert power_problems(t.replace("| 4,361 |", "| 4,906 |"))
    assert power_problems(t.replace("| 0.3009 |", "| 0.3379 |"))
    assert power_problems(t.replace("about 0.151 R", "about 0.146 R"))
    # the third text's m = 3 row in place of the list's m = 4
    assert power_problems(t.replace("| 2.498 | 6,970 | 6,691 | 6,196 |", "| 2.394 | 6,544 | 6,282 | 5,817 |"))


def test_no_grid_makes_the_operators_size_detectable_on_the_supply():
    """Section 10's claims, as arithmetic: at the book's ceiling (five trades a session, all independent) over about 490
    sessions, even one variant alone is below 80 % power at the size; from 1 to 372 hypotheses the trades needed rise by
    less than three times; counting the list rather than the grid makes the margin about 30 % smaller."""
    assert power(1, 5 * 488) < POWER
    assert n_req(1) > 5 * 488
    assert n_req(372) / n_req(1) < 3
    ratio = mde(N_LIST, 1000) / mde(372, 1000)
    assert 0.65 < ratio < 0.75  # "about 30 % smaller"


# ------------------------------------------------------------------------------------------------ the never lines


def test_the_never_lines():
    from extended import reader as RD

    t = _text()
    assert "\r\n" not in t
    # the seed-shaped literals (the house's seeds are 20YYxxxx blocks; an article id is a citation, not a seed) are
    # exactly the block the gatekeeper wrote at the pin, and no other declaration holds it
    assert set(re.findall(r"\b20\d{6}\b", t)) == {str(s) for s in SEED_BLOCK}
    lit = re.compile(r"\b(?:" + "|".join(str(s) for s in SEED_BLOCK) + r")\b")
    others = [f.relative_to(ROOT).as_posix() for f in sorted((ROOT / "prereg").glob("*.md"))
              if f != DRAFT and lit.search(f.read_text(encoding="utf-8"))]
    assert others == [], others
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
