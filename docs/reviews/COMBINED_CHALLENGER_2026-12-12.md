# Challenger brief (Q-150): the combined Topstep $50K survey draft (Q-297), before the pin

Date read: 2026-12-12. Target: `prereg/DRAFT_F-XX_combined_survey.md` at commit 9c97075 (read through `git show`), against
DECISIONS.md E-384, E-385, E-408, E-409, E-410; `vendor/stage2/docs/HANDOFF_NEW_REPO_2026-11-15.md` (sections 1.2, 2.1, 2.2,
2.3, 2.5, 3); `vendor/stage2/config/rules.yaml` (the `combine_consistency_max_day_frac` entry, lines 80-120);
`docs/notes/Q297_COMPUTE_INPUTS_2026-12-12.md`; `vendor/stage2/docs/research_inbox/EDGE_LITERATURE_2026-11-15.md` (title
lines only). Read no bar, no result file, no red-team note, nothing dated 2024-01-02 or later. Every statement that a lever
"cannot matter" is an argument from the rules and the ceilings on record, not a computed outcome; checks that need a count
are specified for a worker at the end.

## The question

Before compute: is there a simpler, cheaper or stronger design than the 96-cell grid (2 triggers x 3 evaluation risks x
4 archetypes x loss limit off/elected x 2 rotation/sizing settings) that answers the same journey question?

## The answer, short

The grid is honest in form (a declared grid, no surrogate, one stage) but it has three structural weaknesses that can make
a "pass" or a "fail" mean something other than what its label says. (1) A14 (the loss-limit election) is a firm-shape lever
the four baselines are barred from taking, so any finalist with A14 elected can beat them by the lever alone (the brief's
point 2). (2) The evaluation levers S3 and S2's first number act on a pass probability that Stage 2's own ceiling puts
within about 0.0006 of its supremum at the registered point, and they interact with Topstep's best-day rule (55 %, the
target rises) in a way the draft never mentions; the S3 axis the plateau steps may therefore be cliffy and the cells'
labels misleading. (3) T1 doubles the grid for a lever the deciding reading can only see as a supply schedule, with a
real-path lift the draft's own power note (section 10 (d)) says it cannot resolve. Fixes are cheap and mostly additions
of controls, not new cells.

## Challenges, ranked by how much each would change the survey

### C1. The baselines cannot take A14, so the election's gain is credited to "the design" (blocking; change before pin)

- Draft section 1 (the baselines): "Each baseline keeps its registered routing and sizing; none takes A14, the per-phase w
  or A17." The pass line (section 10 (b)) is an intersection-union test against each of four baselines.
- A14 elected doubles the standard payout cap ($2,000 to $4,000 at $50K): `vendor/stage2/config/rules.yaml`, the lines
  that quote article 8284233's "With DLL (new)" column ("DOUBLES TO $4,000 under the DLL election"); and it turns a
  day at the limit into "not a failure". Stage 2 recorded the expected gross payout of a funded account at zero edge as at
  most $2,000 (handoff 2.3, vendor/stage2 CLAUDE.md), a ceiling that the election lifts. So money, speed and steadiness
  dimensions can all move by the election alone, with no trigger, no archetype, no state sizing.
- Consequence: half the grid (A14 elected) is a half where the comparison is "baseline without the lever" against
  "design with it". A winner there has found a setting (brief point 2), and the naive-coin-with-one-lever-changed
  match is not run.
- Fix (cheap, additive): add two lever-matched baselines, P-14 and P-16 (and, if the budget allows, the naive coin) with
  A14 elected and nothing else changed, run once beside the existing four. Section 6's cost table gives the baselines at the
  screen as about 0.72 hours serial, with the deciding size and re-read charging a baseline term each (a bound well inside the
  0.4 hours of slack under the 40-hour line only if Q-297a's rates hold; recompute in the pinning row). Then the keep rule
  compares an elected finalist with the elected baseline as well. Without it, the draft should at least state that for an
  elected finalist the test against the unelected baselines is a test of the election, and report the election's main
  effect on the baselines' own path. Why it is blocking: it could make the verdict wrong (a "pass" that a baseline plus
  one setting also earns).
