"""Q-300 item 3 (E-418): **the supply probe at the combined survey's conditions** -- E-386's probe
(`extended/supply_probe.py`, Q-281) re-read where the survey trades: S1's k at each coordinate of its feasible span
(`q300_fill.COORDS`, the ends and 1/6 to 5/6), the one stop band, w 1 / 1.5 / 2 / 3, the survey's news rule and
calendars (`combined_news.NewsRule`, `HOLD`), all five sessions, P-14 alone. Exploratory, deciding nothing but the
stop-width dial's settings (Q-301); the search years only; no seed (nothing is drawn: every side is the trigger's own).

    from extended import supply_probe_survey as SPS
    ks = SPS.k_table(region)                                   # {coordinate: {session: k or None}}
    rows, checks = SPS.probe(hist, windows_of=..., contexts_of=..., day_context_of=..., trail=trail, ks=ks,
                             caps=QF.one_band_caps(), m3=CN.M3Spec.load())

**What is the survey's here, and from where** (each read from the code the survey runs, never restated):

* **the slots**: one a session of T2's five (`combined_base.DECLARED_FIXED`), each P-14 at T4 = 5, T5 `market`, its
  window on each date the base design's (`windows_of(i)`: the survey's space's `windows_on` of the declared base --
  "each session's whole window as the re-run map reads it", section 3's T3 row); each slot's trigger on a date is the
  route's own (`slot_trigger`: `survey_route.SlotRoute.trigger`'s `P14Breakout` on `p14_alerts` of the window,
  restricted to it by `survey_route.Windowed`), its side the declared rule (`with_breakout`, `trigger_sides`);
* **the stop**: S1's rule (`survey_route.stop_on`) at the coordinate's k (`q300_fill.k_at`) on the route's trailing
  range (`survey_route.trailing`), at the survey's limits (`q300_fill.one_band_caps`: the caps and the one band); a
  session with no feasible k at any w held off at every coordinate;
* **the news rule**: the route's day context (`survey_route._context` with `NewsRule.for_days`: FOMC days traded, no
  BLS 07:35 window, the closed window and every calendar window read with the hold rule -- an order going live inside a
  window refused, a working order paused, a position held), each offer filled and walked as the route's table fills
  and walks it under that rule (`execute_hold`: `design_trades._fill`'s stretches -- `triggers.segments`, the walk
  `triggers.rules_for`, a stretch after a window filled by `triggers.post_window_fill` -- and the walker's bracket;
  `triggers.execute` refuses a hold context by design); an offer whose alert has no volatility dropped, as the route's
  table drops it (`h4_coin_source.alert_sigma_cross_session`, H4's F4-1; counted `other`);
* **the packing and the accounts**: E-386's (`supply_probe.pack_day`: one position at a time across the five accounts,
  five minutes flat, one trade per account per day; `route_day`: `longest_waiting`), unchanged.

**What is not the survey's** (stated, a reading for the dial's settings only): the survey's race sequences trades by
its own engine and sizes them (the probe sizes nothing: it reads supply, not dollars); the probe walks every trade at
one w for every phase (the archetypes' per-phase w are read one w at a time); the windows at every coordinate are the
base's (the map's reference window, read at S1's declared k); the fill and walk are `design_trades`' (held equal to
`build_trades` trade for trade by a test), but the packing is E-386's chain, not the race's.

**The measures** (per coordinate, w and period; `supply_probe.measures` unchanged, plus): trades a day by session
(`trades_per_day_<session>`), and **M3's exposure** -- the share of trades whose entry (the fill bar's open) is at or
before a major release of its trading day (`combined_news.M3Spec.binds`), the trades M3 stands aside when they are at
their account's full size (the probe knows no size: an upper bound on M3's bite).
"""
from __future__ import annotations

from collections import Counter
from dataclasses import dataclass, field
from datetime import date
from typing import Any, Callable, Mapping, Sequence

from extended import supply_probe as SP
from extended import triggers as T
from extended import walker as W

