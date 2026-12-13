"""Q-297b part 3 (the draft's head items 6, 7, 12): synthetic fixtures for `tests/test_combined_news.py`. Every bar here is
invented (a deterministic arithmetic path: no store is read, no randomness drawn); the days lie in the search years.

`digest_*` hash what the house's code builds on these fixtures under the **existing** conventions (no hold rule): the
golden values in the test were computed at the base commit 8f7fb82, before any change of this build, so a change that
moves any existing family's output is caught byte for byte (the brief's limit: every other family's behaviour
byte-identical)."""
from __future__ import annotations

import hashlib
import json
import math
from typing import Any

import numpy as np
import pandas as pd

from extended import design_trades as DT
from extended import h4_coin_source as CS
from extended import triggers as T
from extended import walker as W

DAYS = ("2021-03-01", "2021-03-02", "2021-03-03", "2021-03-04", "2021-03-05", "2021-03-08")
BASE = 18000.0
CUTOFF = W.slot(14, 30)


def path_day(k: int) -> tuple[np.ndarray, ...]:
    """Day k's bars: a deterministic wave on the tick grid (two sines, the day's phase its index), every bar of the
    trading day present to 15:10 CT; o, h, l, c in the walker's layout (index the bar's end minute)."""
    o, h, l, c = (np.full(1441, np.nan) for _ in range(4))
    prev = BASE
    for j in range(1, W.C_FLAT + 1):
        x = 40.0 * math.sin((j + 97 * k) / 37.0) + 15.0 * math.sin((j + 13 * k) / 5.3) + 9.0 * math.sin(j / 211.0 + k)
        cl = BASE + W.TICK * round(x / W.TICK)
        op = prev
        hi = max(op, cl) + W.TICK * (1 + (j % 3))
        lo = min(op, cl) - W.TICK * (1 + ((j + k) % 2))
        o[j], h[j], l[j], c[j] = op, hi, lo, cl
        prev = cl
    return o, h, l, c


def arrays(days=DAYS) -> dict[str, tuple[np.ndarray, ...]]:
    return {d: path_day(k) for k, d in enumerate(days)}


def history(days=DAYS) -> T.History:
    return DT.history_from_arrays(list(days), arrays(days))


#: a news window on some days (slots), the BLS flag on day 1, FOMC on day 2 -- the existing conventions' inputs
NEWS = {0: (T.Window(W.slot(9, 55), W.slot(10, 5), "news", "fx"),),
        1: (T.Window(W.slot(7, 25), W.slot(7, 35), "news", "fx"), T.Window(W.slot(12, 55), W.slot(13, 5), "news", "fx")),
        3: (T.Window(W.slot(9, 25), W.slot(9, 35), "news", "fx"),),
        4: (T.Window(W.slot(11, 0), W.slot(11, 10), "news", "fx"),)}


def contexts(days=DAYS, *, hold: bool | None = None) -> dict[int, T.DayContext]:
    """The days' contexts under the existing conventions (`hold` None: the field not passed, as every existing caller
    builds a context)."""
    out = {}
    for i, d in enumerate(days):
        kw: dict[str, Any] = {"bls": i == 1, "fomc": i == 2, "windows": NEWS.get(i, ())}
        if hold is not None:
            kw["hold"] = hold
        out[i] = T.DayContext(i, d, **kw)
    return out


def _frame_bytes(df: pd.DataFrame) -> bytes:
    if not len(df):
        return b"empty"
    return df.to_csv(index=False, float_format="%.12g").encode()


def _h(*parts: bytes) -> str:
    m = hashlib.sha256()
    for p in parts:
        m.update(p)
        m.update(b"|")
    return m.hexdigest()


def rl3_out(ctxs=None):
    hist = history()
    ctxs = ctxs or contexts()
    spec = DT.rl3_spec("pd", CUTOFF, {"hi": "fade", "lo": "fade"}, 40)
    return DT.build_trades(spec, hist, lambda i: ctxs[i], day_kinds={d: "n" for d in DAYS}, rr_grid=(1.0, 1.5, 2.0),
                           fresh_rr=1.5, fee_micro_eq=1.22, tick_value=0.5, market_entry_ticks=1.0)


