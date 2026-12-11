"""Q-294, Q-296: the calibration of the trigger screen's deciding statistic (F-15 section 17) and the positive
control's power half -- synthetic worlds (mean-zero drifts and a fair-coin side in W1 to W3; a drift of one sign a
year with a side lean that follows it in W4) walked through the screen's own book, walk, costs, r0 and statistic.

    from extended import ts_calibration as CAL
    rec = CAL.calibrate(R=2000, R0=2000, RP=200, fee=fee_at_20)    # the lead's clean run (synthetic: no bar)
    rec.passed, rec.frame                                           # the verdict and its table
    CAL.positive_control(fee=..., sessions=..., drift=...)          # LB > 0 with a drift in the trigger's direction

**The bracket every world trades:** a stop of `CAL_STOP` = 20 ticks, its target at w = 1 only (F-14 also read w = 2
in W1 and W2), with the caller's MNQ fee at that stop (`stage2_fee`: Stage 2's `atlas_a3.fee_by_stop` under section
5's profile, imported in a process of its own), so a tick of cost is a material share of an R.

**The worlds** (section 17; each world replicate one `default_rng([block, stream, i])`):

* **W1** -- 500 weekday sessions from 2020-01-06; each session's minute volatility from a two-state regime (calm
  `SIGMA_CALM` ticks a minute, stressed twice that, a state lasting a geometric number of sessions with mean 10); a
  session drift, Gaussian, mean zero, spread `drift_sd` (ticks a minute) set by W1's pilot; a synthetic trigger offering
  eight market alerts a session (09:00, then every 30 minutes, L = 5), its side one fair coin a session.
* **W2** -- 104 weeks of five sessions (from 2020-01-06), one trade a session (one alert at 09:00), the calm volatility
  (an interpretation: section 17 gives W2 no regime), a Gaussian week drift of spread s_W shared by the week's five
  sessions and a Gaussian session drift of spread s_W / 10. **Its side is one fair coin a week** (F-15 writes it as
  declared; the build's reading of F-14, accepted under E-387 (2)).
* **W3** -- 10 weeks of five sessions, otherwise W2.
* **W4** -- 500 weekday sessions from 2020-01-06, as W1's; the calm sigma only (no regime); a drift of `W4_DRIFT`
  (+0.2 ticks a minute, a twentieth of `SIGMA_CALM`) in every session and minute of 2020 and of -0.2 in every session
  and minute of 2021 (the year a session's trading date's); W1's eight market alerts and the five-account book; its
  side long with probability `W4_LONG` (0.7) in 2020 and 0.3 in 2021, one draw a session, independent of the path.
  Its replicates are stream 8's; it has no pilot and no null-mean cell, and is read uncentred only.

**The pilots, each on its own stream, before any replicate is drawn:**

* **W2's** (stream 7, section 17's rule): bisection over s_W, R_P world replicates a step (step s drawing
  i = s R_P + j), at most 20 steps, until the pilot's week share of the excess variance -- the one-way random-effects
  (ANOVA) estimator over the replicates' weeks, pooled -- is 0.5 within 0.05; W3 uses the same s_W.
* **W1's** (stream 2): the same rule over `drift_sd` with the sessions as the groups and the target 0.3 within 0.05 --
  an interpretation: section 17 says only "so that the within-session correlation of excesses at the five-a-session
  book is about 0.3", read at w = 1.

  Each pilot fails loudly (`CalibrationRefused`) if its 20 steps end outside the tolerance: nothing is retuned.

**The null mean mu0** (stream 6): for each cell c in section 14's order (W1, W2, W3, each at w = 1), the mean excess
of every trade of R_0 world replicates i = c R_0 + j.

**The declared statistic is e_bal with its linearised SE** (`ts_stats.balanced`, the half's years those of the
world's sessions), in every world. A replicate with no trade of one side in a year of its read has no e_bal: it is
excluded from that world's rates and means (every statistic read on that world, the mutations' included: one
conditioning), and the count excluded is reported. **The checks** (section 17's pass line, at w = 1): in W1 and W2,
the one-sided rejection rate of LB > 0, LB read on the centred excess e - mu0 at levels 0.05 and 0.01, at most
p + 2.576 sqrt(p (1 - p) / R) (R the replicates kept); and the mean check, the replicates' mean uncentred e_bal at
most 2.576 times its replicate standard deviation over sqrt(R) above zero; in W4 the mean check alone. Beside: the
rate at 0.025 / 4, the lower tail, W3's declared rates, W4's uncentred rates, the pooled e_bar's mean in every world,
W1's mean gross g / S of each session's first trade and of its later trades, the excluded counts. **The mutations**,
each read in its world at w = 1: (i) `unclustered`, the trade-level SE, in W1, the rate check; (ii) `week_shift`, the
week key shifted by -1 day, in W2, the rate check; (iii) `normal_z`, the normal z for Student's t, in W3, the rate
check; (iv) `r0_twice`, r0 charging the costs twice, in W1, the rate check and the mean check; (v) `pooled`, the pooled
e_bar in place of e_bal, in W4, the mean check; (vi) `half_balanced`, e_bal balanced over the half instead of year by
year, in W4, the mean check. **The calibration passes** when the declared statistic passes in W1 and W2 (rates and
mean) and in W4 (mean), and every mutation fails its pass line where it is read.
"""
from __future__ import annotations

