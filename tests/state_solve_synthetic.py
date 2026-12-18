"""Q-306's checks of the state solve's adapter on small synthetic tables (`extended/state_solve.py`), run by
`tests/test_state_solve.py`, one section a process (the vendored tree goes on this process's `sys.path`):

    python tests/state_solve_synthetic.py <repository root> <section>      # prints one JSON line last

No bar, no atlas, no walk, no result file, no randomness: the rungs, costs and menus below are synthetic, the rules
Stage 2's verified ledger (`rules_for_method('aeropay')`). Each section returns a list of problems (empty when it
holds) and the numbers it checked; a positive control in each section shows its check can fail.

Sections:
* `twin` -- the small-state twin of the v12-noclose identity: with every override neutralised the adapter's tables
  equal the vendored classes' (every policy, payout choice and value array, every forward figure), cell by cell and
  through `state_policy_dp.solve_rent` (the rounds and lambda*); a changed rent gives different arrays (control).
* `ev` -- under lottery rounding each trade's expected net is minus its expected costs exactly (gross zero) at every
  state and rung the action trades, both tables, unequal exit costs, room-cut sizes; at a clipped state the departure
  is exactly the mass moved up; nearest-point rounding fails the same check (control); float32 within a cent.
  Beside it: the compact day and forward steps equal a dense recomputation from the landings (`step_check`;
  control: swapped lottery weights differ), and `BracketOutcomes` equals the vendored zero-edge `Outcomes` where
  the room exceeds the stop (control: an edge differs).
* `room` -- no offered action's stop reaches the room (both tables, A14 off and `elected`); a planted one is refused.
* `allowance` -- no Combine day's win exceeds (frac - m) x target; a table at a smaller margin fails it (control).
* `payout` -- the payout set at an eligible close is exactly {none, half, max} with the base's amounts; `lock` holds
  every first request until the floor locks; the fixed modes offer one option.
* `oracle` -- the zero-edge ceilings on this model with fees and costs off; a planted edge breaks the P(pass) bound.
* `agree` -- the convergence checks' measure (`policy_view`, `map_states`, `policy_agreement`): a table against itself
  agrees on all its visited mass; the $25-grid table maps every visited $50 state exactly; a different rent disagrees
  somewhere (control); a state off the check table's grid is refused.
* `readout` -- the five choices at named states on a tiny solve, the export through the vendored `export_policy`,
  the comparison rows and purchases per 21 sessions.
* `scale` -- Q-306b (E-433): the input builder at planted regime scales through Q-304's normaliser and the builder's
  real cost function: at s = 1 the unscaled spec; at s = 2 the rungs' risk a micro doubles (Q-304's `scale_blocks`,
  `scale_facts`) while their ticks stay, the fee stays and the slippages' dollars double; the tables at s = 2 size half
  the micros at a fixed ask (control: the unscaled table's differ), keep the exactness and the room cap.
"""
from __future__ import annotations

import copy
import json
import sys
import traceback
from dataclasses import dataclass
from pathlib import Path

REPO = Path(sys.argv[1])
SECTION = sys.argv[2]
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))

from extended import state_solve as SS  # noqa: E402  (puts the vendored tree on the path)

import numpy as np  # noqa: E402

import state_policy_dp as dp  # noqa: E402
from propedge.campaign import state_policy as sp  # noqa: E402
from propedge.campaign.payout_method import rules_for_method  # noqa: E402

RULES = rules_for_method("aeropay")
TV = 0.5
LADDER = ((0.0, 20), (1500.0, 30), (2000.0, 50))


def tiny_cfg(T: int = 6, cap: float = 500.0) -> dict:
    cfg = SS.config(REPO / SS.CONFIG_REL)
    cfg["horizon_days"] = T
    cfg["funded"]["balance_cap"] = cap
    cfg["combine_menu"]["risks"] = [500, 1500, 3000]
    cfg["combine_menu"]["rrs"] = [1.0, 2.0, 3.0]
    cfg["funded_menu"]["risks"] = [250, 2000]
    cfg["funded_menu"]["rrs"] = [1.0, 3.0]
    cfg["float32"] = False
    return cfg


def tiny_spec(costs: bool = True, avail: bool = True) -> SS.RungSpec:
    """Two rungs at whole-tick stops whose micro risks lie off the $50 grid; unequal exit costs per micro (synthetic)."""
    c = SS.Cost(1.37, 1.87) if costs else SS.Cost(0.0, 0.0)
    av = (((1.0, 0.8), (1.5, 0.75), (2.0, 0.7), (2.5, 0.65), (3.0, 0.6)),
          ((1.0, 0.9), (1.5, 0.8), (2.0, 0.75), (2.5, 0.6), (3.0, 0.5))) if avail else ()
    return SS.RungSpec(stop_ticks=(61, 147), shares=(0.4, 0.6), tick_value=TV, combine_cap=50, funded_caps=LADDER,
                       rrs=(1.0, 1.5, 2.0, 2.5, 3.0), combine_costs=(c, c),
                       funded_costs=tuple((c, SS.Cost(c.target_side * 0.5, c.stop_side * 0.5)) for _ in LADDER),
                       availability=av)


def tiny_problem(dll: float | None = None, lottery: bool = True, float32: bool = False, costs: bool = True,
                 T: int = 6, cap: float = 500.0, payout_mode: str = "optimal", floor_point: str | None = None,
                 step: float | None = None) -> SS.Problem:
    cfg = tiny_cfg(T, cap)
    cfg["grid"]["lottery"] = lottery
    if step is not None:
        cfg["grid"]["step"] = step
    if floor_point is not None:
        cfg["grid"]["floor_point"] = floor_point
    return SS.problem(cfg, RULES, tiny_spec(costs), dll=dll, float32=float32, payout_mode=payout_mode)


def tables(prob: SS.Problem, lam: float = 0.0):
    T = int(prob.cfg["horizon_days"])
    f = SS.StateFundedDP(prob.rules, prob.funded_menu, T, lam, spec=prob.spec, ov=prob.ov,
                         payout_mode=prob.payout_mode, **prob.funded_kw)
    c = SS.StateCombineDP(prob.rules, prob.combine_menu, T, lam, spec=prob.spec, ov=prob.ov, **prob.combine_kw)
    return c, f


# ------------------------------------------------------------------------------------------------ twin


def twin_cfg() -> tuple[dict, sp.Menu]:
    cfg = dp.config(REPO / "vendor" / "stage2" / "config" / "state_policy_v12.yaml")
    cfg = copy.deepcopy(cfg)
    cfg["horizon_days"] = 40
    cfg["funded"] = {"balance_cap": 1000.0, "payout_grid_step": 250.0}
    cfg["funded_rules"]["abandon"] = False                     # the noclose table (D-501)
    cfg["combine_menu"] = {"risks": [250, 500, 1000, 1500], "rrs": [0.5, 1.0, 2.0], "min_rr": 0.5}
    rungs = sp.Rungs(risk_per_contract=(25.0, 50.0, 100.0), shares=(0.25, 0.5, 0.25), combine_cap=50,
                     funded_caps=LADDER, exit_grid=(0.5, 1.0, 1.5, 2.0, 3.0),
                     availability=tuple(((0.5, 1.0), (1.0, 0.9), (1.5, 0.8), (2.0, 0.7), (3.0, 0.6)) for _ in range(3)))
    menu = sp.Menu(risks=(250.0, 500.0, 1000.0), rrs=(1.0, 1.5, 2.0, 3.0), skip=True, step=250.0, rungs=rungs,
                   abandon=False, collect=(250.0, 500.0))
    return cfg, menu


def neutral_problem(cfg: dict, menu: sp.Menu, edge: float) -> SS.Problem:
    return SS.neutral_problem(cfg, RULES, menu, edge)


def same_objs(a, b) -> list[str]:
    out = []
    names = ("f", "fsol", "ff", "c", "csol", "cf")
    for n, x, y in zip(names, a, b):
        if n in ("fsol", "csol"):
            for fld in ("policy", "fresh_value", "payout"):
                u, v = getattr(x, fld), getattr(y, fld)
                if (u is None) != (v is None) or (u is not None and not np.array_equal(u, v)):
                    out.append(f"{n}.{fld} differs")
            if x.value != y.value:
                out.append(f"{n}.value {x.value!r} != {y.value!r}")
        elif n in ("ff", "cf"):
            for k in set(x) | set(y):
                u, v = x.get(k), y.get(k)
                same = (np.array_equal(u, v) if isinstance(u, np.ndarray)
                        else (u == v or (isinstance(u, float) and isinstance(v, float) and u != u and v != v)))
                if not same:
                    out.append(f"{n}[{k}] differs")
    return out


