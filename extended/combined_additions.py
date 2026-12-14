"""Q-297b fix round 1, B-1 (the red team's build review; the lead's fix (a)): **the offers the combined family's news
rule admits that a registered baseline's table lacks**, produced by that baseline's own registered generator on the
search years' bars, so the baselines read on the family's calendar as the draft declares ("designs and baselines on
one calendar", section 1; section 4's contract-fit row "replaced, for designs and baselines alike, by the news rule").

**What each registered table excludes, and the generator that fills it** (`scripts/combined_baseline_additions.py`
counts them, light):
- **P-14** (`a3_brk30_cb20`): A1's walk finds events only on day kinds `n` and `b` (`atlas_walk.walk_days`), so a FOMC
  day (`o`) has none; `atlas_a3.cell_trades` drops a BLS day's events before 07:30 CT (`atlas_a3.CUT`). The additions:
  the FOMC days' events found by A1's own event code (`atlas_core.a_events`, A1's parameters and its prior-range state
  as `walk_days` keeps it) and the BLS days' cached events before the cut, walked by A3's own rung walk
  (`atlas_a3.walk_minutes` on the same bar arrays) and costed by `atlas_a3.cell_trades` itself, the day kind given to
  the vendored code as `n` so that neither exclusion applies and the row's true kind restored after.
- **P-15** (`rc_s100_all`) and **P-16** (`rc_s150_all`): the coin at the registered offered marks on A1's walked days,
  a BLS day's marks before 07:30 CT dropped, and for P-16 every BLS-day mark before 07:35 CT (D-533). The additions:
  `h4_coin_source.build_p16_i5_trades` (I-5's builder, held to P-16 bit for bit by I-5 and Q-213) at the baseline's stop
  and marks, the coin `resolved_coin.coin_table` over A1's days (as I-5 reads it), on the FOMC days and the BLS days
  with the cuts off, keeping the rows the registered table lacks.

**Faithful, checked in every build** (`Additions.identity`): the same generator run the same way on the BLS days'
rows the registered table **does** hold (P-14: the events at or after the cut; P-15, P-16: the marks the cuts keep)
must give those rows exactly, column for column -- else the build refuses (`AdditionRefused`). **P-14's event path
too** (Q-297b fix round 2, the red team's f-2): A1's event code as the FOMC days' additions call it (`a1_events` with
the carried prior-range state, `prior_ranges`) must reproduce A1's cached events of P-14's pattern on every normal and
BLS day of the build (`check_events`), or the build refuses -- the only path the FOMC days alone use is held to A1's
own output on the days that have it. The additions are
then cut by the rule like the registered rows (`registered_removals`) and keyed, faced and blocked like them
(`h4_rebaseline.registered_parts`).

Every function here is handed the bars' arrays; none opens a file. Early closes stay out (the void calendar, for
designs and baselines alike): not additions.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Callable, Mapping, Sequence

import numpy as np
import pandas as pd

TASK = "Q-297b"
#: the day kinds A1's day table carries: normal, BLS report day, FOMC day, early close
NORMAL, BLS, FOMC, EARLY = "n", "b", "o", "e"


class AdditionRefused(RuntimeError):
    """The registered generator does not reproduce the registered rows, or an addition cannot be placed."""


@dataclass
class Additions:
    """A baseline's additions (`table`, the registered table's columns) and the in-build identity (`identity`: the
    rows compared and the differences found)."""

    table: pd.DataFrame
    identity: dict[str, Any] = field(default_factory=dict)


def _frame_rows(t: pd.DataFrame, cols: Sequence[str]) -> list[str]:
    if not len(t):
        return []
    return t[list(cols)].to_csv(index=False, header=False, float_format="%.17g").splitlines()


def same_rows(got: pd.DataFrame, want: pd.DataFrame) -> list[str]:
    """Problems between two tables of the same rows (sorted by date, entry, decision and side; every column)."""
    probs = []
    if set(got.columns) != set(want.columns):
        probs.append(f"columns differ: {sorted(set(got.columns) ^ set(want.columns))[:6]}")
        return probs
    key = [c for c in ("date", "entry_t", "decision_slot_minutes", "side") if c in want.columns]
    a = got.sort_values(key, kind="stable").reset_index(drop=True)
    b = want.sort_values(key, kind="stable").reset_index(drop=True)
    if len(a) != len(b):
        probs.append(f"{len(a)} rows against {len(b)}")
        return probs
    ra, rb = _frame_rows(a, list(want.columns)), _frame_rows(b, list(want.columns))
    bad = [i for i, (x, y) in enumerate(zip(ra, rb)) if x != y]
    if bad:
        probs.append(f"{len(bad)} rows differ (first at {bad[0]})")
    return probs


def _relabel(kinds: Mapping[str, str], days: Sequence[str]) -> pd.DataFrame:
    return pd.DataFrame({"date": [str(d) for d in days], "day_kind": [NORMAL] * len(days)})


def _restore_kind(t: pd.DataFrame, kinds: Mapping[str, str]) -> pd.DataFrame:
    if len(t) and "day_kind" in t.columns:
        t = t.copy()
        t["day_kind"] = t["date"].astype(str).map(lambda d: kinds[str(d)])
    return t


def _conform(t: pd.DataFrame, like: pd.DataFrame, pad: Callable[[pd.DataFrame, Sequence[float]], pd.DataFrame],
             keys: Sequence[float]) -> pd.DataFrame:
    """The table padded to the registered R keys and in the registered table's column order (refused otherwise)."""
    if not len(t):
        return like.iloc[0:0].copy()
    t = pad(t, keys)
    if set(t.columns) != set(like.columns):
        raise AdditionRefused(f"REFUSED: the additions' columns differ from the registered table's: "
                              f"{sorted(set(t.columns) ^ set(like.columns))[:6]}")
    return t[list(like.columns)].astype(like.dtypes.to_dict(), errors="ignore")


