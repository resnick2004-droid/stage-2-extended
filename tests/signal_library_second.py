"""A second, independent calculation of the 150 entry signals of the Lucid features study, written from the words alone
(the plan's section 2 and the library's csv), to be compared with the first one. It has not seen the first one.

    from tests.signal_library_second import table
    days, sig = table(bars)                 # sig[id][day, i] is the side (+1, -1, 0) at the read s = 5 * (i + 1)

Slow and plain on purpose: one day at a time, one minute at a time. Minute j is the bar stamped j minutes after 17:00
Chicago; at a read s only the bars stamped s - 1 or earlier are looked at. "READING:" marks a choice where the words could
be taken in two ways.
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT / "vendor" / "stage2") not in sys.path:
    sys.path.append(str(ROOT / "vendor" / "stage2"))
from propedge.research import pnf  # noqa: E402  (the one Vault function that is called, not rewritten)

N_MIN = 1380
READS = list(range(5, N_MIN + 1, 5))
TICK = 0.25
OPEN = 930                    # 09:30 New York
RTH_END = 1320                # the regular session is the bars stamped 930 .. 1319
EPS = 1e-9                    # prices lie on ticks, so "at least 0.4 x U" must not fail on a rounding error
NAN = float("nan")


def at_least(a, b):
    return a >= b - EPS       # False when either is missing


def at_most(a, b):
    return a <= b + EPS


def sign(x):
    return 1 if x > 0 else -1 if x < 0 else 0        # a missing number gives 0


# ------------------------------------------------------------------------------------------------------------ the bars


class Day:
    """One trading day: o, h, l, c, v by minute (missing = nan) and `last[j]`, the newest close stamped j or earlier."""

    def __init__(self, name):
        self.name, self.contract = name, None
        self.o, self.h, self.l, self.c, self.v = ([NAN] * N_MIN for _ in range(5))

    def finish(self):
        self.there = [not math.isnan(x) for x in self.c]
        self.last, x = [], NAN
        for j in range(N_MIN):
            if self.there[j]:
                x = self.c[j]
            self.last.append(x)
        self.minutes = [j for j in range(N_MIN) if self.there[j]]
        self.before = {}                             # the bar before each bar (the last one present, same day)
        for a, b in zip(self.minutes, self.minutes[1:]):
            self.before[b] = a

    # --- the words of the plan, at a moment t: only bars stamped t - 1 or earlier
    def close(self, t):
        """The last close at the moment t."""
        return self.last[t - 1] if t >= 1 else NAN

    def r(self, t, w):
        return self.close(t) - self.close(t - w)

    def span(self, t, w):
        """The minutes with a bar in the last w minutes; None when the window starts before the day."""
        return None if t - w < 0 else [j for j in range(t - w, t) if self.there[j]]

    def hi(self, t, w):
        js = self.span(t, w)
        return max(self.h[j] for j in js) if js else NAN

    def lo(self, t, w):
        js = self.span(t, w)
        return min(self.l[j] for j in js) if js else NAN

    def ma(self, t, w):
        js = self.span(t, w)
        return sum(self.c[j] for j in js) / len(js) if js else NAN

    def vol(self, t, w):
        """READING: a window without any bar has volume 0 (as features.py), not "no value"."""
        js = self.span(t, w)
        return NAN if js is None else float(sum(self.v[j] for j in js))

    def kbars(self, k):
        """The finished k-minute bars from 17:00: (end, open, high, low, close); one with no minute is left out. It covers
        the minutes end - k .. end - 1."""
        out = []
        for end in range(k, N_MIN + 1, k):
            js = [j for j in range(end - k, end) if self.there[j]]
            if js:
                out.append((end, self.o[js[0]], max(self.h[j] for j in js), min(self.l[j] for j in js), self.c[js[-1]]))
        return out


def read_days(bars):
    when = pd.to_datetime(bars["ts"].to_numpy(np.int64), unit="s", utc=True).tz_convert("America/Chicago")
    minute = (when.hour * 60 + when.minute + 420) % 1440
    days = {}
    cols = [bars[x].tolist() for x in ("day", "contract", "open", "high", "low", "close", "volume")]
    for j, day, con, o, h, l, c, v in zip(minute.tolist(), *cols):
        d = days.setdefault(str(day), Day(str(day)))
        d.contract = con
        if j < N_MIN:
            d.o[j], d.h[j], d.l[j], d.c[j], d.v[j] = float(o), float(h), float(l), float(c), float(v)
    out = [days[k] for k in sorted(days)]
    for d in out:
        d.finish()
    return out


# --------------------------------------------------------------------------------------------- what earlier days give


def true_atr(days, i):
    """The mean true range of the 14 trading days before day i (the close before only within one contract)."""
    if i < 14:
        return NAN
    total = 0.0
    for q in range(i - 14, i):
        d = days[q]
        if not d.minutes:
            return NAN
        top, bottom = max(d.h[j] for j in d.minutes), min(d.l[j] for j in d.minutes)
        if q > 0 and days[q - 1].contract == d.contract and days[q - 1].minutes:
            y = days[q - 1].last[-1]
            top, bottom = max(top, y), min(bottom, y)
        total += top - bottom
    return total / 14


def median_before(per_day, i, t):
    """The median at the moment t over the 20 days before day i; at least 10 with a value."""
    xs = [per_day[q][t] for q in range(max(0, i - 20), i) if not math.isnan(per_day[q][t])]
    return float(np.median(xs)) if len(xs) >= 10 else NAN


def quantile_before(per_day, i, s, q):
    """The q quantile of the values at the reads s - 30 .. s + 30 on the 20 days before.
    READING: both ends count; at least 10 of those days must have a value; numpy's plain (linear) quantile."""
    xs, with_value = [], 0
    for p in range(max(0, i - 20), i):
        mine = [per_day[p][t] for t in range(s - 30, s + 31, 5) if 5 <= t <= N_MIN and not math.isnan(per_day[p][t])]
        xs += mine
        with_value += bool(mine)
    return float(np.quantile(xs, q)) if with_value >= 10 else NAN


