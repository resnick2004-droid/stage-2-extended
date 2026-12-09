"""Q-294: the trigger screen's runner, count guard, freeze guards and list guard (`extended/ts_runner.py`,
`extended/ts_freeze.py`, `extended/ts_reader.py`; F-14 sections 6, 9, 16 and 17), on synthetic bars, a fake door and
a synthetic git tree in a temporary folder -- never a real bar, never `results/`.

What is held (section 17's list, each with its planted defect):
* **the count guard**: the run's variant list is section 6's grids x the six brackets, id for id, in order, each
  exposed -- refused with one missing, one added, two swapped, one not exposed, and when the declaration's table is
  planted with a miscount;
* **run 1** end to end under a fake `ts_choose` door: every one of the 372 variants on the result file, the picks the
  choice rule gives on that file, the freeze file's sha256 in run 1's manifest, the door's ledger line finished; run 1
  refuses any session after 2021-12-31 (the door's confinement and the runner's own check);
* **run 2's refusals** on a synthetic git tree: no freeze row; a freeze file edited after run 1 (a pick swapped, the row
  re-pinned: its sha256 differs from run 1's manifest); a freeze file, manifest and row forged consistently whose picks
  differ from those recomputed from run 1's result file; the freeze file and run 1's manifest edited together (a
  different `rl3` cutoff); a second run 2 after a first one's ledger line (completed, and crashed); a later
  declaration's `ts_rank` of a category already ranked; a run 2 whose `ts_choose` recompute is not ledgered, not
  finished, or read after the ranking grant; a variant not in the freeze file; a trade session outside 2022-01-03 to
  2023-12-29 -- and a clean run 2 that passes them all and writes its short list;
* **the list's guard**: a short list whose membership or order differs from section 9's rule on the file's own pick
  rows (a pick swapped in, two swapped in order, a fifth added) refuses.

Seeds: stream 1 of F-14's block (section 14), i fixed here per series.
"""
from __future__ import annotations

import json
import math
import shutil
import subprocess
from datetime import date
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from extended import synthetic_bars as sb
from extended import triggers as T
from extended import ts_freeze as FZ
from extended import ts_reader as TR
from extended import ts_runner as RN
from extended import ts_screen as TSS
from extended import ts_stats as ST
from extended import ts_synthetic as SY

pytestmark = pytest.mark.records  # reads DECISIONS.md through the trigger library's overnight guard

I_CHOICE, I_RANK = 2000, 2001
F_REL, R1_REL, M1_REL = "results/ts_screen_freeze.json", "results/ts_screen_run1.csv", \
    "results/ts_screen_run1.manifest.json"


# ------------------------------------------------------------------------------------------------ the count guard


def test_count_guard():
    vs = TSS.variants()
    ids = [v.id for v in vs]
    assert len(ids) == 372 and len(TSS.settings()) == 62
    TSS.check_count(ids, [True] * len(ids))
    for bad in (ids[:-1], ids + ["vwap:session:4:beyond:revert:k1:1"], [ids[1], ids[0]] + ids[2:]):
        with pytest.raises(TSS.ScreenRefused):
            TSS.check_count(bad)
    with pytest.raises(TSS.ScreenRefused):
        TSS.check_count(ids, [True] * 371 + [False])
    text = TSS.declaration_text()
    TSS.check_count(ids, text=text)
    for planted in (text.replace("| 2 x 3 x 2 x 2 | 24 | 144 | 144 |", "| 2 x 3 x 2 x 2 | 24 | 140 | 140 |"),
                    text.replace("b {1, 2, 3}; event", "b {1, 2}; event")):
        assert planted != text
        with pytest.raises(TSS.ScreenRefused, match="does not hash to its pin"):       # m-6: the pin, first
            TSS.check_count(ids, text=planted)
        with pytest.raises(TSS.ScreenRefused, match="miscounts"):                       # the table's own count
            TSS.declared_grid(planted)


