"""Q-188d: the price-level scan's unclassed findings on H4's held files, each diagnosed from the code that defines its
columns (`docs/reviews/Q188D_DIAGNOSIS_2026-12-09.md`), none a price level or a value carrying one.

The names-only scan of the merged H4-B files (the four baselines' units, trades and readings) and of H4-C's
`results/h4_w42_input.csv` (with the H4-B parts the auditor's `h4_*.csv` glob also reaches) left eight `pair` findings
no declared schema classed: five over H4-B units columns, and three over H4-C's file, which no schema declared. Each is
a dollar figure or a count over a count, an index or a count of sessions, in the band by its magnitudes. They are
classed by the guard's reviewed mechanism for these files -- the declared schema and the reviewed pair list
(`tests/price_level_pairs.csv`), not `tests/price_level_allowlist.csv`, whose entries for files no tree holds would be
stale in `tests/test_results_no_price_levels.py` -- with H4-C declared as H4-B was (Q-243): its columns pinned to its
writer's, each measure with its H4-B units class, a writer identity on the cash spent.

The tests here:
- each listed pair's columns keep their kind: the source text that defines each (the writer's formula, the measure's
  function) is pinned, and a planted change to any one is caught (`defining_code_problems`, its positive controls);
- H4-C's declaration is its writer's columns and classes; its three pairs are classed on a synthetic table; a price
  planted under a listed pair breaks the identity and is refused, an unlisted pair is refused, a changed header
  classes nothing, and the residual (a level in the tied column and its bound together) is disclosed;
- H4-B's five pairs are classed on a synthetic units table, and refused without the list.

Every table is synthetic, built by arithmetic (no randomness, so no seed); no result file is read and no cell value is
printed.
"""
from __future__ import annotations

import os
import re
import subprocess
from pathlib import Path
from typing import Mapping

import numpy as np
import pytest

from extended import price_levels as pl

ROOT = Path(__file__).resolve().parent.parent
W42 = "results/h4_w42_input.csv"
UNITS = "results/h4_units_naive_coin.csv"
N = 60

#: the eight findings Q-188d classed as false positives, each now on the reviewed pair list
Q188D_PAIRS: dict[tuple[str, str], tuple[str, ...]] = {
    ("H4-B", "units"): ("100*move_trades/start_idx",
                        "100*first_payout_size/evaluations_before_first_pass",
                        "100*first_payout_size_252/evaluations_before_first_pass",
                        "100*first_payout_size/evaluations_before_first_pass_252",
                        "100*first_payout_size_252/evaluations_before_first_pass_252"),
    ("H4-C", "w42"): ("100*cash_to_first_pass/accounts_max",
                      "100*cash_to_first_pass/first_pass_days",
                      "100*cash_to_first_pass/orders_max"),
}

