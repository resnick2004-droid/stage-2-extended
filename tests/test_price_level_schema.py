"""Q-243: the licence guard reads H4-B's declared schema (`extended/price_levels.py`, its declared column classes)
-- H4-B's count, day and dollar columns classed by their writer's declared meaning, never by loosening the price
test; a real price column, and a price column planted into an H4-B-shaped file, still refused.

Every table here is synthetic, built by arithmetic (no randomness, so no seed): no result file is read and no cell
value is ever printed. The positive controls (`test_planted_*`) each plant one price-revealing defect into a file the
schema would otherwise class and show it refused; the H4-B-shaped tables show the real findings' forms classed.
"""
from __future__ import annotations

import ast
import csv
import os
import re
import subprocess
import sys
from pathlib import Path

import numpy as np
import pytest

from extended import price_levels as pl

PS = pl            # the declared classes live in the guard's module (F-13's deciding-files closure)

ROOT = Path(__file__).resolve().parent.parent
UNITS = "results/h4_units_naive_coin_p6.csv"
TRADES = "results/h4_trades_p16_p2.csv"
READINGS = "results/h4_readings_p15_p7.csv"
N = 60


# ------------------------------------------------------------------------------------------------------- tables

def _levels(n: int, base: float = 14000.0) -> np.ndarray:
    """n distinct levels inside the band on the 0.25 grid, fractional ticks included (deterministic)."""
    return base + 0.25 * ((np.arange(n) * 7919) % 20000)


def _default(cls: str, i: int) -> object:
    return {"flag": i % 2, "share": (i % 10) / 10.0, "count": i % 40, "day": 1 + i % 120, "index": i, "code": 1,
            "year": 2020 + i % 4, "bar": 900 + i % 300, "tickcount": 40 + i % 60, "dollar": round(-80.5 + 3.25 * i, 2),
            "ticks": 1.5 + 0.5 * (i % 30), "ratio": 0.5 + 0.01 * i, "stat": 0.1 * i, "text": f"label{i % 3}"}[cls]


def h4b_table(kind: str, n: int = N, **override) -> tuple[list[str], list[list[object]]]:
    """An H4-B-shaped table of `kind` with every declared column, its cells satisfying their classes, built to show
    the forms the real parts' findings take (Q-243's scan of the PC's parts): dollars in the band on the flagged rows
    (`pair` over a flag), a count total in the band (`level`), a count over a share, ticks over a reward multiple and
    `be_open` (`name`). `override[column]` replaces a column by a list (or adds one)."""
    decl = PS.H4B.kinds[kind]
    cols: dict[str, list[object]] = {c: [_default(k, i) for i in range(n)] for c, k in decl.items()}
    i = np.arange(n)
    if kind == "units":
        cens = (i % 5 < 2).astype(int)                                  # 40 % flagged: no level on the dollars
        cols["cash_to_first_pass_censored"] = list(cens)
        cols["cash_to_first_pass"] = [6000.0 + 7 * k if c else 120.0 + k for k, c in zip(i, cens)]
        cols["obs"] = [252] * n
        cols["passed_by_21"] = [1.0] * n
        cols["start"] = [f"2021-03-{1 + k % 28:02d}" for k in i]
    elif kind == "trades":
        st = 60 + (i * 13) % 190
        cols["stop_ticks"] = list(st)
        cols["R"] = [2.0] * n
        cols["G"] = list(2.0 * st)                                      # G / R is the stop, 100 G / R in the band
        cols["trade_date"] = [f"2022-05-{1 + k % 28:02d}" for k in i]
    else:
        cols["fill_failures_total"] = list(6000 + 17 * i)               # a count total in the band
        cols["n_seeds"] = [64] * n
        cols["r2_q_p50"] = [0.5 if k % 2 else 0.25 for k in i]           # 100 * 64 / q in the band
        cols["sq_p50_exact"] = ["True" if k % 2 else "False" for k in i]
    for c, v in override.items():
        cols[c] = list(v)
    header = list(cols)
    return header, [[cols[c][r] for c in header] for r in range(n)]


def _cells(v: object) -> str:
    return repr(float(v)) if isinstance(v, (float, np.floating)) else str(v)


def _write(path: Path, header: list[str], rows: list[list[object]]) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(header)
        for r in rows:
            w.writerow([_cells(v) for v in r])
    return path


def _lines(header: list[str], rows: list[list[object]], sep: str = ",") -> list[str]:
    return [sep.join(header) + "\n"] + [sep.join(_cells(v) for v in r) + "\n" for r in rows]


