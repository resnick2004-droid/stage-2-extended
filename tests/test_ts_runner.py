"""Q-294, Q-296: the trigger screen's runner, count guard, freeze guards and list guard (`extended/ts_runner.py`,
`extended/ts_freeze.py`, `extended/ts_reader.py`; F-15 sections 6, 9, 16 and 17), on synthetic bars, a fake door and
a synthetic git tree in a temporary folder -- never a real bar, never `results/`.

What is held (section 17's list, each with its planted defect):
* **the count guard**: the run's variant list is section 6's grids x the two brackets, id for id, in order, each
  exposed -- refused with one missing, one added, two swapped, one not exposed, a variant at w = 1.5 or w = 2, a third
  bracket per k, and when the declaration's table is planted with a miscount;
* **run 1** end to end under a fake `ts_choose` door: every one of the 124 variants on the result file with its e_bal
  columns, the picks the choice rule gives on that file, the freeze file's sha256 in run 1's manifest, the door's
  ledger line finished; the calibration gate called before any grant (a refusing gate leaves the ledger empty); run 1
  refuses any session after 2021-12-31 (the door's confinement and the runner's own check);
* **run 2's refusals** on a synthetic git tree: no freeze row; a freeze file edited after run 1 (a pick swapped, the row
  re-pinned: its sha256 differs from run 1's manifest); a freeze file, manifest and row forged consistently whose picks
  differ from those recomputed from run 1's result file; the freeze file and run 1's manifest edited together (a
  different `rl3` cutoff); a second run 2 after a first one's ledger line (completed, and crashed); a later
  declaration's `ts_rank` of a category already ranked; a run 2 whose `ts_choose` recompute is not ledgered, not
  finished, or read after the ranking grant; a variant not in the freeze file; a trade session outside 2022-01-03 to
  2023-12-29 -- and a clean run 2 that passes them all and writes its short list;
* **the list's guard**: a short list whose membership or order differs from section 9's rule on the file's own pick
  rows (a pick swapped in, two swapped in order, a fifth added, a `p14` pick ranked in, a pick listed on its pooled
  e_bar with e_bal at or below zero), a gap flag dropped, a place changed, or a row whose `passes` its per-side counts
  do not give, refuses.

Seeds: stream 1 of F-15's block (section 14), i fixed here per series.
"""
from __future__ import annotations

import json
import math
import os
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
F_REL, R1_REL, M1_REL = f"results/{RN.FREEZE_NAME}", f"results/{RN.RUN1_NAME}.csv", \
    f"results/{RN.RUN1_NAME}.manifest.json"
#: a unit test's calibration gate (synthetic bars only; the real gate, `ts_runner.check_calibration`, is held by
#: tests/test_ts15_build.py in a process of its own)
GATE = (lambda: {"calibration": "a unit test's gate (synthetic bars)", "sha256": "0" * 64})
#: the variants ledger's rows each run wrote (a unit test's writer: never the vendored one in the test runner)
VARIANT_ROWS: list[dict] = []


def fake_variants(rows, folder):
    VARIANT_ROWS.append({"folder": str(folder), "rows": [dict(r) for r in rows]})
    return Path(folder) / "variants.jsonl"



# ------------------------------------------------------------------------------------------------ the count guard