# ----------------------------------------------------------------------------------------------- from events to a read


def read_events(events):
    """`events`: (minute, side). The newest minute of the five decides; two opposite sides in that minute: nothing."""
    by = {}
    for j, side in events:
        if side:
            by.setdefault(j, set()).add(side)
    row = np.zeros(len(READS), dtype=np.int8)
    for i, s in enumerate(READS):
        for j in range(s - 1, s - 6, -1):
            if j in by:
                row[i] = by[j].pop() if len(by[j]) == 1 else 0
                break
    return row


def read_state(sides):
    """Fires where the side is one it did not have at the read before. READING: "no reading" counts as not holding."""
    row, was = np.zeros(len(READS), dtype=np.int8), 0
    for i, side in enumerate(sides):
        if side != 0 and side != was:
            row[i] = side
        was = side
    return row


# ------------------------------------------------------------------------------------------- groups A and B: k-minute bars


def breaks(d, k, refs):
    """For each reference (end, high, low): in the k minutes after it the first close above and the first below."""
    ev = []
    for end, top, bottom in refs:
        up = down = False
        for j in range(end, min(end + k, N_MIN)):
            if not d.there[j]:
                continue
            if d.c[j] > top and not up:
                ev.append((j, 1))
                up = True
            if d.c[j] < bottom and not down:
                ev.append((j, -1))
                down = True
    return ev


def brk(d, k):
    return breaks(d, k, [(e, h, l) for e, o, h, l, c in d.kbars(k)])


def run(d, k, n):
    b = d.kbars(k)
    return breaks(d, k, [(b[i][0], max(x[2] for x in b[i - n + 1:i + 1]), min(x[3] for x in b[i - n + 1:i + 1]))
                         for i in range(n - 1, len(b))])