_AUDIT = "extended/h4_audit.py"
_JM = "extended/journey_measures.py"
_FIRM = "extended/three_way_firm.py"
#: each column of the eight pairs: the source lines that define its kind (a count, an index, sessions, dollars)
DEFINING: dict[str, tuple[tuple[str, str], ...]] = {
    "move_trades": (("extended/three_way_baseline.py", 'c["move_trades"] += 1'),
                    ("scripts/h4_rebaseline.py", '"move_trades": int(rec.move_trades[j_lane]),')),
    "start_idx": ((_AUDIT, '"start_idx": int(start),'),),
    "first_payout_size": ((_AUDIT, "first_pay_arr = [cash for d, cash in arrivals if int(d) <= W_win]"),
                          (_AUDIT, 'first_pay_size = float(first_pay_arr[0]) if first_pay_arr else float("nan")'),
                          (_AUDIT, '"first_payout_size": first_pay_size,'),
                          (_FIRM, "arr = payout_arrivals([(f.activation_day, int(lag), f.payout_days, f.payout_cash) "
                                  "for f in path.funded],")),
    "first_payout_size_252": ((_AUDIT, "arr252 = [(int(d), float(c)) for d, c in arrivals if 1 <= int(d) <= year_win]"),
                              (_AUDIT, 'first_pay_size_252 = float(arr252[0][1]) if arr252 else float("nan")'),
                              (_AUDIT, '"first_payout_size_252": first_pay_size_252,'),
                              (_FIRM, "arr = payout_arrivals([(f.activation_day, int(lag), f.payout_days, "
                                      "f.payout_cash) for f in path.funded],")),
    "evaluations_before_first_pass": (
        (_AUDIT, "evals_pass, evals_cens = JM.evaluations_to_first_pass([c.purchase_day for c in path.combines], "
                 "fp_val, W_win)"),
        (_AUDIT, '"evaluations_before_first_pass": float(evals_pass),'),
        (_JM, "return float(sum(1 for d in days if d < fp)), False"),
        (_JM, "return float(sum(1 for d in days if d <= int(window))), True")),
    "evaluations_before_first_pass_252": (
        (_AUDIT, "evals_pass_252, evals_cens_252 = JM.evaluations_to_first_pass([c.purchase_day for c in "
                 "path.combines], fp_val, year_win)"),
        (_AUDIT, '"evaluations_before_first_pass_252": float(evals_pass_252),'),
        (_JM, "return float(sum(1 for d in days if d < fp)), False"),
        (_JM, "return float(sum(1 for d in days if d <= int(window))), True")),
    "cash_to_first_pass": ((_AUDIT, "spent_pass, pass_cens = JM.spent_to_event(rel, fp_val, W_win)"),
                           (_AUDIT, '"cash_to_first_pass": float(spent_pass),'),
                           (_JM, "return M.spent_before(r, int(e)), False"),
                           (_JM, "return M.spent_before(r, int(window) + 1), True"),
                           ("extended/user_measures.py",
                            "return float(max(0.0, -float(np.min(r[:k])))) if k > 0 else 0.0"),
                           (_FIRM, "rel = np.asarray(path.path.cash_series, float)[:horizon + 1] - float(bankroll)")),
    "accounts_max": ((_AUDIT, '"accounts_max": float(wl["accounts_max"]),'),
                     (_AUDIT, 'days.append({"accounts": ac, "taken": tk, "offered": offered})'),
                     (_JM, 'a.append(int(d["accounts"]))'),
                     (_JM, '"accounts_max": float(np.max(a))')),
    "orders_max": ((_AUDIT, '"orders_max": float(wl["orders_max"]),'),
                   (_JM, "o.append(len(t))"),
                   (_JM, '"orders_max": float(np.max(o))')),
    "first_pass_days": ((_AUDIT, "fp_days = float(fp_val) if (math.isfinite(fp_val) and fp_val <= W_win) "
                                 "else float(W_win + 1)"),
                        (_AUDIT, '"first_pass_days": fp_days,'),
                        (_FIRM, "passes = [c.resolved_on for c in path.combines if c.passed and c.resolved_on is not "
                                "None]")),
}
#: H4-C's file is the units' cells copied, cell for cell, under the same names
H4C_COPY: tuple[tuple[str, str], ...] = (
    ("scripts/h4_collect.py", 'upath = rdir / f"h4_units_{bname}.csv"'),
    ("scripts/h4_collect.py", "raw = r[k].strip()"),
    ("scripts/h4_collect.py", "mats[k][si, ci] = v"),
    ("extended/h4_collect.py", 'rec[k] = "" if math.isnan(v) else repr(v)'),
)


def _sources() -> dict[str, str]:
    files = {f for needles in DEFINING.values() for f, _ in needles} | {f for f, _ in H4C_COPY}
    return {f: (ROOT / f).read_text(encoding="utf-8") for f in sorted(files)}


def defining_code_problems(sources: Mapping[str, str]) -> list[str]:
    """Each column whose defining source text is no longer in its file (names only), and H4-C's copy likewise."""
    out = [f"{col}: {f} no longer holds {needle!r}" for col, needles in DEFINING.items()
           for f, needle in needles if needle not in sources.get(f, "")]
    out += [f"H4-C copy: {f} no longer holds {needle!r}" for f, needle in H4C_COPY if needle not in sources.get(f, "")]
    return out


