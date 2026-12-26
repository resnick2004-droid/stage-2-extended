"""The signal library of the Lucid features study (2026-12-26): 150 entry signals as a price-free table.

    from extended import signal_library as SL
    T = SL.table(bars)                         # {signal id: int8 (days, reads)}: +1 up, -1 down, 0 nothing
    python scripts/signal_table.py ...         # writes the table; 2022 and 2023 only for frozen picks
`conditions`, `kept` and `vote` are the loop's rounds 2 and 3.

The plan is prop-fastlane `research/DECL_lucid_signals_v1_2026-12-26.md`, its list `research/lucid_signals_library_v1.csv`
(copied beside as `config/lucid_signals_library_v1.csv`; `tests/test_signal_library.py` holds this module to it). The
rules of `.claude/skills/feature-rules` bind: a signal reads only closed bars, scaled by the same time of day on earlier days.

**The clock** is `extended.features`': slot j is minute j after 17:00 CT, a bar is stamped at its open, and a day is
one row. A READ is s = 5, 10, ..., 1380; it may use the bars stamped s - 1 or earlier. A one-minute event of bar j is known
at j + 1 and is read at the first multiple of 5 at or after that. Every function below that gives events indexes them by the bar
j that completes them; `_to_reads` does the shift, once, for all.

Nothing here reads an outcome, a file or a date: the caller passes bars through `extended.reader`."""
from __future__ import annotations

import csv
import importlib.util
import sys
from functools import lru_cache
from pathlib import Path

import numpy as np
from numba import njit

from extended import VENDOR_STAGE2
from extended import features as F

LIST = Path(__file__).resolve().parents[1] / "config" / "lucid_signals_library_v1.csv"
N = 1380                                                  # the trading day's minutes, 17:00 to 15:59 CT
READS = np.arange(5, N + 1, 5)
RTH = F.RTH_OPEN                                          # 930: the bar stamped 08:30 CT, 09:30 New York
RTH_END = F.RTH_END
NONE = np.nan


def library() -> list[dict]:
    with LIST.open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def _settings(text: str) -> dict:
    out = {}
    for p in text.split():
        k, v = p.split("=")
        try:
            out[k] = float(v) if "." in v else int(v)
        except ValueError:
            out[k] = v
    return out


# ------------------------------------------------------------------------------------------------ one-minute events


@njit(cache=True)
def _kbars(o, h, l, c, k):
    """The k-minute bars of one day (clock aligned): open, high, low, close; NaN where no minute traded."""
    m = len(c) // k
    B = np.full((m, 4), np.nan)
    for b in range(m):
        for j in range(b * k, (b + 1) * k):
            if np.isnan(c[j]):
                continue
            if np.isnan(B[b, 0]):
                B[b, 0], B[b, 1], B[b, 2] = o[j], h[j], l[j]
            else:
                B[b, 1] = max(B[b, 1], h[j]); B[b, 2] = min(B[b, 2], l[j])
            B[b, 3] = c[j]
    return B


@njit(cache=True)
def _mark(ev, j, side):
    """Two opposite events of one minute give nothing (9 marks the clash until the end)."""
    ev[j] = side if ev[j] == 0 or ev[j] == side else 9


@njit(cache=True)
def _breaks(O, H, L, C, k, n, inside):
    """brk (n = 1), run (n bars), inside: after each finished k-bar, the next k minutes' first close above and first below."""
    D, M = C.shape
    ev = np.zeros((D, M), np.int8)
    for d in range(D):
        B = _kbars(O[d], H[d], L[d], C[d], k)
        idx = np.zeros(len(B), np.int64); q = 0           # bars that exist, in order (a bar with no minute is left out)
        for b in range(len(B)):
            if np.isnan(B[b, 0]):
                continue
            idx[q] = b; q += 1
            if q < n or (inside and q < 2):
                continue
            hi, lo = B[b, 1], B[b, 2]
            if inside:
                p = idx[q - 2]
                if not (hi <= B[p, 1] and lo >= B[p, 2]):
                    continue
            for x in range(1, n):
                hi = max(hi, B[idx[q - 1 - x], 1]); lo = min(lo, B[idx[q - 1 - x], 2])
            up = dn = False
            for j in range((b + 1) * k, min((b + 2) * k, M)):
                if np.isnan(C[d, j]):
                    continue
                if not up and C[d, j] > hi:
                    up = True; _mark(ev[d], j, 1)
                if not dn and C[d, j] < lo:
                    dn = True; _mark(ev[d], j, -1)
                if up and dn:
                    break
    return ev


