"""Q-243: the licence guard reads H4-B's declared schema (`extended/price_levels.py`, its declared column classes)
-- H4-B's count, day and dollar columns classed by their writer's declared meaning, never by loosening the price
test; a real price column, and a price column planted into an H4-B-shaped file, still refused.

Every table here is synthetic, built by arithmetic (no randomness, so no seed): no result file is read and no cell
value is ever printed. The positive controls (`test_planted_*`, and the red team's eight plants of its B-1,
`test_the_red_teams_plants_are_refused`) each plant one price-revealing defect into a file the schema would otherwise
class and show it refused; the H4-B-shaped tables show the real findings' forms classed. A `pair` is classed only when
the reviewed pair list (`tests/price_level_pairs.csv`) names its exact label for the file's kind (the fix round of the
red team's B-1): never by its columns' classes alone.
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
    return {"flag": i % 2, "share": (i % 10) / 10.0, "count": i % 40, "day": 1 + i % 120, "index": i, "code": 7,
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
        cash = [6000.0 + 7 * k if c else 12.0 + k for k, c in zip(i, cens)]
        cols["cash_to_first_pass_censored"] = list(cens)
        cols["cash_to_first_pass"] = cash
        cols["spent_before_first_payout_censored"] = list(cens)        # the writer's identity: the cash spent to an
        cols["spent_before_first_payout"] = cash                       # event is at most the window's peak, equal
        cols["peak_oop_126"] = cash                                    # to it where the event's flag is 1
        cols["obs"] = [252] * n
        cols["passed_by_21"] = [1.0] * n
        cols["start"] = [f"2021-03-{1 + k % 28:02d}" for k in i]
    elif kind == "trades":
        st = 60 + (i * 13) % 190
        cols["stop_ticks"] = list(st)
        cols["R"] = [2.0] * n
        cols["G"] = list(2.0 * st)                                      # G / R is the stop, 100 G / R in the band
        q = np.array([0.37, 0.61, 0.83])[i % 3]
        cols["L_ticks"] = list(q * st)                                  # the writer's identities: L_ticks <= stop,
        cols["p"] = list(q * st / (q * st + 2.0 * st))                  # p = L_ticks / (L_ticks + G), G = R x stop
        cols["trade_date"] = [f"2022-05-{1 + k % 28:02d}" for k in i]
    else:
        cols["fill_failures_total"] = list(6000 + 17 * i)               # a count total in the band
        cols["n_seeds"] = [64] * n
        cols["r2_q_p50"] = [0.5 if k % 2 else 0.25 for k in i]           # 100 * 64 / q in the band
        cols["sq_p50_exact"] = ["True" if k % 2 else "False" for k in i]
        cols["worst_year"] = [""] * n                                   # a year over a quarter is in the band
        cols["horizon"] = [252] * n
        cols["sq_p10_exact"] = cols["sq_p90_exact"] = [0] * n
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
    """The pattern is anchored to H4-B's exact naming: the same content under another name is classed for nothing.
    (`results/h4_w42_input.csv` is H4-C's since Q-188d: an H4-B units table under it holds columns H4-C does not
    declare, so H4-C's schema is not applied and nothing is classed either.)"""
    hit = PS.schema_for(file)
    assert hit is None or (file == "results/h4_w42_input.csv" and hit == (PS.H4C, "w42"))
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
    assert not PS.satisfies(cls, [_cells(v) for v in _levels(N)], pl.BAND)
    assert not any(column in f.column for f, _ in classed)


def test_planted_levels_under_a_bar_name_fail_its_class():
    header, rows = h4b_table("trades", fill_bar=_levels(N))
    _, classed, notes, refused = scan(TRADES, header, rows)
    assert ("level", "fill_bar") in _labels(refused) and not PS.satisfies("bar", [_cells(v) for v in _levels(N)],
                                                                           pl.BAND)
    assert not any("fill_bar" in f.column for f, _ in classed)


def test_planted_points_over_a_percentage_in_declared_columns_is_refused():
    """Q-121's leak inside declared names: points in the trade log's `G` (ticks, unchecked), their percentage of the
    level in `p` (a probability, whose class [0, 1] the percentage satisfies): `100 * G / p` is the level, and that
    pair is not listed."""
    lev = _levels(N)
    pts = 0.25 * (40 + (np.arange(N) * 37) % 400)
    header, rows = h4b_table("trades", G=pts, p=100.0 * pts / lev)
    _, classed, notes, refused = scan(TRADES, header, rows)
    assert not any("fails its declared class" in n for n in notes)          # both columns satisfy their classes
    assert ("pair", "100*G/p") in _labels(refused) and "100*G/p" not in pl.load_pairs()[("H4-B", "trades")]


def test_planted_a_sum_of_levels_over_a_count_in_declared_columns_is_refused():
    """The sum-over-count leak inside declared names: dollars that are a level times `accounts_max` -- the pair at
    m = 1 is not listed (and the dollars break the writer's identity)."""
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
    ("bar", ["0", "1215", "1328.0"], ["5000", "15000.25", "-1", "1328.5", "3501.25"]),
    ("tickcount", ["80"], ["80.25", "-4"]),
    ("dollar", ["-49.0", "15000.25", ""], ["x"]),
    ("text", ["anything", "1"], []),
])
def test_each_class_checks_its_cells(cls, good, bad):
    assert PS.satisfies(cls, good, pl.BAND)
    for b in bad:
        assert not PS.satisfies(cls, good + [b], pl.BAND), (cls, b)