def scan(file: str, header, rows):
    """(every finding, the classed ones with reasons, the notes, the refused ones)."""
    sep = "\t" if file.endswith(".tsv") else ","
    found, classed, notes = pl.scan_lines_classed(file, _lines(header, rows, sep))
    done = {id(f) for f, _ in classed}
    return found, classed, notes, [f for f in found if id(f) not in done]


def _labels(fs) -> set[tuple[str, str]]:
    return {(f.rule, f.column) for f in fs}


# ------------------------------------------------------------------------------- the guard itself is unchanged

def test_the_price_test_is_not_loosened():
    """The rules' constants and the rule set are what Q-131 declared: no band narrowed, no share raised, no multiplier
    or rule dropped, the sample not shortened (the brief's design latitude)."""
    assert pl.BAND == (5000.0, 30000.0) and pl.TICK == 0.25 and pl.GRID_TOL == 0.02
    assert pl.MOSTLY == 0.5 and pl.MIN_HITS == 3 and pl.SAMPLE_ROWS == 1000
    assert pl.MULTIPLIERS == (1.0, 100.0) and pl.RULES == ("name", "level", "pair", "timestamp")


# ------------------------------------------------------------------------- H4-B's real forms, classed by meaning

@pytest.mark.parametrize("kind,file,expect", [
    ("units", UNITS, {("pair", "cash_to_first_pass/cash_to_first_pass_censored"),
                      ("pair", "100*obs/passed_by_21")}),
    ("trades", TRADES, {("pair", "100*G/R"), ("pair", "100*stop_ticks/R"), ("name", "be_open")}),
    ("readings", READINGS, {("level", "fill_failures_total"), ("pair", "100*n_seeds/r2_q_p50"),
                            ("pair", "fill_failures_total/r2_q_p50")}),
])
def test_h4b_findings_are_classed_by_their_columns_meaning(kind, file, expect):
    header, rows = h4b_table(kind)
    found, classed, notes, refused = scan(file, header, rows)
    assert expect <= _labels(found), "the synthetic table shows the real parts' forms"
    assert refused == [] and notes == []
    assert pl.scan_lines(file, _lines(header, rows)) == []                  # the default scan drops classed findings
    assert len(pl.scan_lines(file, _lines(header, rows), schema=False)) == len(found)
    decl = PS.H4B.kinds[kind]
    for f, why in classed:
        assert why.startswith(f"H4-B {kind} schema")
        cols = [f.column] if f.rule != "pair" else f.column.rpartition("*")[2].split("/")
        for c in cols:
            assert f"{c} is {PS.CLASSES[decl[c]]} ({decl[c]})" in why or f.rule == "name"
    text = " ".join(why for _, why in classed) + " ".join(map(str, found))
    for r in rows[:10]:
        for v in r:
            if isinstance(v, float) and abs(v) >= 1000:
                assert repr(v) not in text                                  # names and classes, never a value


@pytest.mark.parametrize("file", [UNITS, "results/h4_units_p14.csv", "results/h4_units_p16_p7.csv",
                                  "results/h4_units_naive_coin_p12.csv"])
def test_every_h4b_name_form_is_declared(file):
    assert PS.schema_for(file) == (PS.H4B, "units")


# ------------------------------------------------------------------------------- the positive controls (refused)

@pytest.mark.parametrize("file", [
    "results/h4_units_naive_coin_p6_x.csv", "results/h4x_units_naive_coin_p6.csv",
    "results/sub/h4_units_naive_coin_p6.csv",
    "h4_units_naive_coin_p6.csv", "results/h4_units_p17_p1.csv", "results/h4_units_naive_coin_p0.csv",
    "results/h4_units_naive_coin_p100.csv", "results/h4_units_naive_coin_p6.tsv", "results/H4_units_naive_coin_p6.csv",
    "results/h4_units_naive_coin_pc.csv", "results/h4_sigma_drops_p16.csv", "vendor/results/h4_units_p14.csv",
    "results/h4_units_naive_coin_p6.csv/x.csv", "results/h4_supply.csv", "results/h4_w42_input.csv"])
def test_planted_an_h4b_table_under_any_other_name_is_refused(file):
    """The pattern is anchored to H4-B's exact naming: the same content under another name is classed for nothing."""
    assert PS.schema_for(file) is None
    header, rows = h4b_table("units")
    found, classed, notes, refused = scan(file, header, rows)
    assert classed == [] and refused and len(refused) == len(found)