TASK = "Q-300"
RESULT = "q300_supply_probe"
SCRIPT = "scripts/supply_probe_survey.py"
#: the brief's w readings
W_SURVEY = (1.0, 1.5, 2.0, 3.0)
#: the survey's one source and its declared side rule (F-13's draft; `supply_probe.SIDE_RULES`)
SOURCE = "p14"
SIDE_RULE = "with_breakout"
#: the one news reading: the survey's rule under HOLD (the stress FLATTEN is not this probe's)
NEWS_RULE = "survey_hold"
COLUMNS = ("section", "coordinate", "bracket", "news_rule", "period", "measure", "unit", "value")


class SurveyProbeRefused(SP.SupplyRefused):
    """An input this probe cannot stand behind."""


def declared() -> dict[str, Any]:
    """The survey's slot levers (`combined_base.DECLARED_FIXED`): the sessions, P-14's L and entry."""
    from extended import combined_base as CBS

    fx = CBS.DECLARED_FIXED
    if fx["T1"] != SOURCE:
        raise SurveyProbeRefused(f"REFUSED: the survey's T1 is {fx['T1']!r}, not {SOURCE!r}")
    return {"sessions": tuple(fx["T2"]), "latency": int(fx["T4"]), "entry": str(fx["T5"])}


def slot_trigger(first: int, last: int, *, latency: int, entry: str) -> Any:
    """A slot's trigger on a date whose window is [first, last] (live slots): the route's (`SlotRoute.trigger`) inside
    the route's window filter (`survey_route.Windowed`)."""
    from extended import survey_route as SR

    lo, hi = SR.p14_alerts(first, last, int(latency))
    return SR.Windowed(T.P14Breakout(latency=int(latency), entry=entry, first=lo, last=hi, k=T.P14_K), int(first),
                       int(last))


def side_fn(trigger: Any) -> Callable[[T.Offer], int]:
    from extended import trigger_sides as TS

    inner = getattr(trigger, "trigger", trigger)

    def side(offer: T.Offer) -> int:
        return int(TS.trigger_side(inner, SIDE_RULE, offer).side)

    return side


def execute_hold(offer: T.Offer, side: int, hist: T.History, i: int, ctx: T.DayContext, stop_ticks: int, rr: float,
                 *, rules: W.Rules = T.JOURNEY) -> T.Execution:
    """An offer traded on `side` at (stop, w) under the survey's hold rule, as the route's table trades it
    (`design_trades._fill` and `_walk`): each working stretch (`triggers.segments`) one walker order, walked by
    `triggers.rules_for` (which ends no walk at a window under the hold rule), a stretch that starts after a window filled
    by `triggers.post_window_fill`, until one fills or voids; the fill walked at the bracket (`walker.walk_pair`, as
    `walker.trade`). Returns the library's `Execution`, so the packing reads it as it reads `triggers.execute`'s."""
    if offer.void:
        raise T.TriggerRefused(f"a void offer ({offer.void}) is not traded")
    if not getattr(ctx, "hold", False):
        raise SurveyProbeRefused("REFUSED: execute_hold reads the survey's hold rule only (ctx.hold)")
    segs = T.segments(offer, ctx)
    if not segs:
        raise T.TriggerRefused("an offer with no working stretch is not traded (admit refuses it)")
    o, h, l, c = hist.day(i)
    kind, price = T.order_for(offer, side)
    S, rr_t = int(stop_ticks), (float(rr),)
    attempts, used = [], []
    tr = er = None
    for lv, last in segs:
        er = T.rules_for(lv, ctx, rules)
        order = W.Order(kind, int(side), int(lv), price, None if last is None else int(last) + 1)
        if int(lv) != int(offer.live):
            f = T.post_window_fill(order, o, h, l, c, tick=W.TICK, rules=er)
        else:
            f = W.fill_order(order, o, h, l, c, tick=W.TICK, rules=er)
        if f.status != "filled":
            tr = W.Trade(order, f, S, rr_t, None, None)
        else:
            mp = W.mirror_price(f)
            res = W.walk_pair(o, h, l, c, [f.bar], [f.price], [mp], [int(side)], [f.resting], W.brackets((S,), rr_t),
                              tick=W.TICK, rules=er)
            out = [W.Outcome(res[k]["kind"][0], res[k]["exit"][0], res[k]["mae"][0], res[k]["gross"][0], None)
                   for k in ("rule", "mirror")]
            tr = W.Trade(order, f, S, rr_t, out[0], out[1], mp, res["ambiguous"][0])
        attempts.append(tr)
        used.append(er)
        if tr.fill.status in ("filled", "void"):
            break
    fb = T.flatten_bar(o, er, rules)
    return T.Execution(offer, int(side), kind, tr, er, tuple(attempts), tuple(used), rules, -1 if fb is None else fb)