- Related (minor): the same holds for the `table` archetype, which is P-14's and P-16's own triple (1.5 / 3 / 1). The
  cell p14 / $2,000 / `table` / off / setting 1 is, up to the news rule, the shared five-seat cap and the stop band, P-14 itself
  (handoff 2.5: P-14 asks 1.5R at $2,000 in the evaluation and 3R at $2,000 on the funded opening). Declare it as the
  grid's built-in control and its reading as an identity-like check against the re-run P-14 (they should agree
  closely; a gap would show what the convention changes). Such a cell cannot be a finalist (it cannot beat itself),
  so it is worth one of the 96 only as a control; say so rather than leave it to look like a candidate.

### C2. The evaluation axes act through a ceiling and a cliff the draft does not discuss (blocking for the plateau and the labels; change before pin)

- Ceiling: Stage 2 recorded that P(pass) at zero edge is at most 2/5, the supremum over fair strategies is 0.327131, and
  "1:1 at $1,500 passes 16/49" (handoff 2.3), that is 0.32653. The gap from the supremum is about 0.0006 in pass
  probability before costs. So, in the evaluation, risk level (S3) and the evaluation R:R can add almost nothing to the pass
  probability itself; they can move the composite only through costs per trade, days to pass (speed, fee spend, reset
  fees) and the consistency interaction below. delta\* is 0.01 (the p14-p15 composite gap; Q297 inputs note section 3,
  `results/w42_r2_values.csv` key `delta_star`). A reader should be told that two of the three evaluation levers are
  working on the margin of a near-saturated quantity, so their effects on a six-dimension composite will be small and
  mostly cost-and-speed. This is also the bold-play result of Dubins and Savage (1965, *How to Gamble If You Must*, McGraw-Hill):
  for a fair game with an absorbing target, boldness maximises the pass chance, so the response is monotone toward the top level
  (a boundary solution at $2,000, one plateau neighbour only), not an interior optimum.
- The cliff: Topstep's best-day rule (rules.yaml `combine_consistency_max_day_frac` 0.55, article 8284208, read 2026-11-14:
  "If it exceeds that, your Profit Target increases"; the engine's rule is target_eff = max(3000, best_day / 0.55)). One
  winning day above $1,650 raises the target. Asked risk times the evaluation w is the winning day's size (at the realised
  risk): in the grid, asked risk x w_eval is 1,000 / 1,500 / 2,000 / 1,500 at $1,000; 1,500 / 2,250 / 3,000 / 2,250 at
  $1,500; 2,000 / 3,000 / 4,000 / 3,000 at $2,000 (archetypes flat / table / wide_eval / flat_open). Only the $1,000 cells
  with w 1 and 1.5, and the $1,500 / flat cell, sit near or below the line before the realised-risk cut. A $3,000 win at
  $2,000 x 1.5R lifts the target to about $5,455. So S3 is not a smooth axis: stepping it by one level moves the
  design across the best-day line for some archetypes, and the plateau (S3, k = 2, section 6) can be nominally met or
  refused for a reason that is a rule edge, not a plateau of the design (brief point 3, Q-139). The draft does not
  mention the best-day rule at all (the draft's only "consistency" hits are the time-leg and gate uses).
- Second interaction, under A14: the draft's own law (section 5) sets the loss barrier L = min(l, room - e - x_stop) with the
  day's room at $1,000 under the election, while the reward barrier g stays w x asked risk. So an elected cell at $1,500 or
  $2,000 trades a barrier of at most $1,000 against a target of $2,250 to $4,000, win probability L / (L + g) about 0.20 to
  0.31, still fair, but it is a different payoff shape from the label "1.5R at $2,000". In elected cells S3 and the
  archetype act as the target's size, not as a risk level. This is a genuine way the lever space has to be read, and it
  makes S3's plateau steps in elected cells a change of g, not "the same cell at the next risk".
- What to change: (a) state in the draft how the engine treats the best-day rule in the evaluation (it does, per the
  note above) and print, per cell, the share of evaluation wins whose realised dollar size exceeds $1,650 and the realised
  risk distribution (a supply-style count, specified for a worker below); (b) declare before the pin whether the plateau
  uses S3 only or S3 as a "risk x w" pair (the same winning-day size) so that a step does not cross the line for one
  archetype only; (c) label elected cells by their effective barrier pair (loss at most the room, reward g), as a printed
  column.
- Whether $1,500 and $2,000 even differ: realised risk is cut to whole micros, the account's allowance and room (section 3,
  S3). Stage 2 found the evaluation asked $2,000 realised only about $1,000 (P-14) and about $1,500 (P-16) "the size
  limit binding" (handoff 2.5). If, with this family's stops (S1 per-session k, one band for every cell), the cap binds
  at $1,500 and above, two levels collapse to one realised risk and the grid has fewer distinct cells than 96 while the
  plateau neighbour is inert (section 6 says an inert neighbour counts for nothing; at the top level a candidate
  could then be "unreadable"). This is checkable by a count (worker task W-1); it should be known before the pin because
  it decides whether S3 has three levels or two.

