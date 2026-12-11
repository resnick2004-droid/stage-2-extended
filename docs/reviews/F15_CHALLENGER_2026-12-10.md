# Challenger brief (Q-150) on `prereg/DRAFT_F-15_trigger_screen_w1.md` (wt/wt-features 553d34b), 2026-12-10

Scope: the design, not section 9's proof (the red team's). Read: the draft in full except sections 6 and 7's grids,
`prereg/F-14_trigger_screen.md` only through the draft's quotations of it, E-372, E-374 (head), E-383, E-385, E-387, E-390,
the pending rows E-393 to E-396 (`records_e393.py`, `records_e395.py`), and `docs/briefs/Q-203b_2026-12-07.md`. No result file, no bar, no number
computed. Draft citations are `DRAFT:<line>`. The standing brief's ten points are aimed at a journey search; this is a
screen with no journey measure, so points 1 (P against P_B), 3, 5, 6 and 7 do not apply and are not padded. The ones
that do (2, 4, 8, 9, 10) are answered inside the four questions.

## The question and the answer in short

Is there a cheaper or more honest reading under which F-15 does not improve a user's journey? **Yes, one, and it should
be said in the declaration: the journey composite redraws every outcome at the bracket's driftless odds, so it gives a
trigger's directional skill no credit at any w (DRAFT:1220-1223, CHARTER 3.2). F-15's output can only move the journey
through (a) which triggers enter the combined survey and shape its supply and timing, and (b) the real-path reading
scored beside (E-372 (3)).** Reading at 1:1 only is not a further loss for that purpose: it drops the one effect (a
trend-persistence premium that a coin side earns at uneven brackets) that the journey's redraw already refuses to
credit. The design is sound at w = 1. It has one false sentence, one unresolved statistic choice that decides what the
list means in a bull-then-bear window, one duplicate-slot ambiguity, and one build-scope departure from E-395 (3).

## Q1. Is 1:1 only a loss? Could a trigger carry its value only at uneven brackets?

**Short answer: for directional skill, no real loss; for persistence timing, yes, by design, and that is correct for the
journey but should be said.**

1. *Directional skill transfers across brackets, and is easier to see at wider ones, but not enough to matter.* My own
   first-order reasoning (not data; a constant small drift m per unit variance sigma^2, stop L, target wL): the win-rate
   lift is about (m/sigma^2) L w / (1 + w), so the lift in R is about (m/sigma^2) L w, linear in w, with the trade's
   standard deviation sqrt(w) R. A w = 2 read would have had a signal-to-noise about sqrt(2) times a w = 1 read, at the
   price of the premium E-395 (1) found. So a true skill is not hidden at 1:1; it is read with a smaller t. The draft
   already states the power at 1:1 (DRAFT:826-835).
2. *The journey's own w are above 1.* Q-203b's brief names the Stage 1 reference phases "about 1.5R, 3R, 1R, handoff 2.5"
   (`docs/briefs/Q-203b_2026-12-07.md`, build item (3)). So the user trades w = 1.5 to 3 in two of three phases, and
   the screen reads none of them. That is the operator's ruling (E-395 (3)), and the journey's redraw is blind to skill at
   every w, so nothing the screen would add there is credited.