# ------------------------------------------------------------------------------------------------ P-14


def prior_ranges(days: Sequence[str], arrays: Callable[[str], tuple], kinds: Mapping[str, str], *,
                 rth_range: Callable[..., Any], rth_open: int, c_flat: int) -> dict[str, Any]:
    """Each day's prior RTH range as A1's `walk_days` carries it: the last earlier day's (any kind but `x`) range that
    is not None, in the day list's order."""
    out, prior = {}, None
    for d in days:
        out[str(d)] = prior
        if kinds.get(str(d)) == "x":
            continue
        o, h, l, c = arrays(str(d))
        rng = rth_range(*[[None if np.isnan(x) else float(x) for x in a] for a in (o, h, l)], rth_open, c_flat)
        if rng is not None:
            prior = rng
    return out


def a1_events(days: Sequence[str], arrays: Callable[[str], tuple], P: Mapping[str, Any], priors: Mapping[str, Any],
              a_events: Callable[..., Any]) -> pd.DataFrame:
    """A1's events on `days` (its own event code `a_events`, its parameters `P`, each day's prior range): date,
    pattern, slot, side."""
    rows = []
    for d in days:
        o, h, l, c = arrays(str(d))
        q = dict(P)
        q["prior"] = priors.get(str(d))
        lists = [[None if np.isnan(x) else float(x) for x in a] for a in (o, h, l, c)]
        for pid, t, s in a_events(*lists, q):
            rows.append((str(d), int(pid), int(t), int(s)))
    return pd.DataFrame(rows, columns=["date", "pattern", "slot", "side"])


EVENT_COLUMNS = ("date", "pattern", "slot", "side")


