# H3-D: the three-way test's deciding calibration (D1, D2, D3, and H3-A's deferred A3, stress and smaller-J report), a draft

**Status: a draft (Q-235; E-311 (2) (b)).** Not pinned. At its pin it is renamed prereg/H3_three_way_deciding.md
(not yet a file), the name H3's text gives it (`prereg/H3_three_way.md` l.11, pinned at E-279) and the pin grammar reads
(`tests/test_declarations_fixed.py`), and every blank below is filled by the source named beside it, never typed. Its
form is H3's (`prereg/H3_three_way.md`, itself copied from `prereg/TEMPLATE_family.md` and adapted): a calibration of
the deciding rule, not a family of trades, so it **takes no k of its own**, names no cell that judges a design, and
reads **no held-out session**. Nothing here has been built, run or read.

**Why this text exists.** H3's head (l.10-15) declares that H3-D, the deciding calibration, "is declared in its own
later text under its own decision row", and that **every H3-D input** is that text's: the family level, delta\*, J and
m, n_min, the gate's quantile and minimum, S1's fit to the search years and S2's resample, the smaller-J rule's H3-D
model, the runner's identity and its run on the vendored engine, and H3-D's parts' sizes. Rulings since have moved
three of H3-A's items here (E-295 (b), (c); E-290 (2)), and F-13's draft cites this text for its plants, its generator
and its replicate counts (`prereg/DRAFT_F-13_topstep_survey.md` at wt/wt-fs1 cf0de24, l.36-38 and l.816-822).
**Section 20 tabulates every input with its source and the earliest point it can be fixed, and lists the conflicts of
order for the lead; this draft resolves none of them.**

| field | value |
|---|---|
| declaration | H3-D (the heavy queue's H3, E-208): D1, D2, D3; with H3-A's A3, A1's stress and the smaller-J report, deferred here by E-295 (b), (c) and E-290 (2); no family number, no k |
| what it calibrates | the three-way test's deciding rule (CHARTER 3.6 (f), 3.7, 3.8) as H3 declares it (sections 7 and 9 of `prereg/H3_three_way.md`), on the martingale-outcome reading, for the search that cites it (F-13, Topstep 50K) |
| what it reads | the search years only (2020-01-02 to 2023-12-29): their bars (S1's fit, S2's resamples), the baselines' registered trigger-level schedules, and H4 **only through W42-R2's one applied output** (`results/w42_r2_values.csv`, Q-189) |
| never read | the held-out years (2024-01-02 to 2026-07-16); the confirmation window (NQ from 2026-07-17) |
| the build | H3's build at `4c07026` (H3's head) for the keys, generator, redraw, statistics and seeds; **H3-D's own runner is not built** (section 17): <...> (**blank B-9**, the build commit of H3-D's runner, from its merge row) |
| seeds | section 15: H3's deciding block, by role, and H3-A's roles for the items deferred here |

No result number is typed here. Every value from a result is a named blank (the template's placeholder, with its id
and its source), filled by copying the output key named, never from a reading.

---

## 0. In plain words (for the operator)

H3-A checked, on made-up histories, that the test which will judge a design does not pass designs that are no better
than the baselines. H3-D does the deciding version of that check on histories built from the search years
(2020-2023), with the real composite, the real size that matters and Topstep's verified rules, and it measures the
test's power: how often a design better by the size that matters is carried. **A pass** lets the search (F-13) go to its
go row; **a fail** closes the search with its k unspent, on a recorded calibration (F-13 section 9). Nothing here reads
2024 onwards.

## 1. Hypothesis: what H3-D tests, its sources, and the sign stated in advance

- **(S) size, on the pinned rule:** on every same-design null (the antithetic twin, the disjoint seed sets) on S1 fitted
  to the search years and on S2, the rule's rejection rate at each feasible level is at most that level (expected: no
  laxity; the family level itself rests on 2.2's theorems, whose premises D1 checks).
