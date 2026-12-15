"""Q-214: the Topstep survey's declaration draft (`prereg/DRAFT_F-13_topstep_survey.md`), its form checks -- on its own
text, on the reader's and the survey runner's own rules, and on the repository's files (no engine run, no bar, no
result file; fast). Modelled on `tests/test_h4_draft.py`'s form checks.

- **the template's fields** -- every numbered heading of `prereg/TEMPLATE_design_search.md` (text v3, E-284), word for
  word and in order; the design-search marker; the market, firm and deciding-files lines read exactly as the reader
  reads them (`reader.design_search_problems`, with planted controls); every rule key the levers lean on listed with
  its status in the record; every lever of `lever_space.LEVERS` classed once, as the loader classes it;
- **the survey-spec block** -- JSON with `survey.SPEC_KEYS`, the screen and text 3's keys (`grid`, `probes`,
  `latency` until the screen-only scope moved the last two to the full-scope family; Q-279, the head's item 14), its
  seeds section 12's by role, its selection and
  re-read seed indices disjoint, its blocks inside the search years; once its placeholders are filled with fixture
  values it loads through `survey.load_spec`, and unfilled it is refused (`SpecRefused`);
- **the count** -- written as a product and a number, equal to the spec's sizes;
- **seeds by role** -- section 12's ten consecutive seeds once each, every other seed named by role only, the block's
  literal in no other tracked or committable file, and built by arithmetic in no other tracked `.py` (the three-way
  design test's folder and H4's widened evaluator, loaded from those files, never copied), with planted controls;
- **no held-out read** -- no `Judged-block reads:` purpose; a held-out date only in a never-read or refusal sentence;
  the confirmation window only as declared; the protocol's outcomes read through 2023-12-29 at the latest;
- **the placeholders until W42-R1 is applied (Q-189)** -- section 7's eight inputs from W42-R1's output, the spec's
  values and margin rows, and H3-D's inputs, each still `<...>`, and the lint's pin-mode errors exactly those (and the
  gatekeeper's `F-XX`), its plain mode clean.

At the pin the file is renamed (`F-XX` replaced) and this test's `DRAFT`, `DECLARED_USES` and the placeholder checks
move with it (as `tests/test_h4_draft.py`'s did).
"""
from __future__ import annotations

import ast
import hashlib
import copy
import importlib.util
import inspect
import json
import re
import subprocess
import sys
import warnings
from pathlib import Path

import pytest

pytestmark = pytest.mark.records  # Q-240: reads a records file (scripts/records_scan.py)

ROOT = Path(__file__).resolve().parent.parent
DRAFT = ROOT / "prereg" / "DRAFT_F-13_topstep_survey.md"
TEMPLATE = ROOT / "prereg" / "TEMPLATE_design_search.md"
THREE_WAY_TEST = ROOT / "tests" / "test_three_way_design.py"
H4_TEST = ROOT / "tests" / "test_h4_draft.py"
LINT = ROOT / "scripts" / "decl_lint.py"
VENDOR_DATA = ROOT / "vendor" / "stage2" / "data"
THIS = Path(__file__).resolve().relative_to(ROOT).as_posix()

#: section 12's block, built by arithmetic so that this file holds no literal of it
_PREFIX = 2026 * 1000 + 451
F13_BLOCK = tuple(_PREFIX * 10 + i for i in range(10))
#: exported under `SEED_BLOCK` so `scripts/decl_lint.py` recognises this draft's seed guard
SEED_BLOCK = F13_BLOCK
#: the files allowed to hold a literal of the block: the declaration, and the seed module the build added (E-313 (1))
DECLARED_USES = ("prereg/DRAFT_F-13_topstep_survey.md", "extended/survey_seeds.py")
#: the files the fold finds it in: this test (by arithmetic) and the seed module (its literal table, E-313 (1))
DERIVED_USES = (THIS, "extended/survey_seeds.py")
#: the roles, in section 12's order (S5 is H3's deciding roles, cited by role, between S4 and S6)
ROLES = ("tests", "SEED-0", "SEED-1", "SEED-2", "SEED-3", "SEED-4", "SEED-6", "identity", "pilot", "spare")
SKIP_DIRS = {".git", "data", "__pycache__", ".pytest_cache", "node_modules"}
MARK = "**Declaration kind: design search.**"
AWAIT = "awaiting W42-R2's application, Q-189"
#: decision rows the draft cites that the lead's records commit adds to master (E-296, E-297): the plain lint may
#: report them missing only while master lacks them -- the allowance expires by itself once the rows land
PENDING_ROWS = ("E-296", "E-297", "E-308", "E-325", "E-329", "E-340")
#: section 7's inputs that come from W42-R1's applied output, each with the output key the head list names
W42_ROWS = {
    "**the limits**": "`limits`",
    "**the bankroll budgets**": "`budgets`",
    "the **dimension** definitions": "`dimensions`",
    "**the weights**": "`weights`",
    "**the composite** or **the fallback**": "`form`",
    "**the size that matters**": "`delta_star`",
    "the **no-harm margin**": "`delta_star`",
    "**the do-nothing floor**": "`null_journeys`",
}
TO_BUILD = ("extended/survey_parts.py",)
#: Q-279 (text 3): the block's key the head's item 14 adds to `survey.SPEC_KEYS` (today's `load_spec` refuses it);
#: the probes' and the latency probes' keys are the full-scope family's since the screen-only scope (2026-12-07)
TEXT3_KEYS = {"grid"}
#: Q-279: the protocol's keys the head's item 14 adds (the deciding size's start stride and offset)
PROTOCOL_STRIDE_KEYS = {"start_stride", "start_offset"}
#: Q-279: the cost line, E-326's 48 hours less a fifth, at two workers
COST_LINE_H, COST_WORKERS = 40.0, 2
COST_FILE = ROOT / "results" / "f13_pilot_cost_r10.csv"
HELD_FIRST, HELD_LAST, CONFIRM, SEARCH_LAST = "2024-01-02", "2026-07-16", "2026-07-17", "2023-12-29"
RECORD_DATES_FROM = "2026-11-01"
UNREAD = re.compile(r"never read|refus|unread|held-out years|confirmation window|read ledger|written after")


def _lf(p: Path) -> str:
    return p.read_bytes().decode("utf-8").replace("\r\n", "\n")


def _flat(s: str) -> str:
    return " ".join(s.split())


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
    return _lf(DRAFT)


def _section(t: str, n: int) -> str:
    i = t.index(f"\n## {n}. ")
    j = t.find(f"\n## {n + 1}. ", i + 1)
    return t[i:j if j >= 0 else len(t)]


def _unfenced(t: str) -> str:
    return re.sub(r"^```.*?^```[ \t]*$", " ", t, flags=re.M | re.S)


def _spec(t: str) -> dict:
    m = re.findall(r"^```survey-spec[ \t]*\n(.*?)^```[ \t]*$", t, flags=re.M | re.S)
    assert len(m) == 1, "exactly one survey-spec block"
    return json.loads(m[0])


def _rows(sec: str) -> list[list[str]]:
    return [[c.strip() for c in ln.strip().strip("|").split("|")] for ln in sec.splitlines()
            if ln.lstrip().startswith("|") and not re.match(r"^\s*\|[-| ]+\|\s*$", ln)]


# ------------------------------------------------------------------------------------------ the template's fields


def test_the_templates_sections_word_for_word_and_in_order(text: str) -> None:
    heads = re.findall(r"^## \d+\. .*$", _lf(TEMPLATE), flags=re.M)
    assert len(heads) == 17, heads                                       # sections 0 to 16
    mine = re.findall(r"^## \d+\. .*$", text, flags=re.M)
    assert mine == heads, [h for h in heads if h not in mine] or mine
    assert text.startswith("# F-XX: "), "the id is the gatekeeper's"
    assert MARK in text and "**Declaration kind: held-out test.**" not in text
    assert "`876be096402fc7d024037a9a81a2bef1fd2852f7ba1714c3389c23007b4ddc09`" in text     # E-284's template pin
    assert "*To use it:*" not in text and "**To use it:**" not in text, "the template's instructions are deleted"


def test_the_scope_fields_read_as_the_reader_reads_them(text: str) -> None:
    from extended import reader as R

    assert R.design_search_problems(text) == []
    plans = R.firm_plans()
    assert "combine50k" in plans["Topstep"]
    files = R._deciding_files(text)
    assert files and files[0] == "extended/reader.py" and "extended/survey.py" in files
    for f in files:
        assert (ROOT / f).is_file() or f in TO_BUILD, f"a deciding file that is neither here nor declared to build: {f}"
    for f in TO_BUILD:
        assert f in files, f
    assert ("`extended/survey_parts.py` is written by the build before the pin (the head's list, item 2); "
            "`extended/survey_route.py` (Q-215, `6289f87`), `extended/wave42_r2.py` and `scripts/wave42_r2_apply.py` "
            "are merged") in _flat(text)
    # planted controls: each field in another form is a problem
    line = next(ln for ln in text.splitlines() if ln.startswith("- **The market:**"))
    assert R.design_search_problems(text.replace(line, line.replace("NQ --", "ES --", 1)))
    firm = next(ln for ln in text.splitlines() if ln.startswith("- **The firm and account:**"))
    assert R.design_search_problems(text.replace(firm, firm.replace("Topstep,", "MFFU,", 1)))
    assert R.design_search_problems(text.replace(firm, firm + " and Lucid"))
    dec = next(ln for ln in text.splitlines() if ln.startswith("- **The deciding files:**"))
    assert R.design_search_problems(text.replace(dec, dec.replace("`extended/reader.py`, ", "", 1)))
    assert R.design_search_problems(text.replace(dec, dec + " (and the rest)"))


def test_every_rule_key_is_listed_with_its_status(text: str) -> None:
    from extended import lever_space as LS

    sec = _section(text, 1)
    rows = _rows(sec)
    keys = sorted({k for lv in LS.LEVERS.values() for k in lv.keys})
    keys += ["back2funded_fee_by_pricing_path", "tier1_news_events_restriction", "economic_releases_list",
             "cross_account_opposite_positions", "cross_account_hedging",
             "prohibited_strategy_max_size_into_major_news"]
    for k in keys:
        hit = [r for r in rows if f"`{k}`" in r[0]]
        assert len(hit) == 1, f"{k}: listed {len(hit)} times in section 1's key table"
        status = LS.rule_status(k)[1]
        assert status in hit[0][2], f"{k}: the table says {hit[0][2]!r}, the record {status!r}"


def test_every_lever_is_classed_once_as_the_loader_classes_it(text: str) -> None:
    from extended import lever_space as LS

    rows = [r for r in _rows(_section(text, 3)) if re.fullmatch(r"[TSA]\d+b?", r[0])]
    ids = [r[0] for r in rows]
    assert sorted(ids) == sorted(LS.LEVERS), sorted(set(ids) ^ set(LS.LEVERS))
    assert len(ids) == len(set(ids)), "each lever once"
    word = {LS.SEARCHED: "searched", LS.FIXED: "fixed", LS.DROPPED: "dropped"}
    for r in rows:
        assert r[3].startswith(word[LS.LEVERS[r[0]].cls]), (r[0], r[3])
        assert r[1] == LS.LEVERS[r[0]].layer, (r[0], r[1])
    t1 = next(r for r in rows if r[0] == "T1")
    assert "**narrowed here**" in t1[4] and "`trigger_sides.NO_SIDE`" in t1[4]
    held = {r[0] for r in rows if "**held until wired**" in r[3]}
    assert held == set(LS.HELD_UNTIL_WIRED)


# ---------------------------------------------------------------------------------------------- the survey-spec


def test_the_spec_block_holds_the_runners_keys_and_section_12s_seeds(text: str) -> None:
    """Q-279 (text 3): the runner's keys, the declared screen and text 3's own keys (the head's item 14, owed); the
    rounds hold no proposer keys (no rounds), the protocol its stride; every seed section 12's, as before."""
    from extended import search_space as SS, survey as SV

    s = _spec(text)
    assert set(s) == set(SV.SPEC_KEYS) | {"screen"} | TEXT3_KEYS, "the runner's keys, the screen and text 3's keys"
    for k, want in SV.SPEC_KEYS.items():
        if want is None or k == "plateau":
            continue
        if k == "rounds":
            assert set(s[k]) == {"count", "seed"} and s[k]["count"] == 0, "text 3: no rounds, no proposer keys"
        elif k == "protocol":
            assert set(s[k]) == set(want) | PROTOCOL_STRIDE_KEYS, k
        else:
            assert set(s[k]) == set(want), k
    assert s["baselines"]["names"] == list(SV.BASELINES)
    seeds = dict(zip(ROLES, F13_BLOCK))
    assert s["survey"]["seed"] == seeds["SEED-0"] and s["survey"]["method"] == "grid"
    assert s["baselines"]["seed"] == seeds["SEED-1"]
    assert s["rounds"]["seed"] == seeds["SEED-2"]
    assert s["plateau"]["seed"] == seeds["SEED-3"] and s["plateau"]["box_seed"] is None
    used = {s["survey"]["seed"], s["baselines"]["seed"], s["rounds"]["seed"], s["plateau"]["seed"]}
    assert not used & {seeds["SEED-4"], seeds["SEED-6"], *F13_BLOCK[7:]}, \
        "SEED-4, the identities' role and the spares draw nothing in the survey"
    sel, rer = s["protocol"]["seeds"], s["finalists"]["reread_seeds"]
    assert sel == list(range(16)) and rer == list(range(16, 80))
    assert not set(sel) & set(rer) and len(rer) >= SS.MIN_REREAD_SEEDS
    assert s["plateau"]["rule"]["margin"] == SV.DELTA_STAR and s["plateau"]["rule"]["side"] == "worse"
    assert s["objective"]["rule_id"] == "W42-R2"                 # E-296: W42-R2, never W42-R1
    if SV.W42_RULE != "W42-R2":                                  # the head's build item 1 moves it
        assert "`survey.W42_RULE` and `load_objective` read W42-R2's rule id" in _flat(text)
    for b in s["protocol"]["blocks"]:
        assert "2020-01-02" <= b[0] <= b[1] <= SEARCH_LAST
    assert SS.reads_through(s["protocol"]["blocks"], s["protocol"]["horizon"]).isoformat() <= SEARCH_LAST
    assert all(p["id"].startswith("extended.") for p in s["parts"].values())
    # text 3's keys: the grid, the probes and the latency, each as sections 3 and 6 declare them
    g = s["grid"]
    assert len(g["schedules"]) == 3 and all("ny_am" in sch for sch in g["schedules"])
    assert [len(sch) for sch in g["schedules"]] == [1, 2, 5], "three nested schedules"
    assert all(set(a) < set(b) for a, b in zip(g["schedules"], g["schedules"][1:]))
    assert g["levels"] == [[1, 6], [3, 6], [5, 6]] and g["order"] == ["schedule", "S2", "S1", "S3"]
    assert g["tied"] == {"S4": "S3"}
    fx = g["fixed"]
    assert fx["A3"] == "one" and fx["joint_cap"] == 5 and fx["A7"] == 5 and fx["T4"] == 5 and fx["A8"] == "off"
    assert g["stop_after"] == "screen", "text 3 is the screen stage only (the lead's scope change of 2026-12-07)"
    assert "probes" not in s and "latency" not in s, "the probes and the latency probes are the full family's"


def _filled(s: dict) -> dict:
    """The spec with every placeholder replaced by a fixture value of its form (never a value of the search)."""
    f = copy.deepcopy(s)
    hexed = "0" * 64
    f["prereg_id"] = "F-99"
    f["protocol"]["sha256"] = hexed
    f["objective"].update(values_row="E-999", code_sha256=hexed)
    f["no_harm"] = {"margin": 0.01, "margin_row": "E-999"}
    f["plateau"]["rule"].update(steps={"A6": 1}, tolerance_se=2.5)
    for k, part in f["parts"].items():
        part["sha256"] = hexed
        if k != "engine":
            part["data"] = {}
        if k == "space":
            part["digest"] = hexed
    return f


def _legacy(filled: dict, rounds: int = 1) -> dict:
    """Q-279: text 3's filled block in the form today's `survey.load_spec` reads -- text 3's keys and the protocol's
    stride removed, the rounds given fixture proposer keys -- so the merged screen checks run on the draft's own
    screen; never a value of the search."""
    from extended import survey as SV

    leg = copy.deepcopy(filled)
    for k in TEXT3_KEYS:
        leg.pop(k)
    for k in PROTOCOL_STRIDE_KEYS:
        leg["protocol"].pop(k)
    leg["rounds"].update({k: 0 for k in SV.ROUND_KEYS}, count=rounds)
    return leg


def test_the_spec_loads_once_filled_and_is_refused_unfilled(text: str) -> None:
    from extended import survey as SV

    s = _spec(text)
    with pytest.raises(SV.SpecRefused):
        SV.load_spec(text)                                 # the placeholders refuse (the refusal intended)
    filled = _filled(s)
    # Q-279: text 3's keys are the head's item 14, owed: today's load_spec refuses the filled block on its keys
    with pytest.raises(SV.SpecRefused, match="survey-spec keys are exactly"):
        SV.load_spec(f"```survey-spec\n{json.dumps(filled)}\n```\n")
    items = _head_items(text)
    assert "**status: owed**" in items[14] and "today's `survey.load_spec` refuses the block on its `grid` key" in \
        _flat(items[14])
    # and with text 3's keys taken out, its zero rounds still refuse the screen's roles (the item's other half)
    with pytest.raises(SV.SpecRefused, match="fewer than every round"):
        SV.load_spec(f"```survey-spec\n{json.dumps(_legacy(filled, rounds=0))}\n```\n")
    # the screen key is read since Q-234's build (item 3, merged at E-324): the draft's screen loads at its values
    leg = _legacy(filled)
    with_screen = SV.load_spec(f"```survey-spec\n{json.dumps(leg)}\n```\n")
    assert dict(with_screen.screen) == {**leg["screen"], "seeds": tuple(leg["screen"]["seeds"]),
                                        "roles": tuple(leg["screen"]["roles"])}
    assert "the survey-spec block's `screen` key is read by `survey.load_spec`" in _flat(text)
    assert "is refused by today's `survey.load_spec`" not in _flat(text)
    bad = copy.deepcopy(leg)
    bad["screen"]["seeds"] = [0] + leg["screen"]["seeds"][1:]        # a screen index inside the deciding range
    with pytest.raises(SV.SpecRefused):
        SV.load_spec(f"```survey-spec\n{json.dumps(bad)}\n```\n")
    # the red team's m-2 (E-329 (5)): the run itself holds the declared screen to E-326 (3)'s band at load
    from extended import survey_seeds as SVS
    first = leg["screen"]["seeds"][0]
    for seeds, stride in (([first + i for i in range(4)], 4),                        # the old screen
                          (leg["screen"]["seeds"], SVS.SCREEN_STRIDE[0] - 1),         # a stride below the band
                          (leg["screen"]["seeds"], SVS.SCREEN_STRIDE[1] + 1),         # and above it
                          (leg["screen"]["seeds"][1:] + [first + 16], 8),             # indices not the next ones
                          (list(SVS.screen_range(SVS.SCREEN_SEED_COUNT[1])) + [first + 32], 8)):   # 33 indices
        off = copy.deepcopy(leg)
        off["screen"].update(seeds=seeds, start_stride=stride)
        with pytest.raises(SV.SpecRefused, match="E-326"):
            SV.load_spec(f"```survey-spec\n{json.dumps(off)}\n```\n")
    unscreened = copy.deepcopy(leg)
    unscreened.pop("screen")                               # m-2: F-13's runner reads a declared screen, or nothing
    with pytest.raises(SV.SpecRefused, match="declares its screen"):
        SV.load_spec(f"```survey-spec\n{json.dumps(unscreened)}\n```\n")
    assert SV.W42_RULE == "W42-R2", "Q-215's merge rebound the survey to W42-R2 (6289f87)"
    assert filled["objective"]["rule_id"] == SV.W42_RULE
    got = SV.load_spec(f"```survey-spec\n{json.dumps(leg, indent=2)}\n```\n")
    assert got.survey_n == 81 and got.method == "grid" and got.candidates == 2 and got.z == 2.0
    placeholders = [m for m in re.findall(r'"<\.\.\.>[^"]*"', text)]
    assert len(placeholders) >= 12, "the build's and W42-R1's values are left visibly blank"


