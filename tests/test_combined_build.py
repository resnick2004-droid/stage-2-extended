"""Q-297b (E-413): the combined survey's pre-pin build, items 2 to 19 of the draft's head
(`prereg/DRAFT_F-XX_combined_survey.md`), on synthetic bars only -- never the bar store.

In this process (the route world of `tests/survey_route_world.py`, as `tests/test_one_band.py` reads it):
* **item 9**, one stop band for every cell: a route under the band rule `one` reads `lever_space.one_band()` at every
  S3 level (the control: each design's own band moves with S3), its design id carries the rule and its point id does
  not, the reading's gate band is the table's own under the rule and a table built at the design's band is refused
  against it; the causal threshold is the one band's floor; an unknown rule is refused; and no risk bound (no combined
  module calls `make_space`'s `stops` or `resolution_range.risk_bounded`, a planted call found);
* **item 5**, the space's levels against the draft's section 3 rows, read from the text; a planted level found.

In a child (`tests/combined_child.py`, the vendored tree on its path): items 2 (`screen`), 3 (`s4`), 4 (`ids`, `beside`), 5
(`space`), 10 (`block`), 17 (`probe`) and 19 (`lanes`, `broadcast`).
"""
from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
for p in (str(ROOT), str(ROOT / "tests")):
    if p not in sys.path:
        sys.path.insert(0, p)

from extended import combined_space as CSP  # noqa: E402
from extended import lever_space as LS  # noqa: E402
from extended import survey_route as SR  # noqa: E402
from extended import triggers as T  # noqa: E402

import survey_route_world as RW  # noqa: E402

CHILD = ROOT / "tests" / "combined_child.py"
DRAFT = ROOT / "prereg" / "DRAFT_F-XX_combined_survey.md"
#: the funded opening's dollars (S4's rule; `combined_child s4` holds them to the registered table)
S4_OPEN = 2000.0


def _child(arg: str) -> dict:
    r = subprocess.run([sys.executable, str(CHILD), arg], cwd=ROOT, capture_output=True, text=True, timeout=1500)
    out = json.loads(r.stdout.strip().splitlines()[-1])
    assert (r.returncode == 0) == bool(out["ok"]), r.stderr[-1500:]
    return out


# ------------------------------------------------------------------------------------------------ item 9


def _design(sp, s3: float):
    d = RW.base_point(sp)
    d.update({"S3": s3, "S4": S4_OPEN})
    d = RW.with_slot(sp, d, "london.0", T1="p14", T4=5, T5="market", first=0, last=300, S1=0.45, S2=2.0)
    d = RW.with_slot(sp, d, "ny_pm.0", T1="p14", T4=2, T5="market", first=0, last=120, S1=0.05, S2=2.0)
    for name in sp.names():
        d.setdefault(name, None)
    return d


@pytest.fixture(scope="module")
def world():
    b = RW.bars()
    hist = T.History.from_bars(b)
    cal = RW.fake_sources(b)
    sp = RW.space()
    kw = dict(side_rules=RW.SIDE_RULES, source_params={"rl3": RW.RL3_PARAMS})
    with RW.s1_loaded():
        rts = {s3: {rule: SR.route(sp, _design(sp, s3), band=rule, **kw) for rule in (None, SR.DESIGN_BAND,
                                                                                         SR.ONE_BAND)}
               for s3 in CSP.S3_LEVELS}
    return {"hist": hist, "cal": cal, "sp": sp, "rts": rts, "kw": kw}


def test_one_band_for_every_cell_and_the_control_moves(world):
    one = LS.one_band()
    caps = LS.stop_caps()
    own = set()
    for s3, rts in world["rts"].items():
        lim = SR.limits(rts[SR.ONE_BAND])
        assert (lim["band_lo_ticks"], lim["band_hi_ticks"]) == (one["lo_ticks"], one["hi_ticks"]), s3
        assert lim["band_source"] == one["source"] and rts[SR.ONE_BAND].one_band
        assert (lim["lo_ticks"], lim["hi_ticks"]) == (max(caps["floor_ticks"], one["lo_ticks"]),
                                                      min(caps["cap_ticks"], one["hi_ticks"]))
        d = LS.design_band(s3, S4_OPEN)
        got = SR.limits(rts[None])
        assert (got["band_lo_ticks"], got["band_hi_ticks"]) == (d["lo_ticks"], d["hi_ticks"])
        own.add((d["lo_ticks"], d["hi_ticks"]))
    assert len(own) > 1, "the control: each design's own band moves with S3, so the one band is a real change"


def test_the_band_rule_is_in_the_design_id_and_master_is_unchanged(world):
    for rts in world["rts"].values():
        m, d, o = rts[None], rts[SR.DESIGN_BAND], rts[SR.ONE_BAND]
        assert (m.design_id, m.point_id) == (d.design_id, d.point_id) and m == d and not m.one_band
        assert o.design_id != m.design_id and o.point_id == m.point_id
        assert o.provenance["route.band"] == SR.ONE_BAND_TEXT and "route.band" not in m.provenance
    with RW.s1_loaded(), pytest.raises(SR.RouteRefused, match="band rule"):
        SR.route(world["sp"], _design(world["sp"], 1000.0), band="wide", **world["kw"])