def test_no_pair_is_classed_by_its_columns_classes_alone():
    """The B-1 fix: with no pair listed, every `pair` finding of an H4-B table is refused, whatever its columns'
    classes -- only the reviewed list classes a pair."""
    for kind, file in (("units", UNITS), ("trades", TRADES), ("readings", READINGS)):
        header, rows = h4b_table(kind)
        found, classed, notes = pl.scan_lines_classed(file, _lines(header, rows), pairs={})
        pairs = {f.column for f in found if f.rule == "pair"}
        assert pairs and not any(f.rule == "pair" for f, _ in classed)
        assert any("not on the reviewed pair list" in n for n in notes)
        assert {f.column for f in pl.scan_lines(file, _lines(header, rows), pairs={}) if f.rule == "pair"} == pairs


def test_the_pair_list_is_reviewed_entries_by_meaning():
    """Every entry names H4-B or H4-C (Q-188d), a kind, an exact label of two distinct numeric columns the kind
    declares, and a reason naming both columns; m is 1 or 100 only."""
    listed = pl.load_pairs()
    assert set(listed) == {("H4-B", "units"), ("H4-B", "trades"), ("H4-B", "readings"), ("H4-C", "w42")}
    schemas = {s.name: s for s in PS.SCHEMAS}
    for (name, kind), entries in listed.items():
        decl = schemas[name].kinds[kind]
        assert entries
        for label, why in entries.items():
            a, b = pl.pair_columns(label)
            assert a in decl and b in decl and a != b and "text" not in (decl[a], decl[b])
            assert label in (f"{a}/{b}", f"100*{a}/{b}")
            assert a in why and b in why and "price" in why


def _pairs_file(tmp_path: Path, body: str) -> Path:
    f = tmp_path / "pairs.csv"
    f.write_text("# a comment\nschema,kind,pair,reason\n" + body, encoding="utf-8")
    return f


@pytest.mark.parametrize("body,match", [
    ("H4-X,units,100*obs/paid_by_21,r\n", "no schema"),
    ("H4-B,ticks,100*obs/paid_by_21,r\n", "no schema"),
    ("H4-B,units,100*anchor/paid_by_21,r\n", "not a pair label"),
    ("H4-B,units,100*obs/start,r\n", "not a pair label"),                  # a text column
    ("H4-B,units,100*obs/obs,r\n", "not a pair label"),
    ("H4-B,units,10*obs/paid_by_21,r\n", "not a pair label"),
    ("H4-B,units,100*obs/paid_by_21,\n", "all required"),
    ("H4-B,units,100*obs/paid_by_21,r\nH4-B,units,100*obs/paid_by_21,r\n", "duplicate"),
])
def test_a_malformed_pair_list_is_refused(tmp_path, body, match):
    with pytest.raises(ValueError, match=match):
        pl.load_pairs(_pairs_file(tmp_path, body))


def test_a_pair_list_with_other_columns_is_refused(tmp_path):
    f = tmp_path / "pairs.csv"
    f.write_text("schema,kind,pair,reason,extra\nH4-B,units,100*obs/paid_by_21,r,x\n", encoding="utf-8")
    with pytest.raises(ValueError, match="the columns are"):
        pl.load_pairs(f)


def test_a_missing_pair_list_lists_no_pair(tmp_path):
    assert pl.load_pairs(tmp_path / "absent.csv") == {}


def test_a_listed_pair_still_needs_both_classes():
    """The class checks stay a condition on a listed pair: `100*obs/passed_by_21` is listed, but a `passed_by_21`
    holding a 2 fails its flag class and the pair is refused."""
    header, rows = h4b_table("units", passed_by_21=[2.0] + [1.0] * (N - 1))
    found, classed, notes, refused = scan(UNITS, header, rows)
    assert "100*obs/passed_by_21" in pl.load_pairs()[("H4-B", "units")]
    assert ("pair", "100*obs/passed_by_21") in _labels(refused)
    assert any("column passed_by_21 fails its declared class flag" in n for n in notes)