### C3. T1 doubles the grid for a lever the deciding reading cannot separate and the real path cannot resolve (blocking only as to cost and clarity; I rate it "change before pin" for the lead's ruling)

- Under zero edge the trigger's direction is removed; `p14` versus `rl3` differ only in supply, timing, resolution speed and
  one-sided resting-order fills in NY AM (section 4: the trigger is "judged on its properties"). That is a schedule lever.
  E-409 records that neither trigger earned a frozen pick in F-15 (both were killed at K2 by this repository's
  flatten-at-window convention, E-408 (3)); the combined survey now removes that cause, so a re-test is reasonable, but a
  96-cell cross buys it at about 38 serial hours at the screen (section 6, 38.46 h for 96 cells) when `rl3` differs from
  `p14` only in the NY AM component and only in its supply and fill timing.
- The real-path lift is the place where a trigger would show value, and the draft's own power note (section 10 (d), recomputed
  by the draft's test) says that telling a 47 % trigger from a 45 % one at 1:1 needs 4,875 independent trades against a known value
  and 9,749 each to compare two triggers, before the day-clustering design effect. NY AM `rl3` tickets over 1,034 search
  sessions are at most about one per session (one-cancels-other pair, one fill), so about 1,000 trades at most before any cut;
  the five-account cap and one trade per account per day lower that further. A "no" on the lift is uninformative
  (brief point 4). The operator's rule (E-372) says a small lift counts; it also needs to be detectable to be scored.
- Cheaper reading with the same information: run `rl3` as a paired probe on the central cells only (for example, the four
  archetypes x one risk level x A14 off x setting 1, 4 cells, plus the same for the final top cells) and let the 48-cell
  `p14` grid carry the levers, or screen T1 first at one central lever setting (E-385 (2)'s stage-1 idea, which E-410 (9)
  declared void because both triggers are kept; it is void as a prune, not as a cheaper way to learn whether T1 matters at
  all). Saving about half of the screen (about 19 of 38 hours) and the same chance of a trigger finalist because the
  top-8 promotion then reads cells chosen on the levers. The cost of this design change: no `rl3` x A14 x A17
  interaction reading; state that. If the lead keeps the cross, the draft should say in plain words that the T1 main
  effect on the zero-edge composite is a supply effect, and print the supply difference (offers a session, stand-aside
  days, idle shares) beside it, which Q-281's probe (E-386) already measures with no outcome.

### C4. The reading's power at the level that matters (note; blocking only if the power gate is read as sufficient by itself)

- The screen is 16 seeds x every 10th start (about 104 starts) with 96 cells and a promotion of 8; delta\* is 0.01; the
  baseline spread across P-14, P-15, P-16 and the coin in the composite is only 0.65 to 0.71 (inputs note, section 3).
  Selection of the best 8 among 96 cells whose true differences are of the order of delta\* or smaller is mostly noise, and
  the winner's curse is then corrected only at the re-read of 2 candidates (64 seeds, every 5th start). The draft sets the
  whole pipeline's power in the power gate (section 9), which simulates the pipeline with a planted delta\*; that is the right
  instrument, and the power it returns at k = 13 (level 0.05 / 182 = 0.00027) is the number that says whether a "no" is
  informative (E-007 (2)). I could not see a figure; say plainly in the verdict row that a pipeline power under the
  target means a fail is uninformative and the data question is the operator's.