def test_the_reading_gates_on_the_one_band_and_refuses_a_design_band_table(world):
    from extended import survey_reading as RD
    from extended import survey_runner as RN

    rts = world["rts"][2000.0]
    o, m = rts[SR.ONE_BAND], rts[None]
    bkw = RW.build_kw(world["hist"], world["cal"])
    t_one, t_own = SR.build(o, world["hist"], **bkw), SR.build(m, world["hist"], **bkw)
    one = LS.one_band()
    assert RD.table_band(t_one, o) == (float(one["lo_ticks"]), float(one["hi_ticks"]))
    assert tuple(t_own.band) != tuple(t_one.band), "the planted table's band must differ for the check to bite"
    with pytest.raises(RD.ReadingRefused, match="stop band"):
        RD.table_band(t_own, o)
    with pytest.raises(RD.ReadingRefused, match="stop band"):
        RD.table_band(t_one, m)
    got = RN.causal_min_rpc(o, 0.5)
    assert float(got) == SR.limits(o)["lo_ticks"] * 0.5 and RN.is_declared_threshold(got)


def test_the_one_band_runs_from_the_cost_floor_and_h4s_band_is_unchanged():
    """Q-299 fix round 1 (Q-298's checkpoint review): the one band is the Combine row from its cost floor to its wide
    edge, read from the file; H4's gate band (`stop_band`, the baselines') is the row's narrow edge as before; nothing
    of the baselines, the pre-gate or the B-I identities reads the one band."""
    rows = LS.stop_band_rows()["rows"]["combine"]
    one, h4 = LS.one_band(), LS.stop_band()
    assert (one["lo_ticks"], one["hi_ticks"]) == (rows["cost_drag_floor_ticks"], rows["wide_ticks"])
    assert (h4["lo_ticks"], h4["hi_ticks"]) == (rows["narrow_ticks"], rows["wide_ticks"])
    assert one["lo_ticks"] < h4["lo_ticks"] and one["source"] == h4["source"] and one["sha256"] == h4["sha256"]
    for rel in ("extended/combined_baselines.py", "extended/combined_pregate.py", "scripts/combined_pregate.py",
                "identity/combined_baseline_runner_identity.py"):
        text = (ROOT / rel).read_text(encoding="utf-8")
        assert "one_band" not in text and "ONE_BAND" not in text, rel
    flat = " ".join((ROOT / "prereg" / "DRAFT_F-XX_combined_survey.md").read_text(encoding="utf-8").split())
    assert "the Combine row **from its cost floor** (`cost_drag_floor_ticks`, read from the file) **to its wide " \
           "edge**, `lever_space.one_band()`" in flat
    assert "**The baselines keep their own registered bands** (H4's gate band)" in flat
    assert "the Combine row from its cost floor to its wide edge (Q-298's checkpoint review" in flat
    assert "the Combine row's band at Stage 2's risk, `lever_space.stop_band()` -- H4's gate band" not in flat


def test_a_stop_between_the_cost_floor_and_the_old_edge_now_trades(world):
    o = world["rts"][1000.0][SR.ONE_BAND]
    caps = SR.limits(o)
    h4 = LS.stop_band()
    assert caps["band_lo_ticks"] == LS.one_band()["lo_ticks"]
    s = (max(caps["lo_ticks"], caps["band_lo_ticks"]) + h4["lo_ticks"]) // 2
    assert caps["lo_ticks"] <= s < h4["lo_ticks"], (caps, s)
    assert SR.stop_on(1.0, s * 0.25, caps) == (s, "")
    assert SR.stop_on(1.0, s * 0.25, {**caps, "band_lo_ticks": h4["lo_ticks"]}) == (None, "below_band")   # the old
    below = caps["lo_ticks"] - 1                                    # under the cost floor (or the stand-aside floor)
    assert SR.stop_on(1.0, below * 0.25, caps)[0] is None
    if below >= caps["floor_ticks"]:
        assert SR.stop_on(1.0, below * 0.25, caps) == (None, "below_band")


def test_a_stop_under_the_old_edge_is_sized_by_the_registered_sizing_and_classed():
    out = _child("bandsize")
    assert out["ok"], out


#: the risk bound's entry points (F-13 round 4): `survey_parts.make_space`'s `stops` and `resolution_range`'s bound
RISK_BOUND = re.compile(r"\bstops\s*=|risk_bounded|make_space\s*\(|load_stops\s*\(")


def risk_bound_hits(source: str) -> list[str]:
    return RISK_BOUND.findall(source)


def test_no_combined_module_draws_a_risk_bound():
    mods = sorted((ROOT / "extended").glob("combined_*.py"))
    assert mods, "no combined module"
    hits = {m.name: risk_bound_hits(m.read_text(encoding="utf-8")) for m in mods}
    assert not any(hits.values()), hits
    assert risk_bound_hits("sp = SP.make_space(slots=s, stops=ref)"), "the scan finds a planted risk bound"


