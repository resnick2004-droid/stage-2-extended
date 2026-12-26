"""The features study's signal library: held to its list, to a second calculation, and to closed bars only. Made-up bars throughout."""
from __future__ import annotations

import json
import subprocess
from datetime import date

import numpy as np
import pandas as pd
import pytest

from extended import features as F
from extended import signal_library as SL
from extended import synthetic_bars as sb
from scripts import signal_table as ST
from tests import signal_library_second as second

SEED = 990704


@pytest.fixture(scope="module")
def bars():
    return sb.generate(sb.Spec(date(2021, 1, 4), date(2021, 3, 12), seed=SEED))


@pytest.fixture(scope="module")
def first(bars):
    return SL.table(bars)


def _place(bars, days):
    """Each bar's (day number, minute)."""
    t = pd.to_datetime(bars.ts.to_numpy(), unit="s", utc=True).tz_convert(F.CHICAGO).tz_localize(None) + pd.Timedelta(hours=7)
    return np.searchsorted(days, t.normalize().strftime("%Y-%m-%d")), (t.hour * 60 + t.minute).to_numpy()


def test_the_list_has_150_signals_and_every_one_is_made(first):
    days, T = first
    ids = [r["id"] for r in SL.library()]
    assert len(ids) == len(set(ids)) == 150 and list(T) == ids
    assert all(x.dtype == np.int8 and x.shape == (len(days), 276) and set(np.unique(x)) <= {-1, 0, 1} for x in T.values())


def test_the_second_calculation_agrees_on_every_signal(bars, first):
    days, T = first
    d2, T2 = second.table(bars)
    assert list(d2) == days
    assert [i for i in T if not np.array_equal(T[i], T2[i])] == []


def test_the_two_agree_on_half_days_halts_and_a_jump_over_two_round_numbers(bars):
    """What the made-up bars never hold and 2020 and 2021 do: windows without a bar, and one minute that passes two multiples of 100."""
    days = SL.Day(bars).days
    d, m = _place(bars, days)
    x = bars.copy()
    cols = ["open", "high", "low", "close"]
    up = (d == 40) & (m >= 1000)
    x.loc[up, cols] += 250.0
    first = np.flatnonzero((d == 40) & (m == 1000))[0]
    x.loc[x.index[first], "low"] = x["close"].iloc[first - 1]                                            # the bar of the jump spans it
    x = x[~(np.isin(d, (22, 27, 33)) & (m >= 1080)) & ~((d == 36) & (m >= 300) & (m < 390))]
    T, T2 = SL.table(x)[1], second.table(x)[1]
    assert [i for i in T if not np.array_equal(T[i], T2[i])] == []
    D = SL.Day(x)
    assert (D.vol(5)[27] == 0).any() and not np.isnan(D.UV(5)[34:, 250]).any()
    at = SL._touch(D.H, D.L, D.C, np.stack(D.on, 1), 100.0, 0)[40, 1000]
    assert at == 1 and T["touch_rn100"][40, 200] == 1


def test_a_box_of_half_a_tick_goes_up():
    assert [SL.box_ticks(x) for x in (0.0, 0.124, 0.125, 2.125, 0.03 * 220.83333333333334, 2.12)] == [1, 1, 1, 9, 27, 8]


def test_round_two_by_hand(bars, first):
    """The two conditions, retold from the words with the second calculation's plain day, and what each keeps."""
    days = second.read_days(bars)
    trend, speed = SL.conditions(SL.Day(bars))
    past = [{s: d.hi(s, 60) - d.lo(s, 60) for s in second.READS} for d in days]
    for i, d in enumerate(days):
        start = d.o[d.minutes[0]]
        for k, s in enumerate(second.READS):
            u = second.median_before(past, i, s)
            assert trend[i, k] == second.sign(d.close(s) - start)
            assert speed[i, k] == (0 if np.isnan(u) or np.isnan(past[i][s]) else 1 if second.at_least(past[i][s], u) else -1)
    A = first[1]["brk_5"]
    T = SL.table(bars, ["brk_5"] + [f"brk_5|{c}" for c in SL.CONDITIONS])[1]
    assert np.array_equal(T["brk_5|with"], np.where(A == trend, A, 0)) and np.array_equal(T["brk_5|against"], np.where(A == -trend, A, 0))
    assert np.array_equal(T["brk_5|fast"], np.where(speed == 1, A, 0)) and np.array_equal(T["brk_5|quiet"], np.where(speed == -1, A, 0))
    assert all((x != 0).any() for x in T.values())