def test_the_count_checks_the_declarations_pin_row(tmp_path):
    """The red team's m-6: a DECISIONS.md row pinning the declaration at another sha256 refuses; the pinned
    sha256's row, or none yet, passes."""
    text = TSS.declaration_text()
    (tmp_path / "prereg").mkdir()
    (tmp_path / TSS.DECLARATION_REL).write_bytes(text.replace("\r\n", "\n").encode("utf-8"))
    TSS.pinned_text(tmp_path)                                                           # no log yet: the constant
    log = tmp_path / "DECISIONS.md"
    log.write_text(f"| E-1 | `{TSS.DECLARATION_REL}` sha256 `{TSS.DECLARATION_SHA256}` |\n", encoding="utf-8")
    TSS.pinned_text(tmp_path)
    log.write_text(f"| E-1 | `{TSS.DECLARATION_REL}` sha256 `{'0' * 64}` |\n", encoding="utf-8")
    with pytest.raises(TSS.ScreenRefused, match="another sha256"):
        TSS.pinned_text(tmp_path)


# ------------------------------------------------------------------------------------------------ fakes


def fake_providers() -> RN.Providers:
    """`extended.ts_synthetic`'s stand-ins (module-level functions: a worker process receives them by reference)."""
    return SY.providers()


def writer_to(folder: Path):
    folder.mkdir(parents=True, exist_ok=True)

    def write(df: pd.DataFrame, name: str, params) -> tuple[Path, Path]:
        p, m = folder / f"{name}.csv", folder / f"{name}.manifest.json"
        if p.exists():
            raise FileExistsError(p)
        p.write_bytes(df.to_csv(index=False, lineterminator="\n").encode("utf-8"))
        m.write_bytes((json.dumps({"parameters": params}, sort_keys=True, indent=1) + "\n").encode("utf-8"))
        return p, m

    return write


def read_params(p: Path) -> dict:
    return json.loads(Path(p).read_text(encoding="utf-8"))["parameters"]


@pytest.fixture(scope="module")
def choice_bars() -> pd.DataFrame:
    return sb.generate(sb.Spec(date(2020, 12, 1), date(2021, 2, 26), seed=TSS.key(TSS.STREAM_TESTS, I_CHOICE)))


@pytest.fixture(scope="module")
def rank_bars() -> pd.DataFrame:
    return sb.generate(sb.Spec(date(2021, 11, 1), date(2022, 2, 25), seed=TSS.key(TSS.STREAM_TESTS, I_RANK),
                               rolls=(), first_contract="NQH2", holidays=frozenset(), early_closes=frozenset()))


def _scale(mp) -> None:
    """Three months of synthetic bars with the fake news window flatten far more than 5 % of trades and give a
    handful a year (none in 2023, which the synthetic ranking series does not reach): the supply lines K1 and K2 are
    scaled to the synthetic series (they are tested at their declared values in tests/test_ts_stats.py), so that picks
    freeze, a short list forms and the flow below is exercised."""
    mp.setattr(TSS, "K1_TRADES", 0)
    mp.setattr(TSS, "K2_FLAT_MAX", 1.0)


def make_door(choice_bars, rank_bars, ledger=None) -> TR.LedgerDoor:
    def source(a, b):
        df = choice_bars if b <= TSS.CHOICE_END else rank_bars
        d = df["day"].astype(str)
        return df[(d >= a) & (d <= b)].reset_index(drop=True)

    return TR.LedgerDoor(source, ledger)


@pytest.fixture(scope="module")
def run1_out(tmp_path_factory, choice_bars, rank_bars):
    out = tmp_path_factory.mktemp("ts_run1")
    with pytest.MonkeyPatch.context() as mp:
        _scale(mp)
        door = make_door(choice_bars, rank_bars)
        res = RN.run1(door, fake_providers(), writer_to(out), run="run1-test", out_dir=out)
    return res, door, out


# ------------------------------------------------------------------------------------------------ run 1


def test_run1_end_to_end(run1_out):
    res, door, out = run1_out
    frame = pd.read_csv(res["result"])
    assert list(frame["variant"]) == [v.id for v in TSS.variants()] and frame["exposed"].all()
    params = read_params(res["manifest"])
    assert params["freeze_sha256"] == FZ.sha256_lf(Path(res["freeze"]).read_bytes()) == res["freeze_sha256"]
    freeze = FZ.read_freeze(res["freeze"])
    assert freeze["picks"], "the synthetic run froze no pick: the flow below would be untested"
    with pytest.MonkeyPatch.context() as mp:
        _scale(mp)
        FZ.check_picks(FZ.run1_rows(frame), freeze)
    assert set(freeze["stage_a"]) == set(FZ.STAGE_A_FIELDS)
    assert all(c is None or c in T.RL3_CUTOFFS for c in freeze["stage_a"]["cutoffs"].values())
    led = door.ledger()
    assert [(x["purpose"], x["status"]) for x in led] == [("ts_choose", "start"), ("ts_choose", "done")]
    assert (frame["trades"] > 0).any() and frame["label"].eq("exposed: not a confirmation").all()