def inside(d, k):
    b = d.kbars(k)
    return breaks(d, k, [(y[0], y[2], y[3]) for x, y in zip(b, b[1:]) if y[2] <= x[2] and y[3] >= x[3]])


def engulf(d, k):
    ev, b = [], d.kbars(k)
    for (_, po, _, _, pc), (end, o, _, _, c) in zip(b, b[1:]):
        if c > o and pc < po and o <= pc and c >= po:
            ev.append((end - 1, 1))
        if c < o and pc > po and o >= pc and c <= po:
            ev.append((end - 1, -1))
    return ev


def outside(d, k):
    b = d.kbars(k)
    return [(y[0] - 1, sign(y[4] - y[1])) for x, y in zip(b, b[1:]) if y[2] > x[2] and y[3] < x[3]]


def large(d, k):
    ev, b = [], d.kbars(k)
    for i in range(10, len(b)):
        usual = sum(x[2] - x[3] for x in b[i - 10:i]) / 10
        if at_least(b[i][2] - b[i][3], 2 * usual):
            ev.append((b[i][0] - 1, sign(b[i][4] - b[i][1])))
    return ev


# ------------------------------------------------------------------------------------------------ group C: quarter hours


def quarters(d, side_at):
    """READING: every quarter hour of the whole trading day, not only from 09:30 on."""
    return np.array([side_at(s) if s % 15 == 0 else 0 for s in READS], dtype=np.int8)


def half(d, s, w):
    return sign(d.close(s) - (d.hi(s, w) + d.lo(s, w)) / 2)


def since_open(d, s):
    first = d.minutes[0] if d.minutes else N_MIN
    return sign(d.close(s) - d.o[first]) if first < s else 0


# ------------------------------------------------------------------------------------------------ group D: point and figure


def point_and_figure(d, atr, share):
    """(catapult events, triple events)."""
    if math.isnan(atr) or not d.minutes:
        return [], []
    box = max(1, int(math.floor(share * atr / TICK + 0.5 + EPS))) * TICK
    js = d.minutes
    got = pnf.scan([d.h[j] for j in js], [d.l[j] for j in js], [d.c[j] for j in js], box=box)
    cat, tri = [], []
    for x in got["setups"]:
        ev = (js[x["trigger_bar"]], x["side"])
        if x["kind"] in ("bull_catapult", "bear_catapult"):
            if x["max7_from_R"] and x["above_pattern_low"]:
                cat.append(ev)
        else:
            tri.append(ev)
    return cat, tri


# ----------------------------------------------------------------------------------------------------- group E: levels


def levels(days, i):
    """{name: [(level, +1 a high / -1 a low / 0 neither, the first minute it exists)]}."""
    d = days[i]
    out = {"on": [], "pd": [], "pdc": []}
    night = [j for j in d.minutes if j < OPEN]
    if night:
        out["on"] = [(max(d.h[j] for j in night), 1, OPEN), (min(d.l[j] for j in night), -1, OPEN)]
    if i > 0 and days[i - 1].contract == d.contract:
        y = days[i - 1]
        js = [j for j in y.minutes if OPEN <= j < RTH_END]
        if js:
            out["pd"] = [(max(y.h[j] for j in js), 1, 0), (min(y.l[j] for j in js), -1, 0)]
            out["pdc"] = [(y.c[js[-1]], 0, 0)]       # READING: the last regular close, also when 14:59 has no bar
    return out


def pdhl(d, lv):
    """READING (all of group E): the previous close is the bar before on the same day; a day's first bar has none."""
    ev = []
    for level, kind, start in lv:
        for j, p in d.before.items():
            if kind * (d.c[j] - level) > 0 and not kind * (d.c[p] - level) > 0:
                ev.append((j, kind))
    return ev


def touches(d, j, p, level):
    """Bar j reaches the level from one side, and the bar before, p, did not reach it."""
    if d.l[p] <= level <= d.h[p]:
        return 0
    if d.c[p] < level <= d.h[j]:
        return 1
    if d.c[p] > level >= d.l[j]:
        return -1
    return 0