def test_count_guard():
    vs = TSS.variants()
    ids = [v.id for v in vs]
    assert len(ids) == 124 and len(TSS.settings()) == 62 and TSS.WS == (1.0,)
    assert all(i.endswith((":k1:1", ":k2:1")) for i in ids)
    TSS.check_count(ids, [True] * len(ids))
    w15 = [i[:-1] + "1.5" if i.endswith(":k1:1") else i for i in ids]           # a variant at w = 1.5 in place
    third = [x for i in ids for x in (i, i[:-1] + "2")]                       # a third bracket per k (w = 2)
    for bad in (ids[:-1], ids + ["vwap:session:4:beyond:revert:k1:1"], [ids[1], ids[0]] + ids[2:],
                ids + ["pdhl:market:break:k1:1.5"], ids + ["pdhl:market:break:k2:2"], w15, third):
        with pytest.raises(TSS.ScreenRefused):
            TSS.check_count(bad)
    with pytest.raises(TSS.ScreenRefused):
        TSS.check_count(ids, [True] * 123 + [False])
    with pytest.raises(KeyError):
        TSS.variant_id("pdhl", ["market", "break"], "k1", 2.0)                    # no label for another w
    text = TSS.declaration_text()
    TSS.check_count(ids, text=text)
    for planted in (text.replace("| 2 x 3 x 2 x 2 | 24 | 48 | 48 |", "| 2 x 3 x 2 x 2 | 24 | 46 | 46 |"),
                    text.replace("| 2 x 3 x 2 x 2 | 24 | 48 | 48 |", "| 2 x 3 x 2 x 2 | 24 | 144 | 144 |"),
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
    st = log.stat()                       # same size as the log before it: give it its own mtime, or the
    os.utime(log, ns=(st.st_atime_ns, st.st_mtime_ns + 1_000_000_000))  # (path, mtime, size) cache serves the old text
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
    freeze, a short list forms and the flow below is exercised; K1's per-side line likewise, and the ranking half's
    years are the one year the synthetic ranking series reaches (e_bal over 2022 alone: with 2023 named and no trade
    in it, no variant has an e_bal)."""
    mp.setattr(TSS, "K1_TRADES", 0)
    mp.setattr(TSS, "K1_SIDE", 0)
    mp.setattr(TSS, "K2_FLAT_MAX", 1.0)
    mp.setattr(TSS, "RANK_YEARS", ("2022",))     # the synthetic ranking series ends in 2022-02: e_bal over 2022 alone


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
        res = RN.run1(door, fake_providers(), writer_to(out), run="run1-test", out_dir=out, gate=GATE,
                       variants_writer=fake_variants)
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
    for col in ("e_bal", "e_bal_2020", "e_bal_2021", "se", "se_s", "se_w", "n_eff", "e_bar", "se_pooled",
                "trades_long_2020", "trades_short_2021", "e_long_2020", "held_short_2021", "held_per_stop_long_2020",
                "mu_2020", "mu_2021", "gap_stops", "gap_share", "e_bal_gap", "unread_flat_n", "unread_flat_excess",
                "trades_single", "e_bal_single", "p_lb", "aside_no_ceiling", "trades_t1"):
        assert col in frame.columns, col
    assert params["calibration"] == GATE() and set(params["year_drift"]) == {"2020", "2021"}
    assert (frame["e_bal_gap"].dropna() <= frame.loc[frame["e_bal_gap"].notna(), "e_bal"] + 1e-12).all()


def test_run1_calls_its_calibration_gate_before_any_read(choice_bars, rank_bars, tmp_path):
    """Section 17a's gate before run 1: a refusing gate refuses run 1 before the door grants anything."""
    door = make_door(choice_bars, rank_bars)

    def refuse():
        raise RN.RunRefused("REFUSED (stage 0): a planted failed calibration record")

    with pytest.raises(RN.RunRefused, match="stage 0"):
        RN.run1(door, fake_providers(), writer_to(tmp_path / "g"), run="gate", out_dir=tmp_path / "g", gate=refuse)
    assert door.ledger() == []
    assert RN.run1.__kwdefaults__["gate"] is None              # the default is check_calibration on this tree


def test_run1_refuses_after_the_choice_years(choice_bars, rank_bars, tmp_path):
    door = make_door(choice_bars, rank_bars)
    g = door.choose(declaration=TSS.DECLARATION_REL, run="x", role="run1", what="t")
    with pytest.raises(TR.RankingYearsRefused):
        door.bars(g, TSS.CHOICE_START, "2022-01-03")
    with pytest.raises(TR.RankingYearsRefused):
        RN._choice_check("2022-01-03")
    from extended import reader as R

    with pytest.raises(R.JudgedBlockSealed, match="clean run"):      # Q-294b: the reader's door, outside a clean run
        TR.production().choose(declaration=TSS.DECLARATION_REL, run="x", role="run1", what="t")


def _short_door(choice_bars, rank_bars, end="2021-01-15"):
    short = choice_bars[choice_bars["day"].astype(str) <= end].reset_index(drop=True)
    return make_door(short, rank_bars)


def _files(res) -> tuple[bytes, ...]:
    return tuple(Path(res[k]).read_bytes() for k in ("result", "manifest", "freeze", "trades"))


def test_run1_is_byte_identical_at_one_and_two_workers(choice_bars, rank_bars, tmp_path):
    """The lead's addition (2): run 1 at one worker and at two writes the same bytes (result, manifest, freeze), on
    six weeks of synthetic bars at the declared supply lines (no monkeypatch: a worker would not see it); the two
    workers' peak working sets are read."""
    out = {}
    peaks: dict[int, float] = {}
    for w in (1, 2):
        out[w] = RN.run1(_short_door(choice_bars, rank_bars), fake_providers(), writer_to(tmp_path / f"w{w}"),
                         run="run1-workers", out_dir=tmp_path / f"w{w}", workers=w, peaks=peaks if w == 2 else None,
                         gate=GATE, variants_writer=fake_variants)
    assert _files(out[1]) == _files(out[2])
    assert len(peaks) == 2 and all(math.isfinite(v) and v > 0 for v in peaks.values())


def test_staged_fallback(run1_out, choice_bars, rank_bars, tmp_path):
    """The lead's addition (1), section 15's staged fallback (off by default): every setting at (k_1, w = 1), then
    the other bracket of each category's best four there; the record names the mode; the rows read equal the
    full run's for the same variants; the file's reads are checked (planted defects refuse)."""
    full = pd.read_csv(run1_out[0]["result"])
    with pytest.MonkeyPatch.context() as mp:
        _scale(mp)
        res = RN.run1(make_door(choice_bars, rank_bars), fake_providers(), writer_to(tmp_path / "s"),
                      run="run1-test", out_dir=tmp_path / "s", staged=True, gate=GATE,
                      variants_writer=fake_variants)
        frame = pd.read_csv(res["result"])
        params = read_params(res["manifest"])
        assert params["mode"] == "staged" and params["variants_read"] == len(frame) < 124
        assert read_params(run1_out[0]["manifest"])["mode"] == "full"
        assert (frame["stage"] == 1).sum() == 62 and (frame["stage"] == 2).sum() > 0
        best = ST.staged_settings(FZ.run1_rows(frame[frame["stage"] == 1]))
        assert all(sum(1 for b in best if b.startswith(c + ":")) <= 4 for c in TSS.CATEGORIES)
        assert (frame["stage"] == 2).sum() == 1 * len(best)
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
    # a forged `passes` (a variant below K1's per-side line marked passing) refuses the recompute
    with pytest.MonkeyPatch.context() as mp:
        _scale(mp)
        mp.setattr(TSS, "K1_SIDE", 10 ** 6)
        with pytest.raises(FZ.FreezeRefused, match="recomputed from its counts"):
            FZ.run1_rows(full)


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
                       manifest_rel=M1_REL, variants=variants, gate=GATE)