def section_twin() -> dict:
    cfg, menu = twin_cfg()
    probs, info = [], {}
    for edge in (-0.05, 0.0):
        prob = neutral_problem(cfg, menu, edge)
        for lam, tb in ((0.0, True), (20.0, False), (20.0, True)):
            mine = SS.run_cell(prob, lam, tie_break=tb)
            theirs = dp.cell(cfg, RULES, edge, lam, menu, tie_break=tb)
            d = same_objs(mine, theirs)
            probs += [f"edge {edge} rent {lam} tie {tb}: {x}" for x in d]
            info[f"cells_compared_e{edge}_l{lam}_t{tb}"] = len(d) == 0
        ctrl = SS.run_cell(prob, 21.0, tie_break=True)
        if not same_objs(ctrl, dp.cell(cfg, RULES, edge, 20.0, menu, tie_break=True)):
            probs.append("control: a different rent compared equal")
    prob = neutral_problem(cfg, menu, -0.05)
    star_m, objs_m, rounds_m = SS.solve_rent(prob, start=10.0)
    star_v, objs_v, rounds_v = dp.solve_rent(cfg, RULES, -0.05, menu, 10.0)
    if star_m != star_v:
        probs.append(f"lambda* {star_m!r} != {star_v!r}")
    if json.dumps(rounds_m, default=str) != json.dumps(rounds_v, default=str):
        probs.append("the rent rounds differ")
    probs += [f"solve_rent: {x}" for x in same_objs(objs_m, objs_v)]
    pm, _ = sp.export_policy("t", objs_m[3], objs_m[5]["visitation"], objs_m[0], objs_m[2]["visitation"], 250.0, 250.0,
                             version=12, c_pol0=objs_m[4].policy[0], f_pol0=objs_m[1].policy[0])
    pv, _ = sp.export_policy("t", objs_v[3], objs_v[5]["visitation"], objs_v[0], objs_v[2]["visitation"], 250.0, 250.0,
                             version=12, c_pol0=objs_v[4].policy[0], f_pol0=objs_v[1].policy[0])
    if json.dumps(pm.as_dict(), indent=1) != json.dumps(pv.as_dict(), indent=1):
        probs.append("the exported policies differ")
    info.update({"rent_rounds": len(rounds_m), "lambda_star_equal": star_m == star_v,
                 "combine_states": int(objs_m[3].nS), "funded_states": int(objs_m[0].nS)})
    return {"problems": probs, **info}


# ------------------------------------------------------------------------------------------------ ev


def landing_balance(dpo, idx: np.ndarray, states: np.ndarray) -> np.ndarray:
    """The balance each landing index (one per state of `states`) stands for: a live state's own; the failed state's
    the originating state's floor (the lottery's floor point under `stuck`); a pass or abandonment none."""
    B = np.concatenate([dpo.B, [np.nan, np.nan, np.nan]])[idx]
    return np.where(idx == dpo.DEAD, dpo.F[states], B)


def ev_check(dpo, tol: float) -> tuple[list[str], dict]:
    """Per action and real rung: the compact landings' expected balance (`landing`) less the balance, against
    -(p cost_target + (1 - p) cost_stop) at every state the rung trades and no pass is taken; at clipped states the
    departure must be exactly the loss side's moved mass."""
    probs, n_states, n_clipped, worst = [], 0, 0, 0.0
    alive_clip = dpo._ov.floor_point == "alive"
    for a, (r, R) in enumerate(dpo.actions):
        if r <= 0:
            continue
        for k in range(dpo._spec.K):
            br = dpo.bracket(r, R, k)
            tr = br["traded"] & (dpo.allowed[a] if dpo.allowed is not None else True)
            if "at_need" in br:                                            # the Combine: no pass taken
                tr = tr & ~br["at_need"] & (dpo.B + br["net_win"] < dpo.target_eff[dpo.K] - 1e-9)
            gross = br["p"] * br["g"] * br["n"] * TV - (1 - br["p"]) * br["l"] * br["n"] * TV
            if np.any(np.abs(gross[tr]) > 1e-9):
                probs.append(f"({r:g},{R:g}) rung {k}: gross expectation not zero")
            L = dpo.landing(a, k)
            st = L["states"]
            if np.any(tr & ~np.isin(np.arange(dpo.nS), st)):
                probs.append(f"({r:g},{R:g}) rung {k}: a traded state has no landing")
            exp = np.full(dpo.nS, np.nan)
            lb = lambda i: landing_balance(dpo, i.astype(np.int64), st)  # noqa: E731
            exp[st] = (L["p"] * (L["qw"] * lb(L["wlo"]) + (1 - L["qw"]) * lb(L["whi"]))
                       + (1 - L["p"]) * (L["ql"] * lb(L["llo"]) + (1 - L["ql"]) * lb(L["lhi"])))
            got = exp - dpo.B
            want = -(br["p"] * br["cost_target"] + (1 - br["p"]) * br["cost_stop"])
            if isinstance(dpo, SS.StateFundedDP):                          # the balance cap clips a win: skip those
                tr = tr & (dpo.B + br["net_win"] <= dpo.cap - dpo.step)
            Bl = dpo.B - br["net_loss"]
            lo = np.floor(Bl / dpo.step + 1e-9) * dpo.step
            exact = np.abs(Bl - lo) <= 1e-9
            clip = tr & ~exact & (lo <= dpo.F + 1e-9)
            shift = np.where(clip & alive_clip, (1 - br["p"]) * (lo + dpo.step - Bl), 0.0)
            dev = np.abs(got - want - shift)[tr]
            if not np.all(np.isfinite(dev)):
                probs.append(f"({r:g},{R:g}) rung {k}: a traded state's expected landing is not finite")
                dev = dev[np.isfinite(dev)]
            if dev.size:
                worst = max(worst, float(dev.max()))
                if float(dev.max()) > tol:
                    probs.append(f"({r:g},{R:g}) rung {k}: expected net off by {float(dev.max()):.3g}")
            n_states += int(tr.sum())
            n_clipped += int(clip.sum())
    return probs, {"states_checked": n_states, "clipped_states": n_clipped, "worst_dev": worst}


def step_check(dpo) -> tuple[list[str], dict]:
    """The compact day step (`_action_value`) and forward step (`_push`) against a dense recomputation from the
    landings (`landing`), on a fixed close-value vector (no randomness); -inf wherever the action is not offered; the
    forward step conserves mass. Control: the recomputation with the win's lottery weights swapped differs."""
    probs, worst, ctrl = [], 0.0, 0.0
    nS = dpo.nS
    ext = np.concatenate([100.0 * np.sin(np.arange(nS) * 0.37), [0.0, 7.0, 0.0]])
    es = None if dpo.stay is None else np.take(ext, dpo.stay)
    daily = 3.0
    pol = np.zeros(nS, np.uint8)
    for a in sorted(dpo._act):
        st = dpo.landing(a, 0)["states"]
        A = None if dpo.avail is None else dpo.avail[a]
        dense = np.full(st.shape[0], -daily)
        swap = dense.copy()
        for k in range(dpo._spec.K):
            L = dpo.landing(a, k)
            ew = lambda q: q * ext[L["wlo"]] + (1 - q) * ext[L["whi"]]               # noqa: E731
            el = L["ql"] * ext[L["llo"]] + (1 - L["ql"]) * ext[L["lhi"]]
            for arr, q in ((dense, L["qw"]), (swap, 1 - L["qw"])):
                x = L["p"] * ew(q) + (1 - L["p"]) * el
                if A is not None and A[k] < 1.0:
                    x = A[k] * x + (1 - A[k]) * es[st]
                arr += dpo.w[k] * x
        v = dpo._action_value(a, ext, es, daily)
        worst = max(worst, float(np.max(np.abs(v[st] - dense))) if st.size else 0.0)
        ctrl = max(ctrl, float(np.max(np.abs(v[st] - swap))) if st.size else 0.0)
        off = np.ones(nS, bool)
        off[st] = False
        if np.any(np.isfinite(v[off])):
            probs.append(f"action {dpo.actions[a]}: a value where it is not offered")
        free = st[pol[st] == 0]
        pol[free] = a                                                              # each state its first trade
    if worst > 1e-9:
        probs.append(f"the compact day step differs from the landings by {worst:.3g}")
    if ctrl <= 1e-6:
        probs.append("control: swapped lottery weights compared equal")
    dist = np.where(dpo.alive, 1.0, 0.0)
    dist /= dist.sum()
    vis = np.zeros((nS, len(dpo.actions)))
    new = dpo._push(dist, pol, vis)
    if abs(float(new.sum()) - 1.0) > 1e-12:
        probs.append(f"the forward step moved mass {float(new.sum())!r}, not one")
    want = np.zeros(nS + 3)
    for a in np.unique(pol[dist > 0]):
        s = np.flatnonzero((pol == a) & (dist > 0))
        A = None if dpo.avail is None else dpo.avail[a]
        if int(a) not in dpo._act:
            iw, il, p = dpo.trans[a]
            for k in range(dpo.nR):
                m = dist[s] * dpo.w[k]
                if A is not None and A[k] < 1.0:
                    np.add.at(want, dpo.stay[s], m * (1 - A[k]))
                    m = m * A[k]
                np.add.at(want, iw[k][s], m * p[k][s])
                np.add.at(want, il[k][s], m * (1 - p[k][s]))
            continue
        for k in range(dpo._spec.K):
            L = dpo.landing(int(a), k)
            i = np.searchsorted(L["states"], s)
            m = dist[s] * dpo.w[k]
            if A is not None and A[k] < 1.0:
                np.add.at(want, dpo.stay[s], m * (1 - A[k]))
                m = m * A[k]
            for to, w in ((L["wlo"][i], L["p"][i] * L["qw"][i]), (L["whi"][i], L["p"][i] * (1 - L["qw"][i])),
                          (L["llo"][i], (1 - L["p"][i]) * L["ql"][i]), (L["lhi"][i], (1 - L["p"][i]) * (1 - L["ql"][i]))):
                np.add.at(want, to.astype(np.int64), m * w)
    push_dev = float(np.max(np.abs(new - want)))
    if push_dev > 1e-12:
        probs.append(f"the forward step differs from the landings by {push_dev:.3g}")
    return probs, {"step_worst": worst, "step_control": ctrl, "push_worst": push_dev,
                   "actions": len(dpo._act), "compact_bytes": dpo.compact_bytes()}