def test_planted_a_new_level_column_refuses_the_whole_file():
    lev = _levels(N)
    header, rows = h4b_table("units", anchor=lev)
    found, classed, notes, refused = scan(UNITS, header, rows)
    assert ("level", "anchor") in _labels(refused)
    assert classed == [] and len(refused) == len(found) > 1                # nothing in the file is classed
    assert any("undeclared columns ['anchor']" in n for n in notes)


def test_planted_a_points_column_beside_its_percentage_is_refused():
    lev = _levels(N)
    pts = 0.25 * (40 + (np.arange(N) * 37) % 400)
    header, rows = h4b_table("trades", x_pts=pts, x_pct=100.0 * pts / lev)
    _, classed, _, refused = scan(TRADES, header, rows)
    assert ("pair", "100*x_pts/x_pct") in _labels(refused) and classed == []


def test_planted_a_price_column_by_name_is_refused():
    header, rows = h4b_table("trades", entry_price=["x"] * N)
    _, classed, _, refused = scan(TRADES, header, rows)
    assert ("name", "entry_price") in _labels(refused) and classed == []


@pytest.mark.parametrize("kind,file,column", [
    ("units", UNITS, "net_month_1"),                # dollars: a level there is refused by the level rule
    ("units", UNITS, "peak_oop_126"),
    ("trades", TRADES, "need"),
    ("trades", TRADES, "G"),                        # ticks
    ("trades", TRADES, "sigma"),                    # a ratio
    ("readings", READINGS, "r1_p50"),               # a statistic of a measure
])
def test_planted_levels_under_a_declared_non_count_name_are_refused(kind, file, column):
    header, rows = h4b_table(kind, **{column: _levels(N)})
    _, classed, notes, refused = scan(file, header, rows)
    assert ("level", column) in _labels(refused)
    assert ("level", column) not in _labels(f for f, _ in classed)


@pytest.mark.parametrize("kind,file,column", [
    ("units", UNITS, "fill_failures"),              # a count
    ("units", UNITS, "first_pass_days"),            # a day count
    ("units", UNITS, "start_idx"),                  # an index
    ("readings", READINGS, "fill_failures_total"),  # the count total the real readings show in the band
])
def test_planted_levels_under_a_declared_count_name_fail_its_class(kind, file, column):
    """A level on the 0.25 grid is a whole number one time in four: a count, day or index holding levels fails its
    class, and the level finding is refused."""
    header, rows = h4b_table(kind, **{column: _levels(N)})
    _, classed, notes, refused = scan(file, header, rows)
    assert ("level", column) in _labels(refused)
    assert any(f"column {column} fails its declared class" in n for n in notes)
    assert not any(column in f.column for f, _ in classed)                  # nothing involving it is classed


@pytest.mark.parametrize("column,cls", [("cash_to_first_pass_censored", "flag"), ("share_months_positive", "share")])
def test_planted_levels_under_a_flag_or_share_name_fail_its_class(column, cls):
    header, rows = h4b_table("units", **{column: _levels(N)})
    _, classed, notes, refused = scan(UNITS, header, rows)
    assert ("level", column) in _labels(refused)
    assert any(f"column {column} fails its declared class {cls}" in n for n in notes)
    assert not any(column in f.column for f, _ in classed)


def test_planted_levels_under_a_bar_name_fail_its_class():
    header, rows = h4b_table("trades", fill_bar=_levels(N))
    _, classed, notes, refused = scan(TRADES, header, rows)
    assert ("level", "fill_bar") in _labels(refused) and any("column fill_bar fails" in n for n in notes)


def test_planted_points_over_a_percentage_in_declared_columns_is_refused():
    """Q-121's leak inside declared names: points in the trade log's `G` (ticks, unchecked), their percentage of the
    level in `p` (a probability, whose class [0, 1] the percentage satisfies): `100 * G / p` is the level. A non-whole
    numerator over a share is never classed."""
    lev = _levels(N)
    pts = 0.25 * (40 + (np.arange(N) * 37) % 400)
    header, rows = h4b_table("trades", G=pts, p=100.0 * pts / lev)
    _, classed, notes, refused = scan(TRADES, header, rows)
    assert notes == []                                                       # both columns satisfy their classes
    assert ("pair", "100*G/p") in _labels(refused)


def test_planted_a_sum_of_levels_over_a_count_in_declared_columns_is_refused():
    """The sum-over-count leak inside declared names: dollars that are a level times `accounts_max`. A non-whole
    numerator over a non-flag at m = 1 is never classed."""
    lev = _levels(N)
    k = 3 + np.arange(N) % 17
    header, rows = h4b_table("units", cash_to_first_pass=lev * k, accounts_max=k,
                             cash_to_first_pass_censored=[0] * N)
    _, classed, notes, refused = scan(UNITS, header, rows)
    assert ("pair", "cash_to_first_pass/accounts_max") in _labels(refused)


