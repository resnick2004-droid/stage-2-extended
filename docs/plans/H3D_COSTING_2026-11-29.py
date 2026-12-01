"""H3-D costing table (Step A of E-318 (4)): arithmetic only, no run, no read of any outcome."""
J = 1000
N_H = 657            # held-out structure's sessions: the red team's count of the calendar's rows (estimated until R-6)
N_S = 1034           # search calendar rows (results/search_calendar.csv manifest, E-266)
HG = 504


def per_seed(n_sess, horizons=(63, 126, 252), gate=True):
    """Lane-sessions one seed reads on one history: each start runs to the largest horizon it is complete at; the
    gate's starts extended to H_g. Returns (total, by-horizon increments)."""
    starts = {h: n_sess - h + 1 for h in horizons}
    inc = {}
    prev, prev_h = None, 0
    for h in horizons:
        inc[h] = starts[h] * (h - prev_h)
        prev_h = h
    if gate:
        inc[HG] = (n_sess - HG + 1) * (HG - horizons[-1])
    return sum(inc.values()), inc


SU, INC = per_seed(N_H)
SS, _ = per_seed(N_S, gate=False)
COSTS = {"toy journey, A1 run (est. from timestamps)": 0.67, "toy journey, H3-0 c_s1 (measured)": 2.63,
         "TB replay, SPEED_PROFILE (measured, synthetic, per trade)": 278.0,
         "TB race, H4-0 tb_race_ms_per_trade (measured)": 381.0,
         "firm path, H4-0 us_per_lane_trade (measured)": 1529.6}
TAU = 1.0           # trades a session (estimated)


def hours(lane_sessions, c_us):
    return lane_sessions * TAU * c_us / (2 * 3.6e9)


def rows(n, steps=7, beside_sub=None, pool_steps_dec=None, reduced=True):
    """Lane-sessions by item at D3 size n. beside_sub: histories a class for the beside arms (None: all n)."""
    hist_arm = J * SU
    out = {}
    s1_dec, s1_bes, s2_dec, s2_bes = 6, 7, 9, 7
    nb = n if beside_sub is None else beside_sub
    out["D3 S1 deciding arms (6)"] = n * s1_dec * hist_arm
    out["D3 S1 beside arms (7)"] = nb * s1_bes * hist_arm
    out["D3 S2 deciding arms (9)"] = n * s2_dec * hist_arm
    out["D3 S2 beside arms (7)"] = nb * s2_bes * hist_arm
    ps = steps if pool_steps_dec is None else pool_steps_dec
    # P3 pools: per history, 100 J seeds for the baseline once and for each step at each size
    dec_pool = (1 + ps) * 100 * hist_arm                 # P3 at delta* (deciding)
    bes_pool = 4 * steps * 100 * hist_arm                # P3 at the 4 other grid sizes (beside)
    out["P3 pools, delta* (2 classes + full-J)"] = (2 * n + 100) * dec_pool
    out["P3 pools, 4 beside sizes"] = (2 * nb + 100) * bes_pool
    out["full-J check (100 x 2 arms)"] = 100 * 2 * hist_arm
    stages = (640 * 4 * 0.25 + 160 * 16 + 4 * 64) * SS
    passline = 5 * J * SU
    out["pipeline, journey form"] = n * (stages + passline)
    out["pipeline, reduced form"] = n * (16 + 4 * 0.25) * SS
    out["D1 (20 x 8000 seed-runs)"] = 20 * 8000 * SU
    out["D2 (200 x 2 x 500 + 10 x 2 x J)"] = (200 * 2 * 500 + 10 * 2 * J) * SU
    return out


if __name__ == "__main__":
    print(f"per seed and history at the held-out structure (N = {N_H}): {SU} lane-sessions; by horizon {INC}")
    print(f"per seed on a search-shaped history (N = {N_S}): {SS}")
    for label, kw in (("declared", {}), ("least-cost admitted", {"beside_sub": 200, "pool_steps_dec": 4})):
        for n in (2336, 816):
            r = rows(n, **kw)
            print(f"\n== {label}, n = {n}")
            for k, v in r.items():
                print(f"  {k:<42} {v:.3e} | " + " | ".join(f"{hours(v, c):,.0f}" for c in COSTS.values()))
            tot = sum(v for k, v in r.items() if k != ("pipeline, journey form" if label != "declared-journey" else ""))
            print(f"  {'TOTAL (reduced pipeline)':<42} {tot:.3e} | " + " | ".join(f"{hours(tot, c):,.0f}" for c in COSTS.values()))
            for name, c in COSTS.items():
                print(f"    speed-up to fit 96 h from {name}: x{hours(tot, c) / 96:,.0f}")