def test_the_count_is_a_product_and_a_number_equal_to_the_spec(text: str) -> None:
    """Q-279 (text 3, the screen stage only): the grid's product, every later stage at zero cells, the bound the grid's
    81, each written as a product and a number equal to the block's sizes."""
    s = _spec(text)
    g, n = s["grid"], s["survey"]["n"]
    cells = len(g["schedules"]) * len(g["levels"]) ** 3
    assert n == cells == 81 and s["survey"]["max_proposals"] == n and s["rounds"]["count"] == 0
    assert g["stop_after"] == "screen"
    sec = _flat(_section(text, 13))
    assert "`k_cells` = 3 x 3 x 3 x 3 = 81 designs read" in sec and "the grid's proposals: exactly its 81 cells" in sec
    assert "**the screen stage only**" in sec and "so each adds 0 cells" in sec
    assert f"**the bound on every design cell of this search:** {n} x 1 = {n}, each cell read once" in sec
    assert "81 + 18 + 4 + 16 = 119" not in sec
    assert f"**{n} designs**" in _flat(_section(text, 6))


# ------------------------------------------------------------------------------------------------------- seeds


def test_the_seed_table_by_role(text: str) -> None:
    sec = _section(text, 12)
    rows = re.findall(r"^\| (\d{8}) \| ([^|]+) \|$", sec, re.MULTILINE)
    assert [int(r[0]) for r in rows] == list(F13_BLOCK), "ten consecutive seeds, once each, in order"
    roles = [r[1].strip() for r in rows]
    for lab, role in zip(ROLES, roles):
        if lab.startswith("SEED-"):
            assert role.startswith(f"`{lab}`: "), (lab, role)
    assert roles[0].startswith("the unit tests") and roles[9:] == ["spare, drawn by nothing"]
    from extended import survey_seeds as SVS
    assert roles[7].startswith("the real-bar identities' role (`survey_topstep_identity`)")
    assert F13_BLOCK[7] == SVS.ROLES[SVS.IDENTITY_ROLE] and not SVS.STATUS[SVS.IDENTITY_ROLE].startswith("spare")
    for name in ("identity/screen_identity.py", "identity/stop_column_check.py"):
        assert f"`{name}`" in roles[7], name
    # Q-247: the runtime pilot's own role, its part SV-P, never a spare and never a survey reading
    assert roles[8].startswith("the runtime pilot's role (`survey_topstep_pilot`)") and "`scripts/f13_pilot.py`" in roles[8]
    assert F13_BLOCK[8] == SVS.ROLES[SVS.PILOT_ROLE] and SVS.STATUS[SVS.PILOT_ROLE].startswith("pilot")
    assert SVS.pilot_coin()[1] == SVS.PARTS["SV-P"] and "reports no measure" in roles[8]
    # the module's statuses agree with the table, seed by seed: a spare there is a spare here and nothing else
    for role, seed in SVS.ROLES.items():
        i = F13_BLOCK.index(seed)
        assert ("spare, drawn by nothing" in roles[i]) == (SVS.STATUS[role] == "spare, drawn by nothing"), role
    assert "screen indices 80 to 95 (`survey_seeds.screen_range(16)`, section 6)" in roles[2]
    assert "drawn by nothing in this search" in roles[5] and roles[6].startswith("`SEED-6`: spare, drawn by nothing")
    assert "| H3's deciding roles | `SEED-5`:" in sec
    toks = set(re.findall(r"(?<![\w.-])2026\d{4}(?![\w-])", text))
    assert toks <= {str(x) for x in F13_BLOCK}, f"another block's seed in the text: {sorted(toks)}"
    flat = _flat(sec)
    for s in ("never the seed plus an offset (E-171)", "`ProvenanceRefused`", "**H4's coin role `h4b_coins`**",
              "`git grep -IlwE` over every branch, remote and tag", "`git log --all -G`"):
        assert s in flat, s


def test_the_inherited_roles_exist_where_cited() -> None:
    from extended import three_way_seeds as TS

    for role in ("h3d_histories", "h3d_coins", "h3d2_history_null", "h3d3_plants"):
        assert TS.STATUS[role] == "deciding", role
    assert TS.H4_STATUS["h4b_coins"] == "reading" and TS.PARTS["H4-B"]
    assert not set(F13_BLOCK) & (set(TS.BLOCK) | set(TS.H4_BLOCK))


_BLOCK_RE = r"\b(" + "|".join(str(s) for s in range(_PREFIX * 10, _PREFIX * 10 + 10)) + r")\b"
_BLOCK_BYTES = re.compile(_BLOCK_RE.encode("ascii"))
#: the same alternation for git, without `\b` (Q-266): macOS git reads -E with the system regex, where `\b` is no word
#: boundary, so the scan found nothing there; `-w` is git's own word rule, the same on every platform
_BLOCK_GIT_RE = _BLOCK_RE.replace(r"\b", "")


def _git_hits(repo: Path) -> set[str]:
    out = _git("grep", "-IlwE", _BLOCK_GIT_RE, cwd=repo, check=False).stdout
    return {line.strip() for line in out.splitlines() if line.strip()}


def _file_hit(p: Path) -> bool:
    data = p.read_bytes()
    return b"\0" not in data[:8192] and bool(_BLOCK_BYTES.search(data))


def _working_hits(base: Path) -> set[str]:
    """Every file git can commit: tracked, and untracked files not git-ignored, of any suffix; binaries skipped."""
    out = _git("ls-files", "-z", "--cached", "--others", "--exclude-standard", cwd=base).stdout
    found = set()
    for rel_s in sorted({r for r in out.split("\0") if r}):
        p, rel = base / rel_s, Path(rel_s)
        if not p.is_file() or SKIP_DIRS & set(rel.parts[:-1]) or VENDOR_DATA in p.parents:
            continue
        try:
            if _file_hit(p):
                found.add(rel.as_posix())
        except OSError:
            continue
    return found


#: Q-273 (5), E-365: a clean run's result manifest names its run's seed by design (`extended.results.write_result`'s
#: `seed`), so a result of a role of the block carries that role's seed. Each manifest here is a declared use **of one
#: role's seed, by role**: the file may carry that seed once, as its `seed` field, and no other literal of the block
#: (`_manifest_use_problems`); any other file -- another results manifest among them -- stays refused. Q-275 (the
#: lead's addendum): the bounded pilot's rerun `f13-pilot-r10` (`--result f13_pilot_cost_r10`) is a second declared use
#: of the pilot role's seed, by its exact path, under the same conditions; a later rerun is declared by its own path.
MANIFEST_USES = {"results/f13_pilot_cost.csv.manifest.json": "pilot",
                 "results/f13_pilot_cost_r10.csv.manifest.json": "pilot",
                 "results/q297_pilot_cost_r2.csv.manifest.json": "pilot",  # E-411: Q-297a's cost pilot, the same role
                 "results/q297_pilot_cost_r3.csv.manifest.json": "pilot"}  # E-419: Q-300's measured pilot cell, the same role


def _role_seed(role: str) -> int:
    """A role's seed by its place in section 12's order (`ROLES`), checked against the seed module's own table."""
    from extended import survey_seeds as SVS

    seed = F13_BLOCK[ROLES.index(role)]
    if role == "pilot":
        assert int(SVS.ROLES[SVS.PILOT_ROLE]) == seed, "the pilot's seed is the seed module's pilot role"
    return seed


def _manifest_use_problems(base: Path, rel: str) -> list[str]:
    """Why `rel` is not a declared manifest use (`MANIFEST_USES`): not one at all; or a block literal other than its
    role's seed; or that seed more than once, or not as the manifest's top-level `seed` field. Empty: a declared use."""
    role = MANIFEST_USES.get(rel)
    if role is None:
        return [f"{rel}: not a declared manifest use"]
    data = (Path(base) / rel).read_bytes()
    want = str(_role_seed(role)).encode("ascii")
    found = _BLOCK_BYTES.findall(data)
    out = []
    if set(found) - {want}:
        out.append(f"{rel}: carries a literal of the block other than the {role} role's seed")
    if found.count(want) != 1:
        out.append(f"{rel}: carries the {role} role's seed {found.count(want)} times, not once")
    try:
        seed = json.loads(data.decode("utf-8")).get("seed")
    except (ValueError, AttributeError):
        seed = None
    if seed != int(want):
        out.append(f"{rel}: its seed field is not the {role} role's seed")
    return out


#: E-406 (4), E-408: F-15's k*(1) re-draws the reference design's base from the pilot role's seed (F-15 section 8;
#: the build review's m-3), and run 1 and run 2 write that route's identity -- the seed as the field
#: `"pilot_coin_seed": <seed>` -- into the freeze file and their result manifests. Each path here is a declared use of
#: the pilot role's seed **as that field only**: no other literal of the block, and every occurrence of the seed is the
#: field (`_reference_use_problems`); any other file stays refused.
REFERENCE_USES = ("results/ts15_screen_freeze.json", "results/ts15_screen_run1.csv.manifest.json",
                  "results/ts15_screen_run2.csv.manifest.json")


def _reference_use_problems(base: Path, rel: str) -> list[str]:
    """Why `rel` is not a declared reference use (`REFERENCE_USES`). Empty: a declared use."""
    if rel not in REFERENCE_USES:
        return [f"{rel}: not a declared reference use"]
    data = (Path(base) / rel).read_bytes()
    want = str(_role_seed("pilot")).encode("ascii")
    found = _BLOCK_BYTES.findall(data)
    out = []
    if set(found) - {want}:
        out.append(f"{rel}: carries a literal of the block other than the pilot role's seed")
    if len(re.findall(rb'"pilot_coin_seed": ' + want + rb"(?!\d)", data)) != found.count(want):
        out.append(f"{rel}: carries the pilot role's seed other than as the field pilot_coin_seed")
    return out


def _outside_uses(base: Path, hits: set[str]) -> set[str]:
    """The files holding a literal of the block outside `DECLARED_USES`, the declared manifest uses and the declared
    reference uses."""
    return {h for h in hits if h not in DECLARED_USES and _manifest_use_problems(base, h)
            and _reference_use_problems(base, h)}


def test_the_block_nowhere_else() -> None:
    tracked = _git_hits(ROOT)
    assert not _outside_uses(ROOT, tracked), \
        f"a literal of the block outside its declared uses: {sorted(_outside_uses(ROOT, tracked))}"
    working = _working_hits(ROOT)
    assert DECLARED_USES[0] in working, "the scan must find the draft's own table (positive control)"
    assert not _outside_uses(ROOT, working), \
        f"a literal of the block outside its declared uses: {sorted(_outside_uses(ROOT, working))}"


def test_only_the_declared_manifest_may_carry_its_roles_seed(tmp_path: Path) -> None:
    """Q-273 (5): the pilot's result manifest carrying the pilot role's seed as its `seed` field passes; the same
    manifest under another results name, one carrying another role's seed, one carrying the pilot's seed twice (also
    in its parameters) and one with the seed elsewhere than its `seed` field are all refused -- by the tracked scan
    and the working-tree scan alike. Q-275 (the lead's addendum): the r10 rerun's manifest passes under exactly the
    same conditions and is refused under each of the same breaches; an r11 manifest, undeclared, stays refused."""
    pilot, other = _role_seed("pilot"), F13_BLOCK[ROLES.index("SEED-2")]
    rel = next(iter(MANIFEST_USES))
    r10, r11 = "results/f13_pilot_cost_r10.csv.manifest.json", "results/f13_pilot_cost_r11.csv.manifest.json"
    q2 = "results/q297_pilot_cost_r2.csv.manifest.json"                     # E-411: Q-297a's cost pilot, the same role
    q3 = "results/q297_pilot_cost_r3.csv.manifest.json"                     # E-419: Q-300's measured pilot cell
    assert MANIFEST_USES == {rel: "pilot", r10: "pilot", q2: "pilot", q3: "pilot"}   # the four declared uses, nothing wider
    cases = {
        "declared": (rel, {"seed": pilot, "parameters": {"role": "survey_topstep_pilot"}}, True),
        "another results manifest": ("results/f13_other.csv.manifest.json", {"seed": pilot}, False),
        "another role's seed": (rel, {"seed": other}, False),
        "the seed twice": (rel, {"seed": pilot, "parameters": {"again": pilot}}, False),
        "not the seed field": (rel, {"seed": None, "parameters": {"s": pilot}}, False),
        "r10 declared": (r10, {"seed": pilot, "parameters": {"role": "survey_topstep_pilot"}}, True),
        "r10 another role's seed": (r10, {"seed": other}, False),
        "r10 the seed twice": (r10, {"seed": pilot, "parameters": {"again": pilot}}, False),
        "r10 not the seed field": (r10, {"seed": None, "parameters": {"s": pilot}}, False),
        "r11 undeclared": (r11, {"seed": pilot, "parameters": {"role": "survey_topstep_pilot"}}, False),
        "q297 r2 declared": (q2, {"seed": pilot, "parameters": {"role": "survey_topstep_pilot"}}, True),
        "q297 r2 another role's seed": (q2, {"seed": other}, False),
        "q297 r2 the seed twice": (q2, {"seed": pilot, "parameters": {"again": pilot}}, False),
        "q297 r2 not the seed field": (q2, {"seed": None, "parameters": {"s": pilot}}, False),
        "q297 r1 undeclared": ("results/q297_pilot_cost_r1.csv.manifest.json", {"seed": pilot}, False),
    }
    for name, (path, body, allowed) in cases.items():
        repo = tmp_path / name.replace(" ", "_").replace("'", "")
        (repo / "results").mkdir(parents=True)
        _git("init", "-q", cwd=repo)
        (repo / path).write_text(json.dumps(body, sort_keys=True), encoding="utf-8")
        _git("add", "-f", path, cwd=repo)
        for hits in (_git_hits(repo), _working_hits(repo)):
            assert hits == {path}, (name, hits)               # the scans find it (positive control)
            assert (not _outside_uses(repo, hits)) == allowed, (name, _manifest_use_problems(repo, path))


def test_only_f15s_reference_files_may_carry_the_pilot_seed_as_its_field(tmp_path: Path) -> None:
    """E-408: the freeze file and run 1's and run 2's manifests pass carrying the pilot role's seed as
    `pilot_coin_seed`; the same body under another path, another role's seed in that field, the pilot's seed also
    under another key, and a second literal of the block are each refused -- by both scans."""
    pilot, other = _role_seed("pilot"), F13_BLOCK[ROLES.index("SEED-2")]
    assert REFERENCE_USES == ("results/ts15_screen_freeze.json", "results/ts15_screen_run1.csv.manifest.json",
                              "results/ts15_screen_run2.csv.manifest.json")       # nothing wider
    fz, m1 = REFERENCE_USES[0], REFERENCE_USES[1]
    ref = {"reference": {"pilot_coin_seed": pilot, "routes": {}}}
    cases = {
        "freeze declared": (fz, ref, True),
        "run1 manifest declared": (m1, {"seed": 1, "parameters": ref}, True),
        "another path": ("results/ts15_other.json", ref, False),
        "another role's seed": (fz, {"reference": {"pilot_coin_seed": other}}, False),
        "also under another key": (fz, {"reference": {"pilot_coin_seed": pilot}, "x": pilot}, False),
        "a second literal": (m1, {"seed": other, "parameters": ref}, False),
    }
    for name, (path, body, allowed) in cases.items():
        repo = tmp_path / name.replace(" ", "_").replace("'", "")
        (repo / "results").mkdir(parents=True)
        _git("init", "-q", cwd=repo)
        (repo / path).write_text(json.dumps(body, indent=1, sort_keys=True), encoding="utf-8")
        _git("add", "-f", path, cwd=repo)
        for hits in (_git_hits(repo), _working_hits(repo)):
            assert hits == {path}, (name, hits)
            assert (not _outside_uses(repo, hits)) == allowed, (name, _reference_use_problems(repo, path))


def test_the_scans_find_a_planted_seed(tmp_path: Path) -> None:
    _git("init", "-q", cwd=tmp_path)
    (tmp_path / "x.md").write_text(f"a seed {F13_BLOCK[3]} here\n", encoding="utf-8")
    (tmp_path / "y.txt").write_text(f"not a seed: {F13_BLOCK[3]}1 nor 1{F13_BLOCK[3]}\n", encoding="utf-8")
    (tmp_path / "run.log").write_text(f"an untracked log naming {F13_BLOCK[5]}\n", encoding="utf-8")
    (tmp_path / "blob.bin").write_bytes(b"\0" + str(F13_BLOCK[5]).encode())
    (tmp_path / ".gitignore").write_text("scratch/\n", encoding="utf-8")
    (tmp_path / "scratch").mkdir()
    (tmp_path / "scratch" / "backup.md").write_text(f"ignored {F13_BLOCK[2]}\n", encoding="utf-8")
    _git("add", "x.md", "y.txt", cwd=tmp_path)
    assert _git_hits(tmp_path) == {"x.md"}
    assert _working_hits(tmp_path) == {"x.md", "run.log"}


@pytest.fixture(scope="module")
def fold():
    """The three-way design test's folder and H4's widened evaluator, loaded from their files, never copied."""
    folder = _load(THREE_WAY_TEST, "three_way_design_folder_for_f13")._Folder
    widened = _load(H4_TEST, "h4_draft_widened_for_f13")._Widened
    targets = {_PREFIX, _PREFIX * 10, *F13_BLOCK}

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


def test_the_fold_finds_the_construction_only_where_declared(fold) -> None:
    found = set()
    for f in _git("ls-files", "*.py").stdout.splitlines():
        p = ROOT / f
        if p.is_file() and VENDOR_DATA not in p.parents and fold(p.read_text("utf-8", errors="replace")):
            found.add(f)
    if _git("ls-files", THIS).stdout.strip():
        assert THIS in found, "the fold must find this file's own construction of the block (positive control)"
    assert found <= set(DERIVED_USES), f"the block is built by arithmetic outside its declared uses: {found}"


@pytest.mark.parametrize("src", [
    "P = 2026 * 1000 + 451\nS = P * 10 + 3\n",
    'S = int("2026451" + "3")\n',
    'S = int(f"{2026451}3")\n',
    "S = sum([20264000, 513])\n",
])
def test_the_fold_sees_a_planted_construction(fold, src: str) -> None:
    assert fold(src), src


def test_the_fold_ignores_a_near_miss(fold) -> None:
    assert fold("Q = 2026 * 1000 + 452\nR = int('2026452' + '3')\nT = 'P = 2026 * 1000 + 451'\n") == []


# --------------------------------------------------------------------------------------------- no held-out read


def test_no_held_out_read(text: str) -> None:
    from extended import reader as R

    assert R.declared_purposes(text) == frozenset(), "a design search names no held-out purpose"
    assert not re.search(r"^- \*\*Judged-block reads:\*\*", text, re.M)
    body = _unfenced(text)
    for sent in re.split(r"(?<=\.)\s+(?=[A-Z*(`])", _flat(body)):
        for d in re.findall(r"\b\d{4}-\d{2}-\d{2}\b", sent):
            if d >= RECORD_DATES_FROM or d <= SEARCH_LAST:
                continue
            assert d in (HELD_FIRST, HELD_LAST, CONFIRM), f"a date after the search years that is no declared bound: {d}"
            assert UNREAD.search(sent), sent[:200]
    for line in body.splitlines():
        if CONFIRM in line:
            assert re.search(r"confirmation|refused|heldout-window", line), line
    assert "Nothing of this search reads the held-out years." in _flat(text)


# ------------------------------------------------------------------------------- the placeholders until Q-189