import math
import time
from dataclasses import dataclass, field
from datetime import date, timedelta
from typing import Any, Callable, Mapping, Sequence

import numpy as np
import pandas as pd

from extended import triggers as T
from extended import ts_book as TB
from extended import ts_pool as TP
from extended import ts_screen as TSS
from extended import ts_stats as ST
from extended import walker as W

TASK = "Q-296"
CAL_STOP = 20
SIGMA_CALM = 4.0                         # ticks a minute (the stressed state twice)
STRESS_MULT = 2.0
REGIME_MEAN = 10                         # sessions a state lasts on average (geometric)
P0 = 13000.0
SUBSTEPS = 4
FIRST_IDX, LAST_IDX = W.slot(8, 30) + 1, W.slot(15, 20) + 1     # the bars generated (stamped 08:30 to 15:20)
W1_ALERTS = tuple(W.slot(9, 0) + 30 * k for k in range(8))
W2_ALERTS = (W.slot(9, 0),)
START = date(2020, 1, 6)                 # a Monday inside the choice years
W1_SESSIONS, W2_WEEKS, W3_WEEKS = 500, 104, 10
W4_SESSIONS = 500                        # W4: as W1's
W4_DRIFT = SIGMA_CALM / 20.0             # +0.2 ticks a minute in 2020, -0.2 in 2021 (section 17, the red team's n-2)
W4_LONG = 0.7                            # the side long with probability 0.7 in 2020 and 1 - 0.7 = 0.3 in 2021
W4_SIGN = {"2020": 1, "2021": -1}        # the drift's and the lean's sign by the session's year
W1_ICC, W2_SHARE, PILOT_TOL, PILOT_STEPS = 0.3, 0.5, 0.05, 20
LEVELS = (0.05, 0.01)
BAND_Z = 2.576
WORLDS = ("W1", "W2", "W3", "W4")
BRACKETS = {"W1": (1.0,), "W2": (1.0,), "W3": (1.0,), "W4": (1.0,)}
#: each mutation's world and bracket, and the check it must fail ("rate", "any": the rate or the mean, "mean")
MUTATIONS = {"unclustered": ("W1", (1.0,)), "week_shift": ("W2", (1.0,)), "normal_z": ("W3", (1.0,)),
             "r0_twice": ("W1", (1.0,)), "pooled": ("W4", (1.0,)), "half_balanced": ("W4", (1.0,))}
MUTATION_CHECK = {"unclustered": "rate", "week_shift": "rate", "normal_z": "rate", "r0_twice": "any",
                  "pooled": "mean", "half_balanced": "mean"}
#: the worlds whose declared statistic decides, and the checks read there (W3's and W4's rates are reported beside)
DECLARED_CHECKS = {"W1": "both", "W2": "both", "W4": "mean"}
UNCENTRED = ("W4",)                      # read uncentred only: no mu0
REPLICATE_STREAM = {"W1": TSS.STREAM_W1, "W2": TSS.STREAM_W2, "W3": TSS.STREAM_W3, "W4": TSS.STREAM_W4}
# Each role's (stream, base): replicate i of a role draws from TSS.rng(stream, base + i) -- section 14's streams at base
# 0. The unit tests pass their own map (every role on stream 1, the tests' stream, at disjoint bases), so no test draws
# a production stream.
ROLES = {"W1": (TSS.STREAM_W1, 0), "W2": (TSS.STREAM_W2, 0), "W3": (TSS.STREAM_W3, 0), "W4": (TSS.STREAM_W4, 0),
         "null": (TSS.STREAM_NULL_MEAN, 0), "pilot_W1": (TSS.STREAM_W1_PILOT, 0), "pilot_W2": (TSS.STREAM_W2_PILOT, 0)}