def test_clean_run2_ranks_and_lists(run1_out, choice_bars, rank_bars, tmp_path):
    repo = make_tree(tmp_path, run1_out)
    door = make_door(choice_bars, rank_bars)
    out = run2(repo, choice_bars, rank_bars, door=door)
    frame = out["frame"]
    with pytest.MonkeyPatch.context() as mp:
        _scale(mp)
        assert FZ.check_list(frame) == out["short_list"] and 1 <= len(out["short_list"]) <= TSS.N_LIST
    assert all(by_cat in TSS.LIST_CATEGORIES for by_cat in
               frame.loc[frame["variant"].isin(out["short_list"]) & frame["section"].eq("pick"), "category"])
    assert "gap_flag" in frame.columns and "place" in frame.columns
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


def _pick_row(v: str, e_bal: float, se: float, *, e_bar: float | None = None, e_bal_gap: float | None = None,
              years=TSS.RANK_YEARS) -> dict:
    """A pick row of run 2's file as `summary` writes it: 150 trades a year, 75 a side, K2 and K3 holding."""
    var = next(x for x in TSS.variants() if x.id == v)
    r = {"section": "pick", "variant": v, "category": var.category, "w": 1.0, "trades": 150 * len(years),
         "e_bal": e_bal, "se": se, "e_bar": e_bal if e_bar is None else e_bar,
         "e_bal_gap": e_bal if e_bal_gap is None else e_bal_gap, "k2": True, "k3": True, "passes": True,
         "rank": np.nan, "gap_flag": np.nan}
    for y in years:
        r.update({f"trades_{y}": 150, f"trades_long_{y}": 75, f"trades_short_{y}": 75})
    return r


def _list_frame():
    ids = ["pdhl:market:break:k1:1", "vwap:session:1:beyond:revert:k1:1", "sweep:pd:5:fade:k1:1",
           "p14:with:market:day:k1:1", "rl3:on:fade:k1:1", "gap:0.25:fill:k1:1"]
    vals = [(0.10, 0.01), (0.20, 0.02), (0.05, 0.10), (0.30, 0.03), (0.15, 0.01), (0.25, 0.01)]
    rows = [_pick_row(v, e, s) for v, (e, s) in zip(ids, vals)]
    rows[0]["e_bal_gap"] = -0.01                                  # pdhl's e_bal falls below zero under the rebook
    # scores (e_bal - SE) / 2: p14 0.135 and rl3 0.07 never listed; gap 0.12, vwap 0.09, pdhl 0.045, sweep -0.025
    places = {ids[3]: 1, ids[5]: 2, ids[1]: 3, ids[4]: 4, ids[0]: 5, ids[2]: 6}
    for r in rows:
        r["place"] = places[r["variant"]]
    want = [ids[5], ids[1], ids[0], ids[2]]
    flags = {ids[5]: False, ids[1]: False, ids[0]: True, ids[2]: False}
    rows += [{"section": "list", "variant": v, "rank": k + 1, "gap_flag": flags[v]} for k, v in enumerate(want)]
    return pd.DataFrame(rows), want, ids