- **(P) power:** the whole line's pass rate at a plant of delta\* is at least pi\* = `family_stats.MDL_POWER` (H3
  section 7) at the family level, every limit has its headroom, and the complete-start count reaches its minimum
  (the design note's 4.4; expected: unknown before the run -- this is the gate).
- **(H) history luck:** the history null's false-pass rate on each history class, printed with its pair's label (the
  note's 2.7), beside the verdict (CHARTER 3.8 (b)); it decides nothing.

Sources: H3's (its section 1) and the design note's (`docs/plans/THREE_WAY_TEST_design.md` at the LF sha256 H3's head
fixes), sections 2.2 to 2.7, 4.1 to 4.4 and 6.1.

## 2. Prior exposure

- **H3-A ran** (E-304, E-309, E-310): A4's report and the A1+A2 laxity stop, on stylised S1 only, no bar. Its stop is
  quoted as "no laxity detected", never as "the size is correct" (the audit's N-3), and **never as "H3-A passed"**: A3,
  the stress and the smaller-J report were deferred to this text (N-4; E-310 (2)). **N-1 is quoted beside the stop
  wherever it is quoted** (E-310 (2), (3)): every A1 premise value nearest the centring line sits in history 10's
  antithetic pool, and P_B's per-set centring there is above the kill line, a check beside only by E-295 (e), ruled
  before any A1 outcome. Q-233's outcome-neutral check of that pool's machinery (merged 23e5560, exploratory) found no
  defect of the twin, of one code path or of the count, and no shared cause with A2's history 10 (E-305 (2)).
- **H4 has been read in part.** H4-B's readings exist, held outside the tree (E-290 (7)); the early look (E-291,
  exploratory) printed P-14's H4-B readings beside it; W42-R2's added floor was set after those figures were seen
  (E-296, E-299 (2), disclosed). **No choice of this text reads an H4 number**: every H4-derived input is a blank
  copied by key from W42-R2's output (section 20); H4-C's collection result does not yet exist. Section 20, question 1.
- **The registered baselines** (P-14, P-15, P-16, the naive coin) were chosen by Stage 2 on the whole development
  window (H3 section 2; E-208); they enter here as the baselines of the search years only.
- **Q-16's real paired nulls** read the held-out years and are not H3-D's nulls (H3 section 2).

## 3. Contract fit and conduct (CHARTER section 4, item by item)

| item | H3-D's answer |
|---|---|
| stops in the stop band, above the cost floor | the baselines' registered brackets and the plants' (section 10); a plant is a change of a lever, never a bracket outside the band |
| at least five minutes from alert to order | every design's latency as registered (the baselines') or as F-13 declares (the planted finalist) |
| one position at a time per firm, five minutes flat | overlap refused by the runner (`three_way_journey.Schedule`, H3 section 3) |
| the 15:10 CT flatten, the news windows | the real calendar on S2 (`results/search_calendar.csv`, E-266); on S1 the fitted schedule carries the 15:10 flatten (`three_way_s1.schedule`) and no news exit |
| **conduct tier 1** | no hedging, no opposite positions (overlap refused), no maximum size into news; the copy-against-stagger fixture stays a test fixture only (H3 section 3) |
| conduct tier 2 off; tier 3 priced, 0 % denial in the verdict | the deciding reading at 0 % denial; the denial ladder beside on its own `enforce` stream; the gate at D-145's 25 % (`three_way_stats.GATE_DENIAL`), 0 % beside (H3 section 7) |
| firm rules only from the verified ledger | Topstep 50K's keys from `vendor/stage2/config/rules.yaml` through the vendored engine (section 16); **P2's lever plants are counterfactual changes to those keys, labelled as no firm's rule** and never loaded as one |
| no automated or API order entry | none: H3-D places no order |

## 4. Data, blocks, the seal and the confirmation window

- **The search years**, 2020-01-02 to 2023-12-29, on the pinned calendar `results/search_calendar.csv` (E-266, its
  manifest's sha256 `dfd75dadb697349eea547fc88c1bb18b50828a2e60ac6496366e0e5f4da9a3ba`): S1's fit and S2's resamples
  read these and nothing later. The design note's 3.6 (d) purge (its l.736) removes a 504-session strip at the end of
  the search years from the gate's starts.
- **The held-out years** (2024-01-02 to 2026-07-16) are read by no part: the runner refuses a plan holding a session
  from 2024-01-02 (`three_way_runner.Plan`) and S2's resample refuses one (`three_way_stats.refuse_held_out`).
- **The confirmation window:** NQ from 2026-07-17, never read.
- **Disclosed pre-reads:** section 2.

## 5. Supply: the schedules

- **S1 fitted to the search years** (the note's 2.6): `three_way_s1`'s generator at the build commit, its parameters
  (`S1Params`'s fields) set by the fit of section 7 from the search years' bars and the best baseline's registered
  trigger-level schedule; two i.i.d. streams A and B given the day's volatility (the history null's symmetry).
- **S2, block resamples of the search years** (the note's 2.6): the stationary bootstrap
  (`family_stats.stationary_indices`) over the pinned calendar's sessions, mean block `D_MEAN_BLOCK` (section 7), each
  design's own triggers run on the resampled sessions' bars; S2's count of distinct source blocks reported.
- Supply (trades a session and a block) is counted from the schedules alone, before any outcome, and written beside
  each part's rates.

## 6. The side, its persistence and the fill intensity

As H3 section 6: no trade-lift line; the side is the coin's under choice 3, keyed with the start; on the deciding
reading the side moves no outcome.

## 7. Parameters: fixed / searched / dropped

| parameter | what it is, in a phrase | class | value or source |
|---|---|---|---|
| the family level | the level the deciding rule is calibrated at | fixed at this text's pin | alpha = 0.05 / (k (k + 1)) at **k = 13**, the k current now (CLAUDE.md; E-279; the audit's N-8); **if k moves before H3-D runs, this text is re-declared under a new row at the new k, never adjusted at run time** (H3 l.12-13); D3 prints the power at every k from 14 to 20 beside (F-13 l.853-855's lookup) |
| the feasible levels | where a size is checked by count | fixed | `three_way_h3a.LEVELS` (H3 section 7), the family level counted beside |
| delta\* | the size that matters, on the composite's scale | fixed by copy | <...> (**blank B-1**, delta\*: W42-R2's output key `delta_star`, its `value`, Q-189) |
| the pinned form | the composite or the fallback, with its dimensions, caps and weights | fixed by copy | <...> (**blank B-2**, the form: W42-R2's output keys `form`, `dimensions`, `weights` and `budgets`' `primary`, Q-189) |
| the limits | CHARTER 3.8 (a)'s limits in O-5's form | fixed by copy | <...> (**blank B-3**, the limits: W42-R2's output key `limits`, its `values`, `limits_set` and `headroom_z`, Q-189) |
| the do-nothing floor | the floor a planted design must exceed | fixed by copy | <...> (**blank B-4**, the floor: W42-R2's output key `null_journeys`, its `floor`, Q-189) |
| sigma | the per-pair coin-seed spread on the search years | fixed by copy | <...> (**blank B-5**, sigma: W42-R2's output key `power`, its `pair_sigma`, and the best baseline, `power`'s `planted`, Q-189) |
| J | seeds of the deciding test | fixed | **`wave42.TEST_SEEDS`** (W42-R1, pinned at E-283 before H4 was read; the design note's 4.1, l.684; F-13 l.766); never set from an output; if 2.5's formulas need more seeds, the gate fails (the note's 4.1) |
| m and the deciding bound | seeds per set; which bound decides | fixed by the form | **2.2 (a)** (McDiarmid's bounded differences over every start-seed term) when every dimension of B-2 is admitted (H3 section 9; F-13 l.766's mapping, r_d = hi_d - lo_d); **m does not arise** under 2.2 (a). A form holding a dimension 2.2 (a) does not admit is refused by the search (F-13 l.766), so 2.2 (b) and its smaller-J rule are not reached; section 20, question 7 |
| the smaller-J rule's H3-D model | the power model that would choose 2.2 (b)'s bound and m | fixed | the normal model at sigma (B-5) and delta\* (B-1), on `three_way_stats.SMALLER_J_GRID` with `SMALLER_J_DRAWS` (H3 section 7), its rng the one key `SMALLER_J_H3D` (section 15), **applied only if 2.2 (b) were reached** (it is not, above); the tie to the empirical-Bernstein bound (H3 section 7) |
| the smaller-J report (deferred, E-290 (2)) | both 2.2 (b) bounds' J at declared values | fixed | the model above at B-1 and B-5, reported beside, applied to nothing; **its key is `SMALLER_J_H3D`, never H3-A's `SMALLER_J_REPORT`**, whose first draws a build test read (`tests/test_three_way_keys.py` l.324-325; the c2 read's m-11; printed nothing) |
| n_min | (Y)'s and (R)'s group minimum | fixed by copy | <...> (**blank B-6**, n_min: the citing search's section 7 row, F-13 l.760 at cf0de24, as pinned in its row) |
| the gate's quantile and minimum | D-145's long-run gate at H_g | fixed by copy | <...> (**blank B-7**, the quantile and the minimum count of complete starts: the citing search's section 7 row, F-13 l.762 at cf0de24, as pinned in its row); H_g = `three_way_stats.H_GATE`; the quantile over coin seeds (O-6 (a)) |
| S1's fit | S1's parameters from the search years | fixed procedure; values an output | each `S1Params` field by its estimator on the search years only: the volatility v(t) the start's `trail20_range_pts` (RD-04's unit, F-13 l.760) on bars closed before each session; `vol_mean`, `phi`, `vol_sd` the mean, lag-1 coefficient and innovation sd of log v by least squares; `regime_amp`, `regime_switch` from the two-state split of log v at its search-year median (F-13 l.760's v\*): half the difference of the two states' means, and the share of sessions whose state differs from the previous one; `rate`, `rate_beta` the Poisson regression of the best baseline's (B-5's `planted`) registered trigger count a session on log v; `hold_mean`, `hold_stop` the least-squares fit of its registered trades' holding minutes on stop over volatility; `time_limit` its registered max hold capped at the 15:10 flatten. **The fitted values are an output** (`h3d_s1_fit`, written with its manifest from a clean run, before D1 starts), never typed; no H4 output is read; no P&L column is read |
| S2's resample | block resamples of the search years | fixed | `family_stats.stationary_indices`, mean block **`D_MEAN_BLOCK` = 252 sessions** (h\*, the note's 2.6), over the pinned calendar's sessions; for D2 each block mirrored about its sessions' opens with probability one half by a `symmetry` draw (the note's 2.7); refused on any held-out date |
| the runner's identity and its run on the vendored engine | that H3-D's journeys are the engine's | fixed, a refusal | section 16 items 2 and 3 |
| H3-D's parts' sizes | histories, arms, seeds, starts, horizon | fixed, with blanks | section 8 and Appendix A; **every M and split is re-declared by size in a row after the D-probe (section 11), before any part runs** (H3 section 18's precedent) |
| the plants' grid | the sizes D3 plants | fixed | `D_SIZE_MULTIPLES` = (0.5, 0.75, 1.0, 1.5, 2.0) times delta\* (the draft's choice, made before any H3-D outcome; no H3-D outcome exists) |
| P2's levers | structural plants | fixed | H3-A's `P2_LEVERS`' three changes (a fee a fifth lower, a payout lag of one, the activation fee halved), applied to Topstep 50K's keys as counterfactuals (section 3), each at its own true delta from a pool of at least a hundred times J (the note's 4.2) |
| P3's tilt | the race's win probability raised by epsilon | fixed rule; epsilons an output | for each size of the grid, the epsilon whose pool-mapped true delta equals it, found by bisection on a pool of at least a hundred times J under `h3d3_plants`, within a tolerance of one hundredth of delta\*; the epsilons written with their pool's manifest before D3 reads a pass |
| P4's regime plant | delta_t = delta\* (1 + a rho_t) | fixed | a over H3-A's `P4_A`, rho_t a slow sign switching at H3-A's `P4_SWITCH` (the note's 4.2) |
| A3 (deferred, E-295 (b)) | the history null on S1's stylised pair | fixed | H3-A's A3 as declared (H3 sections 8, 11; Appendix C's `A3_PAIR`, `A3_HISTORIES`, `SHORTCUT_HISTORIES`), at **the test's J** (J above) and the time conditions (Y), (R), (H) with n_min (B-6), under A3's own role (section 15) |
| the stress (deferred, E-295 (c)) | +1 and +2 ticks, 10 % missed | fixed | H3 section 8's 15 runs (`three_way_runner.stress_cells`) on A1's history 0 at A1's `SEEDS` seed indices, every start, under H3-A's roles in part A1, paired with A1's base reading (the draft's choice, made before any stress outcome: A1's manifest records "not run"); beside, deciding nothing |
| D1's premise forms | the kills of a pool | fixed | H3-A's (E-295 (d), (e)) carried: the twin's sign test at `CENTRING_Z`, beside the bit-for-bit twin check; the per-set centring deciding where B-2 clips (a composite), beside for an unclipped share (the fallback); a lag-1 autocorrelation of each per-seed pool printed beside (the c2 read's (d) remedy) |
| the dependence of D1's two null classes | whether one history's antithetic and disjoint pools share draws | fixed, stated | section 9, the dependence statement (E-312 (2)) |

## 8. The cells and the count

Every family is a product and a number, from the inputs of section 7 and Appendix A; none is dropped after a look.
H3-D takes no k.

- **D1, the size checks on the pinned rule -- the laxity stop reads only these:** 2 null classes (the antithetic twin,
  the disjoint sets) x 2 history classes (S1 fitted, S2) x 1 form (B-2) x 1 bound (2.2 (a)) x 3 feasible levels =
  **12 pooled counts**, each pooled over its class's 10 histories; beside, never stopping anything, the per-history
  counts 12 x 10 = **120**, and the rejections at the family level counted and printed (the note's 2.6 item 3).
- **D2, the history null, reported:** 2 history classes (S1's stream swap, S2's mirror) x 1 pair label each x 1 form x
  4 levels (the 3 feasible and the family level) = **8 rates**, each over its class's 100 histories, the shortcut's
  error on a declared subset (section 12).
- **D3, the power gate:** the plants' pass rates at the family level -- P1, 1 line x 5 sizes = 5; P2, 3 levers x 1 size
  = 3; P3, 1 line x 5 sizes = 5; P4, 3 values of a x 5 sizes = 15; 5 + 3 + 5 + 15 = **28 pass rates**; the conjoint
  MDL of P1, P3 and each of P4's 3 lines, 1 + 1 + 3 = **5 MDLs**; the limit clause, one headroom check a limit set
  (B-3's `limits_set`); the complete-start count, **1**; the full-J check, 1 plant at delta\* x 5 histories = **5
  runs**; beside, the same 28 rates and 5 MDLs at each k from 14 to 20, 7 x 33 = **231 lookups**, deciding nothing.
- **The whole-pipeline power** (F-13 l.859-865, the red team's B-2 on F-13): <...> (**blank B-8**, the selection
  pipeline's simulated stages and its replicate count: from the citing search's pinned text and its built
  `extended/survey_parts.py`, Q-234; costed after the D-probe); section 20, question 8.
- **H3-A's deferred items, counted here:** A3, 1 stylised pair x 2 placeholder composites x 3 feasible levels = **6
  rates** (H3 section 8); the stress, 3 arms x 5 schedules = **15 runs**; the smaller-J report, 2 bounds x 2 pools
  (`P_B` alone, the clipped toy composite; H3 section 7) = **4 J values**, and the same model at B-2's form, **2 J
  values**.
- The program's honesty sentence, as H3 section 8: H3-D adds no read of the held-out years.

## 9. The deciding rule H3-D calibrates

The rule is H3's section 9 exactly -- the reading, the coin field, 2.2 (a) copied between its markers, 2.2 (b), the
time legs and the rule for one pair -- applied to the pinned form (B-2), at the family level, on J seeds. Nothing of it
is re-stated or changed here.

**The dependence statement (E-312 (2)).** <!-- e312-dependence: begin -->
On each history, D1's antithetic pool and its disjoint pool **share one base arm by construction**, as A1's did
(`scripts/h3a_run.py`'s `a1_history`; Q-233's C2, merged 23e5560): the base arm on the two `DISJOINT`-form seed sets is
computed once; the antithetic pool sets it against its twin, and the disjoint pool sets its first set against its
second. **The two null classes of one history are therefore not independent of each other**, although each pool's
per-seed differences are independent across seed indices and symmetric about zero, so each pool's own exactness
holds. The laxity stop's Bonferroni split (section 11) needs no independence between counts and stays valid; no
statement of this text treats the two classes' counts of one history as independent evidence, and none adds them.
<!-- e312-dependence: end -->

## 10. Power before the pin

- **D3 is the gate** (the note's 4.3, 4.4; H3 section 10): the planted finalist is the best baseline (B-5's `planted`)
  plus a plant, against all four baselines (an intersection-union test), at the family level; **the line has power at
  delta\* when its conjoint MDL over the grid is at most delta\*** at pi\*; every limit's headroom at least
  z_pi sigma_M / sqrt(J) (`three_way_stats.headroom_needed`); the complete-start count at H_g at least its minimum
  (B-7). The do-nothing floor (B-4) is part of the line: a planted design not above it counts as a fail (F-13 l.850-852).
- **The plants** (section 7): P1 linear on the statistic alone (`family_stats.conjoint_mdl_linear`); P2 structural, zero
  edge kept; P3 the race's tilt, zero edge broken on purpose; P4 regime-varying. F-04's value arm (the note's second
  P3) has no declared input and is not run.
- **The full-J check:** the planted finalist at delta\* (P3's tilt) against the best baseline at the full J on S1
  fitted, 5 histories, end to end through the rule, its pass rate printed against 2.5's formula.
- **If the gate fails, the search goes no further** (F-13 section 9): no go row, its k unspent, the record pinned in
  E-115's form; the data question goes to the operator with the result (E-007 (2)).

## 11. The stages and the kill rules

- **The D-probe** (H3-0's form, on H3-D's runner at Topstep's rules through the vendored engine): measures the process
  base and the cost of a lane-trade, the share of R-10 walks and n-bar on S1 fitted and on S2 (H3 section 17: "H4's
  share and n-bar ... are H3-D's text's"); **the lead's row after it re-declares each D slot by size** (the cut rule,
  `three_way_arith.PART_CAP_H`, M first, the power cost stated) before any slot runs. Its seeds: section 15.
- **D1:** a premise failing (section 7's forms; a term out of range; a key-guard refusal) stops the part and goes to
  the failure protocol. **The laxity stop reads only D1's 12 pooled counts:** a count is a laxity when its one-sided
  Clopper-Pearson lower bound at confidence 1 - 0.05 / 12 is above its level, a Bonferroni split across the 12, so that
  when every size is correct the chance of any false stop is at most 0.05; the per-history counts stop nothing. **A
  laxity closes the search** on a recorded calibration (F-13 section 9) and the rule is defective: a new declaration
  follows.
- **D2** decides nothing; its 8 rates are printed beside the verdict with their labels.
- **D3** decides the gate (section 10).
- **A3, the stress, the smaller-J report:** H3-A's, run under this text, deciding nothing; once they are reported, H3
  section 14's "a pass" for H3-A can be read (the audit's N-4).

## 12. Beside, never deciding

H3 section 12's list, plus: the per-history counts; S2's distinct-block count; the shortcut's error in D2 against its
subset (D2's first 5 histories of each class run in full at J); the lag-1 autocorrelations; the power at k = 14 to 20;
the smaller-J report. **Every pool's per-replicate lower limits, estimates and centres are stored** in the part's
output (the audit's N-2), so each count is recomputable from a file.

## 13. The judged block's reads

- **Judged-block reads:** none.

H3-D reads no session of the held-out years in any part.

## 14. What a pass and a fail mean

- **A pass:** D1 shows no laxity at its stop and every premise holds; D3's gate passes on every clause; D2's rates,
  A3's, the stress and the smaller-J report are printed with their labels. The citing search goes to its go row.
- **A fail:** a D1 laxity or premise kill, or a D3 clause failing, closes the citing search with its k unspent, on a
  record pinned in E-115's form, never re-run with another seed; a successor search uses a fresh H3-D part id (F-13
  l.827).
- **The confirmation:** not H3-D's.

## 15. Seeds -- by role, found nowhere else

H3's deciding block (H3 section 15, l.368-371; `extended/three_way_seeds.py`), assigned by H3 to H3-D, drawn by nothing
before this text runs (the note's 6.1); and H3-A's roles for the items deferred here. Each seed draws only its role's
kinds in its role's parts (`three_way_seeds.ROLE_USE`); every key is built by `three_way_keys.seed_key` (fixed length a
kind, nonzero tag, every word below 2^32), never the seed plus an offset.

<!-- h3d-seeds: begin -->
| seed | role (`three_way_seeds`) | what it draws here | parts |
|---|---|---|---|
| 20265875 | `h3d_histories` | S1's fitted histories (`history` kind); S2's block indices (`history` kind) | D1, D2, D3 |
| 20265876 | `h3d_coins` | the coin fields of D1 and D3, every arm; the D-probe's coin fields, in part D1 at history indices from D1's R on, which no D1 history uses (costs only, no rate read) | D1, D3 |
| 20265877 | `h3d2_history_null` | D2's mirror coins (`symmetry`) and its pairs' coin fields | D2 |
| 20265878 | `h3d3_plants` | P3's tilt pools, P4's regime signs; `SMALLER_J_H3D`, the one `plant` key at history 0, plant 0, replicate 0, which no plant draws (D3's plants take plant ids from 1) | D3 |
| 20265874 | `h3a3_history_null` | A3, as H3 declares it (E-295 (b): drawn by nothing until this text) | A3 |
| 20265872 | `h3a_histories` | the stress's history (A1's history 0) | A1 |
| 20265873 | `h3a_coins` | the stress's coin fields, paired with A1's base reading | A1 |
<!-- h3d-seeds: end -->

- **No new seed.** Every seed above was declared at H3's pin (E-279) with its role; this text gives each its H3-D draws
  and adds none. The tests' seed and the spare stay H3's.
- **Build items of the seed module** (section 17): `SMALLER_J_H3D`'s field rule; the D-probe's history indices in D1; D3's
  plant ids from 1.
- **The search** at this text's pin: the lead's fresh seed search over every worktree and ref, recorded in the pin's row
  (H3 section 15's form).

## 16. The run order -- refusals first

1. **Refusals first:** this text pinned and unedited; every blank of section 20 filled by its source and the fill's
   diff read; the citing search pinned (F-13 section 9: the calibration runs after the search's pin); the run lock; a
   clean checkout of a named commit; memory checked.
2. **The runner's identity** (H3 section 16 item 2; the red team's n-1 and n-4 on H3): each baseline's schedule on the
   search years equals its registered **trigger-level** trades; the journey's race step at no cost equals
   `adapter.BinaryDraw`'s on the same uniforms.
3. **Its run on the vendored engine:** H3-D's journeys at Topstep 50K's verified rules reproduce the vendored engine's
   account paths (`vendor/stage2/propedge/campaign/lockstep.py`) on the same uniforms for P-14 and P-16, path for path,
   at tolerance zero (the identities-first rule), before any D part reads a rate.
4. The S1 fit (`h3d_s1_fit`), then the D-probe, then the lead's size row; then D1, D2, D3, A3 and the stress, one heavy
   slot each under the lock, watched to its exit; each output written with its manifest, carrying its seed map, its
   inputs' sha256 and the command line (the audit's N-6).

## 17. The build and its tests

Not built. Before this text's pin (H3's precedent: its build commit named in its head): H3-D's runner (the D parts on
Topstep's rules through the vendored engine), S1's fit, S2's resampler on real bars with the mirror, the plants, the
D-probe, the seed module's three items (section 15), and their tests and mutants; one manifest a history (the audit's
N-5). Its build commit is blank B-9.

## 18. The pin's conditions

- The red team's read and the gatekeeper's approval; every blank filled by its source, the fill's diff read.
- Section 20's questions ruled by the lead.
- The seed search over every worktree recorded in the pin's row.

## 19. Anything chosen after seeing results

*(Empty.)*

## 20. The inputs, their sources and the order (for the lead)

<!-- h3d-inputs: begin -->
| input (H3 l.12-15, then the rulings) | source | earliest point it can be fixed | here |
|---|---|---|---|
| the family level | H3 l.12-13, section 7; next k = 13 (E-279, the audit's N-8) | **H3-D's pin** (the k current then) | k = 13, re-checked at the pin |
| delta\* | W42-R2's output `delta_star` (Q-189; E-299) | **Q-189's application row** (needs H4-C's collection) | blank B-1 |
| J and m | J: `wave42.TEST_SEEDS` (E-283; note l.684; F-13 l.766); m: H3 l.143, note l.788 | **now** (J pinned before H4); m does not arise under 2.2 (a) | fixed |
| n_min | H3 l.148 ("CHARTER 3.9's row"); its value in F-13 l.760 | **F-13's pin** (its section 7) | blank B-6 |
| the gate's quantile and minimum | H3 l.151; their values in F-13 l.762 | **F-13's pin** | blank B-7 |
| S1's fit to the search years and S2's resample | H3 l.14; note l.474-480 | **now** (the procedure); the fitted values at H3-D's run | fixed; values an output |
| the smaller-J rule's H3-D model | H3 l.145; note l.398, l.788 | **now** (the model and key); its inputs at Q-189 | fixed; reads B-1, B-5 |
| the runner's identity and its run on the vendored engine | H3 l.408-411, l.440-441 | **the runner's build** (not begun) | fixed as refusals; build B-9 |
| H3-D's parts' sizes | H3 l.466-467, Appendix A; `docs/plans/scripts/three_way/three_way_arith.py` l.428-431 (proposals) | R now; M and splits **after the D-probe** | R fixed; M re-declared by size |
| the pinned form, limits, floor, sigma | W42-R2's output `form`, `dimensions`, `weights`, `budgets`, `limits`, `null_journeys`, `power` | **Q-189's row** | blanks B-2 to B-5 |
| the plants, the generator, the replicate counts (F-13's need) | F-13 l.36-38, l.816-822 | plants and generator **now**; counts after the D-probe | fixed / re-declared by size |
| the whole-pipeline power | F-13 l.859-865 | **F-13's pin and Q-234's build** | blank B-8 |
| A3 | E-295 (b) | **now**, with B-6 | fixed, reads B-6 |
| the stress | E-295 (c) | **now** | fixed |
| the smaller-J report | E-290 (2); the c2 read's m-11 | **now**; its inputs at Q-189 | fixed, own key |
| N-1 to N-6 | the stop audit; E-310 (2), (3) | **now** | sections 2, 11, 12, 16, 17 |
| the dependence statement | E-312 (2); Q-233's C2 | **now** | section 9 |
| the runner's build commit | H3 head's precedent | **its merge row** | blank B-9 |
<!-- h3d-inputs: end -->

**The questions of order, each with the facts on both sides (none resolved here):**

1. **"Before H4 is read"** (H3 l.11-12). For: H3's head, pinned. Against: H4-B's readings exist (E-290 (7)), the early
   look printed P-14's (E-291), W42-R2's floor followed them (E-296), and CHARTER 3.9's pinning row, which H3's same
   sentence puts first, is W42-R2 applied to H4 (Q-189).
2. **delta\* and the limits come from Q-189**, which needs H4-C's collection (Q-188b, Q-188d). For a pin before Q-189:
   the text could cite output keys. Against: H3 l.12-15 makes every input "that text's", and F-13 pins only after the
   same fill (E-311 (2) (a)).
3. **The family level at the k of H3-D's pin** (H3 l.12-13) against E-204 (a search's k assigned at its held-out row)
   and E-221 O-1 (one joint held-out test across firms, after MFFU's and Lucid's searches): k may move between this pin
   and that row; F-13 l.853-855 makes k = 14 to 20 a lookup.
4. **A circle with F-13.** F-13 pins only after this text is pinned and cited by sha256 (F-13 l.821, l.1035); this text
   needs n_min, the gate's quantile and minimum and the pipeline, which are F-13's section 7 and 9 values, fixed only at
   F-13's pin.
5. **When H3-D runs.** The note's 6.1 (l.779): "before any search pin". F-13 section 9 and template v3 (E-284): after
   the search's pin.
6. **The build and the probe before the pin.** H3 named its build commit at its pin and re-declared slot sizes after
   H3-0 (H3 section 18); F-13 cites "replicate counts" at its pin, but M is final only after the D-probe, which needs the
   runner (not begun).
7. **J's owner.** H3 l.14 ("J and m ... that text's") and the note's 6.1 (l.788: the smaller-J rule "fixes J and m")
   against the note's 4.1 (l.684: J fixed by W42-R1) and F-13 l.766 (J = `wave42.TEST_SEEDS`, 2.2 (a)).
8. **D3's scope.** The note's 4.3 (l.709-713): the best baseline plus a plant against four baselines. F-13 l.859-865:
   the whole selection pipeline simulated, at the survey's counts; no cost for it exists in H3's Appendix A.
9. **One H3-D or one a firm.** H3's parts D1 to D3 have one part id each (`three_way_seeds.PARTS`); delta\*, the limits
   and the form are Topstep's (W42-R2); F-13 l.827 asks for a fresh part id for a successor; MFFU's and Lucid's searches
   join one held-out test (E-221).

## Appendix A. The run plan

The sizes H3's Appendix A lists for H3-D's rows are the design note's proposals (`docs/plans/scripts/three_way/three_way_arith.py`'s `parts`, l.428-431),
priced at assumed costs on the held-out years' weekday bound, "listed for their cost only" (H3 l.466-467). This text
fixes R and arms from them -- D1 R = 20 (10 a history class), 3 arms; D2 R = 200 (100 a class), 2 arms; D3's plants R
= 10, 6 arms; the full-J check R = 5, 2 arms, at M = J under 2.2 (a) (not the note's empirical-Bernstein M) -- each
start the pinned calendar's complete starts at horizon 252 after the purge; **every M and every split is re-declared
by size in the lead's row after the D-probe**, before any slot runs. The plan's printout (`h3_plan.py`'s form,
extended to these rows) is a build item.