def sigma_ok(closes: Sequence[Any], i: int, offer: T.Offer) -> bool:
    """Whether the route's table keeps the offer's trade: a volatility at its alert (`h4_coin_source.
    alert_sigma_cross_session`, H4's F4-1 drop, as `design_trades.build_trades` applies it)."""
    from extended import h4_coin_source as CS

    return CS.alert_sigma_cross_session(closes, int(i), int(offer.alert), tick=W.TICK) is not None


def k_table(region: Any, coords: Sequence[tuple[int, int]] | None = None,
            sessions: Sequence[str] | None = None) -> dict[str, dict[str, float | None]]:
    """{coordinate label: {session: k at it, None held off}} (`q300_fill.k_at`)."""
    from extended import q300_fill as QF

    cs = QF.COORDS if coords is None else coords
    ss = declared()["sessions"] if sessions is None else sessions
    return {QF.coord_label(c): {s: QF.k_at(region, s, c) for s in ss} for c in cs}


def stops_on(i: int, trail: Mapping[str, Any], ks: Mapping[str, float | None], caps: Mapping[str, Any]
             ) -> dict[str, tuple[int | None, str]]:
    """Each session's (stop, reason) on day i at the coordinate's k (`survey_route.stop_on`); `held_off` where k is
    None."""
    from extended import s1_range as S1R
    from extended import survey_route as SR

    out = {}
    for s, k in ks.items():
        out[s] = (None, "held_off") if k is None else SR.stop_on(float(k), float(trail[S1R.LEVER_SESSIONS[s]][i]),
                                                                  caps)
    return out


@dataclass
class DayOffers:
    """One day's offers, slot by slot, before a stop is set: per session its context, its side and its member groups
    (the admitted members, else every member, and the admission's refusal)."""

    contexts: dict[str, T.DayContext] = field(default_factory=dict)
    sides: dict[str, Callable[[T.Offer], int]] = field(default_factory=dict)
    groups: list[tuple[str, int, tuple[T.Offer, ...], str]] = field(default_factory=list)


def day_offers(hist: T.History, i: int, windows: Mapping[str, tuple[int, int]],
               context_of: Callable[[Any], T.DayContext], *, latency: int, entry: str,
               sessions: Sequence[str], closes: Sequence[Any] | None = None) -> DayOffers:
    """The day's offers of every slot whose session has a window that day, admitted under the slot's own context
    (`context_of(trigger)`, the route's `_context`), grouped by their group as `supply_probe.day_groups` groups them.
    With `closes` (every day's closes), an admitted offer with no volatility at its alert is refused `sigma_lt_2`
    (`sigma_ok`: the route's table drops its trade)."""
    out = DayOffers()
    for ci, s in enumerate(sessions):
        if s not in windows:
            continue
        a, b = windows[s]
        trig = slot_trigger(a, b, latency=latency, entry=entry)
        ctx = context_of(trig)
        out.contexts[s], out.sides[s] = ctx, side_fn(trig)
        made = trig.offers(hist, i, ctx)
        kept, refused = T.admit(list(made), ctx)
        why = {id(o): r for o, r in refused}
        if closes is not None:
            why.update({id(o): "sigma_lt_2" for o in kept if not sigma_ok(closes, i, o)})
        by: dict[tuple, list[T.Offer]] = {}
        for k, o in enumerate(made):
            by.setdefault(("g", o.group) if o.group else ("o", k), []).append(o)
        for members in by.values():
            ok = [o for o in members if id(o) not in why]
            out.groups.append((s, ci, tuple(ok or members), "" if ok else why[id(members[0])]))
    return out


def groups_at(offers: DayOffers, stops: Mapping[str, tuple[int | None, str]]) -> list[SP.Group]:
    """The day's `supply_probe.Group`s at one coordinate's stops, in `day_groups`' order. A group's source is its
    session (each slot its own context and side)."""
    out = []
    for s, ci, members, refused in offers.groups:
        st, aside = stops.get(s, (None, "no_stop"))
        out.append(SP.Group(s, ci, s, members, refused, st, aside))
    out.sort(key=lambda g: (g.live, g.ci, int(g.offers[0].sub)))
    return out