def test_the_lists_guard():
    frame, want, ids = _list_frame()
    assert FZ.check_list(frame) == want
    lst = frame["section"].eq("list")
    pk = frame["section"].eq("pick")
    swapped_in = frame.copy()
    swapped_in.loc[swapped_in["variant"].eq(want[3]) & lst, "variant"] = "vsurge:0.95:with:k1:1"
    order = frame.copy()
    li = order.index[lst]
    order.loc[li[0], "variant"], order.loc[li[1], "variant"] = want[1], want[0]
    fifth = pd.concat([frame, pd.DataFrame([{"section": "list", "variant": ids[4], "rank": 5, "gap_flag": False}])],
                      ignore_index=True)
    p14_in = frame.copy()                                          # a p14 pick (the best score) ranked into the list
    p14_in.loc[li, "variant"] = [ids[3]] + want[:3]
    p14_in.loc[li, "gap_flag"] = [False, False, False, True]
    pooled = frame.copy()                                          # listed on its pooled e_bar, its e_bal below zero
    pooled.loc[pk & pooled["variant"].eq(want[3]), ["e_bal", "e_bar"]] = [-0.01, 0.30]
    flag = frame.copy()                                            # a gap flag dropped
    flag.loc[lst & flag["variant"].eq(ids[0]), "gap_flag"] = False
    place = frame.copy()                                           # p14's place not the rule's
    place.loc[pk & place["variant"].eq(ids[3]), "place"] = 3
    forged = frame.copy()                                          # passes kept with 49 shorts in 2023
    forged.loc[pk & forged["variant"].eq(want[0]), "trades_short_2023"] = 49
    for name, bad in (("swapped in", swapped_in), ("order", order), ("fifth", fifth), ("p14 ranked in", p14_in),
                      ("listed on the pooled e_bar", pooled), ("gap flag dropped", flag), ("place", place),
                      ("passes forged", forged)):
        with pytest.raises(FZ.FreezeRefused):
            FZ.check_list(bad)
        assert name
    # the pooled pick's own row, with its list place removed, is a consistent file: e_bal decides, not e_bar
    ok = pooled[~(lst & pooled["variant"].eq(want[3]))].copy()
    ok.loc[pk & ok["variant"].eq(want[3]), "place"] = np.nan
    assert FZ.check_list(ok) == want[:3]


# ------------------------------------------------------------------------------------------------ Q-294b


def test_run1_reporting_items(run1_out):
    """Section 12's reporting items (Q-294b), recomputed from the trade-level file: the dollars a variant and a year,
    the trade file's sha256 in the manifest, no price column, walk_net beside r0 on the picks only, and the variants
    ledger's rows (every variant, its exposure, the choice years)."""
    import hashlib

    from extended import price_levels as PL

    res, _door, _out = run1_out
    frame = pd.read_csv(res["result"])
    params = read_params(res["manifest"])
    trades = pd.read_csv(res["trades"])
    assert params["trades_name"] == RN.RUN1_TRADES and params["trades_sha256"] == hashlib.sha256(
        Path(res["trades"]).read_bytes()).hexdigest()
    assert "fill_price" not in trades.columns and {"usd_mnq", "usd_nq", "variant", "excess", "r0"} <= set(trades)
    assert PL.scan_path(res["trades"]) == []
    by = trades.groupby("variant")
    for _, r in frame[frame["trades"] > 0].iterrows():
        t = by.get_group(r["variant"])
        assert len(t) == r["trades"]
        for c in ("usd_mnq", "usd_nq"):
            assert r[f"{c}_sum"] == pytest.approx(t[c].sum()) and r[c] == pytest.approx(t[c].mean())
            for y in TSS.CHOICE_YEARS:
                ty = t[t["date"].astype(str).str[:4] == y]
                assert r[f"{c}_sum_{y}"] == pytest.approx(ty[c].sum())
    # the red team's m-5: every column within each volatility tercile, recomputed from the trade file
    lo, hi = FZ.read_freeze(res["freeze"])["stage_a"]["terciles"]
    tn = trades["trail_ny"].astype(float)
    bands = {1: tn <= lo, 2: (tn > lo) & (tn <= hi), 3: tn > hi}
    seen = 0
    for _, r in frame[frame["trades"] > 0].iterrows():
        t = trades["variant"] == r["variant"]
        for k, m in bands.items():
            tt = trades[t & m]
            assert r[f"trades_t{k}"] == len(tt)
            assert r[f"usd_nq_sum_t{k}"] == pytest.approx(tt["usd_nq"].sum())
            if len(tt):
                seen += 1
                assert r[f"win_rate_t{k}"] == pytest.approx((tt["kind"] == "t").mean())
                assert r[f"expectancy_r_t{k}"] == pytest.approx(tt["net_r"].mean())
                for c in (f"e_bal_t{k}", f"se_t{k}", f"rr_t{k}"):
                    assert c in frame.columns
    assert seen > 0
    picks = {p["variant"] for p in FZ.read_freeze(res["freeze"])["picks"]}
    assert frame.loc[frame["variant"].isin(picks), "walk_net_n"].notna().all()
    assert frame.loc[~frame["variant"].isin(picks), "walk_net_r"].isna().all()
    ok = frame[frame["variant"].isin(picks) & (frame["walk_net_n"] > 0)]
    assert len(ok) and ((ok["walk_net_r"] <= ok["r0_walked"] + 1e-9)
                        & (ok["walk_net_r"] >= ok["r0_walked"] - 2.0 / 8 - 1e-9)).all()
    got = [v for v in VARIANT_ROWS if v["rows"] and v["rows"][0]["params"]["run"] == "run1-test"
           and v["rows"][0]["params"]["role"] == "run1"]
    rows = got[0]["rows"]
    assert [r["params"]["variant"] for r in rows] == [v.id for v in TSS.variants()]
    assert all(r["params"]["exposed"] and r["params"]["years"] == list(TSS.CHOICE_YEARS)
               and r["label"] == RN.EXPOSED_LABEL for r in rows)