def outcomes_check() -> tuple[list[str], dict]:
    """`BracketOutcomes` (a subclass of the vendored `Outcomes`) against the vendored class at zero edge, where the room
    exceeds the stop: the same p; a stop at the room is refused (ruling (a)); the vendored class at an edge differs
    (control)."""
    probs = []
    bo, vo, ve = SS.BracketOutcomes(RULES), sp.Outcomes(0.0, RULES), sp.Outcomes(0.1, RULES)
    room = np.array([400.0, 1000.0, 2000.0])
    worst = 0.0
    for risk in (30.5, 73.5, 300.0):
        for rr in (1.0, 1.5, 2.0, 61.0 / 30.5):
            worst = max(worst, float(np.max(np.abs(bo.p_win(room, risk, rr) - vo.p_win(room, risk, rr)))))
            worst = max(worst, abs(float(bo.p(risk, risk * rr)) - float(vo.p_win(room, risk, rr)[0])))
    if worst > 1e-12:
        probs.append(f"BracketOutcomes differs from the vendored zero-edge Outcomes by {worst:.3g}")
    try:
        bo.p_win(np.array([300.0]), 300.0, 1.0)
        probs.append("a stop at the room was not refused")
    except SS.RoomCapViolation:
        pass
    if abs(float(ve.p_win(room, 30.5, 1.0)[0]) - float(bo.p(30.5, 30.5))) < 1e-6:
        probs.append("control: an edge compared equal")
    return probs, {"outcomes_worst": worst}


def section_ev() -> dict:
    out, probs = {}, []
    pr, info = outcomes_check()
    probs += pr
    out["outcomes"] = info
    for name, kw in (("lottery", {}), ("lottery_elected", {"dll": 1000.0}), ("float32", {"float32": True})):
        c, f = tables(tiny_problem(**kw))
        for t, dpo in (("combine", c), ("funded", f)):
            pr, info = step_check(dpo)
            probs += [f"step {name} {t}: {x}" for x in pr]
            out[f"step_{name}_{t}"] = info
    for name, kw, tol in (("lottery", {}, 1e-9), ("lottery_elected", {"dll": 1000.0}, 1e-9),
                          ("float32", {"float32": True}, 1e-2), ("alive_clip", {"floor_point": "alive"}, 1e-9)):
        c, f = tables(tiny_problem(**kw))
        for t, dpo in (("combine", c), ("funded", f)):
            pr, info = ev_check(dpo, tol)
            probs += [f"{name} {t}: {x}" for x in pr]
            out[f"{name}_{t}"] = info
            if info["states_checked"] == 0:
                probs.append(f"{name} {t}: no state checked")
    c, f = tables(tiny_problem(lottery=False))
    pr, info = ev_check(c, 1e-9)
    out["control_nearest_combine"] = info
    if not pr:
        probs.append("control: nearest-point rounding passed the exactness check")
    if out["lottery_combine"]["clipped_states"] + out["lottery_funded"]["clipped_states"] == 0:
        probs.append("no clipped state exercised")
    return {"problems": probs, **out}


# ------------------------------------------------------------------------------------------------ room


def section_room() -> dict:
    probs, out = [], {}
    for name, dll in (("off", None), ("elected", 1000.0)):
        c, f = tables(tiny_problem(dll=dll))
        for t, dpo in (("combine", c), ("funded", f)):
            try:
                SS.check_room_cap(dpo)
            except SS.RoomCapViolation as exc:
                probs.append(f"{name} {t}: {exc}")
            # independently of the check: every offered trade's stop plus cost inside the room, from the sizing alone
            viol, offered, refused = 0, 0, 0
            for a, (r, R) in enumerate(dpo.actions):
                if r <= 0:
                    continue
                for k in range(dpo._spec.K):
                    rpc = dpo._spec.stop_ticks[k] * TV
                    cap = (np.full(dpo.nS, float(dpo._spec.combine_cap)) if t == "combine"
                           else dpo.rungs.funded_cap(dpo.B))
                    n = (np.minimum(cap, SS.n_room(dpo.room, rpc + 1.87)) if dpo.is_room_sized(r)
                         else np.minimum(np.floor(r / rpc + 1e-9), cap))
                    stop_cost = n * (rpc + (1.87 if (t == "combine" or k == 0) else 0.935))
                    on = dpo.allowed[a] & dpo.alive & (n > 0)
                    viol += int((on & (stop_cost >= dpo.room - 1e-9)).sum())
                    offered += int(on.sum())
                    refused += int((~dpo.allowed[a] & dpo.alive & (stop_cost >= dpo.room - 1e-9)).sum())
            out[f"{name}_{t}"] = {"offered": offered, "violations": viol, "refused": refused}
            if viol:
                probs.append(f"{name} {t}: {viol} offered (state, rung) pairs reach the room")
            if refused == 0:
                probs.append(f"{name} {t}: no action was ever refused (the cap never bound)")
        if dll is not None:
            big = c.alive & (c.cushion > 1500.0)
            a = SS._first(c, 1500.0, 1.0)
            if c.allowed[a][big].any():
                probs.append("elected: the $1,500 ask is offered above the day's limit")
    c, f = tables(tiny_problem())
    for t, dpo in (("combine", c), ("funded", f)):
        a = SS._first(dpo, 3000.0 if t == "combine" else 2000.0, 1.0)
        bad = dpo.alive & ~dpo.allowed[a]
        dpo.allowed = dpo.allowed.copy()
        dpo.allowed[a, np.flatnonzero(bad)[0]] = True                    # planted
        try:
            SS.check_room_cap(dpo)
            probs.append(f"planted {t}: refused nothing")
        except SS.RoomCapViolation:
            out[f"planted_{t}"] = "refused"
    return {"problems": probs, **out}


# ------------------------------------------------------------------------------------------------ allowance


def section_allowance() -> dict:
    probs = []
    c, _ = tables(tiny_problem())
    m = float(c._margin)
    pr = SS.check_allowance(c)
    probs += pr
    share = c.frac - 0.005
    if abs(m - 0.005) > 1e-12:
        probs.append(f"the table's margin is {m}, not the config's")
    capped = 0
    for a, (r, R) in enumerate(c.actions):
        if r > 0:
            for k in range(c._spec.K):
                capped += int((c.bracket(r, R, k)["at_cap"] & c.allowed[a]).sum())
    if capped == 0:
        probs.append("no allowance exit exercised")
    prob = tiny_problem()
    loose = SS.Overrides(**{**prob.ov.__dict__, "margin": -0.05})
    cl = SS.StateCombineDP(RULES, prob.combine_menu, 6, 0.0, spec=prob.spec, ov=loose)
    if not SS.check_allowance(cl, share=share):
        probs.append("control: a table at a negative margin passed the ruling's allowance")
    return {"problems": probs, "allowance_exits": capped, "share": share}


# ------------------------------------------------------------------------------------------------ payout


def section_payout() -> dict:
    probs, out = [], {}
    prob = tiny_problem(T=12, cap=2500.0)
    _, f = tables(prob)
    names = tuple(x[0] for x in f._pp)
    if names != ("half", "max"):
        probs.append(f"the options are {names}")
    el = np.flatnonzero(f.eligible)
    ru = RULES
    for which, mi, tlo, thi, ql, net, q in f._pp:
        want = np.minimum(ru.payout_max_frac_of_balance * f.B[mi], ru.std_cap) * (0.5 if which == "half" else 1.0)
        if not np.allclose(q, want, atol=1e-9):
            probs.append(f"{which}: amounts differ from the base's request")
        if np.any(q < ru.payout_min - 1e-9) or not set(mi) <= set(el):
            probs.append(f"{which}: offered below the minimum or at an ineligible state")
        land = ql * f.B[tlo] + (1 - ql) * f.B[thi]
        if not np.allclose(land, f.B[mi] - q, atol=1e-9):
            probs.append(f"{which}: the balance after the request is not B - q in expectation")
        out[f"{which}_states"] = int(mi.size)
    sol = f.solve()
    codes = set(np.unique(sol.payout).tolist())
    if not codes <= {0, 1, 2}:
        probs.append(f"payout codes {codes}")
    fw = f.forward(sol)
    if abs(fw["payouts_half"] + fw["payouts_max"] - fw["mean_payouts"]) > 1e-12:
        probs.append("the forward pass's payouts do not split into half and max")
    out["codes_used"] = sorted(codes)
    for mode, allowed_codes in (("elig_max", {0, 2}), ("lock_max", {0, 2}), ("elig_half", {0, 1})):
        _, g = tables(tiny_problem(T=12, cap=2500.0, payout_mode=mode))
        s = g.solve()
        got = set(np.unique(s.payout).tolist())
        if not got <= allowed_codes:
            probs.append(f"{mode}: codes {got}")
        if mode == "lock_max":
            for which, mi, *_ in g._pp:
                if np.any(~g.paid[mi] & (g.F[mi] < -1e-9)):
                    probs.append("lock: a first request offered before the floor locked")
            out["lock_offered"] = int(sum(len(x[1]) for x in g._pp))
        if mode == "elig_max":
            idx = g._pp[1][1]
            if not np.all(s.payout[0][idx] == 2):
                probs.append("elig_max: an eligible state not requesting the maximum")
    # control: an unlocked unpaid eligible state exists, so `lock` had something to hold
    held = f.eligible & ~f.paid & (f.F < -1e-9)
    if not held.any():
        probs.append("control: no eligible state with the floor unlocked (lock untested)")
    return {"problems": probs, **out}