@njit(cache=True)
def _shapes(O, H, L, C, k, kind):
    """0 engulf, 1 outside, 2 large: at the k-bar's own close (its last minute)."""
    D, M = C.shape
    ev = np.zeros((D, M), np.int8)
    for d in range(D):
        B = _kbars(O[d], H[d], L[d], C[d], k)
        idx = np.zeros(len(B), np.int64); q = 0
        for b in range(len(B)):
            if np.isnan(B[b, 0]):
                continue
            idx[q] = b; q += 1
            if q < 2:
                continue
            o, h, l, c = B[b]
            po, ph, pl, pc = B[idx[q - 2]]
            s = 0
            if kind == 0:
                if c > o and pc < po and o <= pc and c >= po:
                    s = 1
                elif c < o and pc > po and o >= pc and c <= po:
                    s = -1
            elif kind == 1:
                if h > ph and l < pl:
                    s = int(np.sign(c - o))
            elif q >= 11:
                m = 0.0
                for x in range(2, 12):
                    m += B[idx[q - x], 1] - B[idx[q - x], 2]
                if h - l >= 2.0 * m / 10.0:
                    s = int(np.sign(c - o))
            if s:
                ev[d, (b + 1) * k - 1] = s
    return ev


@njit(cache=True)
def _cross(C, up, dn, start):
    """A close beyond the level (up above, dn below) whose previous close was not beyond it. Levels (days, minutes)."""
    D, M = C.shape
    ev = np.zeros((D, M), np.int8)
    for d in range(D):
        prev = np.nan
        for j in range(M):
            c = C[d, j]
            if np.isnan(c):
                continue
            if j >= start and not np.isnan(prev):
                if c > up[d, j] and prev <= up[d, j]:
                    _mark(ev[d], j, 1)
                if c < dn[d, j] and prev >= dn[d, j]:
                    _mark(ev[d], j, -1)
            prev = c
    return ev


@njit(cache=True)
def _touch(H, L, C, lv, step, start):
    """A bar reaches a level from one side. lv (days, levels); step > 0: every multiple of it instead."""
    D, M = C.shape
    ev = np.zeros((D, M), np.int8)
    for d in range(D):
        prev = ph = pl = np.nan
        for j in range(M):
            c = C[d, j]
            if np.isnan(c):
                continue
            if j >= start and not np.isnan(prev):
                h, l = H[d, j], L[d, j]
                if step > 0:
                    x = (np.floor(prev / step) + 1) * step                     # those strictly above, then those strictly below
                    while x <= h:
                        if ph < x:
                            _mark(ev[d], j, 1)
                        x += step
                    x = (np.ceil(prev / step) - 1) * step
                    while x >= l:
                        if pl > x:
                            _mark(ev[d], j, -1)
                        x -= step
                else:
                    for x in lv[d]:
                        if np.isnan(x) or pl <= x <= ph:
                            continue
                        if prev < x <= h:
                            _mark(ev[d], j, 1)
                        if prev > x >= l:
                            _mark(ev[d], j, -1)
            prev, ph, pl = c, H[d, j], L[d, j]
    return ev