def test_the_w42_placeholders_stand_until_w42r1_is_applied(text: str) -> None:
    head = _flat(text[:text.index("\n## 0. ")])
    assert "**Awaiting W42-R2's application (Q-189), and what else stands before the pin.**" in head
    rows = _rows(_section(text, 7))
    for name, key in W42_ROWS.items():
        hit = [r for r in rows if r[0].startswith(name)]
        assert len(hit) == 1, name
        assert "<...>" in hit[0][1] and AWAIT in hit[0][1], f"{name}: its value is W42-R2's, left blank until Q-189"
        assert key in head, f"{key}: the head's list names the output key"
    s = _spec(text)
    assert s["objective"]["values_row"].startswith("<...>") and "Q-189" in s["objective"]["values_row"]
    assert str(s["no_harm"]["margin"]).startswith("<...>") and str(s["no_harm"]["margin_row"]).startswith("<...>")
    assert "<...> (**the H3-D placeholder**, awaiting H3-D's declaration" in _flat(_section(text, 9))


def test_the_lint_is_clean_and_its_pin_errors_are_the_placeholders(text: str) -> None:
    r = subprocess.run([sys.executable, str(LINT), str(DRAFT), "--pin"], cwd=ROOT, capture_output=True, text=True,
                       encoding="utf-8", errors="replace", timeout=600)
    assert r.returncode == 1, r.stdout + r.stderr
    out = r.stdout.splitlines()
    end = next((i for i, ln in enumerate(out) if ln.startswith("warnings")), len(out))
    errs = [ln for ln in out[:end] if re.match(r"\s*\d+\. ", ln)]
    lines = text.splitlines()
    assert errs, "the pin-mode lint finds the placeholders"
    master_log = _git("show", "master:DECISIONS.md", check=False).stdout
    pending = {r for r in PENDING_ROWS if not re.search(rf"^\| {r} \|", master_log, re.M)}
    errs = [e for e in errs if not any(f"[xref.row] {r} is not a row" in e for r in pending)]
    for e in errs:
        m = re.search(r":(\d+): \[(form\.placeholder|form\.phrase)\] ", e)
        assert m, f"a pin-mode error that is not a placeholder: {e}"
        ln = lines[int(m.group(1)) - 1]
        assert "<...>" in ln or "F-XX" in ln, e
    flagged = {int(re.search(r":(\d+): ", e).group(1)) for e in errs}
    sec7 = [i + 1 for i, ln in enumerate(lines) if AWAIT in ln and ln.startswith("|")]
    assert set(sec7) <= flagged and len(sec7) == len(W42_ROWS)
    plain = subprocess.run([sys.executable, str(LINT), str(DRAFT)], cwd=ROOT, capture_output=True, text=True,
                           encoding="utf-8", errors="replace", timeout=600)
    master_log = _git("show", "master:DECISIONS.md", check=False).stdout
    pending = {r for r in PENDING_ROWS if not re.search(rf"^\| {r} \|", master_log, re.M)}
    out = plain.stdout.splitlines()
    end = next((i for i, ln in enumerate(out) if ln.startswith("warnings")), len(out))
    errs = [ln for ln in out[:end] if re.match(r"\s*\d+\. ", ln)]
    other = [e for e in errs if not any(f"[xref.row] {r} is not a row" in e for r in pending)]
    assert not other, plain.stdout + plain.stderr
    assert plain.returncode == (1 if errs else 0), plain.stdout


def test_the_screen_and_the_deciding_size_are_declared(text: str) -> None:
    """The lead's addition on Q-214, at text 3 (Q-279): the screen's seeds and start stride, the deciding size's
    stride, the promotion and the precision each size gives, fixed before any read."""
    s = _spec(text)
    sc = s["screen"]
    sel, rer, scr = set(s["protocol"]["seeds"]), set(s["finalists"]["reread_seeds"]), set(sc["seeds"])
    from extended import survey as SV, survey_seeds as SVS

    # E-326 (3): 16 indices, the coin role's next above its fixed ranges; text 3: every 10th start, the band's coarsest
    assert sc["seeds"] == list(SVS.screen_range(16)), "the screen's own indices (B-3), as screen_range gives them"
    assert min(sc["seeds"]) == max(rer) + 1, "the coin role's next indices above the re-read range"
    assert SVS.check_screen_size(sc) == {"seeds": 16, "start_stride": 10}
    assert SVS.SCREEN_STRIDE[0] <= sc["start_stride"] <= SVS.SCREEN_STRIDE[1]
    assert not (scr & sel) and not (scr & rer) and not (sel & rer), "the three index ranges are disjoint (B-3)"
    assert sc["start_stride"] == 10 and sc["start_offset"] == 0 and sc["promote"] == 8
    assert s["protocol"]["start_stride"] == 5 and s["protocol"]["start_offset"] == 0
    assert s["protocol"]["start_stride"] < sc["start_stride"], "the deciding size reads more starts than the screen"
    assert s["parts"]["runner"]["id"] == SV.TOPSTEP_RUNNER, "the block names the runner whose spec is band-checked"
    SVS.check_spec_seeds(_filled(s))                           # the block's seeds and screen, as load_spec checks them
    assert sc["roles"] == ["survey"] and s["rounds"]["count"] == 0
    sec = _flat(_section(text, 6))
    for x in ("**the screen size**, for the grid's cells and the probes, **inside E-326 (3)'s band**",
              "**every 10th start**",
              "the seed indices **80 to 95** (16 indices of its own, the coin role's next above the re-read range, "
              "exactly `survey_seeds.screen_range(16)`", "(start stride 10, offset 0)",
              "**The run checks the declared size against the band at load** (the red team's m-2)",
              "**the deciding size**, for the promotion's re-read and every finalist rule",
              "on **every 5th start** (the protocol's `start_stride` 5, offset 0; text 3)",
              "**the promotion**, after the grid's screen",
              "**the finalist candidates are ranked only among deciding-size readings**",
              "MDE(n) = (z_0.95 + z_power) sigma / sqrt(n)",
              "**the screen's MDE is the square root of N(5) / N(10) times the deciding size's**",
              "The screen's n is 16 N(10), the deciding size's 16 N(5)", "**a build requirement** (the head's item 3):"):
        assert x in sec, x
    for gone in ("80 to 83", "every 4th start", "a quarter of the starts", "four times the deciding",
                 "rounds 1 to 4", "rounds 5 to 8", "the square root of 8 times"):
        assert gone not in sec, gone
    assert "16 coin seeds on every 10th start day" in _flat(_section(text, 0))
    assert "never a screen reading, section 6" in _flat(_section(text, 7))
    assert "a promotion of 8" in _flat(_section(text, 13))     # Q-279: the full family's, text 3 the screen only


# ------------------------------------------------------------------- text 2: the two reads' findings, each a test


#: the words a unit that names W42-R1 must carry beside it: W42-R2 is the rule, W42-R1 only its parent (E-296)
W42R1_BESIDE = ("W42-R2", "carried", "never applied", "parent")
W42R1_LIMITS = ("not_paid_within_B", "peak_oop_12_months_p90", "first_payout_days_p50", "orders_max_p90",
                "accounts_max_p90", "taken_mean_p10")
NEWS_CALENDARS = ("vendor/stage2/data/release_days_0830_2009_2025.csv", "vendor/stage2/data/release_days_0830_2026.csv",
                  "vendor/stage2/config/sources/fomc_statements_2020_2024q1.csv",
                  "vendor/stage2/config/sources/fomc_statements.csv",
                  "vendor/stage2/config/sources/fomc_statements_2026q3.csv")
SEARCH_YEARS = {"2020", "2021", "2022", "2023"}
NEEDED_DECIDING = ("extended/design_trades.py", "extended/three_way_runner.py", "extended/three_way_stats.py",
                   "extended/three_way_s1.py", "extended/features.py", "extended/s1_range.py", "extended/t7_forecast.py",
                   "extended/family_stats.py", "extended/h4_coin_source.py", "extended/wave42_r2.py",
                   "scripts/wave42_r2_apply.py", "identity/h4_registered_constants.py",
                   "config/calendar_fomc_minutes.csv")


def _units(t: str) -> list[str]:
    """The text's units -- list items, table rows, paragraphs -- each flattened (fences out)."""
    parts = re.split(r"\n(?=\s*(?:- |\| |\d+\. |#))|\n\n", _unfenced(t))
    return [_flat(u) for u in parts if u.strip()]


def _head(t: str) -> str:
    return _flat(t[:t.index("\n## 0. ")])


def test_b1_w42r2_is_the_rule_everywhere(text: str) -> None:
    from extended import wave42 as W

    for u in _units(text):
        if "W42-R1" in u:
            assert any(k in u for k in W42R1_BESIDE), f"W42-R1 named as the rule: {u[:160]}"
    assert tuple(lim.name for lim in W.LIMITS) == W42R1_LIMITS, "W42-R1's six limits, which W42-R2 carries"
    lim = next(r for r in _rows(_section(text, 7)) if r[0].startswith("**the limits**"))[1]
    for n in W42R1_LIMITS + ("net_month_12_p50",):
        assert f"`{n}`" in lim, n
    assert "The seven are W42-R2's (`wave42_r2.LIMITS`)" in lim
    r2 = _git("show", "wt/wt-w42r2:extended/wave42_r2.py", check=False)
    if r2.returncode == 0:                                       # W42-R2's own text, where its branch is present
        assert 'LimitSpec("net_month_12_p50", "(12)", NET12_KEY, "floor", YEAR, "p50"' in r2.stdout
    assert "the limits act as floors and limits at their point estimates on the readings" in _flat(
        _section(text, 6))                                       # Q-279: no surrogate, so no per-limit model
    assert "the seven limit measures" in _spec(text)["protocol"]["sha256"]
    head = _head(text)
    for x in ("`extended/wave42_r2.py`", "`scripts/wave42_r2_apply.py`", "`results/w42_r2_values.csv`",
              "`config/w42_r2_pin.json`", "**W42-R2 merged and pinned -- done** (E-299, pinning commit `5ae351d`"):
        assert x in head, x
    assert ("`limit_estimate`, `limit_check` and `limit_per_seed_sd` imported from it, never from `extended.wave42`"
            in head), "the limits' scoring is W42-R2's (the Q-221 worker's report)"
    assert "**pinned at E-299**, pinning commit `5ae351d`" in head and "sd\\*, the largest per-seed sd of the four baselines" in head
    tip = _git("show", "db3cc27:extended/wave42_r2.py", check=False)
    if tip.returncode == 0:                                      # the cited commit holds the three functions
        for fn in ("limit_estimate", "limit_check", "limit_per_seed_sd"):
            assert re.search(rf"^def {fn}\(", tip.stdout, re.M), fn
    assert ("so M-5 (c)'s \"a corrected rule ... whose searches never enter this F-HT\" does not reach this search, "
            "whose membership is unaffected") in _flat(_section(text, 9))


def test_b2_the_keep_rule_is_the_point_estimate_and_the_gate_models_the_pipeline(text: str) -> None:
    order = _flat(next(r for r in _rows(_section(text, 7)) if r[0].startswith("the **finalist order rule**"))[1])
    assert "**kept only if its re-read point estimate beats each baseline on the composite**" in order
    assert "printed beside and never deciding; the held-out test, not the search, bounds coin luck" in order
    assert "by more than delta\\* at the t threshold" not in order
    gate = _flat(_section(text, 9))
    assert "**The gate simulates the whole selection pipeline**" in gate
    for stage in ("the screen at its size with its floors", "the promotion", "the deciding size", "the top-2 cut",
                  "the point-estimate keep rule and the plateau (a candidate refused when a plateau neighbour fails a "
                  "gate, as `survey.choose_finalists` does), **the planted design's neighbours planted with it**",
                  "and then the held-out pass line"):
        assert stage in gate, stage
    assert "**the power reported is that whole pipeline's**" in gate and "on the same route" in gate
    assert "**The keep rule's power**" in _flat(_section(text, 6))


def test_b4_the_early_look_is_disclosed_dated_and_counted(text: str) -> None:
    from datetime import datetime

    assert "Q-213's exploratory early look" in _flat(_section(text, 1))
    s2 = _flat(_section(text, 2))
    assert "**The search-year reads before the pin**" in s2 and "| the lead and the operator |" in s2
    s16 = _section(text, 16)
    labelled = [r for r in _rows(s16) if r[-1].startswith("**yes")]
    for x in ("T1 narrowed", "the no-harm margin", "the screen", "`net_month_12_p50`", "this text 2's fixes"):
        assert any(x in r[0] for r in labelled), x
    man = json.loads((ROOT / "results" / "early_look_rl3_pd_fade.csv.manifest.json").read_text(encoding="utf-8"))
    assert man["exploratory"] is True and man["timestamp"][:19] in _flat(s16)
    side_rule = datetime.fromisoformat(_git("log", "-1", "--format=%cI", "457f577").stdout.strip())
    assert side_rule < datetime.fromisoformat(man["timestamp"]), "the `fade` rule was fixed before the look"
    assert "commit `457f577` (2026-11-20)" in _flat(s16)
    assert "**beside the count, the early look's one cell**" in _flat(_section(text, 13))


def test_b5_s1_is_searched_in_every_run(text: str) -> None:
    row = next(r for r in _rows(_section(text, 3)) if r[0] == "S1")[4]
    assert "**searched in every run**" in row and "never falling back to `NotComputed`" in row
    assert "computed with S1 active" in row and "carried as refused" not in row
    assert re.search(r"raw sha256 `[0-9a-f]{64}`", row)
    assert "results/s1_range.csv" in _spec(text)["parts"]["space"]["data"]
    assert "**S1's file in clean runs** (E-297 (3), E-303 (2)): `scripts/run_clean.py --supply`" in _head(text)
    assert "never a read in place" in _flat(text) and "read in place from" not in _flat(text), "a verified copy (E-303 (2))"


def test_b6_the_major_news_list_is_declared_and_its_calendars_cover_the_search_years(text: str) -> None:
    row = _flat(next(r for r in _rows(_section(text, 4)) if r[0].startswith("**conduct tier 1**"))[1])
    assert "**the declared reading of \"a scheduled major news event\"**" in row
    cited = tuple(re.findall(r"`(vendor/stage2/[^`]+\.csv)`", row))
    assert cited == NEWS_CALENDARS, cited
    years = set()
    for p in cited:
        assert _git("ls-files", p).stdout.strip() == p, f"{p} is a tracked file"
        days = [ln.split(",")[0] for ln in (ROOT / p).read_text(encoding="utf-8").splitlines()
                if re.match(r"\d{4}-\d{2}-\d{2},", ln)]
        years |= {d[:4] for d in days}
    bls = {d[:4] for p in cited[:2] for d in re.findall(r"^(\d{4})-\d{2}-\d{2},", (ROOT / p).read_text(encoding="utf-8"), re.M)}
    assert SEARCH_YEARS | {"2024", "2025", "2026"} <= bls, "the BLS days cover the search and held-out years (m-2)"
    assert SEARCH_YEARS | {"2024", "2025", "2026"} <= years
    from extended import features as F
    src = Path(F.__file__).read_text(encoding="utf-8")
    for p in cited:
        assert f'"{Path(p).name}"' in src, f"{p} is a file features.load_calendars reads"
    files = set(__import__("extended.reader", fromlist=["x"])._deciding_files(text))
    assert set(cited) <= files, "every cited calendar is on the deciding-files line"
    assert "the count refuses any day its calendars do not cover" in row
    assert "BEA's GDP releases, whose calendar exists in neither this repository nor the vendored tree" in row
    assert "a refusing count on the taken-trade log" in row and "built with a planted violation that fails it" in row
    s4 = _flat(_section(text, 4))                       # Q-279 fix round (m-1, m-2): the news-window row now arises
    assert "**under text 3 this row arises for every window of the operator's news rule**" in s4
    assert "**the flatten is the house's rule** (CHARTER 4, E-210, E-223 M-4" in s4 and "**not Topstep's**" in s4
    assert "**no verified news window reaches Topstep's accounts**" not in s4


def test_the_deciding_files_cover_the_import_closure(text: str) -> None:
    from extended import reader as R, survey as SV

    files = set(R._deciding_files(text))
    for f in sorted(files):
        if f.startswith("extended/") and f.endswith(".py") and (ROOT / f).is_file() and not f.endswith("__init__.py"):
            for src in SV.closure_files(f[:-3].replace("/", ".")).values():
                rel = Path(src).resolve().relative_to(ROOT.resolve()).as_posix()
                assert rel in files, f"{f} imports {rel}, which the deciding-files line omits"
    for need in NEEDED_DECIDING:
        assert need in files, need


def test_the_ledger_carries_h4s_rows_and_every_read_ledger_ref(text: str) -> None:
    s2 = _flat(_section(text, 2))
    for x in ("the busiest-day capacity", "the bar store manifest's held-out metadata",
              "the registered-constants run itself", "U1's `EXACT` horizons"):
        assert x in s2, x
    refs = set()
    for ln in (ROOT / "results" / "read_ledger.jsonl").read_text(encoding="utf-8").splitlines():
        if ln.strip():
            row = json.loads(ln)
            # E-408: F-15's own reads (purposes `ts_choose` and `ts_rank`, Q-294b; the search years only) came after
            # F-13 was shelved (E-384), and this draft is frozen as F-15's reference route (E-406 (4)), so it cannot
            # list them; a later family that revives F-13 lists them in its own section 2
            if (row["declaration"].get("ref") == "prereg/F-15_trigger_screen_w1.md"
                    and row.get("purpose") in ("ts_choose", "ts_rank")):
                continue
            # E-417: the engine identity's own reads (kind `identity`, E-004's gate paths, Q-297b item 16) are no
            # family's reads and came after F-13 was shelved (E-384); the frozen draft cannot list them
            if row["declaration"].get("kind") == "identity" and row["declaration"].get("ref") == "E-004":
                continue
            refs.add(row["declaration"].get("ref"))
    refs.discard(None)
    assert refs, "the read ledger's rows (a scan that can find nothing is no check)"
    for r in sorted(refs):
        assert r in s2, f"the read ledger's {r} has no row in section 2"
    assert "F-01 (withdrawn, E-007) and F-03 (closed with its judged block not read, E-192)" in _flat(_section(text, 13))


def test_the_sizes_are_final_in_the_file(text: str) -> None:
    f, s6 = _flat(text), _flat(_section(text, 6))
    assert "**They are sized from compute cost only, never from any reading of an outcome.**" in s6
    assert "**The sizes never move after the hash:**" in s6 and "the survey's wall-clock T = c U / w" in s6
    for gone in ("the lead sizes them in the pinning row", "the values below are the drafted ones"):
        assert gone not in f, gone


def test_the_stress_arms_are_defined_and_built_before_the_pin(text: str) -> None:
    from extended import three_way_journey as J

    s10 = _flat(_section(text, 10))
    assert "`three_way_journey.ArmSpec(worse_ticks=1)` and `ArmSpec(missed_q=0.10)`" in s10
    assert "**their code is built, reviewed and merged before the pin**" in s10
    assert "built after the pin" not in _flat(text)
    J.ArmSpec(worse_ticks=1), J.ArmSpec(missed_q=0.10)
    src = (ROOT / "scripts" / "h4_rebaseline.py").read_text(encoding="utf-8")
    assert "J.ArmSpec(worse_ticks=1)" in src and "J.ArmSpec(missed_q=0.10)" in src