# ------------------------------------------------------------------------------------------------ oracle


def section_oracle() -> dict:
    prob = tiny_problem(T=120, cap=1000.0)
    if prob.ov.floor_point != "stuck":
        return {"problems": [f"the config's floor_point is {prob.ov.floor_point!r}; this section checks 'stuck'"]}
    rows, ok = SS.oracles(prob)
    probs = [] if ok else [f"oracle failed: {r}" for r in rows if not r["held"]]
    out = {r["check"]: r["value"] for r in rows}
    # the brief's clip (`alive`), diagnosed (Q-306 hand-back): its favourable floor point breaks the P(pass) ceiling --
    # kept on record here; should it ever hold, the diagnosis is stale and this section says so
    rows_a, ok_a = SS.oracles(tiny_problem(T=120, cap=1000.0, floor_point="alive"))
    out["alive_clip"] = {r["check"]: r["value"] for r in rows_a}
    if ok_a:
        probs.append("the brief's clip now keeps the ceiling: the recorded diagnosis is stale")
    orig = SS.BracketOutcomes.p
    try:                                                               # planted: a 15 % edge on every bracket
        SS.BracketOutcomes.p = staticmethod(lambda l, g: np.minimum(orig(l, g) * 1.15, 1.0))
        rows2, ok2 = SS.oracles(prob)
    finally:
        SS.BracketOutcomes.p = staticmethod(orig)
    out["control"] = {r["check"]: r["value"] for r in rows2}
    if ok2:
        probs.append("control: a planted edge kept every ceiling")
    return {"problems": probs, **out}


# ------------------------------------------------------------------------------------------------ readout


def section_readout() -> dict:
    probs, out = [], {}
    prob = tiny_problem(T=8, cap=1000.0)
    prob.cfg["comparisons"]["s3"] = 1500.0
    objs = SS.run_cell(prob, 5.0, tie_break=True)
    rows = SS.readout(prob, objs)
    got = {r["choice"] for r in rows}
    want = {"1_combine_low_room", "2_funded_after_opening", "3_first_funded_trade", "4_payout", "5_paid"}
    if got != want:
        probs.append(f"choices {sorted(got)}")
    first = [r for r in rows if r["choice"] == "3_first_funded_trade"]
    if len(first) != 1 or not any(k.startswith("value:collect") for k in first[0]):
        probs.append("the first funded trade's row lacks the action values (collect among them)")
    low = [r for r in rows if r["choice"] == "1_combine_low_room"]
    if not any("value:abandon" in r and any(k.startswith("value:room") for k in r) for r in low):
        probs.append("the low-room Combine rows lack abandon and the room-sized trades")
    out["readout_rows"] = len(rows)
    pol, info, payload, sha = SS.export(prob, objs, "state_solve_tiny")
    pol.validate()
    out["export_sha256_len"] = len(sha)
    out["export_cells"] = len(info["cells"])
    src = {c[7] for c in info["cells"]}
    out["export_sources"] = sorted(src)
    cmp_rows = SS.comparisons(prob, 5.0)
    names = [r["policy"] for r in cmp_rows]
    want_names = ["archetype_flat", "archetype_table", "archetype_wide_eval", "archetype_flat_open", "close_it",
                  "control_elig", "control_lock"]
    if names != want_names:
        probs.append(f"comparison rows {names}")
    # purchases per 21 sessions: finite wherever the cycle holds a slot; an account abandoned at once (no slot-day,
    # the controls at this tiny horizon and rent) has none to divide by -- NaN, never a number
    for r in cmp_rows:
        held = r["cycle_slot_days"] > 0
        if held != bool(np.isfinite(r["purchases_per_window_all"])):
            probs.append(f"{r['policy']}: purchases per 21 sessions {r['purchases_per_window_all']} at "
                         f"{r['cycle_slot_days']} slot-days")
    if any(not np.isfinite(r["purchases_per_window_all"]) for r in cmp_rows[:5]):
        probs.append("a fixed policy's purchases per 21 sessions not finite")
    out["comparison_slot_days"] = {r["policy"]: r["cycle_slot_days"] for r in cmp_rows}
    ci = next(r for r in cmp_rows if r["policy"] == "close_it")
    td = next(r for r in cmp_rows if r["policy"] == "archetype_table")
    out["close_it_abandons"] = ci["p_abandon_combine"]
    out["table_abandons"] = td["p_abandon_combine"]
    if td["p_abandon_combine"] != 0.0:
        probs.append("the current design abandoned (it never closes)")
    return {"problems": probs, **out}


def section_agree() -> dict:
    probs, out = [], {}
    prob = tiny_problem(T=20, cap=1000.0)                              # the Combine trades here (no rent)
    objs = SS.run_cell(prob, 0.0, tie_break=True)
    view = SS.policy_view(objs)
    self_ag = SS.policy_agreement(view, objs)
    out["self"] = self_ag
    for ph, r in self_ag.items():
        if r["agree_share"] != 1.0 or r.get("payout_agree_share", 1.0) != 1.0 or r["states"] < 10:
            probs.append(f"{ph}: a table against itself {r}")
    g = SS.run_cell(tiny_problem(T=20, cap=1000.0, step=25.0), 0.0, tie_break=True)
    try:
        out["grid25"] = SS.policy_agreement(view, g)
        out["grid25_states"] = {"combine": int(g[3].nS), "funded": int(g[0].nS)}
        for ph, r in out["grid25"].items():
            if not 0.0 <= r["agree_share"] <= 1.0:
                probs.append(f"grid25 {ph}: share {r['agree_share']}")
        if out["grid25_states"]["funded"] <= int(objs[0].nS):
            probs.append("the $25 grid's funded table is not larger than the $50 one")
    except SS.StateSolveRefused as exc:
        probs.append(f"grid25 mapping refused: {exc}")
    ctrl = SS.policy_agreement(view, SS.run_cell(prob, 40.0, tie_break=True))
    out["control_rent"] = ctrl
    if all(r["agree_share"] == 1.0 for r in ctrl.values()):
        probs.append("control: a different rent agreed everywhere")
    bad = {ph: {**v, "coords": {k: (x + 10.0 if k == "B" else x) for k, x in v["coords"].items()}}
           for ph, v in view.items()}
    try:
        SS.policy_agreement(bad, g)
        probs.append("control: a state off the grid was mapped")
    except SS.StateSolveRefused:
        out["planted_off_grid"] = "refused"
    return {"problems": probs, **out}


# ------------------------------------------------------------------------------------------------ Q-306b: the scale


def scale_inputs(level: float, cfg: dict, tmp: Path) -> dict:
    """The input builder end to end at a planted regime scale: a stop reference whose 2021 level is `level` and whose
    reference quarter's is 100 (so s = 100 / level on the signal days), Q-304's scale through the config's normaliser,
    the builder's real cost function (`scripts/state_solve_inputs.py`'s `cost_fn`), loaded back as the solve loads it."""
    import importlib.util
    import json as _json

    import pandas as pd

    from extended import s1_range as S1R
    from extended import state_solve_inputs as SI

    spec_ = importlib.util.spec_from_file_location("ssi_script", REPO / "scripts" / "state_solve_inputs.py")
    mod = importlib.util.module_from_spec(spec_)
    spec_.loader.exec_module(mod)
    d21 = [str(x.date()) for x in pd.date_range("2021-01-01", "2021-03-31")]
    d23 = [str(x.date()) for x in pd.date_range("2023-10-02", "2023-12-29")]
    ref = pd.DataFrame([{"session": s, "day": d, "trail_ticks": level if d < "2022" else 100.0}
                        for s in S1R.SESSIONS for d in d21 + d23])
    scale = SI.regime_by_date(ref, cfg["inputs"]["normaliser"])
    days = [d for d in d21 if d >= "2021-03-01"]
    sig = []
    for i, d in enumerate(days):
        for j, s in enumerate(("asia", "london", "ny")):
            sig.append({"date": d, "session": s, "component": "p14", "alert_ct": f"0{j + 1}:00",
                        "entry_ct": f"0{j + 1}:05", "stop_ticks": 50 + 10 * ((i + j) % 7), "news_day": False,
                        "m3_release_after_entry": (i + j) % 5 == 0})
    sig = pd.DataFrame(sig)[list(SI.SIGNAL_ALLOWLIST)]
    res_map = pd.DataFrame([{"section": "grid", "session": s, "w": w, "k": 1.0, "share": 0.01}
                            for s in ("asia", "london", "ny") for w in (1.0, 2.0, 3.0)])
    rows = SI.build_inputs({1: sig}, days, res_map, {1: {"asia": 1.0, "london": 1.0, "ny": 1.0}}, K=2,
                           rrs=[1.0, 2.0, 3.0], line=0.05, band=(45.0, 3000.0), supply_cap=5,
                           tiers=SI.tiers_of(cfg), cost_cents=mod.cost_fn(cfg), scale=scale)
    f = tmp / f"inputs_{level:g}.csv"
    rows.to_csv(f, index=False)
    Path(str(f) + ".manifest.json").write_text(_json.dumps({"parameters": {"span_first": days[0],
                                                                           "span_last": d23[-1]}}), encoding="utf-8")
    raw = SI.load_inputs(f, 1, cfg)
    return {"rows": rows, "raw": raw, "spec": SS.spec_from_inputs(raw, cfg), "scale": scale, "days": days,
            "cost": mod.cost_fn(cfg)}


