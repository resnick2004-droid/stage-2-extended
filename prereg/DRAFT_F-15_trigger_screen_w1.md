# F-15: the trigger screen on NQ's search years, read at w = 1 only (family TS, Q-296) -- draft

**Status: a draft (Q-296, 2026-12-10; revision round 1 of the red team's and the challenger's reads, and revision
round 2 of the red team's re-read's minors, each by the lead's rulings of 2026-12-10), written on the text of
`prereg/F-14_trigger_screen.md` (pinned by E-381) and changed where reading every bracket at w = 1 requires it (E-395 (3)) and where the lead's rulings on this draft's reviews require it;
every change is listed in "Changes from F-14" below, with its reason. Nothing of it is built, run or read.** No bar has been read for it, no offer counted, no
level computed and no outcome of any trade computed. It is pinned, if ever, by the sha256 of its LF text in a decision
row; nothing declared is edited after that, and a change is a new family under a new row. **It spends no k**: it never
reads a session from 2024-01-02 on, which the reader refuses it (E-204; the held-out test's declaration takes NQ's one
k, k = 13 the next). **F-14 stays pinned and on record and never runs** (E-395 (3)): its calibration did not pass
(E-394) and is not rerun as is, so its section 16 refuses its run 1; no bar was read for F-14, no offer counted and no
trade of 2020-2023 computed, so F-14 read nothing this file must treat as read.

## Changes from F-14 (each with its reason; everything not listed here is F-14's text, carried)

**Why.** F-14's calibration (E-394) failed only its one-sided mean check at w = 2 in W1 and W2. The cause is the
declaration, not the build (E-395 (1)): section 17's worlds hold a drift fixed within a session (W1) or a week (W2,
W3) and draw the side by a fair coin, so the price is a mixture of drifted walks; for a bracket whose target G lies
beyond its stop L, the gross given a drift m toward the target is f(m) = m E_m[tau] / L in R (optional stopping on
X_t - m t), and f(m) + f(-m) = m (E_m[tau] - E_{-m}[tau]) / L > 0 for every m != 0 -- a drift toward the far target
holds the trade longer than the same drift toward the near stop -- so the null mean of the excess is positive at
w = 2 whatever r0 is. At G = L the reflection X -> -X maps the two barriers onto each other, so E_m[tau] =
E_{-m}[tau], f is odd and the premium is exactly zero. On real bars the same convexity would score trend persistence
as trigger edge at w = 1.5 and 2 (E-395 (2)). The operator ruled: a new family that screens triggers at w = 1 only
(E-395 (3)); which reward-to-risk is traded stays with per-phase R:R (Q-203c), judged on the journey's driftless redraw.

1. **The brackets: w = 1 only at each k** (section 5). F-14's 2 x 3 = 6 brackets (k in {k_1, k_2} x w in {1, 1.5,
   2}) become **2 x 1 = 2** (k in {k_1, k_2} x w = 1): the target is floor(1 x stop) = the stop, in whole ticks.
   k_1, k_2 and their stage A rule are unchanged; the resolution ceiling is computed at w = 1 only, k\*(1). *Reason:*
   E-395 (1), (3).