def test_run2_refuses_another_calibration(run1_out, choice_bars, rank_bars, tmp_path):
    """The red team's m-1: run 2 re-runs the gate and refuses unless run 1's manifest names the same record by
    sha256, before any grant."""
    repo = make_tree(tmp_path, run1_out)
    door = make_door(choice_bars, rank_bars)
    with pytest.MonkeyPatch.context() as mp:
        _scale(mp)
        with pytest.raises(RN.RunRefused, match="by sha256"):
            RN.run2(repo, door, fake_providers(), writer_to(repo / "x"), read_params, run="run2-test",
                    freeze_rel=F_REL, run1_rel=R1_REL, manifest_rel=M1_REL, gate=lambda: {"sha256": "f" * 64})
    assert door.ledger() == []


def test_run2_refuses_a_changed_reference_route(run1_out, choice_bars, rank_bars, tmp_path):
    """The red team's m-3: k*(1)'s reference route identity is frozen by run 1 (here none: the synthetic providers
    have none), and run 2 refuses any other before any grant."""
    from dataclasses import replace as dc_replace

    repo = make_tree(tmp_path, run1_out)
    assert "reference" in FZ.read_freeze(repo / F_REL) and read_params(repo / M1_REL)["reference"] is None
    door = make_door(choice_bars, rank_bars)
    prov = dc_replace(fake_providers(), reference=lambda: {"files": {"scripts/f13_pilot.py": "0" * 40}})
    with pytest.MonkeyPatch.context() as mp:
        _scale(mp)
        with pytest.raises(RN.RunRefused, match="reference route"):
            RN.run2(repo, door, prov, writer_to(repo / "x"), read_params, run="run2-test", freeze_rel=F_REL,
                    run1_rel=R1_REL, manifest_rel=M1_REL, gate=GATE)
    assert door.ledger() == []


def test_run2_reporting_items(run1_out, choice_bars, rank_bars, tmp_path):
    repo = make_tree(tmp_path, run1_out)
    out = run2(repo, choice_bars, rank_bars, run="run2-items")
    trades = pd.read_csv(out["trades"])
    picks = out["frame"][out["frame"]["section"] == "pick"]
    assert "fill_price" not in trades.columns
    assert len(trades) and trades["date"].astype(str).between(TSS.RANK_START, TSS.RANK_END).all()
    assert (trades.groupby("variant").size().reindex(picks["variant"]).fillna(0).to_numpy()
            == picks["trades"].to_numpy()).all()
    assert {"walk_net_r", "walk_net_n", "r0_walked", "usd_mnq", "usd_nq"} <= set(picks.columns)
    # the lead's ruling on m-4: run 2 writes no variants-ledger row (its picks are among run 1's 124)
    assert not [v for v in VARIANT_ROWS if v["rows"] and v["rows"][0]["params"]["run"] == "run2-items"]