@dataclass
class Extra:
    """The measures beside `supply_probe.Tally`'s: trades by session and M3's exposure."""

    by_session: Counter = field(default_factory=Counter)
    m3: int = 0
    trades: int = 0

    def add(self, pack: SP.DayPack, m3: Any) -> None:
        for t in pack.trades:
            self.trades += 1
            self.by_session[str(t.component).split("@", 1)[1]] += 1
            if m3 is not None and m3.binds(str(pack.date), int(t.fill_slot) + 1):
                self.m3 += 1

    def merge(self, other: "Extra") -> "Extra":
        out = Extra()
        for e in (self, other):
            out.by_session.update(e.by_session)
            out.m3 += e.m3
            out.trades += e.trades
        return out


def configs(ks: Mapping[str, Any], ws: Sequence[float] = W_SURVEY) -> list[tuple[str, float]]:
    return [(c, float(w)) for c in ks for w in ws]


def probe(hist: T.History, *, windows_of: Callable[[int], Mapping[str, tuple[int, int]]],
          contexts_of: Callable[[int, Any], T.DayContext], day_context_of: Callable[[int], T.DayContext],
          trail: Mapping[str, Any], ks: Mapping[str, Mapping[str, float | None]], caps: Mapping[str, Any],
          m3: Any = None, ws: Sequence[float] = W_SURVEY, latency: int | None = None, entry: str | None = None,
          sessions: Sequence[str] | None = None, sigma_drop: bool = True,
          progress: Callable[[int, str], None] | None = None) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    """The reading over `hist` (search-year days only, `supply_probe.check_days`): for every day, every (coordinate,
    w), the groups at the coordinate's stops, the packing at the trigger's side, the routing (one `longest_waiting`
    router a configuration, kept across days), the tally by year; then the rows. `sigma_drop` False keeps an offer with
    no volatility at its alert (the hand-built days' flat prices; the production run keeps the default). Returns
    (rows, checks)."""
    SP.check_days(hist.days)
    dec = declared()
    lat = dec["latency"] if latency is None else int(latency)
    ent = dec["entry"] if entry is None else str(entry)
    ss = tuple(dec["sessions"] if sessions is None else sessions)
    cfgs = configs(ks, ws)
    tallies: dict[tuple, dict[int, SP.Tally]] = {c: {} for c in cfgs}
    extras: dict[tuple, dict[int, Extra]] = {c: {} for c in cfgs}
    routers = {c: SP.new_router() for c in cfgs}
    walked = routed_n = 0
    closes = [hist.c[j] for j in range(len(hist))] if sigma_drop else None
    for i, d in enumerate(hist.days):
        wins = windows_of(i)
        offs = day_offers(hist, i, wins, lambda trig, i=i: contexts_of(i, trig), latency=lat, entry=ent, sessions=ss,
                          closes=closes)
        dctx = day_context_of(i)
        cache: dict = {}
        year = date.fromisoformat(str(d)[:10]).year
        by_coord = {c: groups_at(offs, stops_on(i, trail, {s: ks[c].get(s) for s in ss}, caps)) for c in ks}
        for c in cfgs:
            coord, w = c
            pack = SP.pack_day(by_coord[coord], hist, i, offs.contexts, w,
                               side_of=lambda src, o: offs.sides[src](o), cache=cache, day_ctx=dctx,
                               reading=NEWS_RULE, executor=execute_hold)
            routed = SP.route_day(routers[c], pack)
            routed_n += len(routed)
            tallies[c].setdefault(year, SP.Tally()).add(pack, routed)
            extras[c].setdefault(year, Extra()).add(pack, m3)
        walked += len(cache)
        if progress is not None:
            progress(i, str(d))
    rows = [r for c in cfgs for r in rows_for(c[0], c[1], tallies[c], extras[c], ss)]
    return rows, {"days": len(hist.days), "trades_routed": routed_n, "executions_walked": walked,
                  "configurations": len(cfgs)}