def test_run1_refuses_after_the_choice_years(choice_bars, rank_bars, tmp_path):
    door = make_door(choice_bars, rank_bars)
    g = door.choose(declaration=TSS.DECLARATION_REL, run="x", role="run1", what="t")
    with pytest.raises(TR.RankingYearsRefused):
        door.bars(g, TSS.CHOICE_START, "2022-01-03")
    with pytest.raises(TR.RankingYearsRefused):
        RN._choice_check("2022-01-03")
    with pytest.raises(TR.TSReadRefused):
        TR.production().choose(declaration=TSS.DECLARATION_REL, run="x", role="run1", what="t")


def _short_door(choice_bars, rank_bars, end="2021-01-15"):
    short = choice_bars[choice_bars["day"].astype(str) <= end].reset_index(drop=True)
    return make_door(short, rank_bars)


def _files(res) -> tuple[bytes, bytes, bytes]:
    return tuple(Path(res[k]).read_bytes() for k in ("result", "manifest", "freeze"))


def test_run1_is_byte_identical_at_one_and_two_workers(choice_bars, rank_bars, tmp_path):
    """The lead's addition (2): run 1 at one worker and at two writes the same bytes (result, manifest, freeze), on
    six weeks of synthetic bars at the declared supply lines (no monkeypatch: a worker would not see it); the two
    workers' peak working sets are read."""
    out = {}
    peaks: dict[int, float] = {}
    for w in (1, 2):
        out[w] = RN.run1(_short_door(choice_bars, rank_bars), fake_providers(), writer_to(tmp_path / f"w{w}"),
                         run="run1-workers", out_dir=tmp_path / f"w{w}", workers=w, peaks=peaks if w == 2 else None)
    assert _files(out[1]) == _files(out[2])
    assert len(peaks) == 2 and all(math.isfinite(v) and v > 0 for v in peaks.values())


def test_staged_fallback(run1_out, choice_bars, rank_bars, tmp_path):
    """The lead's addition (1), section 15's staged fallback (off by default): every setting at (k_1, w = 1), then
    the other five brackets of each category's best four there; the record names the mode; the rows read equal the
    full run's for the same variants; the file's reads are checked (planted defects refuse)."""
    full = pd.read_csv(run1_out[0]["result"])
    with pytest.MonkeyPatch.context() as mp:
        _scale(mp)
        res = RN.run1(make_door(choice_bars, rank_bars), fake_providers(), writer_to(tmp_path / "s"),
                      run="run1-test", out_dir=tmp_path / "s", staged=True)
        frame = pd.read_csv(res["result"])
        params = read_params(res["manifest"])
        assert params["mode"] == "staged" and params["variants_read"] == len(frame) < 372
        assert read_params(run1_out[0]["manifest"])["mode"] == "full"
        assert (frame["stage"] == 1).sum() == 62 and (frame["stage"] == 2).sum() > 0
        best = ST.staged_settings(FZ.run1_rows(frame[frame["stage"] == 1]))
        assert all(sum(1 for b in best if b.startswith(c + ":")) <= 4 for c in TSS.CATEGORIES)
        assert (frame["stage"] == 2).sum() == 5 * len(best)
        same = full.set_index("variant").loc[frame["variant"]].reset_index()
        pd.testing.assert_frame_equal(frame.drop(columns="stage"), same[frame.drop(columns="stage").columns])
        FZ.check_run1_file(frame, params)
        assert FZ.read_freeze(res["freeze"])["stage_a"] == FZ.read_freeze(run1_out[0]["freeze"])["stage_a"]
        FZ.check_picks(FZ.run1_rows(frame), FZ.read_freeze(res["freeze"]))
        drop = frame[frame["stage"] == 2].index[0]
        extra = full[~full["variant"].isin(frame["variant"])].iloc[[0]].assign(stage=2)
        for bad, prm in ((frame.drop(index=drop), {**params, "variants_read": len(frame) - 1}),
                         (pd.concat([frame, extra]).sort_values("variant", key=lambda x: x.map(TSS.order_of())),
                          {**params, "variants_read": len(frame) + 1}),
                         (frame, {**params, "mode": "full"}),
                         (frame, {**params, "variants_read": len(frame) + 1})):
            with pytest.raises(FZ.FreezeRefused):
                FZ.check_run1_file(bad, prm)
    with pytest.raises(FZ.FreezeRefused):
        FZ.check_run1_file(full.iloc[1:], {"mode": "full"})