# ------------------------------------------------------------------- the red team's eight plants (its B-1), refused

_I = np.arange(N)
_PTS = 0.25 * (40 + (_I * 37) % 400)
_FLAG10 = (_I % 10 == 0).astype(int)
_DOLLARS = np.where(_FLAG10 == 1, _levels(N), 12.5 + (_I % 7))
_ST = 60 + (_I * 13) % 190
PLANTS = [
    # Q-121's points over their percentage of the level, the percentage under a declared ratio or statistic
    ("A1", "trades", TRADES, dict(G=_PTS, sigma=100.0 * _PTS / _levels(N)), "100*G/sigma"),
    ("A2", "readings", READINGS, dict(r1_p10=_PTS, r1_p90=100.0 * _PTS / _levels(N)), "100*r1_p10/r1_p90"),
    ("A3", "units", UNITS, dict(net_month_1=_PTS, orders_mean=100.0 * _PTS / _levels(N)), "100*net_month_1/orders_mean"),
    # a level on the sparse flagged rows of a dollar column (10 % flagged): the level rule on the column cannot see it
    ("B1", "units", UNITS, dict(cash_to_first_pass=_DOLLARS, cash_to_first_pass_censored=_FLAG10),
     "cash_to_first_pass/cash_to_first_pass_censored"),
    ("B2", "trades", TRADES, dict(room=_DOLLARS, move_moved=_FLAG10), "room/move_moved"),
    # a whole numerator over a declared ratio that is the numerator over the level
    ("C1", "units", UNITS, dict(obs=[252] * N, taken_mean=252.0 / _levels(N)), "obs/taken_mean"),
    ("C2", "trades", TRADES, dict(stop_ticks=_ST, R=_ST / _levels(N)), "stop_ticks/R"),
    # a bar column holding level / 4 (below the band, not whole) over a constant 0.25
    ("D1", "trades", TRADES, dict(fill_bar=_levels(N) / 4.0, sigma=[0.25] * N), "fill_bar/sigma"),
]


@pytest.mark.parametrize("tag,kind,file,override,target", PLANTS, ids=[p[0] for p in PLANTS])
def test_the_red_teams_plants_are_refused(tag, kind, file, override, target):
    """Each of the red team's eight plants (Q243_BUILD_REDTEAM_2026-12-02.md, B-1) is found by the unchanged `pair`
    rule and refused. B1's label is a listed real pair (the cash spent over its censored flag): it is refused by the
    writer's identity (on the censored rows the cash spent is the window's peak out-of-pocket), the others because
    their pair is not listed (D1 also because a bar is whole)."""
    header, rows = h4b_table(kind, **override)
    found, classed, notes, refused = scan(file, header, rows)
    assert ("pair", target) in _labels(found)
    assert ("pair", target) in _labels(refused)
    assert ("pair", target) not in _labels(f for f, _ in classed)
    listed = pl.load_pairs()[("H4-B", kind)]
    if tag == "B1":
        assert target in listed and any("writer's identity the sample breaks" in n for n in notes)
    else:
        assert target not in listed
    if tag == "D1":
        assert not PS.satisfies("bar", [_cells(v) for v in _levels(N) / 4.0], pl.BAND)


#: f-1 of the fix check: Q-121's leak (points over their percentage of the level) under six listed trades pairs
TRADES_Q121 = [("100*L_ticks/p", "L_ticks", "p"), ("100*e_cost/p", "e_cost", "p"), ("100*xf_cost/p", "xf_cost", "p"),
               ("100*G/R", "G", "R"), ("100*L_ticks/R", "L_ticks", "R"), ("100*move_G2/R", "move_G2", "R")]


@pytest.mark.parametrize("target,a,b", TRADES_Q121, ids=[x[0] for x in TRADES_Q121])
def test_q121_under_a_listed_trades_pair_breaks_a_writer_identity(target, a, b):
    """Each pair is listed (a real pair), so only the trades writer's identities can refuse the plant: `p` is
    `L_ticks / (L_ticks + G)`, `G` at most `target_ticks(R, stop_ticks)`, `L_ticks` at most `stop_ticks`. A percentage
    of the level planted in `p` or `R` breaks one, and every column of a broken identity is classed in nothing."""
    header, rows = h4b_table("trades", **{a: _PTS, b: 100.0 * _PTS / _levels(N)})
    found, classed, notes, refused = scan(TRADES, header, rows)
    assert target in pl.load_pairs()[("H4-B", "trades")]
    assert ("pair", target) in _labels(found) and ("pair", target) in _labels(refused)
    assert any(f"column {c} is in a writer's identity the sample breaks" in n for n in notes for c in (a, b))