def measures(t: SP.Tally, e: Extra, sessions: Sequence[str]) -> dict[str, tuple[float, str]]:
    """`supply_probe.measures` with their units, then trades a day by session and M3's exposed share."""
    units = dict(SP.MEASURES)
    nan = float("nan")
    out = {m: (v, units[m]) for m, v in SP.measures(t).items()}
    for s in sessions:
        out[f"trades_per_day_{s}"] = (e.by_session.get(s, 0) / t.days if t.days else nan, "per_day")
    out["m3_exposed_share"] = (e.m3 / e.trades if e.trades else nan, "share")
    if e.trades != t.trades:
        raise SurveyProbeRefused(f"the extra tally counts {e.trades} trades, the tally {t.trades}")
    return out


def rows_for(coord: str, w: float, by_year: Mapping[int, SP.Tally], extra: Mapping[int, Extra],
             sessions: Sequence[str]) -> list[dict[str, Any]]:
    """Each year's and the whole span's measures, long format (the period a label, never a number)."""
    periods = [(f"y{y}", by_year[y], extra[y]) for y in sorted(by_year)]
    tt, ee = SP.Tally(), Extra()
    for _, t, e in periods:
        tt, ee = tt.merge(t), ee.merge(e)
    periods.append(("all", tt, ee))
    out = []
    for label, t, e in periods:
        for m, (v, u) in measures(t, e, sessions).items():
            out.append({"section": "supply", "coordinate": coord, "bracket": f"w{float(w):g}", "news_rule": NEWS_RULE,
                        "period": label, "measure": m, "unit": u, "value": float(v)})
    return out


def k_rows(ks: Mapping[str, Mapping[str, float | None]]) -> list[dict[str, Any]]:
    """The k each session reads at each coordinate (section `k`; NaN held off)."""
    return [{"section": "k", "coordinate": c, "bracket": "", "news_rule": "", "period": "", "measure": f"k_{s}",
             "unit": "multiple", "value": float("nan") if k is None else float(k)}
            for c, by in ks.items() for s, k in by.items()]


def windows_fn(space: Any, design: Mapping[str, Any], days: Sequence[str]) -> Callable[[int], dict[str, tuple[int, int]]]:
    """Day i's slot windows {session: (first, last)} (live slots): the survey's space's `windows_on` of the declared
    base; two slots in one session refused (the survey has one a session)."""

    def windows_of(i: int) -> dict[str, tuple[int, int]]:
        d = date.fromisoformat(str(days[i])[:10])
        out: dict[str, tuple[int, int]] = {}
        for _name, sess, a, b in space.windows_on(design, d):
            if sess in out:
                raise SurveyProbeRefused(f"REFUSED: two slots in {sess} on {d}: the survey has one a session")
            out[str(sess)] = (int(a), int(b))
        return out

    return windows_of


def check_trail(trail: Mapping[str, Any], ref: Any, days: Sequence[str]) -> int:
    """The trailing range recomputed from the bars (`survey_route.trailing`) equals the stop reference's on every day
    of `days` (NaN where NaN); refused otherwise. Returns the days checked."""
    import numpy as np

    pos = {d: j for j, d in enumerate(ref.days)}
    miss = [d for d in days if d not in pos]
    if miss:
        raise SurveyProbeRefused(f"REFUSED: {len(miss)} days have no stop reference row (first {miss[0]})")
    idx = np.asarray([pos[d] for d in days], dtype=int)
    for s in ref.trail:
        a, b = np.asarray(trail[s], dtype=float), np.asarray(ref.trail[s], dtype=float)[idx]
        same = (np.isnan(a) & np.isnan(b)) | np.isclose(a, b, rtol=0.0, atol=1e-9)
        if a.shape != b.shape or not same.all():
            raise SurveyProbeRefused(f"REFUSED: {s}'s trailing range differs from the stop reference on "
                                     f"{int((~same).sum()) if a.shape == b.shape else len(days)} days")
    return len(days)


__all__ = ["TASK", "RESULT", "SCRIPT", "W_SURVEY", "SOURCE", "SIDE_RULE", "NEWS_RULE", "COLUMNS", "SurveyProbeRefused",
           "declared", "slot_trigger", "side_fn", "execute_hold", "sigma_ok", "k_table", "stops_on", "DayOffers", "day_offers", "groups_at",
           "Extra", "configs", "probe", "measures", "rows_for", "k_rows", "windows_fn", "check_trail"]
