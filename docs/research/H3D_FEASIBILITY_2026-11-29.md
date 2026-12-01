# H3-D: a design this machine could run (feasibility study, read-only), 2026-11-29

Scope: the draft `prereg/DRAFT_H3_three_way_deciding.md` text 3 at e3b7ee3 (wt-h3a), its parent `prereg/H3_three_way.md`,
E-314, E-316, E-015, E-221, E-288, E-292, the red team's three notes (the third at the scratchpad path of the brief),
`results/h3_0_probe.csv` and `results/h4_0_probe.csv` (with manifests), `docs/plans/SPEED_PROFILE_2026-11-27.md`, the
drafter's `wt-h3a_cost.py`, the design note's 2.2, 2.5, 2.6, 2.7, F-13's draft (cf0de24) section 9 and the go-row steps.
Nothing was built or run beyond light arithmetic (scripts in `...\scratchpad\feas\`: `sizes.py`, `eff.py`, `union.py`,
`seq.py`, `cost.py`; they import `extended/h3d_rules.py` from the worktree and compute from declared constants only).
I opened no bar, no held-out file, no W42-R2/H4 output, and I quote no seed value. **Two facts to correct in the brief:**
(1) E-318 is not in `DECISIONS.md` on master (the last row is E-317); I took "the least-cost design E-318 admits" to be
the drafter's `least-cost admitted` case in the cost table (beside arms on 200 histories, 4 bisection steps at delta\*).
(2) The cost script's `TAU = 1` (trades a session) is an estimate; see 5.2.

Labels: **VALID** (with its argument), **CONDITIONAL** (condition and check), **REJECTED**. Every hour figure is an
estimate unless it cites a result file or a declared constant.

---

## 0. The answer in a few sentences

1. **No design that keeps E-316's gate, run on the TB path, fits this machine, by five orders.** The cost is not the pools
   alone: the deciding arms (15 a history at J = 1000 over the held-out structure's starts) cost about 1.5e5 CPU-hours on
   TB at the drafter's 278 microseconds a trade, and about four times that at the rate H4-0 implies for real P-14
   (1.1 ms a lane-session). D1, D2 and the full-J check alone are about 2,000 to 11,000 CPU-hours each on TB.
2. **Three levers each remove 1 to 3 orders and none is a weakening:** (a) P3 fitted once, pooled (about -99.9 % of the
   plant-fitting runs; CONDITIONAL); (b) the margin read at 0.08 to 0.10 instead of 0.03 (n from 2336 to 299 or 200; VALID,
   costs a blunter gate, which fails more adequate tests, never passes a weaker one); (c) a fast Topstep path admitted by
   an identity to TB (CONDITIONAL; est. 5 to 20 microseconds a lane-trade against 278, i.e. 14x to 55x).
3. **Q-220 is not that path.** It speeds the race's law and draws, leaving the vendored lockstep (35 to 40 % of the time,
   which `vendor/` forbids touching): a ceiling of about 2.7x, a realistic 1.2x to 1.5x. It is a prerequisite for the
   fast path's identity, not a substitute.
4. **The least-cost valid design (section 8) is about 7e11 lane-sessions** (all 11 power lines kept, margin 0.10, P3 pooled
   with a split-sample calibration): about 2,000 CPU-hours at 10 microseconds a lane-trade on an admitted fast path (range
   1,000 to 4,000; up to 4x that if a session holds four trades), about 5.5e4 CPU-hours on TB. The one valid cut
   **that drops a deciding line** (S2 only, P4 at its largest a) is about 3.5e11, 1,000 CPU-hours. **This one PC does about
   1,000 CPU-hours of heavy work in three weeks (2 workers, nothing else running): so even the least-cost design fits only
   if the fast path reaches 5 to 10 microseconds and the trade rate is near one a session.** Otherwise it needs about
   2,000 to 8,000 CPU-hours (the lead states any cost to the operator; I price none).
5. **Order:** H3-D must stay before F-13's go row (F-13 l.813, l.868, step 4: the survey runner refuses without it). What can
   run meanwhile is the fast path's build and its identity (light). Running F-13's survey ahead is not an option the
   written order allows; see section 7.

---

## 1. What H3-D must establish, at the least (question 1)

**Source of the requirement.** F-13 section 9 (cf0de24 l.850-868) states what the go row needs: (i) the whole pass line's
power at delta\* for the **whole selection pipeline**, "per stage and in all", at the power target; (ii) E-015's condition
(an equal design passes every limit at the target); (iii) the complete-start count for D-145's horizon at its minimum;
(iv) the rule rejects same-design nulls no more often than its level; (v) the history null printed **beside**.
H3-D's wider set (S1 lines, P4 at three a, A3, stress, smaller-J report, the grid, P2) is E-316's and the red team's
robustness, ruled in B-2 and N-3, not F-13's text.

**Size of the held-out test.** The size is a theorem (2.2 (a): McDiarmid over every start-seed unit, valid for every
history under choice 3). What a run can add is a check that the **implementation** keeps the premises (keys, twin
exactness, bounds), which is D1 and the plant-at-zero control. D1 cannot verify the family level (about 2.7e-4: no feasible
n); it detects gross laxity (the draft's Appendix A: lax controls at ten times the level flagged). So the size requirement
is: D1's 12 pooled counts and a key-guard pass, **on the path that will judge** (the fast path, once admitted: a D1 on a
path other than the deciding one certifies nothing about it).
The plant-at-zero size control is **free**: it is the equal design's arm (E-015's seeds) read against the best baseline,
already run for E-015's clause.

**Power at delta\*.** Which of the 13 deciding rates:

| rate | needed by F-13's text for the go row | cost class | note |
|---|---|---|---|
| pipeline power (1) | **yes** | reduced form: near free; its pass line must be D3's own S2 P3 indicator per world (red team v3 V-1 (a)) | the journey form is 3.6e12 to 1.3e12 lane-sessions: not runnable |
| S2 P3 line (1) | **yes** (it is the pipeline's last stage) | 7 arms a history (4 baselines, equal, P3, + P4 below) | |
| E-015 clause, S2 (1) | **yes** | the equal arm: already in the 7 | decided at its point estimate (E-316 (3)(a)) |
| S2 P1 line (1) | no, free | no arm (linear or `planted_rates`) | keep |
| S1 P1 (1) | free | no arm | keep |
| S1 P3 (1), E-015 S1 (1) | **not in F-13's text**; E-316 B-2 | 4 arms a history (stand-in, equal, P3, + P4) | dropping weakens the gate: the lead's ruling, not mine |
| P4 at three a, two classes (6) | **not in F-13's text**; E-316 B-2 | 1 arm each per class per a | see 4.4 (monotone in a: CONDITIONAL) |

So the minimum that F-13's text requires is **3 rates plus D1 plus the free ones** (S2: P3, P1, pipeline, E-015; D1; the
zero control). Dropping the rest to "beside" is a weaker gate than E-316 ruled, and I label it as such, not as a saving
I recommend (section 8 prices it as the lower bound).

---

## 2. P3's epsilon (question 2)

**What the draft does (section 7, P3's tilt).** Per history, bisection on one pool of `P3_POOL_SETS` (100) x J seeds, to
a tolerance of 0.01 delta\*, for the baseline once and each step at each grid size. By the drafter's counts that is
(2n + 100) x (1 + steps) x 100 history-arms for delta\* alone: **866,000 history-arms at n = 816 with 4 steps, 3.8
million at n = 2336 with 7**, against 12,240 deciding history-arms at n = 816. It is the cost; it is also what makes every
history's true delta equal delta\* (a plant calmer than the held-out test will face: the held-out test is one draw from a
history law on which a design's true delta varies).

**2.1 Pooled epsilon (one value for the class, or a fitted one). CONDITIONAL.**

*What it estimates.* A fixed race tilt epsilon-bar with E_H[theta_H(epsilon-bar)] = delta\*. A line's pass indicators are
then i.i.d. Bernoulli at the power averaged over the history law: **the estimand E-316 (3)(b) already says the held-out
test faces**, and the one the bound counts (N-2). The draft's per-history fit is the more favourable plant (theta_H =
delta\* exactly everywhere); the pooled plant is a mean-preserving spread of theta_H.

*Is it conservative? Under this condition.* Write the history's power pi_H(theta) = Phi((theta - R_H)/s_H) (R_H the
McDiarmid radius, s_H the sd of the J-seed mean; the CLT holds for a mean of 1000 x |E| independent bounded units). Jensen
gives E_H pi_H(theta_H) <= pi(delta\*) if pi is concave over the support of theta_H(epsilon-bar), i.e. if no history sits
far below its own threshold (concave above z = 0).
A symmetric spread always lowers the pooled power at true power above one half (the pair sum Phi(z+t) + Phi(z-t) falls in
t for z > 0). **The reading fails (is optimistic) only for a heavy left tail**: arithmetic example (a planted control):
5 % of histories at z = -10 (a plant that moves nothing there) and the other 95 % at z = 1.41 keep the mean z at 0.84 (power
0.80 at the mean) but give a pooled pass rate of 0.95 x Phi(1.41) = 0.875. So the pooled plant can overstate power
when theta_H has a heavy left tail, and understate otherwise.

*The check, at no extra run.* D3 stores every history's J-seed mean and sd (draft section 12). Compute from them, for each
line: the share of histories with Delta-hat below R - 2 s, and the cross-history sd of Delta-hat beside its within-history
sd. **Declare a ceiling on that share (the lead's, before D3)**; above it the line is read "not conservative" and does
not pass. **The planted control that shows the defect:** a unit test of the diagnostic on the 95 %/5 % law above, which must
be flagged, and on a two-point symmetric law, which must not (the red team's v-2 asks for a control that can fail; this one
can, because its two numbers 0.875 and 0.80 differ by far more than the bound's noise at n = 200).

*Calibrating epsilon-bar. The fit's own error is the second condition.* The plant's mean theta moves with the fit's error
at roughly 0.28 / s_J power per unit theta near z = 0.84 (arithmetic from the normal density). Fitting it **on the D3
histories themselves** is not exact (the plant then depends on the data it is read on): first-order unbiased, second-order
bias at most 0.121 x (v_H^2 + u^2) / (n u^2) in power (v_H the cross-history sd of theta, u the within-history sd of the
J-seed mean): 0.0012 at n = 200 if v_H = u, 0.006 if v_H = 3u. That bias is small, but a reader would need to see the
argument; **a split-sample is cleaner and costs little**: K_c calibration histories (a range disjoint from D3's, its own
declared stream), two arms each (best baseline and the plant at a trial epsilon; the response is near zero at epsilon = 0
by the zero-edge construction, so a secant from one trial plus one confirmation run), epsilon-bar set at the **one-sided
99 % lower limit** of the fitted mean so that the plant is at most delta\* with 0.99 confidence. The conservatism costs
about 0.28 x 2.33 x SE / s_J in power, with SE = sqrt((v_H^2 + u^2/P)/K_c) for P seed sets a history. With K_c = 250 and
P = 1 the cost is about 0.04 power if v_H is not above u: about half the 0.10 margin of section 4, and I price K_c = 250
(500 history-arms a class, 800 in all with S1) in section 8. The calibration's confidence, 0.01, is part of the error budget:
the line's bound is then read at 0.96 (0.04 + 0.01 = 0.05), a declared split.

*The risk on the other side.* If the check above is skipped, the pooled reading can be optimistic. If it is run and the
share is high, the line is **not credited**, so the failure mode is a false fail, not a false pass.

**2.2 A calibrated formula for epsilon (score-function or pathwise derivative from the baseline arms). REJECTED.**
The derivative of E[C] in epsilon at zero can be estimated from the baseline's own paths by the score weight (sum over
trades of w/p - (1-w)/(1-p)). That weight has variance of order 4 T (T trades a lane, hundreds on a 252-session lane), so
the estimator's noise is about 2 sqrt(T) times the single-seed spread: at T of order 700 that is about 55 s_J per history,
about 3.9 s_J after averaging 200 histories, against the 0.05 s_J that the fit needs. Not usable. The exact forward DP
(design note 2.4) exists for toy rules only.

**2.3 Fitting once from the first D3 histories and then reusing it. VALID if split-sample (2.1), REJECTED if the same
histories' indicators are counted.** The plant would then be chosen with the data that judge it.

**2.4 A mixed form. CONDITIONAL, not recommended.** Per-history exact epsilon on a small subset (the first `D3_N_MIN`) and
pooled elsewhere: two plants in one line, which the count's i.i.d. premise forbids.

---

## 3. The coin leg per history by the formula (question 3)

**The proposal.** Replace each history's J-seed pass indicator by the formula of 2.5 (the D2 shortcut: theta-hat and
sigma-hat from M seeds, pass probability = Phi((theta-hat - R)/s) times the time conditions' indicator), at M much less
than J.

**REJECTED for D3's deciding lines. The reason is arithmetic, not a risk.** The plug-in uses theta-hat = theta + e with
e of sd s sqrt(J/M). The expected plug-in is Phi(z / sqrt(1 + J/M)), where z is the true z:
for a line at true power 0.80 (z = 0.8416): M = 500 of J = 1000 reads **0.686**; M = 250 reads 0.647; M = 100 reads 0.600;
even M = J reads 0.724. The bias is toward one half: a line well above one half is **read low** (conservative), a line
below one half read high. Used as a power reading it fails adequate tests wholesale, and no seed count short of
M >> J removes it. A deconvolving estimator (empirical Bayes: power = Phi((mu - R)/sqrt(tau^2 + s^2)) with tau^2 =
Var(theta-hat) - sigma_e^2) makes it unbiased **only under a Gaussian theta_H law**, a model.

**The fidelity check a model-based reading would need cannot be afforded.** The draft's own full-J check (n = 100
histories, 99 % two-sided interval) has a half-width near 0.09 at a rate of 0.8 (Appendix A: [0.6788, 0.8916] at 80 of
100). A model whose error is 0.03 cannot be told from the truth at that resolution; at n = 400 it is still about 0.05. So
the shortcut moves the cost into certifying the shortcut at the same resolution as the direct reading would have.

**Where the shortcut stays valid:** D2's history null (theta near 0: the bias then raises the false-pass estimate,
conservative) and planning (choosing epsilon's trial value, sizing). It decides nothing there, as the draft has it.
**What does hold as a cheap design check, VALID:** report D2's shortcut error on 5 histories at full J as the draft has it,
beside.

---

## 4. The sizes (question 4)

### 4.1 The joint-pass rule at each margin (declared arithmetic from `extended/h3d_rules.py`; lines taken as independent, as the draft does)

| margin | n a class (11 lines, floor 200) | n if only 7 lines | n by the dependence-free union bound (red team v-1) | the gate passes with prob 0.5 / 0.8 at every line's true power | gate pass prob at true 0.85 / 0.88 / 0.90 |
|---|---|---|---|---|---|
| 0.03 | 2336 | 2108 | (2388 with hold) | 0.826 / 0.830 | 1.00 / 1.00 / 1.00 |
| 0.05 | 816 | 742 | 832 | 0.843 / 0.849 | 0.83 / 1.00 / 1.00 |
| 0.08 | 299 | 271 | 304 | 0.869 / 0.878 | 0.03 / 0.85 / 0.995 |
| 0.10 | 181, **200 at the floor** | 164 | 187 | 0.883 / 0.894 (at n = 200) | 0.001 / 0.39 / 0.90 |

**In plain terms.** The gate asks "is the held-out test's power at least pi\* = 0.8?" and answers by a lower confidence
bound on each of 11 rates. A smaller n widens each bound. So the gate passes a test with probability 0.8 only when the
test's true power sits at pi\* + margin or above, and passes a test **at** pi\* almost never (the false pass stays at most 0.05
per line, whatever n; the table's right columns are the other direction). A test whose true power sits between pi\* and
pi\* + margin is **adequately powered but likely to be declared a fail**: the search closes with its k unspent on a test
that would have been fine. That is a lost search, never a spent k on an underpowered test; no safeguard moves. The price of
margin 0.10 is demanding true power near 0.89 (n = 200) to pass at probability 0.8; of 0.08, about 0.88 (n = 299).
**Whether that is acceptable depends on what 2.5's formula says the power at delta\* and J = 1000 is** (W42-R2's
`power.pair_sigma`, a run-time read; I did not open it): if the formula power is already about 0.9 or more the larger margin
costs nothing; if it sits at 0.82 to 0.85 the larger margin turns a pass into a likely fail. That is a one-line check once
Q-189 exists, **before** choosing the margin, and the draft's rule (price alone) cannot use it. I propose the lead states
the margin after reading it, in the pin row or the split row: it is a choice of resolution, not of strictness.

VALID: margin 0.05 (n = 816), 0.08 (n = 299), 0.10 (n = 200). Each is the draft's own rule at a different declared margin
(E-316 (3)(f) allows 0.05 by price alone; this extends the same rule). The 0.08 and 0.10 rows need a new row, since the
draft declares only 0.03 and 0.05.

### 4.2 A sequential design (stop for pass when the bound is clear). CONDITIONAL on a new row; valid error control.

*Design.* Looks at n = 200, 400, 800, 1600 histories a class (each class's first n histories of its range, as the draft's
fallback does; every line read on the same histories). At look t, each line's one-sided Clopper-Pearson lower bound is
taken at confidence 1 - a_t with the spends summing to 0.05 (here 0.0125 each). **The gate passes at the first look at
which every line's bound is at least pi\*.** *Error control:* a gate false pass needs some line with true power below pi\*
to clear its own bound at some look: at most the sum of the spends, 0.05 (a union over looks, valid under any dependence;
the intersection-union across lines as E-316 (3)(a)). The final look's bound is at 0.9875, stricter than the fixed 0.95;
the level 0.05 is not loosened.
*Its characteristics* (arithmetic by simulation of independent binomial lines, 4,000 replicates, my scratch seed, **estimates**):

| every line's true power | gate pass prob (looks 200/400/800/1600) | mean n | gate pass prob (looks 100/200/400/800) | mean n |
|---|---|---|---|---|
| 0.80 | 0.000 | 1600 | 0.000 | 800 |
| 0.83 | 0.08 | 1600 | 0.000 | 800 |
| 0.85 | 0.99 | 1269 | 0.41 | 798 |
| 0.88 | 1.00 | 471 | 1.00 | 469 |
| 0.90 | 1.00 | 279 | 1.00 | 280 |
| 0.95 | 1.00 | 200 | 1.00 | 113 |

A single line at true power 0.80 passes with probability 0.03 at most (simulated 0.027 to 0.033; the declared bound 0.05),
so the false-pass bound holds. **Compute is planned at n_max, not at the mean:** the saving shows only when true power is
about 0.88 or higher, and falls to nothing near 0.85. The first look at 100 histories falls below the draft's floor of 200
(`D3_N_MIN`), so use the first column. Because the draft's hold and floor are declared constants, a sequential form needs
its own row and the lead's ruling on the floor at the first look.

*Early stop for fail (futility).* A line whose one-sided **upper** bound at spend b_t is below pi\* declares power below pi\*
with error at most b_t if the true power is at least pi\*. VALID and useful: if the true power is 0.70, the first look at n =
200 stops (p-hat 0.70 gives an upper bound near 0.77). The closing is on record anyway (F-13 section 9). It saves cost only
in the fail case; order the lines so the likeliest to fail runs first (S2 P3, then E-015, then the pipeline).

### 4.3 Fewer lines
Lines 11 to 7 cut n by about 10 % at each margin (the table); not a lever.

### 4.4 P4's three values of a. CONDITIONAL (saves 2 of 3 P4 arms a class).
P4's pass is, I expect, monotone in a under common coins (a larger a lowers the delta in the reversed-sign regimes while
the pooled delta is held), so a at its largest decides and the two smaller a are beside. **Not proven:** the slow sign
path's mean is not exactly zero, so the pooled delta moves with a. The check: on the first `D3_N_MIN` histories run all three
a on common coins, and require the largest a's indicator to be at most the others' on every history (coupled
monotonicity); one history violating it falls back to all three. Dropping a deciding line is a weakening unless that
check holds; this is the lead's ruling.

---

## 5. A faster admitted path (question 5)

### 5.1 What "admitted" requires
`CLAUDE.md`'s identities-first rule and H4's precedent (E-287, E-288 (2): I-1 to I-5, all at zero differences) give the
shape. A vectorised Topstep path is admitted only when:
1. **Identity to TB, path for path, at tolerance zero**, on the same uniforms (the coin, the race redraw, the walk's
   draws): per lane, every session's balance, trailing floor, daily state, fees, resets, payouts and queue state equal
   `simulate_lockstep_path`'s; for P-14, P-16 (as H3-D's section 16 item 3 already asks), P-15, the naive coin and a plant
   (tilt and regime), on the search years' starts and the held-out-shaped S1/S2 histories.
2. **Branch coverage by construction**, not luck: a fixture for each verified-rules branch the path touches (trailing
   floor and its lock, daily limit, target, minimum days, consistency, activation, reset, payout cycle and cap, hold
   queue, 15:10 flatten, news exit, scaling-plan contracts), each firing with a count, and a **mutant for each rule** that
   the identity must catch.
3. **A refusing runner:** a diverging lane stops the run; and **a standing sampled audit** inside every H3-D run: a random
   set of lanes (a declared count, on its own stream) re-run on TB, tolerance zero. At 1e5 lanes it costs about 8 CPU-hours
   at TB's 0.28 s a lane (h4_0_probe.csv, `tb_race_sec_per_seed_252_est`), and would catch a defect hitting one lane in
   30,000 with probability 0.95. A rarer branch must be covered by fixtures (point 2).
4. The red team's read of the path before its merge; a decision row; `vendor/` untouched.

### 5.2 Is Q-220 such a path? No.
`TASK_QUEUE.md` l.90: Q-220 is "the race's law and draws made faster in `extended/` under a refusing bit-for-bit identity (and
the per-lane SharedDayDraws rebuild)". The profile (SPEED_PROFILE Part 1): the race wrapper is about 63 % of a lane, of
which the draws about 29 % and the law about 42 % (nested), and the vendored `simulate_lockstep_path` remainder is about
35 to 40 %, stateful per lane, which `vendor/` cannot give up ("not a 2x without changing the engine"). So **Q-220's
ceiling is about 1 / 0.37 = 2.7x with the race at zero cost, a realistic 1.15 to 1.5x** (the profile's own 15 to 25 % for
batched draws). It leaves the least-cost design at about 1e5 to 4e4 CPU-hours on TB. It is useful as a prerequisite:
the fast path's draws must equal Q-220's, so that identity is the shared component. E-292 (2) names "start-by-seed array
batching" as a later, larger option "under the same identity", which is the nearest thing in the queue to a fast
path; it still calls the vendored lockstep.

### 5.3 Speed of a vectorised Topstep path, from the toy's rate
Measured: the toy journey costs 2.63 microseconds a lane-trade at S1's walk mix and 14.4 at the ceiling mix (h3_0_probe.csv
`c_s1_us`, `c_ceil_us`; the manifest's description: measured lane-trade costs). TB: 278 microseconds a trade measured
on synthetic (SPEED_PROFILE), 381 on the race (h4_0_probe.csv `tb_race_ms_per_trade`), 1,530 on the firm path
(`us_per_lane_trade`). **Estimate:** a Topstep path adds state (the trailing floor, daily and target logic, fees, payout
queue) to the toy's account state: 2x to 5x the toy's mix cost gives **about 5 to 13 microseconds a lane-trade**, a wider
bracket 5 to 20 (I use 5, 10 and 20 below). That is 14x to 55x faster than 278. The build and its identity is weeks of
worker time (light), a new row, and a red team. **No new dependency** (numba needs its own row, E-292 (2)): numpy over
lanes in a per-session Python loop. This is an estimate to be replaced by the first measured prototype on a Topstep
fixture, which is also the first task of section 9.

---

## 6. What the sums cost (all the arithmetic)

One history-arm = J (1000) seeds over the held-out structure's starts = **1.61e8 lane-sessions** (the drafter's per-seed
count of 160,965 for N = 657, an estimate until R-6; the H3-0 probe's `T` values imply N near 663: same order). CPU-hours
for one history-arm at a cost c a lane-session: 278 microseconds (tau = 1) **12.4**; 1,100 microseconds (the H4-0 rate
for real P-14: 0.2773 s a lane at h 252 over 252 sessions, i.e. tau about 4; h4_0_probe.csv) **49**; 20 / 10 / 5 microseconds
**0.89 / 0.45 / 0.22**; the toy's 2.63 **0.12**.

**The trade rate is a 4x swing the draft's table does not carry.** The cost script sets TAU = 1; SPEED_PROFILE's synthetic
job had about 2 trades a day (278 microseconds a trade there is 0.55 ms a session); H3-0's arithmetic uses 4 (the column
`lane_trades` equals R x arms x M x T x h x 4); H4-0's real P-14 rate implies about 1.1 ms a session. **Read every hour
below as the tau = 1 value; the real value is plausibly up to 4x higher on TB and on the fast path alike**, to be measured
by the D-probe (it measures tau).
Cross-check from a result row: E-288 sized each H4-B baseline (128 seeds, 1,034 starts, 4 arms) at about 5 to 6.5 hours a
part, 4 parts, 2 workers: about 22 wall-hours or 44 CPU-hours a baseline over 528k lanes: about 0.30 s a lane, the same
order as 0.277.

| design | lane-sessions | CPU-h on TB 278 us | CPU-h on TB 1,100 us | CPU-h at 20 / 10 / 5 us | wall-h (2 workers) at 10 us |
|---|---|---|---|---|---|
| the draft, least-cost (n = 816, pools, beside on 200) | 3.67e14 | 2.8e7 (= the drafter's 1.4e7 two-worker hours) | 1.1e8 | 2.0e6 / 1.0e6 / 5.1e5 | 5.1e5 |
| A. pools out; n = 816; beside on 200 | 2.5e12 | 1.9e5 | 7.7e5 | 14,000 / 7,000 / 3,500 | 3,500 |
| B. A, beside dropped, calibration 800 history-arms | 2.2e12 | 1.7e5 | 6.7e5 | 12,000 / 6,100 / 3,000 | 3,000 |
| C. margin 0.10 (n = 200), 15 deciding arms, calibration 800 | 7.1e11 | 5.5e4 | 2.2e5 | 3,900 / 2,000 / 980 | 980 |
| D. margin 0.08 (n = 299), as C | 9.5e11 | 7.3e4 | 2.9e5 | 5,300 / 2,600 / 1,300 | 1,300 |
| E. S2 only deciding (7 arms: 4 baselines, equal, P3, P4 at a-max), n = 200, calibration 500, D1/D2/full-J halved | 3.5e11 | 2.7e4 | 1.1e5 | 2,000 / 980 / 490 | 490 |

Beside D3's arms, in C: D1 alone is 2.6e10 lane-sessions (about 2,000 CPU-h on TB at 278, 7,900 at 1,100; 72 at 10 us),
D2 alone 3.5e10 (2,700; 10,800; 98), the full-J check 3.2e10 (2,500; 9,800; 89). The pipeline's reduced form 8.6e9 at n =
2336, about 2e9 at n = 200 (negligible at 10 us; 200 CPU-h on TB at 1,100 us). The toy-rule items (A3, the stress, the
smaller-J report) are at the toy's 2.63 microseconds: tens of CPU-hours.

**Two further checks on the drafter's table.** (i) The pool term is about 99 % of the least-cost total (the rows of
`wt-h3a_cost.py`): 866,000 delta\*-pool history-arms against 12,240 deciding arms at n = 816. (ii) A horizon trims: the
504-session gate's increment is 24 % of a history-arm's sessions; a baseline arm (4 of 7 on S2) probably does not need it,
since the long-run gate reads a design, not a baseline: **CONDITIONAL**, saves about 14 % of S2's arms; confirm that no
limit or the composite reads a baseline's value at H_g (R-3's `baseline_values`).

---

## 7. The order (question 6)

- **D3 and the pipeline cannot precede F-13's pin** (R-8, R-9: its stage counts and code at its pin row's build commit).
- **H3-D's other parts can run earlier, VALID:** the S1 fit, the D-probe, D1, D2, A3, the stress and the smaller-J report
  read none of F-13's stage content. The draft's section 16 item 1 lists F-13's pin and "F-13's go row absent" as global
  refusals; **split them by part**: R-8/R-9 and the go-row refusal bind D3's pipeline and the gate's verdict only.
  Gain: D1 and D2 (the cheap size evidence) are in hand and on the deciding path early. This is a text change before the pin.
- **The go row stays after the gate.** F-13 (cf0de24 l.813, 868, 1078-1079): the survey runner refuses to start without
  the go row, and the go row cites the calibration record. The gate is also what keeps a failed H3-D from leaving a
  survey's search-year results seen before the search closes (F-13 l.827: no free retry, a fresh seed block). A survey
  run ahead and kept **sealed** (written with a manifest, unopened, as H4-0's sealed P-14 output was, E-288 (1)) would
  keep the information order, but (i) the runner's own code refuses without a go row, (ii) the go row is CHARTER 3.7's
  membership event by E-258's reading, so a pre-go survey run is a charter-level ruling, and (iii) it takes the single
  heavy slot of the machine from H3-D's fast-path validation: **no parallel gain on one PC**. REJECTED as a way to save
  time; CONDITIONAL on a lead's ruling if the machine would otherwise idle while the fast path is being built.
- **Meanwhile (light, no lock):** the fast path's build and identity (worker, light), the D-probe's rate measurement on
  TB at small scale, the pooled-epsilon diagnostic's unit tests, the red team's read.

---

## 8. The least-cost valid design (question 7)

**Design L (VALID/CONDITIONAL pieces labelled), keeps every E-316 safeguard:**

1. All 11 power lines, E-015 at its point estimate, each line's one-sided bound (0.96 with the calibration's 0.01, or
   0.95 if the calibration is exact by split-sample; the declared split is the lead's), the plants' grid beside only if
   spare compute, the seed check, the complete-start count, D1's stop and its lax controls: **kept.**
2. P3 and P4 **pooled epsilon** (section 2.1): split-sample calibration on 250 histories a class (2 arms each),
   one-sided 0.99 lower limit, and the left-tail diagnostic with its planted control. **CONDITIONAL.**
3. **Margin 0.10** (n = 200, the floor) or **0.08** (n = 299), chosen after Q-189 against the formula's power
   (section 4.1). **VALID.** Optionally the **sequential form** (4.2) with n_max = 800 and looks at 200, 400, 800:
   **CONDITIONAL on a new row**; expected n at true power 0.90 about 280, planned at n_max.
4. The pipeline in its **reduced form**, its pass line **D3's own S2 P3 indicator per world** (red team V-1 (a)); the
   search-shaped world draws for the stage readings at about 17 seeds a world. **VALID.**
5. D1, D2, the full-J check, A3, the stress, the smaller-J report: as the draft, on the admitted fast path.
6. The path: **an admitted vectorised Topstep path** (section 5.1) for every part, with the standing TB audit; TB itself
   for the identity, the audit and nothing else.

| | lane-sessions | CPU-h at 10 us (5 / 20) | CPU-h on TB (278 / 1,100) |
|---|---|---|---|
| Design L at n = 200 (= C) | 7.1e11 | about 2,000 (980 / 3,900) | 5.5e4 / 2.2e5 |
| Design L at n = 299 (= D) | 9.5e11 | about 2,600 (1,300 / 5,300) | 7.3e4 / 2.9e5 |
| Lower bound that drops deciding lines (= E; **a weaker gate than E-316's**, the lead's ruling) | 3.5e11 | about 980 (490 / 2,000) | 2.7e4 / 1.1e5 |

All at tau = 1; multiply by up to 4 if a session holds four trades.

**What is lost, plainly.**
- A **blunter gate**: at margin 0.10 the gate will pass only a test whose true power is near 0.9 or higher; a test at 0.80
  to 0.88 is mostly declared a fail and the search closes. No false pass is added.
- The **per-history exact plant**: pooled plant instead, with its conservatism condition and the diagnostic; the plant's
  mean delta is certified to the calibration's 0.99 limit, not each history's.
- The beside outputs (the grid, P2's levers, the monotone MDLs, the power at k = 14 to 20 from a full grid) are dropped or
  run on a subsample (the draft's own `D3_N_MIN`); they decide nothing.
- The journey form of the pipeline: reduced form only, its assumption stated (n-10).

**Can this PC do it?** About 1,000 CPU-hours of heavy work in three weeks (2 workers, `run.lock`, nothing else running).
Design L at n = 200 fits only if the fast path lands at 5 microseconds or better **and** tau is near 1. Otherwise **it
needs about 2,000 CPU-hours (the central estimate, 10 microseconds, tau = 1) up to about 8,000 (20 microseconds or tau = 4)**,
i.e. 2 to 8 times this machine's three weeks; on TB it needs about 5.5e4 to 2.2e5 CPU-hours. The machine can do **none of H3-D
on TB**, and the D-probe's own TB measurement is the only thing that is affordable (about 8 CPU-hours for 1e5 lanes).

---

## 9. What is unknown, and how it could be found

| unknown | how found | cost |
|---|---|---|
| E-318's exact text (not on master at read) | the lead | none |
| the real trades a session tau, and TB's cost on the held-out structure | the D-probe at small scale (H3's form; no outcome column) | light, minutes |
| the fast path's real rate on Topstep rules | a prototype on a Topstep fixture, then the identity | worker, light |
| whether the formula's power at delta\* and J is near 0.8 or 0.9 (decides the margin) | W42-R2's output after Q-189 (`power.pair_sigma`, `planned`), a run-time read | none after Q-189 |
| theta_H's spread v_H and tail across S2 histories | D3's own stored values (section 2.1), not before | none extra |
| P4's monotonicity in a | 4.4's check on `D3_N_MIN` histories | 3 arms x 200 histories |
| whether a baseline arm needs the 504 horizon | read R-3's `baseline_values` and the composite's definition | none (a reading) |
| the pooled calibration's SE (v_H, u) | the calibration set itself reports them | inside the 800 history-arms |

---

## 10. What would become a lever, trigger or search (the output spec)

Nothing here is a trigger, a lever or a search. The **fast path** is a build under an identity (no place in the lever
space; no contract fit; it adds nothing to a design's journey but makes the deciding calibration runnable). What it must
declare before use: its identity set (5.1 (1) to (3)), its coverage fixtures and mutants, its refusal, its sampled audit's
count and stream, and that it is used for H3-D's parts only, never to produce a verdict on a held-out year without its own
identity there. The **pooled-epsilon** form and the **margin** and the **sequential looks** each need H3-D's text to
declare them (section 7's table of `h3d_seeds` constants gains: the calibration range and stream, the split of the error
budget, the tail-share ceiling, the looks and spends), the red team's read, and a new row (the pin has not happened, so
they are changes to the draft, not to a pinned text).

---

## 11. Ranked recommendation

1. **Do not run H3-D as drafted on TB: it is 1e5 to 1e8 CPU-hours.** Say so in the D-probe's report as the expected
   outcome, not a surprise (red team v-4 expected the "new row" branch).
2. **Build the vectorised Topstep path under the identity of 5.1 first (light, a worker), ahead of everything else H3-D
   needs.** Its first deliverable is a measured rate at tau; the whole of H3-D is a go or no-go on that number: at or
   below about 5 to 10 microseconds a lane-trade the least-cost design is 2 to 6 weeks of this machine; above 20 it is
   not feasible here. Q-220 stays queued as its prerequisite, not as the path.
3. **Edit the draft before the pin (changes to the text, not a ruling on a pinned one):** (a) P3 and P4 pooled epsilon with
   split-sample calibration and the left-tail diagnostic and its planted control (section 2.1); (b) the margin chosen after
   Q-189 by the formula's power, 0.08 or 0.10 as the declared primary with 0.05 as the fallback (section 4.1); (c) the
   pipeline's pass line is D3's own S2 P3 indicator per world (red team V-1); (d) the refusals of section 16 item 1
   split by part so that D1 and D2 run on the fast path before F-13's pin; (e) the price formula carries the pools or their
   absence, every horizon and tau (red team v-3).
4. **Ask the lead to rule on two weakening-adjacent options**, neither assumed here: P4 at its largest a alone (with 4.4's
   check), and the sequential looks (4.2). Do not drop the S1 lines or the E-015 clauses on cost.
5. **If, after the fast path's first measurement, even Design L exceeds this machine's weeks,** state its compute as
   about 2,000 CPU-hours (central), range 1,000 to 8,000, to the lead for the operator's decision; do not shrink n below
   the floor or loosen a bound (the draft's rule: never loosened to fit).

**Proposed decision row (the lead numbers it):**

| E-NNN | 2026-11-29 | **H3-D's feasibility ruled: the draft as written is not runnable on this machine; the least-cost valid design is stated.** (1) On the TB path the draft's cost is 1e5 to 1e8 CPU-hours at the least-cost admitted shape (pools about 99 %); with P3's epsilon pooled (split-sample, one-sided 0.99, a left-tail diagnostic with a planted control), D3's margin read at 0.08 or 0.10 after Q-189 (n = 299 or 200 histories a class, declared arithmetic from `h3d_rules`) and the pipeline in its reduced form on D3's own S2 P3 indicators, the work is 7e11 to 9e11 lane-sessions (about 1,000 to 2,600 CPU-hours at 10 microseconds a lane-trade, an estimate; 5.5e4 to 7.3e4 on TB). (2) Q-220 (the race's law and draws) is not a Topstep path: its ceiling is about 2.7x; the admitted fast path is a vectorised Topstep path under a path-for-path, tolerance-zero identity to TB with branch fixtures, rule mutants and a standing sampled TB audit, built by a worker under a new Q-number, red team before merge. (3) H3-D's text 3 is edited before its pin as in the feasibility note's section 11 (3); the order stays: the gate before F-13's go row, D1 and D2 allowed before F-13's pin. (4) The margin, the sequential looks and P4 at its largest a alone are the lead's rulings, each with its stated loss; nothing is loosened. | `H3D_FEASIBILITY_2026-11-29`; E-292, E-314, E-316; the red team's v3 note. |

**Proposed queue line:** `| Q-NNN | The vectorised Topstep path for H3-D: measured rate on a Topstep fixture first, then the path-for-path identity to TB (fixtures, rule mutants, sampled audit), red team before merge | wt-verify | queued | Q-220 | light | 0 | E-NNN |`