def touch(d, lv):
    return [(j, touches(d, j, p, level)) for level, _, start in lv for j, p in d.before.items() if j >= start]


def touch_round(d):
    ev = []
    for j, p in d.before.items():
        bottom, top = min(d.l[j], d.c[p]), max(d.h[j], d.c[p])
        for m in range(math.floor(bottom / 100), math.ceil(top / 100) + 1):
            ev.append((j, touches(d, j, p, 100.0 * m)))
    return ev


def sweep(d, lv, W):
    ev = []
    for level, kind, start in lv:                    # a high is swept upward, a low downward
        since = None
        for j, p in d.before.items():
            if j < start:
                continue
            far = d.h[j] if kind > 0 else d.l[j]
            if kind * (far - level) >= TICK and not kind * (d.c[p] - level) > 0:
                since = j
            if since is not None and j - since > W:
                since = None
            if since is not None and not kind * (d.c[j] - level) > 0:
                ev.append((j, kind))
                since = None
    return ev


def vwap(d, start):
    """{minute: (VWAP, sigma)} at each bar from `start`, that bar included, once there are 30 bars."""
    out, n, sv, sx, sxx, ref = {}, 0, 0.0, 0.0, 0.0, None
    for j in d.minutes:
        if j < start:
            continue
        tp = (d.h[j] + d.l[j] + d.c[j]) / 3
        ref = tp if ref is None else ref
        x = tp - ref
        n, sv, sx, sxx = n + 1, sv + d.v[j], sx + d.v[j] * x, sxx + d.v[j] * x * x
        if n >= 30 and sv > 0:
            mean = sx / sv
            out[j] = (ref + mean, math.sqrt(max(sxx / sv - mean * mean, 0.0)))
    return out


def vwap_events(d, vw, b):
    """(beyond events, reject events). READING: each close is held against the band of its own minute; a first close
    beyond needs a close not beyond a band before it, so a day that is beyond when the band begins gives nothing until it
    has been back; "inside" is not beyond that side of the band."""
    beyond, reject = [], []
    for kind in (1, -1):
        was, since = None, None
        for j, (mid, sigma) in vw.items():
            out = kind * (d.c[j] - (mid + kind * b * sigma)) > 0
            if out and was is False:
                beyond.append((j, kind))
                since = j
            if not out and since is not None:
                if j - since <= 30:
                    reject.append((j, kind))
                since = None
            was = out
    return beyond, reject


# --------------------------------------------------------------------------------------------------- groups F to M: reads


def back(gaps, limits):
    """`gaps`: c less the mean at each read; `limits`: q x U. READING: each read is held against its own U."""
    row = np.zeros(len(READS), dtype=np.int8)
    for i in range(1, len(READS)):
        g0, g1, x0, x1 = gaps[i - 1], gaps[i], limits[i - 1], limits[i]
        if any(math.isnan(z) for z in (g0, g1, x0, x1)) or not at_least(abs(g0), x0):
            continue
        if not at_least(abs(g1), x1) or sign(g1) == -sign(g0):
            row[i] = -sign(g0)
    return row


def pullback(d, s, w, a, shallow, deep, U):
    c, c0, top, bottom = d.close(s), d.close(s - w), d.hi(s, w), d.lo(s, w)
    up = down = False
    rise, fall = top - c0, c0 - bottom
    if rise > 0 and at_least(rise, a * U):
        up = shallow * rise <= 100 * (top - c) <= deep * rise
    if fall > 0 and at_least(fall, a * U):
        down = shallow * fall <= 100 * (c - bottom) <= deep * fall
    return int(up) - int(down)


def edge(c, top, bottom, q):
    if not top > bottom:
        return 0
    return int(at_least(c, top - q * (top - bottom))) - int(at_most(c, bottom + q * (top - bottom)))


def straight(d, s, w, e):
    move = d.r(s, w)
    if math.isnan(move):
        return 0
    path = sum(abs(d.last[j] - d.last[j - 1]) for j in range(s - w, s))
    return sign(move) if path > 0 and at_least(abs(move) / path * math.sqrt(w), e) else 0