def section_scale() -> dict:
    """Q-306b (E-433): at s = 1 the solve's spec is the unscaled one; at a planted s = 2 each rung's risk a micro and
    dollars a tick double while its stop in ticks stays (as Q-304's `scale_blocks` / `scale_facts` scale them), the
    fee stays and the slippages' dollars double; the solve's tables at s = 2 size half the micros at a fixed ask,
    keep the zero-edge exactness (net = minus the costs) and the room cap; a spec carrying the unscaled tick (control)
    sizes differently."""
    import dataclasses
    import tempfile

    import yaml

    from extended import combined_conventions as CC
    from extended import state_solve_inputs as SI

    probs, out = [], {}
    cfg = SS.config(REPO / SS.CONFIG_REL)
    fills = yaml.safe_load((REPO / "vendor" / "stage2" / "config" / "fills.yaml").read_text(encoding="utf-8"))
    prof = fills["profiles"][str(cfg["costs"]["fills_profile"])]
    tv = float(cfg["rungs"]["tick_value"])
    entry, slip = float(prof["entry_slippage_ticks"]) * tv, float(prof[str(cfg["costs"]["stop_extra_key"])]) * tv
    with tempfile.TemporaryDirectory() as td:
        one, two = scale_inputs(100.0, cfg, Path(td)), scale_inputs(50.0, cfg, Path(td))
    s1 = {one["scale"][d] for d in one["days"]}
    s2 = {two["scale"][d] for d in two["days"]}
    out["scales"] = [sorted(s1), sorted(s2)]
    if s1 != {1.0} or s2 != {2.0}:
        probs.append(f"planted scales {s1} {s2}")
    a, b = one["spec"], two["spec"]
    same = ["dial_setting", "rung", "stop_ticks", "share", "R", "availability", "contracts_cap_tier"]
    if not one["rows"][same].equals(two["rows"][same]):
        probs.append("the rungs, shares or availability moved with the scale")
    if a.stop_ticks != b.stop_ticks or a.tick_scales != (1.0,) * a.K or b.tick_scales != (2.0,) * b.K:
        probs.append(f"tick counts or scales: {a.stop_ticks} {b.stop_ticks} {a.tick_scales} {b.tick_scales}")
    # s = 1: the spec the unscaled build gives (the pre-Q-306b cost: the fee plus the entry slippage at the tick)
    plain = dataclasses.replace(a, tick_scales=())
    if [a.rpc(k) for k in range(a.K)] != [plain.rpc(k) for k in range(a.K)]:
        probs.append("s = 1: the risk a micro is not the unscaled one")
    for k, stop in enumerate(a.stop_ticks):
        for t, cap in SI.tiers_of(cfg):
            if abs(one["cost"](stop, cap, 1.0) - two["cost"](stop, cap, 2.0) + 100.0 * entry) > 1e-9:
                probs.append(f"rung {k} tier {t}: the cost at s = 2 is not the fee plus twice the entry slippage")
    # s = 2 against Q-304's own scaling: the blocks' risk a micro and the facts' dollars a tick, times s
    rpc1 = np.array([a.rpc(k) for k in range(a.K)])
    blk = CC.scale_blocks([_Blk(rpc1)], [2.0])[0].risk_per_contract
    fact = CC.scale_facts({(0, 0): _Fact(tv)}, [2.0])[(0, 0)].tick_value
    rpc2 = np.array([b.rpc(k) for k in range(b.K)])
    out["rpc"] = [rpc1.tolist(), rpc2.tolist()]
    if not np.allclose(rpc2, blk, rtol=0, atol=1e-12) or not np.allclose(rpc2, 2 * rpc1, rtol=0, atol=1e-12):
        probs.append(f"s = 2: risk a micro {rpc2} against Q-304's {blk}")
    if any(abs(b.tv(k) - fact) > 1e-12 for k in range(b.K)):
        probs.append("s = 2: dollars a tick not Q-304's facts' scaled tick value")
    if list(SS.vendored_rungs(b).risk_per_contract) != [2 * x for x in SS.vendored_rungs(a).risk_per_contract]:
        probs.append("s = 2: the vendored rungs' risk a micro did not double")
    for k in range(a.K):
        ca, cb = a.combine_costs[k], b.combine_costs[k]
        if (abs((cb.target_side - ca.target_side) - entry) > 1e-9
                or abs((cb.stop_side - ca.stop_side) - entry - slip) > 1e-9):
            probs.append(f"rung {k}: the slippages' dollars did not double (fee unchanged)")
    # the tables at s = 2 (the tiny synthetic spec, its scale planted): half the micros at a fixed ask, exactness, room
    base = tiny_spec()
    scaled = dataclasses.replace(base, tick_scales=(2.0, 2.0))
    cfg_t = tiny_cfg()
    c1, _ = tables(SS.problem(cfg_t, RULES, base))
    c2, f2 = tables(SS.problem(cfg_t, RULES, scaled))
    a_fix = next(i for i, (r, _) in enumerate(c1.actions) if r > 0 and not c1.is_room_sized(r))
    r, R = c1.actions[a_fix]
    for k in range(base.K):
        b1, b2 = c1.bracket(r, R, k), c2.bracket(r, R, k)
        want = np.minimum(np.floor(r / (2 * base.stop_ticks[k] * TV) + 1e-9), base.combine_cap)
        if not np.array_equal(b2["n"], np.full(c2.nS, want)) or np.array_equal(b1["n"], b2["n"]):
            probs.append(f"rung {k}: micros at ask {r:g} under s = 2 are {np.unique(b2['n'])}, want {want}")
        if not np.array_equal(b1["l"], b2["l"]):
            probs.append(f"rung {k}: the loss in ticks moved with the scale")
    for t, dpo in (("combine", c2), ("funded", f2)):
        pr, info = ev_check(dpo, 1e-9)
        probs += [f"s = 2 {t}: {x}" for x in pr]
        out[f"ev_{t}"] = info
        try:
            SS.check_room_cap(dpo)
        except SS.RoomCapViolation as exc:
            probs.append(f"s = 2 {t}: {exc}")
    return {"problems": probs, **out}


@dataclass(frozen=True)
class _Blk:
    risk_per_contract: object


@dataclass(frozen=True)
class _Fact:
    tick_value: float


def builder_fixture(tmp: Path, file_level: float) -> tuple[Path, list[str], list[str]]:
    """A stub stop reference (every S1 session at `file_level` in 2021, 100 in the reference quarter), a tiny map and
    supply probe with their manifests' `line` and `caps`, one signal list a dial setting, and the config pointing at
    them (absolute paths). Returns (the config, the signal arguments, the days)."""
    import json as _json

    import pandas as pd
    import yaml

    from extended import s1_range as S1R
    from extended import state_solve_inputs as SI

    days = [str(x.date()) for x in pd.date_range("2021-01-01", "2021-03-31")] + \
        [str(x.date()) for x in pd.date_range("2023-10-02", "2023-12-29")]
    ref = tmp / "stop_reference.csv"
    pd.DataFrame([{"session": s, "day": d, "trail_ticks": file_level if d < "2022" else 100.0}
                  for s in S1R.SESSIONS for d in days]).to_csv(ref, index=False)
    cfg = SS.config(REPO / SS.CONFIG_REL)
    sess = ("asia", "london", "ny")
    mp = tmp / "map.csv"
    pd.DataFrame([{"section": "grid", "session": s, "w": float(w), "k": k, "share": 0.01}
                  for s in sess for w in cfg["funded_menu"]["rrs"] for k in (0.5, 1.0, 2.0)]).to_csv(mp, index=False)
    Path(str(mp) + ".manifest.json").write_text(_json.dumps({"parameters": {"line": 0.05}}), encoding="utf-8")
    sup = tmp / "supply"
    sup.mkdir()
    pr = sup / "q300_supply_probe.csv"
    pd.DataFrame([{"section": "k", "coordinate": c, "measure": f"k_{s}", "value": 1.0}
                  for c in cfg["inputs"]["coordinates"].values() for s in sess]).to_csv(pr, index=False)
    Path(str(pr) + ".manifest.json").write_text(_json.dumps({"parameters": {"caps": {"band_lo_ticks": 45,
                                                                                     "band_hi_ticks": 3000}}}),
                                                encoding="utf-8")
    march = [d for d in days if "2021-03-01" <= d <= "2021-03-31"]
    args = []
    for setting in cfg["dial_settings"]:
        rows = [{"date": d, "session": s, "component": "p14", "alert_ct": f"0{j + 1}:00", "entry_ct": f"0{j + 1}:05",
                 "stop_ticks": 50 + 10 * ((i + j + int(setting)) % 7), "news_day": False,
                 "m3_release_after_entry": (i + j) % 5 == 0} for i, d in enumerate(march) for j, s in enumerate(sess)]
        f = tmp / f"signals_{setting}.csv"
        pd.DataFrame(rows)[list(SI.SIGNAL_ALLOWLIST)].to_csv(f, index=False)
        args += ["--signals", f"{setting}={f}"]
    cfg["inputs"].update({"stop_reference": str(ref), "map": str(mp), "supply_dir": str(sup)})
    cp = tmp / "cfg.yaml"
    cp.write_text(yaml.safe_dump(cfg), encoding="utf-8")
    return cp, args, days