@pytest.mark.parametrize("change", ["kind_swap", "missing_identifying", "repeated", "timestamp"])
def test_planted_a_changed_header_is_not_classed(change):
    if change == "kind_swap":                                               # a trade log under a units name
        header, rows = h4b_table("trades")
        file = UNITS
    else:
        header, rows = h4b_table("units")
        file = UNITS
        if change == "missing_identifying":
            j = header.index("seed")
            header = header[:j] + header[j + 1:]
            rows = [r[:j] + r[j + 1:] for r in rows]
        elif change == "repeated":
            header = header + ["obs"]
            rows = [r + [252] for r in rows]
        else:
            header = header + ["bar_time"]
            rows = [r + [f"2021-03-01 09:{30 + i % 30:02d}:00"] for i, r in enumerate(rows)]
    found, classed, notes, refused = scan(file, header, rows)
    assert classed == [] and refused and len(refused) == len(found)
    assert any("schema is not applied" in n for n in notes)
    if change == "timestamp":
        assert any(f.rule == "timestamp" for f in refused)


# --------------------------------------------------------------------------------------- the class rules, unit

@pytest.mark.parametrize("cls,good,bad", [
    ("flag", ["0", "1", "1.0", "", "True", "false", "nan"], ["2", "0.5", "x", "-1"]),
    ("share", ["0", "0.25", "1", "", "nan"], ["1.01", "-0.1", "x"]),
    ("count", ["0", "3", "12.0", "", "inf"], ["-1", "2.5", "15000.25", "x"]),
    ("day", ["127.0", "1"], ["-2", "0.5"]),
    ("index", ["-1", "0", "7"], ["-2", "1.5"]),
    ("year", ["2021", "2023.0"], ["15000", "21.5"]),
    ("bar", ["0", "1215", "1328.5"], ["5000", "15000.25", "-1"]),
    ("tickcount", ["80"], ["80.25", "-4"]),
    ("dollar", ["-49.0", "15000.25", ""], ["x"]),
    ("text", ["anything", "1"], []),
])
def test_each_class_checks_its_cells(cls, good, bad):
    assert PS.satisfies(cls, good, pl.BAND)
    for b in bad:
        assert not PS.satisfies(cls, good + [b], pl.BAND), (cls, b)


def test_the_pair_table():
    r = PS._pair_reason
    for a in PS.CLASSES:
        assert r(a, "text", 100.0) is None and r("text", a, 1.0) is None
        if a != "text":
            assert r(a, "flag", 1.0) and r(a, "flag", 100.0)                # over a flag: the numerator's own column
    for a in PS.WHOLE:
        for b in set(PS.CLASSES) - {"text"}:
            assert r(a, b, 1.0) and r(a, b, 100.0)
    for a in PS.UNCHECKED | {"share"}:
        assert r(a, "share", 100.0) is None and r(a, "share", 1.0) is None  # points over a percentage
        for b in (set(PS.CLASSES) - {"text", "flag", "share"}):
            assert r(a, b, 1.0) is None                                     # a sum over a count
            assert r(a, b, 100.0)


def test_level_is_classed_only_for_whole_counts():
    assert PS.LEVEL_OK == {"count", "day", "index", "year"} and PS.LEVEL_OK <= PS.WHOLE
    assert not (PS.LEVEL_OK & (PS.UNCHECKED | {"share", "flag", "text", "bar", "tickcount", "code"}))


def test_only_be_open_is_classed_for_the_name_rule():
    assert {k: set(v) for k, v in PS.H4B.name_ok.items()} == {"trades": {"be_open"}}
    for kind, decl in PS.H4B.kinds.items():
        named = {c for c in decl if pl.is_level_name(c)}
        assert named == set(PS.H4B.name_ok.get(kind, {})), (kind, named)


# ------------------------------------------------------------------------- the writer's declaration, pinned

def _src(rel: str) -> ast.Module:
    return ast.parse((ROOT / rel).read_text(encoding="utf-8"))


def _assigned(tree: ast.Module, name: str):
    for node in tree.body:
        targets = (node.targets if isinstance(node, ast.Assign)
                   else [node.target] if isinstance(node, ast.AnnAssign) else [])
        if any(isinstance(t, ast.Name) and t.id == name for t in targets):
            return ast.literal_eval(node.value)
    raise AssertionError(f"{name} not assigned")