class CalibrationRefused(RuntimeError):
    """A pilot that ends outside its tolerance, or a check that cannot be read."""


def stage2_fee(stop_ticks: int) -> float:
    """Stage 2's per-contract fee at the stop (`atlas_a3.fee_by_stop`, the `assumed` profile, FV3-C's fresh Combine):
    imports the vendored engine -- call it in a process of its own (the clean run's), never in the test runner."""
    from extended import use_vendored_stage2

    use_vendored_stage2()
    import atlas_a3 as A

    cfg = A.config(A.FAMILY)
    return float(A.fee_by_stop(A.fv3_config(cfg), (int(stop_ticks),), float(A.TICK_VALUE))[int(stop_ticks)])


def costs_of(fee: float) -> W.Costs:
    return W.Costs(float(fee), 0.5, float(W.SLIP_TICKS))


def weekdays(n: int, start: date = START) -> list[str]:
    out, d = [], start
    while len(out) < n:
        if d.weekday() < 5:
            out.append(d.isoformat())
        d += timedelta(days=1)
    return out


@dataclass(frozen=True)
class CalMarks:
    """The calibration's synthetic trigger: market offers at fixed alerts, live five minutes later."""

    alerts: tuple[int, ...]
    source: str = field(default="cal", init=False)

    def offers(self, data, i, ctx):
        return [T.Offer("p16", ctx.session, a, k, a, a + T.REFERENCE_L, T.MARKET, tag="cal")
                for k, a in enumerate(self.alerts)]


@dataclass(frozen=True)
class World:
    name: str
    dates: tuple[str, ...]
    hist: T.History
    sides: np.ndarray                    # a session's side (W1: a coin a session; W2, W3: a coin a week; W4: leaned)


def _bars(rng: np.random.Generator, sigma: np.ndarray, drift: np.ndarray) -> tuple[np.ndarray, ...]:
    """Minute bars [sessions, 1441] from 08:30 to 15:20: a random walk in ticks with the session's sigma and drift
    (ticks a minute), SUBSTEPS steps a minute, rounded to whole ticks; NaN elsewhere."""
    n = sigma.size
    M = LAST_IDX - FIRST_IDX + 1
    z = rng.standard_normal((n, M * SUBSTEPS))
    inc = z * (sigma[:, None] / math.sqrt(SUBSTEPS)) + drift[:, None] / SUBSTEPS
    path = np.concatenate([np.zeros((n, 1)), np.cumsum(inc, axis=1)], axis=1)
    path = np.rint(path)
    o = path[:, :-1:SUBSTEPS][:, :M]
    blocks = np.stack([path[:, k:k + M * SUBSTEPS:SUBSTEPS][:, :M] for k in range(SUBSTEPS + 1)], axis=-1)
    h, l, c = blocks.max(axis=-1), blocks.min(axis=-1), blocks[..., -1]
    out = []
    for x in (o, h, l, c):
        a = np.full((n, 1441), np.nan)
        a[:, FIRST_IDX:LAST_IDX + 1] = P0 + x * W.TICK
        out.append(a)
    return tuple(out)