def test_a_grant_never_leaves_its_process():
    import pickle
    door = TR.LedgerDoor(lambda a, b: pd.DataFrame())
    g = door.choose(declaration=TSS.DECLARATION_REL, run="p", role="run1", what="t")
    with pytest.raises(TR.TSReadRefused):
        pickle.dumps(g)


# ------------------------------------------------------------------------------------------------ the git tree


def _git(repo: Path, *args: str) -> None:
    subprocess.run(["git", *args], cwd=str(repo), check=True, capture_output=True)


def _row(pins: dict[str, str], rid: str = "E-999") -> str:
    body = "; ".join(f"`{p}` sha256 `{s}`" for p, s in pins.items())
    return f"| {rid} | 2026-12-09 | **The freeze row (synthetic):** {body} | test |\n"


def make_tree(root: Path, run1_out, *, row: bool = True, edit=None) -> Path:
    """A git tree holding run 1's three files (edited by `edit(repo)` before the commit) and, if `row`, a freeze row
    pinning them as they then are."""
    res, _, _ = run1_out
    repo = root / "tree"
    (repo / "results").mkdir(parents=True)
    shutil.copyfile(res["freeze"], repo / F_REL)
    shutil.copyfile(res["result"], repo / R1_REL)
    shutil.copyfile(res["manifest"], repo / M1_REL)
    if edit is not None:
        edit(repo)
    log = "# Decisions\n\n| id | date | decision | basis |\n|---|---|---|---|\n"
    if row:
        log += _row({rel: FZ.sha256_lf((repo / rel).read_bytes()) for rel in (F_REL, R1_REL, M1_REL)})
    (repo / "DECISIONS.md").write_bytes(log.encode("utf-8"))
    _git(repo, "init", "-q")
    _git(repo, "config", "user.email", "t@example.invalid")
    _git(repo, "config", "user.name", "t")
    _git(repo, "config", "core.autocrlf", "false")
    _git(repo, "add", "-A")
    _git(repo, "commit", "-q", "-m", "freeze")
    return repo


def run2(repo, choice_bars, rank_bars, *, door=None, variants=None, run="run2-test"):
    with pytest.MonkeyPatch.context() as mp:
        _scale(mp)
        return RN.run2(repo, door or make_door(choice_bars, rank_bars), fake_providers(),
                       writer_to(repo / run), read_params, run=run, freeze_rel=F_REL, run1_rel=R1_REL,
                       manifest_rel=M1_REL, variants=variants)


def test_clean_run2_ranks_and_lists(run1_out, choice_bars, rank_bars, tmp_path):
    repo = make_tree(tmp_path, run1_out)
    door = make_door(choice_bars, rank_bars)
    out = run2(repo, choice_bars, rank_bars, door=door)
    frame = out["frame"]
    assert FZ.check_list(frame) == out["short_list"] and 1 <= len(out["short_list"]) <= TSS.N_LIST
    picks = frame[frame["section"] == "pick"]
    assert list(picks["variant"]) == [p["variant"] for p in FZ.read_freeze(repo / F_REL)["picks"]]
    led = door.ledger()
    purposes = [(x["purpose"], x["role"], x["status"]) for x in led]
    assert purposes == [("ts_choose", "recompute", "start"), ("ts_choose", "recompute", "done"),
                        ("ts_rank", "run2", "start"), ("ts_rank", "run2", "done")]
    # a second run 2 after the first one's line: refused, completed or crashed (its start line only) alike
    for prior in (led, led[:-1]):
        for name, why in (("run2-test", r"16 \(e\)"), ("run2-again", r"16 \(f\)")):
            with pytest.raises(TR.TSReadRefused, match=why):
                run2(repo, choice_bars, rank_bars, run=name,
                     door=make_door(choice_bars, rank_bars, ledger=[dict(x) for x in prior]))