def section_builder() -> dict:
    """E-433's ruling on B: the builder (`scripts/state_solve_inputs.py` `main`, on a stub world and a stub stop
    reference, writing to a temporary folder) builds at the **world's** scale (`world_scale`: s = 2 in 2021) where the
    file's differs (s = 1), and its manifest's side section records the difference (the days compared, the days that
    differ, the largest relative gap); where the file agrees the section shows no difference; the supply's day list is
    the file's days the world holds (a file day the world lacks dropped and recorded, the counts beside); a world
    without the reference quarter and a synthetic world are refused before anything is written."""
    import importlib.util
    import json as _json
    import tempfile
    import types

    import pandas as pd

    from extended import s1_range as S1R
    from extended import survey_route as SR

    probs, out = [], {}
    spec_ = importlib.util.spec_from_file_location("ssi_script_b", REPO / "scripts" / "state_solve_inputs.py")
    mod = importlib.util.module_from_spec(spec_)
    spec_.loader.exec_module(mod)

    def world(days: list[str], synthetic: bool = False):
        lv = np.array([50.0 if d < "2022" else 100.0 for d in days]) * 0.25          # points: s = 2 in 2021
        SR.trailing = lambda hist, **kw: {s: lv.copy() for s in S1R.SESSIONS}        # noqa: E731 (the stub's measure)
        return types.SimpleNamespace(hist=types.SimpleNamespace(days=list(days)), day_kinds={}, cal=None,
                                     synthetic=synthetic)

    gone = ["2021-03-06", "2021-03-07"]                       # file days the world lacks (the survey trades none)
    for name, file_level, want_differ in (("differs", 100.0, True), ("agrees", 50.0, False)):
        with tempfile.TemporaryDirectory() as td:
            tmp = Path(td)
            cp, args, days = builder_fixture(tmp, file_level)
            res = tmp / "out"
            res.mkdir()
            wdays = [d for d in days if d not in gone] if want_differ else days
            mod.main(["--config", str(cp), *args, "--results-dir", str(res)], world=world(wdays))
            rows = pd.read_csv(res / "state_solve_inputs.csv")
            par = _json.loads((res / "state_solve_inputs.csv.manifest.json").read_text(encoding="utf-8"))["parameters"]
            side = par["regime_check"]
            out[name] = {"tick_scales": sorted(set(rows["tick_scale"].astype(float))), "regime_check": side,
                         "source": par.get("regime_source")}
            if set(rows["tick_scale"].astype(float)) != {2.0}:
                probs.append(f"{name}: the rows are not at the world's scale (2): {sorted(set(rows['tick_scale']))}")
            if side.get("days_compared") != len(wdays) or par.get("regime_source") != "combined_conventions.world_scale":
                probs.append(f"{name}: the side section {side}")
            sd = dict(side.get("supply_days") or {})
            lost = sd.pop("signals_dropped", None)
            if (lost is None or set(lost) != {str(x) for x in (1, 2)}
                    or (want_differ and not all(v > 0 for v in lost.values()))
                    or (not want_differ and any(v != 0 for v in lost.values()))):
                probs.append(f"{name}: the signals on dropped days {lost}")
            want_sd = {"file": len(days), "world": len(wdays), "used": len(wdays),
                       "dropped": gone if want_differ else []}
            if sd != want_sd:
                probs.append(f"{name}: the supply days {sd}, want {want_sd}")
            if want_differ and not (side.get("days_differ", 0) > 0 and abs(side.get("max_rel_gap", 0) - 1.0) < 1e-12):
                probs.append(f"{name}: the difference is not recorded: {side}")
            if not want_differ and (side.get("days_differ") != 0 or side.get("max_rel_gap") != 0.0):
                probs.append(f"{name}: an agreeing file recorded a difference: {side}")
    for name, mk in (("no_reference_quarter", lambda d: world([x for x in d if x < "2022"])),
                     ("synthetic", lambda d: world(d, synthetic=True))):
        with tempfile.TemporaryDirectory() as td:
            tmp = Path(td)
            cp, args, days = builder_fixture(tmp, 100.0)
            res = tmp / "out"
            res.mkdir()
            try:
                mod.main(["--config", str(cp), *args, "--results-dir", str(res)], world=mk(days))
                probs.append(f"{name}: not refused")
            except SystemExit as exc:
                out[name] = "refused" if "REFUSED" in str(exc) else str(exc)
            if any(res.iterdir()):
                probs.append(f"{name}: something was written")
    return {"problems": probs, **out}


class ToyDP:
    """Q-306f's toy table: four funded-like states, one a band each (balance 0, 250, 500, 750 at the full cushion), the
    chain's every visit a no trade, so the vendored projection exports all four bands as no-trade. State 0's no trade
    lands on itself (absorbing); state 1's on state 0 (a request day clearing: not absorbing); state 2 holds a payout
    option (a payout falls due: not absorbing); state 3 is absorbing with no legal trade. Day-0 values per action
    (no trade, $250 1R, $500 2R, and m-23's alias $100 1R) are planted; the tie-break the vendored D-325 one. The alias
    is offered everywhere, worth as much as no trade and the smallest risk, but trades at no rung anywhere (the
    bracket's `traded`): a no trade under another name, which the rule must never choose."""

    def __init__(self, tol: float | None = 5.0):
        self.nS = 4
        self.alive = np.ones(4, bool)
        self.B = np.array([0.0, 300.0, 600.0, 900.0])
        self.cushion = np.full(4, 2000.0)
        self.rules = RULES
        self.actions = [sp.SKIP, (250.0, 1.0), (500.0, 2.0), (100.0, 1.0)]
        self.nR = 1
        self.trans = [(np.array([[0, 0, 2, 3]], np.int32), np.array([[0, 0, 2, 3]], np.int32), np.ones((1, 4))),
                      None, None]
        self.paid = np.zeros(4, bool)
        self._pp = [("max", np.array([2], np.intp))]
        self.stay = None
        self.allowed = np.array([[1, 1, 1, 1], [1, 1, 1, 0], [1, 1, 1, 0], [1, 1, 1, 1]], bool)
        self._vals = np.array([[10.0, 10.0, 10.0, 10.0], [8.0, 9.0, 9.0, 0.0], [9.5, 7.0, 7.0, 0.0],
                               [10.0, 10.0, 10.0, 10.0]])
        self._ext0, self._daily0 = np.zeros(7), 0.0
        self.tie_break_tol = tol
        self.tie_prefer = "small_risk"
        self.abandon_action = None
        self.flip_action, self.flip_actions = None, frozenset()

    def _action_value(self, a, ext, ext_stay, daily):
        return self._vals[a].copy()

    def _tie_key(self):
        return sp._DP._tie_key(self)

    def is_room_sized(self, r):
        return False

    def bracket(self, r, R, k):
        a = self.actions.index((r, R))
        traded = self.allowed[a] & self.alive & ((r, R) != (100.0, 1.0))      # the alias trades at no rung
        return {"traded": traded}