def check_events(got: pd.DataFrame, cached: pd.DataFrame, days: Sequence[str], pid: int) -> dict[str, Any]:
    """f-2: A1's events of pattern `pid` on `days` by `a1_events` (`got`) against A1's cached events (`cached`), the
    four columns `EVENT_COLUMNS` (date as text, the rest whole numbers), every row; refused on any difference."""
    on = {str(d) for d in days}

    def norm(t: pd.DataFrame) -> pd.DataFrame:
        missing = [c for c in EVENT_COLUMNS if c not in t.columns]
        if missing:
            raise AdditionRefused(f"REFUSED (f-2): an event table lacks {missing}")
        t = t[list(EVENT_COLUMNS)].copy()
        t["date"] = t["date"].astype(str).str[:10]
        for c in EVENT_COLUMNS[1:]:
            t[c] = t[c].astype(int)
        return t[(t["pattern"] == int(pid)) & t["date"].isin(on)].reset_index(drop=True)

    a, b = norm(got), norm(cached)
    probs = same_rows(a, b)
    if probs:
        raise AdditionRefused(f"REFUSED (f-2, P-14): A1's event code with the carried prior range does not reproduce "
                              f"A1's cached events on the normal and BLS days: {probs}")
    return {"events_compared": int(len(b)), "event_days": len(on)}


def p14_rows(events: pd.DataFrame, days: Sequence[str], kinds: Mapping[str, str], arrays: Callable[[str], tuple], *,
             pid: int, walk_minutes: Callable[..., pd.DataFrame], cell_trades: Callable[..., pd.DataFrame],
             delay: int, tick: float, stops: Sequence[int], rrs: Sequence[float], cell_args: Mapping[str, Any]
             ) -> pd.DataFrame:
    """P-14's rows for `events` on `days` by its registered generator: the minutes walked by A3's rung walk, costed by
    `atlas_a3.cell_trades` with every day given as `n` (no exclusion applies), the true day kind restored."""
    ev = events[events["pattern"].astype(int) == int(pid)]
    ev = ev[ev["date"].astype(str).isin(set(str(d) for d in days))]
    if not len(ev):
        return pd.DataFrame()
    mins = ev[["date", "slot"]].drop_duplicates().assign(day_kind=NORMAL)
    mins = mins.sort_values(["date", "slot"], kind="stable").reset_index(drop=True)
    walks = walk_minutes(mins, arrays, int(delay), float(tick), tuple(stops), tuple(rrs))
    t = cell_trades(ev, walks, _relabel(kinds, sorted(set(ev["date"].astype(str)))), int(pid), **cell_args)
    return _restore_kind(t, kinds)


def p14_additions(*, t_raw: pd.DataFrame, days: Sequence[str], kinds: Mapping[str, str], arrays: Callable[[str], tuple],
                  cached_events: pd.DataFrame, fomc_events: pd.DataFrame, cut: int, gen: Mapping[str, Any],
                  pad: Callable, keys: Sequence[float]) -> Additions:
    """P-14's additions: the FOMC days' events (`fomc_events`, A1's code on the bars) and the BLS days' cached events
    before the cut, by `p14_rows`; the identity: the BLS days' cached events at or after the cut by the same path equal
    the registered table's rows on those days."""
    bls = [d for d in days if kinds.get(str(d)) == BLS]
    fomc = [d for d in days if kinds.get(str(d)) == FOMC]
    ev_b = cached_events[cached_events["date"].astype(str).isin(set(bls))]
    pre = ev_b[ev_b["slot"].astype(int) < int(cut)]
    post = ev_b[ev_b["slot"].astype(int) >= int(cut)]
    got_post = _conform(p14_rows(post, bls, kinds, arrays, **gen), t_raw, pad, keys)
    want_post = t_raw[t_raw["date"].astype(str).isin(set(bls))]
    probs = same_rows(got_post, want_post)
    if probs:
        raise AdditionRefused(f"REFUSED (B-1's identity, P-14): the registered generator does not reproduce the BLS "
                              f"days' registered rows: {probs}")
    add = pd.concat([p14_rows(pre, bls, kinds, arrays, **gen), p14_rows(fomc_events, fomc, kinds, arrays, **gen)],
                    ignore_index=True)
    add = _conform(add, t_raw, pad, keys)
    return Additions(add.sort_values(["date", "entry_t"], kind="stable").reset_index(drop=True),
                     {"baseline": "p14", "rows_compared": int(len(want_post)), "problems": probs,
                      "fomc_days": len(fomc), "bls_days": len(bls)})