# ------------------------------------------------------------------------------------------------ item 5


def _row(text: str, lever: str) -> str:
    sec = text[text.index("## 3. The lever space"):text.index("## 4. ")]
    return " ".join(next(r.strip() for r in sec.splitlines() if r.strip().startswith(f"| {lever} |")).split())


def space_text_problems(text: str) -> list[str]:
    bad = []
    s3 = _row(text, "S3")
    want = ", ".join(f"${x:,.0f}" for x in CSP.S3_LEVELS)
    if f"| **searched, {len(CSP.S3_LEVELS)} levels** | {want}, an asked risk" not in s3:
        bad.append(f"S3: {want}")
    s2 = _row(text, "S2")
    for name, (e, o, a) in CSP.DECLARED_ARCHETYPES.items():
        if f"`{name}` {e:g} / {o:g} / {a:g}" not in s2:
            bad.append(f"S2 {name}")
    if f"**searched, {len(CSP.ARCHETYPE_ORDER)} archetypes**" not in s2 or "`table` 1.5 / 3 / 1 (" not in s2:
        bad.append("S2's count or table")
    order = [m.group(1) for m in re.finditer(r"`(\w+)` [\d.]+ / [\d.]+ / [\d.]+", s2)]
    if tuple(order) != CSP.ARCHETYPE_ORDER:
        bad.append(f"S2's order {order}")
    a14 = _row(text, "A14")
    if f"**searched, {len(CSP.A14_LEVELS)} levels** | " + "; ".join(f"`{x}`" for x in CSP.A14_LEVELS) not in a14:
        bad.append("A14")
    a1517 = _row(text, "A15, A17")
    for n, (a15, a17) in CSP.SETTINGS.items():
        if f"**setting {n}**" not in a1517 or not re.search(rf"\*\*setting {n}\*\*[^;]*A15 `{a15}`, A17 `{a17}`",
                                                              a1517):
            bad.append(f"setting {n}")
    if f"**searched jointly, {len(CSP.SETTINGS)} settings**" not in a1517:
        bad.append("the settings' count")
    if "| `cap` -- one trade an account a session (required by the per-phase w" not in _row(text, "A3") \
            or CSP.A3_FIXED != "cap" or CSP.A3_CAP_ONE is not True:      # Q-304 #7
        bad.append("A3")
    if f"the {CSP.N_CELLS} cells of section 6's grid" not in " ".join(text.split()):
        bad.append(f"the {CSP.N_CELLS} cells")
    return bad


def test_the_spaces_levels_are_the_drafts():
    assert space_text_problems(DRAFT.read_text(encoding="utf-8")) == []
    assert CSP.N_CELLS == 48 and len(CSP.cells()) == 48 and len(set(CSP.cells())) == 48


@pytest.mark.parametrize("old, new", [
    ("$1,000, $1,500, $2,000, an asked risk", "$1,000, $1,250, $2,000, an asked risk"),
    ("`wide_eval` 2 / 3 / 1", "`wide_eval` 2.5 / 3 / 1"),
    ("A15 `longest_waiting`, A17 `floor_target`", "A15 `most_room`, A17 `floor_target`"),
    ("`off`; `elected` (`dll_election.LEVELS`)", "`none`; `elected` (`dll_election.LEVELS`)"),
])
def test_the_space_check_finds_a_planted_level(old, new):
    text = DRAFT.read_text(encoding="utf-8")
    assert old in text
    assert space_text_problems(text.replace(old, new, 1)) != []


# ------------------------------------------------------------------------------------------------ the child


def test_item_3_s4_by_phase_against_the_vendored_policy():
    out = _child("s4")
    assert out["ok"] and all(out["planted"].values()), out
    assert out["e2e"]["opening"] and out["e2e"]["after"] and out["e2e"]["paid"]


def test_item_4_a14_in_both_ids():
    assert _child("ids")["ok"]


def test_item_4_the_elections_beside_readings():
    assert _child("beside")["ok"]


def test_item_5_every_cell_reaches_its_job():
    out = _child("space")
    assert out["ok"] and out["cells"] == 48 and out["ids"] == 48 and all(out["refused"].values()), out


def test_item_10_the_real_path_block():
    out = _child("block")
    assert out["ok"] and out["first"] == "2020-01-02" and out["last"] <= "2023-12-29", out


def test_item_19_as_traded_is_bit_identical_across_lanes():
    out = _child("lanes")
    assert out["ok"], out


def test_item_19_the_one_lane_real_path_equals_every_lane():
    out = _child("broadcast")
    assert out["ok"] and out["starts"] > 0, out


def test_item_17_the_rl3_probe_moves_ny_am_alone():
    out = _child("probe")
    assert out["ok"] and all(out["planted"].values()) and all(out["refused"].values()), out


def test_item_2_the_per_phase_screen_on_the_toys_table():
    out = _child("screen")
    assert out["ok"] and out["rows"] > 0, out