def test_a_vote_by_hand(first):
    A = np.stack(list(first[1].values()))
    w = np.random.default_rng(SEED).normal(0, 1, 150)
    V = SL.vote(A, w, 6.0)
    for d in (20, 41):
        was = 0
        for k in range(276):
            v = 0.0
            for i in range(150):
                v += w[i] * next((int(A[i, d, k - b]) for b in range(6) if k >= b and A[i, d, k - b]), 0)
            now = 0 if abs(v) < 6.0 else 1 if v > 0 else -1
            assert V[d, k] == (now if now != was else 0)
            was = now
    assert (V != 0).sum() > 50


def _peeks(bars, days, make, cuts) -> set:
    """The signals that change at or before a read when only bars stamped at or after it are changed."""
    d, m = _place(bars, days)
    base, out = make(bars), set()
    for day, s in cuts:
        after = (d > day) | ((d == day) & (m >= s))
        x = bars.copy()
        cols = ["open", "high", "low", "close"]
        f = np.exp(np.cumsum(np.random.default_rng(s).normal(0, 0.0006, int(after.sum()))))[:, None]
        x.loc[after, cols] = np.round(x.loc[after, cols].to_numpy() * f * 4) / 4
        x["high"], x["low"] = x[cols].max(axis=1), x[cols].min(axis=1)
        x.loc[after, "volume"] = x.loc[after, "volume"] * 3 + 1
        for y in (x, bars[~after]):
            got = make(y)
            out |= {i for i in base if not (np.array_equal(base[i][:day], got[i][:day]) and np.array_equal(base[i][day, :s // 5], got[i][day, :s // 5]))}
    return out


CUTS = [(30, 935), (33, 60), (40, 1000), (45, 1200)]


def test_no_signal_reads_a_bar_that_has_not_closed(bars, first):
    assert _peeks(bars, first[0], lambda b: SL.table(b)[1] | dict(zip(("trend", "speed"), SL.conditions(SL.Day(b)))), CUTS) == set()


def test_a_signal_that_peeks_one_bar_ahead_is_caught(bars, first):
    def peeking(b):
        D = SL.Day(b)
        ahead = np.concatenate([D.cff[:, 1:], D.cff[:, -1:]], 1)[:, SL.READS - 1]                  # the close of the bar stamped s
        return {"honest": np.sign(np.nan_to_num(D.r(1))).astype(np.int8), "peeks": np.sign(np.nan_to_num(ahead - D.c)).astype(np.int8)}
    assert _peeks(bars, first[0], peeking, CUTS) == {"peeks"}


def test_the_checking_years_stay_closed_without_committed_picks(tmp_path, monkeypatch):
    with pytest.raises(SystemExit, match="outside the repository"):
        ST.main(["--out", str(ST.ROOT / "x")])
    run = lambda *a: subprocess.run(["git", "-C", str(tmp_path), *a], check=True, capture_output=True)                                    # noqa: E731
    run("init"); run("config", "user.email", "t@t"); run("config", "user.name", "t")
    p = tmp_path / "picks.json"
    p.write_text(json.dumps({"picks": [{"signal": "brk_5"}]}))
    with pytest.raises(SystemExit, match="not committed"):
        ST.frozen(p)
    run("add", "."); run("commit", "-m", "x")
    assert ST.frozen(p)["picks"][0]["signal"] == "brk_5"
    names = [r["id"] for r in SL.library()]
    for body, ok in (({"picks": [{"signal": "brk_5|fast"}]}, True), ({"picks": [{"signal": "brk_5|slow"}]}, False), ({"picks": [{"signal": "v"}]}, False),
                     ({"picks": [{"signal": "v"}], "votes": {"v": {"signals": names, "weights": [0.0] * 150, "level": 1.0}}}, True),
                     ({"picks": [{"signal": "v"}], "votes": {"v": {"signals": names[::-1], "weights": [0.0] * 150, "level": 1.0}}}, False),
                     ({"picks": [{"signal": "brk_5"}], "votes": {"v": {"signals": names, "weights": [0.0] * 150, "level": 1.0}}}, False)):
        p.write_text(json.dumps(body)); run("add", "."); run("commit", "-m", "x")
        if ok:
            assert ST.frozen(p) == body
        else:
            with pytest.raises(SystemExit, match="REFUSED"):
                ST.frozen(p)
    p.write_text(json.dumps({"picks": [{"signal": "brk_10"}]}))
    with pytest.raises(SystemExit, match="not committed"):
        ST.frozen(p)
    asked = []
    monkeypatch.setattr(ST, "git", lambda f, *a: "" if a[0] == "status" else "abc")
    monkeypatch.setattr(ST.reader, "read_bars", lambda a, b: asked.append((a, b)) or (_ for _ in ()).throw(KeyboardInterrupt))
    with pytest.raises(KeyboardInterrupt):
        ST.main(["--out", str(tmp_path / "o")])
    assert asked == [("2020-01-02", "2021-12-31")]