def test_the_trades_identities_hold_on_the_synthetic_table():
    header, rows = h4b_table("trades")
    found, classed, notes, refused = scan(TRADES, header, rows)
    assert ("pair", "100*G/R") in _labels(f for f, _ in classed) and notes == [] and refused == []


def test_the_residual_a_leak_in_a_tied_column_and_its_bound_together_passes():
    """Disclosed, not wanted: a level carried on the censored rows of `cash_to_first_pass` **and** of its bound
    `peak_oop_126` keeps the identity, and its pairs over the flag are listed -- it passes, as a leak under an
    allow-list entry would (the proposed row says so). This test pins the disclosure: a stronger guard changes it."""
    header, rows = h4b_table("units", cash_to_first_pass=_DOLLARS, peak_oop_126=_DOLLARS,
                             spent_before_first_payout=_DOLLARS, cash_to_first_pass_censored=_FLAG10,
                             spent_before_first_payout_censored=_FLAG10)
    found, classed, notes, refused = scan(UNITS, header, rows)
    assert ("pair", "cash_to_first_pass/cash_to_first_pass_censored") in _labels(f for f, _ in classed)


@pytest.mark.parametrize("cells,bound,flag,ok", [
    (["1", "2"], ["1", "3"], ["1", "0"], True),
    (["1", "4"], ["1", "3"], ["1", "0"], False),         # above its bound
    (["1", "2"], ["1.5", "3"], ["1", "0"], False),       # flagged, not equal
    (["", "2"], ["1", "3"], ["1", "0"], False),          # flagged, blank
    (["", "2"], ["", "3"], ["", "0"], True),             # a blank row, not flagged
    (["5", "2"], ["5", "3"], ["True", "False"], True),
    (["5", "2"], ["4", "3"], ["True", "False"], False),
])
def test_the_writers_identity_check(cells, bound, flag, ok):
    assert PS.bounded(cells, bound, flag) is ok


@pytest.mark.parametrize("check,cols,ok", [
    ("race_p", {"p": ["0.2", ""], "L_ticks": ["20", "5"], "G": ["80", "9"]}, True),     # p blank: not a race
    ("race_p", {"p": ["0.25", ""], "L_ticks": ["20", "5"], "G": ["80", "9"]}, False),
    ("race_p", {"p": ["0.2"], "L_ticks": [""], "G": ["80"]}, False),                       # p logged, L_ticks not
    ("target", {"G": ["160", "150.5"], "R": ["2", "2"], "stop_ticks": ["80", "80"]}, True),  # capped: below
    ("target", {"G": ["161"], "R": ["2"], "stop_ticks": ["80"]}, False),
    ("target", {"G": ["120"], "R": ["1.5"], "stop_ticks": ["80.5"]}, False),               # stop not whole
    ("target", {"G": ["30"], "R": [""], "stop_ticks": ["80"]}, False),
    ("at_most", {"L_ticks": ["80", ""], "stop_ticks": ["80", "60"]}, True),
    ("at_most", {"L_ticks": ["80.25"], "stop_ticks": ["80"]}, False),
])
def test_the_trades_identity_checks(check, cols, ok):
    ident = PS.Identity(check, tuple(cols))
    assert PS.identity_holds(ident, cols) is ok


def test_the_trades_identities_are_the_writers_arithmetic():
    """The guard's `target_ticks` is the writer's (`extended/three_way_baseline.py`, not imported by the guard), and
    the redraw computes G, L, L_ticks and p as the identities say (its source lines pinned); the trade log writes
    those values under those names (`scripts/h4_rebaseline.py`)."""
    from extended import three_way_baseline as TB
    for R in (0.5, 1.0, 1.5, 2.0, 2.5, 3.0, 4.0, 1.25, 0.75, 2.2):
        for stop in (1, 7, 40, 63, 80, 120, 201, 333):
            assert PS.target_ticks(R, stop) == TB.target_ticks(R, stop)
    src = (ROOT / "extended" / "three_way_baseline.py").read_text(encoding="utf-8")
    for needle in ("G = float(target_ticks(R, f.stop_ticks))",
                   "and (float(need) + e + xt) / d < G)",
                   "G = (float(need) + e + xt) / d",
                   "L = min(f.stop_ticks * d, room - e - xs)",
                   "info.update(L=L, L_ticks=L / d)",
                   "p = L / (L + G * d)",
                   'info.update(law="race", p=p,'):
        assert src.count(needle) == 1, needle
    w = (ROOT / "scripts" / "h4_rebaseline.py").read_text(encoding="utf-8")
    for needle in ('"stop_ticks": int(f.stop_ticks),', '"R": R_val,', 'R_val = float(r["R"])', '"G": float(r["G"]),',
                   '"L_ticks": "" if r.get("L_ticks") is None else float(r["L_ticks"]),',
                   '"p": "" if r.get("p") is None else float(r["p"]),'):
        assert needle in w, needle
    assert {i.check: i.columns for i in PS.H4B.identities["trades"]} == {
        "race_p": ("p", "L_ticks", "G"), "target": ("G", "R", "stop_ticks"), "at_most": ("L_ticks", "stop_ticks")}


