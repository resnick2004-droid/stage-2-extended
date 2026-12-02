# H3-D redesigned for the 48-hour cap: what it can keep, what it must give up (Q-241, a plan for H3-D's text 4)

**Status:** a plan, planning arithmetic only (2026-12-01; wt/wt-h3a). No bar read, no run of H3-D, no outcome read, no
heavy job, no pinned declaration changed. It answers the operator's question of 2026-12-01 ("what causes these
simulations to take so long, is there a workaround ... do we actually have to run thousands of tests or only a few to
gauge the metrics and build on that?") under E-326 (1)-(2), E-329 (1), E-330 (3)-(4) and E-333's compute-first gate. **Every price below is a
formula; its value is printed by** `docs/plans/H3D_REDESIGN_COSTING_2026-12-01.py` (tests:
`tests/test_h3d_redesign_costing.py`), read by key from Q-237's identity log:

    python docs/plans/H3D_REDESIGN_COSTING_2026-12-01.py --rate-log "%LOCALAPPDATA%\stage2-extended-runs\q237-fast-identity-2.log" --free-gb F [--bench-log B ...] [--mac-workers W --mac-speed S]

No figure from that output is typed here (CLAUDE.md, "Results").

## 0. In plain words (for the operator)

**Why it takes so long.** H3-D checks the final held-out test by re-running it, in full, on hundreds of made-up
histories built from 2020-2023. One copy of the final test is: 1,000 coin seeds (`wave42.TEST_SEEDS`, pinned) x every
start day of the held-out calendar x each start's months of sessions x five or six designs. On the fast path's measured
speed one copy costs hours of the whole machine, and the trimmed design asks for hundreds of copies plus a calibration
nearly as large. The cost is not one slow step: it is the product of those five numbers, and the speed of each
lane-session (one start, one seed, one session) is set mostly by Python's fixed cost per call, not by the arithmetic.

**Do we need thousands of tests, or only a few?** It depends on which of two questions is asked.