def test_run2_refuses_without_a_freeze_row(run1_out, choice_bars, rank_bars, tmp_path):
    repo = make_tree(tmp_path, run1_out, row=False)
    with pytest.raises(FZ.FreezeRefused, match=r"16 \(a\)"):
        run2(repo, choice_bars, rank_bars)


def _swap_pick(repo: Path) -> None:
    p = repo / F_REL
    fz = json.loads(p.read_text(encoding="utf-8"))
    run1 = pd.read_csv(repo / R1_REL)
    cat = fz["picks"][0]["category"]
    alt = run1[(run1["category"] == cat) & (run1["variant"] != fz["picks"][0]["variant"])].iloc[0]["variant"]
    fz["picks"][0]["variant"] = str(alt)
    p.write_bytes(FZ.freeze_bytes(fz)[0])


def test_run2_refuses_a_freeze_file_edited_after_run1(run1_out, choice_bars, rank_bars, tmp_path):
    repo = make_tree(tmp_path, run1_out, edit=_swap_pick)          # the row pins the edited file
    with pytest.raises(FZ.FreezeRefused, match=r"16 \(d\)"):
        run2(repo, choice_bars, rank_bars)


def test_run2_refuses_a_consistent_forgery_of_the_picks(run1_out, choice_bars, rank_bars, tmp_path):
    def forge(repo):
        _swap_pick(repo)
        m = repo / M1_REL
        js = json.loads(m.read_text(encoding="utf-8"))
        js["parameters"]["freeze_sha256"] = FZ.sha256_lf((repo / F_REL).read_bytes())
        m.write_bytes((json.dumps(js, sort_keys=True, indent=1) + "\n").encode("utf-8"))

    repo = make_tree(tmp_path, run1_out, edit=forge)
    with pytest.raises(FZ.FreezeRefused, match=r"16 \(e\)"):
        run2(repo, choice_bars, rank_bars)


def test_run2_refuses_freeze_and_manifest_edited_together(run1_out, choice_bars, rank_bars, tmp_path):
    repo = make_tree(tmp_path, run1_out)                            # the row pins the files as run 1 wrote them
    fz = json.loads((repo / F_REL).read_text(encoding="utf-8"))
    rl3 = next(k for k in fz["stage_a"]["cutoffs"] if k.startswith("rl3:"))
    old = fz["stage_a"]["cutoffs"][rl3]
    fz["stage_a"]["cutoffs"][rl3] = T.RL3_CUTOFFS[0] if old != T.RL3_CUTOFFS[0] else T.RL3_CUTOFFS[1]
    (repo / F_REL).write_bytes(FZ.freeze_bytes(fz)[0])
    js = json.loads((repo / M1_REL).read_text(encoding="utf-8"))
    js["parameters"]["stage_a"]["cutoffs"][rl3] = fz["stage_a"]["cutoffs"][rl3]
    js["parameters"]["freeze_sha256"] = FZ.sha256_lf((repo / F_REL).read_bytes())
    (repo / M1_REL).write_bytes((json.dumps(js, sort_keys=True, indent=1) + "\n").encode("utf-8"))
    _git(repo, "add", "-A")
    _git(repo, "commit", "-q", "-m", "edit both")
    with pytest.raises(FZ.FreezeRefused):
        run2(repo, choice_bars, rank_bars)
    # and with a row re-pinning both: the recomputed cutoff differs (16 (e))
    log = (repo / "DECISIONS.md").read_text(encoding="utf-8")
    log += _row({rel: FZ.sha256_lf((repo / rel).read_bytes()) for rel in (F_REL, R1_REL, M1_REL)}, "E-1000")
    log = "".join(ln + "\n" for ln in log.splitlines() if not ln.startswith("| E-999 |"))
    (repo / "DECISIONS.md").write_bytes(log.encode("utf-8"))
    _git(repo, "add", "-A")
    _git(repo, "commit", "-q", "-m", "re-pin")
    with pytest.raises(FZ.FreezeRefused, match=r"16 \(e\)"):
        run2(repo, choice_bars, rank_bars)