def section_absorbing() -> dict:
    """Q-306f: the export rule (`state_solve.absorbing_project`). On `ToyDP`: the absorbing no-trade band becomes the
    best non-skip action under the tie-break (the $250 1R within $5 of the $500 2R's value; without a tolerance the
    $500 2R), its give-up the no-trade value less its; the band whose no trade leaves it (a request day) and the band a
    payout falls due at stay no-trade untouched; the absorbing band with no legal action stays no-trade, counted. On
    the tiny solve: without the key the export is the vendored `export_policy`'s to the byte (and the vendored
    `project` is restored after a rule run); with it every band replaced held only absorbing states and now trades or
    abandons, every band left no-trade is not wholly absorbing or has no legal action, and every other cell is the
    vendored export's."""
    probs, out = [], {}
    vis = np.array([[5.0, 0.0, 0.0, 0.0], [3.0, 0.0, 0.0, 0.0], [2.0, 0.0, 0.0, 0.0], [1.0, 0.0, 0.0, 0.0]])
    keys = [(0.0, 2000.0), (250.0, 2000.0), (500.0, 2000.0), (750.0, 2000.0)]
    for tol, want in ((5.0, (250.0, 1.0)), (None, (500.0, 2.0))):
        tally: dict = {}
        o0, _, idle0 = sp.project(ToyDP(tol), vis, 250.0, 250.0)
        o, _, idle = SS.absorbing_project(tally)(ToyDP(tol), vis, 250.0, 250.0)
        if set(idle0) != set(keys):
            probs.append(f"tol {tol}: the toy's bands are not all no-trade under the vendored projection: {idle0}")
        if keys[0] in idle or tuple(o[keys[0]][:2]) != want or o[keys[0]][3] != "strategy":
            probs.append(f"tol {tol}: the absorbing band became {o.get(keys[0])} (idle {keys[0] in idle}), want {want}")
        for k in keys[1:]:
            if k not in idle or o[k] != o0[k]:
                probs.append(f"tol {tol}: the band {k} changed ({o0[k]} -> {o[k]}, idle {k in idle})")
        t = tally["combine"]                                  # the toy's one projection: the first phase's slot
        got = {x: t[x] for x in ("replaced", "kept_no_legal", "not_absorbing", "mixed")}
        if got != {"replaced": 1, "kept_no_legal": 1, "not_absorbing": 2, "mixed": 0}:
            probs.append(f"tol {tol}: counts {got}")
        # m-20: against no trade (10 less the chosen's) and against the state's own best trade (9.5 less it); no gain
        want_parts = {"vs_skip_loss": 10.0 - (8.0 if tol else 9.5), "vs_skip_gain": 0.0,
                      "vs_best_loss": 9.5 - (8.0 if tol else 9.5), "vs_best_gain": 0.0}
        for x, v in want_parts.items():
            if abs(t[f"{x}_max"] - v) > 1e-12 or abs(t[f"{x}_mean_visited"] - v) > 1e-12:
                probs.append(f"tol {tol}: {x} {t[f'{x}_max']}, {t[f'{x}_mean_visited']}, want {v}")
        if t["no_rung_states"] or t["illegal_states"] or t["worse_than_abandon_states"]:
            probs.append(f"tol {tol}: the replacement's states {t}")
        # m-23's control: were the alias counted as trading, it would be chosen (the smallest risk, no trade's value)
        arg_all, _ = SS.best_non_skip(ToyDP(tol), np.array([0]), np.ones((4, 1), bool))
        arg_ex, _ = SS.best_non_skip(ToyDP(tol), np.array([0]))
        if ToyDP().actions[int(arg_all[0])] != (100.0, 1.0) or ToyDP().actions[int(arg_ex[0])] != want:
            probs.append(f"tol {tol}: the alias control {arg_all}, {arg_ex}")
        out[f"tol_{tol}"] = {"leaf": list(o[keys[0]][:2]), **got, "parts": {x: t[f"{x}_max"] for x in want_parts},
                             "alias_if_counted": list(ToyDP().actions[int(arg_all[0])])}
    # a band of two states whose no trade settles one onto the other (the close moving a floor inside the band): the
    # walk never leaves the band, so it is absorbing and replaced
    vis2 = np.array([[5.0, 0.0, 0.0, 0.0], [3.0, 0.0, 0.0, 0.0], [2.0, 0.0, 0.0, 0.0], [1.0, 0.0, 0.0, 0.0]])
    d = ToyDP()
    d.B = np.array([0.0, 100.0, 600.0, 900.0])            # states 0 and 1 share the band at 0; 1's no trade lands on 0
    tally = {}
    o, _, idle = SS.absorbing_project(tally)(d, vis2, 250.0, 250.0)
    if (0.0, 2000.0) in idle or tally["combine"]["replaced"] != 1 or tally["combine"]["mixed"] != 0:
        probs.append(f"a band settling within itself: idle {sorted(idle)}, counts {tally['combine']}")
    # a band of two states, one absorbing and one whose no trade leaves the band (onto state 2, a payout due): mixed,
    # kept no-trade, its absorbing state's visited mass counted
    d = ToyDP()
    d.B = np.array([0.0, 100.0, 600.0, 900.0])
    d.trans[0] = (np.array([[0, 2, 2, 3]], np.int32), np.array([[0, 2, 2, 3]], np.int32), np.ones((1, 4)))
    tally = {}
    o, _, idle = SS.absorbing_project(tally)(d, vis2, 250.0, 250.0)
    t = tally["combine"]
    if (0.0, 2000.0) not in idle or t["mixed"] != 1 or t["classes"].get((0.0, 2000.0)) != "mixed" \
            or abs(t["absorbing_mass_kept"] - (5.0 + 1.0)) > 1e-12:   # state 0's and state 3's (kept, no legal)
        probs.append(f"a half-absorbing band: idle {sorted(idle)}, counts {t}")
    out["mixed"] = {k: t[k] for k in ("replaced", "mixed", "kept_no_legal", "not_absorbing", "absorbing_mass_kept")}
    # m-20, the Combine's abandon: states 0 and 1 share an absorbing band (1 settles onto 0); abandon is offered, worth
    # 9.0 at state 0 (the $500 2R's 9.5 beats it) and 9.8 at state 1 (beating the $500 2R's 7.0, its own best); the
    # band's mode by visitation is the $500 2R (state 0's 5 against state 1's 3), worth less than abandon at state 1
    d = ToyDP(tol=None)
    d.B = np.array([0.0, 100.0, 600.0, 900.0])
    d.actions = d.actions + [sp.ABANDON]
    d.abandon_action = 4
    d.allowed = np.vstack([d.allowed, np.ones((1, 4), bool)])
    d._vals = np.vstack([d._vals, [[9.0, 9.8, 0.0, 0.0]]])
    vis3 = np.hstack([vis2, np.zeros((4, 1))])
    tally = {}
    o, _, idle = SS.absorbing_project(tally)(d, vis3, 250.0, 250.0)
    t = tally["combine"]
    if tuple(o[(0.0, 2000.0)][:2]) != (500.0, 2.0) or t["worse_than_abandon_states"] != 1 \
            or abs(t["worse_than_abandon_mass"] - 3.0) > 1e-12 or abs(t["vs_best_loss_max"] - 2.8) > 1e-12:
        probs.append(f"the abandon case: leaf {o.get((0.0, 2000.0))}, counts {t}")
    out["abandon_case"] = {k: t[k] for k in ("worse_than_abandon_states", "worse_than_abandon_mass",
                                             "vs_best_loss_max", "vs_skip_loss_max", "vs_skip_gain_max")}
    # the tiny solve: the key absent is the vendored export to the byte; present, the rule's invariants
    prob = tiny_problem(T=8, cap=1000.0)
    objs = SS.run_cell(prob, 5.0, tie_break=True)
    f, fsol, ff, c, csol, cf = objs
    ex = prob.cfg["export"]
    if "absorbing_no_trade" in ex:
        probs.append("the v1 config carries the rule's key")
    vpol, vinfo = sp.export_policy("state_solve_tiny", c, cf["visitation"], f, ff["visitation"],
                                   float(ex["balance_band"]), float(ex["cushion_band"]), version=int(ex["version"]),
                                   c_pol0=csol.policy[0], f_pol0=fsol.policy[0])
    vpay = json.dumps({"state_solve_tiny": vpol.as_dict()}, indent=1).replace("\r\n", "\n")
    _, info0, pay0, _ = SS.export(prob, objs, "state_solve_tiny")
    if pay0 != vpay or "absorbing" in info0:
        probs.append("without the key the export differs from the vendored one")
    orig = sp.project
    prob_b = copy.deepcopy(prob)
    prob_b.cfg["export"]["absorbing_no_trade"] = "best_action"
    pol_b, info_b, pay_b, _ = SS.export(prob_b, objs, "state_solve_tiny")
    if sp.project is not orig:
        probs.append("the vendored project was not restored")
    _, info1, pay1, _ = SS.export(prob, objs, "state_solve_tiny")
    if pay1 != vpay:
        probs.append("an export after a rule run differs from the vendored one")
    tally = info_b["absorbing"]
    cells0 = {(c_[0], *c_[1:3], *c_[6].values()): c_[3:6] for c_ in vinfo["cells"]}
    cells1 = {(c_[0], *c_[1:3], *c_[6].values()): c_[3:6] for c_ in info_b["cells"]}
    if set(cells0) != set(cells1):
        probs.append("the rule changed the bands' set")
    idle0, idle1 = set(vinfo["idle_bands"]), set(info_b["idle_bands"])
    changed = {k for k in cells0 if cells0[k] != cells1[k]}
    replaced = idle0 - idle1
    if idle1 - idle0:
        probs.append(f"the rule made {len(idle1 - idle0)} bands no-trade")
    n_rep = sum(t["replaced"] for t in tally.values())
    if n_rep != len(replaced):
        probs.append(f"{n_rep} replacements counted, {len(replaced)} bands left the no-trade set")
    for ph, dpo, vis_, mask in (("combine", c, cf["visitation"], None), ("funded", f, ff["visitation"], ~f.paid),
                                ("paid", f, ff["visitation"], f.paid)):
        ab = SS.absorbing_states(dpo)
        for key in tally[ph]["replaced_keys"]:
            label = key[-1]
            if label == "skip":
                probs.append(f"{ph} {key}: replaced by no trade")
        out[f"{ph}_counts"] = {k: tally[ph][k] for k in ("no_trade_bands", "replaced", "kept_no_legal", "mixed",
                                                          "not_absorbing")}
        out[f"{ph}_absorbing_states"] = int(ab.sum())
    if not changed <= replaced:                          # a replaced band may keep its placeholder's numbers
        probs.append(f"{len(changed - replaced)} cells changed outside the replaced bands")

    def no_trade_leaves(pol) -> int:
        return sum(1 for ph in ("combine", "funded", "paid") if getattr(pol.root, ph, None) is not None
                   for lf, _ in pol.root.__dict__[ph].leaves(frozenset({ph})) if lf.max_trades == 0 and not lf.abandon)

    if (no_trade_leaves(vpol), no_trade_leaves(pol_b)) != (len(idle0), len(idle1)):
        probs.append(f"no-trade leaves {no_trade_leaves(vpol)}, {no_trade_leaves(pol_b)} against the bands "
                     f"{len(idle0)}, {len(idle1)}")
    fresh = {"phase": "funded", "balance": 0.0, "cushion": float(f.rules.mll), "cushion_frac": 1.0, "days_in_state": 0,
             "win_days": 0, "line_gap": 0.0, "request_day": 0}
    from propedge.campaign.risk_policy import NO_LINE
    fresh["line_gap"] = NO_LINE
    dv, db = vpol.decide(fresh), pol_b.decide(fresh)
    fkey = (0.0, float(f.rules.mll), 0.0, 0.0)                # the funded start's band (request day 0, no winning day)
    out["fresh_funded"] = {"vendored": [dv.regime.split(" / ")[-1], dv.max_trades],
                           "rule": [db.regime.split(" / ")[-1], db.max_trades],
                           "class": tally["funded"]["classes"].get(fkey, "trades")}
    if out["fresh_funded"]["class"] == "replaced" and db.max_trades == 0:
        probs.append("the fresh funded band, replaced, is still a no-trade leaf under the rule")
    if dv.max_trades != 0 and out["fresh_funded"]["class"] != "trades":
        probs.append(f"the fresh funded band trades in the vendored export yet is classed {out['fresh_funded']}")
    for ph in tally:                                           # every no-trade band classed once, by its counts
        cl = list(tally[ph]["classes"].values())
        if len(cl) != tally[ph]["no_trade_bands"] or any(cl.count(k) != tally[ph][k] for k in (
                "replaced", "kept_no_legal", "mixed", "not_absorbing")):
            probs.append(f"{ph}: the classes do not add up to the counts")
    out["replaced"] = n_rep
    out["columns"] = SS.absorbing_columns(info_b)
    if not np.isfinite(out["columns"]["absorbing_vs_skip_loss_max"]) and n_rep:
        probs.append("a replacement without a give-up")
    for ph in tally:                                           # m-23: every replaced band's action trades somewhere
        for key in tally[ph]["replaced_keys"]:
            if key[-1] == "skip":
                probs.append(f"{ph} {key}: replaced by no trade")
    return {"problems": probs, **out}