# ------------------------------------------------------------------------------- the defining code keeps its kind

def test_every_listed_pairs_columns_have_their_defining_code_pinned():
    cols = {c for entries in Q188D_PAIRS.values() for label in entries for c in pl.pair_columns(label)}
    assert cols == set(DEFINING)
    assert defining_code_problems(_sources()) == []


@pytest.mark.parametrize("column", sorted(DEFINING))
def test_a_changed_defining_line_is_caught(column):
    """Positive control: each column's first defining line replaced by a price-reading form is caught."""
    src = _sources()
    f, needle = DEFINING[column][0]
    src[f] = src[f].replace(needle, f"{column} = float(bar.close)")
    got = defining_code_problems(src)
    assert any(g.startswith(f"{column}: ") for g in got), got


def test_a_changed_h4c_copy_is_caught():
    src = _sources()
    src["scripts/h4_collect.py"] = src["scripts/h4_collect.py"].replace("mats[k][si, ci] = v", "mats[k][si, ci] = px")
    assert any(g.startswith("H4-C copy: ") for g in defining_code_problems(src))


def test_the_eight_pairs_are_listed_with_their_reasons():
    listed = pl.load_pairs()
    for key, labels in Q188D_PAIRS.items():
        for label in labels:
            why = listed.get(key, {}).get(label)
            assert why is not None, (key, label)
            a, b = pl.pair_columns(label)
            assert a in why and b in why and "price" in why and "Q-188d" in why
            for c in (a, b):                               # the reason cites each column's defining code by file:line
                assert any(re.search(re.escape(f) + r":\d", why) for f, _ in DEFINING[c]), (label, c)


# ------------------------------------------------------------------------------------------ H4-C's declaration

def test_h4c_declares_its_writers_columns_with_the_units_classes():
    from extended import h4_collect as HC
    assert tuple(pl.H4C.kinds["w42"]) == tuple(HC.COLUMNS)
    assert pl.H4C.required["w42"] == tuple(HC.ID_COLUMNS)
    for c in HC.MEASURE_COLUMNS:
        assert pl.H4C_W42[c] == pl.H4B_UNITS[c], c
    assert {pl.H4C_W42[c] for c in HC.ID_COLUMNS} == {"text", "index"}
    assert pl.schema_for(W42) == (pl.H4C, "w42")
    for other in ("h4_w42_input.csv", "results/h4_w42_input_p1.csv", "results/h4_w42_input.tsv",
                  "results/x/h4_w42_input.csv", "results/h4_w42_inputs.csv"):
        assert pl.schema_for(other) is None, other
    assert not pl.H4C.name_ok and pl.H4C in pl.SCHEMAS and pl.H4B in pl.SCHEMAS


def _w42_table(n: int = N, **override) -> tuple[list[str], list[list[object]]]:
    """An H4-C-shaped table: every declared column, numbers 0 unless set; the three real findings' form (the cash spent
    over a count, a count of sessions, a count -- 100 x cash / count in the band), the identity kept."""
    i = np.arange(n)
    cols: dict[str, list[object]] = {c: [0.0] * n for c in pl.H4C_W42}
    cols["baseline"] = ["naive_coin"] * n
    cols["start"] = ["2020-01-03"] * n
    cols["seed"] = list(i)
    b = 1 + i % 3
    for c in ("accounts_max", "orders_max", "first_pass_days"):
        cols[c] = list(b.astype(float))
    cols["cash_to_first_pass"] = list(98.0 * b)
    cols["peak_oop_12_months"] = list(98.0 * b + 0.013)
    for c, v in override.items():
        cols[c] = list(v)
    header = list(cols)
    return header, [[cols[c][r] for c in header] for r in range(n)]


def _cell(v: object) -> str:
    return repr(float(v)) if isinstance(v, (float, np.floating)) else str(v)


def _lines(header, rows) -> list[str]:
    return [",".join(header) + "\n"] + [",".join(_cell(v) for v in r) + "\n" for r in rows]


def _scan(file, header, rows, **kw):
    found, classed, notes = pl.scan_lines_classed(file, _lines(header, rows), **kw)
    done = {id(f) for f, _ in classed}
    return found, classed, notes, [f for f in found if id(f) not in done]


