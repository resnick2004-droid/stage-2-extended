# H3-D: the three-way test's deciding calibration for Topstep 50K (D1, D2, D3, and H3-A's deferred A3, stress and smaller-J report), a draft

**Status: a draft (Q-235; E-311 (2) (b)), text 3, re-declared under E-316 after the red team's second read** (text 2
blocked: four blocking findings N-1 to N-4 and twelve minor n-1 to n-12, answered in Appendix D under E-316 (3); the
first read's, in Appendix C, under E-314 (3)). Not pinned. At its pin it is renamed
prereg/H3_three_way_deciding.md (not yet a file), the name H3's text gives it (`prereg/H3_three_way.md` l.11, pinned at
E-279) and the pin grammar reads (`tests/test_declarations_fixed.py`). Its form is H3's (`prereg/H3_three_way.md`,
itself copied from `prereg/TEMPLATE_family.md` and adapted): a calibration of the deciding rule, not a family of
trades, so it **takes no k of its own**, names no cell that judges a design, and reads **no held-out session**.
Nothing here has been built, run or read.

**Why this text exists.** H3's head (l.10-15) declares that H3-D, the deciding calibration, "is declared in its own
later text under its own decision row", and that **every H3-D input** is that text's: the family level, delta\*, J and
m, n_min, the gate's quantile and minimum, S1's fit to the search years and S2's resample, the smaller-J rule's H3-D
model, the runner's identity and its run on the vendored engine, and H3-D's parts' sizes. Rulings since have moved
three of H3-A's items here (E-295 (b), (c); E-290 (2)), and F-13's draft cites this text for its plants, its generator
and its replicate counts (`prereg/DRAFT_F-13_topstep_survey.md` at wt/wt-fs1 cf0de24, l.36-38 and l.816-822).
Section 20 tabulates every input with its source and the point it is fixed, under the lead's rulings on the order.

**The order (the lead's rulings, E-314 (3)(a) to (i)).** **This text pins before Q-189**: every free choice of H3-D is frozen here
before W42-R2's output exists, and H4 enters only through that output, **read by key at run time** (section 7's
run-time reads R-1 to R-7), never typed into this text. It names F-13 by its path and its future pinning row, never by
a hash (R-8, R-9); **F-13 cites this text's sha256**. H3-D runs after F-13's pin and before F-13's go row.