def make_world(name: str, rng: np.random.Generator, *, drift_sd: float = 0.0, s_w: float = 0.0,
               planted: float = 0.0, n_sessions: int | None = None) -> World:
    """One world replicate (the module docstring). `planted` > 0 is the positive control: each session's drift is
    the coin side times `planted` (ticks a minute), the trigger's direction."""
    if name == "W1":
        n = int(n_sessions or W1_SESSIONS)
        stressed = np.zeros(n, dtype=bool)
        state = bool(rng.random() < 0.5)
        for d in range(n):
            if d and rng.random() < 1.0 / REGIME_MEAN:
                state = not state
            stressed[d] = state
        sigma = np.where(stressed, SIGMA_CALM * STRESS_MULT, SIGMA_CALM)
        drift = rng.normal(0.0, float(drift_sd), n) if drift_sd > 0 else np.zeros(n)
    elif name == "W4":
        n = int(n_sessions or W4_SESSIONS)
        sign = np.array([W4_SIGN.get(d[:4], 0) for d in weekdays(n)], dtype=float)
        if not np.all(sign != 0):
            raise CalibrationRefused("W4's sessions lie in 2020 and 2021 only (section 17)")
        sigma = np.full(n, SIGMA_CALM)
        drift = sign * W4_DRIFT
    elif name in ("W2", "W3"):
        weeks = W2_WEEKS if name == "W2" else W3_WEEKS
        n = 5 * weeks
        sigma = np.full(n, SIGMA_CALM)
        wk = np.repeat(rng.normal(0.0, float(s_w), weeks) if s_w > 0 else np.zeros(weeks), 5)
        drift = wk + (rng.normal(0.0, float(s_w) / 10.0, n) if s_w > 0 else np.zeros(n))
    else:
        raise CalibrationRefused(f"unknown world {name!r}")
    if name == "W1":
        sides = np.where(rng.random(n) < 0.5, 1, -1)
    elif name == "W4":                   # one draw a session, independent of the path; the lean follows the drift
        p_long = np.where(sign > 0, W4_LONG, 1.0 - W4_LONG)
        sides = np.where(rng.random(n) < p_long, 1, -1)
    else:                                # one coin a week: the week's trades share its drift (see the docstring)
        sides = np.repeat(np.where(rng.random(n // 5) < 0.5, 1, -1), 5)
    if planted:
        drift = drift + sides * float(planted)
    o, h, l, c = _bars(rng, sigma, drift)
    dates = tuple(weekdays(n))
    hist = T.History.from_arrays(dates, ["CAL"] * n, o, h, l, c)
    return World(name, dates, hist, sides)


def trades_of(world: World, w: float, fee: float) -> pd.DataFrame:
    """Every trade of the world at the bracket (20 ticks, w) through the screen's book: date, year, side, the kind of
    order, gross ticks, net R, r0, excess."""
    alerts = W1_ALERTS if world.name in ("W1", "W4") else W2_ALERTS
    trig = CalMarks(alerts)
    costs = costs_of(fee)
    book = TB.Book()
    rows = []
    for i, d in enumerate(world.dates):
        s = int(world.sides[i])
        day = TB.book_day(trig, lambda o, s=s: s, world.hist, i, T.DayContext(i, d), w=float(w), costs=costs,
                          book=book, stop=CAL_STOP)
        for t in day.trades:
            rows.append((d, d[:4], int(t["side"]), t["order_kind"], int(t["gross_ticks"]), t["net_r"], t["r0"],
                         t["excess"]))
    return pd.DataFrame(rows, columns=["date", "year", "side", "order_kind", "gross_ticks", "net_r", "r0", "excess"])


def years_of(world: World) -> tuple[str, ...]:
    """The half's years of a world: those of its sessions (e_bal's Y)."""
    return tuple(sorted({d[:4] for d in world.dates}))


def one_way_share(values: np.ndarray, groups: Sequence[Any]) -> float:
    """The one-way random-effects (ANOVA) estimator of the between-group share of the variance, unbalanced groups:
    (MSB - MSW) / (MSB + (n0 - 1) MSW), n0 = (N - sum n_g^2 / N) / (G - 1)."""
    x = np.asarray(values, dtype=float)
    keys: dict[Any, int] = {}
    idx = np.array([keys.setdefault(g, len(keys)) for g in groups])
    G, N = len(keys), x.size
    if G < 2 or N <= G:
        return float("nan")
    ng = np.bincount(idx, minlength=G).astype(float)
    mg = np.bincount(idx, weights=x, minlength=G) / ng
    m = x.mean()
    msb = float((ng * (mg - m) ** 2).sum() / (G - 1))
    msw = float(((x - mg[idx]) ** 2).sum() / (N - G))
    n0 = (N - float((ng ** 2).sum()) / N) / (G - 1)
    return (msb - msw) / (msb + (n0 - 1.0) * msw)


def _pilot_unit(state: Any, u: tuple) -> tuple[np.ndarray, list]:
    """One pilot replicate (a pool's unit): its trades' excess and their groups (session or week)."""
    name, stream, i, j, mid, fee, block = u
    rg = TSS.rng(stream, i, block)
    wd = make_world(name, rg, drift_sd=mid) if name == "W1" else make_world(name, rg, s_w=mid)
    t = trades_of(wd, 1.0, fee)
    return t["excess"].to_numpy(), [(j, d if name == "W1" else TB.week_key(d)) for d in t["date"]]


def _null_unit(state: Any, u: tuple) -> tuple[float, int]:
    """One null-mean replicate (a pool's unit): its trades' excess summed, and their number."""
    name, w, stream, i, fee, spreads, block = u
    t = trades_of(_world(name, TSS.rng(stream, i, block), spreads), w, fee)
    return float(t["excess"].sum()), len(t)


def _replicate_unit(state: Any, u: tuple) -> list[tuple[tuple[str, str, float], dict[str, Any]]]:
    """One calibration replicate (a pool's unit): the declared statistic and its world's mutations at w = 1."""
    name, stream, i, spreads, fee, mu0, block = u
    stats_here = ["declared"] + [m for m, (wd, _) in MUTATIONS.items() if wd == name]
    wd = _world(name, TSS.rng(stream, i, block), spreads)
    Y = years_of(wd)
    out = []
    for w in BRACKETS[name]:
        t = trades_of(wd, w, fee)
        m0 = 0.0 if name in UNCENTRED else float(mu0[(name, w)])
        dec = statistics(t, m0, Y)
        for st in stats_here:
            if st != "declared" and w not in MUTATIONS[st][1]:
                continue
            if dec["excluded"]:
                out.append(((name, st, w), {"excluded": True}))
                continue
            out.append(((name, st, w), dec if st == "declared" else statistics(t, m0, Y, mutation=st)))
    return out


def _pool(pool: Any) -> Any:
    """The caller's pool, or a one-process pool of our own (it holds no process and nothing to close)."""
    return pool if pool is not None else TP.Pool(1).__enter__()


def pilot(name: str, *, fee: float, RP: int, lo: float, hi: float, block: int | None = None,
          log: Callable[[str], None] | None = None, pool: Any = None,
          roles: Mapping[str, tuple[int, int]] | None = None) -> dict[str, Any]:
    """W1's or W2's pilot (the module docstring): the spread found and its trace; refuses outside the tolerance.
    A step's RP replicates are spread over `pool` (`ts_pool.Pool`) and reduced in their order."""
    stream, base = (roles or ROLES)[f"pilot_{name}"]
    target = W1_ICC if name == "W1" else W2_SHARE
    trace = []
    a, b = float(lo), float(hi)
    pool = _pool(pool)
    for s in range(PILOT_STEPS):
        mid = 0.5 * (a + b)
        vals, groups = [], []
        for v, g in pool.map(_pilot_unit, [(name, stream, base + s * int(RP) + j, j, mid, fee, block)
                                         for j in range(int(RP))]):
            vals.append(v)
            groups += g
        share = one_way_share(np.concatenate(vals), groups)
        trace.append((s, mid, share))
        if log:
            log(f"pilot {name} step {s}: spread {mid:.6g} share {share:.4f}")
        if abs(share - target) <= PILOT_TOL:
            return {"world": name, "spread": mid, "share": share, "steps": s + 1, "trace": trace}
        if share < target:
            a = mid
        else:
            b = mid
    raise CalibrationRefused(f"REFUSED: {name}'s pilot ended after {PILOT_STEPS} steps at share {trace[-1][2]:.4f}, "
                             f"outside {target} +/- {PILOT_TOL}; nothing is retuned (section 17)")


def null_mean(cell: int, *, fee: float, R0: int, spreads: Mapping[str, float], block: int | None = None,
              pool: Any = None, roles: Mapping[str, tuple[int, int]] | None = None) -> float:
    """mu0 of section 14's cell `cell` (W1, W2, W3, each at w = 1): the mean excess of every trade of R_0 world
    replicates on stream 6, i = c R_0 + j (spread over `pool`, summed in j's order)."""
    if not 0 <= int(cell) < len(TSS.NULL_MEAN_CELLS):
        raise CalibrationRefused(f"cell {cell} is not one of section 14's {len(TSS.NULL_MEAN_CELLS)} null-mean cells")
    name, w = TSS.NULL_MEAN_CELLS[int(cell)]
    pool = _pool(pool)
    tot, n = 0.0, 0
    stream, base = (roles or ROLES)["null"]
    for sj, nj in pool.map(_null_unit, [(name, w, stream, base + int(cell) * int(R0) + j, fee, dict(spreads), block)
                                        for j in range(int(R0))]):
        tot += sj
        n += nj
    return tot / n


def _world(name: str, rg: np.random.Generator, spreads: Mapping[str, float]) -> World:
    if name == "W1":
        return make_world(name, rg, drift_sd=spreads["W1"])
    if name == "W4":
        return make_world(name, rg)
    return make_world(name, rg, s_w=spreads["W2"])


def gross_first_later(t: pd.DataFrame) -> tuple[float, float]:
    """W1's beside reading (the red team's m-1): the mean gross g / S of each session's first trade, and of its later
    trades."""
    if t.empty:
        return float("nan"), float("nan")
    g = t["gross_ticks"].to_numpy(dtype=float) / CAL_STOP
    first = ~t["date"].duplicated().to_numpy()
    a = float(g[first].mean()) if first.any() else float("nan")
    b = float(g[~first].mean()) if (~first).any() else float("nan")
    return a, b


def statistics(t: pd.DataFrame, mu0: float, years: Sequence[str] | None = None, *,
               mutation: str | None = None) -> dict[str, Any]:
    """One replicate's readings under the declared statistic (e_bal and its linearised SE) or a mutation: the LB's
    rejections on the excess centred by `mu0` at each level (and at 0.025 / 4) and the lower tail, and `mean_stat`,
    the uncentred value the mean check reads (e_bal; the pooled e_bar for mutation (v)). `excluded` when e_bal is not
    defined (a (side, year) of the read holds no trade). The pooled e_bar's uncentred mean and W1's first- and
    later-trade gross ride beside."""
    e = t["excess"].to_numpy(dtype=float)
    if mutation == "r0_twice":
        e = (t["net_r"] - 2.0 * t["r0"]).to_numpy(dtype=float)
    shift = -1 if mutation == "week_shift" else 0
    weeks = [TB.week_key(d, shift) for d in t["date"]]
    sess = list(t["date"])
    Y = tuple(years) if years is not None else tuple(sorted(set(t["year"])))
    if mutation == "pooled":
        c = ST.clustered(e - mu0, sess, weeks)
        est, se, G, defined = c.e_bar, c.se, c.G, c.n > 0
    else:
        b = ST.balanced(e - mu0, t["side"].to_numpy(dtype=int), list(t["year"]), sess, weeks, Y=Y,
                        unclustered=(mutation == "unclustered"), by_year=(mutation != "half_balanced"))
        est, se, G, defined = b.e_bal, b.se, b.G, b.defined
    if not defined:
        return {"excluded": True}
    normal = mutation == "normal_z"
    gf, gl = gross_first_later(t)
    out = {"excluded": False, "mean_stat": float(est) + float(mu0), "e_bar": float(e.mean()) if e.size else float("nan"),
           "n": int(e.size), "G": int(G), "g_first": gf, "g_later": gl}
    for a in LEVELS + (TSS.ONE_SIDED / TSS.N_LIST,):
        tq = ST.t_star(G, alpha=a, normal=normal)
        out[f"rej_{a:g}"] = bool(est - tq * se > 0)
        out[f"low_{a:g}"] = bool(est + tq * se < 0)
    return out


def band_hi(p: float, R: int) -> float:
    return p + BAND_Z * math.sqrt(p * (1 - p) / R) if R > 0 else float("nan")


def band_lo(p: float, R: int) -> float:
    return p - BAND_Z * math.sqrt(p * (1 - p) / R) if R > 0 else float("nan")


def _nanmean(x: Sequence[float]) -> float:
    a = np.asarray([v for v in x if math.isfinite(float(v))], dtype=float)
    return float(a.mean()) if a.size else float("nan")


def pass_line(reads: Sequence[Mapping[str, Any]]) -> dict[str, Any]:
    """Section 17's pass line on the replicates' readings, the excluded ones set aside (counted): each level's rate at
    most its band's upper edge at the replicates kept, and the mean check (the mean of `mean_stat` at most 2.576 sd /
    sqrt(R) above zero). Fewer than two replicates kept: nothing passes (an unreadable line is never a pass)."""
    kept = [r for r in reads if not r.get("excluded")]
    R = len(kept)
    nan = float("nan")
    if R < 2:
        return {"R": R, "excluded": len(reads) - R, "rates": {a: nan for a in LEVELS}, "rate_ok": False,
                "mean": nan, "mean_sd": nan, "mean_ok": False, "passes": False, "rate_list": nan,
                "low": {a: nan for a in LEVELS}, "pooled_mean": nan, "g_first": nan, "g_later": nan}
    rates = {a: float(np.mean([r[f"rej_{a:g}"] for r in kept])) for a in LEVELS}
    rate_ok = all(rates[a] <= band_hi(a, R) for a in LEVELS)
    eb = np.array([r["mean_stat"] for r in kept], dtype=float)
    m, sd = float(eb.mean()), float(eb.std(ddof=1))
    mean_ok = bool(m <= BAND_Z * sd / math.sqrt(R))
    return {"R": R, "excluded": len(reads) - R, "rates": rates, "rate_ok": bool(rate_ok), "mean": m, "mean_sd": sd,
            "mean_ok": mean_ok, "passes": bool(rate_ok and mean_ok),
            "rate_list": float(np.mean([r[f"rej_{TSS.ONE_SIDED / TSS.N_LIST:g}"] for r in kept])),
            "low": {a: float(np.mean([r[f"low_{a:g}"] for r in kept])) for a in LEVELS},
            "pooled_mean": _nanmean([r["e_bar"] for r in kept]),
            "g_first": _nanmean([r["g_first"] for r in kept]), "g_later": _nanmean([r["g_later"] for r in kept])}


@dataclass
class Record:
    spreads: dict[str, float]
    pilots: dict[str, Any]
    mu0: dict[tuple[str, float], float]
    lines: dict[tuple[str, str, float], dict[str, Any]]
    passed: bool
    seconds: float

    def frame(self) -> pd.DataFrame:
        rows = []
        for (world, stat, w), pl in self.lines.items():
            for a in LEVELS:
                rows.append({"section": "rate", "world": world, "statistic": stat, "w": w, "level": a,
                             "value": pl["rates"][a], "band_hi": band_hi(a, pl["R"]), "band_lo": band_lo(a, pl["R"]),
                             "lower_tail": pl["low"][a], "passes": pl["rate_ok"], "R": pl["R"]})
            rows.append({"section": "mean", "world": world, "statistic": stat, "w": w, "level": float("nan"),
                         "value": pl["mean"],
                         "band_hi": BAND_Z * pl["mean_sd"] / math.sqrt(pl["R"]) if pl["R"] > 0 else float("nan"),
                         "band_lo": float("nan"), "lower_tail": float("nan"), "passes": pl["mean_ok"], "R": pl["R"]})
            rows.append({"section": "rate_list", "world": world, "statistic": stat, "w": w,
                         "level": TSS.ONE_SIDED / TSS.N_LIST, "value": pl["rate_list"], "band_hi": float("nan"),
                         "band_lo": float("nan"), "lower_tail": float("nan"), "passes": True, "R": pl["R"]})
            for sec, val in (("excluded", pl["excluded"]), ("pooled_mean", pl["pooled_mean"]),
                             ("g_first", pl["g_first"]), ("g_later", pl["g_later"])):
                rows.append({"section": sec, "world": world, "statistic": stat, "w": w, "level": float("nan"),
                             "value": float(val), "band_hi": float("nan"), "band_lo": float("nan"),
                             "lower_tail": float("nan"), "passes": True, "R": pl["R"]})
        for (world, w), m in self.mu0.items():
            rows.append({"section": "mu0", "world": world, "statistic": "declared", "w": w, "level": float("nan"),
                         "value": m, "band_hi": float("nan"), "band_lo": float("nan"), "lower_tail": float("nan"),
                         "passes": True, "R": float("nan")})
        for k, v in self.spreads.items():
            rows.append({"section": "spread", "world": k, "statistic": "pilot", "w": 1.0, "level": float("nan"),
                         "value": v, "band_hi": float("nan"), "band_lo": float("nan"),
                         "lower_tail": self.pilots[k]["share"], "passes": True, "R": float("nan")})
        return pd.DataFrame(rows)


def verdict(lines: Mapping[tuple[str, str, float], Mapping[str, Any]]) -> bool:
    """The declared statistic passes in W1 and W2 (rates and mean) and in W4 (mean) at w = 1; every mutation fails its
    check where it is read (`MUTATION_CHECK`). A line not read refuses (an unreadable line is never a pass)."""
    def get(key):
        pl = lines.get(key)
        if pl is None or int(pl.get("R", 0)) < 2:
            return None
        return pl

    ok = True
    for wd, what in DECLARED_CHECKS.items():
        for w in BRACKETS[wd]:
            pl = get((wd, "declared", w))
            ok &= pl is not None and bool(pl["passes"] if what == "both" else pl["mean_ok"])
    for m, (wd, ws) in MUTATIONS.items():
        for w in ws:
            pl = get((wd, m, w))
            if pl is None:
                return False
            chk = MUTATION_CHECK[m]
            ok &= not (pl["rate_ok"] if chk == "rate" else pl["mean_ok"] if chk == "mean" else pl["passes"])
    return bool(ok)


def calibrate(*, R: int, R0: int, RP: int, fee: float, block: int | None = None,
              pilot_bounds: Mapping[str, tuple[float, float]] | None = None,
              pilots: Mapping[str, Mapping[str, Any]] | None = None,
              log: Callable[[str], None] | None = None, workers: int = 1,
              peaks: dict[int, float] | None = None, roles: Mapping[str, tuple[int, int]] | None = None) -> Record:
    """The whole calibration (the module docstring): the pilots, mu0, then R replicates of each world, the declared
    statistic and the mutations read off the same replicates. `pilots` given (the unit tests' small runs only; the
    script never passes it) replaces the pilots' search by their results, recorded as given. `workers` spreads the
    replicates over processes (`ts_pool`): each replicate's seed is its role's (stream, i), the reductions run in i's
    order, so the record is the same at any count; `peaks` receives each process's peak working set (MB)."""
    t0 = time.perf_counter()
    TSS.check_null_cells(TSS.NULL_MEAN_CELLS)          # section 14's cells, in its order: a fourth refuses
    bounds = dict(pilot_bounds or {"W1": (0.0, SIGMA_CALM), "W2": (0.0, SIGMA_CALM)})
    with TP.Pool(workers) as pool:
        if pilots is None:
            pilots = {k: pilot(k, fee=fee, RP=RP, lo=bounds[k][0], hi=bounds[k][1], block=block, log=log, pool=pool,
                            roles=roles)
                      for k in ("W1", "W2")}
        pilots = {k: dict(v) for k, v in pilots.items()}
        spreads = {k: float(v["spread"]) for k, v in pilots.items()}
        mu0 = {TSS.NULL_MEAN_CELLS[c]: null_mean(c, fee=fee, R0=R0, spreads=spreads, block=block, pool=pool,
                                                   roles=roles)
               for c in range(len(TSS.NULL_MEAN_CELLS))}
        reads: dict[tuple[str, str, float], list] = {}
        step = 100
        for name in WORLDS:
            for a in range(0, int(R), step):
                stream, base = (roles or ROLES)[name]
                units = [(name, stream, base + i, spreads, fee, mu0, block) for i in range(a, min(a + step, int(R)))]
                for out in pool.map(_replicate_unit, units):
                    for key, st in out:
                        reads.setdefault(key, []).append(st)
                if log:
                    log(f"{name}: {min(a + step, int(R))} of {R} replicates, peak {pool.peak_mb():.0f} MB a process")
        if peaks is not None:
            peaks.update(pool.peaks_mb)
    lines = {k: pass_line(v) for k, v in reads.items()}
    return Record(spreads, pilots, mu0, lines, verdict(lines), time.perf_counter() - t0)


def positive_control(*, fee: float, sessions: int, planted: float, index: int = 0, w: float = 1.0,
                     block: int | None = None) -> dict[str, Any]:
    """The power half (section 17): a W1-shaped world whose session drift runs in the trigger's direction by
    `planted` ticks a minute; the screen's LB on e_bal (uncentred, at 0.025 / N_list) is read. Stream 1 (the build's
    tests)."""
    wd = make_world("W1", TSS.rng(TSS.STREAM_TESTS, index, block), planted=planted, n_sessions=sessions)
    t = trades_of(wd, w, fee)
    b = ST.balanced(t["excess"].to_numpy(), t["side"].to_numpy(), list(t["year"]), list(t["date"]),
                    [TB.week_key(d) for d in t["date"]], Y=years_of(wd))
    return {"n": b.n, "e_bal": b.e_bal, "se": b.se, "lb": ST.lb(b) if b.defined else float("nan")}


__all__ = ["TASK", "CAL_STOP", "CalibrationRefused", "stage2_fee", "costs_of", "weekdays", "CalMarks", "World",
           "make_world", "trades_of", "years_of", "one_way_share", "pilot", "null_mean", "gross_first_later",
           "statistics", "band_hi", "band_lo", "pass_line", "Record", "verdict", "calibrate", "positive_control",
           "MUTATIONS", "MUTATION_CHECK", "DECLARED_CHECKS", "BRACKETS", "ROLES", "W4_DRIFT", "W4_LONG", "W4_SIGN"]