def _levels(n: int, base: float = 14000.0) -> np.ndarray:
    return base + 0.25 * ((np.arange(n) * 7919) % 20000)


def test_h4cs_three_pairs_are_found_and_classed():
    found, classed, notes, refused = _scan(W42, *_w42_table())
    assert {f.column for f in found if f.rule == "pair"} == set(Q188D_PAIRS[("H4-C", "w42")])
    assert refused == [] and notes == []
    assert all("H4-C w42 schema" in why for _, why in classed)


def test_without_the_list_h4cs_pairs_are_refused():
    found, classed, notes, refused = _scan(W42, *_w42_table(), pairs={})
    assert {f.column for f in refused} == set(Q188D_PAIRS[("H4-C", "w42")]) and not classed
    assert any("not on the reviewed pair list" in n for n in notes)


def test_a_level_hidden_under_a_listed_h4c_pair_breaks_the_identity():
    """A level L carried as 100 x cash_to_first_pass / accounts_max = L (the cash above its 252-close peak) breaks
    `cash_to_first_pass <= peak_oop_12_months`: every pair over the cash is refused."""
    b = 1 + np.arange(N) % 3
    found, classed, notes, refused = _scan(W42, *_w42_table(cash_to_first_pass=_levels(N) * b / 100.0))
    assert ("pair", "100*cash_to_first_pass/accounts_max") in {(f.rule, f.column) for f in refused}
    assert any("column cash_to_first_pass is in a writer's identity the sample breaks" in n for n in notes)


def test_the_residual_a_level_in_the_cash_and_its_bound_together_passes():
    """Disclosed, as for H4-B's units (`tests/test_price_level_schema.py`): a level carried in the cash spent and in its
    bound together keeps the identity under a listed pair and passes. A stronger guard changes this test."""
    b = 1 + np.arange(N) % 3
    lv = _levels(N) * b / 100.0
    found, classed, notes, refused = _scan(W42, *_w42_table(cash_to_first_pass=lv, peak_oop_12_months=lv))
    assert ("pair", "100*cash_to_first_pass/accounts_max") in {(f.rule, f.column) for f, _ in classed}


@pytest.mark.parametrize("change", ["undeclared", "missing", "repeated"])
def test_a_changed_h4c_header_classes_nothing(change):
    header, rows = _w42_table()
    if change == "undeclared":
        header, rows = header + ["entry_level"], [r + [0] for r in rows]
    elif change == "missing":
        j = header.index("seed")
        header, rows = header[:j] + header[j + 1:], [r[:j] + r[j + 1:] for r in rows]
    else:
        header, rows = header + ["orders_max"], [r + [r[header.index("orders_max")]] for r in rows]
    found, classed, notes, refused = _scan(W42, header, rows)
    assert not classed and any("H4-C w42 schema is not applied" in n for n in notes)
    assert {"100*cash_to_first_pass/accounts_max"} <= {f.column for f in refused}


def test_a_listed_h4c_pair_still_needs_its_classes():
    """accounts_max holding a fraction fails its count class: the pair over it is refused."""
    header, rows = _w42_table(accounts_max=[1.5] + [1.0 + k % 3 for k in range(1, N)])
    found, classed, notes, refused = _scan(W42, header, rows)
    assert any("column accounts_max fails its declared class count" in n for n in notes)
    assert "100*cash_to_first_pass/accounts_max" not in {f.column for f, _ in classed}


@pytest.mark.parametrize("cols,ok", [
    ({"c": ["1", "2", ""], "b": ["1", "3", "5"]}, True),
    ({"c": ["1", "2"], "b": ["1", ""]}, True),                 # the bound blank (a shorter window): not judged
    ({"c": ["", "2"], "b": ["", "3"]}, True),
    ({"c": ["1", "4"], "b": ["1", "3"]}, False),
    ({"c": ["3.0000001"], "b": ["3"]}, False),
])
def test_the_both_at_most_check(cols, ok):
    assert pl.identity_holds(pl.Identity("both_at_most", ("c", "b")), cols) is ok
    assert "both are numbers" in pl.Identity("both_at_most", ("c", "b")).says()