WRITERS = ("scripts/h4_rebaseline.py", "extended/h4_audit.py", "extended/journey_measures.py")


def _written_names() -> list[re.Pattern]:
    """Every string constant and f-string template (its fields any word) in the writers' code."""
    pats: list[re.Pattern] = []
    for rel in WRITERS:
        for node in ast.walk(_src(rel)):
            if isinstance(node, ast.Constant) and isinstance(node.value, str):
                pats.append(re.compile(re.escape(node.value)))
            elif isinstance(node, ast.JoinedStr):
                parts = [re.escape(v.value) if isinstance(v, ast.Constant) else r"[A-Za-z0-9]+" for v in node.values]
                pats.append(re.compile("".join(parts)))
    return pats


def test_the_trade_log_is_the_writers_declared_columns():
    tree = _src("scripts/h4_rebaseline.py")
    assert tuple(PS.H4B_TRADES) == tuple(_assigned(tree, "TRADE_LOG_COLS"))
    assert set(_assigned(tree, "BASELINES")) == {b for b in ("naive_coin", "p14", "p15", "p16")}
    for b in _assigned(tree, "BASELINES"):
        assert PS.schema_for(f"results/h4_readings_{b}_p3.csv") == (PS.H4B, "readings")


@pytest.mark.parametrize("kind", ["units", "readings"])
def test_every_declared_column_is_written_by_the_writer(kind):
    """The units and readings columns are assembled in code (dicts, f-strings): each declared name is one the writer
    writes. A column the writer adds is undeclared, and its file is classed for nothing (fail-safe)."""
    pats = _written_names()
    missing = [c for c in PS.H4B.kinds[kind] if not any(p.fullmatch(c) for p in pats)]
    assert missing == []


# -------------------------------------------------------------------------------- a repository's index (the hook)

def _clean_env() -> dict[str, str]:
    return {k: v for k, v in os.environ.items()
            if k not in ("GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE", "GIT_PREFIX")}


def _git(repo: Path, *args: str) -> subprocess.CompletedProcess:
    return subprocess.run(["git", *args], cwd=repo, capture_output=True, text=True, timeout=60, env=_clean_env())


@pytest.fixture
def repo(tmp_path: Path) -> Path:
    r = tmp_path / "repo"
    r.mkdir()
    assert _git(r, "init", "-q").returncode == 0
    (r / "tests").mkdir()
    (r / pl.ALLOWLIST_REL).write_text("file,rule,column,reason\n", encoding="utf-8")
    return r


def _hook(repo: Path) -> subprocess.CompletedProcess:
    return subprocess.run([sys.executable, str(ROOT / "scripts" / "check_price_levels.py"), "--root", str(repo),
                           "--index", str(repo / ".git" / "index")], capture_output=True, text=True, timeout=120,
                          env=_clean_env())


def test_staged_h4b_parts_pass_the_hook_with_an_empty_allow_list(repo):
    for kind, file in (("units", UNITS), ("trades", TRADES), ("readings", READINGS)):
        _write(repo / file, *h4b_table(kind))
    assert _git(repo, "add", "-A").returncode == 0
    rep = pl.check_tree(repo, source="index")
    assert rep.refused == [] and rep.stale == [] and rep.notes == []
    assert {f.file for f, _ in rep.classed} == {UNITS, TRADES, READINGS}
    assert len(rep.classed) == len(rep.findings)
    out = _hook(repo)
    assert out.returncode == 0, out.stdout + out.stderr
    assert f"{len(rep.classed)} classed by a declared schema" in out.stdout


def test_a_staged_planted_h4b_part_is_refused_by_the_hook(repo):
    _write(repo / UNITS, *h4b_table("units", net_month_1=_levels(N)))
    assert _git(repo, "add", "-A").returncode == 0
    out = _hook(repo)
    assert out.returncode == 1
    assert f"{UNITS}: level net_month_1" in out.stdout


def test_an_allow_list_entry_for_a_classed_finding_is_stale(repo):
    """The schema and the allow-list never both accept one finding: an entry left for a classed finding goes stale."""
    _write(repo / READINGS, *h4b_table("readings"))
    (repo / pl.ALLOWLIST_REL).write_text("file,rule,column,reason\n"
                                         f"{READINGS},level,fill_failures_total,a count total\n", encoding="utf-8")
    assert _git(repo, "add", "-A").returncode == 0
    rep = pl.check_tree(repo, source="index")
    assert rep.refused == [] and [a.column for a in rep.stale] == ["fill_failures_total"]