def test_k_max_is_the_loaded_spaces(text: str) -> None:
    """The plateau's largest neighbourhood, recomputed from the space (S1's slot dimension added where this tree lacks
    its git-ignored file), at the narrowed sources."""
    from extended import lever_space as LS, search_space as SS

    sources = {"evening": ("p14",), "asia": ("p14",), "london": ("p14",), "ny_am": ("p14", "rl3"), "ny_pm": ("p14",)}
    sp = SS.from_lever_space(slots={k: 1 for k in sources})
    total, has_s1 = 0, set()
    for d in sp.dims:
        slot = d.name.split(".")[0] if "." in d.name else None
        part = d.name.rsplit(".", 1)[-1]
        if slot is None:
            if d.name in ("A1", "A2", "T7", "S5"):
                continue                                         # held: A1, A2 at `steady` (c3 m-5), T7 at `off`, S5 at `mixed` (E-315 (2))
            total += 2 if d.kind != SS.CAT else len(d.values) - 1
        elif part == "on":
            total += len(d.values) - 1
        elif part == "T1":
            total += len(sources[slot]) - 1
        elif part in ("T4", "T5"):
            key = f"{slot}.0.T1"
            total += max(len(d.cells({key: src})) for src in sources[slot]) - 1
        elif part == "S2":
            continue                                             # S2 is design-wide (the route's m-4, option (b))
        else:
            total += 2
            if part == "S1":
                has_s1.add(slot)
    total += 2 * len(set(sources) - has_s1)                      # S1 where `results/s1_range.csv` is absent
    total += 2                                                   # the one design-wide S2
    assert "S1" in LS.LEVERS and total == 73, total     # at most 73: text 2's 74 less S5, held at `mixed` (E-315 (2))
    # the built count (`survey_parts.k_max`, A18 counted under A5 `standard` only) on the loader's space narrowed as the
    # spec declares, S1's slot dimensions added where this tree lacks its git-ignored file -- equal to the count above
    from extended import survey_parts as SP
    built = SP._narrow(sp, {k: list(v) for k, v in sources.items()}, SP.HELD, ["S2"])
    assert SP.k_max(built) + 2 * len(set(sources) - has_s1) == total, "the text's count is the built space's"
    assert SP.K_MAX_DECLARED == 75 and total <= SP.K_MAX_DECLARED
    # Q-279 (text 3): the space above stays the loaded one, but the plateau steps the grid: k_max is the grid's
    s7, s13 = _flat(_section(text, 7)), _flat(_section(text, 13))
    assert "**k_max = 8**" in s7 and "6 tested and 2 beside, 6 + 2 = 8" in s7 and "2 x 8 = 16 plateau cells" in s13
    assert "**k_max = 75**" not in s7 and "4 x 75 = 300" not in s13
    # Q-246: the tolerance's k is the tested neighbourhood's (`test_q246_the_plateau_steps_continuous_and_integer_levers_only`)
    assert "plateau.critical_value(0.05, 6, 16)" in s7 and "plateau.critical_value(0.05, 6, 16)" in _spec(text)[
        "plateau"]["rule"]["tolerance_se"]                                     # Q-247 item 2: the plateau's 16
    assert "81 x 1 = 81" in s13                                       # the screen stage only
    assert _spec(text)["parts"]["space"]["params"].get("design_wide") == ["S2"]


def test_the_minors_of_both_reads(text: str) -> None:
    f, s = _flat(text), _spec(text)
    assert s["parts"]["runner"]["params"]["coin_role"] == "survey_topstep_coins" and "f_xx" not in text
    s12 = _flat(_section(text, 12))
    assert "`SEED-1`: the search-year coin role" in s12 and "one role, the pairing" in s12
    assert "`SEED-4`: proposed for the held-out test's coin field, which F-HT owns" in s12
    assert "S1's seeds" not in f and "S1's selection seeds" not in f
    assert "**c_u**, the design note's 2.2 (a) item 4" in _flat(_section(text, 8))
    assert "the vendored engine's reading" in next(r for r in _rows(_section(text, 3)) if r[0] == "A9")[4]
    s6 = _flat(_section(text, 6))
    for x in ("**The surrogate: none** (text 3)", "**The rounds: none** (text 3)",       # Q-279: no surrogate keys
              "**The protocol's horizon is 0 sessions**",
              "**a departure from CHARTER 3.3 (b) to (d), stated for the lead's ruling**",
              "**each design is read at the screen size**", "**Its edge cases:** fewer than 8 passers promote every",
              "**are applied on the deciding-size reading before ranking**",
              "`survey._keep`", "`survey.finalist_candidates`", "`survey.run_rounds`", "`survey.read_design`"):
        assert x in s6, x
    s11 = _flat(_section(text, 11))
    for x in ("**E-294 (4)'s reporting, deciding nothing:**", "**contract-only**", "**execution-fit block**",
              "**edge-sensitivity reading**"):
        assert x in s11, x
    assert "**the schedule builder reads `day_calendar.day_context` for designs and baselines alike**" in _flat(
        _section(text, 4))
    assert "the plateau's power against a spike of twice delta\\* at these 16 indices" in _flat(_section(text, 7))
    assert "H4 read only through W42-R2's output" in _flat(_section(text, 9))
    assert "**the H3-D placeholder**" in _head(text)
    for gone in ("the lead's ruling, Q-214", "the lead's ruling on Q-214", "on this text's first read (Q-214)"):
        assert gone not in f, gone


RL3_DRAFT = ROOT / "prereg" / "DRAFT_F-RL3_resting_levels.md"


def test_q215_the_routes_three_declarations_and_t1s_narrowing(text: str) -> None:
    """Q-215's real-bar route cannot choose these: S1's whole-tick rule, RL3's level kind and cutoff, T7 at `off`; and
    the space's T1 narrowed to the declared triggers."""
    from extended import triggers as T, vol_descriptive as VD

    s1 = next(r for r in _rows(_section(text, 3)) if r[0] == "S1")[4]
    assert "rounded half up to whole ticks, at least one, by `vol_descriptive.band_ticks`" in s1
    assert "the caps are checked on the unrounded k x T(d)" in s1
    assert VD.band_ticks(1.0, 1.0) >= 1                          # the cited rule exists and rounds to whole ticks
    t7 = next(r for r in _rows(_section(text, 3)) if r[0] == "T7")
    assert t7[3].startswith("searched in the table, **held at `off` in this search**") and "`off` only" in t7[4]
    sp = _spec(text)
    from extended import survey_parts as SP
    held = {"T7": "off", "A1": "steady", "A2": "steady", "S5": "mixed"}       # S5 held at the mix (E-315 (2))
    assert sp["parts"]["space"]["params"]["held"] == held == SP.HELD, "the spec's held levers are the built space's"
    src = sp["parts"]["space"]["params"]["sources"]
    assert set(x for v in src.values() for x in v) == {"p14", "rl3"} and src["ny_am"] == ["p14", "rl3"]
    rl3 = sp["parts"]["runner"]["params"]["source_params"]["rl3"]
    from extended import survey_route as SR, walker as W
    assert tuple(rl3) == SR.RL3_PARAMS, "the route's exact keys (the second read's m-7)"
    assert rl3["kind"] in T.RL3_KINDS and rl3["kind"] == T.RL3_KINDS[0], "RL3's draft lists `pd` first"
    assert rl3["cutoff"].startswith("<...>") and "walker.slot(14, 30)" in rl3["cutoff"]
    assert W.slot(14, 30) == max(T.RL3_CUTOFFS), "14:30 CT, the latest declared cutoff"
    row = _flat(_section(text, 4))
    assert "**its level kind `pd` (the prior regular session's high and low) and its cutoff 14:30 CT, fixed, not searched**" in row
    sha = hashlib.sha256(_lf(RL3_DRAFT).encode("utf-8")).hexdigest()
    assert f"LF sha256 `{sha}`" in row, "RL3's draft cited at its own hash"
    head = _head(text)
    assert "the route refuses `coin` and `p16` by name (`trigger_sides.NO_SIDE`)" in head
    assert "`extended/survey_route.py` (merged on master at `6289f87`" in head


def test_q215_red_team_s2_onto_r_and_refused_points(text: str) -> None:
    """BUILD_Q215_ROUTE B-1 and m-3: one rule for S2 onto the engine's R, and a refused route point never scored."""
    s2 = next(r for r in _rows(_section(text, 3)) if r[0] == "S2")[4]
    assert "**one rule for S2 onto the engine's R**" in s2
    assert "each trade is read only at its own component's w" in s2 and "outcomes at every other w" in s2 and "masked" in s2
    assert "the runner refuses a taken trade whose R differs from its own w" in s2
    gates = _flat(_section(text, 6))
    assert "**One rule for a `survey_route.RouteRefused`**" in gates and "**stops the run as a defect**" in gates
    assert "it is never recorded as a refused or infeasible cell" in gates
    assert "is recorded as a refused cell" not in _flat(text), "the old second rule is gone (B-2)"
    t7 = next(r for r in _rows(_section(text, 3)) if r[0] == "T7")
    assert "**held at `off` in this search**" in t7[3]


def test_q215_c2_m1_m4_and_the_same_convention(text: str) -> None:
    """The route's re-read: m-1 (the runner calls the boundary checks), m-4 (one w per design, flip's R) and the same
    convention (CHARTER 3.8)."""
    head = _head(text)
    for x in ("`survey_route.check_policy_reads`", "`survey_route.check_taken_rr`", "`survey_route.own_rr`",
              "`survey_route.facts` (never `design_trades.facts_for` directly", "a refusal stops the run",
              "a mutant runner dropping any of these calls fails a test"):
        assert x in head, x
    s2 = next(r for r in _rows(_section(text, 3)) if r[0] == "S2")
    assert s2[3].startswith("searched, **one w per design**")
    for x in ("**why one w per design**", "option (b)", "four dimensions fewer", "no several-w design in the space",
              "**flip under one w:**", "never its reward-to-risk", "the runner refuses a flip leaf at any other R"):
        assert x in s2[4], x
    conv = _flat(_section(text, 1))
    for x in ("**The same convention, and the one difference declared**", "**The convention CHARTER 3.8 asks for is the same:**",
              "**The R schedule is not part of the convention but of each plan:**",
              "**The difference does not favour the designs:**"):
        assert x in conv, x


def test_q215_c3_m5_flip_outside_and_m7_the_pnl_readers(text: str) -> None:
    """The route's c3 read: m-5 (flip cannot run through the route: A1 and A2 held at `steady`, the cells removed
    counted) and m-7 (the runner enforces `survey_route.PNL_READERS` and reaches the engine only through the route)."""
    rows = {r[0]: r for r in _rows(_section(text, 3))}
    for lever in ("A1", "A2"):
        assert rows[lever][3].startswith("searched in the table, **held at `steady` in this search**"), lever
        assert "the baseline-mode race reads no flip stream" in rows[lever][4], lever
    assert "**the cells removed:** of the four (A1, A2) policy cells, the three holding a `flip`" in rows["A2"][4]
    assert _spec(text)["parts"]["space"]["params"]["held"].get("A1") == "steady"
    head = _head(text)
    for x in ("**it enforces `survey_route.PNL_READERS`**", "the tuple whole -- `SharedDayDraw`, `EmpiricalDraw`, "
              "`TierSizedDraw` at `rr=None`, `gate.shifted_blocks`, `gate.mean_r` and `three_way_baseline`'s "
              "`outcome=\"vendored\"`", "never `three_way_baseline.simulate` directly",
              "which checks these calls and readers", "**refuses a flip leaf by name**"):
        assert x in head, x
    from extended import survey_route as SR
    assert len(SR.PNL_READERS) == 6, "the draft quotes the tuple whole: six readers"


def test_the_routes_merged_names_are_cited_and_exist(text: str) -> None:
    """Q-215 merged (6289f87): every `survey_route.<name>` the draft cites is a name the merged module defines, and
    the runner's conditions name `route_simulate`'s accounting."""
    src = (ROOT / "extended" / "survey_route.py").read_text(encoding="utf-8")
    cited = set(re.findall(r"`survey_route\.([A-Za-z_][A-Za-z0-9_]*)", text))
    assert {"check_policy_reads", "check_taken_rr", "own_rr", "route_simulate", "facts", "PNL_READERS",
            "T7_MAPPED", "RouteRefused"} <= cited, sorted(cited)
    for name in sorted(cited):
        assert re.search(rf"^(?:def|class) {name}\b|^{name}\s*[:=]", src, re.M), f"survey_route.{name} is not defined"
    assert "`survey_route.route_simulate`'s accounting" in _head(text)
    assert "`survey.W42_R2_NAMES`" in _head(text)


# ----------------------------------------------------------- the red team's second read: its three blocking findings


def test_v2_b1_c_u_in_one_unit_system_and_delta_hat_declared(text: str) -> None:
    """B-1: r_d = hi_d - lo_d, so each term is 2 w_d / (J |E_{h_d}|); Delta-hat is the merged deciding path's
    `composite_per_seed` difference; the mapping into 2.2 (a) declared; a refusing synthetic test a build item. The
    arithmetic is checked here on a synthetic dollar dimension with the merged `three_way_stats`."""
    import numpy as np
    from extended import three_way_stats as TS

    s8 = _flat(_section(text, 8))
    for x in ("**Delta-hat, declared**", "`wave42.composite_per_seed`", "**Its mapping into 2.2 (a)**",
              "**r_d = hi_d - lo_d, the pinned caps' span**", "**the sum of 1[u in E_{h_d}] times 2 w_d / (J |E_{h_d}|)**",
              "a_d = lo_d", "B-5 applied per unit before the clip", "a planted r_d = 1 on a dollar dimension fails it"):
        assert x in s8, x
    assert "r_d the per-unit range (one for the clipped z)" not in s8, "the mixed-unit form is gone"
    assert "**the deciding bound's refusing synthetic test**" in _head(text)
    # the declared form against the merged code: a dollar dimension's per-unit term at r = hi - lo is 2 w / (J n)
    lo, hi, w, J, n = 0.0, 3000.0, 0.5, 4, 5
    d = TS.Dimension("bankroll", "mean", 252, a=lo, r=hi - lo, source=TS.SOURCES[-1], lo=lo, hi=hi, weight=w)
    per_unit = w * 2 * d.r / ((d.hi - d.lo) * J * n)
    assert abs(per_unit - 2 * w / (J * n)) < 1e-15
    planted = w * 2 * 1.0 / ((d.hi - d.lo) * J * n)              # r = 1 on a dollar dimension: the defect B-1 names
    assert planted < per_unit / 1000, "a planted r = 1 shrinks the term by the caps' span"
    assert np.isclose(d.scaled(lo + 0.25 * (hi - lo)), 0.25)


def test_v2_b2_one_rule_for_a_route_refusal(text: str) -> None:
    """B-2: a `RouteRefused` stops the run as a defect, as merged `survey.py` does; the synthetic reachability check a
    build item; the old record-and-continue wording gone."""
    from extended import survey as SV, survey_route as SR

    f = _flat(text)
    assert "**One rule for a `survey_route.RouteRefused`**" in f and "**stops the run as a defect**" in f
    assert "**a synthetic check** routes a large sample of the declared space through `survey_route.route`" in _head(text)
    assert "recorded as a refused cell" not in f and "record and continue" not in f
    assert not issubclass(SR.RouteRefused, SV._Refused), "merged survey.py lets a RouteRefused stop the survey"


def test_v2_b3_the_playbook_states_the_evaluated_per_day_rule(text: str) -> None:
    """B-3: the playbook part states S1 as the evaluated rule, and a refusing test holds its stop and contracts equal to
    the route's, day by day; today's writer holds one fixed stop and size, so it is rebuilt."""
    from extended import playbook as PB

    head = _head(text)
    for x in ("**states the evaluation's execution, both stop and size**", "the stop k x T(d), rounded half up to whole ticks",
              "the unrounded k x T(d) outside `lever_space.stop_caps()`", "**the carried playbook is the design tested**"):
        assert x in head, x
    assert "stop_ticks" in PB.COMPONENT_KEYS and "contracts" in PB.COMPONENT_KEYS, "today's fixed keys, named as rebuilt"


def test_v2_the_minors(text: str) -> None:
    f = _flat(text)
    lim = next(r for r in _rows(_section(text, 7)) if r[0].startswith("**the limits**"))[3]
    assert "**its added floor's form was set after P-14's early-look figures were seen**" in lim          # m-4
    assert "by a rule declared before H4 is read (E-221): W42-R2" not in f
    assert "| E-301 (2)'s reviewer exposure |" in _section(text, 2) and "written after this reading; no figure cited" in _flat(
        _section(text, 2))                                                                                  # m-6
    assert "moves no trade's expectation" in f and "moves no expectation, only" not in f                    # m-9
    s4 = _flat(_section(text, 4))
    assert "**a departure from E-221 O-4 for this search:**" in s4                                          # m-10
    assert "a flip trade never at the full allowance" not in f
    assert "the house's enforcement for Topstep's accounts" in s4 and "which are Topstep's enforcement here" not in f
    assert "**RL3's tickets work past their NY AM window**" in s4 and "skip NY PM alerts" in s4             # m-11
    s9 = _flat(_section(text, 9))
    assert "**the planted design's neighbours planted with it**" in s9                                       # m-12
    assert "deciding-size screen" not in f
    assert "seeded by S2" not in f and "seeded by S0" not in f and "`SEED-2`'s fit" in f                     # m-13
    assert "a fresh H3-D part id registered for the successor declaration" in s9
    assert "the re-read's 64 indices 16 to 79 on every 5th start" in _flat(
        _section(text, 6))                                       # Q-279: the latency probes, kept for the full family


# ------------------------------------------ the lead's ruling on the third read's V3-B1 (E-308) and its minors


def test_v3_b1_the_playbook_is_the_evaluations_execution_stop_and_size(text: str) -> None:
    """V3-B1, read under E-308 and corrected by E-313 (2), E-315 (3), (4) and E-321 (5), (6) m-9: the contracts are the
    evaluation's `TierSizedDraw` under the registered sizing at the account's state, never a fixed size and never
    `modes_rules.size`; no daily-loss-limit state; the route's three stand-aside reasons exactly; T(d) per session; the
    refusing test against the route's stops and the firm path's taken-trade log, in the three account states the build
    holds, with a state-blind mutant writer failing it."""
    from extended import s1_range as S1, survey_playbook as PBW, survey_route as SR, survey_runner as RN

    head = _head(text)
    for x in ("**the sizing the evaluation applies (E-313 (2)): the firm path's vendored `TierSizedDraw` under the "
              "registered sizing rule (`survey_runner.registered_sizing`", "through `survey_route.AccountingDraw`, at "
              "the account's state when the trade is placed**", "S3 in the evaluation, S4 when funded, S5 held at the mix",
              "the room to the floor in force (D-313; `room_cap` set in every design, E-315 (3))",
              "the scaling-plan allowance and the headroom (D-117)", "D-212's and D-272's stand-aside (`stand_aside` set "
              "in every design", "**no daily loss limit is in any draw**", "**C-1's end**, causal (E-321 (4)",
              "**the routing** is the engine's `able` routing (D-318; E-321 (5)", "**never a fixed size**",
              "a lookup the user follows by the account's state",
              "**the route's stand-aside reasons, exactly `survey_route.STAND_ASIDE`**",
              "**read per session** as `s1_range.LEVER_SESSIONS`", "`ny` for both NY AM and NY PM",
              "the playbook's stop equals the route's `survey_route.stops`",
              "**the playbook's contracts equal the firm path's taken-trade log, trade by trade**",
              "**synthetic accounts in three states -- near the floor, in a lower funded scaling tier, and at the "
              "evaluation's ceiling** (`survey_playbook.STATES`", "a mutant writer that ignores the account's state fails it",
              "the never-stand-aside and never-end writers among its mutants"):
        assert x in head, x
    for gone in ("the contracts from S3 or S4 and S5 at that day's stop", "stop and contracts equal to the route's",
                 "`extended.modes_rules.size(st, r, s, mix, schedule, kind)`", "the daily limit where one binds",
                 "with the daily limit binding"):
        assert gone not in _flat(text), gone
    # the names the text cites, against the merged code
    assert PBW.STATES == ("near_floor", "lower_tier", "eval_ceiling")
    assert callable(RN.registered_sizing) and callable(RN.check_sizing)
    assert SR.STAND_ASIDE == ("no_trail", "below_floor", "above_cap", "below_band", "above_band")
    for reason in SR.STAND_ASIDE:
        assert f"`{reason}`" in head, reason
    assert S1.LEVER_SESSIONS["ny_am"] == S1.LEVER_SESSIONS["ny_pm"] == "ny"
    assert "a reading of E-305 (5) B-3 under the lead's ruling E-308" in _flat(text.replace("**", ""))