# ------------------------------------------------------------------------------------------------ P-15, P-16


def coin_additions(name: str, *, t_raw: pd.DataFrame, days: Sequence[str], kinds: Mapping[str, str],
                   arrays: Callable[[str], tuple], marks: Sequence[int], coins: Mapping[tuple[str, int], int],
                   cut: int, clear: int | None, build: Callable[..., pd.DataFrame], build_args: Mapping[str, Any],
                   pad: Callable, keys: Sequence[float]) -> Additions:
    """P-15's or P-16's additions: `build` (`h4_coin_source.build_p16_i5_trades`) on the FOMC and BLS days with every
    day given as `n` (no cut), the true kind restored; the rows the registered cuts drop are the additions (a FOMC day's
    every row; a BLS day's marks before `cut`, and for P-16 before `clear`). The identity: the BLS days' rows the cuts
    keep equal the registered table's rows on those days."""
    bls = [d for d in days if kinds.get(str(d)) == BLS]
    fomc = [d for d in days if kinds.get(str(d)) == FOMC]
    on = sorted(set(bls) | set(fomc))
    if not on:
        return Additions(t_raw.iloc[0:0].copy(), {"baseline": name, "rows_compared": 0, "problems": []})
    t = build(_relabel(kinds, on), arrays, list(marks), coins, release_clear=-1, **build_args)
    t = _conform(_restore_kind(t, kinds), t_raw, pad, keys)
    m = t["decision_slot_minutes"].astype(int)
    k = t["day_kind"].astype(str) if "day_kind" in t.columns else t["date"].astype(str).map(kinds)
    lim = max(int(cut), int(clear) if clear is not None else int(cut))
    dropped = (k == FOMC) | ((k == BLS) & (m < lim))
    want = t_raw[t_raw["date"].astype(str).isin(set(bls))]
    probs = same_rows(t[(k == BLS) & ~dropped].reset_index(drop=True), want)
    if probs:
        raise AdditionRefused(f"REFUSED (B-1's identity, {name}): the registered generator does not reproduce the BLS "
                              f"days' registered rows: {probs}")
    add = t[dropped].sort_values(["date", "entry_t"], kind="stable").reset_index(drop=True)
    return Additions(add, {"baseline": name, "rows_compared": int(len(want)), "problems": probs,
                           "fomc_days": len(fomc), "bls_days": len(bls)})



# ------------------------------------------------------------------------------------------------ the build's hook