@njit(cache=True)
def _sweep(H, L, C, hi, lo, W, start):
    """Traded beyond, then the first close not beyond on that bar or within W minutes. Side: the sweep's direction."""
    D, M = C.shape
    ev = np.zeros((D, M), np.int8)
    for d in range(D):
        for sg, lv in ((1, hi[d]), (-1, lo[d])):
            if np.isnan(lv):
                continue
            prev = np.nan; since = -1
            for j in range(M):
                c = C[d, j]
                if np.isnan(c):
                    continue
                if j >= start and not np.isnan(prev):
                    x = H[d, j] if sg > 0 else -L[d, j]
                    if since < 0 and sg * prev <= sg * lv and x > sg * lv:
                        since = j
                    if since >= 0:
                        if j - since > W:
                            since = -1
                        elif sg * c <= sg * lv:
                            _mark(ev[d], j, sg); since = -1
                prev = c
    return ev


@njit(cache=True)
def _reject(C, up, dn, minutes, start):
    """After a first close beyond the band, the first close back inside within `minutes`. Side: the band's."""
    D, M = C.shape
    ev = np.zeros((D, M), np.int8)
    for d in range(D):
        for sg in (1, -1):
            since = -1; prev_in = False
            for j in range(M):
                c = C[d, j]; b = up[d, j] if sg > 0 else dn[d, j]
                if np.isnan(c) or np.isnan(b) or j < start:
                    continue
                beyond = sg * c > sg * b
                if beyond:
                    if prev_in:
                        since = j
                else:
                    if since >= 0 and j - since <= minutes:
                        _mark(ev[d], j, sg)
                    since = -1
                prev_in = not beyond
    return ev


@njit(cache=True)
def _failed(H, L, C, w, m):
    """A close beyond the high (low) of the w minutes before starts a break; back at or inside that level within m minutes fires against it."""
    D, M = C.shape
    ev = np.zeros((D, M), np.int8)
    for d in range(D):
        for sg in (1, -1):
            since = -1; lv = 0.0
            for j in range(w, M):
                c = C[d, j]
                if np.isnan(c):
                    continue
                if since >= 0 and j - since > m:
                    since = -1
                if since >= 0:
                    if sg * c <= sg * lv:
                        _mark(ev[d], j, -sg); since = -1
                    continue
                x = -np.inf
                for q in range(j - w, j):
                    y = H[d, q] if sg > 0 else -L[d, q]
                    if y > x:
                        x = y
                if x > -np.inf and sg * c > x:
                    since, lv = j, sg * x
    return ev