def p14_spec(stop: int = 40) -> DT.DesignSpec:
    trig = T.P14Breakout(latency=5, entry="market")

    def side(off: T.Offer) -> int:
        return 1 if off.tag.endswith("+") else -1

    return DT.DesignSpec("p14", trig, side, stop, T.JOURNEY, "journey", True, "market")


def p14_out(ctxs=None):
    hist = history()
    ctxs = ctxs or contexts()
    return DT.build_trades(p14_spec(), hist, lambda i: ctxs[i], day_kinds={d: "n" for d in DAYS},
                           rr_grid=(1.0, 1.5), fresh_rr=1.0, fee_micro_eq=1.22, tick_value=0.5, market_entry_ticks=1.0)


def digest_design(out) -> str:
    return _h(_frame_bytes(out.trades), _frame_bytes(out.aux), json.dumps(out.counts, sort_keys=True).encode())


def coin_out(ctx_fn=None):
    arrs = arrays()
    ctxs = contexts()
    fn = ctx_fn or (lambda d, i: ctxs[i])
    return CS.build_naive_coin_trades(list(DAYS), {d: "n" for d in DAYS}, lambda d: arrs[d], fn, fee_micro_eq=1.22,
                                      rr_grid=(1.0, 1.5), fresh_rr=1.5, marks=tuple(range(W.slot(7, 0),
                                                                                         W.slot(14, 0), 15)),
                                      require_overnight_guard=False)


def digest_coin(res) -> str:
    counts = {k: v for k, v in res.counts.items()}
    return _h(_frame_bytes(res.trades), _frame_bytes(res.aux), json.dumps(counts, sort_keys=True, default=str).encode())


def offer_grid() -> list[T.Offer]:
    """Offers of every entry kind across the day, some rewritten, some expiring."""
    out = []
    for k, live in enumerate(range(W.slot(7, 0), W.slot(14, 0), 7)):
        out.append(T.Offer("p14", 0, live - 5, 0, live - 5, live, T.MARKET))
        out.append(T.Offer("p14", 0, live - 5, 1, live - 5, live, T.LIMIT, BASE, expires=live + 30))
        out.append(T.Offer("rl3", 0, live - 5, 2, live - 5, live, T.TICKET, BASE, 1, expires=W.slot(14, 29),
                           group="g", rewrite=True))
    return out


def digest_rules() -> str:
    """`admit`, `segments` and `rules_for` over the offer grid on every fixture context."""
    rows = []
    for i, ctx in contexts().items():
        offs = offer_grid()
        kept, refused = T.admit(offs, ctx)
        rows.append(["admit", i, [(o.live, o.entry) for o in kept], [(o.live, why) for o, why in refused]])
        for o in offs:
            rows.append(["seg", i, o.live, o.entry, T.segments(o, ctx)])
            r = T.rules_for(o.live, ctx)
            rows.append(["rules", i, o.live, r.name, r.walk_end, r.flatten])
    return _h(json.dumps(rows, default=str).encode())


def digest_execute() -> str:
    """`triggers.execute` on the fixture's admitted offers under the existing conventions."""
    hist = history()
    rows = []
    for i, ctx in contexts().items():
        kept, _ = T.admit(offer_grid(), ctx)
        for o in kept[::5]:
            ex = T.execute(o, 1 if o.live % 2 else -1, hist, i, ctx, 40, 1.5)
            t = ex.trade
            rows.append([i, o.live, o.entry, t.fill.status, t.fill.bar, t.fill.price,
                         None if t.rule is None else [t.rule.kind.tolist(), t.rule.exit.tolist(), t.rule.gross.tolist()],
                         ex.rules.name, ex.flatten_bar])
    return _h(json.dumps(rows, default=str).encode())


def all_digests() -> dict[str, str]:
    return {"rl3": digest_design(rl3_out()), "p14": digest_design(p14_out()), "coin": digest_coin(coin_out()),
            "rules": digest_rules(), "execute": digest_execute()}


if __name__ == "__main__":
    print(json.dumps(all_digests(), indent=1))