def test_the_h4c_identity_is_the_writers_arithmetic():
    """`spent_to_event(rel, ., 126)` is at most `peak_oop(rel, 252)` on a deterministic path at every event close, and
    the writer computes the tied columns that way (`extended/h4_audit.py`)."""
    from extended import journey_measures as JM
    k = np.arange(1, 300)
    rel = np.concatenate([[0.0], -np.cumsum(0.5 + (k * 37) % 11) + 3.0 * (k % 23)])
    peak = JM.peak_oop(rel, 252)
    for ev in [1, 5, 60, 126, 127, 200, 400, float("nan")]:
        assert JM.spent_to_event(rel, ev, 126)[0] <= peak + 1e-12
    src = (ROOT / _AUDIT).read_text(encoding="utf-8")
    for needle in ("spent_pass, pass_cens = JM.spent_to_event(rel, fp_val, W_win)",
                   "spent_pay, pay_cens = JM.spent_to_event(rel, fy_val, W_win)",
                   "peak252 = JM.peak_oop(rel, year_win)", '"peak_oop_12_months": float(peak252),'):
        assert needle in src, needle
    assert {i.columns for i in pl.H4C.identities["w42"]} == {("cash_to_first_pass", "peak_oop_12_months"),
                                                            ("spent_before_first_payout", "peak_oop_12_months")}


# ------------------------------------------------------------------------------------------ H4-B's five pairs

def _units_table(n: int = N) -> tuple[list[str], list[list[object]]]:
    """An H4-B units table: every declared column, numbers 0 unless set; the five real findings' form."""
    i = np.arange(n)
    cols: dict[str, list[object]] = {c: [0.0] * n for c in pl.H4B_UNITS}
    for c, k in pl.H4B_UNITS.items():
        if k == "text":
            cols[c] = ["x"] * n
    cols["start"] = ["2020-01-03"] * n
    s = 1 + i % 4
    cols["start_idx"] = list(s)
    cols["move_trades"] = list(96 * s)
    e = 1 + i % 3
    for c in ("evaluations_before_first_pass", "evaluations_before_first_pass_252"):
        cols[c] = list(e.astype(float))
    for c in ("first_payout_size", "first_payout_size_252"):
        cols[c] = list(150.0 * e)
    header = list(cols)
    return header, [[cols[c][r] for c in header] for r in range(n)]


def test_h4bs_five_pairs_are_classed_and_refused_without_the_list():
    want = set(Q188D_PAIRS[("H4-B", "units")])
    found, classed, notes, refused = _scan(UNITS, *_units_table())
    assert want <= {f.column for f, _ in classed}
    assert not want & {f.column for f in refused}
    found, classed, notes, refused = _scan(UNITS, *_units_table(), pairs={})
    assert want <= {f.column for f in refused}


# ------------------------------------------------------------------------------------ the hook, on a staged file

def test_a_staged_h4c_file_passes_the_index_scan_with_an_empty_allow_list(tmp_path):
    env = {k: v for k, v in os.environ.items() if k not in ("GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE", "GIT_PREFIX")}
    r = tmp_path / "repo"
    (r / "tests").mkdir(parents=True)
    (r / "results").mkdir()
    assert subprocess.run(["git", "init", "-q"], cwd=r, env=env, timeout=60).returncode == 0
    (r / pl.ALLOWLIST_REL).write_text("file,rule,column,reason\n", encoding="utf-8")
    (r / pl.PAIRS_REL).write_bytes((ROOT / pl.PAIRS_REL).read_bytes())
    (r / W42).write_text("".join(_lines(*_w42_table())), encoding="utf-8")
    assert subprocess.run(["git", "add", "-A"], cwd=r, env=env, timeout=60).returncode == 0
    rep = pl.check_tree(r, source="index")
    assert rep.refused == [] and rep.stale == [] and rep.notes == []
    assert {f.column for f, _ in rep.classed} == set(Q188D_PAIRS[("H4-C", "w42")])