# ----------------------------------------------------------------------------------------------- groups H, I, N: minutes


def failed(d, w, m):
    ev = []
    for kind in (1, -1):                             # breaks upward, breaks downward
        level = since = None
        for j in d.minutes:
            if since is not None and j - since > m:
                since = None
            if since is not None:
                if kind * (d.c[j] - level) <= 0:
                    ev.append((j, -kind))
                    since = None
                continue
            edge_before = d.hi(j, w) if kind > 0 else d.lo(j, w)
            if kind * (d.c[j] - edge_before) > 0:
                level, since = edge_before, j
    return ev


def quiet(d, w, q, U):
    ev, box = [], None
    for j in range(N_MIN):
        if j % 5 == 0 and j >= w:                    # the read at the moment j, before bar j exists
            top, bottom = d.hi(j, w), d.lo(j, w)
            if at_most(top - bottom, q * U[j]):
                box = (top, bottom, j)
        if box is None or not d.there[j]:
            continue
        top, bottom, since = box
        if j >= since + w:
            box = None
        elif d.c[j] > top or d.c[j] < bottom:
            ev.append((j, 1 if d.c[j] > top else -1))
            box = None
    return ev


def revisit(d, level_at, start, dist, U15):
    """(bounce events, break events) of one level. `U15[t]` is U(15) at the moment t.
    READINGS: U(15) and the VWAP are those of the very minute (window of the 15 minutes ending with that bar, the same
    minute on the days before); a bar's close comes after its reach, so the reaching bar's own close can be the close
    away and can be the bounce or break; the second reach is by a later bar than the close away; a bar that jumps over
    the level has reached it; within 15 minutes is up to and including the 15th minute after the second reach; when it
    has fired or lapsed the level counts as reached, and a new close away starts the next round."""
    bounce, brk_ = [], []
    phase, side, since = "new", 0, None
    for j in d.minutes:
        level = level_at(j)
        if j < start or level is None:
            continue
        gap, U = d.c[j] - level, U15[j + 1]
        p = d.before.get(j)
        came = sign(d.c[p] - level) if p is not None else 0
        reach = (d.l[j] <= level <= d.h[j]) or (came > 0 and d.l[j] <= level) or (came < 0 and d.h[j] >= level)
        if phase == "new" and reach:
            phase = "reached"
        elif phase == "away" and (d.l[j] <= level if side > 0 else d.h[j] >= level):
            phase, since = "again", j
        if phase == "again":
            if j - since > 15:
                phase = "reached"
            elif at_least(side * gap, 0.25 * U):
                bounce.append((j, side))
                phase = "reached"
            elif at_least(-side * gap, 0.25 * U):
                brk_.append((j, -side))
                phase = "reached"
        if phase == "reached" and at_least(abs(gap), dist * U) and gap != 0:
            phase, side = "away", sign(gap)
    return bounce, brk_


# ------------------------------------------------------------------------------------------------------------ the table