def test_run2_refuses_a_variant_not_frozen(run1_out, choice_bars, rank_bars, tmp_path):
    repo = make_tree(tmp_path, run1_out)
    frozen = [p["variant"] for p in FZ.read_freeze(repo / F_REL)["picks"]]
    extra = next(v.id for v in TSS.variants() if v.id not in frozen)
    with pytest.raises(RN.RunRefused, match="not named in the freeze file"):
        run2(repo, choice_bars, rank_bars, variants=frozen + [extra])


def test_run2_refuses_a_subset_or_reorder_of_the_picks(run1_out, choice_bars, rank_bars, tmp_path):
    """The red team's m-1: a frozen pick dropped (or the picks reordered) before the ranking read refuses, and the
    list's guard refuses a run 2 file whose pick rows are not the freeze file's."""
    repo = make_tree(tmp_path, run1_out)
    freeze = FZ.read_freeze(repo / F_REL)
    frozen = [p["variant"] for p in freeze["picks"]]
    assert len(frozen) >= 2, "the synthetic run froze fewer than two picks: the reorder below would be untested"
    for asked in (frozen[:-1], frozen[::-1]):
        with pytest.raises(RN.RunRefused, match="every frozen pick"):
            run2(repo, choice_bars, rank_bars, variants=asked)
    frame, want, ids = _list_frame()
    pick_ids = list(frame.loc[frame["section"] == "pick", "variant"])
    fz = {"picks": [{"variant": v} for v in pick_ids]}
    assert FZ.check_list(frame, fz) == want
    for bad in ({"picks": [{"variant": v} for v in pick_ids[:-1]]}, {"picks": [{"variant": v} for v in pick_ids[::-1]]}):
        with pytest.raises(FZ.FreezeRefused, match="pick rows"):
            FZ.check_list(frame, bad)


def _edit_pick(field: str):
    """A forgery of one pick's own copy of a stage A field, stage_a untouched; the manifest's freeze sha256 and the
    row (make_tree) re-pinned consistently -- the red team's B-2."""
    def edit(repo: Path) -> None:
        p = repo / F_REL
        fz = json.loads(p.read_text(encoding="utf-8"))
        pk = fz["picks"][0]
        if field == "cutoff":
            ticket = [q for q in fz["picks"] if q["cutoff"] is not None]
            pk = ticket[0] if ticket else pk
            pk["cutoff"] = T.RL3_CUTOFFS[0] if pk["cutoff"] != T.RL3_CUTOFFS[0] else T.RL3_CUTOFFS[1]
        else:
            s = next(k for k, x in pk["k_values"].items() if x is not None)
            pk["k_values"][s] = float(pk["k_values"][s]) * 0.5
        p.write_bytes(FZ.freeze_bytes(fz)[0])
        m = repo / M1_REL
        js = json.loads(m.read_text(encoding="utf-8"))
        js["parameters"]["freeze_sha256"] = FZ.sha256_lf(p.read_bytes())
        m.write_bytes((json.dumps(js, sort_keys=True, indent=1) + "\n").encode("utf-8"))
    return edit


@pytest.mark.parametrize("field", ["cutoff", "k_values"])
def test_run2_refuses_a_picks_own_field_edited(run1_out, choice_bars, rank_bars, tmp_path, field):
    """The red team's B-2: a pick's own cutoff or k edited (stage_a untouched; freeze, manifest and row consistent)
    passes (a) to (d), the picks' ids and stage A's fields, and is refused by the per-pick recompute -- before any
    ranking-year read (the ledger holds no ts_rank line)."""
    repo = make_tree(tmp_path, run1_out, edit=_edit_pick(field))
    door = make_door(choice_bars, rank_bars)
    with pytest.raises(FZ.FreezeRefused, match=r"16 \(e\).*does not equal its recomputation"):
        run2(repo, choice_bars, rank_bars, door=door)
    assert not [x for x in door.ledger() if x["purpose"] == TSS.TS_RANK]


def test_pick_records_come_from_stage_a(run1_out):
    """Run 1's frozen picks are `pick_record` of its stage A, field for field (what run 2 recomputes)."""
    fz = FZ.read_freeze(run1_out[0]["freeze"])
    RN.check_pick_fields(fz, fz["stage_a"])


def test_run2_refuses_a_trade_session_outside_the_ranking_years():
    for d in ("2021-12-31", "2023-12-30", "2024-01-02"):
        with pytest.raises(TR.RankingYearsRefused):
            RN.check_trade_session(d)
    RN.check_trade_session("2022-01-03")