3. *The type that could carry value only at uneven brackets is a persistence-timing trigger, not a skill trigger.* E-395 (1)
   shows that for G > L, f(m) + f(-m) > 0 for every drift m: a trigger that tells the user "a trend day is likely" (here
   `vsurge`, `gap` and `ext` are the nearest) lifts the real-path R at w > 1 **with a coin for a side**, and shows
   nothing at 1:1, by construction. F-15 drops it, correctly, because (i) it is the very premium E-394 failed on and
   (ii) the journey's redraw gives it nothing. But it is a real real-path effect for a user at w = 3, and E-372 (3) says
   never claim a feature cannot add. **Note only:** one sentence in section 0 and section 13 that F-15 cannot see
   persistence timing by design, and that seeing it needs the paired baseline (below) at each w, which the operator
   declined (E-395 (3)'s offered option). It stays a candidate future family; its declaration would need: mechanism
   (trend-day prediction without a side), supply (offers a session, from the calendar), the contract-fit lines of
   CHARTER 4, its place as a trigger-family `vsurge`-type component with the side held by a coin and the paired
   baseline as the null, and what it adds to the journey: nothing under the redraw, only the beside real-path reading.
4. *Fade-at-a-level with a short-lived bounce wants w < 1.* Neither F-14 nor F-15 screens w < 1; at G < L the drift premium
   changes sign (the same f(m) + f(-m) argument), so a w < 1 read would be conservative, not inflated. Not proposed (the
   journey's phases are all w >= 1); noted so the gap is visible.

## Q2. A simpler or stronger statistic for side information

1. **The paired long-minus-short difference adds no power at w = 1.** The draft's own pair argument has g_long + g_short <= 0, with
   equality on case 1 paths (DRAFT:671-673), so D = g_side - g_opp = 2 g_side - (g_long + g_short) is about twice g_side plus a
   nonnegative slack. The t-statistic is about the same as e_bar's. Its value is at w > 1: D keeps only the part of the
   gross that is odd in the drift and cancels the even part (the premium). That is exactly the "opposite-side paired
   baseline keeping w = 2" the operator was offered and did not choose (E-395 (3)). So paired is the right statistic for a
   later multi-w screen, and nothing to add now. It would also need a side-symmetric busy rule for the counterfactual
   side (the draft's own item 13, DRAFT:1244-1247), which is a code change.
2. **The side-balanced mean e_bal is the statistic that matters, and the draft leaves it undecided (DRAFT:1239-1243).**
   The draft states the problem itself: with a long share p and a market that drifts, the pooled null mean is positive by
   drift x imbalance (DRAFT:739-746; NQ fell in 2022 and rose in 2023). Three aggravations the draft does not state:
   - *The choice years lean the other way from the ranking years.* 2020-2021 was a strong rise and 2022 a fall (public index history, my
     knowledge, not read from any file here), so the choice rule on e_bar - SE picks long-heavy triggers on drift in
     sample, and the ranking years' pooled e_bar over a down year and an up year of opposite signs has a drift term whose
     sign depends on the imbalance in each year, not on the trigger.
   - *The pooled-over-two-years rule (e_bar > 0 pooled) lets one year's drift carry the other.* No per-year sign line exists.
   - *The ranking among nulls is by SE.* With 8 picks and eligibility e_bar > 0, a null pick passes about half the time;
     among passers (e_bar - SE) orders mostly by n_eff, so the "short list" tends to be the high-supply, low-SE triggers
     (DRAFT:776-780). That is a ranking by frequency, not by skill, and the draft's own power table (DRAFT:826-831, 0.05 at
     n_eff 488) says the ranking cannot be better than that.
   **Recommendation (change before pin, cheap, no new inference):** make e_bal > 0 (with a per-side floor, for example
   at least 50 trades on each side in each ranking year, the lead's number) a second eligibility line beside e_bar > 0,
   and report e_bal on the choice years beside the pick. It is a point-estimate gate like the one already there, so
   section 17's rate calibration (which calibrates LB only) is untouched. Making e_bal the deciding LB statistic is the
   stronger fix but needs its own clustered SE and a calibration, i.e. a code change beyond 17a; do not do that here.
   Caveat to state: e_bal removes the unconditional market drift only. A regime in which longs fire after dips and
   shorts after rallies (a conditional drift correlated with the side) survives it; nothing in the draft's
   statistics removes that, and the per-year rows are what show it.
3. **Literature on testing direction under trends.** The standard drift-robust form is a hit-rate test against the
   expectation implied by the marginals, not against one half:
   - Pesaran, M. H. and Timmermann, A. (1992), "A Simple Nonparametric Test of Predictive Performance", *Journal of
     Business & Economic Statistics* 10(4), 561-565; RePEc handle `bes:jnlbes:v:10:y:1992:i:4:p:561-65`
     (https://ideas.repec.org/a/bes/jnlbes/v10y1992i4p561-65.html). Tests that the signal's directional hit rate exceeds what
     independence implies given the signal's and the outcome's own frequencies; so a one-sided signal in a rising
     market scores nothing for the drift. DOI 10.1080/07350015.1992.10509922 is listed by one aggregator, not checked against the publisher.
     Read through the search listing's abstract only. The paper measures forecasts of direction of change in survey
     data (CBI industrial trends, INSEE), not trading rules; I did not see whether the effect persisted after
     publication (a test, not a finding).
   - Henriksson, R. D. and Merton, R. C. (1981), "On Market Timing and Investment Performance. II. Statistical Procedures
     for Evaluating Forecasting Skills", *Journal of Business* 54(4), 513-533
     (https://econpapers.repec.org/RePEc:ucp:jnlbus:v:54:y:1981:i:4:p:513-33; MIT working paper copy
     https://dspace.mit.edu/handle/1721.1/48688). Skill is read as the sum of the conditional probabilities of a correct
     call given an up market and given a down market, exceeding one: the same side-balancing as e_bal, in probability form.
     Abstract and listing only; its authors' own later literature notes it can be invalidated by dynamic
     strategies or nonlinear returns (Connor and Korajczyk's account, as the search listing reports it), which is the
     book's one-position busy rule here.
   - Not opened, named from memory for the lead to fetch if wanted: Brock, Lakonishok and LeBaron (1992), *Journal of Finance*
     47(5), buy-minus-sell mean difference as the statistic; Sullivan, Timmermann and White (1999), *Journal of Finance*
     54(5), data-snooping in technical rules (the exposure ledger's problem); White (2000), *Econometrica* 68(5). Marked
     unverified.
   The draft's design (closed-form cluster SE, calibrated in worlds, exposed labels) is already stricter than the above
   on multiplicity; the gap is only the side imbalance.
4. **Note only:** the choice rule's stop dependence. r0 charges the least exit cost, r charges the real one, so the offset is
   largest at the narrow stop (DRAFT:802-805); with two stops only, the pick between k_1 and k_2 is partly a pick on cost
   offset, not skill. The per-category table by bracket (DRAFT:883-885) shows it.

## Q3. 124 variants, N_list = 4, against E-385 (2)

1. **The count is fine.** 62 settings x 2 brackets = 124 against F-14's 372 only matters through the carried count in the
   survey's multiplicity: z for 1 - 0.025/124 is 3.538 against 3.35 at 62 (arithmetic from DRAFT:811), a 6% change in the
   threshold. A single bracket would save little, and two stops are a real design dimension. **Note only.** `vwap` is
   48 of 124 settings x brackets (39%), so its one pick is the maximum of 48 in sample; the ranking years are out of
   sample, so this costs nothing but the choice years' winner's curse, which is reported as in-sample already.
2. **The slot duplication is real. Change before pin.** E-385 (2) builds the survey from "the short list (at most 4) plus
   `p14` and `rl3`". Two of F-15's eight categories are `p14` and `rl3` (DRAFT:225-226, 269, 274). If either's pick takes
   one of the four list slots, the survey gets a duplicate trigger and fewer new ones, while DRAFT:907-908 says "an exposed
   pick never goes forward from this screen" and `p14`, `rl3` "stay as declared". The two sentences conflict for a listed `p14` or `rl3`
   pick. Declare one: either rank only the six other categories for the four slots (the `p14`, `rl3` rows are still read
   and reported), or a listed `p14` or `rl3` pick replaces the survey's declared setting only if the survey's declaration says so. The first is simpler.
3. **What N_list = 4 does.** With at most 8 picks and an eligibility of e_bar > 0, a null screen keeps about four, so N_list = 4 truncates
   almost nothing; the list is about "the picks with a positive pooled mean", ordered by supply (Q2 point 2). The survey's staged
   pruning then keeps the best 2 of 6 triggers on the journey composite, which does not see skill (the top answer). The honest
   description is that the screen is a cheap filter on obviously negative picks plus a supply ordering, not a ranking
   of skill. **Change before pin (one sentence in sections 0 and 13).** I do not propose changing 4 (the survey's bound is the
   operator's, E-385 (2)); a list of 2 matches the survey's stage-1 keep-2 but changes nothing a journey can feel.

## Q4. Departures from rulings on record

- **E-395 (3): "the build's change limited to the bracket set".** The draft's 17a keeps to constants (DRAFT:1157-1181), which is
  right, but section 12 adds two reporting items that need code (e_bal; the unread-flatten-bar count and summed excess,
  DRAFT:888-890), and section 17a says "no other code change". They fall under Q-294b's reporting build (E-390) or nowhere.
  **Change before pin:** say in 17a that they are Q-294b's reporting items, or drop them to a worker's separate item;
  as written, 17a's claim of no other code change is false. Also the draft replaces E-395 (1)'s optional-stopping
  derivation with a new pair argument (DRAFT:658-757) where E-395 (3) says "restated ... with this derivation". The
  substance is stronger (any drift law), so it is not a departure in effect, but the red team should know it is a
  new proof surface, not a restatement. **Note only.**
- **A false sentence in section 0 (E-372 (3): "never claim a feature cannot add win rate"; the draft's own 9 (f)).** DRAFT:176-178
  says "At one to one that effect is exactly zero, whatever the trend ... so a positive reading can only come from the
  trigger." Section 9 (f) says the opposite for a one-sided trigger (market net drift x imbalance). **Change before
  pin:** reword to "the trend-persistence premium is zero; a one-sided trigger's drift term is reported beside (9 (f))".
- **E-372 (3)'s "pools variants and years by a declared rule".** The draft pools years, not variants; a pooled test is described, not
  adopted (DRAFT:1210-1213), as in F-14 under the lead's ruling. Consistent with the record; **note only.**
- **E-383, E-387 (1), E-390: matched.** The release calendars (a) to (d), E-387 (1)'s NAR and EIA blocks, and E-390's reporting list
  (year and tercile splits, realised R:R, dollars at one MNQ and NQ, stand-aside by reason, the fill bar's stop-touch share,
  per-side and per-year, p at LB, `walk_net`, `variants.jsonl`, trade-level persistence) appear in DRAFT:411-430 and
  DRAFT:877-897 with the same content. Nothing to change.
- **E-385 (1): matched.** No pre-2020 exam; the list enters the survey as declared inputs, never credited; the carried count is 124 (item 16 reads E-385's
  "372" as this file's count, which is the only reading, F-14 having read nothing). E-385 (2)'s "at most 4" is the draft's N_list.
  The only issue is the `p14`/`rl3` slot point above.
- **E-395 (4): addressed** at w = 1 by case 4 of the pair argument. Its second-order residual (the book's later trades) is bounded
  by W1's mean check, not proved (DRAFT:719-730), and the alternative is declined as a code change; fine, **note only**,
  but the red team should weigh whether a mean check at 2.576 replicate standard errors has the power to see a residual a tenth of the
  size of the 0.04 R target.
- **Sections 4 and 16 reader and ledger:** no new held-out purpose, no read from 2024-01-02 (DRAFT:7-9); standing-brief point 9 has
  nothing to add beyond the draft's own ledger, which says it adds nothing (DRAFT:315). Point 8's concern (composite fragility) does
  not apply, there is no composite.

## What the data cannot show (standing brief, point 10)

In one sentence for the operator: **two years of NQ (2022-2023) cannot tell a two-point trigger from none even if fresh (power
about 5% at 488 effective trades and 30% at 2,440, DRAFT:826-831), and the journey's score does not reward a trigger's skill at
all, so a "no" from this screen is uninformative and a "yes" is a lead worth no credit until the sealed years.**

## Unknowns and how to find them

- Whether a side-balance gate (Q2) changes the list: a worker computes it only after the pin, on the declared reading; nothing to run now.
- Whether a persistence-timing family is wanted: the operator's data question (E-007 (2)); needs a paired-baseline declaration, cost light
  until a build.
- The unverified citations (Brock et al., Sullivan et al., White) are for a worker with a library, not me; the Pesaran and
  Timmermann and Henriksson and Merton entries were seen as listings and abstracts only.

## Recommendations, short form

| # | Recommendation | Status |
|---|---|---|
| 1 | Reword DRAFT:176-178 ("a positive reading can only come from the trigger"); it contradicts 9 (f) | change before pin |
| 2 | Add e_bal > 0 (and a per-side floor) as a second eligibility line beside e_bar > 0, and report e_bal on the choice years; do not make it the LB statistic | change before pin |
| 3 | Settle the `p14` / `rl3` slots: rank only the six other categories for the four list slots, or say how a listed `p14` / `rl3` pick enters the survey; DRAFT:907-908 conflicts as written | change before pin |
| 4 | 17a: say that e_bal and the unread-flatten-bar counts are Q-294b reporting code, or drop them; "no other code change" is false as written (E-395 (3)) | change before pin |
| 5 | Say in sections 0 and 13 that the screen ranks by supply among nulls, and that the journey's redraw gives skill no credit, so the list is a filter and a lead, not a finding | change before pin |
| 6 | Say that persistence-timing triggers (trend-day prediction with a coin side) are invisible at 1:1 by design, and that the paired baseline is the way to see them later | note only |
| 7 | Per-year sign line for the ranking years (pooled e_bar can carry one year's drift); weigh with 2 | note only |
| 8 | The two-stop choice is partly a cost-offset choice; keep the per-bracket table | note only |
| 9 | 124 vs 62 variants changes the carried threshold by about 6%; keep 124 | note only |
| 10 | The red team should treat the pair argument as a new proof surface (not a restatement of E-395 (1)), and weigh the W1 mean check's power against the book's later-trade residual | note only |

Proposed TASK_QUEUE line (only if the lead agrees to change before pin): `| Q-296b | F-15 draft: apply the challenger's five pin changes (DRAFT:176-178, e_bal gate, p14/rl3 slots, 17a scope, supply-ordering sentence), then the red team's read | wt-features | queued | Q-296 | light | 0 | E-395, F15_CHALLENGER_2026-12-10 |`

Sources read: the draft; E-372, E-383, E-385, E-387, E-390 in `DECISIONS.md`; E-393 to E-396 in `records_e393.py` and `records_e395.py`;
`docs/briefs/Q-203b_2026-12-07.md`. External (listings and abstracts only, read 2026-12-10): ideas.repec.org (Pesaran and Timmermann), econpapers.repec.org and dspace.mit.edu (Henriksson and Merton).