def test_v3_the_minors_n1_to_n5(text: str) -> None:
    f = _flat(text)
    s4 = _flat(_section(text, 4))
    row = next(r for r in _rows(_section(text, 4)) if r[0].startswith("no entry before 07:35:00 CT"))[1]
    for p in NEWS_CALENDARS:                                                                                 # n-1
        assert f"`{p}`" in row, p
    assert "the five files `features.load_calendars` reads" in row
    assert "the firm is busy, one position or working order at a time across the firm" in s4               # n-2
    assert "an account is busy" not in f
    head = _head(text)
    for x in ("**its size:** 4096 points", "**its seed the unit tests' role**", "32 of those points run end to end "
              "through `survey_route.route_simulate`", "**the accepted residual:**", "a stall, never a wrong result"):  # n-3
        assert x in head, x
    s9 = _flat(_section(text, 9))
    assert "**equal to it in expectation**" in s9 and "within the plateau's tolerance" not in s9            # n-4
    s7 = _flat(_section(text, 7))
    assert ("**and `survey.choose_finalists` refuses a candidate whose plateau neighbour is refused by the book or fails "
            "a gate**") in s7 and "**and the power gate models it**" in s7                                   # n-5
    assert "a candidate refused when a plateau neighbour fails a gate" in s9


# ------------------------------------------ Q-234's fills (E-313, E-315, E-317, E-321, E-322, E-323, E-324): the text
# ------------------------------------------ declares what the merged build runs


def test_q234_fills_name_the_merged_build(text: str) -> None:
    """The fills of the build before the pin, each against the merged code it names: S5 held; A10 and A12 on the lever
    path and never crossed; A3, A18 and A15 as ruled; the causal out-of-room end; the inert plateau neighbours; the
    lifted joint cap; the runner's other readings; the seed module."""
    from extended import plateau as PL, survey as SV, survey_parts as SP, survey_replay as SRP
    from extended import survey_runner as RN, survey_seeds as SVS

    rows = {r[0]: r for r in _rows(_section(text, 3)) if re.fullmatch(r"[TSA]\d+b?", r[0])}
    s1, s3, s7, s12 = (_flat(_section(text, n)) for n in (1, 3, 7, 12))
    head = _head(text)
    # S5 held at the mix (E-315 (2)), its MNQ level dropped; the code holds it and the runner refuses another cell
    assert rows["S5"][3].startswith("searched in the table, **held at `mixed` in this search** (E-315 (2))")
    assert "`mixed` only, its `MNQ` level dropped" in rows["S5"][4]
    assert SP.HELD["S5"] == RN.HELD_CELLS["S5"] == "mixed"
    assert "T7, A1, A2 and S5 held, at `off`, `steady`, `steady` and `mixed`, `survey_parts.HELD`" in head
    # S9: the evaluation's sizing, never modes_rules.size (E-313 (2), E-315 (5))
    assert "`TierSizedDraw` under the registered sizing rule" in rows["S9"][4] and "modes_rules" not in rows["S9"][4]
    # A10 and A12 through the lever path, never crossed, the cross refused by the space (E-315 (1), (6); E-317 (3))
    assert "`extended.levers_path.simulate_lockstep_path`" in rows["A10"][4] and "only with A12 at zero" in rows["A10"][4]
    assert "`survey_replay.levers_of`" in rows["A12"][4] and "only with A10 at `replace`" in rows["A12"][4]
    assert SRP.HOUSE == {"replace": "off", "house_stop": "stop", "house_zero": "zero"}
    for x in ("and **A10 with A12** (`survey_parts.uncrossed`, E-315 (6), E-317 (3)", "**A10 and A12 on the lever path** "
              "(E-315 (1))", "**Its identity, refusing, before any use:** with every lever off, the replay equals "
              "`three_way_baseline.replay` path for path", "**The crosses of RD-03's levers** (E-317)",
              "**an inventory or pricing dimension is passed as the vendored path's own argument, never as a `Levers` "
              "field** (E-317 (2))", "**Two crosses stay refused by the space** (E-317 (3))", "(E-321 (6) m-6)"):
        assert x in s3, x
    assert SP.uncrossed({"A10": "house_stop", "A12": 1}) and SP.uncrossed({"A10": "replace", "A12": 1}) is None
    assert SP.uncrossed({"A10": "house_zero", "A12": 0}) is None
    assert RN.A8_STOP_BUYING == {"on": False, "off": True} and "`on` (keep buying while a pass waits) as `False`" in rows["A8"][4]
    # A3 as E-321 (2) rules it; A18 active under A5 `standard` only (E-321 (3), E-322 (4)); A15's `able` (E-321 (5))
    for x in ("`one` is one chain trade per account per trading day", "`all` applies no stop",
              "`cap` stops at the evaluation's consistency allowance (D-313) only", "parked for a later family's adapter"):
        assert x in rows["A3"][4], x
    assert RN.A3_RULES == ("one", "all", "cap")
    assert "**active only when A5 is `standard`** (E-321 (3), E-322 (4))" in rows["A18"][4]
    assert SP.CONDITIONAL == {"A18": ("A5", "standard")}
    assert "**the routing that runs is D-318's `able`** (E-321 (5)" in rows["A15"][4] and "**held until wired**" in rows["A15"][3]
    assert "D-318's `able`" in RN.HELD_TEXT["A15"]
    # the causal out-of-room end (E-321 (4); E-323 (4) m2-2, m2-3)
    for x in ("**The end is causal** (E-321 (4); E-323 (4) m2-2, m2-3)", "**the least stop the arm's own declared rule "
              "can ever issue**", "`survey_runner.causal_min_rpc`", "`survey_runner.arm_min_rpc`",
              "**The same causal rule for every arm, the baselines included** (m2-3, E-325 (2), E-329 (5)): P-15, "
              "P-16 and the naive coin each read their least stop from their own declared rule",
              "`survey_runner.ARM_STOP_RULES`, `survey_runner.arm_stops`", "**the search years' stop-column check**",
              "`identity/stop_column_check.py`", "**The threshold is required on every survey path** (m2-2)",
              "`survey_replay.VENDORED_D318`"):
        assert x in s3, x
    assert "are refused (`arm_min_rpc`) until their stop sources are declared" not in s3
    # the merged reading call reads all four baselines' stops, each from its own declared rule (E-325 (2))
    assert set(RN.ARM_STOP_RULES) == set(SV.BASELINES) == {"naive_coin", "p14", "p15", "p16"}
    with pytest.raises(RN.RunnerRefused):
        RN.arm_min_rpc("design", RN.micro_tick_value())       # an arm with no declared rule refuses
    assert hasattr(SRP, "VENDORED_D318") and callable(SRP.causal_offered)
    # the inert plateau neighbours (E-323 (4) m2-4, E-324 (2)): beside the verdict, counted toward nothing
    assert ("**an inert neighbour counts for nothing** (E-323 (4) m2-4, E-324 (2))" in s7
            and "never counted toward the minimum neighbours, the per-lever minimum or the share" in s7)
    assert "inert" in PL.PlateauVerdict.__dataclass_fields__ and callable(SV.same_journey)
    # the lifted joint cap in every design; the baselines keep theirs (RD-03 2.2; E-321 (6) m-1)
    assert "**Beside the R schedule, one more difference, declared: the joint account cap**" in s1
    assert "`max_total_accounts` None" in s1 and "max_total_accounts None" in RN.JOINT_CAP
    # the runner's other readings (E-321 (7))
    assert "**The runner's other readings, ruled** (E-321 (7)" in s3 and RN.PROTOCOL_PARAMS == {"need_aware_exits": True}
    assert "`route_able` on" in rows["A15"][4] and "21 sessions" in rows["A11"][4]
    from extended import modes_terms as M
    assert int(M.declared("month")) == 21 == RN.month_sessions()
    # the seed module (E-313 (1)): the block in `survey_seeds`, in section 12's order, nowhere in H3's frozen file
    assert "`extended/survey_seeds.py`" in s12 and "The build adds this block to `extended/three_way_seeds.py`" not in s12
    assert tuple(SVS.ROLES.values()) == F13_BLOCK, "the seed module holds section 12's block in its order"
    assert "8. **this search's seed block** in its own module, `extended/survey_seeds.py`" in head
    # every new module of the build on the deciding-files line
    from extended import reader as R
    files = set(R._deciding_files(text))
    for f in ("extended/survey_seeds.py", "extended/survey_replay.py", "extended/survey_runner.py",
              "extended/survey_playbook.py", "extended/survey_screen.py", "extended/survey_reading.py",
              "extended/stop_columns.py"):
        assert f in files, f


# ------------------------------------------ E-325: the fix round of the fills' red-team read
# ------------------------------------------ (`docs/reviews/F13_DRAFT_REDTEAM_2026-12-01.md`), each tied to the code


def _head_items(t: str) -> dict[int, str]:
    """The head list of the build before the pin, item number -> its flattened text."""
    head = t[:t.index("\n## 0. ")]
    i = head.index("- **The build before the pin**")
    j = head.index("\n  The survey-spec block's", i)
    parts = re.split(r"\n  (\d+)\. ", head[i:j])
    return {int(parts[k]): _flat(parts[k + 1]) for k in range(1, len(parts) - 1, 2)}


def test_e325_b1_the_unsteppable_lever_and_the_unreadable_candidate(text: str) -> None:
    """E-325 (3), remedy (a): section 7 declares the unsteppable lever, the unreadable refusal and the inert reading's
    consequence, as `plateau.lever_reads` counts them; section 9's gate runs the plateau function as built; the six
    classes' refusing test exists on the survey's own space."""
    from extended import plateau as PL, survey as SV

    s7, s9 = _flat(_section(text, 7)), _flat(_section(text, 9))
    for x in ("**the inert reading and its consequence** (E-325 (3))", "**a lever unsteppable for the candidate asks "
              "no reads** (E-325 (3), remedy (a) of the red team's B-1", "**every step from it outside its range or "
              "refused by the space, or every neighbour it reaches inert**", "`PlateauVerdict.unsteppable`",
              "`unsteppable_why`", "`plateau.ALL_REFUSED` or `plateau.ALL_INERT`", "`plateau.lever_reads`",
              "**a candidate with no steppable lever holding the per-lever minimum is refused as unreadable** "
              "(`plateau.UNREADABLE`), never carried", "`tests/test_plateau_classes.py`",
              "its heavy check waits for it (E-325 (4))"):
        assert x in s7, x
    for cls in ("an RL3 NY AM component (`first`)", "P-14 NY AM with `first` off 30 (T1)", "a single-component design",
                "A12 above zero (A10 and A4)", "A10 at `house_stop` or `house_zero` (A12)", "A4 at `naf` (A12)"):
        assert cls in s7, cls
    assert "**The plateau stage is the plateau function as built** (E-325 (3)): `plateau.check` itself runs" in s9
    assert "single-component designs (NY AM alone) are among the plants, as is RL3's probe cell" in s9   # Q-279
    assert "a candidate refused when a plateau neighbour fails a gate" in s9                    # n-5 kept
    # the code the text names
    assert callable(PL.lever_reads)
    assert {"unsteppable", "unsteppable_why"} <= set(PL.PlateauVerdict.__dataclass_fields__)
    assert PL.UNREADABLE == "unreadable" and PL.ALL_REFUSED != PL.ALL_INERT
    assert (ROOT / "tests" / "test_plateau_classes.py").is_file()
    assert '"unsteppable": dict(v.unsteppable_why)' in inspect.getsource(SV.choose_finalists)
    assert "9. **the power gate's whole-pipeline simulation** (section 9), running the plateau function as built" in \
        _head(text)


def test_e325_2_b_i3_the_head_statuses_and_item_3s_reading_call(text: str) -> None:
    """E-325 (2): B-I3 an identity at `VENDORED_D318`; every head item carries a done or owed status; item 3 names the
    owed reading call with its company; item 6 done as `s1_range.PINNED_SHA256`."""
    from extended import s1_range as S1R, survey_replay as SRP, survey_runner as RN

    s1 = _flat(_section(text, 1))
    assert ("**B-I3 is an identity** (E-325 (2)): it reproduces H4's per-unit readings as H4 ran them, at the vendored "
            "out-of-room threshold named `survey_replay.VENDORED_D318`") in s1
    assert "every survey reading, of a design or a baseline, runs at the causal threshold" in s1
    assert isinstance(SRP.VENDORED_D318, str)
    items = _head_items(text)
    assert sorted(items) == list(range(1, 16))                   # Q-247: item 13; Q-279: items 14 and 15
    for n in (14, 15):
        assert "**status: owed**" in items[n], n
    for n, body in items.items():
        assert "**status: done**" in body or "**status: owed**" in body or "**status: the count done**" in body, n
    for n in (9, 10):
        assert "**status: owed**" in items[n], n
    assert "**but for the identities B-I1 to B-I3, owed** with item 3's reading call" in items[2]
    for x in ("**the survey's reading call `DesignRunner.__call__` with it**", "`survey_reading.full_output`",
              "**the other baselines' stop sources with it**", "**the search years' stop-column check built**",
              "`identity/stop_column_check.py`, heavy, not run", "still owed beside it: items 9 and 10 and BEA's "
              "calendar (item 7; Q-234a)"):
        assert x in items[3], x
    assert "**but for the survey's reading call `DesignRunner.__call__`, owed**" not in items[3]
    # the reading call is built (E-329 (5)): `__call__` reads every arm through the reading module, no longer refusing
    src = inspect.getsource(RN.DesignRunner.__call__)
    assert "RD.full_output(" in src and "RunnerRefused" not in src
    for cap in ("table_keys", "design_run", "baseline_arms"):
        assert callable(getattr(RN.DesignRunner, cap)), cap
    assert "`s1_range.PINNED_SHA256`" in items[6] and "**status: done**" in items[6] and "still to" not in items[6]
    assert len(S1R.PINNED_SHA256) == 64
    assert "**BEA's calendar owed** (Q-234a)" in items[7]


def test_e325_3_the_minors_m1_to_m4(text: str) -> None:
    """E-325 (3) m-1 to m-4: the deciding-size close named (and raised by `survey.promote`); the gatekeeper note's edit
    record; the seed search's known hits; the joint cap's direction and its bound."""
    from extended import survey as SV, wave42_r2 as R2

    s1, s6, s12, s16 = (_flat(_section(text, n)) for n in (1, 6, 12, 16))
    assert ("**closes the search by `every-design-failed-a-gate` at the deciding size** (E-325 (3) m-1; "
            "`survey.promote` raises it") in s6
    assert "every promoted cell is refused by the book or a" in inspect.getsource(SV.promote)
    note = _lf(ROOT / "docs" / "reviews" / "F-13_GATEKEEPER_2026-11-29.md").rstrip("\n").splitlines()
    assert note[-1].startswith("*Edit record (E-325 (2), (3) m-2): on wt/wt-fs1 at `fb654d6`")
    assert "role names" in note[-1]
    assert "**The known hits since that dated search, each a declared use** (E-325 (3) m-3)" in s12
    for h in ("`94f4d40`", "`f905a50`", "`fb654d6`"):
        assert h in s12, h
    for h in ("94f4d40", "f905a50", "fb654d6"):
        assert _git("cat-file", "-t", h, check=False).stdout.strip() == "commit", h
    assert "**Unlike the R schedule's, this difference can favour the designs** (E-325 (3) m-4)" in s1
    assert "**What bounds it is W42-R2's workload limit `accounts_max_p90`**" in s1
    assert "accounts_max_p90" in {lim.name for lim in R2.LIMITS}
    assert "the fills' fix round:" in s16 and "E-325 (2), (3) (2026-12-01)" in s16


# ------------------------------------------ E-329 (5), (6): the draft brought to the merged screen and reading call
# ------------------------------------------ (`docs/reviews/Q223_Q234_BUILD_REDTEAM_2026-12-01.md`'s minors)


def _bad_view(failing: tuple[str, ...]) -> dict:
    """A gate view (two starts by two seed indices) failing exactly the keys named, every other key passing."""
    import numpy as np

    from extended import survey_parts as SP

    ok = {"supply": 1.0, "unresolved_share": 0.0, "stop_band": 0.0, "pair_share": 0.0, "realised_risk": 1.0,
          "realised_booked": 10.0}
    bad = {"supply": 0.0, "unresolved_share": 1.0, "stop_band": 1.0, "pair_share": 1.0,
           "realised_risk": 0.5, "realised_booked": 10.0}
    return {k: np.full((2, 2), bad[k] if k in failing else ok[k]) for k in SP.GATE_KEYS}


def test_e329_m10_the_gate_order_the_text_states_is_the_codes(text: str) -> None:
    """m-10: section 6 and the block's keys state the order `survey_parts.make_gate` applies -- the table keys first,
    in `TABLE_KEYS`' order, then `realised_risk` -- and the gate itself gives the earlier key's reason on a design
    failing two (so a text or a gate with `realised_risk` third fails here); section 7's plateau gates its neighbours'
    tables first, as `survey.plateau_step` does."""
    from extended import survey as SV, survey_parts as SP

    s = _spec(text)
    order = list(SP.TABLE_KEYS + SP.PATH_KEYS)
    assert s["parts"]["gate"]["keys"] == order and set(order) == set(SP.GATE_KEYS)
    assert SP.PATH_KEYS == ("realised_risk", "realised_booked")
    s6 = _flat(_section(text, 6))
    for x in ("**in the order the code applies them** (the red team's m-10", "first **the table keys**",
              "(`survey_parts.TABLE_KEYS`, in this order)", "then **the path key**, realised risk (D-212, D-308; "
              "`survey_parts.PATH_KEYS`)", "a design failing both a table key and realised risk is recorded under the "
              "table key"):
        assert x in s6, x
    # the text names the table keys in TABLE_KEYS' order: supply, resolution, the stop band, the pair cap; then risk
    i = s6.index("first **the table keys**")
    pos = [s6.index(w, i) for w in ("supply (trades per session", "resolution (the unresolved share",
                                    "the stop band (section 4)", "the pair rule's cap (section 5)",
                                    "realised risk (D-212, D-308")]
    assert pos == sorted(pos), pos
    g = SP.make_gate(pair_cap=0.05)
    for a, b in zip(order, order[1:]):
        assert g(_bad_view((a, b))).startswith(a), (a, b)
    for k in SP.TABLE_KEYS:                                     # a table key before the path key, whatever the pair
        assert g(_bad_view((k, "realised_risk"))).startswith(k), k
        assert g.table({t: v[:1] for t, v in _bad_view((k,)).items() if t in SP.TABLE_KEYS}).startswith(k), k
    assert g(_bad_view(("realised_risk",))).startswith("realised_risk")
    s7 = _flat(_section(text, 7))
    assert ("**every admitted neighbour's table gated first**, in `plateau.neighbours`' order and before any "
            "neighbour's campaign (`survey.plateau_gate_first`") in s7
    src = inspect.getsource(SV.plateau_step)
    assert src.index("plateau_gate_first(") < src.index("PL.check(")


def test_e329_the_table_gate_and_its_recorded_differences(text: str) -> None:
    """m-1 (a reading: the three differences stated), m-3 (a run with no table hash refuses, as the text says), item
    12 on the head list, the heavy real-bar checks named before the first screen read (sections 12 and 14), m-4 and
    m-5 (the two seed doors and the identities' own role)."""
    from extended import survey as SV, survey_screen as SCR, survey_seeds as SVS

    s6, s12, s14 = (_flat(_section(text, n)) for n in (6, 12, 14))
    for x in ("**The table gate before the campaign** (Q-223's exact-bound screen, `extended/survey_screen.py`",
              "a value exactly at its line is never dropped", "(S-I1; a run that reports no table sha256 refuses, "
              "`survey._check_table`, the red team's m-3)", "**Where the saved record differs from the full gate's** "
              "(the red team's m-1", "(a) the full path checks the user's book before the gate",
              "(b) a design whose table has no trade at all", "this file's rule, the screen's, governs",
              "(`survey.check_horizons`, the red team's m-8)",
              "(c) a plateau neighbour before the first neighbour whose table is refused is stood in"):
        assert x in s6, x
    assert "reports no sha256" in inspect.getsource(SV._check_table)
    assert "check_horizons(ctx, out, sl)" in inspect.getsource(SV._check_output)           # m-8 on every run
    assert "(a) **the book comes first in the full path**" in SCR.__doc__ and "(c) **plateau stand-ins**" in SCR.__doc__
    items = _head_items(text)
    assert items[12].startswith("**the exact-bound screen** (Q-223") and "**status: done** (E-329 (5))" in items[12]
    assert "`identity/screen_identity.py`" in items[12] and "built and not run: heavy" in items[12]
    for f in ("identity/screen_identity.py", "identity/stop_column_check.py"):
        assert (ROOT / f).is_file(), f
        body = (ROOT / f).read_text(encoding="utf-8")
        assert "SVS.identity_coin()" in body and "heavy" in body.lower(), f
        assert f"`{f}`" in s12 and f"`{f}`" in s14, f
    for x in ("**The heavy checks before the first screen read** (E-329 (5), (6))", "**the screen's identity**",
              "**the stop-column check**", "the red team's m-11, read and recorded", "**Two doors, each checked**",
              "`survey_reading.World.coin`", "`survey_seeds.identity_coin`, part SV-I"):
        assert x in s12, x
    assert SVS.ROLE_USE[SVS.IDENTITY_ROLE][1] == frozenset({"SV-I"}) and SVS.identity_coin()[1] == SVS.PARTS["SV-I"]
    assert "the list's items 1 to 15" in s14
    s16 = _flat(_section(text, 16))
    assert "the reading call's round:" in s16 and "E-329 (5), (6)" in s16