2. **Every bracket-dependent count recomputed** (sections 0, 2, 6, 8, 10, 15, 16, 17), each with its arithmetic:
   - **settings** (not bracket-dependent): 4 + 24 + 8 + 8 + 6 + 4 + 4 + 4 = **62**, unchanged;
   - **variants**, setting count x 2 brackets: `pdhl` 4 x 2 = 8; `vwap` 24 x 2 = 48; `sweep` 8 x 2 = 16; `p14` 8 x 2
     = 16; `rl3` 6 x 2 = 12; `gap` 4 x 2 = 8; `ext` 4 x 2 = 8; `vsurge` 4 x 2 = 8; in all 8 + 48 + 16 + 16 + 12 + 8 + 8
     + 8 = 62 x 2 = **124** (F-14: 62 x 6 = 372); **exposed 124, confirmable 0**, m_conf = 0 (section 2's rule is
     bracket-free: a variant's exposure is its setting's);
   - **the third text's confirmable sides** (section 2's history): 10 settings (`vwap`'s session-anchored `revert`, 3
     values of b x 2 events = 6; `sweep`'s `fade` at `on`, 2 values of W; `rl3`'s `fade` at `on` and at `rn100`, 2),
     so 10 x 2 = **20** variants here (F-14: 10 x 6 = 60);
   - **k_cells** (section 8) = 62 x 2 = **124**, and **the variants ledger** (`results/variants.jsonl`) holds 124
     rows (F-14: 372);
   - **N_list = 4, unchanged**: the list's size is the lead's "top few", at most one pick a category and only the six
     new categories listable (change 12), so at most min(4, 6) = 4; no bracket enters it. **Every alpha built on it is unchanged:** LB's one-sided level 0.025 / N_list =
     0.025 / 4 = 0.00625, its t\* the 1 - 0.00625 quantile; the later exam's planning level the same (section 10);
   - **section 10's "every variant counted" row** (the formula's known answers): m = 124 (F-14: 372): z_{1 -
     0.025/124} = 3.538, the known answer; n_req(124, 1) = ((3.538 + 0.842) / 0.04)^2 = **11,988**; the w = 1.5 and
     w = 2 columns are dropped; the m = 1 and m = 4 rows are unchanged (they are w = 1 rows already);
   - **run 2's picks:** at most 8 (one a category), unchanged; each pick now at (k, 1), one walk a pick-session;
   - **the freeze** (sections 9, 16): at most 8 picks, unchanged; its bracket fields per session are k_1, k_2 and
     k\*(1) (F-14: k\*(w) at three w);
   - **section 15's staged fallback**, were it ever needed: stage 1 reads 62 settings x 1 bracket (k_1, 1) = 62
     variants; stage 2 the other bracket (k_2, 1) of each category's best four settings, 8 x 4 x 1 = at most 32 (every
     category has at least four settings); at most 62 + 32 = 94 of the 124 (F-14: 62 + 8 x 4 x 5 = 222 of 372);
   - **the calibration's cells** (section 17), with W4 of change 11: (world, bracket) cells W1 x {1} + W2 x {1} + W3 x
     {1} + W4 x {1} = **4** (F-14: 2 + 2 + 1 = 5); replicates 4 x 2,000 = **8,000** (F-14: 3 x 2,000 = 6,000, each W1
     and W2 replicate read at two brackets); the null-mean pilot's cells c = 0, 1, 2 (W4 is read uncentred, no cell),
     so stream 6 draws i = c R_0 + j over 3 x 2,000 = 6,000 indices (F-14: 5 x 2,000 = 10,000); **streams 8** (F-14:
     7; stream 8 W4's replicates); the declared statistic's pass-line checks: W1 and W2 at w = 1 x (2 rate levels + 1
     mean check) + W4's mean check = 3 + 3 + 1 = **7 checks** (F-14: 4 x 3 = 12); the mutations' reads: (i) and (iv)
     in W1, (ii) in W2, (iii) in W3, (v) and (vi) in W4, each at w = 1 = 2 + 1 + 1 + 2 = **6** (F-14: 2 + 1 + 1 + 2 =
     6; this draft's revision round 1: 5, before mutation (vi) of change 16).
   *Reason:* the counts follow the bracket set (change 1).
3. **Section 9's null-mean argument restated for G = L, under any drift law** (sections 9, 10, 17). F-14's argument
   held only for a driftless price; this file's **pair argument** shows, on bars and with the walker's own rules, that a
   long and a short entered at the same bar and price have a summed gross at or below zero on every path when the
   target equals the stop, so the null mean of e is at or below zero whatever the drift's law when the side is a fair
   coin independent of the path (or the path's law is symmetric under reflection and the side independent of it), and
   the side-balanced mean's at or below zero for any side rule independent of the path; it says exactly which
   exit-cost asymmetry is allowed (the stop's extra tick, the flatten's two: any exit charged more than r0's least) and
   why it can only lower the mean. It is stated for side-free entries (`market`, `scheduled`), with one sentence each on
   tickets and on `limit` entries, whose pair is unproved (the red team's m-2). On real bars a trigger's side is not a
   coin, which change 11 answers. *Reason:* the brief's item 2; E-395 (1).
4. **E-395 (4)'s second-order point** (section 9 (e)): the bars' sub-steps with stops booked at the stop price are
   shown nil at w = 1 for each trade (the pair argument books both barriers at their prices on both sides and uses no
   martingale property); two residuals are named -- an unread flatten bar gapped beyond a barrier (absent from the
   calibration's worlds; reported beside on real bars) and the book's later trades of a session (checked net of the
   exit-cost offset by the calibration's W1 and W4 mean checks, not bounded; the shift is rare, not small; W1's
   first-trade and later-trade gross reported beside: the red team's m-1 and m-8). *Reason:* the brief's item 3.
5. **Section 17's calibration at w = 1 only**: W1 and W2 trade the 20-tick stop at w = 1 only (W3 already did); the
   pass line reads W1 and W2 at w = 1; mutations (i) and (iv) are read at w = 1 only; the null-mean cells are the
   three of change 2. **Kept unchanged:** the worlds W1 to W3 and their laws, W1's pilot rule (read at w = 1 already),
   s_W's rule (stream 7, read at w = 1 already), the streams 1 to 7 and their roles, R = R_0 = 2,000, R_P = 200, the
   bands, the four mutations (i) to (iv) and their worlds (now applied to e_bal, change 11; W4, stream 8 and mutation
   (v) are added by change 11, W4's flip and mutation (vi) by change 16). The words "synthetic driftless worlds" are
   corrected to what the worlds
   are -- mean-zero drifts and a fair-coin side -- which changes no world; W2's and W3's side, one fair coin a week (the
   build's reading of F-14, accepted under E-387 (2)), is written as declared, since section 9 (b) rests on it.
   *Reason:* change 1; nothing else is forced.
6. **A fresh seed block** (section 14): the streams and keys are F-14's, but the block is new, written by the
   gatekeeper at the pin and found nowhere else; F-14's block is not reused. *Reason:* F-14's calibration has drawn its
   block's streams 2 to 7 and its w = 1 lines are on record (E-394); reusing them would pin a calibration whose result
   is already known, and a seed is never shared between declarations (worker-protocol 3a item 1).
7. **Section 15 (E-333) at w = 1 only**: the multiplier arithmetic recomputed (at most 2 books a setting-session, not
   6), and the lead's pre-pin measurement at 5be1c24 (`%LOCALAPPDATA%\stage2-extended-lead\ts_measure_5be1c24.json`,
   synthetic, its log beside it) cited by its fields, no figure typed. **The pessimistic bound (62 x 2 x 500 seconds)
   is run 1's gate; the measurement is a guide for run 1 and an upper bound for the calibration (plus W4's
   replicates); run 1's workers are set from a real-bar peak** (the red team's m-5). *Reason:* the brief's item 4.
8. **The build change this pin implies** (new section 17a): the constants and functions that restrict the bracket set
   and point the build at this file, **and, widening E-395 (3)'s "bracket set only" by the lead's ruling on B-1**, the
   e_bal statistic, its supply line, W4, mutations (v) and (vi), the list's categories, the gap rebook and the reporting items,
   each listed; the result names tied to this file (`ts15_screen_*`, the red team's m-3); Q-294b's items still before
   run 1 (m-4). *Reason:* the brief's item 5; the lead's rulings of 2026-12-10.
9. **Rulings on record since F-14's pin, carried as they bind F-14** (sections 5, 12, 13, 18): E-383's and E-387 (1)'s
   news calendars and blocks replace F-14 section 5's "build data item" paragraph, as built in the news-window loader
   (Q-294b); E-390's reporting items (Q-294b) are listed in section 12; E-385 (1) -- no pre-2020 exam; the short list
   enters the combined survey as declared inputs, labelled exposed, never credited, and the screen's variants are
   carried into that survey's count, here 124 -- supersedes F-14's later-exam clauses for this file too (sections 0,
   10, 13, 18 say where). *Reason:* the brief's item 6 ("everything else as F-14, including the reader purposes and
   the news blocks"); a declaration cites the rulings in force when it is pinned.
10. **Section 19** records that the bracket set was chosen after F-14's synthetic calibration record was read (E-394,
    E-395), and the revision's choices after the reviews and the red team's synthetic scratch check; no market outcome
    was read. *Reason:* anything chosen after a look is labelled.
11. **The side-balanced mean decides** (sections 0, 7, 9, 10, 11, 12, 16, 17, 17a; the lead's ruling on the red team's
    B-1). The pooled e_bar's null mean on real bars is first order in the market's drift times a pick's side
    imbalance; **e_bal = the mean over the half's years of (e_bar_L,y + e_bar_S,y) / 2** decides the choice, the
    ranking and the list, its SE the clustered linearisation (influence values u_d, the larger of the session and week
    forms), score (e_bal - SE) / 2, LB = e_bal - t\* SE, eligibility e_bal > 0; **K1 gains a per-side line** (at least
    50 of each side in each choice and ranking year); the pooled e_bar is reported beside. The calibration's declared
    statistic becomes e_bal in every world; **W4** is added (500 sessions, the calm sigma, a drift of +0.2 ticks a
    minute and a side long with probability 0.7 a session in 2020, flipped at the year boundary to -0.2 and 0.3 in 2021
    (change 16), the side independent of the path, stream 8, read uncentred by the mean check); **mutation (v)**, the
    pooled e_bar in place of e_bal, must fail W4's mean check (and mutation (vi), change 16). Counts in change 2.
    *Reason:* B-1 (blocking: false pass); the challenger's Q2 item 2, subsumed.
12. **The list's categories** (sections 0, 7, 8, 9, 13): only the six new categories take list places; `p14`'s and
    `rl3`'s picks are read, reported with the place the rule would give them, never listed, since both enter the
    combined survey as declared there (E-385 (2)); N_list stays 4 (at most min(4, 6)). *Reason:* the challenger's Q3
    item 2 (a listed `p14` or `rl3` pick conflicted with section 13).
13. **The list described honestly; what one to one cannot see** (sections 0, 8, 13): the list is a cheap filter on
    clearly negative picks ordered largely by supply, a lead worth no credit until the sealed years since the journey's
    redraw gives direction none; section 0's false sentence ("a positive reading can only come from the trigger")
    replaced; persistence-timing triggers are invisible at w = 1 by design and need a paired baseline (a possible later
    family). Notes 7 and 8 of the challenger get a sentence each in section 9. *Reason:* the challenger's items 1, 5,
    6, 7 and 8.
14. **The gap rebook and its flag** (sections 0, 7, 9, 12, 16, 17, 17a; the lead's ruling of 2026-12-10). The walker
    books a stop exit at exactly S ticks even on a bar that opened beyond it (Stage 2's convention, kept for the
    identities); beside each pick, the count and share of such exits, and e_bal recomputed with them booked at the
    bar's open plus the stop's slippage tick (the entries' `walker.Fill.gap` form); a listed pick whose e_bal falls to
    zero or below under it is flagged "gap-sensitive". No count changes (a reported column and a flag). *Reason:* the
    lead's ruling.
15. **The red team's minors** m-1 to m-8: residual 2 "checked net of the exit-cost offset", the shift rare, not small,
    W1's first-trade and later-trade gross beside (m-1; sections 9, 17); the pair restricted to side-free entries,
    tickets and `limit` entries one sentence each, case 3's mirror hypothetical (m-2; section 9); the result names
    `ts15_screen_*` (m-3; section 17a); Q-294b's items before run 1 and `ts_screen` meaning both files (m-4; section
    17a); the pessimistic bound governs (m-5; section 15); H4's as-traded P-14 reading in the ledger (m-6; sections 2,
    18); the eight-digit block and the search's exclusions (m-7; sections 14, 18); "the LF sha256 of this file, as its
    pinning row carries it" and change 4's wording (m-8; section 17a, change 4). *Reason:* the lead's ruling 3.
16. **The red team's re-read minors n-1 to n-5 and its note** (revision round 2; the lead's rulings of 2026-12-10, the
    brief `docs/briefs/Q-296-rev2_2026-12-10.md`). No deciding rule changes; nothing is read.
    - **n-1, the holding-time drift channel** (sections 0, 9 (f), 12, 17a item 5, 18 item 12): e_bal balances the
      sides' counts, not their exposure, so drift entering through a difference between the sides in time held per
      unit of stop is not cancelled by it; one sentence names it in section 0 and in 9 (f), section 0's "a side lean"
      becomes "a lean in the number of long and short trades", and three beside columns are declared per pick, side
      and year -- the mean minutes held, the mean minutes held over the stop, and the year's drift -- shown beside,
      never deciding. No sizing from bars is added. *Reason:* n-1 (a channel unnamed; the lead's ruling: apply).
    - **n-2, W4 flips at the year boundary; mutation (vi)** (sections 7, 9 (d) 2 and (f), 17, 17a item 7, 18 item 20,
      19): W4's drift and lean are +0.2 ticks a minute and 0.7 in 2020 and -0.2 and 0.3 in 2021, so the declared
      per-year e_bal and a balance over the whole half differ there; **mutation (vi)**, e_bal balanced over the half
      instead of year by year, must fail W4's mean check; e_bal's hand-computed test takes a long share that differs
      between its two years and duplicates one side in one year. Counts: the mutations' reads 5 -> 6 (change 2,
      section 17, 17a item 7); no other count moves (the pass-line checks stay 7, W4's cells, replicates and stream
      unchanged). *Reason:* n-2 (a half-level build error passed every check; the lead's ruling: the "better and free"
      option).
    - **n-3, wording** (sections 0 and 9 (d)): "exactly zero" in section 0 becomes "at or below zero on bars"; 9 (d)'s
      heading drops "and bounded". *Reason:* n-3 (m-8's residue).
    - **n-4, the calibration gate before run 1** (section 17a's "Still before run 1"): run 1 refuses unless this
      file's calibration record verifies by its manifest, records passed, prereg F-15 and this file's seed block; a test
      on a planted failed record. Declared only; built in the build round. *Reason:* n-4 (the gate existed in words
      only, and the rename moves its target).
    - **n-5, a note on the linearised SE** (section 9): approximate when one side's trades fall in few clusters; it
      affects the ranking score only, slightly. No method change. *Reason:* n-5.
    - **The note on run 2's `p14` and `rl3` rows** (section 9's ranking rule): the combined survey's declaration is
      pinned before this file's run 2 reads them, or it states that it is not, and why. *Reason:* the red team's note
      (search-year selection, the survey's to count).

**What did not change:** the hypothesis and its categories (section 1); the exposure rule, the ledger and the empty
confirmable set (section 2, with H4's reading added to its list); the contract fit and conduct (section 3); the years
(section 4); the entries, latency, windows, book, walk and costs (section 5; the walker's stop booking included -- the
gap rebook is a reading beside, change 14); every category's settings (section 6); the clustering's form (session and
ISO week, the larger deciding), the choice and ranking rules' shape (one pick a category on the choice years, ranked
once on the ranking years by the one-standard-error lower bound) and r0 (section 9) -- **the statistic itself changes**
(change 11); the kill lines but for K1's per-side line (section 11); the reported items (section 12, with E-390's and
the beside items of changes 3, 4, 11, 14 and 16); what a fail means (section 13); the run order, freeze and refusals
(section 16), with this file's id and names; the reader purposes `ts_choose` and `ts_rank` (Q-294b).

**F-14's brief and the rulings it answered, carried here as written** (ruling 4's "brackets" are this file's two,
and ruling 7's later exam is withdrawn by E-385 (1), change 9). Q-280's brief (the lead's, 2026-12-07), then the
lead's messages of the same day carrying the operator's rulings, then the lead's rulings on the red team's read, each
answered here:

1. **Categories and grids** (the operator) -- each trigger is a category with a declared grid of variants; each
   category's best variant is chosen on 2020-2021 by a declared rule and read once on 2022-2023, which the choice never
   read; only holding categories go forward; a staged grid if the brute force is too big (sections 6, 8, 9, 15).
2. **The news rule and the accounts** (the operator; the lead's default) -- Topstep's Tier 1 window (key
   `tier1_news_window_bounds`, wt/wt-firms 8e979fe, article 13613539, read 2026-12-06), five minutes either side of
   every other scheduled release in the calendars of section 5, and five accounts in total, evaluations and funded
   together (section 5).
3. **Latency by entry type** (the operator) -- a market order chasing an alert takes L = 5; a resting order at a level
   marked before the alert is latency-free (section 5, and each category in section 6).
4. **Brackets and entries as counted variants** (the operator) -- each category screened at a small declared set of
   brackets and its natural entry types, all counted; a trigger carried with its best (bracket, entry) pairing chosen
   on 2020-2021; the picks frozen and pinned by sha256 before any 2022-2023 outcome is read; a failed confirmation
   removes the category (sections 5, 9, 13, 16).
5. **The lead's rulings on the red team's read** -- the confirmation counts the picks it confirms, not the grid
   (section 8); cross-fitting is described, not adopted (section 18); more years stay an option, quantified (section
   18); the opening-range breakout is out (section 2); the brackets' k values are computed on 2020-2021 only (section
   5); the news calendars named (section 5).
6. **The lead's rulings on the red team's re-read** -- the exposure rule applied consistently, the safe side taken on
   every doubt (section 2); r0 charges every exit only the least cost it can have, with no volatility input (section
   9); the calibration's mutations, worlds and mean check as the re-read specifies (section 17); the freeze row pins
   run 1's manifest, every frozen field is recomputed, and the once rule binds each category (section 16).
7. **The lead's ruling on the red team's fix check** (the safe default; the operator told under E-326) -- **every
   variant is exposed** (S1's `glbx` and `pday` rules in the ledger; the mirror's exception dropped, since it saves
   nothing), so nothing is confirmable on 2022-2023 (m_conf = 0) and **the screen is an exploratory ranking**: its
   output is a short list of at most four triggers, its size and rule pinned now (sections 2, 8, 9 and 13);
   confirming a listed trigger moves to a later, separate, read-once declaration on pre-2020 NQ under the operator's
   ruling E-375 (1) and Stage 2 D-271's era rule, behaviour in R only, never a money step, its data source open
   (section 18); the calibration's rate checks read the excess centred on each world's null mean (section 17); the
   reference design pinned by blob ids (section 5); section 10's figures stated as upper bounds; run 2's recompute of
   stage A's fields a separate ledgered read (section 16).

**Ruling 7 supersedes rulings 1, 4 and 5 wherever they speak of confirming on 2022-2023:** a pick is still chosen on
2020-2021 and read once on 2022-2023, but that reading ranks; it confirms nothing, removes nothing from the survey and
credits nothing.

**Why the family template and not the design-search template.** This text follows the section order of
`prereg/TEMPLATE_family.md` (supply gates before any outcome, a choice block then a block read once, its kill rules
and its count), adapted, with the years and ledger wording of `prereg/TEMPLATE_design_search.md` section 2. The
design-search template does not fit: it declares a journey survey under zero edge (the lever space, the redraw, the
three-way test, the composite, the pass line, the deciding-files line, the membership event), and a trigger screen has
none of these -- it reads trades on the real path, direction kept, and hands candidates to a survey. Its headings would
also mark this file as a design search (`tests/test_design_search_template.py`'s T-1 scan), and a design search of
Topstep on NQ is a candidate **member search** of the held-out test (the design-search template section 2); this
screen must never be one. The family template's judged-block line is not carried: the screen has no judged block and
the file carries no `Judged-block reads:` line.

---

## 0. In plain words (for the operator)

**What it does.** It tests whether a trigger -- a rule that says "trade now, this way" -- wins more often than chance
on NQ, before any trigger enters the full survey. Each trigger is a **category** with a small grid of settings (for
the VWAP reversion: the anchor, the band's distance, the entry event, the side), each traded with its natural order
types (a market order five minutes after the alert, or an order resting at a level known in advance, which needs no
wait) and at two brackets (the stop at two widths of the recent daily range, the target always equal to the stop: one
to one). Every setting, entry and bracket is written below before any data is read: eight categories, 62 settings, 124
variants in all. All trade on the real price path with the news windows, one position at a time and at
most one trade a day on each of five accounts.

**Why one to one only.** F-14, this screen's first text, also read targets at one and a half and two times the stop.
Its own check on made-up prices showed that a wider target earns on average from any trend that lasts a session or a
week, even when the side is a coin toss: the trend carries the winners further than it carries the losers. At one to
one that trend-persistence effect is at or below zero on bars, whatever the trend (section 9 shows why). One drift effect remains
at any target: a trigger whose trades lean to one side earns from the market's net move in the year it leans with it
(more longs in a rising year). So the screen does not judge a trigger by its average over all its trades; it judges
the average of its long trades' result and its short trades' result, weighted equally, year by year (the side-balanced
mean, section 9 (f)), which a lean in the number of long and short trades riding a year's net move cannot lift. It
does not cancel the drift entering through a difference between the sides in time held per unit of stop (long trades
held longer, for their stop, than short ones, or the reverse, earn the year's net move in proportion to that
difference); that channel is shown beside each pick, never deciding (section 12). Which reward-to-risk the user trades
is decided later, by the journey's own rules (per-phase R:R). **What one to one cannot see, by design:** a trigger that
only says "today will trend" and carries no side would earn at wider targets even with a coin for its side, and shows
nothing here; seeing it needs a paired long-against-short baseline at each target, which the operator did not choose
(E-395 (3)), so it stays a possible later family.

**What it already knows.** Every one of these triggers was studied before on these same years, directly or through a
side very close to its own (Stage 2's breakout and level atlases, its momentum, since-the-17:00-open and gap rules, its
opening-range filters). So for every variant -- all 124 of the 124 -- 2022 and 2023 are not fresh, and a good reading
there cannot count as proof. Every variant is read and reported, labelled "exposed: not a confirmation". Nor did the
earlier work make the fades and reversions look worse on these years: Stage 2's trend-following sides grew less than
the coin plan on 2020-2023 and more only later, so a fade could ride that era here.

**How it ranks.** On 2020 and 2021 only, each category's best (setting, entry, bracket) is picked by a fixed rule: at
most eight picks, one a category. Those picks are written into a file whose fingerprint is recorded in the log before
anything of 2022 or 2023 is read; the runner refuses to read those years until then, reads them once, and a crash spends
the reading. The picks whose side-balanced mean over 2022 and 2023 stays above zero, each year passing the supply and
safety lines (at least 100 trades in each ranking year, and at least 50 of each side), are ranked by a fixed rule, and
the first four at most make **the short list** (section 9's rule governs these words). `p14` and `rl3` are read and
reported but never take a place on the list: they enter the combined survey anyway (E-385 (2)), so the four places go
to the six new categories. Nothing on it is called confirmed: it is a list of leads, not a finding. Nothing from 2024
on is read.

**What the list is, honestly.** Two years cannot tell a two-point trigger from none (below), so among triggers with no
edge up to about half would pass "above zero" by chance, and the ranking then orders them mostly by how many trades they
have, since more trades mean a smaller error. The list is therefore a cheap filter that drops clearly negative picks,
ordered largely by supply -- a lead, not a ranking of skill. And the journey's own score redraws every trade at the
bracket's no-edge odds, so a listed trigger's direction earns it no credit there; a "yes" here is worth nothing until
the sealed years (2024-2026) are read, and a "no" says little. One more caution travels with each listed trigger: the
walker books a stop at its price even when the market jumps past it, which a real stop order would not get, so each
listed trigger is flagged if booking those jumps at the real price would erase its lead (section 9).

**After the list (E-385 (1)).** F-14 planned a later exam of each listed trigger on NQ before 2020; the operator
withdrew it (E-385 (1)): 2024-2026 stays sealed and is the one deciding test. A listed trigger enters the combined
survey as a declared input, still labelled exposed and never credited as edge, and the screen's 124 variants are
carried into that survey's count. No older data is read. The text below keeps F-14's planning of that exam (sections
10, 13 and 18) for the record only; where it speaks of the exam, E-385 (1) governs.

**What it can and cannot see (section 10).** At the size the operator fixed, telling a 47 % trigger from a 45 %
trigger at one to one takes about 4,900 independent trades for one trigger tested alone, and about 7,000 for each of four listed triggers tested
together. Two years hold about 490 trading sessions; at five trades a day at most, a variant has at most about 2,440
trades there, and trades on one day are not independent. **So 2022-2023 could not confirm a two-point edge even were
they fresh.** With four listed, 2,440 independent trades would detect about 3.4 points of win rate and 488 about 7.6
(section 10 gives the formula).

**What a fail means.** A pick whose side-balanced mean over 2022-2023 is not above zero, or that fails a supply or
safety line in either year, is not listed; nothing of it is rerun, re-tuned or re-chosen. If the list is empty, nothing goes on to the
combined survey from this screen, no older data is read, and the survey keeps its two triggers (`p14` and `rl3`) as
declared. The screen removes nothing from the survey.

## 1. Hypothesis: the mechanisms, their sources, each sign stated in advance

The screen tests eight mechanisms. **No sign is assumed:** each category carries both sides (the break and the fade,
the reversion and the continuation) as counted variants, because the published evidence goes both ways on index
futures and none of it is on NQ in these years with these brackets. A mechanism with no published source is said to be
untested.

| category | the mechanism | sources | sign stated in advance |
|---|---|---|---|
| `pdhl` | stop orders cluster beyond the prior session's high and low; a cross triggers them | Osler 2003, *Journal of Finance*, "Currency orders and exchange rate dynamics"; Osler 2005, *Journal of International Money and Finance*, "Stop-loss orders and price cascades in currency markets" (currencies, not NQ) | none: both sides counted |
| `vwap` | execution algorithms benchmarked to VWAP pull price back toward it; a stretch far from it can also mark a trend | Berkowitz, Logue and Noser 1988, *Journal of Finance*, "The total cost of transactions on the NYSE" (the VWAP benchmark); untested on NQ here | none |
| `sweep` | a run beyond a visible level that fails (a close back inside) leaves the triggered stops filled and the move spent | Osler 2005 (above), the cascade's reversal; untested on NQ here | none |
| `p14` | Stage 2's 30-minute-bar breakout timing (`brk30`) | Stage 2's registered P-14 (its trades redrawn there; its direction never credited) | none |
| `rl3` | resting tickets at pre-session levels: the break and the fade at the level itself | `prereg/DRAFT_F-RL3_resting_levels.md` section 1 (the F-01 and F-02 lineage) | none |
| `gap` | the overnight gap against the prior regular close fills or extends after the open | untested on NQ here (the feature library's `gap`) | none |
| `ext` | a move far from its trailing hour's mean reverts or continues | untested on NQ here (the feature library's `ext_ma60`) | none |
| `vsurge` | a volume surge with a sharp five-minute move carries or reverses | untested on NQ here (the feature library's `vol_5`, `ret_5`) | none |

## 2. Prior exposure, the confirmable set and the held-out read ledger

**The rule.** The screen's two halves lie inside the search years, so "fresh" here means unread for direction before
this file. **A variant is exposed** when, before this file is pinned, one of two grounds holds for it (each taken on
its safe side wherever its reach is in doubt, the lead's ruling on the re-read's RB-1):

1. **The same side, read** -- a reading of directional outcomes on data covering 2022-01-03 to 2023-12-29 exists for a
   side equal or very close to the variant's own side, at any moment and whatever filter the variant adds (the `gap`
   precedent: S3 read the gap's sign as a side at P-16's marks, with no threshold and not at this screen's 09:00
   entry, and that exposes `gap`). A two-sided reading of one side is a reading of the other (A4's convention, the
   fade's lift minus the follow's, Stage 2 D-553; S1's "follow and fade one two-sided test", D-578 (3)), so both sides
   of a feature so read are exposed.
2. **The follow effect** -- a follow-direction side (`break`, `follow`, `continue`, `with`) whose event is a move
   beyond a reference (a level, a range's extreme, a band): Stage 2 read the follow-the-breakout effect three times
   on this window and closed it to re-testing (D-555, D-580, D-588, D-592: "re-testing it on that window would reuse
   hypotheses already seen"; the RL3 lineage's ground for dropping `break` at `on` and `pdc`, E-022).

And a variant the lineage already counts spent is exposed. **An exposed variant is read and reported, labelled
"exposed: not a confirmation"; it can never hold, never takes a forward slot and has no creditable bound** (sections 9
and 13; the short list of section 13 is not a forward slot: under E-385 (1) its triggers enter the combined survey as
declared inputs, labelled exposed and never credited). The exposed set is fixed at the
pin, variant by variant (section 6.9's column): **it is every variant, so the confirmable set is empty.** A reading on
data its exposure did not cover could confirm an exposed variant; this screen has none (section 18 item 1 (d)).

**The mirror's exception of the third text is dropped: it saves nothing here** (the fix check's FB-1). It kept a side
confirmable (a) where nothing else exposed it, or (b) where its only prior reading found the effect running against
it. Neither holds for any variant: (a) ground 1 through S1 reaches every side it saved (the `sweep`, `vwap` and `rl3`
rows below); (b) S1's `glbx`, `mom30`, `mom60`, `mom120` and `rng60` rules found nothing either way (D-580 (1)), and
the follow sides that survived S1 grew less than the coin plan on 2020-2023 and more only on the later span (D-580 (5)
and (6); S3's follow candidate was "on 2020-2023 only slightly above", D-588) -- on the span holding 2022-2023 the
reading did not run against the fades; if anything it ran their way, which is what exposure guards against. Whether
such an exception holds on pre-2020 NQ was left to the later exam's declaration, withdrawn by E-385 (1) (section 18).

**The ledger, by category** (searched 2026-12-07: Stage 2's vendored `DECISIONS.md`, its configs, the RL3 draft's
sections 2 and 9 and this repository's decision log and result manifests; no result body read).

| category | prior reading, its window and its row | ground | exposed variants |
|---|---|---|---|
| `p14` | Stage 2's P-14, chosen and registered on Stage 2's whole development window through mid-2026 (F-13's section 0); A4's `brk` at k = 30 (Stage 2 D-550, read D-555: NQ 2020-01-01 to mid-2026); in this repository, `results/f13_resolution_map.csv` (trigger-side flatten counts by year) and Q-263's walk logs (real-path stop and target counts, 2020-2023) read direction weakly | 1, 2 | all 16 |
| `pdhl` | A1's prior day's high and low break, five bars late (Stage 2 D-460, screened and rescreened D-469 on the development days) and A4's `pdhl` at entry delays 0 and 5, follow and fade one test (D-550, D-553, read D-555, NQ 2020 to mid-2026) | 1 | all 8 |
| `sweep` | the same A1 and A4 readings of the `pd` level (both sides, ground 1); at `on`, the overnight high and low were never read as a level by Stage 2 (F-02 section 2, searched 2026-11-15; the RL3 draft section 2), but a `follow` after the sweep trades the break's direction at that extreme (ground 2), and **both sides at `on` are S1's `glbx` side, or its fade, at their own moment** (D-578 (3), read D-580; NQ 2020-01-01 to mid-2026): the overnight high is the highest price of the bars stamped 17:00-08:29, so at or above the 17:00 open, and a close back just inside it is above that open on all but a rare edge (and below it at the low), so the `fade` sells where `glbx` says buy -- minus `glbx`'s side, ground 1's "at any moment" (the fix check's FB-1) | 1; 2 at `on`'s `follow` | all 16 |
| `vwap` | ORB6's VWAP filter: the side of the Globex session's VWAP from 17:00 CT at the opening range's close, on ORB trades (Stage 2 D-276, D-278, `config/orb6_grid.yaml` `state: vwap_with`; scored D-280, read D-281, NQ to June 2025) -- the `day` anchor's side (ground 1); at the `session` anchor, a `continue` past a band is a follow beyond a reference (ground 2), and FV2's continuation entries at the open (D-283, D-286, NQ through June 2025) read that side; **the `session` anchor's `revert`** takes the side -sign(c - VWAP_session), the mean anchored at 08:30: at an alert near 09:30 it is `ext`'s side up to the weights (a volume-weighted against a plain mean of the same hour's closes), later in the morning the fade of S1's `mom60` and `mom120` sides (D-578 (3), read D-580) -- at least as close as `ext`'s row below calls exposure (ground 1; FB-1). The open-reversion model (D-124, D-125, `config/open_reversion_nq.yaml`: NQ 2009-06-01 to 2014-05-27) and IM2's VWAP (D-193, D-202, NQ 2009-06 to 2019) are priors, no exposure of these years | 1; 2 at `session`'s `continue` | all 48 |
| `gap` | program S's batch S3: the overnight gap and the regular-hours gap as a side all day, follow and fade one test (D-586, read D-588, NQ 2020 to mid-2026); ORB6's `gap_with` and `overnight_with` states (`config/orb6_grid.yaml`, D-278 to D-281); the opening-gap reversal (D-105 to D-112) read ES 2009-06 to 2014-05 only, a prior | 1 | all 8 |
| `rl3` | the RL3 lineage (E-022; the RL3 draft section 2, item 2): `break` at `on`, `pd` and `pdc` spent by Stage 2's reads (D-555's and D-592's follow effect; F-02's G1 at `pdc`), `pd` being `pdhl`'s here; `break` at `rn100` is a breakout follow (ground 2; the lineage keeps it only behind its C1' line, which this screen has not); **`pdc`'s `fade`** takes its side from sign(P_ref - pdc), P_ref the close of the bar stamped 08:29 (`triggers.RL3Tickets`) -- the gap's sign S3 read (ground 1; the RL3 draft's G1: "the fade at `pdc` carries no level claim"); **`fade` at `on`** is minus S1's `glbx` side at the fill, as `sweep`'s is; **`fade` at `rn100`** takes the side -sign(c - P_ref) at the fill, the fade of the move since 08:29: S1's `mom60` exactly for a fill at 09:29 and `mom120` at 10:29, very close to `mom30`, `mom60`, `mom120` and `rng60` between (ground 1; FB-1); Q-213's early look at `rl3_pd_fade` (E-291) ran under zero edge, at `pd` | 1; 2 at every `break` | all 12 |
| `ext` | program S's batch S1 read fifteen sides at P-16's offer marks, follow and fade one test (D-578 (3), read D-580, NQ 2020-01-01 to mid-2026; `vendor/stage2/config/search_program.yaml`): momentum over 1 to 120 minutes, `glbx` (the move since the 17:00 CT open), `pday` (the prior session's direction, one side all day), the position in the last 15 and 60 bars' range and the latest 5- and 15-minute breakout's side; `ext`'s side, sign(c - MA60), is very close to the 60-minute momentum and range-position sides, and no reading found either running against one side | 1 (the safe reading) | all 8 |
| `vsurge` | S1's five-minute momentum (above): `vsurge`'s side is `ret_5`'s sign, filtered by volume (the `gap` precedent: a filter does not excuse a side); the volume states read: ORB3's and ORB5's relative-volume filter (`relative_volume_min`, `config/orb3_search.yaml`, `config/orb5_grid.yaml`, NQ to June 2025) and D-128's volume surge (2009-2014, a prior); S3's range-expansion bar's body sign (D-586, D-588) beside | 1 | all 8 |

**Totals:** 124 exposed variants, 0 confirmable: every category is wholly exposed and read beside only, and m_conf =
0 (section 8). The 20 variants (10 settings; 60 at F-14's six brackets) that F-14's third text kept confirmable (`vwap`'s session-anchored `revert`, `sweep`'s `fade` at
`on`, `rl3`'s `fade` at `on` and at `rn100`) are exposed by ground 1 through S1, a reading the third text's ledger
omitted.

**Other reads, none an exposure.** F-01 (E-003; withdrawn under E-007 (a), k = 10 spent) and F-02 (E-094 (3) (b)) read
nothing. F-03 (k = 12 spent; E-192) read 2021-2023 for the opening's timing at P-16's coin side, by volatility states:
no trigger of this screen. Family B (`prereg/DRAFT_F-B_multifeature.md`, parked, E-208) was never pinned or run. FV1 to
FV3 (D-283, D-286, D-298; NQ through June 2025: continuation against reversion at session opens toward a fair value,
breaks of structure and displacement candles) are related reads, counted above where they touch a side. S1's `pday` (the
prior session's direction, one side all day) is a read side no category here trades (none takes its side from the prior
session's open-to-close move); it is in the ledger above and would expose a category that did. S2 (D-578, read D-582;
the state-gated coin) gated P-16's coin by volatility and trend states and read no side: no exposure. The brackets' k
range and resolution map (`results/s1_range.csv`, `results/f13_resolution_map.csv`) are not read by this screen: it
recomputes both on 2020-2021 (section 5). **F-14** (E-381) read no bar: its only run is its calibration on synthetic
bars (E-394), so it exposes nothing. **H4's as-traded reading of P-14** (`prereg/H4_rebaseline.md`, H4-A: P-14's
registered side unreflected on the search years, collected after F-14's pin, E-386 to E-393) is a reading of `p14`'s
side, already exposed: it changes nothing here and is listed for the record.

**The pin-order condition.** This file is pinned **before** any real-path, per-year or per-side reading of a
2022-2023 outcome of any of its triggers is produced or read, Q-279's practice round included. The pinning row states
that none exists beyond those listed here (the lead's check of `results/`, the read ledger and the worktrees'
outputs), stated again at this file's pin -- Q-281's supply probe (E-386) and H4's as-traded P-14 reading (above)
ran after F-14's pin, and the lead's check says whether the probe holds any per-year or per-side outcome of a trigger
here (a count of offers exposes nothing).
**A reading of a kind exposes that kind**, at the pin and never after: a reading of `rl3` at one level kind
exposes that kind's variants, not the others. Q-279's pooled 2020-2023 resolution shares and its in-memory
trigger-side walks of `p14` and of `rl3` at `pd` are readings of `p14` and of the `pd` kind (`pdhl` here), both
already exposed, as every variant is.

**The opening-range breakout is out.** Stage 2 D-281 closed the 08:30 NQ opening-range-breakout branch under the
operator's own stopping rule (D-277), and E-007 (b) keeps `or30` out of any level family; it re-enters only by a new
family after an operator's row reopening it. Nothing in the screen is a rule "defined on or triggered by the opening
range" (E-036 M3-2's definition): `vwap`'s session anchor holds the opening's bars inside its average without being
such a rule, and is disclosed here as E-036 asks.

**The held-out read ledger** (CHARTER 3.6 (b)), each "written after this reading; no figure cited": Stage 2's P-14 read
NQ through mid-2026 (`p14`); Stage 2's A1, A4 and program S read NQ through mid-2026 (`pdhl`, `sweep`, `vwap`'s
session-anchored `revert`, `gap`, `rl3`, `ext`, `vsurge`); ORB3 to ORB6 and FV1 to FV3 read NQ to June 2025 (`vwap`,
`gap`, `vsurge`). While a variant so read is carried, the held-out test prints its level nominal for it (E-203 S-2's
form). This screen adds nothing to the ledger.

## 3. Contract fit and conduct (CHARTER section 4, item by item)

| item | the screen's answer |
|---|---|
| stops in the stop band, above the cost floor | each bracket's stop k x T(d) is refused outside `lever_space.stop_caps()` (the route's `no_trail`, `below_floor`, `above_cap`, by `survey_route.stop_on`); a refused day stands aside and is counted |
| at least five minutes from alert to order, by hand | by entry type (section 5): a market order chasing an alert goes live at alert + 5; an order resting at a level marked before the alert is published at least five minutes before it can fill (`triggers.check_latency` with the latency-free cell, `lever_space.latency_cells`) |
| one position at a time, five minutes flat between trades | the book of section 5: one position open at a time across the five accounts, `triggers.GAP_MINUTES` flat after an exit |
| at most 5 % of trades reaching the 15:10 CT flatten, overall and in every year | kill line K2 (section 11), per variant and bracket, on each half's years, a news flatten counted as unresolved |
| realised risk within 10 % on at least 90 % of trades | kill line K3 (Stage 2 D-308) |
| no entry at or before 07:35:00 CT on a BLS 08:30 day (the earliest fill the bar stamped 07:36); FOMC statement days out | `triggers.admit` (E-007 (d); CHARTER 4), in the library's own words |
| the news windows | section 5: Topstep's Tier 1 window, five minutes either side of every other scheduled release of the named calendars, and the closed window 08:30-08:59 |
| **conduct tier 1** | no hedging (one position at a time, so never two opposite positions); no simulator-fill exploitation (no breakeven move, lever S7 dropped; fills by the repository's rules); no maximum size into major news (one contract unit per trade, never inside a window); no trade copied across accounts (each trade on one account); nothing that conceals a pattern |
| conduct tier 2 modelled and off; tier 3 priced, 0 % denial in any verdict | the screen reads trades, no account outcome; tiers 2 and 3 belong to the survey |
| firm rules only from the verified ledger or a row verifying them | every rule read by its key; `tier1_news_window_bounds`, whose status is `changed`, is read only through `extended.tier1_window.load()` under its adoption row (E-376 (1), the key in `ADOPTED_CHANGED`), never by `firm_terms.record_value`, which refuses it (section 18) |
| no automated or API order entry | every trigger is a hand-executable alert or a ticket placed by hand ahead of time: a time, a level, a side and an order type |

## 4. Data, years and the confirmation window (dates, fixed now)

- **Development:** NQ 1-minute bars 2020-01-02 to 2026-07-16, of which this file never reads a session after
  2023-12-29 (the reader refuses it). **This screen reads only the search years, 2020-01-02 to 2023-12-29** (E-208),
  through `extended/reader.py` (the one door).
- **The choice years:** 2020-01-02 to 2021-12-31. Every choice, threshold, quantile, cutoff, tercile and bracket value
  of this screen is computed here, and nothing else (the brackets' k values included, section 5). The first sessions
  of 2020 have no offer until the normalisers' look-back fills (atr14's 14 days, the trailing range's 20 sessions, the
  time-of-day medians' 20 days): nothing before 2020-01-02 is read.
- **The ranking years:** 2022-01-03 to 2023-12-29. Read once, by run 2 (section 16), only for the frozen picks; **no
  other variant's trade on these years is ever computed**. Every variant being exposed (section 2), their reading ranks
  the picks and confirms nothing. Run 2 is granted the bars from 2021-11-01 as look-back for the normalisers only
  (CHARTER 3.6 (d)); no trade before 2022-01-03 is computed by it. A choice reading 2022-2023 is never.
- **No embargo is needed between the halves:** every trade resolves by 15:10 CT of its own session, and no label of
  one half overlaps the other's sessions; features only look back.
- **Nothing from 2024-01-02 on is read**: not the held-out years (2024-01-02 to 2026-07-16, on
  `results/q82_judged_sessions.csv`), which the reader refuses to every purpose of this file; and never the
  confirmation window, NQ from 2026-07-17, a purchase, read only for a registered carried design (CLAUDE.md
  "Windows").
- **The volatility terciles:** each session's T_ny(d) (`trail20_range_pts` of the `ny` session,
  `extended.vol_descriptive`) cut at its terciles over the choice years' sessions -- a calendar of ranges, no outcome --
  and the same cut points applied to the ranking years.

## 5. The common execution: the entries and their latency, the brackets, the windows, the book, the walk and the costs

Every variant is traded the same way; only its offers, its entry and its bracket differ.

- **The clock and the offers** are the trigger library's (`extended/triggers.py`): an offer carries its moment (the
  alert, its decision slot, the live slot), its level and its entry type, and **its side comes from the variant's own
  rule** (`extended/trigger_sides.py`'s form: the side computed from the trigger's information, never the coin's). An
  offer is admitted by `triggers.admit` (FOMC statement days out whole; a calendar void day out; on a BLS 08:30 day no
  entry at or before 07:35:00 CT, the earliest fill the bar stamped 07:36; no order going live inside a window) and
  traded by `triggers.execute`.
- **A refused offer uses nothing.** An offer refused by `admit`, by a window or by the closed window takes no trade
  and no account and does not disarm its level or its band side: the next qualifying event of the session can still
  trigger.
- **The entry types and their latency** (the operator's ruling of 2026-12-07; each category in section 6 names its
  own):
  - `market` -- **a market order chasing an alert: L = 5** (`triggers.REFERENCE_L`): live at alert + 5, filled at the
    open of the first bar stamped at or after it. L = 3 and 2 are the survey's lever T4, not screened.
  - `limit` -- **a limit at a price known at the alert: L = 5**: live at alert + 5, at the price at the alert
    (`walker.price_at`) or the level the alert names, working `limit_window_min` minutes (lever T6's value fixed for
    the screen at 30, `lever_space.py`, F-04 6.1), filled only on a trade through by a tick at its price, never
    better; void if marketable at live.
  - `ticket` -- **a resting order at a level marked before the alert: latency-free**: the level is frozen at its
    publish time; the order (a fade limit at the level, or a break stop one tick beyond it, `triggers.order_for`) is
    placed by hand at publish time and works from at least five minutes later, so every declared L is met by one
    timing (`lever_space.latency_cells`' latency-free cell, as RL3's tickets are; `triggers.check_latency` with
    latency None). The trigger's event is then the fill itself; no chase.
  - `scheduled` -- **a market order at a time fixed in advance, its decision known at least five minutes before:
    latency-free** (P-16's marks' form, `triggers.P16Marks`): live at the scheduled minute.
- **The brackets** -- two for every setting and entry, each a counted variant (F-14's six less its w = 1.5 and w = 2,
  E-395 (3)): **the stop** k x T_s(d), T_s(d) the
  session's `trail20_range_pts` of the session the order goes live in (`s1_range.LEVER_SESSIONS`), read from bars closed
  before the alert, rounded half up to whole ticks, at least one, refused outside the caps (`survey_route.stop_on`); **k
  in {k_1, k_2}**, the geometric third points of that session's k range, k_1 = lo^(2/3) hi^(1/3) and k_2 = lo^(1/3)
  hi^(2/3), **with lo and hi computed at stage A on the choice years' sessions only** by `s1_range`'s own rule
  (`k_bounds` and `k_range` at its `SHARE`, the caps `lever_space.stop_caps()`), never read from `results/s1_range.csv`
  (whose span includes 2022-2023); each **capped at k\*(1)**, the resolution ceiling at w = 1 computed at stage A by
  `resolution_range`'s rule (`unresolved_share` over the years 2020 and 2021 only, `k_ceiling` at K2's line) on the
  walks of **the reference design** of the choice years -- pinned now as `resolution_range.reference_design` (its
  `MAP_SOURCE` `p14`, `MAP_ENTRY` `market`, `MAP_LATENCY` 5) at the base `scripts/f13_resolution_map.py` builds, **both
  pinned by their git blob ids** (the fix check's f-1): `extended/resolution_range.py` at blob
  `b42f27ee9ac46f389676970187b4eae9d9f61118` and `scripts/f13_resolution_map.py` at blob
  `edc78302a8ba2e751913cf25f3fcf0fef31cd701`, the files as this text is written (master's E-374 commit aaaed2e and this
  branch alike, and unchanged at b115878, this draft's base); a build whose files hash otherwise refuses stage A -- a resolution share, never read from
  `results/f13_resolution_map.csv`. The values are written in the freeze file (section 16), never typed here. **The
  target w = 1**: floor(1 x stop) whole ticks, the stop itself, so target and stop lie the same number of ticks from
  the fill (section 9 rests on it). **2 brackets** = 2 x 1. No breakeven move, no time stop, no partial exit.
- **The windows** (`triggers.Window`, kind `news`, by `triggers.release_window`): no entry and no fill on the bars
  stamped from 5 minutes before to 5 minutes after each release below. **(a) Topstep's Tier 1 releases** (CPI, NFP and
  PPI at 07:30 CT; the FOMC decision at 13:00 CT and its press conference at 13:30 CT), the key
  `tier1_news_window_bounds` (wt/wt-firms 8e979fe; article 13613539, read 2026-12-06; structured and adopted with
  status `changed` under E-376 (1)), read only through `extended.tier1_window.load()`, which checks every field
  against the record's quote. The record's sentence is on
  the Minis line, NQ's; **MNQ's line was not read, and the screen treats MNQ as under the same window** (the
  conservative reading). **(b) Every other scheduled release** of the calendars this repository holds, the lead's
  default of the same five minutes either side:
  - the BLS schedule at 08:30 and 10:00 ET, `vendor/stage2/data/releases_bls_all_2009_2025.csv` (its 08:30 days also
    `vendor/stage2/data/release_days_0830_2009_2025.csv`);
  - the FOMC statements, `vendor/stage2/config/sources/fomc_statements_2020_2024q1.csv` (their days out whole);
  - the FOMC minutes, `config/calendar_fomc_minutes.csv` (E-050);
  - BEA's GDP releases, `config/calendar_bea_gdp_releases.csv` (E-334);
  - EIA's weekly petroleum report, `vendor/stage2/config/sources/eia_wpsr_release_dates.txt` (dates) with its release
    times from E-383's file below; `vendor/stage2/config/im2_release_calendar.csv` holds no row of 2020-2023 and is not
    used;
  - **F-14's build data item, answered since its pin:** the publishers' own calendars of E-383, the files
    `config/calendar_<slug>_releases.csv` read through `extended/calendar_releases.py` (search years only; a time no
    official page states is `unstated`, never guessed), with E-383's rulings on the gaps -- (a) ISM: the 10:00 ET
    window blocked on each of the first three business days of every month; (b) the Conference Board where its file
    has no row: the 10:00 ET window blocked on every business day of the month's last seven calendar days; (c) an
    `unstated` time: the 10:00 to 12:00 ET span blocked on that date; (d) a `standard_stated` time read from a current
    page stands for 2020-2023 -- and E-387 (1)'s -- (a) NAR's pending home sales: the 10:00 ET window blocked on every
    business day from the 14th to the last business day of each month; (b) EIA's natural gas storage report: the 10:30
    ET window on every Thursday that is a business day, and in a week with a federal holiday Monday to Thursday the
    10:00-12:00 ET span on that week's Wednesday, Thursday and Friday business days; (c) ISM under E-383 (a). Each is
    built in the screen's news-window loader (Q-294b), parsed from its row's rule, never as typed dates. These blocks
    cost supply only.

  **And the closed window**, the bars stamped 08:30-08:59 every day
  (E-202 (2)(a), E-223 M-8). A working order is cancelled at a window's start (a ticket re-written after it,
  `triggers.segments`); `gap`'s scheduled order whose minute falls inside a window goes live at the first minute after
  it. **A position open at a window's start is flattened** and booked by `triggers.window_flatten_trade` -- this
  repository's own stricter convention (E-223 M-4), not the firm's: Topstep lets a position opened before the window
  stay open. The window minutes are parsed from the record, never typed in code.
- **The book (the operator's rules).** Per variant, the user holds **five accounts in total**, evaluations and funded
  together (the operator's ruling of 2026-12-07). A session's admitted offers are taken in order of their live slot:
  an offer is taken only when no position is open and no order of the variant is working (a one-cancels-other group
  is one order), and its live slot is at least `triggers.GAP_MINUTES` after the last exit; each taken trade goes to the
  next account in rotation that has not traded that session, so **at most one trade per account per session and at
  most five a session**. An offer arriving while busy is skipped (counted). No two positions, same or opposite side,
  are ever open at once. **Accounts are a counting device only:** no balance, rule or payout is simulated. The
  single-account population (the session's first taken trade only) is reported beside (section 12).
- **The walk** is the trigger library's journey walk (`triggers.JOURNEY`: to the bar ending 15:08 CT, the flatten at
  the worst of the bars ending 15:08-15:10 less two ticks): ties on a bar read stop first; a resting entry's fill bar
  counts a stop touch and not a target touch (feature-rules section 3, the fill-realism rule for one trade's own
  outcome); a stop entry gapped through fills at the bar's open plus slippage.
- **The costs:** Stage 2's per-contract costs at the stop (`atlas_a3.fee_by_stop`; `vendor/stage2/config/fills.yaml`'s
  profile `assumed`, its `active_profile`, pinned now), the stop exit at `stop_slippage_ticks`, a limit
  target at `target_slippage_ticks`, through the walker's `Costs` and `net_r`. **Dollars** at one MNQ contract and at
  one NQ contract, each at its tick value (`modes_terms.tick_values()`) and its own costs.

## 6. The categories and their variant grids (the trigger table)

**Common to every category:** bars stamped at or before alert - 1 minute only, of the day and earlier days
(feature-rules section 1); every level frozen when its window's last bar closes and used only after; every feature
normalised (atr14, a range, or a time-of-day median, each from the past only, `extended/features.py`); the regular
session's alerts no earlier than 08:55 (live 09:00, after the closed window) and no later than 13:00 CT unless stated;
section 5's entries, brackets, windows and book. **Each category's grid is complete here; no variant is added after any
read.** A **setting** is a category's trigger rule with its axes fixed and its entry type; a **variant** is a setting
at one of the two brackets. A variant's id is `<category>:<axis levels in the order written>:<k>:<w>`; its exposure
(section 2) is fixed with its id.

**The look-ahead guard, for every category:** the shift-invariance test of feature-rules section 2 -- every bar
stamped at or after the alert (for a ticket, its publish time) replaced by a fixed-seed random walk, and separately
deleted, leaves every offer of the day up to that time (its alert, live slot, level, side and entry) unchanged, over
many alerts, the session's first minutes, a roll and a DST change -- written before each source's code (section 17).

### 6.1 `pdhl` -- the prior day's high and low, break and fade

- **The level:** the prior regular session's high and low (bars stamped 08:30-14:59 of the previous trading day,
  `triggers.rl3_levels(kind="pd")`'s levels and void rules: a roll, the store's first day, an abbreviated or void prior
  day voids them).
- **The entries:** `market` -- from 09:00, the first one-minute close beyond the level by at least one tick, the
  previous close inside it (a cross, never a session that opened beyond); alert at that bar's end, live at alert + 5
  (L = 5); each level arms once a session; `ticket` -- RL3's `pd` tickets exactly (`triggers.RL3Tickets("pd",
  cutoff)`: published at 08:30, live from 09:00, latency-free; the cutoff by RL3's rule of section 6.5 on the choice
  years). **RL3's `pd` kind is screened here only**, never again in `rl3`.
- **The side:** `break` -- with the cross (for `ticket`, the break stop one tick beyond); `fade` -- against it (for
  `ticket`, the fade limit at the level).
- **Axes:** entry in {`market`, `ticket`}; side in {`break`, `fade`}. **2 x 2 = 4 settings; x 2 brackets = 8
  variants.** Alerts and fills to 13:00 CT (`market`) or the cutoff (`ticket`). **All exposed** (section 2).
- **Bars read:** the prior day's regular session; the day's bars stamped to alert - 1 (to 08:29 for `ticket`).

### 6.2 `vwap` -- VWAP-distance reversion and continuation

- **The line and its band:** VWAP_t = sum(tp x v) / sum(v) and sigma_t = sqrt(sum(v x (tp - VWAP_t)^2) / sum(v)) over
  the anchor's bars stamped up to t - 1, tp = (h + l + c) / 3; a band at VWAP_t +/- b x sigma_t; at least 30 bars in
  the anchor, else no offer. The band moves every minute, so no order can rest at it ahead of time: **every `vwap`
  entry is `market`, L = 5.**
- **The event:** `beyond` -- the first one-minute close beyond the band; `reject` -- after a close beyond the band,
  the first close back inside it within 30 minutes; alert at that bar's end, live at alert + 5. A band side re-arms
  only after a close back across VWAP_t.
- **The side:** `revert` -- toward VWAP_t; `continue` -- away from it.
- **Axes:** anchor in {`session`: the regular session from the bar stamped 08:30; `day`: the trading day from 17:00}; b
  in {1, 2, 3}; event in {`beyond`, `reject`}; side in {`revert`, `continue`}. **2 x 3 x 2 x 2 = 24 settings; x 2
  brackets = 48 variants.** Alerts 09:00 to 13:00 CT. **All exposed** (section 2: the `session` anchor's `revert`
  through S1's sides). A target "back to VWAP" is not a bracket here: the two brackets are the screen's, and the survey
  searches the trade's shape (section 7).
- **Bars read:** the anchor's bars stamped to alert - 1 (volume included).

### 6.3 `sweep` -- the failed breakout

- **The level:** `pd` (the prior regular session's high and low) or `on` (the overnight high and low, bars stamped
  17:00-08:29, frozen at 08:30), as `triggers.rl3_levels` computes them.
- **The event:** from 09:00, a bar trades beyond the level by at least one tick (the previous close inside), then,
  within W minutes of that bar, the first one-minute close back inside; alert at that close's bar end. Each level arms
  once a session. The event is known only at the close back inside, so **the entry is `market`, L = 5**.
- **The side:** `fade` -- back inside (a sell after a failed high sweep); `follow` -- with the sweep.
- **Axes:** level in {`pd`, `on`}; W in {5, 15} minutes; side in {`fade`, `follow`}. **2 x 2 x 2 = 8 settings; x 2
  brackets = 16 variants.** Alerts 09:00 to 13:00 CT. **All exposed** (section 2: both sides at `on` through
  S1's `glbx`).
- **Bars read:** the levels' windows; the day's bars stamped to alert - 1.

### 6.4 `p14` -- P-14's breakout timing, its own side

- **The rule:** `triggers.P14Breakout` as built (Stage 2's `brk30`: the first one-minute close above, or below, the
  previous completed 30-minute bar's high, or low, aligned from 17:00, each at most once per reference bar), events to
  14:00 CT; the side by `trigger_sides.trigger_side`.
- **The entries:** `market` (L = 5) and `limit` at the price at the alert (L = 5, its window 30 minutes), the
  library's two.
- **Axes:** side rule in {`with_breakout`, `against_breakout`}; entry in {`market`, `limit`}; span in {`day`: alerts
  08:55 to 14:00; `registered`: alerts 17:00 to 14:00, overnight admitted since H2's row E-231}. **2 x 2 x 2 = 8
  settings; x 2 brackets = 16 variants.** **All exposed** (section 2).
- **Bars read:** the day's bars stamped to alert - 1 (the reference bar's and the event minute's).

### 6.5 `rl3` -- RL3's pre-session levels, both sides

- **The rule:** `triggers.RL3Tickets(kind, cutoff)` as built: tickets frozen from bars stamped at or before 08:29,
  live from 09:00, one-cancels-other within a kind, re-written after a window, cancelled at the cutoff; each level's
  side by `trigger_sides.trigger_side` with every level of the kind mapped to the variant's rule. **Entry `ticket`,
  latency-free.**
- **The cutoff:** RL3's own rule (`prereg/DRAFT_F-RL3_resting_levels.md` 7.2): the latest of 14:30, 14:00, ..., 10:00
  CT at which the variant passes K2 -- per variant and bracket, **on the choice years only**, before any outcome of
  direction is read.
- **Axes:** kind in {`on`, `pdc`, `rn100`} (`pd` is `pdhl`'s `ticket`, section 6.1); rule in {`fade`, `break`}.
  **3 x 2 = 6 settings; x 2 brackets = 12 variants.** **All exposed** (section 2: `fade` at `on` and at `rn100`
  through S1's sides).
- **Bars read:** the bars stamped at or before 08:29 of the day; the prior day's regular session (`pdc`).

### 6.6 `gap` -- the opening gap, from the feature library

- **The trigger:** the library's `gap` = (the last close stamped at or before 08:29 - the prior regular close) /
  atr14, frozen at 08:30; an offer when |gap| is at least g. **Entry `scheduled`, latency-free:** the decision is
  known at 08:30 and the market order goes in at 09:00 (the first minute after the closed window), at least five
  minutes later, or at the first minute after a window covering 09:00 (section 5). At most one trade a session.
- **The side:** `fill` -- toward the prior close; `extend` -- away from it.
- **Axes:** g in {0.25, 0.5}; side in {`fill`, `extend`}. **2 x 2 = 4 settings; x 2 brackets = 8 variants.** **All
  exposed** (section 2).
- **Bars read:** the prior day's bars stamped to 14:59; the day's bars stamped to 08:29; atr14's 14 prior days.

### 6.7 `ext` -- the extension from the trailing hour's mean, from the feature library

- **The trigger:** the library's `ext_ma60` = (c - the mean close of the bars stamped t - 60 .. t - 1) / atr14, c the
  close of the bar stamped t - 1 (`features.py`, causal), read at the library's five-minute alert marks from 09:30 to
  13:00 CT; an offer when |ext_ma60| is at least x_q, **x_q its q-quantile over every choice-year mark in that span**
  (a feature's distribution, no outcome, computed at stage A and written in the freeze file); a side re-arms after
  |ext_ma60| falls below x_q. **Entry `market`, L = 5.**
- **The side:** `revert` -- against the extension; `continue` -- with it.
- **Axes:** q in {0.90, 0.97}; side in {`revert`, `continue`}. **2 x 2 = 4 settings; x 2 brackets = 8 variants.**
  **All exposed** (section 2).
- **Bars read:** the day's bars stamped t - 60 .. t - 1; atr14's 14 prior days.

### 6.8 `vsurge` -- the volume surge, from the feature library

- **The trigger:** the library's `vol_5` (log of the last five minutes' volume over its time-of-day median of the 20
  prior days) at least v_q, **v_q its q-quantile over every choice-year mark from 09:00 to 13:00** (stage A, written
  in the freeze file), with `ret_5` not zero; its sign is the move's direction; a side re-arms after `vol_5` falls
  below v_q. **Entry `market`, L = 5.**
- **The side:** `with` -- the move's direction; `against` -- its opposite.
- **Axes:** q in {0.95, 0.99}; side in {`with`, `against`}. **2 x 2 = 4 settings; x 2 brackets = 8 variants.**
  **All exposed** (section 2).
- **Bars read:** the day's bars stamped t - 5 .. t - 1; the same slots of the 20 prior days; atr14's 14 prior days.

### 6.9 The table

| category | axes and their levels | product | settings | variants | exposed | entry types (latency) | at most trades a session | builds on |
|---|---|---|---|---|---|---|---|---|
| `pdhl` | entry {market, ticket}; side {break, fade} | 2 x 2 | 4 | 8 | 8 | market (L = 5); ticket (latency-free) | 2 | `rl3_levels`, `RL3Tickets` |
| `vwap` | anchor {session, day}; b {1, 2, 3}; event {beyond, reject}; side {revert, continue} | 2 x 3 x 2 x 2 | 24 | 48 | 48 | market (L = 5) | 5 | new source |
| `sweep` | level {pd, on}; W {5, 15}; side {fade, follow} | 2 x 2 x 2 | 8 | 16 | 16 | market (L = 5) | 2 | `rl3_levels` |
| `p14` | side {with, against}; entry {market, limit}; span {day, registered} | 2 x 2 x 2 | 8 | 16 | 16 | market, limit (L = 5) | 5 | `P14Breakout` |
| `rl3` | kind {on, pdc, rn100}; rule {fade, break} | 3 x 2 | 6 | 12 | 12 | ticket (latency-free) | 1 | `RL3Tickets` |
| `gap` | g {0.25, 0.5}; side {fill, extend} | 2 x 2 | 4 | 8 | 8 | scheduled (latency-free) | 1 | `features` |
| `ext` | q {0.90, 0.97}; side {revert, continue} | 2 x 2 | 4 | 8 | 8 | market (L = 5) | 5 | `features` |
| `vsurge` | q {0.95, 0.99}; side {with, against} | 2 x 2 | 4 | 8 | 8 | market (L = 5) | 5 | `features` |

Every setting is crossed with the same **2 brackets** (k {k_1, k_2} x w {1}, section 5). **The totals: 62
settings and 124 variants in eight categories (62 x 2 = 124); 124 exposed and 0 confirmable: every variant is exposed
(section 2).**
The trade ceilings are read from each rule and the book alone; how many trades each variant really has is found without
reading an outcome, at stage A, by counting each setting's admitted offers on the choice years (section 11).

## 7. Parameters: fixed / searched / dropped (every one)

| parameter | what it is, in a phrase | fixed / searched / dropped | value or grid | source |
|---|---|---|---|---|
| the categories' axes and entries | the settings of each trigger | searched, on the choice years only | section 6's grids | declared here |
| the bracket's k | the stop's multiple of the trailing range | searched, on the choice years only | {k_1, k_2}, section 5's rule on 2020-2021, values in the freeze file | Q-171 (E-211); Q-264's k\*(w) rule, read at w = 1 only |
| the bracket's w | target over stop | fixed | 1 (F-14 searched {1, 1.5, 2}) | E-395 (3): the operator's ruling at the circuit breaker; why, section 9 |
| the choice-year thresholds x_q, v_q | the feature levels that trigger `ext` and `vsurge` | computed on the choice years at stage A, frozen in the freeze file | quantiles q of section 6 | a search-year reading, no outcome |
| RL3's cutoff | when unfilled tickets are cancelled | computed on the choice years at stage A, frozen | RL3 7.2's rule | `prereg/DRAFT_F-RL3_resting_levels.md` |
| L | alert to order | fixed by entry type | 5 for `market` and `limit`; latency-free for `ticket` and `scheduled` | E-202 (2)(c); the operator, 2026-12-07 |
| `limit_window_min` | how long a `limit` entry works | fixed | 30 minutes | `lever_space.py` (F-04 6.1, lever T6) |
| the target "back to VWAP" | a level target | dropped | -- | the survey searches the shape (Q-203b) |
| L = 3 and 2, the account policy | the survey's levers | dropped here | -- | the full survey's declaration |
| the accounts | the book's counting device | fixed | 5 in total | the operator's ruling, 2026-12-07 |
| the news windows | no entry or fill | fixed | 5 minutes either side of every release of section 5's calendars; the closed window; a flatten at a window's start | `tier1_news_window_bounds`; the lead's default; E-223 M-4 (ours) |
| the exposed set | the variants that can never hold | fixed at the pin | every variant (section 2, section 6.9's column) | B-1 of the red team's read; RB-1 of its re-read; FB-1 of its fix check |
| the size that matters | the edge the screen is asked to see | fixed | two points of win rate at w = 1: 0.02 x (1 + 1) = 0.04 R per trade (the 47 % against 45 % at one to one) | the operator, 2026-12-07 |
| the power target and the one-sided level | the later exam's planning (section 10) and LB beside (section 9) | fixed | 80 %; 0.025 / N_list, read at Student's t (section 9) | the brief; the lead's rulings |
| the deciding statistic | what the choice and ranking rules read | fixed | the side-balanced mean e_bal, per year and averaged over the half's years, its SE the clustered linearisation, the larger of the session and week forms (section 9); the pooled e_bar beside | the lead's ruling on the red team's B-1 (2026-12-10) |
| supply line K1 | trades a year a variant needs | fixed | 100 in each choice year and at least 50 of each side in each; the same in each ranking year | declared (section 11); the per-side figure 50 the challenger's example, the lead's to confirm at the pin (section 18) |
| N_list | the most triggers on the short list | fixed | 4 | the brief ("the top few"); the lead's ruling on the fix check |
| the short list's rule | which picks are listed, in what order | fixed | section 9's ranking rule: K1 to K3 in each ranking year, e_bal > 0, ranked by (e_bal - SE) / (1 + w) | the lead's ruling on the fix check; B-1's ruling for the statistic |
| the list's categories | which picks can take a list place | fixed | the six new ones (`pdhl`, `vwap`, `sweep`, `gap`, `ext`, `vsurge`); `p14` and `rl3` read and reported, never listed | E-385 (2) (both enter the combined survey as declared there); the challenger's Q3 item 2, the lead's ruling |
| the gap rebook and its flag | a stop exit on a bar that opened beyond the stop, booked at that open (beside); a listed pick whose e_bal falls to zero or below under it flagged | fixed | section 12; section 9's ranking rule | the lead's ruling of 2026-12-10 (`walker.py`'s stop booking) |
| the calibration's worlds and R | the check of the deciding statistic | fixed | section 17's W1 to W4, each at w = 1, R = 2,000 replicates each | B-2 of the red team's read; r-1 to r-3 of its re-read; W4 B-1's ruling |
| W4's drift and side lean | the world in which the pooled mean must fail | fixed | declared: a drift of +0.2 ticks a minute (a twentieth of `ts_calibration.SIGMA_CALM`, the calm state's 4 ticks a minute), the same in every session and minute of 2020, and -0.2 in every session and minute of 2021 (the year a session's trading date's); the side long with probability 0.7 a session in 2020 and 0.3 in 2021, independent of the path | declared here (B-1's ruling: "sizes declared now"; the flip, the re-read's n-2, the lead's ruling); the red team's re-read scratch check (case A) read these sizes |
| the calibration's null mean mu0 | the centre of its rate checks | estimated, not searched | per world W1 to W3 at w = 1 on stream 6's pilot, R_0 = 2,000 world replicates a world; W4 is read uncentred and has none | FB-2 of the fix check |
| r0 | the zero-edge value an excess is measured from | fixed | the least cost (section 9); no volatility | RB-2 of the re-read; the lead's ruling |
| sigma's lookback (the beside reading only) | the volatility window of `walk_net` beside | fixed | 60 bars (`h4_coin_source.SIGMA_LOOKBACK_BARS`) | H4's convention |
| the cost profile | the fees and slippage | fixed | `fills.yaml`'s `assumed` | Stage 2's active profile |

No fitted value enters a grid. Nothing is chosen on 2022-2023 or later.

## 8. The cells and the count

- **k_cells** = 62 x 2 = **124** -- the settings of section 6.9's table (4, 24, 8, 8, 6, 4, 4 and 4) times the two
  brackets. Every variant is counted whether killed at stage A, not chosen at stage B, exposed, or read at stage C;
  every variant run is recorded in `results/variants.jsonl` (CHARTER 3.3 (f)), search years only, with its exposure.
- **The confirmation's count on 2022-2023 is m_conf = 0**: every variant is exposed (section 2), so nothing is
  confirmed on these years and no margin for multiple comparisons is spent here. Run 2's reading ranks the frozen picks
  (section 9); its LB at one-sided 0.025 / N_list is reported beside, deciding nothing.
- **The short list's count is N_list = 4**, the most triggers it holds (not bracket-dependent: at most one pick a
  category, and only the six new categories' picks can be listed -- `p14` and `rl3` are read and reported, never
  listed, section 9 -- so at most min(4, 6) = 4, unchanged; the picks stay at most 8), and it is the count F-14's later exam on pre-2020 NQ planned for (sections 10 and
  18; that exam is withdrawn by E-385 (1), and the combined survey counts this screen's 124 variants): each listed trigger one variant, its side part of it, so one one-sided
  hypothesis, tested at 0.025 / (the list's size). That test is valid because the list is a function of 2020-2023
  alone and the older years are read once, after the list, by that declaration (Bonferroni over the tests actually
  run, the split-sample argument), on its own conditions: its exposure ledger for the years it reads, its once rule and
  its calibrated statistic. **The count's origin is the lead's** (Q-280's brief, "the top few", for the list's size;
  the lead's ruling on the fix check for the list itself); the operator's text (E-372 (3)) asks that the screen pool
  variants and years by a declared rule -- the pooled test is described in section 18, not adopted. Every variant is
  still counted, reported (section 12) and on the variants ledger.
- **No k.** The screen reads no held-out year, so it spends nothing of program U's budget; the k of NQ's one held-out
  test (k = 13 next) belongs to the held-out test's declaration.
- **The honesty sentence:** the search years were read before by Stage 2 (section 2's ledger) and by F-03 (2021-2023,
  for other questions); the screen is an exploratory ranking inside the search years, not a test of anything -- a
  cheap filter on clearly negative picks, ordered largely by supply (section 13); with
  the pre-2020 exam withdrawn (E-385 (1)), what decides a listed trigger and a carried design is the held-out test,
  where any selection on 2020-2023 is charged, and then the confirmation on unread data.

## 9. The statistic, day clustering, the choice rule and the ranking rule

- **The trade's excess** e_i = r_i - r0_i: r_i its realised net R on the real path (the walker's `net_r`, its own
  side); r0_i **its zero-edge value, charged at the least cost the trade can have** (the lead's ruling on the re-read's
  RB-2): gross zero, less the costs every exit of the trade pays whatever it is -- its entry ticks (one on a market
  fill, none on a resting fill, `walker.Costs`), the fee at its stop (`atlas_a3.fee_by_stop`, the profile of section
  5) and the least of its exits' exit ticks (`walker.EXIT_TICKS`: the target's, none) -- over its stop in R. **No
  volatility, no time to the flatten and no walk enter r0**, so nothing in it can be estimated wrong.
  - **Why its null mean is at or below zero at w = 1, under any drift law** (this file's argument, replacing F-14's,
    which held for a driftless price only; F-14's list of conventions "against the trade" also missed one: an exit stop
    is booked at exactly S ticks even when a bar gaps through it, `extended/walker.py`'s docstring, which favours the
    trade -- E-395 (4), item (e) below). Write S for the trade's stop in ticks, g for its gross in ticks on the real path
    and x for its exit ticks above the least (`walker.EXIT_TICKS`: none at the target, one at a stop, two at a flatten),
    so x >= 0 on every trade. The entry ticks and the fee are charged alike in r and in r0, so **e = (g - x) / S**
    exactly (the tick value cancels).
    - (a) **The pair.** Fix a path and an entry -- the fill bar and the fill price, the same for either side on a
      `market` or `scheduled` entry -- and walk a long and a short from it by the walker's own rules (`triggers.JOURNEY`)
      at stop S and target T = floor(1 x S) = S: the stop is reached on a touch of S ticks against the trade, the target
      on a trade through of at least S + 1 ticks in its favour, a bar doing both is the stop's, a stop is booked at
      exactly -S and a target at exactly +S, and the 15:10 flatten is the worst of the bars ending 15:08-15:10 less two
      ticks. **Then g_long + g_short <= 0 on every path**, but for the one kind named in (d) 1:
      1. *A side reaches its target.* It traded S + 1 ticks through on its side, so the other side touched its stop on
         that bar or earlier; and the other side was not out earlier at its own target, since that would have touched
         the first side's stop first. The sum is S - S = 0.
      2. *Neither reaches its target.* Each side is out at its stop (-S) or flattened. At the 15:10 flatten, with the bar
         ending 15:08 present (the walk's last bar), g_long = min_j (l_j - e) - 2 and g_short = min_j (e - h_j) - 2 over
         the bars ending 15:08-15:10 (in ticks, e the fill price), so their sum is at most l - h - 4 < 0, l and h the
         bar ending 15:08's; a side flattened beside the other's stop books at most S - 2 (it never traded S + 1 through in its
         favour on a walked bar, and the bar ending 15:08 is walked), so that sum is at most -2; two stops give -2S. A
         window flatten (`triggers.window_flatten_trade`: the flatten bar's adverse extreme less two ticks, at the stop
         where that extreme reaches it) gives the same, but for (d) 1.
      3. *A resting fill's bar* (`ticket`, `limit`): each side's stop touch there counts and its target touch does not
         (`walker.walk`); a side stopped on it books -S while the other, walked on, books at most S (cases 1 and 2), so
         the sum is at most zero; otherwise both walk from the next bar as above. The pair here is a hypothetical mirror --
         the opposite side at the same fill bar and price (the walker's mirror at `rule_fill`) -- not the order the
         other side's rule would have placed; (b) says what follows for resting entries.
      4. *Gaps and sub-steps.* A bar gapping through a stop books -S for either side, and through a target +S, so no
         overshoot past a barrier enters either side's booking: the pair's sum depends on which barrier is reached first
         and on the flatten, never on the overshoot.
      5. *One-cancels-other groups* book the worse walked trade (`components._worse`), which only lowers g.
    - (b) **The null mean.** The null is that a trade's side carries no information about the path after its entry.
      (i) For a side-free entry (`market`, `scheduled`: the fill bar and the fill price the same for either side), if
      the side is a fair coin independent of the path -- the calibration's worlds: W1 a coin a session, W2 and W3 a coin
      a week -- then E[g] = E[g_long + g_short] / 2 <= 0 **whatever the law of the path**: a drift fixed in a
      session or a week, a drift that moves within a session, volatility regimes, any sub-step law. (ii) If the path's
      law is unchanged by its reflection about the entry (a drift law symmetric about zero with symmetric increments, as
      every world's Gaussian drifts are), then, the walker's rules being the same for both sides, a long on the
      reflected path is a short on the path, so E[g_long] = E[g_short] = E[g_long + g_short] / 2 <= 0 for any side rule
      independent of the path. Under either, **E[e] = E[g - x] / S <= E[g] / S <= 0.** (iii) For the side-balanced mean
      that decides (f), the coin is not needed: with any side rule independent of the path, the long trades and the
      short trades sample one path law, so E[e_bar_long] + E[e_bar_short] <= 0 by (a). **Resting entries.** A
      `ticket`'s opposite order (`triggers.order_for`) fills on the same bar at a price no better (a buy stop two ticks
      above a sell limit at a resistance; a buy limit at a support above a sell stop two ticks below it), so the pair's
      sum is still at most zero, but the void rules differ when the price at the live moment equals the level (the
      limit is void, the stop is not), so the pair is not exact there. A `limit` entry (`p14`'s) has no path-wise pair:
      the two sides' orders fill on different events (a buy limit on a fall through the level, a sell limit on a rise
      through it), and E[g] <= 0 rests on adverse selection, plausible and unproved; the calibration, whose worlds trade
      `market` entries only, does not check it, and this file states it as an unproved step. No martingale property, no
      optional stopping and no driftless law is used: at T = S the exit rule treats the two sides' barriers alike, which
      is the bar-level form of E-395 (1)'s "f is odd". At T > S it does not: a drift toward the far target holds a
      winner longer than the same drift toward the near stop, and the pair's sum is positive on average under any drift
      of either sign (F-14's failure, E-394).
    - (c) **The exit-cost asymmetry allowed, and why it can only lower the mean.** r0 charges every trade the least exit
      cost any of its exits can have (the target's, none); every real exit pays at least that, so x >= 0 and e <= g / S
      on every path. **Allowed:** any exit charged more than that least -- the stop's one extra tick (`STOP_EXIT_TICKS`),
      the flatten's two (`FLATTEN_SLIP_TICKS`) -- however a drift moves the shares of stops and flattens, because each is
      subtracted on the path where it is paid and added on none. **Not allowed:** an exit charged less than r0's charge
      (none is: r0 takes the least over `EXIT_TICKS`), or a cost charged in r0 and not in r -- mutation (iv)'s direction,
      which lifts every excess (section 17). With symmetric exit costs (a stop as cheap as a target) only the flatten's
      ticks would stay below zero; the stop's tick only widens the margin.
    - (d) **Two residuals, named: the first reported beside, the second checked net of the exit-cost offset.**
      1. *An unread flatten bar.* The bars ending 15:09 and 15:10 and a window's flatten bar are booked without being
         walked for the barriers: there the favoured side's flatten is not capped at its target, and a window flatten
         caps the adverse side at its stop. A pair's sum can then exceed zero only when such a bar lies wholly more than
         S + 2 ticks beyond the entry on one side after the walk's last bar ended inside the barriers (at 15:10, only when
         the bar ending 15:08 is absent): a jump of at least three ticks from the last walked close, the excess at most
         that jump less two ticks. **In the calibration's worlds it cannot occur** (no news window; each bar opens at the
         previous close; the bar ending 15:08 is always generated). **On real bars it is reported beside, deciding
         nothing** (section 12): per pick, the trades booked on an unread flatten bar that opened beyond the trade's
         target or stop, their count and their summed excess.
      2. *The book's later trades in a session.* A session's first taken trade is a pair-argument trade exactly. A later
         one's live slot depends on the earlier trade's exit bar, and at T = S that bar depends on the side through one
         asymmetry only -- the stop is reached on a touch of S ticks, the target on a trade through of S + 1 (and a
         resting fill bar's rule) -- so which later trades are taken, and when, can depend on the side, which (a) does
         not cover. The shift is rare, not small: after one side's stop touch the other side's trade can stay open
         for the rest of the walk (or be stopped later), so a later slot can move by hours, but only in the sessions
         where the two sides' exits differ. Its sign is expected at or below zero, not proved: under a drift the side the drift favours
         exits later (by the trade through) and so takes fewer and later trades in the sessions the drift helps it,
         the side it hurts more and earlier ones. **It is checked net of the exit-cost offset, not bounded:** section
         17's one-sided mean checks read the uncentred e_bal through this book in W1 (up to five trades a session, its
         session drift on) and in W4 (a drift and a side lean, each flipped at the year boundary), and a positive mean beyond 2.576 replicate standard
         errors fails the calibration, so the screen does not run; but the uncentred null mean sits below zero by the
         exit-cost offset, so a positive residual is seen only once it exceeds that offset -- the check bounds E[e] <= 0
         in those worlds, which is what validity needs, not the residual itself. The calibration record reports beside,
         deciding nothing, W1's mean gross g / S for each session's first trade and for its later trades. On real bars,
         the single-account population (each session's first taken trade, section 12) is the reading (a) covers
         exactly.
    - (e) **E-395 (4): the bars' sub-steps, with stops booked at the stop price.** At T > S with no drift, booking a
      stop at -S credits the trade the overshoot past the stop (a gap, or a sub-step beyond it) while booking a target
      at +T forgoes the overshoot past the target, and the stop is reached more often than the target (about T / (S + T)
      of trades), so the credit outweighs: the gross's mean is positive by about the mean overshoot times the difference
      of the two shares, covered there only by the stop's one exit tick. **At T = S it is nil for every trade**: by case
      4 of (a) both barriers are booked at their prices for both sides, so no overshoot enters the pair's sum, and (b)
      uses no property of the exit price's law. The worlds' bars are built from four sub-steps a minute rounded to whole
      ticks (`extended/ts_calibration.py`), which (a) and (b) cover as they stand.
    - (f) **What "a side independent of the path" asks of real bars, and why the side-balanced mean decides** (the
      lead's ruling on the red team's B-1). A trigger's side is not a coin: with a share p of long trades and a market
      that drifts over the read, the mean of e pooled over all a variant's trades has a null mean of about (2p - 1)
      times the drift's gain to the side it favours -- first order in drift times imbalance, and growing with the stop
      while the exit-cost offset shrinks as 1 / S -- so the pooled mean (F-14's deciding statistic) would score the
      market's net move as the trigger's timing (NQ fell through 2022 and rose through 2023). **The deciding statistic
      is therefore the side-balanced mean, year by year:** for a variant on a half's years Y (2020 and 2021 at the
      choice; 2022 and 2023 at the ranking), e_bal,y = (e_bar_L,y + e_bar_S,y) / 2, e_bar_s,y the mean excess of its
      side-s trades in year y, and **e_bal = the mean of e_bal,y over Y**. Within a year the long and the short means
      weigh alike whatever p, and by (b) (iii) their sum's null mean is at or below zero when the two sides' trades
      share one post-entry path law; taking it a year at a time keeps one year's drift and lean from carrying another,
      so no separate per-year sign line is added (the challenger's note 7); e_bal,y is reported per year (section 12).
      **What it does not remove:** a drift that changes within a year in step with the lean; a conditional drift
      correlated with the side (longs firing after dips and shorts after rallies, in a regime whose rebounds pay); and
      **a difference between the sides in time held per unit of stop** -- e_bal balances the sides' counts, not their
      exposure, so a side whose trades are held longer, per unit of stop, than the other side's (a different post-entry
      volatility or time to the flatten, as when a side is tied to the volatility state, which (b) (iii)'s "independent
      of the path" excludes) earns the year's drift in proportion to that difference, about (mu_y / 2) (the long
      trades' mean of tau / S less the short trades') in R a year, mu_y the year's drift in ticks a minute and tau a
      trade's minutes held. All three survive e_bal; the per-side and per-year rows show the first two, and the third
      is shown beside by its own columns (section 12: per pick, side and year, the mean minutes held, the mean minutes
      held over the stop, and the year's drift), never deciding; nothing in the statistic removes them. The pooled
      e_bar is reported beside, deciding nothing. The calibration checks e_bal in W4, a world built so that the pooled
      mean fails and so that a balance over the whole half, not year by year, fails too (section 17, mutations (v) and
      (vi)).
  - **What it costs.** The excess is understated by the expected exit costs above the least one (a stop's tick, a
    flatten's ticks and the adverse excursions, weighted by their shares) over the stop in ticks: a few thousandths of
    an R at the brackets' stops, a share of the size; the calibration reports it (section 17).
  - **Beside, deciding nothing:** the walk's zero-edge value `extended.three_way_redraw.walk_net` (R-10's stopped
    walk), with L = l (no account), x_flat the flatten's least cost (`walker.EXIT_TICKS` at a flatten), T the minutes
    from the fill to the bar ending 15:08 CT, and sigma pinned as `three_way_baseline.alert_sigma` over the
    `h4_coin_source.SIGMA_LOOKBACK_BARS` bars (60) whose end lies at or before the alert -- reported per pick so the
    understatement is visible.

  At w = 1, an excess of Delta R is a win rate Delta / 2 above the bracket's fair odds one half; the operator's two
  points are 0.02 x (1 + 1) = 0.04 R.
- **Day clustering and the standard error.** Trades of one session share its drift and range, so they are not
  independent. For a variant on a half's years Y, write N_s,y for its count of side-s trades in year y (s long L or
  short S), and, for session d of year y(d), E_s,d and n_s,d for the sum and the count of its side-s excesses. e_bal is
  a smooth function of these sums, and **its standard error is the clustered linearisation** (the delta method):
  session d's influence value is
  u_d = (1 / |Y|) x [ (E_L,d - e_bar_L,y n_L,d) / (2 N_L,y) + (E_S,d - e_bar_S,y n_S,d) / (2 N_S,y) ], y = y(d),
  and SE_s^2 = D / (D - 1) x sum_d u_d^2 over the D sessions holding a trade; the same with calendar weeks as clusters
  -- U_g the sum of u_d over week g's sessions, SE_w^2 = G_w / (G_w - 1) x sum_g U_g^2 over G_w weeks -- the week of
  a session the ISO week of its trading date (the date of its 08:30 open; a session opening at 17:00 belongs to the
  next trading date). Each bracketed term is F-14's ratio-form influence for one side's mean in one year, weighted
  1 / (2 |Y|). **SE is the larger of SE_s and SE_w**, and its clusters G are that one's (D or G_w). **The effective
  count** n_eff = s^2 / SE^2, s^2 the variance of the excesses about their own (side, year) means: the number of
  independent trades the reading is worth -- the trade count for independent trades when every (side, year) holds the
  same number, and less as the sides grow unequal (section 10). **A note (the red team's n-5):** the SE and the t
  degrees of freedom are approximate when one side's trades in a year fall in few clusters (a side held in one week
  adds nothing to SE_w, and G / (G - 1) does not count the four (side, year) means estimated), so the SE can understate
  slightly there; it affects only the score (e_bal - SE) / 2 that ranks (at the choice and at the ranking), slightly,
  and LB beside, and no method changes. **Beside,
  deciding nothing:** the pooled e_bar = sum
  E_d / sum n_d (E_d and n_d the session's sum and count over both sides) with F-14's ratio-form SE, SE_s^2 = D /
  (D - 1) x sum (E_d - e_bar n_d)^2 / (sum n_d)^2 and SE_w likewise.
- **The choice rule (stage B, choice years only).** In each category, among its variants passing K1 to K3 on the
  choice years (K1 with its per-side line, section 11), the variant with the largest **(e_bal - SE) / (1 + w)** = (e_bal
  - SE) / 2 at w = 1 is its **pick** (the one-standard-error lower
  bound in win-rate points, so brackets compare on one scale; ties: more trades, then the lower id in section 6's
  order). One variant a pick: its setting, its entry and its bracket together; every variant being exposed (section
  2), one pick a category, at most eight (`p14`'s and `rl3`'s included: they are read on 2022-2023 and reported, though
  never listed). A pick whose e_bal is at or below zero is not frozen: the category carries
  nothing to the ranking years and closes there. The choice-year figures are in-sample within the choice block
  (section 12). The two stops make the choice between k_1 and k_2 partly a choice on the exit-cost offset (largest at
  the narrower stop, section 10), not on skill; each category's table by bracket (section 12) shows it (the challenger's
  note 8).
- **The freeze (section 16).** The picks -- each variant's id, exposure, rule, entry, k and w values per session,
  thresholds, terciles and cutoff -- are written by run 1 to one freeze file, its sha256 written in run 1's result
  manifest, committed, and pinned in the lead's freeze row with run 1's result file and its manifest **before any
  2022-2023 outcome is read**. Nothing in it is changed after.
- **The ranking rule (stage C, the ranking years only, read once; exploratory).** A frozen pick is **eligible** for the
  short list when its category is one of **the six new ones** (`pdhl`, `vwap`, `sweep`, `gap`, `ext`, `vsurge`), K1 to K3
  hold in each ranking year (K1: at least 100 trades, and at least 50 of each side, in each of 2022 and 2023) and
  **e_bal > 0 on 2022-2023** (the mean of the two years' side-balanced means, (f)). `p14`'s and `rl3`'s picks are read,
  their rows and their place by the same rule reported beside, but they never take a list place: both enter the
  combined survey as declared there (E-385 (2)), so a listed one would duplicate a survey trigger. Their rows are
  real-path, per-side, per-year readings of 2022-2023 that the combined survey could use when it fixes `p14`'s span or
  `rl3`'s kinds -- search-year selection, the survey's to count, not held-out leakage -- so **the combined survey's
  declaration is pinned before this file's run 2 reads them, or it states that it is not, and why** (the red team's
  re-read note). The eligible picks
  are ranked by **(e_bal - SE) / (1 + w)** on 2022-2023, largest first (ties: more trades, then the lower id in section
  6's order), and the first **N_list = 4** are **the short list**. The rule's form is fixed now and reads only these statistics; no
  other figure and no judgement enters it. **Every pick, listed or not, is reported "exposed: not a confirmation": it
  never holds, whatever its LB.** Beside it, deciding nothing: LB = e_bal - t\* x SE, t\* the 1 - 0.025 / N_list
  quantile of Student's t with G - 1 degrees of freedom, G the clusters of whichever SE is larger; n_eff against
  n_req(N_list, 1) of section 10; e_bal and SE on the choice years; and the pooled e_bar with its SE on both halves.
  **The gap flag** (the lead's ruling of 2026-12-10; it changes no membership and no order): a listed trigger whose
  e_bal on 2022-2023, recomputed with its stop exits on a bar that opened beyond the stop booked at that bar's open
  (section 12, e^gap), is at or below zero -- its sign changed, which for a listed pick is the same as losing its
  e_bal > 0 gate -- is flagged "gap-sensitive" in the list, by this rule from run 2's file.
- **What the list is.** A listed trigger is a lead, not a finding. The screen credits nothing, and no later
  declaration may credit a figure of this screen (of 2020-2021 or of 2022-2023) as edge. F-14's pre-2020 exam (E-375
  (1)) is withdrawn by E-385 (1): the list enters the combined survey as declared inputs, labelled exposed; whether any
  edge is ever credited in the survey is the survey's declaration's, under the operator's choice (section 18 item 4).

## 10. Power before the pin: the ranking years, the later exam and how the trades needed scale with the count

**The arithmetic of the declared parameters** (one-sided level 0.025 / m, power 80 %, the size two points of win rate
at fair odds 1 / (1 + w), whose trade-level standard deviation is sqrt(w) R; planned with the normal law, which the
t quantile at the clusters' degrees of freedom raises slightly): **n_req(m, w) = w (z_{1 - 0.025/m} + z_{0.80})^2 /
((1 + w)^2 0.02^2)** independent trades; at w = 1, this file's only bracket target, it is ((z_{1 - 0.025/m} +
z_{0.80}) / 0.04)^2. F-14's rows at m = 1 and m = 4 are w = 1 rows and are kept; its w = 1.5 and w = 2 columns are
dropped; its m = 372 row is this file's m = 124 (the build round's draft test recomputes every figure of this section
from the formula, as `tests/test_ts_draft.py` does F-14's, section 17a).

**Upper bounds (the fix check's f-2).** Every figure here assumes E[e] = 0 under the null. With r0 charged at the
least cost (section 9), a trade's null mean is below zero by its expected exit costs above the least one (a stop's
tick, a flatten's ticks, the adverse conventions) over its stop in ticks, so a true edge of the size reads smaller by
that offset. **Each power figure is therefore an upper bound, and each n_req and MDE a lower bound**, on what the
declared reading achieves; the offset is largest at the narrowest stop of the stage A range, and section 12 reports
it per pick (r0 against `walk_net`). **The deciding e_bal (section 9) adds a second reason:** for independent trades of
variance s^2 its variance is (s^2 / (4 |Y|^2)) x sum_y (1 / N_L,y + 1 / N_S,y), at least s^2 / N (N the trades) with
equality only when every (side, year) holds the same count, so its n_eff falls with side and year imbalance below the
trade count; the figures below read n_eff, and stay upper bounds on power.

| m (hypotheses counted) | z_{1 - 0.025/m} | n_req at w = 1 | source |
|---|---|---|---|
| 1 | 1.960 | 4,906 | the formula; F-14's known answer of `test_ts_draft` |
| 4 (the short list's size) | 2.498 | 6,970 | the formula; F-14's known answer of `test_ts_draft` |
| 124 (every variant, had the grid been counted) | 3.538 | 11,988 | the formula's known answer (F-14's row at m = 372: 3.818 and 13,572) |

**How it scales:** n_req grows with (z_{1 - 0.025/m} + z_{0.80})^2, roughly with the logarithm of m: from 1 to 124
hypotheses the trades needed rise by less than two and a half times (11,988 / 4,906), and counting the list rather than
the grid makes the margin about a quarter smaller (MDE at m = 4 over MDE at m = 124: (2.498 + 0.842) / (3.538 + 0.842)
= 0.76). **The count is not what binds; the supply is.** F-14's wider targets would have made the two points slightly
easier to see, not enough to matter; this file has none.

**The supply on 2022-2023, without a read.** About 250 trading sessions a year less the FOMC statement days gives
about 490 sessions (the exact count is the day calendar's, computed by the build from the calendar alone). A category
at one trade a session has at most about 490 trades; at five a session (the book's ceiling), at most about 2,440, and
fewer independent ones. **At w = 1, the minimum detectable excess at 80 % power, MDE = (z_{1 - 0.025/m} + z_{0.80}) /
sqrt(n_eff), in R (half of it in win-rate points), and the power at the size, Phi(0.04 sqrt(n_eff) - z_{1 - 0.025/m}),
each an upper bound on power as above:**

| n_eff | MDE at m = 1 | MDE at m = 4 | MDE at m = 124 | power at the size, m = 4 | source |
|---|---|---|---|---|---|
| 488 (one a session) | 0.1268 R | 0.1512 R | 0.1983 R | 0.0533 | the formula (m = 1, 4: F-14's known answers) |
| 976 (two a session, independent) | 0.0897 R | 0.1069 R | 0.1402 R | 0.1060 | the formula (m = 1, 4: F-14's known answers) |
| 2,440 (five a session, independent) | 0.0567 R | 0.0676 R | 0.0887 R | 0.3009 | the formula (m = 1, 4: F-14's known answers) |
| 4,880 (ten a session: beyond the book) | 0.0401 R | 0.0478 R | 0.0627 R | 0.6166 | the formula (m = 1, 4: F-14's known answers) |

**So 2022-2023 could not have confirmed the operator's two points at any count, one included, even were they fresh:**
one variant tested alone would need about ten independent trades a session there. The rows read the same way for the
later exam once its effective count is known.

**The later exam, planned per listed trigger at the list's size (m = N_list = 4)** -- F-14's planning, kept for the
record only: E-385 (1) withdrew the exam, so no pre-2020 bar is read and the paragraph below decides nothing. A listed trigger c with n_eff,exam
effective trades on the pre-2020 span detects, at w = 1, an excess of MDE = (z_{1 - 0.025/4} + z_{0.80}) /
sqrt(n_eff,exam) R at 80 % power, and has power Phi(0.04 sqrt(n_eff,exam) - z_{1 - 0.025/4}) at the size (at another w,
the size is 0.02 (1 + w) R and the trade-level deviation sqrt(w) R, as in n_req): **about 0.068 R (about 3.4 points of
win rate) at 2,440 effective trades and about 0.151 R (about 7.6 points) at 488**, and the operator's two points need
about 7,000 (n_req(4, 1) above). **The exam's trade counts are left as a formula, not a typed estimate** -- no record
of this repository gives a listed trigger's supply on pre-2020 NQ, and this file reads no pre-2020 bar to count it:

  **n_eff,exam(c) = D_exam n_eff(c) / D(c)**,

D_exam the sessions of the exam's span that its declaration admits (its calendar, the FOMC statement days out, and
Stage 2 D-271's today's-regime stop floor, which admits only sessions whose stop in ticks is at or above the floor),
and n_eff(c) / D(c) the effective trades a session c showed on 2022-2023 (run 2's n_eff over its sessions; the trades
a session from stage A's supply counts beside). A shorter list only raises each listed trigger's power. These are the
planned figures, upper bounds as above; the exam's declaration replaces them with its own before it reads a bar.

## 11. The stages and the kill rules

*Kill lines on supply, resolution and realised risk come before any outcome of direction. A killed variant is counted.*

- **Stage 0 (before run 1, synthetic only):** the calibration of section 17 on record and passed; else nothing runs.
- **Stage A (the choice years, before any excess is read):** the dependencies hold (refusing: section 16's
  refusals); the brackets' k_1, k_2 and k\*(1), the terciles, each variant's thresholds and cutoff computed (sections
  4, 5, 6.5, 6.7, 6.8); **each setting's admitted offers counted per session and year** -- the supply, from the bars
  and the calendar alone -- and from them each setting's expected trade ceiling on 2022-2023 (the choice years' offers
  a session times the ranking years' calendar sessions, capped at five a session), written beside n_req(N_list, 1);
  **K1** at least 100 trades in each choice year, **and at least 50 of each side (long, short) in each choice year**
  (the per-side line: e_bal reads each side's mean a year, section 9); **K2** the share of trades reaching the 15:10 flatten or a news
  flatten at most 5 % overall and in each choice year (D-212 (2) as D-308 (3) raised it); **K3** realised risk within
  10 % of intended on at least 90 % of trades (D-308); the positive control (section 17) on record.
- **Stage B (choose on the choice years):** section 9's choice rule, one pick a category.
  **Kill B:** a category with no variant past K1 to K3, or whose pick's e_bal is at or below zero, carries nothing to
  the ranking years. A variant failing K1's per-side line is killed and counted like any other.
- **The freeze** (section 16): the picks pinned before stage C.
- **Stage C (the ranking years, once; exploratory):** run 2 reads only the frozen picks: K1 to K3 in each ranking
  year (**K1** at least 100 trades, and at least 50 of each side, in each ranking year; K2 and K3 as at stage A, on
  each ranking year), e_bal and SE over 2022-2023, and LB beside; section 9's ranking rule forms the short list.
  **Kill C:** a pick with a K line failing in either ranking year, or its e_bal at or below zero, is **not listed**,
  and its category ends here; a `p14` or `rl3` pick is never listed (section 9) and is reported with the place the
  rule would give it.

## 12. Reported beside, never deciding

Per variant, on each half's years it was read on, and per year and per volatility tercile (section 4): the trades;
the real win rate; the realised reward-to-risk (mean win over mean loss, in R); the expectancy per trade in R and in
dollars after costs (one MNQ, one NQ); e_bal with its SE_s, SE_w and n_eff, and e_bal,y for each year; the pooled
e_bar with its own SE_s and SE_w (beside: e_bal decides, section 9); the trades and the excess per side and per year;
the flatten share; the offers skipped while busy; the
stand-aside days by reason; the share of resting fills whose fill bar touched the stop (the fill-bar rule's reach).
**The single-account population** (each session's first taken trade only) with the same columns. **Each category's
table by entry type and by bracket** on the choice years, so a trigger paired with a poor bracket is visible beside its
best pairing. **For each pick: its excess per side (long, short) and per year** -- NQ fell through 2022 and rose
through 2023, so a pick whose trades lean to one direction can earn from the market's net drift rather than the
trigger; **added by this file (section 9 (f), the red team's n-1), per pick, per side and per year:** the mean
minutes held (from the fill to the exit), the mean minutes held over the stop in ticks, and the year's drift mu_y in
ticks a minute (from the bars alone: over the year's sessions read, the summed change in ticks from the open of the
08:30 CT bar to the close of the bar ending 15:10 CT, over the summed minutes of those spans; a difference, no price
level, and no trade's outcome enters it), so that
(mu_y / 2) (the long side's mean of minutes held over the stop less the short side's) can be read beside each
e_bal,y -- the drift entering through the sides' exposure, which e_bal does not cancel; beside, never deciding; the
one-sided p-value at its LB's level; its exposure label; and the walk's zero-edge value beside r0 (section
9), so r0's understatement of its excess is visible; **added by this file (section 9 (d))**: its trades booked on an
unread flatten bar (the bars ending 15:09 and 15:10, a window's flatten bar) that opened beyond the trade's target or
stop, their count and their summed excess; **and the gap rebook** (the lead's ruling of 2026-12-10): the walker books a
stop exit at exactly S ticks even on a bar that opened beyond the stop (`extended/walker.py`'s docstring, Stage 2's
convention, kept: the identities rest on it), where a real stop order fills at the gap -- so, for each pick on each
half, **(a)** the count and the share of its stop exits on a bar that opened beyond the stop, and **(b)** e_bal (with
its per-year values and SE) recomputed with each such exit booked at that bar's open, the stop's one exit tick
(`STOP_EXIT_TICKS`) its slippage as now -- the entries' `walker.Fill.gap` form applied to the exit: the trade's gross
is the open's distance from the fill, so its excess falls by the overshoot past the stop over S (e^gap = e - the
overshoot / S); r0 and every other exit are unchanged. Targets are not rebooked (a resting target fills at its price or
better), so the rebook moves e only down. Its flag in the list is section 9's. These
are Q-294b's reporting items with E-390's (the year and tercile splits, the realised reward-to-risk, the dollars, the
stand-aside days by reason, the fill bar's stop-touch share, the per-side and per-year figures, p at LB's level,
`walk_net` beside r0, `results/variants.jsonl`, and the trades kept at trade level). **The choice-year figures are in-sample
within the choice block:** the thresholds x_q and v_q, the terciles, RL3's cutoff and the brackets' k values are
computed over all of 2020-2021 and applied to 2020-2021's own trades, so a choice-year excess is no causal reading;
only the ranking years' reading of a frozen pick is out of sample, and it too is exposed (section 2). Nothing here
decides; variants not frozen have no ranking-year column.

## 13. The short list, and what a fail means

- **The list:** the first **N_list = 4** eligible picks by section 9's ranking rule, best first, drawn from **the six
  new categories only** (`p14` and `rl3` are in the survey already, E-385 (2): their picks are read and reported,
  never listed, which settles the conflict of a listed `p14` or `rl3` pick with the next sentence); each with its rule,
  its entry type and latency, its bracket (k, 1), its thresholds and cutoff, its figures on both halves, its LB beside,
  its gap flag (section 9) and its label "exposed: not a confirmation". **Nothing on it is confirmed, credited or carried by this screen.**
  Under E-385 (1) the list enters the combined survey as declared inputs on 2020-2023, each still labelled exposed and
  never credited as edge, and this screen's 124 variants are carried into that survey's count (F-14's text made the
  list the agenda of a later exam on pre-2020 NQ under E-375 (1); E-385 (1) withdrew it); no figure of this screen is
  ever credited as edge (section 9). **An exposed pick never goes forward from this screen**: the
  list is not a forward slot, and `p14` and `rl3` stay in the survey as declared there.
- **A fail ends the category here:** a pick that is not listed is not rerun, re-tuned, re-chosen or re-frozen on these
  years -- not another of its variants, not another bracket or entry. A new grid for the same mechanism is a new
  declaration citing this one, and it treats 2020-2023 as read for that mechanism. **If the list is empty, nothing
  goes on from this screen and no older data is read** (E-385 (1)); the survey keeps `p14` and `rl3` as declared.
- **The screen removes nothing from the survey:** `p14` and `rl3` stay there whatever their rows here read.
- **What the list is, honestly** (the challenger's Q3 item 3). Two years cannot tell a two-point trigger from none
  (section 10), so among picks with no edge up to about half pass e_bal > 0 by chance (fewer, by the exit-cost
  offset), and (e_bal - SE) then orders them
  largely by supply (more trades, a smaller SE): the list is a cheap filter on clearly negative picks plus a supply
  ordering, not a ranking of skill. The journey's own score redraws every outcome at the bracket's driftless odds, so
  a listed trigger's direction earns it nothing there; a listed trigger is a lead worth no credit until the sealed
  years (2024-2026) are read, and a fail says little.
- **What one to one cannot see** (the challenger's note 6). A persistence-timing trigger -- one that says "today will
  trend" and carries no side -- lifts the real-path R at w > 1 even with a coin for its side (E-395 (1)'s premium) and
  shows nothing at w = 1, by construction; seeing it needs a paired long-against-short baseline at each w, the option
  the operator was offered and did not choose (E-395 (3)), so it stays a possible later family, not a fail of this
  screen.

## 14. Seeds -- by role

The screen's readings draw nothing: the real path, no redraw, no bootstrap (its standard errors are closed-form). **Two
roles**, one block: **the build's synthetic tests** (the positive control's driftless and drifted bars, the
shift-invariance test's random walk) and **the calibration** (section 17's worlds W1 to W4, W1's pilot, W2's pilot, the
null-mean pilot and their replicates). The integer is a fresh block **of eight digits** (the only form
`ts_screen._block_from` reads) that the gatekeeper writes at the pin (the table below), found nowhere else (the house
search over every tree, ref and the vendored snapshot, its record in the pinning row), and excluding as well the red
team's scratch keys of its F-15 review (`[424242017, k, j]`, k = 1 to 4 and 9, kept in no file outside that note) and
the three-way seed module's blocks (`three_way_seeds.in_block`); **it is not F-14's block** (E-381): F-14's calibration has drawn that block's streams 2 to 7 and its record is on
file (E-394), so reusing it would pin a calibration whose w = 1 readings are already known, and no seed is shared
between declarations. Every stream is a child
`default_rng([seed, stream, i])` (E-171), all of one length, i the replicate or test case. **The streams, fixed now:**
stream 1 the build's synthetic tests; stream 2 W1's pilot (which sets W1's drift spread, apart from every replicate);
streams 3, 4 and 5 the replicates of W1, W2 and W3; **stream 6 the null-mean pilot** (section 17: each world's mu0 at
w = 1, its own world replicates, apart from stream 2 and from every replicate checked), **each (world, bracket) cell on
its own disjoint index range, i = c R_0 + j**, c the cell's index in the order W1 at w = 1, W2 at w = 1, W3 at w = 1
(c = 0 to 2; F-14's five cells less its two at w = 2) and j = 0 to R_0 - 1, so no two cells share a draw; **stream 7 W2's pilot**
(section 17: the week drift's spread s_W for W2 and W3, step s drawing i = s R_P + j, apart from every replicate);
**stream 8 W4's replicates** (i = j, j = 0 to R - 1; W4 has no pilot and no null-mean cell); the key lengths are
unchanged, every key `[seed, stream, i]`; no other stream is drawn, and no role uses `[seed, stream]`
alone. A failed calibration stays on record; no stream is changed to pass it.

The seeds' table (one row: the block, then "the screen's one block: the build's synthetic tests (stream 1) and the
calibration (streams 2 to 8), every key `[<block>, stream, i]`", the form `ts_screen.seed_block` reads) is written by
the gatekeeper at the pin. No seed value is written in this draft.

## 15. The cost and the machine (E-333's gate, before any plan)

**The multiplier arithmetic at w = 1 only.** Run 1: 62 settings x about 500 choice-year sessions, each setting-session
one day's offers (vectorised over at most 1,440 slots) and, per k (two), one book of at most five walks at that k's one
bracket (k, 1): **at most 2 books a setting-session** (F-14: at most 6); e_bal, its SE and the gap rebook are sums
over trades already walked, no extra walk. Run 2: at most 8 frozen picks (one a category) x about 490 sessions, one
bracket each. The calibration: four synthetic worlds x R = 2,000 replicates, each
a few hundred synthetic sessions through the same book, walk and r0 at w = 1, the declared statistic and its mutations
read off the same replicates; W1's and W2's pilots (R_P = 200 world replicates a step, at most 20 steps each); and the
null-mean pilot's R_0 = 2,000 world replicates for each of its 3 cells (stream 6; F-14 had 5), at most doubling the
calibration's time. **The guide:** `results/f13_pilot_cost_r10.csv`'s `real:*` rows give per-unit seconds for a journey
unit (a design over starts and coin seeds), not for a trade, so they do not transfer; its `call,world` row's `peak_mb`
gives the memory of one process holding the search years' bars, which the screen's process will resemble. **The
bound:** at a pessimistic one second per setting-bracket-session, run 1 is 62 x 2 x 500 = 62,000 seconds, about 17
hours in one process and about 9 hours at two workers; run 2 under an hour. **It fits under 48 hours in one process**
(F-14's 372 x 500 seconds, about 52 hours, did not). **This pessimistic bound is E-333's gate for run 1** (the red
team's m-5); the measurement below is a guide to it, not a bound on the real run.

**The measurement before the pin (the lead's; synthetic, light):** `%LOCALAPPDATA%\stage2-extended-lead\ts_measure_5be1c24.json`,
its log `ts_measure_5be1c24.log` beside it -- F-14's build at 5be1c24 on synthetic sessions: a setting-session at F-14's
six brackets (`setting_session_s`), run 1 on its synthetic sessions at one and two workers (`run1_wall_s`,
`run1_peak_mb`) projected to about 500 sessions (`run1_projection_h`), and the calibration's units
(`calibration_unit_s`, by world for the replicates and pilots and by world and w for the null-mean cells) projected at
one and two workers (`calibration_projection_h`, `calibration_peak_mb`). No figure of it is typed here; the pinning row
states the projected wall times read from it. **How the w = 1 projection follows from it:**

1. *Run 1, a guide only.* A setting-session at w = 1 only computes the same offers and, per k, walks one bracket where
   the measurement walked three w, so on the measurement's synthetic sessions it takes at most the measured six-bracket
   time. But the measurement timed synthetic sessions with stand-in ceilings: the real run's stage A k\*(1)
   computation, the reader's input, the news-window loader and real bars' offer density are not in it, so
   `run1_projection_h` is **a guide, not an upper bound, on the real run**, and `run1_peak_mb` does not bound a real
   process's peak. The pessimistic bound above governs.
2. *The calibration* (synthetic both ways, so the measurement bounds it). Its units at w = 1 only are the measured
   units less what w = 2 added: the null-mean cells `null_W1_2` and `null_W2_2` are dropped, each W1 and W2 replicate
   walks and reads one bracket where it read two, and the pilots (read at w = 1 already) are unchanged; **W4 adds
   R = 2,000 replicates, each a W1-sized world (500 sessions, the same book) with no regime and no pilot, so each at
   about `calibration_unit_s`' `replicate_W1` unit**, and e_bal's sums add no walk. So its wall time is at most
   `calibration_projection_h` plus 2,000 x that unit over the worker count, at the same worker count, and
   `calibration_peak_mb` bounds its peak per process.
3. *The workers.* E-320 (4): at most min(cores - 2, (free memory - 2 GB) / the peak per process) at the run's start.
   **For run 1 and run 2 the peak is a real-bar peak**: the first real setting's measured peak, or, before it,
   `results/f13_pilot_cost_r10.csv`'s `call,world` row's `peak_mb` (one process holding the search years' bars); never
   the synthetic `run1_peak_mb`. For the calibration, `calibration_peak_mb` (E-394's practice). Unmeasured, at most 2
   workers. A pinned worker count, if the pinning row states one, governs.
4. *The staged fallback*, declared, used only if a projection exceeds 48 hours (the pessimistic bound already excludes
   it for run 1): on the choice years only, run 1 first reads every setting at one bracket (k_1, w = 1), then the other
   bracket (k_2, w = 1) of each category's best four settings by section 9's rule at that bracket -- at most 62 + 8 x 4
   = 94 variants read, every variant read counted. It changes no count (N_list is fixed); the pinning row says whether
   it applies. The calibration's R is never reduced for time.

## 16. The run order, the freeze and the refusals

1. **Refusals first**, each refusing: this file pinned and unedited (`tests/test_declarations_fixed.py`); the walker's
   and the trigger library's identities on record (`identity/stage2_identity.py`'s covers; the walker's against Stage
   2's walks, feature-rules section 3); every new source's shift-invariance test passing; **the calibration's record
   passed** (section 17: this file's calibration, a new clean run on its own block; F-14's record, E-394, is not
   this file's); a clean checkout of a named commit (`scripts/run_clean.py`); the run lock held. **F-14 never runs**
   (E-395 (3)): no run of F-14 reads a bar, so no `ts_choose` or `ts_rank` read of F-14 exists for the once rule of (f)
   to meet; this file's runs are the screen's only ones.
2. **Run 1** (the choice years only), under the reader's purpose `ts_choose`, **confined to 2020-01-02 to
   2021-12-31**: the reader refuses that purpose any session from 2022-01-03 on, so run 1 cannot compute a
   ranking-year trade even by mistake. Stage A and stage B; it writes its result file (every variant's choice-year
   statistics the choice rule reads, with its exposure) and **the freeze file** (the picks, section 9), and writes the
   freeze file's sha256 in its result's manifest.
3. **The freeze row** (the lead's): run 1's result file, its manifest and the freeze file, each by its sha256,
   committed.
4. **Run 2** (from a clean checkout of the freeze row's commit), under the reader's purpose `ts_rank`, **confined to
   2022-01-03 to 2023-12-29 for trades** (look-back bars from 2021-11-01 for the normalisers only, section 4). Before
   it reads a bar of 2022-01-03 on, the runner refuses unless:
   - (a) a row of `DECISIONS.md` carries the freeze file's path and sha256, (b) the freeze file at HEAD hashes to that
     sha256 and is unchanged in the working tree, and (c) the row's commit is an ancestor of HEAD (the reader's
     `go_row_present` form);
   - (d) **the freeze file's sha256 equals the one in run 1's result manifest**, and run 1's result file and its
     manifest each hash to the freeze row's sha256 for them;
   - (e) **every field of the freeze file is recomputed and equal:** the picks recomputed from run 1's result file by
     section 9's choice rule equal the freeze file's, id for id, exposure for exposure, in number; and every
     bar-derived field -- the brackets' k_1, k_2 and k\*(1), the thresholds x_q and v_q, the terciles and RL3's cutoffs
     -- recomputed by stage A's own code from the choice years' bars equals the freeze file's and run 1's result
     file's. **That recompute is a separate read under `ts_choose`, ledgered as its own line, inside run 2 and finished
     before any bar of 2022-01-03 on is read** (the fix check's f-4): `ts_choose` keeps its confinement to the choice
     years, it reads no outcome of direction, and the reader grants run 2 this one `ts_choose` read beside its
     `ts_rank` read and no other;
   - (f) **the once rule, by declaration and by category:** the reader's ledger holds no `ts_rank` read of this
     declaration, and no `ts_rank` read of any category this run would rank, under any declaration. Its ledger line
     names the declaration and each category, and is written before any bar of 2022-01-03 on is read, so **a crash
     spends the ranking read**; no `repeat=` row is honoured for it. A later declaration of the same mechanism is
     refused its own reading of these years.

   And it refuses any variant not named in the freeze file. Stage C, once.
5. **The screen's row:** run 2's file by its sha256; the short list, the picks not listed, and every reading beside,
   each labelled exposed. **Run 2 writes the short list into its own result file**, under its manifest, computed by
   section 9's ranking rule from the per-pick statistics in that same file (each pick's category, its K lines a year
   with its per-side counts, its e_bal,y a year, e_bal and SE, its e_bal under the gap rebook, its trades and its id),
   with each listed pick's gap flag by section 9's rule; the row's list and flags are that file's, recomputed and equal
   (section 17's guard).

**The ranking years are refused to everything else.** Until the freeze row exists, every new source of this screen
(`pdhl`'s `market` entry, `vwap`, `sweep`, `gap`, `ext`, `vsurge`) refuses a session from 2022-01-03 on under any
purpose but `ts_rank` -- an exploratory call, a test on real bars, a call with no purpose -- and `p14` and `rl3`
refuse it under this file's id; after the freeze row, only run 2 reads it. **The reader's purposes are new:**
`ts_choose` (confined to the choice years) and `ts_rank` (granted only with the freeze row, ledgered, once) are added
to `extended/reader.py` under their row before the build reads a bar; the ledger and once rule that the reader applies
to held-out purposes apply to `ts_rank` though its dates lie in the search years.

Each run once, watched to its exit, its file written with its manifest (`extended.results.write_result`, `prereg_id`
this file's id, N_list, every parameter). A failed check stays on record and is diagnosed by the failure protocol,
never rerun until it passes.

## 17. The build and its tests (after the pin, before any reading)

- **New sources** in this repository's package (never `vendor/`): `pdhl`'s `market` entry, `vwap`, `sweep`, `gap`,
  `ext`, `vsurge`, each obeying `triggers.py`'s interface (offers with a moment and a level, no side), each with its
  side rule added to `trigger_sides.py`'s closed vocabulary and its latency cell to `lever_space.latency_cells`
  (`ticket` and `scheduled` latency-free); `p14` and `rl3` as built.
- **Each source's tests, written before its code:** the shift-invariance test (section 6); a hand-computed day per
  category on synthetic bars (its alert, level, side, entry and live slot); a `market` entry refused below L = 5 and a
  `ticket` refused when published less than five minutes before it can fill; the closed window and a news window
  refusing a live slot inside them, the refused offer leaving its level armed; the book's five-account and
  one-position rules.
- **The calibration of the deciding statistic** (replacing a single-draw size check; a check that can fail). **The
  declared statistic is e_bal with its linearised SE, max(SE_s, SE_w), in every world** (section 9; F-14's was the
  pooled e_bar), its LB = e_bal - t\* SE. Three synthetic worlds whose drifts have mean zero and whose side is a fair
  coin (F-14 called them "driftless"; they hold a session drift in W1 and a week and a session drift in W2 and W3,
  which is what E-395 (1) found at w = 2 -- the worlds are unchanged here, only the word) and **a fourth, W4, with a
  drift of one sign a year and a side lean that follows it** (the lead's ruling on B-1; the flip, n-2's), each walked through the screen's own book,
  walk, costs, r0 and statistic, R = 2,000 replicates a world, seeds by role (section 14). The calibration applies no
  K line; a replicate with no trade of one side in a year of its read has no e_bal: it is excluded from that world's
  rates and mean (the band read at the replicates kept), and the count excluded is reported -- the real screen's K1
  per-side line kills such a variant before its statistic is read, and the calibration conditions alike:
  - **The bracket every world trades:** a stop of 20 ticks, its target at w = 1 only (F-14 also read w = 2 in W1 and
    W2; W3 read w = 1 only already), with Stage 2's MNQ costs at that stop (section 5's profile), so a tick of cost is a material share of
    an R and a cost mutation is visible.
  - **W1, sessions and the book:** 500 sessions; each session's minute volatility from a two-state regime (a calm and
    a stressed state, the stressed sigma twice the calm one, a state lasting a geometric number of sessions with mean
    10); a session drift with mean zero whose spread the build sets on a synthetic pilot (its own stream, section 14)
    so that the within-session correlation of excesses at the five-a-session book is about 0.3; a synthetic trigger
    offering up to eight alerts a session, its side one fair coin a session (so a session's trades share its drift and
    the null holds on average).
  - **W2, weeks:** 104 weeks of five sessions, one trade a session, a week drift carrying about half the excess
    variance, the session drift small; its side one fair coin a week, so the week's trades share its drift (the build's
    reading of F-14, accepted under E-387 (2), written here as declared). **The week drift is Gaussian**, mean zero, one draw a week shared by its five
    sessions, standard deviation s_W; the session drift is Gaussian, mean zero, one draw a session, standard deviation
    s_W / 10. **s_W is set before any W2 or W3 replicate is drawn, on W2's own pilot (stream 7, section 14)**, by a
    declared rule: bisection over s_W, R_P = 200 world replicates a step (step s drawing i = s R_P + j, j = 0 to
    R_P - 1) and at most 20 steps, until the pilot's week share of the excess variance (the one-way random-effects
    estimator over weeks) is 0.5 within 0.05; s_W is written in the calibration's record before its replicates are
    drawn, and W3 uses the same s_W. **Why Gaussian, and the margin:** a week's cluster sum is then five times its
    Gaussian drift plus five bounded trade outcomes, close to normal, so the studentised centred mean at W2's about 103
    degrees of freedom follows Student's t up to an error of order 1 / G, and taking the larger of SE_s and SE_w can
    only lower the rate; the expected centred rate is then at about the nominal level or below, and the band's upper
    edge lies 2.576 of the rate's Monte Carlo standard deviations above it, so a right statistic fails a given check by
    replicate noise alone with probability about 0.005. A U-shaped or heavy-tailed week law (the fourth text's read,
    t-4, tried a U-shaped Beta law and read near the edge) is not used. **If the declared statistic still fails its pass
    line in W2, the build refuses** (the screen does not run, below); the law, s_W, its rule, the streams and R are
    never retuned to pass, and a changed calibration is a new family.
  - **W3, few clusters, a mutation-detection world:** 10 weeks of five sessions, otherwise W2, at w = 1.
  - **W4, a drift with a side lean** (declared now, section 7): 500 weekday sessions from 2020-01-06, as W1's; the calm
    sigma only (no regime); **a drift of +0.2 ticks a minute in every session and every minute of 2020, and of -0.2 in
    every session and minute of 2021** (the year a session's trading date's; 0.2 a twentieth of
    `ts_calibration.SIGMA_CALM`, the calm state's 4 ticks a minute, through the same four sub-steps a minute); W1's eight
    market alerts and the five-account book; **its side drawn long with probability 0.7 in 2020 and 0.3 in 2021, one
    draw a session, independent of the path** -- the drift and the lean flip together at the year boundary (the red
    team's n-2), so the lean follows each year's drift. Its replicates are stream 8's (section 14). The pooled e_bar's
    null mean here is first order in drift times imbalance, positive at these sizes in both years; a side balance taken
    over the whole half, not year by year, weighs each side's two years by its counts in them, so its long mean leans
    to 2020's rise and its short mean to 2021's fall, and it is positive too -- both by the red team's re-read scratch
    check (case A; exploratory, no result file) and by section 9 (f)'s argument; the declared per-year e_bal's is at or
    below zero by section 9 (b) (iii), each year apart. **W4 is read uncentred only:** it has no null-mean cell and no
    mu0; the declared statistic's mean check reads it, and its rates are reported beside.

  **The null mean, and the centred excess (the fix check's FB-2).** At w = 1 each world's null mean of e is at or
  below zero by section 9's pair argument, whatever the worlds' drifts, and r0's least-cost charge puts it below zero
  by the expected exit ticks above the least (a stop's tick, a flatten's two) over the stop; in a 20-tick world that offset would hide an understated SE. So **every
  rate check in W1 to W3 -- the declared statistic's and each mutation's -- reads the centred excess e_i - mu0**, mu0 the world's
  null mean at w = 1 of a trade's excess: the mean excess of every trade of R_0 = 2,000 world replicates drawn on
  stream 6 (section 14) by the declared code, once, never from the replicates checked; the same mu0 centres the
  declared statistic and every mutation. Its own error shifts a replicate's centred statistic by about 1 / sqrt(R_0) =
  0.022 of its standard deviation, which moves a rate by under a fifth of the band's half-width at either level.
  **The one-sided mean check reads the uncentred e_bal**, so r0's direction is still checked (mutation (iv) is read there,
  and a defect in the declared r0 that lifted e would show there whatever mu0 is), and the uncentred rates are
  reported beside as the real-data reading.

  **The pass line, for the declared statistic in W1 and W2 (and W4's mean check, below), at w = 1 (F-14 also read w = 2):** the one-sided rejection rate of
  LB > 0, LB read on the centred excess, at levels 0.05 and 0.01 at most the upper edge of its binomial 99 % band,
  p + 2.576 sqrt(p (1 - p) / R); and **the mean check, one-sided:** the replicates' mean uncentred e_bal at most 2.576
  times its replicate standard deviation over sqrt(R) above zero (r0 never undercharging); a mean below zero is
  reported as conservative (section 9's pair argument and r0's least-cost charge put it there), with its size beside.
  **And in W4, the same one-sided mean check on the uncentred e_bal** (the drift-and-lean channel closed). **In W1 and
  W4 the mean check is also the declared check on the book's later trades** (section 9 (d) 2), net of the exit-cost
  offset: it reads the uncentred e_bal through the five-account book with W1's session drift, or W4's drift of one sign
  a year, on. The rate at 0.025 / 4, the lower tail, the declared statistic's rates in W3, its uncentred rates in W4, the pooled
  e_bar's mean in every world, and W1's mean gross g / S for each session's first trade and for its later trades (the
  red team's m-1) are reported beside; a rate below the band's lower edge is reported as conservative (it costs power,
  not validity). **Named mutations must each fail it, each in its declared world and bracket** (mutations (i) to (iv)
  applied to e_bal and its linearised SE; (v) and (vi) in place of e_bal; six mutations, six reads):
  - **the unclustered SE** -- the whole deciding SE replaced by the trade-level SE (each trade its own cluster, in
    place of max(SE_s, SE_w), not SE_s alone) -- in W1 at w = 1, the rate check;
  - **the week key shifted by -1 day** -- each session keyed one calendar day earlier, so a Monday falls in the
    previous ISO week (the error of keying a session by its 17:00 calendar date; +1 day would keep every session in its
    week and could not fail) -- in W2 at w = 1, the rate check;
  - **the normal z in place of Student's t** -- in W3 at w = 1, the rate check (F-14 did not read it at w = 2, where
    positive skew thins the studentised upper tail; this file has no w = 2);
  - **r0 charging the costs twice** -- the anti-conservative direction, which lifts every excess -- in W1 at w = 1, the
    rate check and the one-sided mean check;
  - **(v) the pooled e_bar in place of e_bal** -- F-14's statistic, one mean over all trades with its ratio-form SE --
    in W4 at w = 1, the one-sided mean check: under W4's drift and lean its mean is positive (section 9 (f)), so it
    must fail where e_bal passes;
  - **(vi) e_bal balanced over the half instead of year by year** -- (e_bar_L + e_bar_S) / 2, each side's mean taken
    over all its trades of the half's two years at once, with the same linearised SE but one (side) mean a side in
    place of one a (side, year) (the red team's n-2: the build error the per-year form exists to exclude) -- in W4 at
    w = 1, the one-sided mean check: W4's drift and lean flip together at the year boundary, so its mean is positive
    (W4 above), and it must fail where the declared per-year e_bal passes.

  **Why mutations (i) and (ii) now fail, by the declared argument** (`tests/test_ts_draft.py` computes it for F-14's
  text, without bars or seeds; the argument is read at w = 1 and carries to e_bal: its linearised SE is a clustered SE
  of the influence values u_d, which in W1 and W2, with a fair-coin side, weigh each side's trades about equally, so a
  design effect understates it as it understated F-14's ratio form, to the order of the imbalance between the sides'
  counts). Centred, the declared statistic's null mean is zero and its rates sit at the nominal levels, inside the
  band; an SE understated by a factor c < 1 rejects at about P(Z > c z_alpha):
  - **(i) in W1**, five trades a session at within-session correlation 0.3 (the book W1 is built for): the trade-level
    SE understates the session-clustered one by the design effect's root, sqrt(1 + 4 x 0.3) = sqrt(2.2), so c = 1 /
    sqrt(2.2), and the rates are about 0.134 and 0.058 at levels 0.05 and 0.01, above the band's upper edges 0.063 and
    0.016. The pass line fails at either level, so the mutation fails from a design effect of about 1.15 (a book of more
    than about 1.5 trades a session at that correlation, the 0.05 level's edge); and at both levels it fails for any
    design effect above about 1.17, so for any book of more than about 1.6 trades a session at that correlation.
  - **(ii) in W2 at w = 1**, one trade a session and the week drift carrying half the excess variance (a week variance a
    equal to a trade's own variance b): keyed a day early, each week cluster holds four of its own sessions and the next
    week's Monday, so the estimated variance of the mean is (16 a + a + 5 b) / (25 a + 5 b) = 22 / 30 of the true one, c
    = sqrt(22 / 30) (SE_s, one trade a session, is the trade-level SE at (5 a + 5 b) / (25 a + 5 b) = 10 / 30, so the
    shifted SE_w is the larger and decides), and the rates are about 0.079 and 0.023 at the normal law (about 0.078 and
    0.022 at Student's t with W2's about 103 degrees of freedom), above the same edges.
  Mutations (iii) and (iv) are unchanged by the centring: (iii) in W3's ten weeks swaps a t quantile on about 9 degrees
  of freedom for a smaller normal one; (iv) lifts every excess of both sides by the fee and the entry tick over the
  stop, so e_bal by the same amount, which the uncentred mean check reads whatever mu0 is. (v) and (vi) are read
  uncentred in W4 only, where they have no mu0 to hide behind.

  A mutation that passes means the calibration has no teeth and the build is not accepted. **If the declared statistic
  fails its pass line in W1, W2 or W4, the screen does not run**; the failure protocol diagnoses it, and nothing of the
  calibration is retuned to pass. The calibration is run from a clean checkout of the build's commit and recorded with
  its manifest (synthetic: no bar).
- **The positive control's power half** (kept): with a planted drift in the trigger's direction on synthetic bars, a
  variant's LB (on e_bal: the planted drift favours each side's trades in its own direction) is positive.
- **e_bal's own tests, written before its code:** e_bal, its u_d and max(SE_s, SE_w) on a hand-computed two-year,
  two-side example whose long share differs between its two years, so that the per-year form and a balance over the
  whole half differ on it (the red team's n-2); its value unchanged when one side's trades are duplicated in **one**
  year (the lean does not weigh; a balance over the half would move); a variant with
  no trade of one side in a year killed by K1's per-side line and counted; the pooled e_bar beside equal to F-14's
  ratio form on the same trades.
- **The gap rebook's tests** (section 12): a synthetic trade stopped on a bar opening beyond its stop books -S on the
  walker (unchanged) and its open's distance in the rebook, its excess lower by the overshoot over S; a stop touched
  within a bar, a target on a gapping bar and a flatten are not rebooked; the count and share of gapped stops on a
  planted day; the walker's default and its identities unchanged.
- **The count:** the run's variant list equals section 6's grids crossed with the two brackets, id for id, each with
  section 6.9's exposure; a variant not in it refuses the run.
- **The freeze guards, each a synthetic-tree test with a planted defect:** run 2 refuses with no freeze row; with a
  freeze file edited after run 1 (a pick swapped for the second best: its sha256 differs from run 1's manifest); with a
  freeze file and row forged consistently but whose picks differ from those recomputed from run 1's result file; with
  the freeze file and run 1's manifest edited together (the same ids, a different `rl3` cutoff: the manifest's sha256
  differs from the freeze row's, and the recomputed cutoff differs); with a second run 2 after a first one's ledger line
  (a completed run and a crashed one); with a later declaration's `ts_rank` of a category already ranked; with a run 2
  whose `ts_choose` recompute is not ledgered or ends after a bar of 2022-01-03 on is read; with a variant not in the
  freeze file; with a trade session outside 2022-01-03 to 2023-12-29. **The list's guard:** a short list in run 2's
  result file whose membership, order or gap flags differ from section 9's ranking rule applied to that file's per-pick
  statistics (a pick swapped in, two picks swapped in order, a fifth pick added, a `p14` pick ranked into the list, a
  pick listed on its pooled e_bar with e_bal at or below zero, a gap flag dropped) refuses the screen's row. Run 1 refuses any
  session after 2021-12-31. A new source called on a 2022 session under an exploratory purpose, and with no purpose,
  refuses; `p14` and `rl3` under this file's id likewise.

## 17a. The build change this pin implies (Q-296's specification, widened by the lead's rulings of 2026-12-10)

F-14's build (E-390: wt/wt-features 04e7ae6..5be1c24, merged at b115878) becomes this file's build by the changes
below. E-395 (3) limited the build's change to the bracket set; **the lead's ruling on the red team's B-1 widens it**:
the deciding statistic (e_bal), its supply line, W4 and mutations (v) and (vi) are build items, and so are the lead's other
rulings of 2026-12-10 (the list's categories, the gap rebook) and the reporting items this file adds. Items 1 to 3 are
the bracket set's; items 4 to 9 the rulings'. Nothing else in the code changes but the calibration gate before run 1
(below, "Still before run 1"; the red team's n-4). The lead then runs this file's
calibration as a new clean run from the build's commit (E-395 (3)).

1. **`extended/ts_screen.py`:**
   - `DECLARATION_REL`, `DECLARATION_ID` and `DECLARATION_SHA256` name this file as pinned (its path, `F-15`, and the
     LF sha256 of this file, as its pinning row carries it -- what `check_pin` compares), so `check_pin`,
     `pinned_text`, `declared_grid` and `seed_block` read this file (its section 14 seed row, an eight-digit block, in
     the form `_block_from` reads);
   - `WS = (1.0,)` (F-14: `(1.0, 1.5, 2.0)`); `W_LABELS` keeps `1.0: "1"`, so a variant's id still ends `:<k>:1`;
   - `NULL_MEAN_CELLS = (("W1", 1.0), ("W2", 1.0), ("W3", 1.0))` (section 14's c = 0 to 2);
   - **`STREAM_W4 = 8`** added to the streams and to `STREAMS` (section 14);
   - **the per-side supply line** (50 of each side in each year, section 11) as a constant beside K1's 100;
   - **the list's categories**: the six new ones as a constant, `p14` and `rl3` outside it (section 9);
   - `declared_grid`: its check `6 * n_set` becomes `len(K_NAMES) * len(WS) * n_set` (2 x n_set), and its and
     `check_count`'s messages say two brackets;
   - unchanged: `STAGED_BRACKET`, `STAGED_TOP`, `N_LIST`, the dates, the purposes, streams 1 to 7 and every other
     constant.
2. **`extended/ts_calibration.py`, the bracket set:** `BRACKETS = {"W1": (1.0,), "W2": (1.0,), "W3": (1.0,), "W4":
   (1.0,)}`; `MUTATIONS`' `unclustered` and `r0_twice` at `("W1", (1.0,))`; its docstring's w = 2 words.
3. **Words only:** docstrings and messages that say "six brackets", "372" or "F-14" where they mean the running
   declaration -- **`ts_screen` meaning both `extended/ts_screen.py` and `scripts/ts_screen.py`** (the red team's m-4),
   `ts_runner`'s offer cache, `ts_book`'s usage line, `ts_reader`'s refusal messages -- and the modules' `TASK` labels.
4. **`extended/ts_stats.py`, the deciding statistic** (B-1's ruling): e_bal per year and averaged over the half's
   years, its influence values u_d and the linearised SE_s and SE_w, the larger deciding, its n_eff (section 9);
   `score` reading e_bal; `choose` and `rank` on e_bal, `choose` freezing only a pick with e_bal > 0 (F-14: e_bar > 0);
   `rank` listing only the six new categories and reporting `p14`'s and `rl3`'s places beside; `k_lines` with the
   per-side line; the pooled e_bar and its F-14 ratio-form SE kept, computed beside; the gap flag of a listed pick.
5. **`extended/ts_runner.py`, the result columns:** per variant and per half, e_bal, e_bal,y a year, SE_s, SE_w, n_eff,
   the pooled e_bar and its SEs, the trades and the excess per side and per year, K1's per-side counts, the category;
   the gap rebook's count, share and e_bal (section 12) and the unread-flatten-bar count and summed excess (section 9
   (d) 1); per pick, side and year, the mean minutes held, the mean minutes held over the stop and the year's drift
   mu_y (section 12, the red team's n-1); each computed from the trades already walked at trade level (the exit kind,
   the exit bar's open, the fill and exit times, the fill and the stop) or, for mu_y, from the year's bars alone,
   **with the walker's default and its booking unchanged** (`extended/walker.py` is not edited; the identities
   rest on it); the reporting items of section 12 that Q-294b has not built.
6. **`extended/ts_freeze.py`, the recompute:** `run1_rows`, `check_run1_file`, `check_picks` and `check_list` read the
   e_bal columns, the per-side counts and the category; `check_list` also recomputes the gap flags; the guards of
   section 17 (a `p14` pick ranked in, a pick listed on its pooled e_bar, a gap flag dropped).
7. **`extended/ts_calibration.py`, the calibration:** W4's world (`make_world`, its drift and its side draw, each
   flipped at the year boundary, section 17; stream 8, its replicates through the same book); `statistics` reading
   e_bal and its linearised SE, with the empty-side exclusion counted; mutations (v), the pooled e_bar, and (vi), e_bal
   balanced over the half, in `MUTATIONS` at `("W4", (1.0,))`, each read by the mean check (the mutations' reads 6:
   change 2);
   `verdict` passing the declared statistic in W1 and W2 (rates and mean) and W4 (mean), and failing every mutation
   where it is read; the record's beside columns (W1's first-trade and later-trade mean g / S, the pooled e_bar's mean,
   W4's rates, the excluded count).
8. **The result names, tied to the declaration** (the red team's m-3): the calibration's `ts15_screen_calibration`
   (`scripts/ts_screen.py`; F-14's `results/ts_screen_calibration.csv` stays on record and is never overwritten), and
   `ts_runner`'s `RUN1_NAME`, `RUN2_NAME`, `FREEZE_NAME` = `ts15_screen_run1`, `ts15_screen_run2`,
   `ts15_screen_freeze` (the `.json` suffix kept, as F-14's freeze name has it).
9. **Tests**, each written before its code: the `tests/test_ts_*.py` constants that assume six brackets, 372 variants,
   five null-mean cells or seven streams are set to this file's counts, each with a planted control (a variant at
   w = 1.5 or w = 2 and a third bracket per k, refused by `check_count`; a fourth null-mean cell refused); section 17's
   e_bal, gap-rebook, list and calibration tests; a new draft test of this text (section 10's figures and section 8's
   counts recomputed from the formulas, the seed block found nowhere else), tied to this file in `tests/draft_ties.txt`;
   `tests/test_ts_draft.py` stays F-14's, on F-14's unchanged pinned text.

**Following without an edit** (each reads `TSS.WS`, `TSS.NULL_MEAN_CELLS` or the statistic's functions): `ts_runner`'s
stage A (`ceilings` computes k\*(1) only; `k_key`), its books and the freeze fields; `ts_freeze`'s staged rule (its
second stage is the one other bracket); `ts_synthetic`; `scripts/ts_screen.py`'s null-mean loop.

**Not changed:** the walker and its stop booking, the book, the sources and their sides, the freeze guards' existing
cases, the reader door (`ts_reader`), `results.py` and every file frozen until Q-189 (E-384 (3)), `vendor/`.

**Still before run 1, as Q-294b's items (the red team's m-4):** the reader's purposes `ts_choose` and `ts_rank`
(`ts_reader`'s production door refuses until they are added under their row), the news-window loader (`ts_runner._prod_context`
raises `NotBuilt`), and production k\*(1) on the reference design's choice-year walks (`ts_runner._prod_ceilings` raises
`NotBuilt`). The calibration (synthetic) does not wait for them; run 1 does. **And the calibration gate** (the red
team's n-4; declared here, built in this file's build round beside items 1 to 9, the one code item outside them): run
1 refuses unless `results/ts15_screen_calibration.csv` verifies by its manifest (`extended.results.verify_result`),
its manifest records `passed` true (in its `parameters`), `prereg_id` F-15, and this file's seed block (its `seed`,
section 14) -- section 11's stage 0 and section 16's refusal made code, so F-14's failed record under its own name
(`results/ts_screen_calibration.csv`, E-394) can never stand in for it; its test, written before its code, plants a
failed record (a verifying manifest with `passed` false) and is refused.

## 18. The pin's conditions and the open questions (the lead's)

1. **The power of the operator's size, and where confirmation goes (sections 8 and 10).** Every variant being exposed,
   nothing is confirmed on 2022-2023 (m_conf = 0), and those years could not have confirmed the operator's two points at
   any count, one included, even were they fresh. **The alternatives, each the lead's to rule or to put to the
   operator:**
   - (a) **count every variant** (m = 124) or (b) **count the confirmable picks** (the third text's m_conf at most 3):
     both moot -- nothing is confirmable (the fix check's FB-1).
   - (c) **cross-fit** -- choose on 2020-2021 and read on 2022-2023, then the reverse, and test each category's choice
     procedure on both halves together: **not adopted** (it departs from E-372 (8)'s "chosen on 2020-2021, confirmed
     once on 2022-2023"); described only. Every variant being exposed, it could rank but never confirm; it would read
     every variant on 2022-2023 and needs a calibrated combination of two dependent statistics.
   - (d) **The later exam on pre-2020 NQ -- withdrawn by E-385 (1)** (no older data is read; the list enters the
     combined survey as declared inputs; F-14's text kept below for the record only). F-14 had it as the route to
     confirmation the lead ruled; a separate, later, read-once declaration, not drafted here (a future queue item).
     Under the operator's ruling E-375 (1) and Stage 2 D-271's
     era rule: each listed trigger as frozen here, read once on the older years, **behaviour in R only, never a money
     step**, reported era by era with D-271's flag (the eras differ when the year-block bootstrap interval of their
     difference excludes zero), under D-271's today's-regime stop floor and with no era's costs in the behaviour step;
     tested at one-sided 0.025 / (the list's size), its power planned in section 10 by the formula there; a candidate
     passes both it and the held-out test (2024-2026, the held-out test's own, never read by this file). How a value
     computed on 2020-2021 (a k, a threshold, a cutoff) carries to the older years is that declaration's to fix before
     it reads. **Its data source is open:** `docs/OPERATOR_SETUP.md` item 7 (QuantConnect's NQ history, free) or item
     8 (Databento's 2010-2019, a purchase, not authorised). Earlier NQ is not unread: Stage 2 read the opening-range
     breakout on NQ from 2009, IM2 on NQ 2009-2019 (its VWAP stop), the open reversion on NQ 2009-06-01 to 2014-05-27,
     FV1 to FV3 from 2009 and the gap reversal on ES 2009-06 to 2014-05, so that declaration carries its own exposure
     ledger, section 2's rule applied to the years it reads. **If the list is empty, no older data is read.**
   - (e) **a category-level pooled test** (E-372 (3)'s "pools variants and years by a declared rule"): one one-sided
     test per (category, side), its settings averaged at the declared brackets, trades de-duplicated by (session,
     alert) and clustered by session, on all of 2020-2023 with no choice; every variant being exposed, it too could
     only rank here; a different protocol from E-372 (8): the operator's ruling.
2. **The exposure** (section 2): ruled by the lead on the fix check (FB-1): every variant exposed, S1's `glbx` and
   `pday` in the ledger, the mirror's exception dropped since it saves nothing. Any further exposure is ruled at the
   pin, never after.
3. **The pin-order condition** (section 2): no 2022-2023 real-path, per-year or per-side reading of any trigger here
   before the pin, Q-279's practice round included; a reading of a kind exposes that kind; the pinning row states the
   check.
4. **The edge's credit.** Under CHARTER 3.2 the survey redraws every outcome at driftless odds, so a trigger's edge
   earns nothing there; the screen's LB is never credited (section 9), and (with the pre-2020 exam withdrawn, E-385
   (1)) whether a listed trigger's edge is ever credited is only the full survey's declaration's (the operator-intent audit, item 2, option (i)). That is
   the survey's declaration, under the operator's choice.
5. **`tier1_news_window_bounds`** is in `config/rules_extended.yaml` on master since E-373 (from wt/wt-firms
   8e979fe), structured and adopted with status `changed` under E-376 (1), and read only through
   `extended.tier1_window.load()` (the key in its `ADOPTED_CHANGED`); MNQ's line is unread (section 5).
6. **The news data item** (section 5): answered since F-14's pin by E-383's calendars and gap rulings and E-387 (1)'s
   blocks, built in the news-window loader (Q-294b) before any bar is read.
7. **The membership event.** The full survey that takes these triggers must be Topstep's one member search of the NQ
   held-out test (the design-search template section 2: at most one per firm before the membership event); F-13 is
   shelved (E-384 (1)), and the combined survey of E-385 (2) is that search if it pins first.
8. **The reader's purposes** `ts_choose` and `ts_rank` (section 16), added under their row before the build reads a
   bar.
9. **The compute** (section 15): at w = 1 only the pessimistic bound fits in one process and is run 1's gate; the
   lead's measurement at 5be1c24 is a guide for run 1 (synthetic sessions, stand-in ceilings) and an upper bound for
   the calibration, which adds W4's 2,000 replicates at about the `replicate_W1` unit; the pinning row states the
   projected wall times from it; run 1's workers are set from a real-bar peak; the staged fallback stays declared and
   is not expected to apply.
10. The red team's read of this text; the gatekeeper's approval; the seed search at the pin.
11. **The later exam's declaration** (item 1 (d)): withdrawn by E-385 (1); no older data is read.
12. **The side-balanced mean -- resolved by the lead's ruling on the red team's B-1** (2026-12-10): e_bal, per year
    and averaged over the half's years, decides the choice, the ranking and the list (section 9), with its linearised
    SE, the per-side supply line (section 11), W4 and mutations (v) and (vi) (section 17); the pooled e_bar is reported
    beside. What e_bal does not remove (a drift changing within a year with the lean; a conditional drift correlated
    with the side; a difference between the sides in time held per unit of stop, the red team's n-1) is stated in
    section 9 (f) and shown beside by the per-side and per-year rows and, for the third, by its own columns (section
    12), never deciding.
13. **The book's later trades** (section 9 (d) 2): checked net of the exit-cost offset by the calibration's W1 and W4
    mean checks, not bounded by the pair argument; W1's first-trade and later-trade mean gross is reported beside (the
    red team's m-1, whose scratch check found the later trades' paired mean gross negative in four laws and the busy
    rule below not needed on that evidence). The alternatives, each a code change beyond section 17a and so not drafted: a side-symmetric busy rule
    (the book stays busy until both the trade's exit and its mirror's would have come, which makes every later slot
    side-free and the pair argument exact for the whole session), or deciding on the single-account population.
14. **The unread flatten bar** (section 9 (d) 1): reported beside on real bars (section 12). The alternative, a code
    change beyond section 17a and so not drafted: cap the favoured side at its target on an unread flatten bar, and
    book the adverse side at that bar's open when it opened beyond the stop.
15. **A fresh seed block** (section 14): F-14's block is not reused (its calibration drew it and its w = 1 readings are
    on record). The gatekeeper writes the new block, eight digits, and its search at the pin, the search excluding the
    red team's scratch keys of its F-15 review and the three-way seed module's blocks (the red team's m-7).
16. **The count carried into the combined survey** (E-385 (1)): this file reads E-385 (1)'s "the screen's 372 variants
    are carried into the combined survey's count" as this file's 124, F-14 having read nothing; the combined survey's
    declaration takes it from there.
17. **The pin-order check again** (section 2): Q-281's supply probe (E-386) and H4's as-traded P-14 reading (H4-A,
    E-386 to E-393) ran after F-14's pin; the pinning row states whether the probe holds any per-year or per-side
    outcome of a trigger here (H4's reading is of `p14`, already exposed: nothing changes, the red team's m-6).
18. **One build serves one declaration** (section 17a): the build is pointed at this file and F-14 never runs; keeping
    both runnable would need the declaration as a parameter, more code than the bracket set, and is not proposed. The
    result names are this file's (`ts15_screen_*`), so F-14's calibration record is never overwritten.
19. **The per-side supply figure** (section 11): at least 50 of each side in each year, the challenger's example, taken
    as the safe default; the lead confirms it or sets another before the pin (a figure is pinned now, never after).
20. **W4's sizes** (section 17): a drift of +0.2 ticks a minute and a long share of 0.7 in 2020, flipped to -0.2 and
    0.3 in 2021 (the red team's n-2, the lead's ruling), declared here as the sizes the red team's re-read scratch
    check read (its case A); the lead confirms them before the pin. A larger drift or lean only widens mutations (v)'s
    and (vi)'s failures; a smaller one could let them pass, which is why the sizes the scratch check read are the ones
    declared.
21. **The gap flag** (sections 9 and 12, the lead's ruling of 2026-12-10): it flags, deciding no membership or order;
    whether a flagged trigger enters the combined survey is that survey's declaration's.

## 19. Anything chosen after seeing results

- **The bracket set** (w = 1 only) was chosen after F-14's calibration record was read (E-394: `results/ts_screen_calibration.csv`,
  synthetic, no bar), by the operator's ruling on E-395's derivation. The reason is the derivation (section 9), not
  the record; no market outcome of any trigger was read, and this file's calibration is a new run on a fresh block
  (section 14). That new calibration redraws, on a new block, a law whose w = 1 lines already passed on F-14's block
  (E-394) for F-14's pooled e_bar; with e_bal deciding, its W1 to W3 read a new statistic on that law, and W4 is new.
- **The deciding statistic (e_bal), W4 and its sizes, the per-side line, the list's categories and the gap flag** were
  chosen after the red team's and the challenger's reads of this draft and the red team's synthetic scratch check
  (exploratory, no result file, no bar), by the lead's rulings of 2026-12-10. No market outcome of any trigger was
  read for them.
- **W4's flip at the year boundary and mutation (vi), the exposure columns (minutes held, minutes held over the stop,
  the year's drift), the calibration gate before run 1 and the note on the SE** were chosen after the red team's
  re-read of this draft and its synthetic scratch checks (exploratory, no result file, no bar), by the lead's rulings
  of 2026-12-10 (revision round 2, change 16). No market outcome of any trigger was read for them, and no sizing of the
  exposure channel from bars was made.

*(Nothing else. Anything added after a reading is exploratory, reported apart, `exploratory=True` in its manifest, and
recorded in its own decision row -- never added to this file once pinned.)*