def test_the_once_rule_and_the_recompute_at_the_door():
    door = TR.LedgerDoor(lambda a, b: pd.DataFrame())
    with pytest.raises(TR.TSReadRefused, match="not ledgered"):
        door.rank(declaration=TSS.DECLARATION_REL, categories=["vwap"], run="r", freeze_rel="f", freeze_sha256="x",
                  what="t")
    g = door.choose(declaration=TSS.DECLARATION_REL, run="r", role="recompute", what="t")
    with pytest.raises(TR.TSReadRefused, match="not finished"):
        door.rank(declaration=TSS.DECLARATION_REL, categories=["vwap"], run="r", freeze_rel="f", freeze_sha256="x",
                  what="t")
    door.finish(g)
    with pytest.raises(TR.TSReadRefused):
        door.choose(declaration=TSS.DECLARATION_REL, run="r", role="recompute", what="again")
    rk = door.rank(declaration=TSS.DECLARATION_REL, categories=["vwap"], run="r", freeze_rel="f", freeze_sha256="x",
                   what="t")
    assert TR.is_rank_grant(rk)
    later = TR.LedgerDoor(lambda a, b: pd.DataFrame(), ledger=door.ledger())
    g2 = later.choose(declaration="prereg/F-99_later.md", run="r9", role="recompute", what="t")
    later.finish(g2)
    with pytest.raises(TR.TSReadRefused, match="already ranked"):
        later.rank(declaration="prereg/F-99_later.md", categories=["vwap", "gap"], run="r9", freeze_rel="f",
                   freeze_sha256="x", what="t")
    # a ts_choose read after the run's ranking grant
    d3 = TR.LedgerDoor(lambda a, b: pd.DataFrame())
    g3 = d3.choose(declaration=TSS.DECLARATION_REL, run="r3", role="recompute", what="t")
    d3.finish(g3)
    d3.rank(declaration=TSS.DECLARATION_REL, categories=["gap"], run="r3", freeze_rel="f", freeze_sha256="x", what="t")
    with pytest.raises(TR.TSReadRefused):
        d3.choose(declaration=TSS.DECLARATION_REL, run="r3", role="recompute", what="late")
    d4 = TR.LedgerDoor(lambda a, b: pd.DataFrame())
    g4 = d4.choose(declaration=TSS.DECLARATION_REL, run="r4", role="recompute", what="t")
    d4._ranked_runs.add("r4")                                       # the grant raced past: its read is still refused
    with pytest.raises(TR.TSReadRefused):
        d4.bars(g4, TSS.CHOICE_START, TSS.CHOICE_END)


# ------------------------------------------------------------------------------------------------ the list's guard


def _list_frame():
    ids = ["pdhl:market:break:k1:1", "vwap:session:1:beyond:revert:k1:1", "sweep:pd:5:fade:k1:1",
           "p14:with:market:day:k1:1", "rl3:on:fade:k1:1", "gap:0.25:fill:k1:1"]
    vals = [(0.10, 0.01), (0.20, 0.02), (0.05, 0.10), (0.30, 0.03), (0.15, 0.01), (0.25, 0.01)]
    rows = [{"section": "pick", "variant": v, "w": 1.0, "trades": 300, "e_bar": e, "se": s, "passes": True,
             "rank": np.nan} for v, (e, s) in zip(ids, vals)]
    want = [ids[3], ids[5], ids[1], ids[4]]
    rows += [{"section": "list", "variant": v, "rank": k + 1} for k, v in enumerate(want)]
    return pd.DataFrame(rows), want, ids


def test_the_lists_guard():
    frame, want, ids = _list_frame()
    assert FZ.check_list(frame) == want
    swapped_in = frame.copy()
    swapped_in.loc[swapped_in["variant"].eq(want[3]) & swapped_in["section"].eq("list"), "variant"] = ids[0]
    order = frame.copy()
    li = order.index[order["section"] == "list"]
    order.loc[li[0], "variant"], order.loc[li[1], "variant"] = want[1], want[0]
    fifth = pd.concat([frame, pd.DataFrame([{"section": "list", "variant": ids[0], "rank": 5}])], ignore_index=True)
    for bad in (swapped_in, order, fifth):
        with pytest.raises(FZ.FreezeRefused):
            FZ.check_list(bad)