def test_e329_items_9_and_10_owed_with_their_owners(text: str) -> None:
    """The head's items 9 and 10: the merged code builds neither, so each stays owed and names who builds it -- H3-D's
    declaration for the power gate (section 9), Q-198 for the m-8 experiment (section 5)."""
    items = _head_items(text)
    assert "**status: owed** (E-324 (3)): the merged code does not build it" in items[9]
    assert "it is H3-D's, built under H3-D's declaration" in items[9] and "E-326 (2)" in items[9]
    assert "**status: owed** (E-324 (3)): the merged code does not build it" in items[10]
    assert "Q-198 (E-255)" in items[10]
    # the row stays on record: in the queue, or in its archive once closed (E-384's master reset closed Q-198)
    queue = "".join((ROOT / f).read_text(encoding="utf-8") for f in ("TASK_QUEUE.md", "docs/archive/TASK_QUEUE_ARCHIVE.md"))
    assert re.search(r"^\| Q-198 \| The sizing experiment", queue, re.M), "Q-198 is the m-8 experiment's row"


def test_e329_the_scripts_the_reading_call_loads_by_path_are_on_the_line(text: str) -> None:
    """The deciding-files line holds every script a listed `extended` module loads by path
    (`spec_from_file_location(..., root / "scripts" / "<name>.py")`) and the closure of every `extended` module that
    script imports -- the static closure check cannot see a load by path (`survey_reading.load_world` loads H4's
    runner); and the flags file `load_world` reads by path. A line without H4's runner, or without a module of its
    closure, fails the check (its positive controls)."""
    from extended import reader as R, survey as SV, survey_reading as RD

    def problems(files: set[str]) -> list[str]:
        out = []
        for f in sorted(files):
            if not (f.startswith("extended/") and f.endswith(".py") and (ROOT / f).is_file()):
                continue
            body = (ROOT / f).read_text(encoding="utf-8")
            for script in sorted(set(re.findall(r'"scripts"\s*/\s*"(\w+\.py)"', body))):
                rel = f"scripts/{script}"
                if rel not in files:
                    out.append(f"{f} loads {rel} by path")
                    continue
                mods = set(re.findall(r"from extended import (\w+)", (ROOT / rel).read_text(encoding="utf-8")))
                for mod in sorted(mods):
                    if not (ROOT / "extended" / f"{mod}.py").is_file():
                        continue                                   # a name of the package (ROOT, RESULTS_DIR, ...)
                    for src in SV.closure_files(f"extended.{mod}").values():
                        dep = Path(src).resolve().relative_to(ROOT.resolve()).as_posix()
                        if dep not in files:
                            out.append(f"{rel} imports {dep}")
        return out

    files = set(R._deciding_files(text))
    assert problems(files) == []
    assert "scripts/h4_rebaseline.py" in files and "results/h2_overnight_flags.csv" in files
    assert '"scripts" / "h4_rebaseline.py"' in (ROOT / "extended" / "survey_reading.py").read_text(encoding="utf-8")
    assert '"h2_overnight_flags.csv"' in inspect.getsource(RD.load_world)
    assert problems(files - {"scripts/h4_rebaseline.py"}), "the check finds a missing script"
    assert problems(files - {"extended/procmem.py"}), "the check finds a missing module of the script's closure"


def test_q246_the_plateau_steps_continuous_and_integer_levers_only(text: str) -> None:
    """Q-246 (E-339 (2)): section 7's plateau rule reads the categoricals beside, its exact law at the tested k
    (`survey_parts.k_stepped` on the loaded space, the same narrowed space as `test_k_max_is_the_loaded_spaces`), the
    block's rule names the mode, and section 6 keeps the beside readings out of the ranking and the order rule."""
    from extended import lever_space as LS, plateau as PL, search_space as SS, survey_parts as SP

    s6, s7, spec = _flat(_section(text, 6)), _flat(_section(text, 7)), _spec(text)
    rule = spec["plateau"]["rule"]
    assert rule["categoricals"] == PL.BESIDE and "plateau.critical_value(0.05, 6, 16)" in rule["tolerance_se"]
    assert "(read beside)" in rule["steps"]
    PL.PlateauRule(steps={"x": 1.0}, radius=1, tolerance_se=1.0, margin=0.0, side="worse", min_share=1.0,
                   min_neighbours=1, min_per_lever=1, categoricals=rule["categoricals"])   # the code takes the word
    for x in ("**it steps the grid's searched levers only**", "`plateau.critical_value(0.05, 6, 16)`",
              "**k = 6**", "three levers, two each, 3 x 2 = 6",
              "**a categorical or on/off lever is read and reported beside, never a refusal**",
              "**after the verdict is fixed**", "`PlateauVerdict.beside`", "**never counted**",
              "**never a refusal of the candidate**", "**kept out of the finalist order rule**",
              "**what it costs:** a history peak lying wholly along the schedule is no longer tested by any plateau",
              "accepted when every tested neighbour read holds",
              "no neighbour that could be read is excused", "the held-out test, not the plateau, bounds the verdict"):
        assert x in s7, x
    assert "no safeguard is weakened" not in s7 and "every active lever stepped" not in s7          # m-1
    assert "plateau.critical_value(0.05, 75, 64)" not in s7 and "plateau.critical_value(0.05, 75, 16)" not in s7
    assert "plateau.critical_value(0.05, 6, 64)" not in s7                    # Q-247 item 2: never the 64
    assert "plateau.critical_value(0.05, 44, 16)" not in s7                   # Q-279: the grid's k, not the space's
    assert "**and never on a plateau reading**" in s6
    assert "The plateau's categorical cells read beside (section 7, Q-246) are never in it" in s6
    # the tested k on the loaded space of texts 1 and 2 (S1's slot dimensions added where this tree lacks its
    # git-ignored file): a statement about the space and the build's constant, kept; text 3's plateau steps the grid
    sources = {"evening": ("p14",), "asia": ("p14",), "london": ("p14",), "ny_am": ("p14", "rl3"), "ny_pm": ("p14",)}
    sp = SS.from_lever_space(slots={k: 1 for k in sources})
    has_s1 = {d.name.split(".")[0] for d in sp.dims if d.name.endswith(".S1")}
    built = SP._narrow(sp, {k: list(v) for k, v in sources.items()}, SP.HELD, ["S2"])
    assert "S1" in LS.LEVERS
    assert SP.k_stepped(built) + 2 * len(set(sources) - has_s1) == SP.K_STEPPED_DECLARED == 44


def test_q246_the_realised_risk_gate_on_the_pooled_share_start_clustered(text: str) -> None:
    """The red team's B-1, the lead's remedy (a): the gate pools the reading's booked trades and refuses below the edge
    less z start-clustered standard errors; the text states the statistic, the level and why, what the tests hold,
    the fewest starts (m-5) and what the error does not cover (m-1); the share-of-starts line is gone."""
    from scipy.stats import norm

    from extended import survey_parts as SP

    s4, s6 = _flat(_section(text, 4)), _flat(_section(text, 6))
    for x in ("**by the reading's pooled share, start-clustered**",
              "**the pooled share falls below 90 % less `survey_parts.REALISED_Z` start-clustered standard errors**",
              "one-sided at the level `survey_parts.REALISED_ALPHA` declared before any reading"):
        assert x in s4, x
    for x in ("**refused by the reading's pooled share, start-clustered**",
              "**whose rate at the contract's edge moved with the trades a start books**",
              "`realised_risk`", "`realised_booked`", "`survey_parts.realised_start_counts`",
              "**clusters its standard error at the start**", "`survey_parts.realised_pooled`",
              "**the start is the cluster**", "**The gate refuses when P < 0.90 - z x se**",
              f"the level `survey_parts.REALISED_ALPHA` = {SP.REALISED_ALPHA}, declared before any reading**",
              "**why this level**", "**The level is checked, not assumed**", "`survey_parts.REALISED_SIM_SEED`",
              "**and flat across the trades a start books (9, 10, 16, 32 and 160) and the start counts (103 to 1034)**",
              "kills the share-of-starts rule (at 10 trades a start and 0.80 it passes, the gate refuses)",
              "`survey_parts.REALISED_STARTS_MIN`", "(`survey.gate_check`; the red team's m-5)",
              "`scripts/f13_realised_line.py`", "`tests/test_realised_gate.py`",
              "**What the standard error does not cover** (the red team's m-1, disclosed, not fixed)",
              "it is conditional on the history", "so it bounds coin luck"):
        assert x in s6, x
    for gone in ("REALISED_START_LINE", "start_realised_share", "realised_q_star", "REALISED_UNIT"):
        assert gone not in text, gone
    assert "**refused by the share of starts**" not in s6 and "share of units" not in s4 + s6
    assert SP.REALISED_Z == float(norm.ppf(1.0 - SP.REALISED_ALPHA)) and SP.REALISED_ALPHA == 0.05
    assert SP.REALISED_STARTS_MIN == 103 and SP.REALISED_SIM_SEED == 246
    assert (ROOT / "scripts" / "f13_realised_line.py").is_file()


def test_q246_the_red_teams_minors_m2_to_m4_are_stated(text: str) -> None:
    """m-2: a Topstep run refuses until BEA is declared and the pin's row lands it (head item 7, section 14); m-3 and
    m-4: entries at the fill bar's open, the stress arms counted where read, the real path not and why (section 4);
    section 1's line note names the fix round's modules; section 16's row names the review."""
    s1, s4, s14, s16 = (_flat(_section(text, n)) for n in (1, 4, 14, 16))
    items = _head_items(text)
    for x in ("**until then a Topstep run refuses**", "`survey.check_bea_declared` in `survey.run_survey`",
              "**the pin's row must land BEA** (section 14 step 2)"):
        assert x in items[7], x
    assert "**The pin's row lands BEA's derived calendar** (the head's item 7; the red team's m-2)" in s14
    for x in ("**each entry at its fill bar's open**", "**and on the stress arms** `worse_1` and `missed_0.1`",
              "`survey_reading.stress_news` and `survey.news_check_arms`", "**not on the real path**",
              "never the user's evaluated journey", "(`survey.check_bea_declared`; the red team's m-2"):
        assert x in s4, x
    assert "`extended/survey_runner.py` and `extended/survey_screen.py`, each on the line" in s1
    assert "the realised-risk gate on the reading's pooled share, start-clustered" in s16
    assert "`docs/reviews/Q246_REDTEAM_2026-12-03.md`" in s16
    assert (ROOT / "docs" / "reviews" / "Q246_REDTEAM_2026-12-03.md").is_file()


def test_q246_p2_8_and_the_fix_checks_minors(text: str) -> None:
    """P2-8 (wording); the fix check's m-1 (above), m-2, m-4 and m-5; the section 16 row."""
    s6, s12, s14, s16 = (_flat(_section(text, n)) for n in (6, 12, 14, 16))
    assert "**What the grid maps** (P2-8 of the external audit, E-340 (2), carried to the grid)" in s6       # Q-279
    assert "is unknown, not judged poor" in s6
    assert ("(E-331 (1) set screen 16 indices, stride 8, inside E-326 (3)'s band, the lead's; text 3 proposes "
            "stride 10, the band's coarsest, from cost alone") in s6                                         # m-4
    assert "Q-234's brief under E-329 (6)" not in s6
    assert "**A heavy check's verdict counts only while its cover is unchanged** (E-104's positional token rule" in s12
    assert "`identity_tokens.held`" in s12 and "`identity_cover.BASE`" in s12                                   # m-2
    assert "each held by its token over its cover from the token's commit to the go row's runner commit" in s14
    items = _head_items(text)
    assert "**the finalists' search-year stress reading owed**" in items[5] and "**status: done**" in items[5]  # m-5
    assert "the scoring fixes and the pin round's prepared items" in s16


def _landing_family_files() -> set[str]:
    """Q-297b fix round 1: the deciding files of the family that landed BEA's derived calendar (F-16, the combined
    survey: its draft or its pinned family file), read from its own line."""
    from extended import reader as R

    out: set[str] = set()
    for p in sorted((ROOT / "prereg").glob("*combined_survey.md")):
        out |= set(R._deciding_files(p.read_text(encoding="utf-8")))
    assert out, "no combined survey declaration found"
    return out


def test_q246_beas_calendar_prepared_and_landing_with_the_pin(text: str) -> None:
    from extended import survey_parts as SP

    items = _head_items(text)
    for x in ("**BEA's calendar owed** (Q-234a)", "`scripts/bea_gdp_derive.py`", "`tests/test_bea_gdp_derive.py`",
              "**the derived file lands with the pin's row**", "`BEA_LANDED`", "`survey_parts.BEA_DECLARED`",
              "**and the count wired into the reading**", "`survey.news_check`", "`survey_reading.news_log`",
              "**Until the pin's row the floor reads BLS and FOMC**", "so once declared a BEA minute is never silently "
              "passed"):
        assert x in items[7], x
    assert "count's call is owed" not in text and "called by no runner" not in text
    s4 = _flat(_section(text, 4))
    assert "**applied to every path of every design read** (Q-246, the lead's follow-up" in s4
    src = (ROOT / "extended" / "survey.py").read_text(encoding="utf-8")
    assert "news_check(ctx, out)" in src and SP.BEA_DECLARED == (ROOT / SP.BEA_CALENDAR).is_file()
    assert SP.BEA_CALENDAR == "config/calendar_bea_gdp.csv"
    src = (ROOT / "tests" / "test_survey_news.py").read_text(encoding="utf-8")
    assert re.search(r"^BEA_LANDED = (True|False)$", src, re.M)
    landed = (ROOT / SP.BEA_CALENDAR).is_file()
    from extended import reader as R
    # Q-297b fix round 1 (the lead's ruling on the red team's m-5): the derived calendar landed with F-16's build (the
    # combined survey), not with this shelved family's pin (E-384 (1)); the guard follows the file to the line of the
    # family that landed it -- landed, it is on that line (and this one is unchanged); not landed, on neither
    assert (SP.BEA_CALENDAR in set(R._deciding_files(text)) | _landing_family_files()) == landed


def test_q246_the_fast_evaluators_option_is_stated_not_adopted(text: str) -> None:
    """The option's module list is `survey_fast`'s closure beyond the line, exactly; none of it is on the line; the
    runner part names no evaluator (the replay runs); the screen's audit spec is the one E-336 (1) proposed."""
    from extended import reader as R, survey as SV, topstep_seeds as TS

    s1, spec = _flat(_section(text, 1)), _spec(text)
    files = set(R._deciding_files(text))
    clo = {Path(p).resolve().relative_to(ROOT.resolve()).as_posix()
           for p in SV.closure_files("extended.survey_fast").values()}
    beyond = sorted(clo - files)
    i = s1.index("**An option, not adopted (Q-246; E-336 (1)): the fast evaluator.**")
    j = s1.index("**This text does not adopt it:**", i)
    named = sorted(set(re.findall(r"`(extended/\w+\.py)`", s1[i:j])))
    assert named == beyond and not set(named) & files, (named, beyond)
    assert "evaluator" not in spec["parts"]["runner"]["params"] and "audit_spec" not in spec["parts"]["runner"]["params"]
    sp = TS.AUDIT_SPECS["f13_screen"]
    assert (sp.role, sp.part, sp.share, sp.min_lanes, sp.tests_only) == ("q237_audit", TS.AUDIT_PART, 0.125, 1, False)
    assert '`"evaluator": "fast", "audit_spec": "f13_screen"`' in s1 and "role `q237_audit`" in s1


# ------------------------------------------------------------------------------------------------ Q-246: the pin round


#: m-3 of the fix check: a literal `results/...` or `config/...` path (a string, or `"results" / "<x>"` joined) in a
#: listed module or script; Q-247 item 7 (the Q-246 fix check's f-3): an f-string path (`flit`, braces and all, so a hit
#: is listed beside by its own text) and a `tests/`-rooted path, in each form
_DATA_PATH = re.compile(r'''(?x)
    \b(?:[rR]?[fF]|[fF][rR])["'](?P<flit>(?:results|config|tests)/(?:\{[^{}]*\}|[^"'\s{}])+)["']
  | ["'](?P<lit>(?:results|config|tests)/[^"'\s{}]+)["']
  | ["'](?P<head>results|config|tests)["']\s*/\s*["'](?P<tail>[^"'{}]+)["']
  | ["'](?P<nhead>results|config|tests)["']\s*/\s*
      (?P<ntail>(?:[rR]?[fF]|[fF][rR])["'][^"']*["'] | (?![rRbBuU]{0,2}["'])[A-Za-z_][\w.]*)
  | \b(?P<dir>RESULTS_DIR|CONFIG_DIR)\s*/\s*["'](?P<cfg>[^"'{}]+)["']
  | \b(?P<fdir>RESULTS_DIR|CONFIG_DIR)\s*/\s*(?:[rR]?[fF]|[fF][rR])["'](?P<fcfg>[^"']*)["']''')
#: a path expression building on the vendored tree (`VENDOR_STAGE2`, propedge's `CONFIG_DIR`, or `"vendor" / "stage2"`)
_VENDOR_BASE = re.compile(r'''VENDOR_STAGE2|\bCONFIG_DIR\b|["']vendor["']\s*/\s*["']stage2["']''')
#: by-path reads that are neither inputs on the line nor a part's data, each with why it binds nothing a reading uses
DATA_BESIDE = {
    "results/read_ledger.jsonl": "the read ledger: an append-only record the reader checks, never a reading's input",
    "results/variants.jsonl": "the variant log: written by the clean run, never a reading's input",
    "config/w42_r1_pin.json": "W42-R1's pin record, held by its sha256 in `wave42_r2.PARENT_SHA256`",
    "config/w42_r2_pin.json": "W42-R2's pin record, read at HEAD and held to the pinning commit (`survey.W42_PIN_FILE`)",
    "config/calendar_bea_gdp.csv": "BEA's derived calendar: landed with F-16's build (Q-297b fix round 1), on that "
                                   "family's line, never this shelved one's (the head's item 7; "
                                   "`tests/test_survey_news.py`'s `BEA_LANDED`)",
    # Q-243 (E-342), merged from master into Q-246's fix round: `price_levels.H4B`'s anchored name pattern, the
    # literal head of a regular expression, never opened
    "results/h4_(?P<kind>units|trades|readings)_(?:": "the licence guard's name pattern for H4-B's result files "
                                                      "(`extended/price_levels.py`, Q-243): it matches the names of "
                                                      "files the guard scans, and is no reading's input",
    # Q-188d: `price_levels.H4C`'s anchored name pattern for H4-C's collection result, likewise never opened
    r"results/h4_(?P<kind>w42)_input\.csv": "the licence guard's name pattern for H4-C's result file "
                                            "(`extended/price_levels.py`, Q-188d): it matches the name of a file the "
                                            "guard scans, and is no reading's input",
    # Q-247 item 7 (the Q-246 fix check's f-3): the widened scan's hits, f-strings and `tests/` paths
    "tests/price_level_allowlist.csv": "the licence guard's reviewed allowlist (`price_levels.ALLOWLIST_REL`, opened by "
                                       "`load_allowlist`): a review record the guard reads, no reading's input",
    "tests/price_level_pairs.csv": "the licence guard's reviewed pair list (`price_levels.PAIRS_REL`, opened by "
                                   "`load_pairs`): a review record the guard reads, no reading's input",
    "results/{Path(path).name}": "a label in the on-demand `price_levels.pair_usage` (the guard's schema lookup by "
                                 "name), never opened",
    "results/{e['name']}": "`run_clean.py`'s supply plan: the destination of a supplied file inside the clean "
                           "checkout (each named and hashed in the plan), never a reading's own path",
    # the red team's m-6 on Q-247: the widened scan's name-tail hits, each resolved and bound (the test checks the names)
    "results/W.OUTPUT_NAME": "W42-R2's values file (`wave42_r2.OUTPUT_NAME`): bound by its verified application row "
                             "(`survey.check_rows` on its raw sha256, `values_provenance_problems` on its manifest)",
    "results/W.SEARCH_CALENDAR": "Q-197's search calendar (`wave42.SEARCH_CALENDAR`, `results/search_calendar.csv`): "
                                 "in the runner part's declared data and held to `wave42.SEARCH_CALENDAR_SHA256`",
}