| field | value |
|---|---|
| declaration | H3-D (the heavy queue's H3, E-208), **Topstep 50K's** (one H3-D a firm, E-314 (3)(i); keys of its own in H3's D parts, E-316 (4)): D1, D2, D3; with H3-A's A3, A1's stress and the smaller-J report, deferred here by E-295 (b), (c) and E-290 (2); no family number, no k |
| what it calibrates | the three-way test's deciding rule (CHARTER 3.6 (f), 3.7, 3.8) as H3 declares it (sections 7 and 9 of `prereg/H3_three_way.md`), on the martingale-outcome reading, for F-13 (Topstep 50K) |
| what it reads | the search years only (2020-01-02 to 2023-12-29): their bars (S1's fit, S2's resamples) and the baselines' registered trigger-level schedules; H4 **only through W42-R2's one applied output** (`results/w42_r2_values.csv`, Q-189), by key; of the held-out years, **the session calendar's dates only** (section 4) |
| never read | any bar or outcome of the held-out years (2024-01-02 to 2026-07-16); the confirmation window (NQ from 2026-07-17) |
| the build | H3's build at `4c07026` (H3's head) for the keys, generator, redraw, statistics and seeds, unedited; `extended/h3d_seeds.py` (H3-D's streams and sizes) and `extended/h3d_rules.py` (its deciding rules as arithmetic), built with this text; **H3-D's runner is built, reviewed and merged before the pin** (E-314 (3)(f)): <...> (**blank B-9**, the build commit of H3-D's runner, from its merge row, filled before the pin) |
| seeds | section 15: H3's deciding roles and H3-A's roles for the items deferred here, each use narrowed by `extended/h3d_seeds.py`; no new seed |

No result number is typed here. Every value from a result is a run-time read by key (R-1 to R-9), and the one blank
(B-9) is a commit, filled before the pin.

---

## 0. In plain words (for the operator)

H3-A checked, on made-up histories, that the test which will judge a design does not pass designs that are no better
than the baselines. H3-D does the deciding version of that check on histories built from the search years
(2020-2023), shaped like the held-out years the real test will read, with the real composite, the real size that
matters and Topstep's verified rules, and it measures the test's power: how often a design better by the size that
matters is carried, through the whole search pipeline. **A pass** lets the search (F-13) go to its go row; **a fail**
closes the search with its k unspent, on a recorded calibration (F-13 section 9). Nothing here reads a bar or an
outcome from 2024 onwards.

## 1. Hypothesis: what H3-D tests, its sources, and the sign stated in advance

- **(S) size, on the pinned rule:** on every same-design null (the antithetic twin, the disjoint seed sets) on S1 fitted
  to the search years and on S2, the rule's rejection rate at each feasible level is at most that level (expected: no
  laxity; the family level itself rests on 2.2's theorems, whose premises D1 checks), and a planted lax variant is
  flagged (expected: flagged).
- **(P) power:** at a plant of delta\* the whole line's pass rate is at least pi\* = `family_stats.MDL_POWER` (H3
  section 7) at the family level, on each history class, each deciding line and through the whole selection pipeline;
  a design equal to the best baseline passes every limit together with at least pi\* (E-015's condition); the plant at
  zero passes no more often than the level (expected: unknown before the run -- this is the gate).
- **(H) history luck:** the history null's false-pass rate on each history class, printed with its pair's label (the
  pinned note's 2.7), beside the verdict (CHARTER 3.8 (b)); it decides nothing.

Sources: H3's (its section 1) and the design note `docs/plans/THREE_WAY_TEST_design.md` **at the LF sha256 H3's head
fixes** (`e7d63a6a...`, commit 93e5248; every "pinned note" line number below is that version's): 2.2 to 2.7
(l.338-552), 3.4 (l.604-661), 4.1 to 4.4 (l.675-740) and 6.1 (l.766-784).

## 2. Prior exposure

- **H3-A ran** (E-304, E-309, E-310): A4's report and the A1+A2 laxity stop, on stylised S1 only, no bar. Its stop is
  quoted as "no laxity detected", never as "the size is correct" (the audit's N-3), and **never as "H3-A passed"**: A3,
  the stress and the smaller-J report were deferred to this text (N-4; E-310 (2)). **N-1 is quoted beside the stop
  wherever it is quoted** (E-310 (2), (3)): every A1 premise value nearest the centring line sits in history 10's
  antithetic pool, and P_B's per-set centring there is above the kill line, a check beside only by E-295 (e), ruled
  before any A1 outcome. Q-233's outcome-neutral check of that pool's machinery (merged 23e5560, exploratory; E-312)
  found no defect of the twin, of one code path or of the count, and no shared cause with A2's history 10.
- **H4 has been read in part, before this text.** H4-B's readings exist, held outside the tree (E-290 (7)); P-14's and
  P-15's H4-B merges ran (E-305 (6), E-306); the early look (E-291, exploratory) printed P-14's H4-B readings beside
  it; W42-R2's added floor was set after those figures were seen (E-296, E-299 (2), disclosed). Section 19 records
  who saw what. **No choice of this text reads an H4 number**: every H4-derived input is a run-time read of W42-R2's
  output by key (section 7); H4-C's collection result does not yet exist.
- **The registered baselines** (P-14, P-15, P-16, the naive coin) were chosen by Stage 2 on the whole development
  window (H3 section 2; E-208); they enter here on the search years only.
- **Q-16's real paired nulls** read the held-out years and are not H3-D's nulls (H3 section 2).

## 3. Contract fit and conduct (CHARTER section 4, item by item)

| item | H3-D's answer |
|---|---|
| stops in the stop band, above the cost floor | the baselines' registered brackets and the plants' (section 10); a plant changes a lever or a race probability, never a bracket outside the band |
| at least five minutes from alert to order | every design's latency as registered (the baselines'); a plant keeps its baseline's |
| one position at a time per firm, five minutes flat | overlap refused by the runner (`three_way_journey.Schedule`, H3 section 3) |
| the 15:10 CT flatten, the news windows | the real calendar on S2's resampled sessions (`results/search_calendar.csv`, E-266); on S1 the fitted schedule carries the 15:10 flatten (`three_way_s1.schedule`) and no news exit |
| **conduct tier 1** | no hedging, no opposite positions (overlap refused), no maximum size into news; the copy-against-stagger fixture stays a test fixture only (H3 section 3) |
| the verdict's settings | **0 % payout denial, placement off, Focused Trader Program off** (`wave42.VERDICT`, CHARTER 3.8) on every D part's Topstep rules; the denial ladder beside on its own `enforce` stream; the long-run gate at D-145's 25 % (`three_way_stats.GATE_DENIAL`), 0 % beside (H3 section 7) |
| firm rules only from the verified ledger | Topstep 50K's keys from `vendor/stage2/config/rules.yaml` through the vendored engine (section 16); **P2's lever plants are counterfactual changes to those keys, labelled as no firm's rule** and never loaded as one |
| no automated or API order entry | none: H3-D places no order |

## 4. Data, blocks, the seal and the confirmation window

- **The search years**, 2020-01-02 to 2023-12-29, on the pinned calendar `results/search_calendar.csv` (E-266, its
  manifest's sha256 `dfd75dadb697349eea547fc88c1bb18b50828a2e60ac6496366e0e5f4da9a3ba`): S1's fit and S2's resamples
  read these and nothing later.
- **The held-out structure (B-1).** Every D history, on S1 and on S2 alike, has the held-out test's shape: **N
  sessions**, N = R-6's `test_starts_source.sessions`, and at each dimension's or limit's horizon h the first
  `power.test_starts[h]` sessions (R-6) as the starts of E_h; the runner refuses a dimension or limit horizon
  (`wave42.HORIZONS`) with no key. **The long-run gate's horizon H_g** (`three_way_stats.H_GATE`) is no dimension's and has
  no R-6 key: its starts are, by this declared reading (n-4), the first N - H_g + 1 sessions, the complete starts
  `docs/plans/scripts/three_way/three_way_arith.py`'s `complete_starts` counts, never a refusal. **The (Y) groups**
  give session t the year of the held-out calendar's t-th session: the calendar's **dates only**, from the file and
  sha256 R-6 names (`held_out_read_ledger`, its `file` and `sha256`), as W42-R1 reads it (`wave42.HELD_OUT_LEDGER`, "the held-out
  session calendar's dates only") -- no bar, no outcome; H3-D's one entry for the held-out read ledger. **The regimes
  (R)** split each history's own v(t) at the search years' median v\* (section 7). **No purge** applies to D's starts:
  the pinned note's 3.6 (d) strip (its l.729) guards search-year starts whose windows would reach the held-out block,
  and a synthetic history's windows end inside its own N sessions.
- **The held-out years' bars and outcomes** are read by no part: the runner refuses a plan holding a session from
  2024-01-02 (`three_way_runner.Plan`) and S2's resample refuses one (`three_way_stats.refuse_held_out`).
- **The confirmation window:** NQ from 2026-07-17, never read.
- **Disclosed pre-reads:** section 2 and section 19.

## 5. Supply: the schedules

- **S1 fitted to the search years** (the pinned note's 2.6, l.466-472): `three_way_s1`'s generator at the build commit,
  `n_sessions` = N (section 4), its other parameters set by the fit of section 7. S1 carries **one stream design, the
  best baseline's S1 stand-in** (B-5): its trigger rate and holding law fitted to the best baseline's registered
  trades, its registered bracket rule on S1's volatility, its latency; two i.i.d. streams A and B given the day's
  volatility (D2's stream swap). The three other baselines run on S2 only.
- **S2, block resamples of the search years** (the pinned note's 2.6, l.473-478): the stationary bootstrap
  (`family_stats.stationary_indices`) over the pinned calendar's sessions, N sessions a history, mean block
  `h3d_seeds.D_MEAN_BLOCK` (section 7); every design's own registered triggers run on the resampled sessions' bars. **At a join
  (m-9)** every look-back (the prior session's levels, `trail20_range_pts`, any trailing window) reads the resampled
  sessions before it, never the source's real neighbour; the history's first session reads the source sessions before
  its first block; under D2's mirror a mirrored session's look-backs read the mirrored sessions before it. S2's count
  of distinct source blocks is reported.
- Supply (trades a session and a block) is counted from the schedules alone, before any outcome, and written beside
  each part's rates.

## 6. The side, its persistence and the fill intensity

As H3 section 6: no trade-lift line; the side is the coin's under choice 3, keyed with the start; on the deciding
reading the side moves no outcome.

## 7. Parameters: fixed / searched / dropped

**The run-time reads (E-314 (3)(b)).** W42-R2's one output is `results/w42_r2_values.csv`; the runner refuses unless
Q-189's row exists and cites that file's sha256, and the bytes it reads equal it. Each read below is by key, refused
on a missing key, and recorded in the part's manifest; none is typed here.

<!-- h3d-reads: begin -->
| read | what | W42-R2's output key, or the file |
|---|---|---|
| R-1 | delta\*, the size that matters | `delta_star.value` |
| R-2 | the pinned form, its dimensions, caps and weights | `form`; `dimensions`; `weights`; `budgets.primary` |
| R-3 | the limits and their headroom inputs | `limits.values` (each set limit's `name`, `direction`, `horizon`, `value`, `best`, `baseline_values`, `headroom_z`, `headroom_needed`, `sd_star`); `limits.limits_set`; `limits.h4_seeds` |
| R-4 | the do-nothing floor | `null_journeys.floor.value` |
| R-5 | sigma, the best baseline, the seed check | `power.pair_sigma`; `power.planted` (the string "<name> + delta\*", parsed to the name before " + "; refused unless the name is one of `wave42.BASELINES`); `power.J_needed_within_declared` |
| R-6 | the held-out structure | `test_starts_source.sessions`; `power.test_starts`; `held_out_read_ledger` (its `file` and its `sha256`) |
| R-7 | the search-year start counts | `search_starts` |
| R-8 | F-13's stage counts | prereg/F-13_topstep_survey.md as pinned: its section 6's sizes (the survey's designs, the rounds and their size, the screen's and the deciding size's seed indices and starts, the promotion's count, the candidates' cut) and its survey-spec block's `no_harm` and plateau keys (`min_neighbours`, `min_share`) |
| R-9 | F-13's pinning row and its build commit | the row of `DECISIONS.md` that pins prereg/F-13_topstep_survey.md; the runner refuses unless it exists and the file's LF sha256 equals the row's; **the build commit that row names** for F-13's code, read by key, and the runner refuses unless every F-13 stage module it imports equals that commit's bytes (N-1) |
<!-- h3d-reads: end -->

| parameter | what it is, in a phrase | class | value or source |
|---|---|---|---|
| the family level | the level the deciding rule is calibrated at | fixed at this text's pin | alpha = 0.05 / (k (k + 1)) at **k = 13**, the k current now (CLAUDE.md; E-279; the audit's N-8); **if k moves before H3-D runs, this text is re-declared under a new row at the new k, never adjusted at run time** (H3 l.12-13); D3 prints the power at every k from 14 to 20 beside (F-13 l.853-855's lookup) |
| the feasible levels | where a size is checked by count | fixed | `three_way_h3a.LEVELS` (H3 section 7), the family level counted beside |
| delta\* | the size that matters | run-time read | R-1 |
| the pinned form | the composite or the fallback | run-time read | R-2 |
| the limits | CHARTER 3.8 (a)'s limits in O-5's form | run-time read | R-3 |
| the do-nothing floor | the floor a planted design must exceed | run-time read | R-4 |
| sigma and the best baseline | the per-pair coin-seed spread; the design D1, D2 and D3 are built on | run-time read | R-5 |
| the held-out structure | N, the starts per horizon, the year groups | run-time read | R-6 (section 4) |
| J | seeds of the deciding test | fixed, **H3-D's own** (E-314 (3)(g)) | **`wave42.TEST_SEEDS`** (W42-R1, pinned at E-283 before H4 was read). **A departure from the pinned note's 4.1** (l.682: "J and m set by 2.5's formulas so that power at delta\* reaches pi\*"), justified by E-283: J is fixed before any output; **if 2.5's formulas need more seeds, the gate fails**, decided by R-5's `power.J_needed_within_declared` false. **A second departure** (n-3): the pinned note's 6.1 (l.781) has H3-D apply 2.2 (b)'s smaller-J rule and "fix J and m"; here J is fixed above and m does not arise, so the rule fixes nothing |
| m and the deciding bound | seeds per set; which bound decides | fixed by the form | **2.2 (a)** (McDiarmid's bounded differences over every start-seed term) when every dimension of R-2 is admitted (H3 section 9; F-13 l.766's mapping, r_d = hi_d - lo_d); **m does not arise** under 2.2 (a). A form holding a dimension 2.2 (a) does not admit is refused by the search (F-13 l.766), so 2.2 (b) and its smaller-J rule are not reached |
| J' | D1's seed-set size for its size counts (B-3) | fixed | **`h3d_seeds.J_PRIME`** = `three_way_h3a.J_PRIME` (H3-A's precedent; the pinned note's 2.6 item 2, l.487: "floor(M / J') disjoint groups of a declared J'") |
| the smaller-J rule's H3-D model | the power model that would choose 2.2 (b)'s bound and m | fixed | the normal model at sigma (R-5) and delta\* (R-1), on `three_way_stats.SMALLER_J_GRID` with `SMALLER_J_DRAWS` (H3 section 7), its rng the one key `smaller-J (H3-D)` (section 15), **applied only if 2.2 (b) were reached** (it is not, above); a tie to the empirical-Bernstein bound (H3 section 7) |
| the smaller-J report (deferred, E-290 (2)) | both 2.2 (b) bounds' J at declared values | fixed | **2 J values** (the empirical-Bernstein bound's, then the betting bound's, in that order) at R-2's form, R-1 and R-5, from **one generator made once from the key `smaller-J (H3-D)` and threaded in that order** (H3's rt 8), beside, applied to nothing. **A departure from H3 l.145** (m-6): H3-A's report was "the normal model at each pool's own sd" on H3-A's two toy pools; those pools' per-seed values were never stored (the audit's N-2) and re-running A1 for them would be a new read, so the four toy values are not reported. **Its key is never H3-A's `SMALLER_J_REPORT`**, whose first draws a build test read (`tests/test_three_way_keys.py` l.324-325; the c2 read's m-11; printed nothing) |
| n_min | (Y)'s and (R)'s group minimum | fixed, **H3-D's own** (E-314 (3)(d)) | **n_min = 21** complete starts (a month of starts): the pinned note's 3.4 proposal (l.614-618), the choice with the smaller stated size at every h\*, fixed by calendar arithmetic only. H3 l.148 puts its value in CHARTER 3.9's row; **E-314 (3)(d) moves it here**, and F-13's pinning row (CHARTER 3.9's) cites this text for it (n-2) |
| the gate's quantile and minimum | D-145's long-run gate at H_g | fixed, **H3-D's own** (E-314 (3)(d)) | the quantile **0.05** over coin seeds (D-145's one-sided 95 % form; O-6 (a); the pinned note's 4.4, l.723-727); the minimum **21** complete starts at H_g (n_min's calendar rule); H_g = `three_way_stats.H_GATE`. **The complete-start count is a calendar fact** (m-4): it is counted on R-6's held-out structure (N - H_g + 1) and refuses the run below the minimum; it cannot fail on a calendar that meets it, and it is read before any outcome. H3 l.151 puts the quantile's value in CHARTER 3.9's row; E-314 (3)(d) moves both here, F-13's pinning row citing this text (n-2) |
| S1's fit | S1's parameters from the search years | fixed procedure; values an output | each `S1Params` field by its estimator on the search years only: `n_sessions` = N (section 4); the volatility v(t) the session's `trail20_range_pts` (RD-04's unit, F-13 l.760) on bars closed before the session; `vol_mean`, `phi`, `vol_sd` the mean, lag-1 coefficient and innovation sd of log v by least squares; `regime_amp`, `regime_switch` from the two-state split of log v at its search-year median v\*: half the difference of the two states' means, and the share of sessions whose state differs from the previous one; `rate`, `rate_beta` the Poisson regression of the best baseline's (R-5) registered trigger count a session on log v; `hold_mean`, `hold_stop` the least-squares fit of its registered trades' holding minutes on stop over volatility; `time_limit` its registered max hold capped at the 15:10 flatten. **H4 is read only through W42-R2's output** (R-5's name; m-3), and no P&L column is read. **The fitted values are an output** (`h3d_s1_fit`, written with its manifest from a clean run, before D1 starts), never typed |
| S2's resample | block resamples of the search years | fixed | `family_stats.stationary_indices`, **N** sessions a history, mean block **`h3d_seeds.D_MEAN_BLOCK` = 252 sessions** (h\*, the pinned note's 2.6), over the pinned calendar's sessions, its joins as section 5; for D2 each block mirrored about its sessions' opens with probability one half by a `symmetry` draw (the pinned note's 2.7); refused on any held-out date |
| the designs and arms (B-5) | which designs each part runs | fixed | **section 8's arm lists**: D1 on the best baseline (R-5); D2's pairs; D3's arms per class |
| the runner's identity and its run on the vendored engine | that H3-D's journeys are the engine's | fixed, a refusal | section 16 items 2 and 3 |
| H3-D's parts' sizes | histories, arms, seeds, floors | fixed | `extended/h3d_seeds.py`'s constants (Appendix A); **the D-probe may only split a slot, never cut a size below its floor** (E-314 (3)(f)); a part whose split slots cannot fit the cap fails the gate (section 11) |
| the plants' grid | the sizes D3 plants, beside | fixed | `h3d_seeds.SIZE_MULTIPLES` = (0.0, 0.5, 0.75, 1.0, 1.5, 2.0) times delta\*, for P1 and P3 (beside: the deciding rate is at delta\* itself, section 10); the 0 point is the size control |
| P2's levers | structural plants, beside | fixed | H3-A's `P2_LEVERS`' three changes (a fee a fifth lower, a payout lag of one, the activation fee halved), applied to Topstep 50K's keys as counterfactuals (section 3), each at its own true delta from its pool (the pinned note's 4.2) |
| P3's tilt | the race's win probability raised by epsilon | fixed rule; epsilons an output | for each size of the grid, **per history**, the epsilon whose true delta on that history's pool equals the size, found by bisection on **one pool for every bisection step** (common random numbers, so the search is monotone) of `h3d_seeds.P3_POOL_SETS` times J seeds under the `P3 pool` coin use (section 15), within a tolerance of one hundredth of delta\*; the epsilons written with their pool's manifest before D3 reads a pass |
| P4's regime plant | delta_t = delta\* (1 + a rho_t), at delta\* | fixed | a over H3-A's `P4_A`, rho_t a slow sign switching at H3-A's `P4_SWITCH` (the pinned note's 4.2, l.697), the sign path of a history its `P4 regime signs` plant key |
| the lax control (B-3) | a declared defective variant the stop must flag | fixed | on D1's stored per-replicate values: rejection when the replicate's estimate exceeds z at `h3d_seeds.LAX_FACTOR` times the level times its per-seed sd over the square root of J' (a normal interval at ten times the level); **deciding at the levels where Appendix A prints its flag probability at least 0.99** (0.05 and 0.01), beside at 0.001 |
| A3 (deferred, E-295 (b)) | the history null on S1's stylised pair | fixed | H3-A's A3 as declared (H3 sections 8, 11; Appendix C's `A3_PAIR`, `A3_HISTORIES`, `SHORTCUT_HISTORIES`), at **J** (above) and the time conditions (Y), (R), (H) with n_min (above), under A3's own role (section 15) |
| the stress (deferred, E-295 (c)) | +1 and +2 ticks, 10 % missed | fixed | H3 section 8's 15 runs (`three_way_runner.stress_cells`) on A1's history 0 at A1's `SEEDS` seed indices, every start, under H3-A's roles in part A1, paired with A1's base reading; beside, deciding nothing (section 19 records when this was chosen) |
| D1's premise forms | the kills of a pool | fixed | H3-A's (E-295 (d), (e)) carried: the twin's sign test at `CENTRING_Z`, beside the bit-for-bit twin check; the per-set centring deciding where R-2 clips (a composite), beside for an unclipped share (the fallback); a lag-1 autocorrelation of each per-seed pool beside (the c2 read's (d) remedy) (section 19) |
| the dependence of D1's two null classes | one history's antithetic and disjoint pools share draws | fixed, stated, a build rule | section 9 |

## 8. The cells and the count

Every family is a product and a number, from the inputs of section 7 and Appendix A; none is dropped after a look.
H3-D takes no k.

**The arms (B-5), every one listed.**
- **D1**, on the best baseline (R-5; on S1 its S1 stand-in): 3 arms -- the base on the first half of D1's seeds, the
  base on the second half, and the base's antithetic twin.
- **D2**: on S1, the pair **"stylised: the best baseline's S1 stand-in, stream A against stream B"**; on S2, the pair
  **"the best baseline, plain against mirrored"**, labelled **"degenerate"** on a history where the best baseline reads
  no price level (its pair then differs on no outcome); 2 arms a class.
- **D3 on S1**: 13 arms -- the S1 stand-in (the baseline); the equal design (the stand-in on E-015's seeds); P3 at the
  5 nonzero grid sizes; P4 at delta\* for each of the 3 values of a; P2's 3 levers.
- **D3 on S2**: 16 arms -- the four baselines; the equal design (the best baseline on E-015's seeds); P3 at the 5
  nonzero grid sizes; P4 at delta\* for each of the 3 values of a; P2's 3 levers. P1 has no arm: it follows H3's P1 row
  (n-5) -- linear on the equal design's terms only where R-2's form is unclipped (`three_way_stats.LINEAR_PLANT_BOUNDS`),
  otherwise the plant run through the bound (`three_way_stats.planted_rates`).

**The counts.**
- **D1, the size checks -- the laxity stop reads only these:** 2 null classes (the antithetic twin, the disjoint sets)
  x 2 history classes (S1 fitted, S2) x 1 form (R-2) x 1 bound (2.2 (a)) x 3 feasible levels = **12 pooled counts**,
  each pooled over its class's 10 histories at J' (n per count in Appendix A, at least `D1_N_MIN`); beside, the
  per-history counts 12 x 10 = **120**, and the rejections at the family level counted and printed (the pinned note's
  2.6 item 3). **The lax controls:** 2 null classes x 2 history classes x 2 deciding levels = **8 controls**, and 2 x 2
  x 1 = **4** beside at 0.001.
- **D2, the history null, reported:** 2 history classes x 1 pair label each x 1 form x 4 levels (the 3 feasible and
  the family level) = **8 rates**, each over its class's 100 histories, the shortcut's error on its first 5 histories
  of each class run in full at J -- the shortcut's pool and the full-J run in disjoint seed ranges (`D2 pool` and `D2
  full-J` streams, n-11).
- **D3, the power gate -- deciding:** the power lines at delta\*, 5 lines (P1, P3, and P4 at each of 3 values of a) x 2
  history classes = 10, and the whole pipeline, 1: 10 + 1 = **11 power lines**, each over `D3_R_CLASS` histories of one
  seed set of J each (the pipeline over `PIPE_R` worlds) -- **the history is the replicate** (N-2); E-015's equal
  design passing every limit, 1 x 2 history classes = **2 point-estimate clauses**; 11 + 2 = **13 deciding rates**; the size controls, 1 x 2 history classes = **2**;
  the full-J check, **1**; the limit consistency, one a limit set (R-3's `limits_set`); the complete-start count,
  **1**; the seed check (R-5), **1**.
- **D3 beside, deciding nothing:** P2, 3 levers x 2 history classes = **6 rates**; the grid, 2 lines x 6 sizes x 2
  history classes = **24 rates**; the monotone MDLs, 2 lines x 2 history classes = **4**; the 13 deciding rates at each
  k from 14 to 20, 7 x 13 = **91 lookups**.
- **H3-A's deferred items, counted here:** A3, 1 stylised pair x 2 placeholder composites x 3 feasible levels = **6
  rates** (H3 section 8); the stress, 3 arms x 5 schedules = **15 runs**; the smaller-J report, 2 bounds x 1 form =
  **2 J values**.
- The program's honesty sentence, as H3 section 8: H3-D adds no read of the held-out years' bars or outcomes.

## 9. The deciding rule H3-D calibrates

The rule is H3's section 9 exactly -- the reading, the coin field, 2.2 (a) copied between its markers, 2.2 (b), the
time legs and the rule for one pair -- applied to the pinned form (R-2), at the family level, on J seeds, at the
held-out structure (section 4). Nothing of it is re-stated or changed here.

**The dependence statement (E-312 (2)).** <!-- e312-dependence: begin -->
On each history, D1's antithetic pool and its disjoint pool **share one base arm by construction**, as A1's did
(`scripts/h3a_run.py`'s `a1_history`, l.860-866; Q-233's C2, merged 23e5560): the base arm on the two halves of D1's
seeds is computed once; the antithetic pool sets it against its twin, and the disjoint pool sets its first half
against its second. **The two null classes of one history are therefore treated as dependent: never a product of
their probabilities, never two agreeing classes quoted as two independent confirmations** (E-312 (2)). Each pool's own
exactness holds (each pool's per-seed differences are independent across seed indices and symmetric about zero), and
the laxity stop's Bonferroni split (section 11) is a union bound, valid under any dependence between counts. **A build
rule of D1's runner (m-7):** the base arm is computed once a history and fed to both pools, and a build test asserts
that the disjoint pool's keys are the antithetic pool's base keys and the twin reads their complements.
<!-- e312-dependence: end -->

## 10. Power before the pin

- **D3 is the gate** (the pinned note's 4.3, 4.4, l.703-740; H3 section 10). The planted finalist is the best baseline
  (R-5) plus a plant, against every baseline its class carries (on S2 all four: an intersection-union test; on S1 the
  stand-in), at the family level, at the held-out structure.
- **The deciding set (B-2; E-316 (3)(a), (b)):** every one of P1, P3 and P4 at each value of a, **on S1 fitted and on
  S2 separately**, its pass rate **at delta\* itself**, and the whole pipeline: **11 power lines**. **The history is the
  replicate** (N-2): a line's n counts `D3_R_CLASS` histories of its class, each read on one seed set of J, and the
  pipeline's counts `PIPE_R` worlds; for the history law the pass indicators are then i.i.d. Bernoulli at the power
  averaged over histories, which is what the held-out test, one history drawn from that law, will have, so the bound
  is exact whatever the spread of power between histories. **Each power line passes when the one-sided Clopper-Pearson
  lower bound of its rate at 0.95 is at least pi\*, with no split** (`h3d_rules.power_line_passes`): the gate passes
  only when every line passes, so a false gate pass needs some line below pi\* to clear its own bound, which happens
  with probability at most 0.05 -- the intersection-union principle CHARTER 3.8 (b) applies to the baselines.
  **E-015's equal design** on each class is decided **at its point estimate** -- its joint-limit pass rate at least pi\*
  (`h3d_rules.e015_passes`) -- the one-sided bound printed beside, never deciding (F-13 cf0de24 l.865-866; CHARTER 2,
  O-5): a rule that an equal design at the limit's own rate fails by construction would be E-015's forbidden
  strictness. **The effective power demanded, beside pi\***: a line passes with probability one half and four fifths at
  the true powers Appendix A prints, both above pi\*; **the gate's joint pass probability** at declared true powers (pi\*,
  Appendix A's four-fifths point and above) and its **total false-fail budget** when every clause is right are printed
  there too, as arithmetic. **P2 is beside**, and so is the grid: its monotone MDL is the smallest grid size at and
  above which every grid rate reaches pi\*. **The planted control** (N-2): a line whose power varies by history with
  its average below pi\* (`h3d_rules.CONTROL_LAW`) passes the rule with at most the declared probability 0.05, as
  Appendix A prints, where the same line read as 20 seed sets on each of 10 pooled histories passes more often.
  **D3's histories a class are a searched size (E-316 (3)(f), as amended):** the strictness is simulation noise, so the
  noise is cut and the safeguard kept -- each line is still decided by its one-sided lower bound at 0.95, never
  loosened. **The size is set by the joint pass, not by one line:** `D3_R_CLASS` is the least size, from the floor
  `D3_N_MIN` up, at which **all 11 power lines pass together with probability at least 0.8 when every line's true
  power is pi\* + 0.03**, holding at every larger size to twice it (a line's pass probability is not monotone in n, by
  the count's discreteness) -- `h3d_rules.least_histories`, exact arithmetic from declared constants. Sized by one line
  instead, the 11 lines would pass together only rarely on tests powered at that margin (the per-line sizing of text
  3's first form, withdrawn by E-316 (3)(f) as amended). **The lines are taken as independent**, their joint pass the product of
  their pass probabilities; **that is the conservative case for lines that rise together**: each line's pass is an
  increasing event of the coin fields and histories, and increasing events of independent coordinates are positively
  correlated (Harris's inequality; the FKG inequality on a product measure), so their joint probability is at least
  the product. **The fallback, declared now:** if the D-probe prices the 0.03 size beyond the lead's budget
  `D3_BUDGET_HOURS`, margin 0.05 is read by the same rule (`D3_R_CLASS_FALLBACK`; each class's first that many
  histories of its range), **chosen by price alone, before any D3 outcome**; if that one is priced beyond the budget
  too, the probe reports and the lead rules under a new row before D3 runs; **the rule is never loosened to fit**.
  Appendix A prints, at both margins, the size, a line's pass probability there, the joint pass at pi\* + margin and at
  pi\*, and the cost formula the D-probe fills.
  **The pipeline's worlds are sized by the joint rule, not by the reduced form's threshold:** the pipeline is one of
  the 11 power lines, so its worlds take the same size -- sized by its own line alone it would pass with only the
  per-line probability, and the joint pass of the 11 could not reach 0.8; **n-9's threshold decides only the
  pipeline's form** (journey or reduced) by its projected hours, never its size, and the reduced form, being cheap,
  carries the size with no further cost question.
  **Why 11 lines where text 2 had 13:** text 2 decided E-015's two clauses by the same lower bound as the power lines;
  text 3 decides them at their point estimate (E-316 (3)(a)), so they are clauses of the gate but not power lines --
  11 power lines and 2 point-estimate clauses, 13 deciding rates as before.
  **D1's pooling** over seed sets and histories stays (E-316 (3)(b)): when the rule is conditionally valid on every
  history, each history's rejection probability is at most the level, so D1's pooled count is stochastically below
  Binomial(n, level) and its stop's bound holds; D3's power rates have no such dominance, hence their replicate.
- **The size control (B-3):** the plant at zero, the equal design read through the whole pass line against the best
  baseline, on each class; a laxity when its one-sided lower bound at 1 - 0.05 / 2 exceeds alpha; a laxity fails the
  gate.
- **The limit clause (B-4):** for each limit R-3 sets, the runner recomputes **W42-R2's headroom**
  (`wave42_r2.headroom` at the limit's `baseline_values` of its `best`, `sd_star`, R-7's search starts and R-6's test
  starts at its horizon, J, `limits.h4_seeds` and its `headroom_z`) and requires it equal to the output's
  `headroom_needed` and the limit's `value` at or beyond it -- a consistency of the copy, refusing; **the deciding
  reading is E-015's condition simulated**: the equal design passes every limit together, in O-5's form, on each
  class, at its point estimate (above). `three_way_stats.headroom_needed`, the single-noise form E-296 replaced, is not used.
- **The do-nothing floor** (R-4) is part of the line: a planted design not above it counts as a fail (F-13 l.850-852).
- **The full-J check, deciding (B-2):** P3 at delta\* against the stand-in on S1 fitted, over `FULLJ_R` histories of one
  seed set of J each (the history the replicate, N-2; at least `FULLJ_N_MIN`); it holds when 2.5's normal-form power at
  **R-5's `power.pair_sigma` entry of the best baseline** (each entry capped at one by W42-R1, n-6) lies inside the
  observed rate's two-sided Clopper-Pearson interval at 99 %; outside, the gate fails. **It tests 2.5's formula and S1's
  fidelity to the best baseline together** (n-6): the observed rate is the S1 stand-in's, the formula's sigma H4's.
- **The seed check:** R-5's `power.J_needed_within_declared` false fails the gate (2.5's formulas need more seeds than
  J).
- **The whole-pipeline power (B-6), its structure declared now.** On each of `PIPE_R` S2 worlds: **the competitors** --
  F-13's declared count of survey and round cells (R-8) -- are the best baseline read on disjoint seed sets, so each is
  equal to it in expectation exactly; **the planted design** is the best baseline plus P3's tilt at delta\*; **its
  plateau neighbours** (R-8's `min_neighbours`) are planted with it, equal to it in expectation (F-13 l.859-865); **the
  stages** are F-13's search-year stages run by **F-13's code at the build commit its pinning row names** (R-9), the
  runner refusing other bytes (the screen at its size with its floors, the promotion, the deciding size, the
  candidates' cut, the point-estimate keep rule, the plateau), then the held-out pass line at J; **the outcome of a
  world** is whether the planted design is carried; **the deciding rule** is the power-line rule above, its n the
  worlds. **The power is reported per stage and in all** (F-13 cf0de24 l.864; n-10).
- **The pipeline's layout (N-1; E-316 (3)(c); `h3d_seeds`, printed in Appendix A).**
  - **Two histories a world, from distinct keys:** world w's search-shaped history (the search calendar's shape) at
    history word `PIPE_SEARCH_HIST[0]` + w and its held-out-shaped history (section 4's structure) at
    `PIPE_HELD_HIST[0]` + w, each an independent S2 resample from its own `history` key -- never one a prefix of the
    other.
  - **The embargo:** the two are separate synthetic histories, so no window of the pass line reads a session the
    stages read, and the 504-session strip a contiguous history would need does not arise. They may resample the same
    source sessions of the search years; **a known approximation, stated beside the pipeline's rate**: shared source
    blocks can carry the selection's history luck into the pass line and overstate the pipeline's power; the share of
    shared source sessions a world is printed beside.
  - **The coins:** every search-stage coin at seed index c x `PIPE_STRIDE` + i, c the cell and i F-13's own index
    (R-8; the runner refusing an index at or above `PIPE_STRIDE` or a cell count at or above `PIPE_CELLS_MAX`), in the
    stream `pipeline search coin` on the search-shaped history's word; **the pass line's J seeds in the stream
    `pipeline pass line coin`, a seed range disjoint from every search-stage coin** and on the held-out-shaped history's
    word.
  - **The reduced form's normal draws** are the declared stream `pipeline reduced-form normals` (`h3d3_plants`, plant
    `PIPE_NORMAL_PLANT`, history = the world's search-shaped word, replicate = the draw's index).
  - **The reduced form, declared now, and its threshold (n-9):** it replaces the journey form **when the D-probe projects
    the journey form above `PIPE_JOURNEY_MAX_HOURS` hours of the machine at two workers** -- the stages then fed
    parametric readings: each competitor's screen and deciding composite and each limit drawn from the normal law at
    the best baseline's own mean and per-unit sd measured on that world's search-shaped history at each size, the
    planted design and its neighbours shifted by delta\*, the pass line at D3's S2 P3 rate. The switch is read from the
    D-probe's cost projection alone, before any pipeline outcome, recorded in the lead's split row; the pipeline is
    never dropped.
  - **An assumption that carries the result (n-10), stated beside the pipeline's rate:** every competitor is the best
    baseline on other seeds, so it carries the best baseline's sd and history response; real survey cells with fewer
    trades are noisier, and noisier competitors win more selections by luck, so the pipeline's power here is an upper
    reading for such cells.
- **If the gate fails, the search goes no further** (F-13 section 9): no go row, its k unspent, the record pinned in
  E-115's form; the data question goes to the operator with the result (E-007 (2)). **D3's power is the first
  finalist's in the joint test's fixed order** (m-10; the pinned note's section 5, l.741); a later finalist's is conditional on every
  earlier one passing.

## 11. The stages and the kill rules

- **The D-probe** (H3-0's form, on H3-D's runner at Topstep's rules through the vendored engine, under its own seed
  uses, section 15; **it writes no outcome column**, m-8): measures the process base and the cost of a lane-trade, the
  share of R-10 walks and n-bar on S1 fitted and on S2 (H3 section 17: "H4's share and n-bar ... are H3-D's text's");
  **the lead's row after it splits each D slot** to fit the cap (`three_way_arith.PART_CAP_H`) and records the
  pipeline's form by the threshold of section 10, and **D3's priced hours against `D3_BUDGET_HOURS`** (the 0.03 size
  above it falls to the 0.05 size by price alone; that one above it: a report, and the lead's new row before D3 runs,
  E-316 (3)(f)); it never cuts a size below its floor, and a part one of whose
  indivisible slots cannot fit the cap fails the gate.
- **D1:** a premise failing (section 7's forms; a term out of range; a key-guard refusal; an `h3d_seeds.check`
  refusal) stops the part and goes to the failure protocol. **The laxity stop reads only D1's 12 pooled counts:** a
  count is a laxity when its one-sided Clopper-Pearson lower bound at confidence 1 - 0.05 / 12 is above its level, a
  Bonferroni split across the 12, so that when every size is correct the chance of any false stop is at most 0.05; the
  per-history counts stop nothing. **A lax control not flagged at a deciding level fails D1's premises.** A laxity or a
  failed premise **closes the search** on a recorded calibration (F-13 section 9) and the rule is defective: a new
  declaration follows.
- **D2** decides nothing; its 8 rates are printed beside the verdict with their labels.
- **D3** decides the gate (section 10): it passes only when every one of its deciding clauses holds.
- **A3, the stress, the smaller-J report:** H3-A's, run under this text, deciding nothing; once they are reported, H3
  section 14's "a pass" for H3-A can be read (the audit's N-4).

## 12. Beside, never deciding

H3 section 12's list, plus: the per-history counts; S2's distinct-block count; the shortcut's error in D2; the lag-1
autocorrelations; the lax controls at 0.001; P2's rates; the grid and its monotone MDLs; the power at k = 14 to 20; the
smaller-J report. **Every pool's per-replicate estimates, bound widths, per-seed sds and centres are stored** in the
part's output (the audit's N-2), so each count, and the lax control, is recomputable from a file.

## 13. The judged block's reads

- **Judged-block reads:** none.

H3-D reads no bar and no outcome of the held-out years in any part; its one held-out read is the calendar's dates
(section 4).

## 14. What a pass and a fail mean

- **A pass:** D1 shows no laxity at its stop, its lax controls are flagged and every premise holds; every deciding
  clause of D3 holds; D2's rates, A3's, the stress and the smaller-J report are printed with their labels. F-13 goes
  to its go row.
- **A fail:** a D1 laxity, an unflagged control or a premise kill, or a D3 clause failing, closes F-13 with its k
  unspent, on a record pinned in E-115's form, never re-run with another seed; a successor search takes a new H3-D
  text with its own seed uses (F-13 l.827; section 15).
- **The confirmation:** not H3-D's.

## 15. Seeds -- by role, found nowhere else

H3's deciding block (H3 section 15, l.368-371; `extended/three_way_seeds.py`), assigned by H3 to H3-D, drawn by nothing
before this text runs (the pinned note's 6.1); and H3-A's roles for the items deferred here. **The seeds, roles, part
ids and key kinds are `three_way_seeds`' and are not edited** (E-313: H3's build files are frozen).
**`extended/h3d_seeds.py`** (B-7) imports them unchanged (`seed(role)` is `three_way_seeds.issue(role)`) and declares
every H3-D **stream** -- its name, a role, a kind, a part and a half-open range for each field it fixes -- no two of one
(role, kind, part) overlapping (`h3d_seeds.validate`, refused at import). **A key is bound to the stream that draws it**
(N-4; E-316 (3)(d)): H3-D's runner names the stream for every key and calls `h3d_seeds.check(stream, role, kind, part,
fields)` before any draw, beside `three_way_seeds.check_use`; it refuses a key outside that stream's own ranges, even
one inside another stream's (P3's bisection pool keyed in D3's arm range refuses, a test's planted control). Each stream
is one use and each use one stream (`h3d_seeds.STREAMS`). Appendix A prints every stream.

<!-- h3d-seeds: begin -->
| seed (its value H3's, section 15) | role (`three_way_seeds`) | what it draws here (`h3d_seeds.USES`) | parts |
|---|---|---|---|
| H3's `h3d_histories` seed | `h3d_histories` | S1's fitted histories and S2's block indices (`history` kind) of D1, D2, D3, the D-probe, the full-J check and the pipeline's worlds | D1, D2, D3 |
| H3's `h3d_coins` seed | `h3d_coins` | the coin and `enforce` fields of D1, D3's arms, E-015's equal design, the full-J check, P3's pools, the pipeline's search stages and its pass line (disjoint streams), and the D-probe | D1, D3 |
| H3's `h3d2_history_null` seed | `h3d2_history_null` | D2's coin and `enforce` fields, and S2's mirror (`symmetry`) | D2 |
| H3's `h3d3_plants` seed | `h3d3_plants` | P4's regime signs (plant 1); the smaller-J key (history 0, plant 0, replicate 0), which no plant draws; the pipeline's reduced-form normals (plant 2) | D3 |
| H3's `h3a3_history_null` seed | `h3a3_history_null` | A3, as H3 declares it (E-295 (b): drawn by nothing until this text) | A3 |
| H3's `h3a_histories` seed | `h3a_histories` | the stress's history (A1's history 0) | A1 |
| H3's `h3a_coins` seed | `h3a_coins` | the stress's coin fields, paired with A1's base reading | A1 |
<!-- h3d-seeds: end -->

- **No new seed, role or part id.** Every seed above was declared at H3's pin (E-279) with its role; **this text writes
  no seed value** (the guard's declared uses are H3's text and its seed module), and the runner takes each seed from
  `three_way_seeds.issue(role)` alone. **D1, D2 and D3
  are Topstep's H3-D's alone** (m-10): another firm's H3-D takes a new block in a module of its own, never these parts.
- **P3's pools (B-7):** role `h3d_coins`, part D3, the pool of D3 history r keyed at coin history word
  `P3_POOL_BASE` + r (it shares history r's schedule and none of its coin keys), seed indices from 0 to
  `P3_POOL_SETS` times J, one pool for every bisection step.
- **The D-probe (m-8):** `h3d_histories` and `h3d_coins` in D1 at history indices from D1's own on (`D1_PROBE`).
- **Disjoint from F-13's block (n-7):** `h3d_seeds.block_collisions` reads F-13's `extended/survey_seeds.BLOCK` against
  H3's and H4's blocks; **a run-time refusal** (`h3d_seeds.refuse_unless_f13_disjoint`, section 16: F-13's module must
  exist, as H3-D runs after F-13's pin, and share no seed), and a test with a planted control (a block holding one of
  H3's seeds is flagged). The test **skips until F-13's module lands on master**, saying so; the refusal does not.
- **The search** at this text's pin: the lead's fresh seed search over every worktree and ref, recorded in the pin's row
  (H3 section 15's form).

## 16. The run order -- refusals first

1. **Refusals first:** this text pinned and unedited; B-9 filled before the pin; Q-189's row present and W42-R2's
   output's sha256 equal to it (R-1 to R-7); F-13's pinning row present, its file's LF sha256 equal to it and F-13's
   stage code equal to the build commit it names (R-8, R-9); F-13's go row absent; F-13's seed block disjoint
   (`h3d_seeds.refuse_unless_f13_disjoint`); every key inside its stream (`h3d_seeds.check`); the run lock; a clean checkout of a named commit; memory checked.
2. **The runner's identity** (H3 section 16 item 2; the red team's n-1 and n-4 on H3): each baseline's schedule on the
   search years equals its registered **trigger-level** trades; the journey's race step at no cost equals
   `adapter.BinaryDraw`'s on the same uniforms.
3. **Its run on the vendored engine:** H3-D's journeys at Topstep 50K's verified rules reproduce the vendored engine's
   account paths (`vendor/stage2/propedge/campaign/lockstep.py`) on the same uniforms for P-14 and P-16, path for path,
   at tolerance zero (the identities-first rule), before any D part reads a rate.
4. The S1 fit (`h3d_s1_fit`), then the D-probe, then the lead's split row; then D1, D2, D3, A3 and the stress, one heavy
   slot each under the lock, watched to its exit; each output written with its manifest, carrying its seed map, its
   inputs' sha256 and the command line (the audit's N-6).

## 17. The build and its tests

Built before this text's pin (E-314 (3)(f); H3's precedent: its build commit named in its head), reviewed and merged:
H3-D's runner (the D parts on Topstep's rules through the vendored engine, the run-time reads R-1 to R-9 and their
refusals), S1's fit, S2's resampler on real bars with its joins and the mirror, the plants and P3's bisection, the
pipeline simulation in both forms, the D-probe, the lax control, the stored per-replicate values, and their tests and
mutants; one manifest a history (the audit's N-5); D1's shared base arm as a build rule with its test (section 9).
**Built with this text:** `extended/h3d_seeds.py` (the streams), `extended/h3d_rules.py` (the deciding rules as
arithmetic) and `docs/plans/scripts/three_way/h3d_plan.py`, with `tests/test_h3d_draft.py`; **no edit outside them**
(n-8): the seed-block guard (`tests/test_three_way_design.py`'s `DECLARED_USES`) is left as master holds it, so this
text **writes no seed value** -- section 15 names each seed by its role, its value written only where H3 declared it
(H3 section 15, `extended/three_way_seeds.py`). The runner's build commit is blank B-9.

## 18. The pin's conditions

- The red team's reads and the gatekeeper's approval; B-9 filled and its diff read.
- The seed search over every worktree recorded in the pin's row.
- Before Q-189's output exists (E-314 (3)(b)).

## 19. Anything chosen after seeing results

What existed and who had seen it when this text was written (E-314 (3)(a); the red team's m-2):
- **H4:** H4-B's readings (E-290 (7)), P-14's and P-15's merges (E-305 (6), E-306) and the early look's page with
  P-14's H4-B readings beside it (E-291) were on disk and had been read by the lead and other workers (E-296 records
  that W42-R2's floor followed P-14's figures). **This text's drafter opened none of them**: its H4-dependent inputs are
  run-time reads by key. The choices made while they existed, by a drafter who had not seen them: `SIZE_MULTIPLES`,
  S1's estimators, the arm lists, every size in `h3d_seeds`.
- **H3-A:** the drafter had read the stop audit (A1's and A2's per-history counts, every premise's |z|, N-1) before
  choosing **the stress's history (A1's history 0)** and **carrying E-295 (e)'s per-set centring rule into D1**; both
  are labelled here as chosen after those H3-A outcomes. Neither is an H3-D outcome; no H3-D outcome exists.
- **Text 3's new choices** (D3's joint size rule, its margin, fallback margin, probability and budget --
  `SIZE_MARGIN`, `SIZE_MARGIN_FALLBACK`, `SIZE_PROB`, `D3_BUDGET_HOURS` -- the lead's, E-316 (3)(f) as amended; the hold
  `SIZE_HOLD`, the drafter's reading, confirmed there; `FULLJ_R`, `PIPE_STRIDE`, `PIPE_CELLS_MAX`, `PIPE_JOURNEY_MAX_HOURS`,
  `h3d_rules.CONTROL_LAW`, the stream layout) were made from declared arithmetic and the red team's two notes, with no
  H3-D outcome in existence and no H4 reading opened.

## 20. The inputs, their sources and the point each is fixed

<!-- h3d-inputs: begin -->
| input (H3 l.12-15, then the rulings) | source | fixed when | here |
|---|---|---|---|
| the family level | H3 l.12-13, section 7; next k = 13 (E-279, the audit's N-8) | **this text's pin** (k = 13; 14 to 20 lookups) | fixed |
| delta\* | W42-R2's output (Q-189; E-299) | **read by key at run time** (E-314 (3)(b)) | R-1 |
| J and m | J: `wave42.TEST_SEEDS` (E-283), H3-D's own (E-314 (3)(g)); m: none under 2.2 (a) | **now** | fixed |
| n_min | H3 l.148; the pinned note's 3.4 (l.614-618) | **now**, H3-D's own (E-314 (3)(d)) | fixed |
| the gate's quantile and minimum | H3 l.151; D-145; the pinned note's 4.4 | **now**, H3-D's own (E-314 (3)(d)) | fixed |
| S1's fit to the search years and S2's resample | H3 l.14; the pinned note's 2.6 (l.460-480) | **now** (the procedures); the fitted values at the run | fixed; values an output |
| the smaller-J rule's H3-D model | H3 l.145; the pinned note's 2.2 (b), 6.1 (l.781) | **now** (the model and key); its inputs at run time | fixed; reads R-1, R-5 |
| the runner's identity and its run on the vendored engine | H3 l.408-411, l.440-441 | **the runner's build, before the pin** (E-314 (3)(f)) | fixed as refusals; blank B-9 |
| H3-D's parts' sizes | H3 l.466-467, Appendix A; `extended/h3d_seeds.py`; E-316 (3)(f) | **now**; D3's histories by its declared size rule, priced by the D-probe against its budget; the D-probe only splits | fixed |
| the pinned form, limits, floor, sigma, the best baseline | W42-R2's output | **read by key at run time** | R-2 to R-5 |
| the held-out structure | W42-R2's output; the held-out calendar's dates | **read by key at run time** | R-6 |
| the plants, the generator, the replicate counts (F-13's need) | F-13 l.36-38, l.816-822 | **now** | fixed |
| the whole-pipeline power | F-13 l.859-865 | **now** (its structure); F-13's stage counts read at run time | fixed; R-8 |
| F-13's pin | F-13 l.1035; E-314 (3)(d) | **read at run time** by its row | R-9 |
| A3 | E-295 (b) | **now** | fixed |
| the stress | E-295 (c) | **now** | fixed |
| the smaller-J report | E-290 (2); the c2 read's m-11 | **now**; its inputs at run time | fixed, own key |
| N-1 to N-6 | the stop audit; E-310 (2), (3) | **now** | sections 2, 11, 12, 16, 17 |
| the dependence statement | E-312 (2); Q-233's C2 | **now** | section 9 |
| the seed uses | B-7; E-313 | **now** | `extended/h3d_seeds.py` |
| the runner's build commit | H3 head's precedent; E-314 (3)(f) | **its merge row, before the pin** | blank B-9 |
<!-- h3d-inputs: end -->

**The lead's rulings on the order (E-314 (3)), as this text applies them:** (a) H4 enters only through W42-R2's output
keys, every free choice frozen here, section 19 recording what was seen; (b) this text pins before Q-189, its H4 inputs
read by key at run time; (c) k = 13 at the pin, 14 to 20 as lookups; (d) the circle broken: H3-D owns n_min and the
gate's quantile and minimum, names F-13 by its future pinning row, pins first, and F-13 cites H3-D's sha256; (e) H3-D
runs after F-13's pin and before its go row; (f) the build before the pin, the D-probe after, splitting only; (g) J =
`wave42.TEST_SEEDS`, H3-D's own; (h) D3 covers the whole pipeline; (i) one H3-D a firm -- read by E-316 (4) as keys of
its own: Topstep's in H3's D parts, another firm's in a new block of its own.

## Appendix A. The run plan (printed by `docs/plans/scripts/three_way/h3d_plan.py`)

Every figure is printed from declared constants (`extended/h3d_seeds.py`, `three_way_h3a`, `family_stats`); none is a
result. `tests/test_h3d_draft.py` holds this appendix to the script line for line.

<!-- h3d_plan: begin -->
```text
H3-D's plan arithmetic (declared constants only; k = 13, alpha = 0.05 / (13 x 14))
D1: J' = 100, M = 4000 a history, 10 histories a class; pooled n: antithetic 400, disjoint 200; floor 200; the stop at one-sided confidence 1 - 0.05/12
  antithetic n=400  level=0.05   smallest flagged count=33  rate flagged half the time=1.63 x level; the lax control (rate 10 x level) flagged with probability 1.0000
  antithetic n=400  level=0.01   smallest flagged count=11  rate flagged half the time=2.66 x level; the lax control (rate 10 x level) flagged with probability 1.0000
  antithetic n=400  level=0.001  smallest flagged count=4   rate flagged half the time=9.17 x level; the lax control (rate 10 x level) flagged with probability 0.5675
  disjoint   n=200  level=0.05   smallest flagged count=20  rate flagged half the time=1.96 x level; the lax control (rate 10 x level) flagged with probability 1.0000
  disjoint   n=200  level=0.01   smallest flagged count=8   rate flagged half the time=3.83 x level; the lax control (rate 10 x level) flagged with probability 0.9995
  disjoint   n=200  level=0.001  smallest flagged count=3   rate flagged half the time=13.35 x level; the lax control (rate 10 x level) flagged with probability 0.3233
D3: 11 power lines, each over n=2336 histories (one seed set of J each; floor 200), passing when the one-sided lower bound at 0.95 is at least pi*=0.8: smallest passing count=1901
  the effective power demanded beside pi*=0.8: a line passes with probability 0.5 at true power 0.8135 and 0.8 at 0.8202
  the pipeline: n=2336 worlds (floor 200), smallest passing count=1901
  E-015's clause at its point estimate (n=2336 histories): passes with probability 0.5083 at true rate 0.8, 1.0000 at true rate 0.85, 1.0000 at true rate 0.9
  the size control (plant 0): n=2336 a class, a laxity when the lower bound at 0.975 exceeds alpha: smallest flagged count=4; false-flag probability at most 0.0250 each
  the full-J check: n=100 histories (floor 100); the formula's power must lie inside the two-sided 0.99 interval: at 80 of 100 that is [0.6788, 0.8916]; false fail at most 0.0100
D3's size (E-316 (3)(f), as amended): the least n >= 200 histories a class (the pipeline's worlds the same) at which all 11 power lines pass together with probability at least 0.8 when every line's true power is pi* + margin, held for every size to 2 n; lines taken as independent, the conservative case for lines that rise together (Harris/FKG)
  the size: margin 0.03: n = 2336; a line passes with probability 0.9819 at 0.83; all 11 together 0.8177 at 0.83 and 4.47e-15 at pi*; cost: hours = 2336 histories x (13 arms on S1 + 16 on S2) x J (1000) x |E_h| starts (R-6) x h sessions x tau trades a session x c microseconds a lane-trade / (2 workers x 3.6e9), plus the pipeline's 2336 worlds at the D-probe's price a world; tau, c and the world's price the D-probe's
  the fallback, by price alone: margin 0.05: n = 816; a line passes with probability 0.9833 at 0.85; all 11 together 0.8312 at 0.85 and 4.12e-15 at pi*; cost: hours = 816 histories x (13 arms on S1 + 16 on S2) x J (1000) x |E_h| starts (R-6) x h sessions x tau trades a session x c microseconds a lane-trade / (2 workers x 3.6e9), plus the pipeline's 816 worlds at the D-probe's price a world; tau, c and the world's price the D-probe's
  the declared budget: 96 hours at two workers (the lead's); the margin-0.03 size priced above it falls to the margin-0.05 size; that one priced above it is reported and the lead rules under a new row before D3 runs; the rule is never loosened
The gate's joint pass probability (11 power lines, 2 E-015 clauses, 2 size controls, the full-J check; independent lines -- positive dependence raises it):
  every line at true power 0.8000, E-015's rate 0.8: joint pass 0.0000; total false-fail budget (union) 1.0000
  every line at true power 0.8000, E-015's rate 0.85: joint pass 0.0000; total false-fail budget (union) 1.0000
  every line at true power 0.8000, E-015's rate 0.9: joint pass 0.0000; total false-fail budget (union) 1.0000
  every line at true power 0.8500, E-015's rate 0.8: joint pass 0.2431; total false-fail budget (union) 1.0000
  every line at true power 0.8500, E-015's rate 0.85: joint pass 0.9411; total false-fail budget (union) 0.0600
  every line at true power 0.8500, E-015's rate 0.9: joint pass 0.9411; total false-fail budget (union) 0.0600
  every line at true power 0.9000, E-015's rate 0.8: joint pass 0.2431; total false-fail budget (union) 1.0000
  every line at true power 0.9000, E-015's rate 0.85: joint pass 0.9411; total false-fail budget (union) 0.0600
  every line at true power 0.9000, E-015's rate 0.9: joint pass 0.9411; total false-fail budget (union) 0.0600
  every line at true power 0.9500, E-015's rate 0.8: joint pass 0.2431; total false-fail budget (union) 1.0000
  every line at true power 0.9500, E-015's rate 0.85: joint pass 0.9411; total false-fail budget (union) 0.0600
  every line at true power 0.9500, E-015's rate 0.9: joint pass 0.9411; total false-fail budget (union) 0.0600
  every line at true power 0.8202, E-015's rate 0.8: joint pass 0.0204; total false-fail budget (union) 1.0000
  every line at true power 0.8202, E-015's rate 0.85: joint pass 0.0792; total false-fail budget (union) 0.9759
  every line at true power 0.8202, E-015's rate 0.9: joint pass 0.0792; total false-fail budget (union) 0.9759
The planted control (N-2): power varying by history, ((0.5, 0.95), (0.5, 0.61)) (average 0.78 < pi*): passes the history-replicate rule with probability 0.000033 (declared at most 0.05); read instead as 200 draws, 20 seed sets on each of 10 pooled histories, it would pass with probability 0.131830
S2: mean block 252 sessions; J = 1000 (wave42.TEST_SEEDS); D2: 100 histories a class, M = 500, the shortcut on the first 5; P3's pool 100 x J; the grid (0.0, 0.5, 0.75, 1.0, 1.5, 2.0) x delta*
The pipeline's layout (N-1): world w's search-shaped history at history word 9544 + w, its held-out-shaped history at 11880 + w; search-stage coins at seed index c x 128 + i in [0, 2097152]; the pass line's at [2097152, 2098152]; the reduced form above 48 projected hours, its normals plant 2
H3-D's streams (extended/h3d_seeds.USES): name | role | kind | part | field ranges [lo, hi)
  D1 S1 histories | h3d_histories | history | D1 | history [0, 10)
  D1 S1 coin | h3d_coins | coin | D1 | history [0, 10), seed_index [0, 4000)
  D1 S1 enforce | h3d_coins | enforce | D1 | history [0, 10), seed_index [0, 4000)
  D2 S1 histories | h3d_histories | history | D2 | history [0, 100)
  D2 S1 pool coin | h3d2_history_null | coin | D2 | history [0, 100), seed_index [0, 500)
  D2 S1 full-J coin | h3d2_history_null | coin | D2 | history [0, 5), seed_index [500, 1500)
  D2 S1 pool enforce | h3d2_history_null | enforce | D2 | history [0, 100), seed_index [0, 500)
  D2 S1 full-J enforce | h3d2_history_null | enforce | D2 | history [0, 5), seed_index [500, 1500)
  D3 S1 histories | h3d_histories | history | D3 | history [0, 2336)
  D3 S1 arms coin | h3d_coins | coin | D3 | history [0, 2336), seed_index [0, 1000)
  D3 S1 E-015 coin | h3d_coins | coin | D3 | history [0, 2336), seed_index [1000, 2000)
  D3 S1 arms enforce | h3d_coins | enforce | D3 | history [0, 2336), seed_index [0, 1000)
  D3 S1 E-015 enforce | h3d_coins | enforce | D3 | history [0, 2336), seed_index [1000, 2000)
  D1 S2 histories | h3d_histories | history | D1 | history [10, 20)
  D1 S2 coin | h3d_coins | coin | D1 | history [10, 20), seed_index [0, 4000)
  D1 S2 enforce | h3d_coins | enforce | D1 | history [10, 20), seed_index [0, 4000)
  D2 S2 histories | h3d_histories | history | D2 | history [100, 200)
  D2 S2 pool coin | h3d2_history_null | coin | D2 | history [100, 200), seed_index [0, 500)
  D2 S2 full-J coin | h3d2_history_null | coin | D2 | history [100, 105), seed_index [500, 1500)
  D2 S2 pool enforce | h3d2_history_null | enforce | D2 | history [100, 200), seed_index [0, 500)
  D2 S2 full-J enforce | h3d2_history_null | enforce | D2 | history [100, 105), seed_index [500, 1500)
  D3 S2 histories | h3d_histories | history | D3 | history [2336, 4672)
  D3 S2 arms coin | h3d_coins | coin | D3 | history [2336, 4672), seed_index [0, 1000)
  D3 S2 E-015 coin | h3d_coins | coin | D3 | history [2336, 4672), seed_index [1000, 2000)
  D3 S2 arms enforce | h3d_coins | enforce | D3 | history [2336, 4672), seed_index [0, 1000)
  D3 S2 E-015 enforce | h3d_coins | enforce | D3 | history [2336, 4672), seed_index [1000, 2000)
  D2 S2 mirror | h3d2_history_null | symmetry | D2 | history [100, 200)
  D-probe histories | h3d_histories | history | D1 | history [20, 22)
  D-probe coin | h3d_coins | coin | D1 | history [20, 22), seed_index [0, 4000)
  D-probe enforce | h3d_coins | enforce | D1 | history [20, 22), seed_index [0, 4000)
  full-J histories | h3d_histories | history | D3 | history [4672, 4772)
  full-J coin | h3d_coins | coin | D3 | history [4672, 4772), seed_index [0, 1000)
  P3 pool coin | h3d_coins | coin | D3 | history [4772, 9544), seed_index [0, 100000)
  full-J enforce | h3d_coins | enforce | D3 | history [4672, 4772), seed_index [0, 1000)
  P3 pool enforce | h3d_coins | enforce | D3 | history [4772, 9544), seed_index [0, 100000)
  pipeline search histories | h3d_histories | history | D3 | history [9544, 11880)
  pipeline held-out histories | h3d_histories | history | D3 | history [11880, 14216)
  pipeline search coin | h3d_coins | coin | D3 | history [9544, 11880), seed_index [0, 2097152)
  pipeline pass line coin | h3d_coins | coin | D3 | history [11880, 14216), seed_index [2097152, 2098152)
  pipeline search enforce | h3d_coins | enforce | D3 | history [9544, 11880), seed_index [0, 2097152)
  pipeline pass line enforce | h3d_coins | enforce | D3 | history [11880, 14216), seed_index [2097152, 2098152)
  P4 regime signs | h3d3_plants | plant | D3 | history [0, 4772), plant [1, 2), replicate [0, 1)
  smaller-J (H3-D) | h3d3_plants | plant | D3 | history [0, 1), plant [0, 1), replicate [0, 1)
  pipeline reduced-form normals | h3d3_plants | plant | D3 | history [9544, 11880), plant [2, 3), replicate [0, 16777216)
  A3 histories | h3a3_history_null | history | A3 | history [0, 200)
  A3 stream swaps | h3a3_history_null | symmetry | A3 | history [0, 200)
  A3 coin | h3a3_history_null | coin | A3 | history [0, 200)
  A3 enforce | h3a3_history_null | enforce | A3 | history [0, 200)
  stress history | h3a_histories | history | A1 | history [0, 1)
  stress coin | h3a_coins | coin | A1 | history [0, 1), seed_index [0, 10000)
  stress enforce | h3a_coins | enforce | A1 | history [0, 1), seed_index [0, 10000)
```
<!-- h3d_plan: end -->

## Appendix B. The cost

H3's Appendix A priced H3-D's rows at the held-out weekday bound with assumed costs (H3 l.466-467). This text's sizes
are larger (D1's M, D3's searched size of histories a class and its arms, the pipeline's worlds); **their cost is the D-probe's measurement**, and a
part that cannot fit its cap by splitting fails the gate (section 11).

## Appendix C. The red team's first read, answered

`H3D_DRAFT_REDTEAM_2026-11-29` (BLOCK), on 6f826b7, under the lead's rulings (E-314).

| finding | the answer | where |
|---|---|---|
| B-1 | every D history at the held-out structure, read by key (`test_starts_source.sessions`, `power.test_starts`); the (Y) groups from the held-out calendar's dates; no purge, with the reason; S1's `n_sessions` = N | sections 4, 5, 7 (R-6, S1's fit, S2's resample) |
| B-2 | the deciding set named (P1, P3, P4 at each a, on each class; E-015; the pipeline), each at delta\*; floors; the monotone MDL beside; the full-J check deciding; `power.J_needed_within_declared` fails the gate -- **its level and replicate superseded in text 3** (Appendix D, N-2 and N-3) | sections 7, 8, 10; Appendix A |
| B-3 | J' declared (`h3d_seeds.J_PRIME`); a floor on n; the stop's arithmetic printed; the lax control, deciding at 0.05 and 0.01; the plant at 0 as the size control | sections 7, 8, 10, 11; Appendix A |
| B-4 | W42-R2's `headroom` recomputed and checked; E-015's condition simulated and deciding; `headroom_needed` not used | section 10 |
| B-5 | D1's design, D2's pairs and labels, every arm of D3 on each class; the three other baselines on S2 only | sections 5, 8 |
| B-6 | the pipeline's structure declared: competitors, the planted design, its neighbours, the stages, R, the rule, and a reduced form | section 10 |
| B-7 | `extended/h3d_seeds.py`: H3's seeds imported unchanged, every use's ranges, no overlap, `check` before any draw; P3's pools declared | section 15; `extended/h3d_seeds.py` |
| B-8 | n_min and the gate's quantile and minimum H3-D's own; F-13 named by path and pinning row, its hash never cited here | sections 7, 16 (R-8, R-9); section 20 |
| m-1 | the pinned note's line numbers; J a declared departure from its 4.1, justified by E-283 | sections 1, 7 |
| m-2 | the choices made after outcomes existed, listed with what the drafter had seen | section 19 |
| m-3 | "only through W42-R2's output" | section 7 (S1's fit) |
| m-4 | the complete-start count on the held-out structure, a calendar fact | section 7 |
| m-5 | placement off and the Focused Trader Program off with the 0 % denial | section 3 |
| m-6 | the smaller-J report's departure stated; one generator threaded over its 2 values | section 7 |
| m-7 | the shared base arm a build rule with its test | section 9 |
| m-8 | the D-probe's history and coin indices; no outcome column | sections 11, 15 |
| m-9 | S2's joins and the mirror's look-backs | section 5 |
| m-10 | D1 to D3 Topstep's alone; D3's power the first finalist's | sections 10, 15 |
| m-11 | the floor read at `null_journeys.floor.value`; `planted` parsed to its name; the tests' never-read pattern tightened | section 7 (R-4, R-5); `tests/test_h3d_draft.py` |

## Appendix D. The red team's second read, answered (text 3)

`H3D_DRAFT_REDTEAM_v2_2026-11-29` (BLOCK), on 6e763ab, under the lead's rulings (E-316 (3)).

| finding | the answer | where |
|---|---|---|
| N-1 | the pipeline's layout: two histories a world from distinct keys; the embargo stated, with its approximation; search-stage coins and the pass line's in disjoint streams; the reduced form's normals a declared stream; F-13's stage code at its pinning row's build commit | section 10 (the pipeline's layout); R-9; section 16; `h3d_seeds` (`pipeline` streams); Appendix A |
| N-2 | the history the replicate in D3 and the full-J check; the planted control (power varying by history, its average below pi\*) failing at the declared rate; D1's pooling kept by stochastic dominance | sections 8, 10; `h3d_rules`; Appendix A |
| N-3 | each power line at one-sided 0.95, no split (intersection-union); E-015 at its point estimate, its bound beside; the gate's joint pass probability, its false-fail budget and the effective power printed; D3's histories a searched size cutting the noise, the bound kept (E-316 (3)(f)) | section 10; `h3d_rules`; Appendix A |
| N-4 | `check(stream, ...)` refusing a key outside its stream's own ranges; a planted control (P3's pool keyed in D3's arm range) | section 15; `h3d_seeds.check`; `tests/test_h3d_draft.py` |
| n-1 | E-314 cited as (3)(a) to (i) | the head; sections 7, 17 to 20 |
| n-2 | H3 l.148, l.151 put the values in CHARTER 3.9's row; E-314 (3)(d) moves them; F-13's pinning row cites this text | section 7 (n_min; the gate) |
| n-3 | the departure from the pinned note's 6.1 l.781 stated | section 7 (J) |
| n-4 | the gate's horizon a declared reading (the first N - H_g + 1 sessions), the refusal for dimension and limit horizons only | section 4 |
| n-5 | P1 follows H3's P1 row (linear only unclipped, else `planted_rates`) | section 8 |
| n-6 | the full-J check's sigma the best baseline's entry; it tests the formula and S1's fidelity together | section 10 |
| n-7 | `survey_seeds.BLOCK` read, a planted control, a run-time refusal; the skip until F-13's module lands stated | sections 15, 16; `h3d_seeds.refuse_unless_f13_disjoint` |
| n-8 | no edit outside the build: the guard left as master holds it, no seed value written here (section 15 by role) | sections 15, 17 |
| n-9 | the reduced form's threshold (`PIPE_JOURNEY_MAX_HOURS`) | section 10; section 11 |
| n-10 | the competitors' assumption stated beside; power per stage and in all | section 10 |
| n-11 | D2's pool and full-J runs in disjoint seed ranges | section 8; `h3d_seeds` (`D2` streams) |
| n-12 | the never-read pattern replaced by a closed list of the held-out-date statements, each used | `tests/test_h3d_draft.py` |
