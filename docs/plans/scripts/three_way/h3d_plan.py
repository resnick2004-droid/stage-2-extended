"""H3-D's run-plan arithmetic (Q-235, text 3; the red team's B-2, B-3, N-2 and N-3; E-316 (3)(a), (b)): what each
deciding clause can show at the sizes `extended/h3d_seeds.py` declares, the gate's joint pass probability at
declared truths, and the seed uses, before the pin. Prints from declared constants only (`extended/h3d_rules.py`'s
exact binomial arithmetic) -- no bar, no outcome, no draw. `tests/test_h3d_draft.py` holds the draft's Appendix A
equal to this script's output line for line.

    python docs/plans/scripts/three_way/h3d_plan.py
"""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from extended import h3d_rules as R  # noqa: E402
from extended import h3d_seeds as D  # noqa: E402
from extended import three_way_h3a as H  # noqa: E402

POWER_LINES = (1 + 1 + len(H.P4_A)) * 2 + 1           # (P1, P3, P4 at each a) x classes, and the pipeline
E015_CLAUSES = 2                                      # a class each
TRUE_POWERS = (R.PI, 0.85, 0.9, 0.95)
TRUE_E015 = (R.PI, 0.85, 0.9)


def report() -> str:
    out = [f"H3-D's plan arithmetic (declared constants only; k = {R.K}, alpha = 0.05 / ({R.K} x {R.K + 1}))"]
    a_n = D.D1_R_CLASS * (D.D1_M // D.J_PRIME)
    d_n = D.D1_R_CLASS * ((D.D1_M // 2) // D.J_PRIME)
    out.append(f"D1: J' = {D.J_PRIME}, M = {D.D1_M} a history, {D.D1_R_CLASS} histories a class; pooled n: antithetic "
               f"{a_n}, disjoint {d_n}; floor {D.D1_N_MIN}; the stop at one-sided confidence 1 - 0.05/12")
    for cls, n in (("antithetic", a_n), ("disjoint", d_n)):
        for lv in H.LEVELS:
            c = R.smallest_flagged(n, lv, R.D1_CONF)
            half = R.rate_at(n, c, 0.5)
            lax = R.pass_prob(n, c, min(D.LAX_FACTOR * lv, 1.0))
            out.append(f"  {cls:<10} n={n:<4} level={lv:<6} smallest flagged count={c:<3} rate flagged half the time="
                       f"{half / lv:.2f} x level; the lax control (rate {D.LAX_FACTOR:g} x level) flagged with "
                       f"probability {lax:.4f}")
    n3 = D.D3_R_CLASS
    c3 = R.smallest_passing(n3)
    p50, p80 = R.rate_at(n3, c3, 0.5), R.rate_at(n3, c3, 0.8)
    out.append(f"D3: {POWER_LINES} power lines, each over n={n3} histories (one seed set of J each; floor "
               f"{D.D3_N_MIN}), passing when the one-sided lower bound at {R.POWER_CONF} is at least pi*={R.PI}: "
               f"smallest passing count={c3}")
    out.append(f"  the effective power demanded beside pi*={R.PI}: a line passes with probability 0.5 at true power "
               f"{p50:.4f} and 0.8 at {p80:.4f}")
    cp = R.smallest_passing(D.PIPE_R)
    out.append(f"  the pipeline: n={D.PIPE_R} worlds (floor {D.PIPE_N_MIN}), smallest passing count={cp}")
    ce = R.e015_pass_prob
    out.append(f"  E-015's clause at its point estimate (n={n3} histories): passes with probability "
               + ", ".join(f"{ce(n3, q):.4f} at true rate {q}" for q in TRUE_E015))
    c0 = R.smallest_flagged(n3, R.ALPHA, R.SIZE_CONF)
    out.append(f"  the size control (plant 0): n={n3} a class, a laxity when the lower bound at {R.SIZE_CONF} exceeds "
               f"alpha: smallest flagged count={c0}; false-flag probability at most {1 - R.SIZE_CONF:.4f} each")
    nf = D.FULLJ_R
    x = int(0.8 * nf)
    lo, hi = R.cp_lower(x, nf, 1 - (1 - R.FULLJ_CONF) / 2), R.cp_upper(x, nf, 1 - (1 - R.FULLJ_CONF) / 2)
    out.append(f"  the full-J check: n={nf} histories (floor {D.FULLJ_N_MIN}); the formula's power must lie inside the "
               f"two-sided {R.FULLJ_CONF:g} interval: at {x} of {nf} that is [{lo:.4f}, {hi:.4f}]; false fail at most "
               f"{1 - R.FULLJ_CONF:.4f}")
    assert R.GATE_POWER_LINES == POWER_LINES
    arms = {"S1": 13, "S2": 16}
    out.append(f"D3's size (E-316 (3)(f), as amended): the least n >= {R.SIZE_FLOOR} histories a class (the pipeline's "
               f"worlds the same) at which all {POWER_LINES} power lines pass together with probability at least "
               f"{R.SIZE_PROB} when every line's true power is pi* + margin, held for every size to {R.SIZE_HOLD} n; "
               f"lines taken as independent, the conservative case for lines that rise together (Harris/FKG)")
    for label, margin, n in (("the size", R.SIZE_MARGIN, D.D3_R_CLASS),
                             ("the fallback, by price alone", R.SIZE_MARGIN_FALLBACK, D.D3_R_CLASS_FALLBACK)):
        tgt = R.PI + margin
        out.append(f"  {label}: margin {margin}: n = {n}; a line passes with probability {R.line_pass_prob(n, tgt):.4f} at "
                   f"{tgt:.2f}; all {POWER_LINES} together {R.joint_pass_prob(n, tgt):.4f} at {tgt:.2f} and "
                   f"{R.joint_pass_prob(n, R.PI):.2e} at pi*; cost: hours = {n} histories x ({arms['S1']} arms on S1 + "
                   f"{arms['S2']} on S2) x J ({D.J}) x |E_h| starts (R-6) x h sessions x "
                   f"tau trades a session x c microseconds a lane-trade / (2 workers x 3.6e9), plus the pipeline's {n} "
                   f"worlds at the D-probe's price a world; tau, c and the world's price the D-probe's")
    out.append(f"  the declared budget: {D.D3_BUDGET_HOURS} hours at two workers (the lead's); the margin-"
               f"{R.SIZE_MARGIN} size priced above it falls to the margin-{R.SIZE_MARGIN_FALLBACK} size; that one priced "
               f"above it is reported and the lead rules under a new row before D3 runs; the rule is never loosened")
    out.append(f"The gate's joint pass probability ({POWER_LINES} power lines, {E015_CLAUSES} E-015 clauses, 2 size "
               f"controls, the full-J check; independent lines -- positive dependence raises it):")
    for p in TRUE_POWERS + (round(p80, 4),):
        lines = R.pass_prob(n3, c3, p) ** (POWER_LINES - 1) * R.pass_prob(D.PIPE_R, cp, p)
        for q in TRUE_E015:
            e = ce(n3, q) ** E015_CLAUSES
            joint = lines * e * R.SIZE_CONF ** 2 * R.FULLJ_CONF
            budget = (1 - lines) + E015_CLAUSES * (1 - ce(n3, q)) + 2 * (1 - R.SIZE_CONF) + (1 - R.FULLJ_CONF)
            out.append(f"  every line at true power {p:.4f}, E-015's rate {q}: joint pass {joint:.4f}; total false-fail "
                       f"budget (union) {min(budget, 1.0):.4f}")
    law = R.CONTROL_LAW
    old = R.clustered_pass_prob(10, 20, law, R.smallest_passing(10 * 20))
    new = R.pass_prob(n3, c3, R.law_mean(law))
    out.append(f"The planted control (N-2): power varying by history, {law} (average {R.law_mean(law):.2f} < pi*): "
               f"passes the history-replicate rule with probability {new:.6f} (declared at most "
               f"{1 - R.POWER_CONF:.2f}); read instead as 200 draws, 20 seed sets on each of 10 pooled histories, it would pass "
               f"with probability "
               f"{old:.6f}")
    out.append(f"S2: mean block {D.D_MEAN_BLOCK} sessions; J = {D.J} (wave42.TEST_SEEDS); D2: {D.D2_R_CLASS} histories "
               f"a class, M = {D.D2_M}, the shortcut on the first {D.D2_SHORTCUT}; P3's pool {D.P3_POOL_SETS} x J; "
               f"the grid {D.SIZE_MULTIPLES} x delta*")
    out.append(f"The pipeline's layout (N-1): world w's search-shaped history at history word {D.PIPE_SEARCH_HIST[0]} + w, "
               f"its held-out-shaped history at {D.PIPE_HELD_HIST[0]} + w; search-stage coins at seed index c x "
               f"{D.PIPE_STRIDE} + i in {list(D.PIPE_SEARCH_INDICES)}; the pass line's at {list(D.PIPE_PASS_INDICES)}; the "
               f"reduced form above {D.PIPE_JOURNEY_MAX_HOURS} projected hours, its normals plant {D.PIPE_NORMAL_PLANT}")
    out.append("H3-D's streams (extended/h3d_seeds.USES): name | role | kind | part | field ranges [lo, hi)")
    for u in D.USES:
        rng = ", ".join(f"{f} [{lo}, {hi})" for f, (lo, hi) in u.ranges.items())
        out.append(f"  {u.name} | {u.role} | {u.kind} | {u.part} | {rng}")
    return "\n".join(out)


if __name__ == "__main__":
    print(report())