def _part_data_paths(text: str) -> set[str]:
    out: set[str] = set()
    for part in _spec(text)["parts"].values():
        if isinstance(part, dict) and "data" in part:
            out |= set(re.findall(r"(?:vendor/stage2/)?(?:results|config)/[\w./-]+\w", json.dumps(part["data"])))
    return out


def _vendored() -> set[str]:
    return {ln.split(None, 1)[1].strip() for ln in (ROOT / "vendor" / "MANIFEST_stage2.sha256").read_text(
        encoding="utf-8").splitlines() if ln.strip()}


def data_path_problems(files: set[str], bound: set[str], sources: dict[str, str] | None = None) -> list[str]:
    """Every by-path `results/` or `config/` read in a listed module or script (`sources`: {name: text}, default the
    line's own files) is on the line, in a part's `data` (`bound`), a vendored file under the vendor manifest, or in
    `DATA_BESIDE`. The base: a line building on the vendored tree is the vendored file; else the file that exists, at
    the root or the vendored tree -- both bound when both exist."""
    vend = _vendored()
    if sources is None:
        sources = {f: (ROOT / f).read_text(encoding="utf-8") for f in sorted(files)
                   if f.endswith(".py") and (ROOT / f).is_file()}
    out = []
    for name, body in sources.items():
        for i, ln in enumerate(body.splitlines(), 1):
            if ln.lstrip().startswith("#"):                 # a comment line reads nothing (Q-243's usage example)
                continue
            for m in _DATA_PATH.finditer(ln):
                if m.group("lit") or m.group("flit"):
                    rel = m.group("lit") or m.group("flit")
                elif m.group("head"):
                    rel = f"{m.group('head')}/{m.group('tail')}"
                elif m.group("nhead"):                      # the red team's m-6: a name or an f-string tail
                    tail = re.sub(r"""^(?:[rR]?[fF]|[fF][rR])["']|["']$""", "", m.group("ntail"))
                    rel = f"{m.group('nhead')}/{tail}"
                else:                                       # RESULTS_DIR or CONFIG_DIR, a literal or an f-string
                    d = m.group("dir") or m.group("fdir")
                    rel = f"{'results' if d == 'RESULTS_DIR' else 'config'}/{m.group('cfg') or m.group('fcfg')}"
                rel = rel.rstrip("/")

                def ok(p: str) -> bool:
                    if p in files or p in bound or p in DATA_BESIDE:
                        return True
                    if p.startswith("vendor/stage2/"):
                        q = p[len("vendor/stage2/"):]
                        return q in vend or any(v.startswith(q + "/") for v in vend)
                    return False

                vend_p = f"vendor/stage2/{rel}"
                seg = re.split(r"[,=(]", ln[:m.start()])[-1]        # this path's own expression on the line
                if _VENDOR_BASE.search(seg):
                    cands = [vend_p]
                else:
                    cands = [p for p in (rel, vend_p) if (ROOT / p).exists()] or [rel]
                bad = [p for p in cands if not ok(p)]
                if bad:
                    out.append(f"{name}:{i} reads {bad[0]} by path")
    return out


def test_q246_m3_every_data_file_read_by_path_is_bound(text: str) -> None:
    """The fix check's m-3: a generic scan of every listed module and script for a `results/` or `config/` file read
    by path, each on the line, in a part's data, vendored under the manifest, or beside with its reason; positive
    controls: a planted new read, and a line without the early-close calendar or the flags file, are caught."""
    from extended import reader as R

    files, bound = set(R._deciding_files(text)), _part_data_paths(text)
    assert {"results/s1_range.csv", "results/search_calendar.csv", "vendor/stage2/results/stop_band.csv"} <= bound
    assert data_path_problems(files, bound) == []
    planted = {"extended/planted.py": 'X = ROOT / "results" / "new_input.csv"\nY = "config/new_rule.yaml"\n'
                                      'a, b = ROOT / "config" / "x.yaml", VENDOR_STAGE2 / "config" / "rules.yaml"\n'}
    got = data_path_problems(files, bound, planted)
    assert got == ["extended/planted.py:1 reads results/new_input.csv by path",
                   "extended/planted.py:2 reads config/new_rule.yaml by path",
                   "extended/planted.py:3 reads config/x.yaml by path"], got     # its vendored neighbour binds
    for gone in ("config/calendar_early_closes.csv", "results/h2_overnight_flags.csv"):
        assert data_path_problems(files - {gone}, bound), gone
    # a comment line is skipped, the same text as code is caught
    assert data_path_problems(files, bound, {"x.py": '    # X = "results/new_input.csv"\n'}) == []
    assert data_path_problems(files, bound, {"x.py": '    X = "results/new_input.csv"  # a read\n'}) == \
        ["x.py:1 reads results/new_input.csv by path"]
    assert data_path_problems(files, bound - {"results/search_calendar.csv"}), "a part's data unbound is caught"
    # Q-247 item 7 (the fix check's f-3): an f-string path and a `tests/` path, in each form, are caught
    got = data_path_problems(files, bound, {"y.py": 'X = f"results/{name}.csv"\nY = "tests/new_list.csv"\n'
                                                    'Z = ROOT / "tests" / "other.csv"\nV = rf"config/{k}.yaml"\n'})
    assert got == ["y.py:1 reads results/{name}.csv by path", "y.py:2 reads tests/new_list.csv by path",
                   "y.py:3 reads tests/other.csv by path", "y.py:4 reads config/{k}.yaml by path"], got
    # the red team's m-6 on Q-247: a literal head with a name or an f-string tail, a directory joined to an f-string
    got = data_path_problems(files, bound, {"z.py": 'A = ROOT / "results" / NEW_NAME\nB = ROOT / "config" / f"{k}.yaml"\n'
                                                    'C = RESULTS_DIR / f"{name}.csv"\nD = CONFIG_DIR / rf"x/{k}.json"\n'
                                                    'E = ROOT / "results" / mod.OTHER\n'})
    assert got == ["z.py:1 reads results/NEW_NAME by path", "z.py:2 reads config/{k}.yaml by path",
                   "z.py:3 reads results/{name}.csv by path", "z.py:4 reads config/x/{k}.json by path",
                   "z.py:5 reads results/mod.OTHER by path"], got
    from extended import wave42 as W42, wave42_r2 as W42R2                     # the beside names resolve as listed
    assert f"results/{W42.SEARCH_CALENDAR}" in bound and W42R2.OUTPUT_NAME.endswith(".csv")
    # Q-297b fix round 1: landed with F-16's build, the derived calendar is bound on that family's line (this shelved
    # family's line unchanged, E-384 (1)); unlanded, no line needs it
    assert not (ROOT / "config" / "calendar_bea_gdp.csv").exists() or \
        "config/calendar_bea_gdp.csv" in files | _landing_family_files()


# ------------------------------------------------------------------------------------------------ Q-247: the runtime


def test_q247_the_runtime_items_are_declared_before_the_pin(text: str) -> None:
    """Q-247 (E-339 (4), E-333): the plateau at the deciding size's 16 indices in the block and in section 7, bound in
    the protocol's sha256; the prune, the parallel rounds and checkpoint, the warm start (empty, its rows cited) and the
    evaluator's two switches in section 6; the pruned cells and the warm start in section 13; the f-2 clause; the head's
    item 13 and the pilot's role."""
    from extended import survey as SV, survey_seeds as SVS, topstep_seeds as TS

    spec, s6, s7 = _spec(text), _flat(_section(text, 6)), _flat(_section(text, 7))
    assert spec["plateau"]["seeds"] == list(SVS.plateau_range()) == list(range(16, 32))
    assert len(spec["plateau"]["seeds"]) == SVS.PLATEAU_SEED_COUNT == len(spec["protocol"]["seeds"])
    assert set(spec["plateau"]["seeds"]) <= set(spec["finalists"]["reread_seeds"])
    assert set(spec["plateau"]) == set(SV.SPEC_KEYS["plateau"]) | set(SV.PLATEAU_OPTIONAL)
    assert "the plateau's seeds" in spec["protocol"]["sha256"]
    SVS.check_spec_seeds(spec)                                   # the block's seeds, the plateau's included
    assert "**the plateau's seeds** (Q-247 item 2, E-339 (4)): the first 16 of the re-read indices, **16 to 31**" in s7
    for x in ("**The zero-edge ceiling prune** (Q-247 item 3", "`survey.PRUNE_ROLES`",
              "**only when an exact bound proves its `not_paid_within_B` reading is 1.0**",
              "**It is audited on every design it lets through** (`survey.prune_audit`)",
              "**The parallel rounds and the checkpoint** (Q-247 items 4 and 5",
              "**every call still made by the survey in its own order**", "**a run killed mid-round is resumed**",
              "**The warm start: none** (Q-247 item 6", "**every one is dropped**", "the warm start adds **0 cells**",
              "**The evaluator: two switches built, neither chosen** (Q-247 item 8",
              '`topstep_seeds.AUDIT_SPECS["f13_screen_64"]`',
              "**measured by the pilot** (`scripts/f13_pilot.py`", "**E-320 (4)'s count**"):
        assert x in s6, x
    for row in ("D-504", "D-509", "D-513", "D-626", "D-523", "D-527", "D-532", "D-538", "D-542", "D-544", "D-547",
                "D-551", "D-554"):
        assert row in s6, row
        assert f"| {row} |" in (ROOT / "vendor" / "stage2" / "DECISIONS.md").read_text(encoding="utf-8"), row
    sp = TS.AUDIT_SPECS["f13_screen_64"]
    assert (sp.role, sp.part, sp.share, sp.min_lanes, sp.tests_only) == ("q237_audit", TS.AUDIT_PART, 1 / 64, 1, False)
    assert "evaluator" not in spec["parts"]["runner"]["params"]                  # neither switch chosen
    s13 = _flat(_section(text, 13))
    assert "**the pruned cells** (Q-247, section 6)" in s13 and "**the warm start:** 0 cells" in s13
    assert "it calls `survey.news_check_arms` on the stress arms' reports" in _flat(text)
    assert "F-HT's held-out stress floor applies the same count" in _flat(text)
    items = _head_items(text)
    assert items[13].startswith("**the runtime before the pin** (Q-247")
    assert "**status: done** (Q-247: built), **but for the pilot's run, owed**" in items[13]
    assert "built and not run: heavy, the lead's, under the lock, before the pin" in items[13]
    assert (ROOT / "scripts" / "f13_pilot.py").is_file()


# ------------------------------------------------------- Q-279 (text 3): the cost line, the round's standing, the
# ------------------------------------------------------- real path scored and the operator's rulings of 2026-12-07


def _cost_hours(workers: int) -> tuple[float, dict[str, float]]:
    """Section 6's formula, every term a `call` row of the pilot's cost file (`wall_s` over `units`), N its manifest's
    `all_starts`, the counts the block's: T(w) = S / w + W (w + 3) / 2, in hours, and each phase's serial hours."""
    import csv
    import math

    rows = list(csv.DictReader(COST_FILE.open(encoding="utf-8")))

    def g(label: str, metric: str) -> float:
        hit = [float(r["value"]) for r in rows if r["kind"] == "call" and r["label"] == label and r["metric"] == metric]
        assert len(hit) == 1, (label, metric)
        return hit[0]

    def pu(label: str) -> float:
        return g(label, "wall_s") / max(1.0, g(label, "units"))

    man = json.loads(Path(f"{COST_FILE}.manifest.json").read_text(encoding="utf-8"))
    n_all = int(man["parameters"]["all_starts"] if "parameters" in man else man["all_starts"])
    s = _spec(_lf(DRAFT))
    d_s, r_s, b_s = pu("design:screen"), pu("real:screen"), pu("baselines:screen")
    d_d, r_d, b_d = pu("design:deciding"), pu("real:deciding"), pu("baselines:deciding")
    tab = g("table:design", "wall_s") + g("prune:screen", "wall_s")
    world = g("world", "wall_s")
    ns = lambda st: math.ceil(n_all / st)                                  # N(s): every s-th start from the first
    k_sc, k_de = len(s["screen"]["seeds"]), len(s["protocol"]["seeds"])
    u_s = k_sc * ns(s["screen"]["start_stride"])
    u_d = u_p = k_de * ns(s["protocol"]["start_stride"])
    u_r = len(s["finalists"]["reread_seeds"]) * ns(s["protocol"]["start_stride"])
    G, M, C = s["survey"]["n"], s["screen"]["promote"], s["finalists"]["candidates"]
    P, Lp, n_pl = C * 9, 2, 9                              # the full family's stages, priced beside, not run
    ph = {"screen": G * (tab + u_s * (d_s + r_s)) + u_s * b_s,
          "probes": P * (tab + u_s * d_s),
          "baselines' real path": u_s * b_s * r_s / d_s,
          "deciding": M * u_d * (d_d + r_d) + u_d * b_d,
          "re-read": C * u_r * (d_d + r_d) + u_r * b_d,
          "latency": C * Lp * (tab + u_r * (d_d + r_d)),
          "plateau": C * n_pl * (tab + u_p * d_d) + u_p * b_d,
          "stress": C * 2 * u_d * d_d}
    run = ("screen", "baselines' real path")              # text 3 is the screen stage only (2026-12-07)
    total = sum(ph[k] for k in run)
    return (total / workers + world * (workers + 3) / 2) / 3600.0, {k: v / 3600.0 for k, v in ph.items()}


def test_q279_the_cost_formula_holds_the_line(text: str) -> None:
    """Section 6's T(2) at most 40 hours, recomputed from the pilot's committed cost rows and the block's counts; no
    value of T typed in the text; every phase of the formula named in section 6's table."""
    if not COST_FILE.is_file():
        pytest.skip("the pilot's cost file is committed on master (E-368); absent in this checkout")
    t2, phases = _cost_hours(COST_WORKERS)
    t1, _ = _cost_hours(1)
    print(f"T(2) = {t2:.2f} h, T(1) = {t1:.2f} h (the screen and the baselines' real path); every phase (serial h): " +
          ", ".join(f"{k} {v:.2f}" for k, v in phases.items()))
    assert t2 <= COST_LINE_H, f"T(2) = {t2:.2f} h above the {COST_LINE_H} h line"
    assert t1 > t2
    s6 = _flat(_section(text, 6))
    for x in ("T(w) = S / w + W (w + 3) / 2", "| the screen | G (t + u_s (d_s + r_s)) + u_s b_s |",
              "| the probes | P (t + u_s d_s) |", "| the baselines' real path | u_s b_s r_s / d_s |",
              "| the deciding size | M u_d (d_d + r_d) + u_d b_d |", "| the re-read | C u_r (d_d + r_d) + u_r b_d |",
              "| the latency probes | C x 2 x (t + u_r (d_d + r_d)) |",
              "| the plateau | C n (t + u_p d_d) + u_p b_d |", "| the stress arms | C x 2 x u_d d_d |",
              "T(2) at most 40 hours", "no value of T is typed here", "S the sum of **text 3's phases**",
              "| G = 81 grid cells; **text 3** |"):
        assert x in s6, x
    assert not re.search(r"T\(\d\) ?= ?\d", text), "a value of T typed into the text"


CHAIN_LINE_H = 48.0                                   # E-326's line for a prerequisite chain


def _const(rel: str, pattern: str) -> int:
    """A module-level integer constant read from the code's text (no import: the identities are heavy modules)."""
    m = re.search(pattern, (ROOT / rel).read_text(encoding="utf-8"), flags=re.M)
    assert m, (rel, pattern)
    return int(m.group(1))


def _chain_hours(workers: int, strided: bool) -> tuple[float, dict[str, float]]:
    """Section 6's heavy checks before the first screen read (the red team's m-9, E-333), each term a `call` row of
    the pilot's cost file or a constant of the code it names: I(w), the four clean runs, in hours, and each check's
    serial hours."""
    import csv
    import math

    rows = list(csv.DictReader(COST_FILE.open(encoding="utf-8")))

    def g(label: str, metric: str) -> float:
        hit = [float(r["value"]) for r in rows if r["kind"] == "call" and r["label"] == label and r["metric"] == metric]
        assert len(hit) == 1, (label, metric)
        return hit[0]

    pu = lambda label: g(label, "wall_s") / max(1.0, g(label, "units"))            # noqa: E731
    man = json.loads(Path(f"{COST_FILE}.manifest.json").read_text(encoding="utf-8"))
    n_all = int(man["parameters"]["all_starts"] if "parameters" in man else man["all_starts"])
    s = _spec(_lf(DRAFT))
    d_s, b_d = pu("design:screen"), pu("baselines:deciding")
    t = g("table:design", "wall_s") + g("prune:screen", "wall_s")
    world = g("world", "wall_s")
    stride = s["screen"]["start_stride"]
    u_s = len(s["screen"]["seeds"]) * math.ceil(n_all / stride)
    j = _const("extended/h4_audit.py", r"^H4_J: int = (\d+)")
    n_i = _const("identity/screen_identity.py", r"^SAMPLE = (\d+)")
    n_c = _const("identity/stop_column_check.py", r"^SAMPLE = (\d+)")
    k = _const("extended/resolution_range.py", r"^MAP_K_POINTS = (\d+)")
    starts = math.ceil(n_all / stride) if strided else n_all
    ph = {"B-I1, B-I2": 0.0, "B-I3": starts * j * b_d, "screen identity": (n_i + 2) * (t + u_s * d_s),
          "stop-column check": (n_c + 2) * t, "map re-run": 5 * k * t}
    runs = 4                                          # B-I1 to B-I3 in one run; the screen's; the stop columns'; the map
    return (sum(ph.values()) / workers + runs * world * (workers + 3) / 2) / 3600.0, {a: v / 3600 for a, v in ph.items()}


def test_q279_the_heavy_checks_are_costed_and_the_chain_holds_the_line(text: str) -> None:
    """The red team's m-9 (E-333): the heavy checks before the first screen read are costed by section 6's table from
    the pilot's rows and the code's constants; the declared chain I(2) + T(2) is inside E-326's 48-hour line, and the
    strict B-I3 (every start), the reason for the stride, is printed beside it and never asserted (the re-read's
    n-10)."""
    if not COST_FILE.is_file():
        pytest.skip("the pilot's cost file is committed on master (E-368); absent in this checkout")
    t2, _ = _cost_hours(COST_WORKERS)
    i2, checks = _chain_hours(COST_WORKERS, strided=True)
    i2_strict, _ = _chain_hours(COST_WORKERS, strided=False)
    print(f"I(2) = {i2:.2f} h strided, {i2_strict:.2f} h strict; chain {t2 + i2:.2f} h against {t2 + i2_strict:.2f} h; "
          + ", ".join(f"{a} {v:.2f}" for a, v in checks.items()))
    assert t2 + i2 <= CHAIN_LINE_H, "the declared chain above E-326's line"
    # the strict chain is printed, never asserted against the line (the re-read's n-10: a margin, not a safeguard)
    s6 = _flat(_section(text, 6))
    for x in ("**The heavy checks before the first screen read, costed** (E-333's multiplier arithmetic; the red team's "
              "m-9)", "| B-I3, at every start (the strict form, not declared) | N J b_d |",
              "| **B-I3, as declared for text 3** | N(10) J b_d |", "| the screen's identity | (n_I + 2) (t + u_s d_s) |",
              "| the stop-column check | (n_I + 2) t |", "| the map's re-run (the head's item 15 (d)) | 5 K t |",
              "**B-I3 strided, for the lead's ruling**", "**What changes statistically:**", "the chain I(2) + T(2)"):
        assert x in s6, x
    assert "(**under text 3 every 10th start**, offset 0: section 6's costed stride" in _flat(_section(text, 1))
    assert not re.search(r"I\(\d\) ?= ?\d", text), "a value of I typed into the text"