@njit(cache=True)
def _quiet(C, hi, lo, ok, w):
    """ok, hi, lo at the reads (index r: s = 5 (r + 1)): the newest narrow window is the box; the first close outside it in w minutes."""
    D, M = C.shape
    ev = np.zeros((D, M), np.int8)
    for d in range(D):
        until = -1; a = b = 0.0
        for j in range(5, M):
            if j % 5 == 0 and ok[d, j // 5 - 1]:                # the read at s = j knows the bars up to j - 1
                a, b, until = hi[d, j // 5 - 1], lo[d, j // 5 - 1], j + w
            c = C[d, j]
            if np.isnan(c) or j >= until:
                continue
            if c > a or c < b:
                ev[d, j] = 1 if c > a else -1
                until = -1
    return ev


@njit(cache=True)
def _revisit(H, L, C, lv, U, dist, want, start):
    """lv (days, levels, minutes); U (days, minutes) the U(15) of that minute. want 1 bounce, -1 break (side away from, through the level)."""
    D, M = C.shape
    ev = np.zeros((D, M), np.int8)
    for d in range(D):
        for q in range(lv.shape[1]):
            seen = False; away = 0; since = -1; frm = 0; last = np.nan
            for j in range(M):
                c, x, u = C[d, j], lv[d, q, j], U[d, j]
                if np.isnan(c):
                    continue
                before, last = last, c
                if j < start or np.isnan(x):
                    continue                                      # (without a U the level can be reached, but nothing is far or near)
                if since >= 0 and j - since > 15:
                    since = -1
                came = away if away != 0 else (0 if np.isnan(before) else np.sign(before - x))       # a jump over the level reaches it
                reach = L[d, j] <= x <= H[d, j] or (came > 0 and L[d, j] <= x) or (came < 0 and H[d, j] >= x)
                if since < 0 and reach:
                    if seen and away != 0:
                        since, frm = j, away
                    seen = True; away = 0
                if since >= 0:
                    e = (c - x) * frm
                    if abs(e) >= 0.25 * u - 1e-9:
                        if e > 0 and want > 0:
                            _mark(ev[d], j, frm)
                        if e < 0 and want < 0:
                            _mark(ev[d], j, -frm)
                        since = -1
                if since < 0 and seen and abs(c - x) >= dist * u - 1e-9:
                    away = 1 if c > x else -1
    return ev


# ------------------------------------------------------------------------------------------------ the measurements


def _shift(x: np.ndarray) -> np.ndarray:
    """The day before's value (NaN on the first day)."""
    return np.concatenate([np.full((1,) + x.shape[1:], np.nan), x[:-1]])


class Day:
    """The bars as (days, minutes) arrays and every measurement at the reads (days, 276), made when first asked for."""

    def __init__(self, bars):
        g = F.grid(bars)
        if not np.isnan(g.C[:, N:]).all():                       # a stray bar inside the 16:00 to 17:00 CT break is read by nothing
            g.C[:, N:] = np.nan
        self.days = [d.isoformat() for d in g.days]
        self.O, self.H, self.L, self.C = (x[:, :N].copy() for x in (g.O, g.H, g.L, g.C))
        self.Vz = np.nan_to_num(g.V[:, :N])
        self.same = np.concatenate([[False], g.contract[1:] == g.contract[:-1]])
        self.cff = F._ffill_close(self.C)
        self.c = self.cff[:, READS - 1]
        self._memo = {}
        with np.errstate(all="ignore"):
            hi, lo = np.fmax.reduce(self.H, 1), np.fmin.reduce(self.L, 1)
            pc = _shift(self.cff[:, -1])
            tr = np.where(self.same, np.fmax(hi, pc) - np.fmin(lo, pc), hi - lo)
            self.atr = F._prior_mean(tr, F.ATR_DAYS)
            rth = slice(RTH, RTH_END)
            cross = np.where(self.same, 1.0, np.nan)
            self.pd = [cross * _shift(np.fmax.reduce(self.H[:, rth], 1)), cross * _shift(np.fmin.reduce(self.L[:, rth], 1))]
            self.pdc = cross * _shift(np.where(np.isnan(self.C[:, rth]).all(1), np.nan, self.cff[:, RTH_END - 1]))
            self.on = [np.fmax.reduce(self.H[:, :RTH], 1), np.fmin.reduce(self.L[:, :RTH], 1)]

    def memo(self, key, make):
        if key not in self._memo:
            self._memo[key] = make()
        return self._memo[key]

    def back(self, w: int) -> np.ndarray:
        """The close w minutes before the read's; NaN where that lies before the day's first bar."""
        return self.memo(("back", w), lambda: np.where(READS - 1 - w >= 0, self.cff[:, np.maximum(READS - 1 - w, 0)], np.nan))

    def r(self, w: int) -> np.ndarray:
        return self.c - self.back(w)

    def _window(self, X, w: int, how: str) -> np.ndarray:
        out = np.full((len(self.days), len(READS)), np.nan)
        with np.errstate(all="ignore"):
            for i, s in enumerate(READS):
                if s >= w:
                    x = X[:, s - w:s]
                    out[:, i] = np.fmax.reduce(x, 1) if how == "max" else np.fmin.reduce(x, 1) if how == "min" else x.sum(1) if how == "sum" else \
                        np.nansum(x, 1) / np.where(np.isnan(x).all(1), np.nan, (~np.isnan(x)).sum(1))
        return out

    def hi(self, w):
        return self.memo(("hi", w), lambda: self._window(self.H, w, "max"))

    def lo(self, w):
        return self.memo(("lo", w), lambda: self._window(self.L, w, "min"))

    def ma(self, w):
        return self.memo(("ma", w), lambda: self._window(self.C, w, "mean"))

    def vol(self, w):
        return self.memo(("vol", w), lambda: self._window(self.Vz, w, "sum"))

    def U(self, w):
        return self.memo(("U", w), lambda: F._prior_median(self.hi(w) - self.lo(w)))

    def UV(self, w):
        return self.memo(("UV", w), lambda: F._prior_median(self.vol(w)))                  # a window without a bar has volume 0, a value (as features.py)

    def bands(self, start: int):
        """(VWAP, sigma) after each minute, over the bars from `start` on; NaN before 30 of them (ts_sources.vwap_bands)."""
        def make():
            tp = (self.H + self.L + self.C) / 3.0
            ok = ~np.isnan(tp); ok[:, :start] = False
            ref = tp[np.arange(len(tp)), np.argmax(ok, 1)][:, None]                     # the first one: no later bar in it
            ref = np.where(ok.any(1, keepdims=True), ref, 0.0)
            x = np.where(ok, tp - ref, 0.0); v = np.where(ok, self.Vz, 0.0)
            sv, s1, s2 = np.cumsum(v, 1), np.cumsum(v * x, 1), np.cumsum(v * x * x, 1)
            good = (np.cumsum(ok, 1) >= 30) & (sv > 0)
            m = np.where(good, s1 / np.where(good, sv, 1), np.nan)
            return m + ref, np.sqrt(np.maximum(np.where(good, s2 / np.where(good, sv, 1), np.nan) - m * m, 0.0))
        with np.errstate(all="ignore"):
            return self.memo(("bands", start), make)

    def quantile(self, name: str, X: np.ndarray, q: float) -> np.ndarray:
        """The q quantile of X at the reads within 30 minutes of each read on the 20 days before (at least 10 days with a value)."""
        def make():
            out = np.full(X.shape, np.nan)
            for i in range(X.shape[1]):
                block = X[:, max(0, i - 6):i + 7]
                for d in range(10, len(X)):
                    b = block[max(0, d - 20):d]
                    if (~np.isnan(b)).any(1).sum() >= 10:
                        out[d, i] = np.nanquantile(b, q)
            return out
        return self.memo(("q", name, q), make)


def _to_reads(ev: np.ndarray) -> np.ndarray:
    """The newest event among the five minutes that end at each read (bars s - 5 .. s - 1); a clash of one minute counts as nothing."""
    x = ev.reshape(ev.shape[0], -1, 5)
    out = np.zeros(x.shape[:2], np.int8)
    for k in range(5):
        out = np.where(x[:, :, k] != 0, x[:, :, k], out)
    return np.where(out == 9, 0, out).astype(np.int8)


def _state(up: np.ndarray, dn: np.ndarray) -> np.ndarray:
    """Fires where the condition holds on a side it did not have at the read before."""
    s = up.astype(np.int8) - dn.astype(np.int8)
    p = np.concatenate([np.zeros((len(s), 1), np.int8), s[:, :-1]], 1)
    return np.where(s != p, s, 0).astype(np.int8)


TIE = 1e-9                                               # a value on its threshold, to rounding, has met it


def _ge(a, b):
    return a >= b - TIE


def _le(a, b):
    return a <= b + TIE


def _signed(cond: np.ndarray, sign: np.ndarray) -> np.ndarray:
    return _state(cond & (sign > 0), cond & (sign < 0))


@lru_cache(maxsize=1)
def _vendored_pnf():
    """vendor/stage2's pnf.py (numpy only), loaded from its file, so that the vendored tree never enters `sys.path`."""
    spec = importlib.util.spec_from_file_location("vendored_pnf", VENDOR_STAGE2 / "propedge" / "research" / "pnf.py")
    m = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = m
    spec.loader.exec_module(m)
    return m


def box_ticks(points: float) -> int:
    """Points in whole ticks, half up (a half to rounding counts as a half), at least 1."""
    return max(1, int(np.floor(points / 0.25 + 0.5 + TIE)))


def _pnf(D: Day, box: float) -> tuple[np.ndarray, np.ndarray]:
    """(catapults, triple tops and bottoms) by the vendored scan, one chart a day."""
    def make():
        P = _vendored_pnf()
        out = [np.zeros(D.C.shape, np.int8) for _ in range(2)]
        for d in range(len(D.days)):
            if np.isnan(D.atr[d]):
                continue
            j = np.flatnonzero(~np.isnan(D.C[d]))
            b = box_ticks(box * D.atr[d]) * 0.25
            for s in P.scan(D.H[d, j], D.L[d, j], D.C[d, j], box=b)["setups"]:
                k = j[s["trigger_bar"]]
                if s["kind"] in P.CATAPULTS:
                    if s["max7_from_R"] and s["above_pattern_low"]:
                        _mark(out[0][d], k, 1 if s["kind"] == P.BULL_CATAPULT else -1)
                else:
                    _mark(out[1][d], k, 1 if s["kind"] == P.TRIPLE_TOP else -1)
        return out
    return D.memo(("pnf", box), make)


def _fire(D: Day, fam: str, p: dict) -> np.ndarray:
    O, H, L, C = D.O, D.H, D.L, D.C
    flat = lambda x: np.repeat(np.asarray(x)[:, None], N, 1)                                    # noqa: E731
    if fam in ("brk", "run1", "run", "inside"):
        return _to_reads(_breaks(O, H, L, C, p["k"], p.get("n", 1), fam == "inside"))
    if fam in ("engulf", "outside", "large"):
        return _to_reads(_shapes(O, H, L, C, p["k"], ("engulf", "outside", "large").index(fam)))
    if fam in ("mom", "half", "since_open"):
        if fam == "mom":
            x = D.r(p["w"])
        elif fam == "half":
            x = D.c - (D.hi(p["w"]) + D.lo(p["w"])) / 2.0
        else:
            x = D.c - F._first_open(O, 0, N)[0][:, None]
        return np.where(READS % 15 == 0, np.sign(np.nan_to_num(x)), 0).astype(np.int8)
    if fam in ("catapult", "triple"):
        return _to_reads(_pnf(D, p["box"])[fam == "triple"])
    if fam == "pdhl":
        return _to_reads(_cross(C, flat(D.pd[0]), flat(D.pd[1]), 0))
    if fam == "touch":
        lv = {"on": D.on, "pd": D.pd, "pdc": [D.pdc], "rn100": D.on}[p["level"]]
        return _to_reads(_touch(H, L, C, np.stack(lv, 1), 100.0 if p["level"] == "rn100" else 0.0, RTH if p["level"] == "on" else 0))
    if fam == "sweep":
        lv = D.on if p["level"] == "on" else D.pd
        return _to_reads(_sweep(H, L, C, lv[0], lv[1], p["W"], RTH if p["level"] == "on" else 0))
    if fam in ("vwap_beyond", "vwap_reject"):
        start = 0 if p["anchor"] == "day" else RTH
        m, sg = D.bands(start)
        up, dn = m + p["b"] * sg, m - p["b"] * sg
        return _to_reads(_cross_band(C, up, dn, start) if fam == "vwap_beyond" else _reject(C, up, dn, 30, start))
    if fam == "ext":
        x = (D.c - D.ma(60)) / D.atr[:, None]
        return _signed(_ge(np.abs(x), D.quantile("ext", np.abs(x), p["q"])), x)
    if fam == "vsurge":
        x = D.vol(5) / np.where(D.UV(5) > 0, D.UV(5), np.nan)
        return _signed(_ge(x, D.quantile("vsurge", x, p["q"])), D.r(5))
    if fam in ("back_ma", "back_vwap"):
        mid, u = (D.ma(p["w"]), D.U(p["w"])) if fam == "back_ma" else (D.bands(0)[0][:, READS - 1], D.U(60))
        x = D.c - mid
        far = np.where(_ge(np.abs(x), p["q"] * u), np.sign(x), 0.0)
        far[np.isnan(x) | np.isnan(u)] = np.nan
        was = np.concatenate([np.full((len(x), 1), np.nan), far[:, :-1]], 1)
        return np.where(~np.isnan(was) & ~np.isnan(far) & (was != 0) & (far != was), -was, 0).astype(np.int8)
    if fam == "pullback":
        w, u = p["w"], D.U(p["w"])
        a, b = (float(x) / 100.0 for x in p["depth"].split("-"))
        hi, lo, c0 = D.hi(w), D.lo(w), D.back(w)
        up_, dn_ = hi - c0, c0 - lo
        gu, gd = (hi - D.c) / np.where(up_ > 0, up_, np.nan), (D.c - lo) / np.where(dn_ > 0, dn_, np.nan)
        return _state(_ge(up_, p["a"] * u) & _ge(gu, a) & _le(gu, b), _ge(dn_, p["a"] * u) & _ge(gd, a) & _le(gd, b))
    if fam == "failed":
        return _to_reads(_failed(H, L, C, p["w"], p["m"]))
    if fam == "quiet":
        w = p["w"]
        return _to_reads(_quiet(C, D.hi(w), D.lo(w), _le(D.hi(w) - D.lo(w), p["q"] * D.U(w)), w))
    if fam in ("vol_big", "vol_stuck", "vol_dry"):
        w = p["w"]
        v, uv, r, u = D.vol(w), D.UV(w), np.abs(D.r(w)), D.U(w)
        if fam == "vol_big":
            return _signed(_ge(v, p["a"] * uv) & _ge(r, 0.5 * u), D.r(w))
        if fam == "vol_stuck":
            return _signed(_ge(v, p["a"] * uv) & _le(r, 0.15 * u), D.r(30))
        return _signed(_ge(r, 0.4 * u) & _le(v, p["b"] * uv), D.r(w))
    if fam == "edge":
        hi, lo = (D.hi(60), D.lo(60)) if p["span"] == "hour" else D.memo("day", lambda: (np.fmax.accumulate(H, 1)[:, READS - 1], np.fmin.accumulate(L, 1)[:, READS - 1]))
        x = (D.c - lo) / np.where(hi > lo, hi - lo, np.nan)
        return _state(_ge(x, 1 - p["q"]), _le(x, p["q"]))
    if fam == "straight":
        w = p["w"]
        step = np.abs(np.diff(D.cff, axis=1, prepend=np.nan))
        path = D._window(np.nan_to_num(step), w, "sum")
        return _signed(_ge(np.abs(D.r(w)) / np.where(path > 0, path, np.nan) * np.sqrt(w), p["e"]), D.r(w))
    if fam in ("faster", "slower"):
        R30, r5 = D.back(5) - D.back(35), D.r(5)
        if fam == "faster":
            return _signed(_ge(np.abs(R30), 0.3 * D.U(30)) & (np.sign(r5) == np.sign(R30)) & _ge(np.abs(r5), p["a"] * D.U(5)), R30)
        return _signed(_ge(np.abs(R30), p["b"] * D.U(30)) & _le(np.sign(R30) * r5, 0.1 * D.U(5)), R30)
    if fam == "revisit":
        def minute_u():                                                   # U(15) at each minute: the 15 bars that end with it
            v = np.lib.stride_tricks.sliding_window_view
            x = np.full(C.shape, np.nan)
            x[:, 14:] = np.fmax.reduce(v(H, 15, 1), -1) - np.fmin.reduce(v(L, 15, 1), -1)
            return F._prior_median(x)
        u = D.memo("minute_u", minute_u)
        if p["level"] == "vwap":
            lv = D.bands(0)[0][:, None, :]
        else:
            lv = np.repeat(np.stack(D.on if p["level"] == "on" else D.pd, 1)[:, :, None], N, 2)
        return _to_reads(_revisit(H, L, C, lv, u, float(p["d"]), 1 if p["event"] == "bounce" else -1, RTH if p["level"] == "on" else 0))
    raise ValueError(f"unknown family {fam}")


@njit(cache=True)
def _cross_band(C, up, dn, start):
    """The first close beyond a moving band after a close not beyond it (each close against its own minute's band)."""
    D, M = C.shape
    ev = np.zeros((D, M), np.int8)
    for d in range(D):
        for sg in (1, -1):
            inside = False
            for j in range(start, M):
                c, b = C[d, j], up[d, j] if sg > 0 else dn[d, j]
                if np.isnan(c) or np.isnan(b):
                    continue
                beyond = sg * c > sg * b
                if beyond and inside:
                    _mark(ev[d], j, sg)
                inside = not beyond
    return ev


# ------------------------------------------------------------------------------------------------ the loop's rounds 2 and 3
# (prop-fastlane research/DECL_lucid_signals_loop_v1_2026-12-26.md)
CONDITIONS = ("with", "against", "fast", "quiet")


def conditions(D: Day) -> tuple[np.ndarray, np.ndarray]:
    """(trend, speed), int8 (days, reads): trend the sign of the last close less the open of the day's first bar; speed +1 where hi(60) - lo(60) is at least
    U(60), -1 where it is below; 0 without a reading."""
    first = np.argmax(~np.isnan(D.O), 1)
    start = D.O[np.arange(len(D.O)), first][:, None]
    gap = np.where(READS[None, :] > first[:, None], D.c - start, np.nan)
    trend = np.where(np.abs(gap) > TIE, np.sign(gap), 0)
    span, u = D.hi(60) - D.lo(60), D.U(60)
    return np.nan_to_num(trend).astype(np.int8), np.where(np.isnan(span) | np.isnan(u), 0, np.where(_ge(span, u), 1, -1)).astype(np.int8)


def kept(A: np.ndarray, condition: str, trend: np.ndarray, speed: np.ndarray) -> np.ndarray:
    """A round 1 signal's fires where the condition holds at the read; nothing is re-armed."""
    ok = {"with": A * trend > 0, "against": A * trend < 0, "fast": speed > 0, "quiet": speed < 0}[condition]
    return np.where(ok, A, 0).astype(np.int8)


def vote(A: np.ndarray, weights: np.ndarray, level: float) -> np.ndarray:
    """A frozen vote's fires. A: int8 (signals, days, reads) of the 150 in the weights' order. An input is a signal's newest fire at the last six reads; the
    vote fires at a read where |sum of weight x input| is at the level or above, to rounding, on a side it did not have at the read before."""
    x = np.zeros(A.shape, np.int8)
    for back in range(5, -1, -1):
        a = np.concatenate([np.zeros(A.shape[:2] + (back,), np.int8), A[:, :, :A.shape[2] - back]], 2)
        x = np.where(a != 0, a, x)
    v = np.einsum("sdr,s->dr", x.astype(float), np.asarray(weights, float))
    hold = np.abs(v) >= level * (1 - 1e-9)
    return _signed(hold, v)


def table(bars, ids=None) -> tuple[list[str], dict[str, np.ndarray]]:
    """(the trading days, {signal id: int8 (days, reads)}) for the library's signals, or those of `ids`; "name|with" is a round 2 signal."""
    D = Day(bars)
    want = {r["id"]: r for r in library()}
    ids = list(want) if ids is None else list(ids)
    with np.errstate(all="ignore"):
        got = {i: _fire(D, want[i]["family"], _settings(want[i]["settings"])) for i in dict.fromkeys(i.split("|")[0] for i in ids)}
        two = conditions(D) if any("|" in i for i in ids) else None
        return D.days, {i: kept(got[i.split("|")[0]], i.split("|")[1], *two) if "|" in i else got[i] for i in ids}


__all__ = ["CONDITIONS", "LIST", "READS", "Day", "conditions", "kept", "library", "table", "vote"]