def test_the_writers_identity_holds_by_construction():
    """The identity is the writer's arithmetic: `spent_to_event` (the cash spent to an event, censored at W) is at most
    `peak_oop` over W and equal to it when the event did not come by W -- on a deterministic path, every event close.
    And the writer computes the tied columns that way (`extended/h4_audit.py`)."""
    from extended import journey_measures as JM
    w = 126
    rel = np.concatenate([[0.0], -np.cumsum(0.5 + (np.arange(1, 300) * 37) % 11) + 3.0 * (np.arange(1, 300) % 23)])
    peak = JM.peak_oop(rel, w)
    for ev in [1, 5, 60, w, w + 1, 400, float("nan")]:
        spent, cens = JM.spent_to_event(rel, ev, w)
        assert spent <= peak + 1e-12
        assert (spent == peak) if cens else True
    src = (ROOT / "extended" / "h4_audit.py").read_text(encoding="utf-8")
    for needle in ("spent_pass, pass_cens = JM.spent_to_event(rel, fp_val, W_win)",
                   "spent_pay, pay_cens = JM.spent_to_event(rel, fy_val, W_win)",
                   '"peak_oop_126": float(JM.peak_oop(rel, W_win))',
                   "spent_pass_252, pass_cens_252 = JM.spent_to_event(rel, fp_val, year_win)",
                   "spent_pay_252, pay_cens_252 = JM.spent_to_event(rel, fy_val, year_win)",
                   "peak252 = JM.peak_oop(rel, year_win)"):
        assert needle in src, needle
    assert {i.check for i in PS.H4B.identities["units"]} == {"bounded"}
    tied = {c for i in PS.H4B.identities["units"] for c in i.columns[:2]}
    assert tied == {"cash_to_first_pass", "spent_before_first_payout", "cash_to_first_pass_252",
                    "spent_before_first_payout_252", "peak_oop_126", "peak_oop_12_months"}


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
    (r / pl.PAIRS_REL).write_bytes((ROOT / pl.PAIRS_REL).read_bytes())     # the reviewed pair list, as on master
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


def test_without_the_pair_list_the_hook_refuses_every_pair(repo):
    (repo / pl.PAIRS_REL).unlink()
    _write(repo / UNITS, *h4b_table("units"))
    assert _git(repo, "add", "-A").returncode == 0
    rep = pl.check_tree(repo, source="index")
    assert rep.refused and all(f.rule == "pair" for f in rep.refused)
    assert not any(f.rule == "pair" for f, _ in rep.classed)
    out = _hook(repo)
    assert out.returncode == 1


def test_the_pair_lists_stale_entry_check_on_demand(tmp_path):
    """f-4: `pair_usage` (and `check_price_levels --pair-usage`) names each listed entry no declared file in the given
    folders used; run on synthetic folders here, never on the run folders in the fast tier."""
    d = tmp_path / "results"
    _write(d / Path(UNITS).name, *h4b_table("units"))
    _write(d / "other.csv", ["a"], [[1]])
    listed = {("H4-B", "units"): {"cash_to_first_pass/cash_to_first_pass_censored": "r", "100*obs/passed_by_21": "r",
                                  "100*b_historical/fill_failures": "an entry no file uses"}}
    unused, skipped, n = pl.pair_usage(sorted(d.glob("*.csv")), pairs=listed)
    assert unused == [("H4-B", "units", "100*b_historical/fill_failures")] and n == 1 and [Path(s).name for s in skipped] == [
        "other.csv"]
    out = subprocess.run([sys.executable, str(ROOT / "scripts" / "check_price_levels.py"), "--pair-usage", str(d)],
                         capture_output=True, text=True, timeout=120, env=_clean_env())
    assert out.returncode == 1 and "1 declared files scanned" in out.stdout and "unused pair entry: H4-B," in out.stdout