def test_q279_the_minors_of_the_full_reread(text: str) -> None:
    """The red team's full re-read of 73c82aa (n-1 to n-10) under the lead's rulings, each statement where it binds."""
    head, items = _head(text), _head_items(text)
    s0, s1, s2, s4, s5 = (_flat(_section(text, n)) for n in (0, 1, 2, 4, 5))
    s6, s10, s11, s14 = (_flat(_section(text, n)) for n in (6, 10, 11, 14))
    # n-1: the 2022-2023 share named as such
    assert "**pooling hides nothing** (the re-read's n-1)" in head and "**Pooling hides nothing** (the re-read's n-1)" in s10
    assert "**the 2022-2023 two-year resolution share**, recoverable exactly from the pooled share and the 2020 and " \
        "2021 cells" in s2
    assert "it is recorded for the trigger screen as 2022-2023's share, not as a diluted one" in s0
    # n-2: the key split at source, the scan over the journal
    i14 = items[14]
    for x in ("**and over the checkpoint journal's records too**", "**a raw `unresolved_share`**",
              "**(v') the gate's key split at source**", "`survey_screen.unresolved_key`'s value never leaves the gate",
              "drops the 2022 and 2023 resolution groups at source"):
        assert x in i14, x
    assert "**the key split at source** (the re-read's n-2)" in s6
    # n-3: the ledger gate; P-14 and every key of the year cells named
    assert "(ix) the ledger gate** (the re-read's n-3)" in i14
    assert "**P-14 as a baseline**" in s2 and "**that the run refuses to start without**" in s2
    assert "the realised-risk share and the mean of realised over asked dollars, and trades per account-day" in s2
    assert "**the ledger gate** (the re-read's n-3, the lead's ruling)" in s14
    assert "**the run refusing to start without it**" in s14 and "**its 2022 and 2023 year cells, every key of them**" in s11
    # n-4: P(win) from R-10's terminal law, its driftless test
    assert "**P(win) = P(net > 0) under R-10's law**" in s10 and "never P(target) alone" in s10
    assert "the lift's zero line** (the re-read's n-4): on synthetic driftless paths, time-limited trades included" in i14
    # n-5: the calendar a hashed job key; the per-day day-kind check; the limits' footing
    assert "**the calendar a hashed job key**" in i14 and "**and a per-day day-kind check**" in i14
    assert "**The limits' footing** (the re-read's n-5)" in s1 and "E-015's condition" in s1
    # n-6: the m-8 experiment is the full family's pin's
    assert "**the full-scope family's pin**" in s5 and "**text 3's pin does not wait on it**" in s5
    assert "is a condition of the pin (section 14 step" not in s5
    # n-8: the closing rule, EIA listed, item 7's reason re-worded
    assert "**The closing rule** (the re-read's n-8, the lead's ruling)" in s4 and "**a release on neither is out of " \
        "scope**" in s4
    assert "**EIA's Weekly Petroleum Status Report**" in s4
    assert "under text 3 every release of section 4's calendars has a no-entry window whose start flattens" in items[7]
    assert "a release on neither out of scope (the closing rule, the re-read's n-8)" in items[15]
    # n-9: both sides of the no-harm floor
    assert "**both sides of the no-harm floor**" in s10 and "the no-harm floor's as-traded side" not in s10
    assert "**text 3's minors of the full re-read**" in _flat(_section(text, 16))


def test_q279_the_round_tokens_equal_the_readers_constants(text: str) -> None:
    """The re-read's n-7: the pinned text carries the round's built token forms, and the reader's constants equal
    them. Text-only until item 15 (a) is built (the item stays owed); it binds once the reader holds the constants."""
    i15 = _head_items(text)[15]
    start = "`round-start: F-NN @ <its LF sha256> -- runner <the runner commit, 40 hex> -- <text>`"
    closed = "`round-closed: F-NN @ <its LF sha256> -- <cause> -- <text>`"
    causes = ("screen-read", "withdrawn", "defect-on-record")
    assert start in i15 and closed in i15 and all(f"`{c}`" in i15 for c in causes)
    assert "`tests/test_f13_draft.py` holding the reader's token constants equal to them" in i15
    from extended import reader as RD

    pats = {n: v for n, v in vars(RD).items() if isinstance(v, re.Pattern) and "round-" in v.pattern}
    if not pats:
        assert "**status: owed**" in i15, "the reader holds no round token, so item 15 must be owed"
        return
    sha, run = "a" * 64, "b" * 40
    start_row = f"| E-999 | 2026-12-07 | round-start: F-13 @ {sha} -- runner {run} -- text |"
    assert any(p.search(start_row) for p in pats.values()), "the reader's start token differs from the pinned form"
    for c in causes:
        row = f"| E-999 | 2026-12-07 | round-closed: F-13 @ {sha} -- {c} -- text |"
        assert any(p.search(row) for p in pats.values()), f"the reader's closing token refuses the cause {c}"
    bad = f"| E-999 | 2026-12-07 | round-closed: F-13 @ {sha} -- finalists-named -- text |"
    assert not any(p.search(bad) for p in pats.values()), "a cause outside the pinned list is accepted"


def test_q279_the_fix_round_of_the_red_teams_block(text: str) -> None:
    """The red team's BLOCK of 4b3cb49 (cycle 1) and the lead's rulings: B-1 (the rule re-worded, the resolution
    statistics pooled and ledgered, item 14's refusing tests), B-2 (one calendar for designs and baselines, CHARTER 4's
    clause replaced), and m-1 to m-10, each stated where the note says."""
    head, items = _head(text), _head_items(text)
    s0, s1, s2, s3, s4 = (_flat(_section(text, n)) for n in (0, 1, 2, 3, 4))
    s6, s10, s11, s14, s15 = (_flat(_section(text, n)) for n in (6, 10, 11, 14, 15))
    # B-1 (b): the resolution statistics pooled for 2022-2023, ledgered before they are produced
    pooled = ("**are reported pooled over 2020-2023 only, never per year for 2022 or 2023**")
    assert pooled in head and pooled in s10
    assert "**the 2022-2023 share of every grid cell and of P-14 (and of `rl3`, wherever a later reading reads it) is " \
        "entered under that name in the trigger screen's exposure ledger (Q-280) before it is produced**" in head
    assert "**For the trigger screen's exposure ledger (Q-280)**" in s2 and "`results/f13_resolution_map.csv`" in s2
    assert "**its year cells 2020 and 2021 only and its terciles on those years' trades" in s11
    assert "**entered by name in the trigger screen's exposure ledger before they are produced**" in s11
    assert "a refusal recorded as `unresolved_share` in \"a search year\" with no year 2022 or 2023 named**" in s6
    # B-1 (c): item 14's refusing tests, and no real path on the screen's protocol
    i14 = items[14]
    for x in ("**on the real path's own protocol, block 2020-01-02 to 2021-12-31**", "(i) `survey_reading.real_output` "
              "takes the real path's own protocol", "refuses a block ending after 2021-12-31",
              "a planted 2022 fact refusing at `real_arms`", "(iii) the real path's horizons are counted to that block's "
              "end (`survey.check_horizons` and `starts_of`", "(iv) the baselines' real path runs on that protocol",
              "(v) **a report scan**", "(vi) **one calendar:**", "(vii) **the job-diff test:**"):
        assert x in i14, x
    assert "read once on the screen's protocol" not in i14 and "read once, on the screen's protocol" not in s10
    assert "**on the real path's own protocol** ((b'); section 6's cost row)" in s10
    # m-4: the lift's definitions; m-5: the 2020-only disclosure
    for x in ("**at the real-path trade's own fill, room c and costs**", "**the exit-state probabilities of R-10's law "
              "from sigma and T read on bars closed before the fill**", "**each dimension on the real path's common "
              "start set E_h**", "every R outcome is **net**", "**a real win** is a trade whose net outcome in R is above "
              "zero", "**Its disclosure** (the red team's m-5)", "**the E_h counts of every horizon are printed beside "
              "the order**"):
        assert x in s10, x
    assert "**the real-trade score's twelve-month parts rest on start days in 2020 only**" in s0
    # B-2: one calendar; CHARTER 4's clause replaced; the old "designs only" difference gone
    assert "**for designs and baselines alike** (the lead's ruling on the red team's B-2; section 4)" in head
    assert "**CHARTER 4's BLS 07:35 CT and FOMC-day clause**" in head
    for x in ("3.3 (b), (c) and (d)**", "**3.3 (g)**"):
        assert x in head, x
    assert "**designs and baselines alike** (the lead's ruling on the red team's B-2)" in s4
    assert "**replaced for this round, for designs and baselines alike, by the operator's news rule**" in s4
    assert "**under text 3 the registered calendars are read only by the identities B-I1 to B-I3:**" in s4
    assert "**the designs only:**" not in s4 and "which can favour either side" not in s4
    assert "**The four plans are read under the same news rule**" in s0
    # m-1: the key's status, its structured fields (Q-284), the house's flatten
    row = next(r for r in _rows(_section(text, 1)) if r[0] == "`tier1_news_window_bounds`")
    assert "`status: changed`, `units: text`" in row[1] and "refused at this commit" in row[2]
    assert "**which Q-284 adds on wt-firms with a parse test**" in row[3]
    assert "**read through the key's structured fields**" in s4 and "Q-284" in items[15]
    # m-2: the held calendars listed, each tracked and covering the search years; the missing ones a data item
    held = ("vendor/stage2/data/releases_bls_all_2009_2025.csv", "config/calendar_fomc_minutes.csv",
            "config/calendar_bea_gdp_releases.csv")
    for f in held:
        assert f"`{f}`" in s4, f
        assert _git("ls-files", f).stdout.strip() == f, f"{f} is a tracked file"
        days = re.findall(r"^\D{0,40}?(\d{4})-\d{2}-\d{2}", (ROOT / f).read_text(encoding="utf-8"), re.M)
        assert SEARCH_YEARS <= set(days), f"{f} covers the search years"
    bls = (ROOT / held[0]).read_text(encoding="utf-8")
    assert re.search(r"^20\d\d-\d\d-\d\d,\w+,10:00 AM,", bls, re.M), "the BLS file holds its 10:00 ET releases"
    assert "**\"any scheduled release\" read as every release of the calendars this repository holds**" in s4
    assert "each **a declared data item** the build adds from its publisher's official schedule" in s4
    assert "(c) **the release calendars the repository does not hold**" in items[15]
    # m-3: the map re-run on 2020-2021 under the new calendar, the levels recomputed, the fallback
    assert "**The map re-run for text 3**" in s3 and "**its map read on 2020-01-02 to 2021-12-31 only**" in s3
    assert "**Where a span cannot be set from 2020 and 2021:**" in s3 and "**if NY AM is held off**" in s3
    assert "(d) **the resolution map re-run**" in items[15]
    # m-6: exploratory inputs, the full family's fresh seed block
    assert "**Its readings are exploratory inputs**" in s15 and "`exploratory: true`" in s15
    assert "(v) takes a fresh seed block, text 3's block being spent at its closing row" in s15
    s9 = _flat(_section(text, 9))
    assert "**the full-scope family takes a fresh seed block**" in s9 and "their roles are unchanged" not in s9
    # m-8: the round's kind marker and tokens; m-9: what the pin waits on
    assert "**by the non-member round's marker, of the kind `search-years-only round`**" in head
    assert "**The code behind the refusal:**" in head
    for x in ("`round-start: F-NN @ <its LF sha256> -- runner <the runner commit, 40 hex> -- <text>`",
              "`round-closed: F-NN @ <its LF sha256> -- <cause> -- <text>`", "`screen-read`"):
        assert x in items[15], x
    assert "**What text 3's pin waits on** (the red team's m-9" in s14
    assert "**Not** H3-D's declaration, the head's items 9 and 10" in s14
    assert "**text 3's fix round**" in _flat(_section(text, 16))


def test_q279_the_round_reads_the_search_years_only_and_spends_no_k(text: str) -> None:
    """The operator's choice of 2026-12-07: text 3 runs no held-out test and spends no k; its finalists are the
    full-scope family's inputs; sections 8 and 9 are kept to reuse and not run; text 3 is no member of F-HT until the
    reader can tell it apart (the head's item 15, refusing the pin until then)."""
    head = _head(text)
    assert "**Text 3 is a search-years-only round**" in head and "**spends no k**" in head
    assert "**The held-out years, from 2024-01-02 on, are never read by it.**" in head
    s0 = _flat(_section(text, 0))
    assert "It runs no sealed test and spends none of the sealed test's budget (no k)" in s0
    assert "So nothing here is a pass." in s0
    assert "**What this round is for**" in s0 and "a shakedown of the search" in s0
    assert "**a map of which sessions, stop widths, reward-to-risk settings and risk levels resolve and pay on 2020 to " \
        "2023**" in s0
    s6 = _flat(_section(text, 6))
    assert "**Text 3 runs the screen stage only**" in s6
    for x in ("- **The probes** (**the full-scope family's, not run by this text**",
              "- **The latency probes and the adoption rule** (**the full-scope family's, not run by this text**"):
        assert x in "- " + s6.split("- ", 1)[1] or x in s6, x
    assert "**Not run by this text** (text 3 is the screen stage only" in _flat(_section(text, 7))
    s2 = _flat(_section(text, 2))
    assert "**Text 3 never reads them**" in s2 and "**text 3 is not a member search.**" in s2
    assert "**until it lands text 3's pin is refused**" in s2
    assert "*Not run by this text*" in _flat(_section(text, 8)) and "*Not run by this text*" in _flat(_section(text, 9))
    s10 = _flat(_section(text, 10))
    assert "**Not run by this text**" in s10 and "the pass line below is **the full-scope family's**" in s10
    assert "**Text 3 spends no k**" in _flat(_section(text, 13))
    assert "**until it exists the survey does not run**" in _flat(_section(text, 14))
    assert "**Text 3 carries nothing**" in _flat(_section(text, 15))
    items = _head_items(text)
    assert "**the reader tells a search-years-only round from a member**" in items[15]
    assert "**status: owed**" in items[15]
    s = _spec(text)
    assert all(b[1] <= SEARCH_LAST for b in s["protocol"]["blocks"]) and s["protocol"]["horizon"] == 0


def test_q279_the_real_path_is_scored_ranked_and_its_test_moved(text: str) -> None:
    """The operator's correction of 2026-12-07: the pass line unchanged; every design and baseline scored on the real
    path beside; the finalists ranked by it; the lift test moved to the full-scope family, its power recomputed."""
    import math
    from statistics import NormalDist

    s10 = _flat(_section(text, 10))
    for x in ("**The real path, scored**", "**the operator's correction of 2026-12-07**",
              "**(a) The primary pass line is unchanged:**", "**(b) Every design and every baseline scored on the "
              "real path, beside:**", "**the predictive lift, real less zero-edge, paired on the same fills**",
              "**(c) The order shown to the user:** text 3 names no finalist, so its map is ordered",
              "fixed by this rule now, before any reading",
              "It is an order, never a cut", "**(d) The held-out test of the predictive lift moves to the full-scope "
              "family**", "**At 1:1 the coin's win odds are near one half**",
              "**so both a 47 % and a 45 % trigger show a negative lift; the order of (c) still ranks them**",
              "the probes' real path is not read"):
        assert x in s10, x
    z = NormalDist().inv_cdf
    var, d = 0.46 * 0.54, 0.02
    for level, one, two in ((0.025, "4875", "9749"), (0.05, "3840", "7679")):
        k = (z(1 - level) + z(0.8)) ** 2
        assert str(math.ceil(k * var / d ** 2)) == one and str(math.ceil(2 * k * var / d ** 2)) == two, level
    assert "**4875 independent trades for one trigger against a known value**" in s10
    assert "**9749 trades each to compare two triggers** (3840 and 7679 at a level of 0.05)" in s10
    assert "**Both are measured**" in _flat(_section(text, 0))
    assert "**The real path beside every design and every baseline**" in _flat(_section(text, 11))
    assert "**Text 3 also scores accuracy, beside**" in _flat(_section(text, 4))
    assert "**the real-path scoring**" in _flat(_section(text, 6))
    # the lead's constraint of 2026-12-07 (the trigger screen's red team B-1): no real-path outcome on 2022-2023 here
    # re-worded at the fix round (the red team's B-1 (a), the lead's ruling): what can be enforced
    rule = ("**The trigger side's walk on 2022 and 2023 is computed in memory only, as an input to the zero-edge "
            "reading** (its fills, its clocks and its resolution: which law a trade takes")
    never = ("**it is never read by a real-path reader** (`rebooked`, `as_walked`, the real path's `AS_TRADED`), "
             "**never written to any file and never reported per trade or per year**, until the trigger screen "
             "(`prereg/DRAFT_F-TS_trigger_screen.md`, Q-280) has its pin row")
    head = _flat(_head(text))
    assert rule in head and rule in s10 and never in head and never in s10
    assert "is computed or reported by this text**" not in _flat(text), "the old, unenforceable rule is gone"
    assert "**(b') The real path on 2020 and 2021 only**" in s10 and "**the 2022-2023 real-path part is deferred**" in s10
    assert "block 2020-01-02 to 2021-12-31" in s10 and "unaffected (they remove direction)" not in s10
    assert "**The zero-edge reading is not free of the trigger side**" in s10
    assert "on 2020 and 2021 only (section 10 (b')" in _flat(_section(text, 11))


def test_q279_the_operators_rulings_of_2026_12_07(text: str) -> None:
    """A3 and the one-position rule the operator's; one shared cap of five live accounts for designs and baselines
    (the engine's native joint cap, the mix free); the news window by its verified key, never typed into the block;
    the maximum-size prohibition kept; no high-range filter; the payout request at its maximum."""
    rows3 = _rows(_section(text, 3))
    a3 = next(r for r in rows3 if r[0] == "A3")
    assert "**the operator's own rule of 2026-12-07**" in a3[3] and "fees and slippage" in a3[3]
    s1, s4 = _flat(_section(text, 1)), _flat(_section(text, 4))
    assert "`accounts_max`" in s1 and "**\"5 accounts is 5 in total\"**" in s1
    assert "the engine's native joint cap (`max_total_accounts`" in s1
    assert "**but for the keys named on its rows, two rulings of 2026-12-07**" in s1 and "but for one argument" not in s1
    assert "**every baseline is measured at the shared cap of five live accounts**" in s1
    assert "**and on the designs' news calendar**" in s1 and "**Their own identity statement:**" in s1
    assert "**A registered value changed**" in s1 and "**B-I1 to B-I3 stay identities at the registered values**" in s1
    src = (ROOT / "vendor" / "stage2" / "propedge" / "campaign" / "lockstep.py").read_text(encoding="utf-8")
    assert "max_total_accounts: a cap on live accounts of both kinds together" in src, "the joint cap is native"
    assert "no two positions at once across accounts, the operator's own rule of 2026-12-07" in s4
    for x in ("**the operator's news ruling of 2026-12-07**", "13613539", "18515544", "**no high-range filter**",
              "<...> TIER1_WINDOW: the bounds of the key `tier1_news_window_bounds`",
              "07:35:00 included", "the prohibition of maximum size into major news stays"):
        assert x in s4, x
    assert "tier1_news_window_bounds" not in json.dumps(_spec(text)), "the window is read from the key, not the block"
    assert "| `tier1_news_window_bounds` |" in _section(text, 1)
    s3 = _flat(_section(text, 3))
    assert "**The payout request is not a lever:**" in s3 and "article 8284233" in s3