def registered(design: str, *, t_raw: pd.DataFrame, days: Sequence[str], arrays: Callable[[str], tuple],
               L: Mapping[str, Any], reg: Mapping[str, Mapping[str, Any]]) -> Additions:
    """`h4_rebaseline.build_registered_bundle`'s hook under the rule (through `NewsRule.registered_additions`), called
    inside its search cut with the build's own inputs: `t_raw` the registered table, `days` its days, `arrays` the
    days' bar arrays (`_extract_day_arrays_search`), `L` the vendored inputs (A1's days and events, A3's config, the
    rung rule, the fees, the policy), `reg` the registered constants (P-15's and P-16's marks and stops)."""
    import atlas_a3 as A
    import zero_edge_decomposition as zd

    from extended import h4_coin_source as CS

    kinds = {str(d): str(k) for d, k in zip(L["days"]["date"], L["days"]["day_kind"])}
    missing = [d for d in days if str(d) not in kinds]
    if missing:
        raise AdditionRefused(f"REFUSED: {len(missing)} of the build's days have no A1 day kind (first {missing[0]})")
    late = [d for d in kinds if d > max(str(x) for x in days)]
    if late:
        raise AdditionRefused(f"REFUSED: A1's day table reaches past the build's days ({late[0]})")
    cfg = L["cfg"]
    import a3_brk30 as B

    keys = B.rrs(t_raw)
    if design == "p14":
        from propedge.outcomes import atlas_core as AC
        from propedge.research import atlas_walk as AW

        q = AW.params(AW.config("A1"))
        P = {"patterns": q["patterns"], "first_slot": q["first_slot"], "last_slot": q["last_slot"]}
        fomc = [d for d in days if kinds.get(str(d)) == FOMC]
        pri = prior_ranges(list(days), arrays, kinds, rth_range=AC.a_rth_range, rth_open=int(AW.RTH_OPEN),
                           c_flat=int(AW.C_FLAT))
        f_ev = a1_events(fomc, arrays, P, pri, AC.a_events)
        walked = [d for d in days if kinds.get(str(d)) in (NORMAL, BLS)]            # f-2: the event path, checked
        ev_check = check_events(a1_events(walked, arrays, P, pri, AC.a_events), L["events"], walked,
                                int(B.pattern_id(cfg)))
        gen = {"pid": int(B.pattern_id(cfg)), "walk_minutes": A.walk_minutes, "cell_trades": A.cell_trades,
               "delay": int(cfg["screen_delay_min"]), "tick": float(cfg["contract"]["tick"]), "stops": A.stops(cfg),
               "rrs": A.rrs(cfg),
               "cell_args": {"rule": B.RULE, "rung": L["rung"], "offered": L["offered"], "fees": L["fees"],
                             "rr_grid": A.rrs(cfg), "fresh_rr": B.fresh_rr(L)[0], "tick_value": float(L["tv"]),
                             "entry_ticks": float(cfg["slip_ticks"])}}
        out = p14_additions(t_raw=t_raw, days=list(days), kinds=kinds, arrays=arrays,
                            cached_events=L["events"].assign(date=L["events"]["date"].astype(str)),
                            fomc_events=f_ev, cut=int(A.CUT), gen=gen, pad=zd.pad, keys=keys)
        out.identity.update(ev_check)
        return out
    if design not in ("p15", "p16"):
        raise AdditionRefused(f"REFUSED: no registered generator for {design!r}")
    from propedge.research import resolved_coin as rc

    fcfg, tv = L["fcfg"], float(L["tv"])
    stop = int(reg[design]["stop_ticks"])
    marks = sorted(int(m) for m in reg[design]["offered_marks"])
    coins = rc.coin_table(sorted(kinds), rc.marks())
    args = {"fee_micro_eq": float(A.fee_by_stop(fcfg, (stop,), tv)[stop]), "tick": float(cfg["contract"]["tick"]),
            "tick_value": tv, "entry_ticks": float(cfg["slip_ticks"]), "stop_ticks": stop, "rr_grid": A.rrs(cfg),
            "fresh_rr": float(fcfg["state_policy"]["fresh"]["combine_rr"]), "bls_cut": int(CS.BLS_CUT_SLOT),
            "walk_day_kinds": (NORMAL, BLS)}
    clear = int(CS.RELEASE_CLEAR_SLOT) if design == "p16" else None
    return coin_additions(design, t_raw=t_raw, days=list(days), kinds=kinds, arrays=arrays, marks=marks, coins=coins,
                          cut=int(CS.BLS_CUT_SLOT), clear=clear, build=CS.build_p16_i5_trades, build_args=args,
                          pad=zd.pad, keys=keys)

__all__ = ["TASK", "NORMAL", "BLS", "FOMC", "EARLY", "AdditionRefused", "Additions", "same_rows", "prior_ranges",
           "a1_events", "EVENT_COLUMNS", "check_events", "p14_rows", "p14_additions", "coin_additions", "registered"]