- Seeds on the same history: the coin-seed leg bounds coin luck, not a lucky history (section 8). With 1,034 overlapping
  starts, the effective number of independent start blocks is small (the longest horizon is 252 sessions for the composite).
  Report the effective sample size beside the screen (it is in section 11's list already), and do not read the screen's
  ordering finer than its standard error. Minor.

### C5. The keep rule and the plateau test only one ordered lever; categoricals are "beside" (note)

- Section 6: the plateau steps S3 only; the archetype, A14, T1 and the setting are read beside, never a refusal. Given C2,
  the lever most likely to produce a cliff (the winning-day size, a product of S3 and the archetype's first number) is
  half-tested. Cost of fixing: one extra paired neighbour read per candidate (the other archetype with the nearest
  asked-risk x w product), about 3 extra 16-seed reads per candidate, small against the 11.5-hour re-read.

### C6. Baselines fairly run, other items (note)

- The re-run of baselines under the new calendar and the shared cap is right (the draft's own reasoning in section 1) and
  B-I1 to B-I3 guard it. One risk: W42-R2's limits and caps were fixed from H4's baselines under their registered calendar
  and cap, and the draft discloses and tests E-015's condition at the power gate. Note for the verdict: if the new news
  rule (positions held through windows, no flatten) moves a baseline's composite materially, then the pinned composite
  caps (lo, hi) and the seven limits are no longer the baselines' own; a clipped dimension would hide a difference. A
  worker check (W-3) reading the dimension caps against the re-run baselines would show whether any dimension is clipped
  for every baseline.
- Brief points 5 (one tick worse, 10 % missed): the stress arms run on finalists only (section 6). Cheap and fine. Point
  7 (as-walked minus martingale gap): reported beside; the draft keeps it beside, never credited. Fine. Point 9 (read
  ledger): the draft carries F-13's ledger whole and adds its own rows; the one line that deserves care is the entry in
  which the draft's author "read P-16's `opening_trade` rows ... and saw P-14's rows" of `u_xfa_day_budget.csv`, a
  whole-window file (2020 to 2026): the dollars S4 uses ($2,000 opening, $250 after) come from a table that includes
  2024-2026 outcomes of registered plans. The draft declares it in the ledger, which is the right form; the point is
  that S4's values are therefore not search-year-only and are charged at the sealed test. Note, not blocking.
- Brief point 8 (composite fragility): the fallback P_B ordering is not computable by me; specify that the screen's
  output print each cell's P_B rank beside its composite rank and the promotion's overlap between the two top 8 lists (a
  worker's print, no new statistic).

### C7. The funded archetype dimension is under-searched relative to where the money is (note)

- Handoff 1.2 and 3.2: what moves P is payouts per fee dollar; "the bold funded opening is where the money is"; the
  value of a win is $1,426 to $2,277 on the opening trade against $225 to $287 on an evaluation trade (handoff 2.7).
  The four archetypes vary the evaluation's w (1, 1.5, 2, 1.5) and the opening's w (1, 3, 3, 1) but hold the after-opening
  w at 1 and the funded dollars at S4 fixed ($2,000 opening, $250 after). The grid spends 3 x (risk levels) of its 96
  cells on the evaluation's risk, the least valuable place by Stage 2's own map, and holds the funded opening's dollars
  fixed. A cheaper and better-aimed alternative: two evaluation risk levels instead of three (drop $1,000, the level
  closest to the zone E-384 (1) calls known to underperform, or keep it as a single control cell) and spend the saved
  cells on the funded opening's w and dollars. This is a change of what is searched, which E-410 ruled; I raise it as a
  note for the lead's answer on record rather than a blocking point.
- Also on record (handoff 2.2): the evaluation row of the table uses $1,500, and "funded below $2,000 profit" $1,000;
  so $1,000 is the funded level, not an evaluation level. E-410 (3) says "nothing below $1,000"; it does not give a record
  that $1,000 in the evaluation does not underperform. The Q297 inputs note (section 4) said it found no result or row
  that names the underperforming zone ("I found no decision row or result file that names the viable levels or the
  underperforming low-dollar zone"). So the draft's exclusion of "low-dollar" rests on an assertion; $1,000 is the
  boundary level and may be exactly the first of a monotone trend. Fine as a grid edge; say what the exclusion rests on.

## Published evidence bearing on the choices (limited; marked)

- Bold play under a fair game with an absorbing target: Dubins, L. E. and Savage, L. J. (1965), *How to Gamble If You
  Must: Inequalities for Stochastic Processes*, McGraw-Hill (reissued by Dover 2014 in the 2nd edition). Known from memory,
  not fetched here. It measures the probability of reaching a goal in a subfair or fair game and shows boldness is optimal in
  the subfair case; at zero edge many strategies tie, which matches Stage 2's ceiling of 16/49 versus 0.3271. No
  persistence question arises (a theorem).
- Portfolio optimisation under drawdown constraints: Grossman, S. J. and Zhou, Z. (1993), "Optimal investment strategies
  for controlling drawdowns", *Mathematical Finance* 3(3), 241-276; Cvitanic, J. and Karatzas, I. (1995), "On portfolio
  optimization under drawdown constraints", IMA Lecture Notes in Mathematics and Applications 65. Known from memory, not
  fetched. They say the allowed exposure scales with the cushion above the drawdown floor, the idea behind A17's `floor`
  cut, so setting 2 has theoretical support; they do not address a profit target or a payout.
- Opening-range and intraday momentum: Zarattini and Aziz (2023, SSRN 4416622, QQQ, a vendor working paper, zero slippage
  assumed) and Zarattini, Aziz and Barbon (2024, rev. 2025, SPY) are already in the repository's review (rows 286-287 of
  EDGE_LITERATURE_2026-11-15.md: ORB closed by D-275; IM2 failed before costs on four other markets, D-210); Gao, Han, Li and
  Zhou (2018, JFE 129(2)) is in the same file. Nothing new here; the draft's `p14` is a 30-minute-bar breakout, a family
  those results already treat as closed or fragile after costs and latency.
- Prior-day high and low as levels (`rl3` at `pd`): Osler, C. L. (2000), "Support for resistance: technical analysis and
  intraday exchange rates", *FRBNY Economic Policy Review* 6(3), 53-68 (FX; stop-loss and take-profit orders cluster at
  round numbers and previous extremes; from memory, not fetched). It is order-flow evidence on FX in the 1990s; I am not
  aware of a peer-reviewed result on NQ prior-day levels after a five-minute delay. Do not read it as support for a
  fade at NQ's prior-day level.
- Prop-firm evaluations themselves: one web search (standard mode, 2026-12-12) found no academic paper or working paper;
  only trading-platform simulator listings, which are not evidence. I treat the literature on prop-firm evaluation
  design as absent for this purpose; the repository's own ceilings (Stage 2 propsim) are the nearest analytic result.

## What is unknown, and how it could be found (worker tasks, no outcome statistic)

- W-1 (supply count, light): per cell at the screen's starts, the realised risk distribution (share of evaluation trades
  at the asked risk; at the micro cap; at the room cut) for each S3 level and each stop session, and the share of
  winning evaluation days above $1,650 by archetype. Cost: the table pass only (`survey_screen` table gate), no journey.
  Answers C2 (do $1,500 and $2,000 differ; where is the best-day cliff).
- W-2 (cost): the extra cost of two A14-elected baselines (P-14, P-16) from Q-297a's baseline rate row; no outcome.
- W-3 (print): after the screen, dimension caps against re-run baselines, and the P_B rank beside the composite rank for
  each cell (the brief's point 8), as planned prints; no new statistic from bars.
- Not determinable before the run: the composite's response in the elected cells, the power at the level that matters
  (the power gate's figure is the instrument), and whether `rl3` lifts a win rate (the sample is too small to see a
  2-point lift, by the draft's own section 10 (d)).

## What the data cannot show (one sentence for the operator)

Four years of NQ with direction removed can tell you which settings of firm-side levers (risk, target size, loss-limit
choice, sizing) shorten and cheapen a journey, but it cannot show whether a trigger carries a real 2-point win-rate edge,
and a design that wins only by taking a firm option the baselines were not allowed is a finding about the option.

## If any of this becomes a lever or a search: what it would declare

- Lever-matched baselines (C1): mechanism, firm-shape control for A14 (verified article 8284233, `dll_offer_status`);
  supply unchanged (the baselines' own offers); contract fit: none new (the election is a purchase-time choice, A14's row
  of the draft's section 3). Place: the baseline set of section 1, not the lever space. Adds to a journey: nothing, it is a
  comparator that makes the pass honest.
- Winning-day-size pairing in the plateau (C2): place: the plateau rule of section 6 (a paired neighbour, "risk x w" held
  at the best-day line); no new lever. Adds: a test of the cliff.
- T1 as a probe rather than a full factor (C3): place: section 6's grid, a declared sub-grid for `rl3`; contract fit as
  already written (the resting pair is a ticket published 5 minutes before it is live).

## Proposed queue line

`Q-297b | the combined survey draft: before the pin, (1) add A14-elected P-14 and P-16 baselines beside the four (or declare
the election's test as the election's); (2) declare the best-day rule's interaction with S3 and the archetypes (W-1 count of
realised risk and of wins above $1,650 per cell), and the plateau's pairing; (3) lead rules whether `rl3` is a full factor or
a paired probe on central cells (about 19 serial hours at the screen); light, no heavy run, before the pin.`