- **"Could the final test pass a design with no edge?" (its size, D1).** Only a few. That safeguard is a mathematical
  inequality (McDiarmid's), not an estimate: it holds on every history whenever three conditions hold, and the code
  checks those conditions on every key and every value it uses. Small runs then look for coding mistakes. The size was
  never measured by brute force at the final test's level, and could not be on any machine.
- **"Would the final test catch a design that really is better by the amount that matters?" (its power, D3).** Here
  a few runs are enough only in a favourable case: when made-up histories differ from each other much more than coin
  luck moves one test. Then a short pilot of each history already tells how its full test would end, and only the
  close cases need the full run. Nobody has measured which case we are in. In the other case, power comes either from
  many full copies (exact, and far beyond 48 hours here) or from a formula (fast, but a model).

**What we recommend.** (1) Take every saving that changes no answer (section 2), and rebuild D1 on the inequality
(section 3.2). (2) Measure the two things the price hinges on: the fast path's speed at many more lanes a call, and the
memory a worker needs there. (3) Choose the D3 design by a rule written now, by price alone, before any outcome: the
exact design if it fits; otherwise the pilot-and-extend design (section 3.1) if it fits; otherwise the one real
trade-off left (E-333 (1)): the **fast option**, power by formula with a check on made-up histories (section 4, R2: it
fits on this machine at the measured speed), or the **strict option**, waiting for a faster engine that reaches the
break-even speed the script prints (a computational redesign, not a purchase).

**What the fast option gives up.** The final test's protection against passing a design with no edge stays exactly as
strong. What weakens is the power gate: it becomes a model's reading, checked rather than counted. If the model is too
hopeful, the cost is that the held-out years could be spent on a test that was less likely to find a real edge than we
thought (a real edge failed, the k spent), never that a design with no edge passes.

## 1. Where the time goes (the facts, read by key)

- **The price formula** (the trimmed costing, `H3D_COSTING_TRIMMED_2026-12-01.py`): wall hours = lane-sessions x c /
  (W x 3.6e9), c the microseconds a lane-session (`fast_us_lane_session`, the largest over the four baselines' `stage:
  "rate"` lines of Q-237's identity log), W by E-320 (4) (the least of the physical cores less two and the free memory
  less 2 GB over the measured peak, `peak_mb` / `worker_peaks_mb`).
- **The lane-sessions a seed** on one held-out-shaped history of N sessions (N the weekday bound of the held-out years,
  `HELD_OUT`): every complete start runs to the largest horizon it is complete at (`wave42.HORIZONS`), and the starts
  complete at the long-run gate's H_g (`three_way_stats.H_GATE`) run on to it. **The gate's tail is a large share of the
  whole** (`shapes()` prints `su_g` and `su_ng`, with and without it), and it is needed only on the arm the gate judges
  (`three_way_stats.long_run_gate` reads the design's log growth only).
- **The rate is set by per-call overhead**: the identity log's rate was measured at its own `lanes` a call; Q-238's
  diagnostic (`extended/topstep_fast.py`) found the per-lane-session cost falling several-fold from 32 to 512 lanes. No
  file holds that diagnostic's values, so the script prices c(L) over a **hypothetical** grid of the per-call share
  (`OVERHEAD_SHARE_GRID`) until a bench log is passed (section 3.4).

## 2. R0: the exact economies (adopt in any case; no deciding statistic changes)

| change | what it does statistically | remaining risk |
|---|---|---|
| **E-015's clause read on the best baseline's own seeds** [0, J) (no separate arm on [J, 2J), `D3_E015_SEEDS` unused) | none on the clause's own rate: the equal design is the best baseline, so its J-seed limit readings on [0, J) have exactly the law they have on [J, 2J). The clause and the P3 line become dependent (they share the best arm); the size rule's union bound (E-318 (3) v-1) holds under any dependence | none for the rate; the joint pass is printed by the union bound, as now |
| **The gate's tail only on the gated arms** (`ARMS_GATED`: P3 at delta\* and the best arm, the latter priced with it in case E-015's "every limit" is read to include the floors); the other baselines run to the composite's largest horizon | none: no baseline's gate is read by the rule for one pair (H3 section 9: the gate is the finalist's floor) | if text 4 reads E-015's clause without the gate, the best arm drops it too (a further saving) |
| **D1, the calibration and the pipeline's readings on the composite's horizons only** | none: none of them reads the gate | none |
| **P3's calibration at `J_CALIB` seeds, CRN-paired** (the base and the plant on the same coin indices) | the calibration estimates a mean shift over histories; its standard error is sqrt((v_H^2 + u_c^2) / K_c) (the feasibility note's 2.1), u_c the within-history noise at J_CALIB. A larger SE lowers epsilon-bar's one-sided 0.99 limit, so the plant sits further below delta\*: **a false fail, never a false pass** | when histories differ little (small v_H), J_CALIB must approach J for the conservatism to stay inside the margin; the calibration then reports its own SE and v_H (section 3.1) |
| **Deterministic curtailment across lines and parts**: D1 first; a line whose failures already exceed n - c (c the least passing count) stops, and a failed gate stops every part | none: a stopped line could not have passed | none; it saves only in clear outcomes, so the plan prices n_max (E-319 (3)(e)) |

## 3. The six candidates, each ruled

### 3.1 Pilot-and-scale -- REJECTED as a reading, MODIFIED into pilot-and-extend (R1)

**As proposed** (estimate each history's gap and coin variance from 32-64 seeds, then compute the full-J decision's
distribution by the variance scaling): this is the plug-in E-319 (3)(b) rejected, and the arithmetic is the feasibility
note's section 3: the pilot's error enters the full test's z with standard deviation sqrt(J / J1), so the expected
plug-in is Phi(z / sqrt(1 + J / J1)), pulled toward one half; and averaged over histories with a block of certain
failures it can also read **high** (a bimodal z law: the plug-in gives the failing block partial credit), so it is not
even one-sided safe. No unbiased per-history estimator of Phi((mu - w) / u) exists from a noisier normal reading of mu
(it would need the heat flow run backwards). **Where the variance scaling does hold:** the deciding bound is 2.2 (a)'s
(D1's counts name "1 bound (2.2 (a))"), whose width w is fixed arithmetic of the a priori ranges, J and the start set:
**no tail approximation enters the test itself**; the scaling only predicts the coin noise of the J-seed mean, a sum of
J x |E| independent bounded units given the history (every coin key carries its start and seed), which the CLT
describes well at the centre and less well at a small error level for a sparse, skewed paired difference.

**The modification, R1 (stochastic curtailment, Lan-Simon-Halperin's form per history).** Every D3 S2 history runs J1
seeds of every arm first (seed indices [0, J1) of `D3_ARM_SEEDS`, so the pilot nests in the full run and no new stream
is needed). For each clause of the rule for one pair (each pair's LB, each limit at its point estimate, the gate's
quantile), in units of the full-J coin sd u: the pilot's statistic A ~ N(z, 1 / f), f = J1 / J, the full one T ~ N(z,
1), cov(A, T) = 1. A clause is **recorded a pass** when A >= k_p sqrt((1 - f) / f) and **a fail** when A <= -k_f
sqrt((1 - f) / f); k_p and k_f are the least values whose **worst per-history error over z** is at most `EPS_PASS`
(a pass recorded that full J fails) and `EPS_FAIL` (`threshold`, exact bivariate-normal integrals). A history is
recorded a pass when every clause is, a fail when any is; otherwise it is **extended to J**. At most n_x histories are
extended, in index order; any further undecided history is **scored a fail**. The first `N_CHECK` histories are always
extended (the validation subset).

- **What it does statistically.** Each recorded indicator I' exceeds its full-J indicator I with probability at most
  EPS_PASS summed over the history's clauses, on every history, so E[I'] <= E[I] + that sum; scoring the overflow a fail
  only lowers I'. **The line is read at pi\* + the summed EPS_PASS** by the same one-sided Clopper-Pearson bound at
  0.95: the count of I' is stochastically below a binomial at true power + EPS_PASS, so a line whose true power is below
  pi\* passes with at most 0.05 (the test `test_the_false_pass_is_kept_at_pi_star`). **The false pass is kept; the
  price is a false fail** whenever the overflow binds (undecided histories scored fail) and the bound's small shift.
- **Its saving depends on one unmeasured ratio**, v = (the history spread of the binding gap) / u. The script prints
  the undecided share q for each J1 in `J1_GRID` and v in `V_GRID`: it is small only when v is large against sqrt(J /
  J1); when coin luck dominates, nearly every history is undecided and R1 is the brute-force design. Under CRN pairing
  of P3 with the best baseline the paired coin sd is small while the 2.2 (a) width is set by worst-case ranges, which
  makes a large v plausible, but nothing has measured it.
- **How v is learned without reading D3:** P3's calibration (E-319 (3)(a), its own split-sample histories) estimates
  exactly v_H and u as part of its standard error (the feasibility note's section 9 table). Text 4 would choose J1 and
  n_x from them and the measured price by a rule declared before any D3 history runs.
- **The agreement check (declared in advance):** on the N_CHECK validation histories, any clause recorded a pass at
  the pilot that its full-J run fails means R1 is not credited -- the line fails (a false fail, recorded, diagnosed by
  the failure protocol), never re-run. It detects a broken predictive (a CLT failure at J1 x |E| units, a wrong u); it
  cannot certify EPS_PASS at its own resolution, which rests on the integrals.
- **Remaining risk:** the normal form at J1 x |E| units for a sparse paired difference (a Berry-Esseen-sized error at
  small J1, larger than EPS_PASS in the worst case): use J1 at the grid's upper values for P3's pair, or replace the
  pass side's normal integral by an empirical-Bernstein tail when text 4 is drafted; the clip in the composite (the
  statistic is monotone in each dimension's mean, so the clause is predicted on the means, not the clipped total).

### 3.2 D1 (size) by construction -- ACCEPTED, MODIFIED

**The test is not a Monte Carlo test, so exchangeability is not its premise** (E-333 (2) and the brief name "the calibrated coin-seed test's exchangeability"; the premise that does the work is independence and boundedness). The deciding rule is 2.2 (a)'s bounded-
differences bound (`three_way_stats.mcdiarmid`): given the history, under H0 (E[Delta | h] <= 0), P(LB > 0) <= alpha
**for every J, start set and history**, whenever (i) **the units are independent given the history** -- every coin key
carries its part, history, seed index and start (choice 3; `three_way_keys.seed_key`, the key guard refusing a key
without its start, `h3d_seeds.check` on every key, Philox streams seeded by each key's own `SeedSequence`); (ii)
**every unit's value lies in its a priori range** -- by definition, the clip (M-1), with the refusal checking the
arithmetic on every unit of every arm run; (iii) **the width's arithmetic** (c_u and w) is the declared formula
(`mcdiarmid`'s unit tests against an independent computation). The antithetic twin and the disjoint sets give D1's
null E[Delta | h] = 0 exactly (section 9's dependence statement). **The family level was never estimated by brute
force**: D1 counts at the feasible levels (`three_way_h3a.LEVELS`), the family level only printed; a count resolving a
doubling of 0.05 / (k (k + 1)) at k = 13 needs on the order of 1 / alpha tests a history class, on any machine. At the
family level the size rests on the theorem in every design, the present one included.

**The modification.** D1 keeps its 12 pooled counts, its lax controls and its laxity stop unchanged, but runs each D1
test on a **start stride** `D1_STRIDE` (the bound recomputed on the strided set, valid there by the same theorem), at
`D1_M_PLAN` seeds a history and `D1_JPRIME_PLAN` seeds a test, the ratio M / J' kept at the draft's
(`test_d1_by_construction_keeps_every_count`: every pooled count's n at least `D1_N_MIN`), without the gate's tail.
**What it does statistically:** nothing to the size, which rests on (i)-(iii); it narrows D1's *falsification reach* to
defects visible on a strided start set at a smaller J' (a defect that appears only at the full start count or at J' =
`J_PRIME` would go unseen by D1; the held-out run's own refusals still run at full structure). The lax controls must
still be flagged at the deciding levels (a check that can fail).

### 3.3 Start stride -- REJECTED for any deciding emulation; ACCEPTED for estimation-only parts

E-333 (2) names striding "by the effective sample size". The effective sample size of overlapping starts is real, but it belongs to the history component, not to the coin noise the deciding test is calibrated on:
Given the history, the 2.2 (a) width is w = sqrt(ln(1 / alpha) x (the sum of c_u^2) / 2) with the sum proportional to
1 / (J |E|), and the coin sd of Delta-hat is s / sqrt(J |E|) (independent units: the coin key carries the start), so the
test's z on a history is (sqrt(J |E|) mu_h - k_w) / s_h, k_w = w sqrt(J |E|): **the power depends on J x |E| only. A
stride of s costs exactly what cutting the seeds by s costs**, and it also changes the test the held-out run applies
(every complete start). The overlap of start windows matters for the **history** component, not the coin: about N / h
non-overlapping windows a horizon h, which is why the history is the replicate (N-2) and why D2's history luck is
large -- it does not make the coin noise of overlapping starts shared. So: no stride in D3's deciding arms (R0, R1);
a stride where only a mean and a per-unit sd are estimated -- D1's falsification runs (3.2), the pipeline's stage
readings (`PIPE_START_STRIDE`, `J_PIPE`), R2's S2 check (`R2_STRIDE`).

### 3.4 Lanes per call -- ACCEPTED (engineering; no statistical change)

One call runs one arm's J seeds over a block of starts of one history, so L in `LANES_GRID` is reachable. **The rate
model:** c(L) = c_inf + o / L, fitted by least squares from bench lines read by key (`scripts/topstep_fast_bench.py
--kernel numba --fast-only --lanes L1 --scale L2`, run at two or more lane counts: `scale_lanes`,
`fast_us_lane_session`, `peak_mb`), and anchored at the identity log's measured rate at its own `lanes`: c(L) = c_meas
((1 - phi) + phi L_meas / L), phi the fitted per-call share at L_meas. **The worker count moves with L**: peak(L) =
peak_meas + slope x (L - L_meas), the slope fitted from the bench's `peak_mb`, and W(L) by E-320 (4). Without a bench
log the script uses the measured peak at every L and says so -- an optimistic W where the peak grows with L. **The
limit of this lever:** at most the factor 1 / (1 - phi), which a measured phi fixes; a fixture's phi stands for the real
job's only as a planning value until the real jobs' rate is re-measured at L\* in a clean run.

### 3.5 Fewer histories by sequential testing -- deterministic curtailment ACCEPTED (R0), group-sequential REJECTED

Stopping a line when its count can no longer pass, or can no longer fail, changes no decision and is in R0. A
group-sequential design with an alpha-spending bound (the feasibility note's 4.2) keeps the false pass at 0.05 but saves
only at high true power and must be priced at n_max; E-319 (3)(e) ruled it out for that reason, and nothing here
changes the reason. **The floor**: the size rule without `FLOOR` at the first margin (`least_histories_unfloored`)
needs fewer histories than the floor; E-319 (3)(d) keeps the floor, so the plan prices it, and the script prints the
unfloored n beside as the floor's cost (lowering the floor keeps the false pass at 0.05 and raises the true power a
line needs to pass with probability 0.8: the trimmed costing prints that power at each n).

### 3.6 The Mac as a second machine -- ACCEPTED, CONDITIONAL

W = W_pc + `--mac-workers` x `--mac-speed` (the Mac's lane-sessions a second a worker over the PC's). Conditions: the
fast path's own identity on the Mac at tolerance zero (E-301's form; numba and llvmlite at the pinned versions on its
platform), its rate measured there and read by key, after H4-B's Mac parts (E-327); the S2 histories are resamples of
the search years, which the Mac already holds for H4-B. Statistically nothing changes: the seeds and parts are keyed, so
which machine runs a history-arm cannot move a draw. The lever is at most the Mac's share of the combined throughput.

## 4. The three designs and their prices (formulas; the script prints each value)

With FJ = J (`ARMS_GATED` su_g + `ARMS_UNGATED` su_ng) the lane-sessions of one D3 S2 history at full J, su_g and su_ng
a held-out-shaped seed's lane-sessions with and without the gate's tail, su(s) and ss(s) the strided held-out- and
search-shaped counts (`lane_sessions_strided`), n the size by E-319 (3)(d) and E-316 (3)(f) (floor kept):

- **R0 (exact):** n FJ + K_c A_c J_CALIB su_ng + 2 R_D1 D1_M_PLAN 2 su(D1_STRIDE) + n J_PIPE ss(PIPE_START_STRIDE),
  K_c, A_c = `CALIB_HISTORIES`, `CALIB_ARMS` (the feasibility note's planning values), R_D1 = `D1_R_CLASS`.
- **R1 (pilot-and-extend):** n (J1 / J) FJ + n_x (1 - J1 / J) FJ + R0's other parts; n_x the largest the cap
  affords (`affordable_extensions`), at least N_CHECK or R1 does not fit. R1 with n_x = n is R0 (the pilot nests).
- **R2 (the formula reading, the fast option):** 2 R_D1 D1_M_PLAN 2 su(D1_STRIDE) + `R2_HISTORIES` `R2_SEEDS` 4
  su(`R2_STRIDE`) + `R2_HISTORIES` J_PIPE ss(PIPE_START_STRIDE).

and each in hours = lane-sessions x c(L) / (W(L) x 3.6e9), against `PLAN_FRACTION` x `CAP_HOURS`. The script prints,
at the measured rate and E-320 (4)'s W, each part, each total, **the factor still missing to fit**, the totals at each
L and phi, the break-even rate, R1's undecided share and its line's pass probability at pi\* + margin and at pi\*, and
whether R2 fits.

**What the printout shows, in words (the values are the script's, at the measured rate and E-320 (4)'s W for the free
memory given):** R0 lowers the trimmed price but still misses the cap by orders of magnitude; the lanes lever, even at
the grid's most favourable share and lane count, leaves R0 far over; R1's pilot alone, at the smallest J1, exceeds the
cap, so R1 affords no extensions; **only R2 fits**.

### R2 in full (the fast option, which needs the operator's ruling)

- **The power reading:** W42-R2's formula power at delta\* (`power.conjoint_lower`, the conjoint reading against the
  four baselines that E-319 (3)(d) already reads to set the margin), with the coin noise at the held-out structure from
  H4's per-seed sds, as W42-R2 computes it, and **the history spread added**: each baseline's gap and each limit's
  cross-history spread v_b from the S2 check, at its one-sided upper confidence limit, enters as sqrt(u^2 + v_b^2). For
  power above one half a larger spread lowers the reading, so the upper limit is the conservative side.
- **The S2 check:** the four baselines (no plant, no gate) on `R2_HISTORIES` S2 histories at `R2_SEEDS` seeds and
  start stride `R2_STRIDE`: each history's gap and limit means and the per-unit sd; nothing is decided by a count.
- **E-015's clause:** W42-R2's headroom arithmetic (its limits are set so that the equal design meets them), with the
  best baseline's cross-history limit spread from the S2 check added the same way.
- **The pipeline:** the reduced form, its pass line drawn per world from the formula's history law rather than D3's
  per-history indicator.
- **D1:** by construction (3.2), unchanged from R0.

**What R2 gives up:** the direct count of passes on replicate histories; the power becomes a model reading (the normal
form of a mean of many independent bounded units -- sound -- and a normal history law with its spread bounded from
above -- conservative -- **but with no plant run, the planted effect's own history law is not seen**: a heavy left tail
of the plant's effect, the feasibility note's 2.1 law, would make the reading optimistic and nothing in R2 detects it).
**What R2 keeps:** the size, wholly (3.2). **It amends:** E-319 (3)(b) (the formula rejected for deciding lines),
E-318 (2)'s V-1 (the pipeline's per-world indicator), E-319 (3)(a) (no plant, so no calibration) -- each the
operator's and the lead's ruling under E-326 (1), not this plan's.

## 5. The recommended path, as a rule text 4 would declare

1. **Now (no run):** R0's economies and D1 by construction into text 4's draft; R1's curtailment (thresholds, EPS,
   N_CHECK, overflow scored a fail, the bound at pi\* + EPS_PASS) and R2 declared as alternatives, each with its
   price formula above.
2. **Measure (light or under the lock, the lead's ruling):** the bench at two or more lane counts up to the grid's top
   (c(L), peak(L)); then the real jobs' rate at the chosen L\* in a clean run; the Mac's identity if it is to count.
3. **Choose by price alone, before any D3 history runs:** R0 if it fits; else R1 at the least J1 of `J1_GRID` whose
   affordable n_x is at least N_CHECK and whose printed line power at pi\* + margin, at the calibration's v, reaches
   the declared 0.8; else the one trade-off left once the valid shortcuts are spent (E-333 (1)): the fast option R2,
   or the strict option, a faster path at the break-even rate the script prints (no purchase is proposed). **At the
   measured rate today the rule lands on that trade-off.**

## 6. What must be built before any of it can run, and by whom

- **wt-verify:** (a) the bench measurement at lane counts up to the grid's top (fixtures; `--fast-only --kernel numba`);
  (b) a lanes-per-call runner shape (one arm's J seeds over a block of starts a call) and the real jobs' rate at L\* in a
  clean run; (c) **the fast path's records adapter under its own identity** (E-328 (4)(b): no journey reading comes
  from the fast path until it passes) -- every H3-D arm needs the composite's dimensions and the limits; (d) the Mac's
  identity of the fast path, if W counts it.
- **wt-h3a (text 4's drafter):** text 4 with R0, D1 by construction, the price rule of section 5, R1's curtailment
  as a module with its own tests (this script's integrals are the planning version), R2's reading and S2 check, and
  their seed uses in `h3d_seeds` (R1 needs none new; R2's S2 check and D1's strided runs need declared streams).
- **The red team:** text 4 in full, one read and one fix check (E-326 (5)).
- **The operator, through the lead:** the choice between the strict and the fast option if the measured price lands on
  that trade-off (E-333 (1)).

## 7. Interpretations made where the brief or the declarations were silent

- The deciding bound is 2.2 (a)'s (D1 counts "1 bound (2.2 (a))"), so its width is fixed arithmetic.
- The long-run gate judges the design only (`long_run_gate` reads the design's log growth); E-015's clause is priced
  with the gate on the best arm in case "every limit" is read to include the floors.
- E-015's clause read on the best arm's own seeds keeps the clause's law; the union bound covers the dependence.
- The measured rate is the slowest baseline's at the identity log's lane count (the trimmed costing's convention).
- The per-call share and the peak at large L are unmeasured: a hypothetical grid and the measured peak, labelled.
- D1's M and J' scaled together (a text-4 choice; the draft's constants unpinned).
- The Mac's workers and speed are not read by key (nothing measured the fast path there): zero by default.
- v is unmeasured: a grid; under R1 the calibration's split sample supplies it, never a D3 outcome.