def section_close() -> dict:
    """E-448 (v1c, `export.kept_no_legal: close`). On `ToyDP` projected as the funded phase: the absorbing band with no
    legal action (state 3) becomes the abandon cell (negative risk), leaves the no-trade set and is counted `closed`
    (its mass no longer kept); the other bands as without the close. Controls: the close off keeps it no-trade; the
    Combine's projection never closes. On the tiny solve: the rule without the close key exports byte-identically to
    the rule with `kept_no_legal: None`; with the close, the funded and paid no-trade bands are v1b's less the closed
    ones, the abandon leaves grow by the closed count, every other cell is v1b's, the Combine untouched; the close
    without the rule, or an unknown value, refuses."""
    probs, out = [], {}
    vis = np.array([[5.0, 0.0, 0.0, 0.0], [3.0, 0.0, 0.0, 0.0], [2.0, 0.0, 0.0, 0.0], [1.0, 0.0, 0.0, 0.0]])
    keys = [(0.0, 2000.0), (250.0, 2000.0), (500.0, 2000.0), (750.0, 2000.0)]
    runs = {}
    for close, seed_phase in ((True, "funded"), (False, "funded"), (True, "combine")):
        tally = {} if seed_phase == "combine" else {"combine": {}}
        o, _, idle = SS.absorbing_project(tally, close_no_legal=close)(ToyDP(5.0), vis, 250.0, 250.0)
        runs[(close, seed_phase)] = (o, idle, tally[seed_phase])
    o, idle, t = runs[(True, "funded")]
    if keys[3] in idle or not o[keys[3]][0] < 0 or (t["closed"], t["kept_no_legal"]) != (1, 1) \
            or t["absorbing_mass_kept"] != 0.0 or t["classes"][keys[3]] != "kept_no_legal":
        probs.append(f"the funded close: leaf {o.get(keys[3])}, idle {keys[3] in idle}, counts {t}")
    for ctl in ((False, "funded"), (True, "combine")):
        o2, idle2, t2 = runs[ctl]
        if keys[3] not in idle2 or t2["closed"] != 0 or abs(t2["absorbing_mass_kept"] - 1.0) > 1e-12:
            probs.append(f"the control {ctl}: idle {keys[3] in idle2}, counts {t2}")
        if {k: v for k, v in o2.items() if k != keys[3]} != {k: v for k, v in o.items() if k != keys[3]}:
            probs.append(f"the control {ctl}: another band differs from the close's")
    out["toy"] = {"leaf": list(o[keys[3]][:2]), "closed": t["closed"], "kept_no_legal": t["kept_no_legal"]}
    prob = tiny_problem(T=8, cap=1000.0)
    objs = SS.run_cell(prob, 5.0, tie_break=True)
    pays, infos, pols = {}, {}, {}
    for name, ex in (("v1b", {"absorbing_no_trade": "best_action"}),
                     ("none", {"absorbing_no_trade": "best_action", "kept_no_legal": None}),
                     ("v1c", {"absorbing_no_trade": "best_action", "kept_no_legal": "close"})):
        pb = copy.deepcopy(prob)
        pb.cfg["export"].update(ex)
        pols[name], infos[name], pays[name], _ = SS.export(pb, objs, "state_solve_tiny")
    if pays["v1b"] != pays["none"]:
        probs.append("the rule with kept_no_legal None is not v1b's export to the byte")
    tb, tc = infos["v1b"]["absorbing"], infos["v1c"]["absorbing"]
    n_closed = sum(tc[ph]["closed"] for ph in tc)
    if tc["combine"]["closed"] or sum(tb[ph]["closed"] for ph in tb):
        probs.append(f"closed outside the funded phases or without the close: {tc['combine']}, {tb}")
    for ph in ("funded", "paid"):
        if tc[ph]["closed"] != tb[ph]["kept_no_legal"] or tc[ph]["kept_no_legal"] != tb[ph]["kept_no_legal"]:
            probs.append(f"{ph}: closed {tc[ph]['closed']} against v1b's kept_no_legal {tb[ph]['kept_no_legal']}")
    idle_b, idle_c = set(infos["v1b"]["idle_bands"]), set(infos["v1c"]["idle_bands"])
    closed_keys = {(ph, k) for ph in ("funded", "paid") for k, c in tc[ph]["classes"].items() if c == "kept_no_legal"}
    if idle_c - idle_b or len(idle_b - idle_c) != n_closed:
        probs.append(f"idle bands: v1b {len(idle_b)}, v1c {len(idle_c)}, closed {n_closed}")
    cb = {(c_[0], *c_[1:3], *c_[6].values()): c_[3:6] for c_ in infos["v1b"]["cells"]}
    cc = {(c_[0], *c_[1:3], *c_[6].values()): c_[3:6] for c_ in infos["v1c"]["cells"]}
    changed = {k for k in cb if cb.get(k) != cc.get(k)}
    if set(cb) != set(cc) or len(changed) > n_closed or any(not cc[k][0] < 0 for k in changed):
        probs.append(f"cells: {len(changed)} changed (closed {n_closed}), each to abandon: "
                     f"{[cc.get(k) for k in sorted(changed, key=str)[:3]]}")

    def abandon_leaves(pol, ph) -> int:
        node = getattr(pol.root, ph, None)
        return 0 if node is None else sum(1 for lf, _ in node.leaves(frozenset({ph})) if lf.abandon)

    grow = sum(abandon_leaves(pols["v1c"], ph) - abandon_leaves(pols["v1b"], ph) for ph in ("funded", "paid"))
    if grow != n_closed or abandon_leaves(pols["v1c"], "combine") != abandon_leaves(pols["v1b"], "combine"):
        probs.append(f"abandon leaves grew by {grow}, closed {n_closed}")
    col = SS.absorbing_columns(infos["v1c"])
    if col.get("absorbing_closed") != n_closed or '"closed"' not in col.get("absorbing_by_phase", ""):
        probs.append(f"the dp columns: {col.get('absorbing_closed')}, closed {n_closed}")
    refused = {}
    for name, ex in (("close_without_rule", {"kept_no_legal": "close"}),
                     ("bad_value", {"absorbing_no_trade": "best_action", "kept_no_legal": "abandon"})):
        pb = copy.deepcopy(prob)
        pb.cfg["export"].update(ex)
        try:
            SS.export(pb, objs, "state_solve_tiny")
            refused[name] = False
        except SS.StateSolveRefused:
            refused[name] = True
    if not all(refused.values()):
        probs.append(f"refusals {refused}")
    out.update({"closed": {ph: tc[ph]["closed"] for ph in tc}, "abandon_growth": grow, "changed_cells": len(changed),
                "closed_keys": len(closed_keys), "refused": refused})
    return {"problems": probs, **out}


SECTIONS = {"twin": section_twin, "ev": section_ev, "room": section_room, "allowance": section_allowance,
            "payout": section_payout, "oracle": section_oracle, "readout": section_readout, "agree": section_agree,
            "scale": section_scale, "builder": section_builder, "absorbing": section_absorbing,
            "close": section_close}

if __name__ == "__main__":
    try:
        res = SECTIONS[SECTION]()
    except Exception:                                   # noqa: BLE001 -- reported as a problem, never swallowed
        res = {"problems": ["exception: " + traceback.format_exc()]}
    from extended import state_solve as _S  # noqa: F401

    print(json.dumps(res, default=lambda x: x.item() if isinstance(x, np.generic) else str(x)))