def one_day(days, i, past):
    d, out = days[i], {}
    atr = true_atr(days, i)
    U = {w: {s: median_before(past["range", w], i, s) for s in READS} for w in (5, 15, 30, 60, 120)}
    UV = {w: {s: median_before(past["vol", w], i, s) for s in READS} for w in (5, 15, 30)}
    U15 = [NAN] + [median_before(past["range", 15], i, t) for t in range(1, N_MIN + 1)]

    # A
    for k in (1, 2, 3, 5, 10, 15, 30, 60, 90):
        out[f"brk_{k}"] = read_events(brk(d, k))
    for k in (1, 3):
        for n in (4, 8):
            out[f"run1_{k}_{n}"] = read_events(run(d, k, n))
    for k in (5, 15, 30):
        for n in (2, 4, 8):
            out[f"run_{k}_{n}"] = read_events(run(d, k, n))
    # B
    for k in (5, 15, 30, 60):
        out[f"inside_{k}"] = read_events(inside(d, k))
        out[f"engulf_{k}"] = read_events(engulf(d, k))
    for k in (5, 15):
        out[f"outside_{k}"] = read_events(outside(d, k))
        out[f"large_{k}"] = read_events(large(d, k))
    # C
    for w in (1, 2, 3, 5, 10, 15, 30, 60, 120):
        out[f"mom_{w}"] = quarters(d, lambda s: sign(d.r(s, w)))
    for w in (15, 60):
        out[f"half_{w}"] = quarters(d, lambda s: half(d, s, w))
    out["since_open"] = quarters(d, lambda s: since_open(d, s))
    # D
    for share in ("0.01", "0.02", "0.025", "0.03", "0.04"):
        cat, tri = point_and_figure(d, atr, float(share))
        out[f"catapult_{share}"], out[f"triple_{share}"] = read_events(cat), read_events(tri)
    # E
    lv = levels(days, i)
    out["pdhl"] = read_events(pdhl(d, lv["pd"]))
    for name in ("on", "pd", "pdc"):
        out[f"touch_{name}"] = read_events(touch(d, lv[name]))
    out["touch_rn100"] = read_events(touch_round(d))
    for name in ("on", "pd"):
        for W in (5, 15):
            out[f"sweep_{name}_{W}"] = read_events(sweep(d, lv[name], W))
    day_vwap = vwap(d, 0)
    for anchor, vw in (("day", day_vwap), ("session", vwap(d, OPEN))):
        for b in (1, 2, 3):
            beyond, reject = vwap_events(d, vw, b)
            out[f"vwap_beyond_{anchor}_{b}"], out[f"vwap_reject_{anchor}_{b}"] = read_events(beyond), read_events(reject)
    for q in ("0.9", "0.97"):
        out[f"ext_{q}"] = read_state([
            sign(d.close(s) - d.ma(s, 60)) if past["ext"][i][s] >= quantile_before(past["ext"], i, s, float(q)) else 0
            for s in READS])
    for q in ("0.95", "0.99"):
        out[f"vsurge_{q}"] = read_state([
            sign(d.r(s, 5)) if past["surge"][i][s] >= quantile_before(past["surge"], i, s, float(q)) else 0
            for s in READS])
    # F
    for w in (30, 60):
        for q in ("0.25", "0.4", "0.55"):
            out[f"back_ma_{w}_{q}"] = back([d.close(s) - d.ma(s, w) for s in READS], [float(q) * U[w][s] for s in READS])
    mean_at, x = {}, NAN                             # the day's VWAP as it stands at each moment
    for j in range(N_MIN):
        x = day_vwap[j][0] if j in day_vwap else x
        mean_at[j + 1] = x
    for q in ("0.5", "1", "1.5"):
        out[f"back_vwap_{q}"] = back([d.close(s) - mean_at[s] for s in READS], [float(q) * U[60][s] for s in READS])
    # G
    for w in (60, 120):
        for a in ("0.4", "0.6"):
            for x0, x1 in ((20, 50), (35, 65)):
                out[f"pullback_{w}_{a}_{x0}-{x1}"] = read_state(
                    [pullback(d, s, w, float(a), x0, x1, U[w][s]) for s in READS])
    # H, I
    for w in (15, 30, 60):
        for m in (5, 10):
            out[f"failed_{w}_{m}"] = read_events(failed(d, w, m))
    for w in (15, 30):
        for q in ("0.6", "0.75", "0.9"):
            out[f"quiet_{w}_{q}"] = read_events(quiet(d, w, float(q), U[w]))
    # J
    def volume_state(w, busy, move_ok, side_w):
        """`busy(V, UV)` and `move_ok(|r|, U)` both hold; the side is the sign of r(side_w)."""
        return read_state([sign(d.r(s, side_w)) if busy(d.vol(s, w), UV[w][s]) and move_ok(abs(d.r(s, w)), U[w][s]) else 0
                           for s in READS])
    for w in (5, 15):
        for a in ("1.25", "1.5"):
            out[f"vol_big_{w}_{a}"] = volume_state(w, lambda V, M: at_least(V, float(a) * M),
                                                   lambda r, x: at_least(r, 0.5 * x), w)
        for a in ("1.1", "1.3"):
            out[f"vol_stuck_{w}_{a}"] = volume_state(w, lambda V, M: at_least(V, float(a) * M),
                                                     lambda r, x: at_most(r, 0.15 * x), 30)
    for w in (15, 30):
        for b in ("0.8", "1"):
            out[f"vol_dry_{w}_{b}"] = volume_state(w, lambda V, M: at_most(V, float(b) * M),
                                                   lambda r, x: at_least(r, 0.4 * x), w)
    # K
    for q in ("0.1", "0.2"):
        out[f"edge_hour_{q}"] = read_state([edge(d.close(s), d.hi(s, 60), d.lo(s, 60), float(q)) for s in READS])
        out[f"edge_day_{q}"] = read_state([edge(d.close(s), d.hi(s, s), d.lo(s, s), float(q)) for s in READS])
    # L
    for w in (30, 60):
        for e in ("1", "1.5", "2"):
            out[f"straight_{w}_{e}"] = read_state([straight(d, s, w, float(e)) for s in READS])
    # M
    R30 = {s: d.close(s - 5) - d.close(s - 35) for s in READS}
    for a in ("0.3", "0.5", "0.7"):
        out[f"faster_{a}"] = read_state([
            sign(R30[s]) if at_least(abs(R30[s]), 0.3 * U[30][s]) and sign(d.r(s, 5)) == sign(R30[s])
            and at_least(abs(d.r(s, 5)), float(a) * U[5][s]) else 0 for s in READS])
        out[f"slower_{a}"] = read_state([
            sign(R30[s]) if at_least(abs(R30[s]), float(a) * U[30][s])
            and at_most(sign(R30[s]) * d.r(s, 5), 0.1 * U[5][s]) else 0 for s in READS])
    # N
    for name in ("vwap", "on", "pd"):
        for dist in ("0.5", "1"):
            bounce, brk_ = [], []
            if name == "vwap":
                lines = [(lambda j: day_vwap[j][0] if j in day_vwap else None, 0)]
            else:
                # READING: an overnight level exists from 09:30 on, so only bars from 09:30 on can have reached it
                lines = [((lambda j, x=level: x), start) for level, _, start in lv[name]]
            for level_at, start in lines:
                b0, b1 = revisit(d, level_at, start, float(dist), U15)
                bounce += b0
                brk_ += b1
            out[f"revisit_{name}_bounce_{dist}"] = read_events(bounce)
            out[f"revisit_{name}_break_{dist}"] = read_events(brk_)
    return out


def table(bars):
    """(the days, {signal id: int8 array of shape (days, 276)})."""
    days = read_days(bars)
    past = {}
    for w in (5, 15, 30, 60, 120):                   # by day, by moment t (0 .. 1380)
        moments = range(N_MIN + 1) if w == 15 else [0] + READS
        past["range", w] = [{t: d.hi(t, w) - d.lo(t, w) for t in moments} for d in days]
    for w in (5, 15, 30):
        past["vol", w] = [{s: d.vol(s, w) for s in READS} for d in days]
    past["ext"], past["surge"] = [], []
    for i, d in enumerate(days):
        atr = true_atr(days, i)
        past["ext"].append({s: abs(d.close(s) - d.ma(s, 60)) / atr if atr > 0 else NAN for s in READS})
        usual = {s: median_before(past["vol", 5], i, s) for s in READS}
        past["surge"].append({s: d.vol(s, 5) / usual[s] if usual[s] > 0 else NAN for s in READS})
    rows = [one_day(days, i, past) for i in range(len(days))]
    ids = list(rows[0]) if rows else []
    return [d.name for d in days], {x: np.array([r[x] for r in rows], dtype=np.int8) for x in ids}
