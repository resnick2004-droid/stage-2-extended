# F-15: the trigger screen on NQ's search years, read at w = 1 only (family TS, Q-296) -- draft

**Status: a draft (Q-296, 2026-12-10), written on the text of `prereg/F-14_trigger_screen.md` (pinned by E-381) and
changed only where reading every bracket at w = 1 requires it (E-395 (3)); every change is listed in "Changes from
F-14" below, with its reason. Nothing of it is built, run or read.** No bar has been read for it, no offer counted, no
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
   - **N_list = 4, unchanged**: the list's size is the lead's "top few", at most one pick a category, so at most
     min(4, 8) = 4; no bracket enters it. **Every alpha built on it is unchanged:** LB's one-sided level 0.025 / N_list =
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
   - **the calibration's cells** (section 17): (world, bracket) cells W1 x {1} + W2 x {1} + W3 x {1} = **3** (F-14: 2 +
     2 + 1 = 5); the null-mean pilot's cells c = 0, 1, 2, so stream 6 draws i = c R_0 + j over 3 x 2,000 = 6,000
     indices (F-14: 5 x 2,000 = 10,000); the declared statistic's pass-line reads: 2 cells (W1 and W2 at w = 1) x (2
     rate levels + 1 mean check) = **6 checks** (F-14: 4 x 3 = 12); the mutations' reads: (i) and (iv) in W1, (ii) in
     W2, (iii) in W3, each at w = 1 = **4** (F-14: 2 + 1 + 1 + 2 = 6).
   *Reason:* the counts follow the bracket set (change 1).
3. **Section 9's null-mean argument restated for G = L, under any drift law** (sections 9, 10, 17). F-14's argument
   held only for a driftless price; this file's **pair argument** shows, on bars and with the walker's own rules, that a
   long and a short entered at the same bar and price have a summed gross at or below zero on every path when the
   target equals the stop, so the null mean of e is at or below zero whatever the drift's law when the side is a fair
   coin independent of the path (or the path's law is symmetric under reflection and the side independent of it); it
   says exactly which exit-cost asymmetry is allowed (the stop's extra tick, the flatten's two: any exit charged more
   than r0's least) and why it can only lower the mean. On real bars a trigger's side is not a coin, so it adds,
   beside and deciding nothing, each pick's side-balanced mean (section 9 (f), section 12). *Reason:* the brief's
   item 2; E-395 (1).
4. **E-395 (4)'s second-order point** (section 9 (e)): the bars' sub-steps with stops booked at the stop price are
   shown nil at w = 1 for each trade (the pair argument books both barriers at their prices on both sides and uses no
   martingale property); two residuals are named and bounded -- an unread flatten bar gapped beyond a barrier (absent
   from the calibration's worlds; reported beside on real bars) and the book's later trades of a session (bounded by
   the calibration's W1 mean check). *Reason:* the brief's item 3.
5. **Section 17's calibration at w = 1 only**: W1 and W2 trade the 20-tick stop at w = 1 only (W3 already did); the
   pass line reads W1 and W2 at w = 1; mutations (i) and (iv) are read at w = 1 only; the null-mean cells are the
   three of change 2. **Kept unchanged:** the worlds W1 to W3 and their laws, W1's pilot rule (read at w = 1 already),
   s_W's rule (stream 7, read at w = 1 already), the streams 1 to 7 and their roles, R = R_0 = 2,000, R_P = 200, the
   bands, the four mutations and their worlds. The words "synthetic driftless worlds" are corrected to what the worlds
   are -- mean-zero drifts and a fair-coin side -- which changes no world; W2's and W3's side, one fair coin a week (the
   build's reading of F-14, accepted under E-387 (2)), is written as declared, since section 9 (b) rests on it.
   *Reason:* change 1; nothing else is forced.
6. **A fresh seed block** (section 14): the streams and keys are F-14's, but the block is new, written by the
   gatekeeper at the pin and found nowhere else; F-14's block is not reused. *Reason:* F-14's calibration has drawn its
   block's streams 2 to 7 and its w = 1 lines are on record (E-394); reusing them would pin a calibration whose result
   is already known, and a seed is never shared between declarations (worker-protocol 3a item 1).
7. **Section 15 (E-333) at w = 1 only**: the multiplier arithmetic recomputed (at most 2 books a setting-session, not
   6), and the lead's pre-pin measurement at 5be1c24 (`%LOCALAPPDATA%\stage2-extended-lead\ts_measure_5be1c24.json`,
   synthetic, its log beside it) cited by its fields, no figure typed; how the w = 1 projection follows from it is
   stated. *Reason:* the brief's item 4.
8. **The build change this pin implies** (new section 17a): the constants and functions that restrict the bracket set
   and point the build at this file; no other code change. *Reason:* the brief's item 5.
9. **Rulings on record since F-14's pin, carried as they bind F-14** (sections 5, 12, 13, 18): E-383's and E-387 (1)'s
   news calendars and blocks replace F-14 section 5's "build data item" paragraph, as built in the news-window loader
   (Q-294b); E-390's reporting items (Q-294b) are listed in section 12; E-385 (1) -- no pre-2020 exam; the short list
   enters the combined survey as declared inputs, labelled exposed, never credited, and the screen's variants are
   carried into that survey's count, here 124 -- supersedes F-14's later-exam clauses for this file too (sections 0,
   10, 13, 18 say where). *Reason:* the brief's item 6 ("everything else as F-14, including the reader purposes and
   the news blocks"); a declaration cites the rulings in force when it is pinned.
10. **Section 19** records that the bracket set was chosen after F-14's synthetic calibration record was read (E-394,
    E-395); no market outcome was read. *Reason:* anything chosen after a look is labelled.

**What did not change:** the hypothesis and its categories (section 1); the exposure rule, the ledger and the empty
confirmable set (section 2); the contract fit and conduct (section 3); the years (section 4); the entries, latency,
windows, book, walk and costs (section 5); every category's settings (section 6); the statistic, its clustering, the
choice and ranking rules and their form (section 9; at w = 1 the score (e_bar - SE) / (1 + w) is (e_bar - SE) / 2, the
same order as e_bar - SE); the kill lines (section 11); the reported items (section 12, with E-390's and the two beside
items of changes 3 and 4); the short list
and what a fail means (section 13); the run order, freeze and refusals (section 16), with this file's id; the reader
purposes `ts_choose` and `ts_rank` (Q-294b).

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
one that effect is exactly zero, whatever the trend (section 9 shows why), so a positive reading can only come from the
trigger. Which reward-to-risk the user trades is decided later, by the journey's own rules (per-phase R:R).

**What it already knows.** Every one of these triggers was studied before on these same years, directly or through a
side very close to its own (Stage 2's breakout and level atlases, its momentum, since-the-17:00-open and gap rules, its
opening-range filters). So for every variant -- all 124 of the 124 -- 2022 and 2023 are not fresh, and a good reading
there cannot count as proof. Every variant is read and reported, labelled "exposed: not a confirmation". Nor did the
earlier work make the fades and reversions look worse on these years: Stage 2's trend-following sides grew less than
the coin plan on 2020-2023 and more only later, so a fade could ride that era here.

**How it ranks.** On 2020 and 2021 only, each category's best (setting, entry, bracket) is picked by a fixed rule: at
most eight picks, one a category. Those picks are written into a file whose fingerprint is recorded in the log before
anything of 2022 or 2023 is read; the runner refuses to read those years until then, reads them once, and a crash spends
the reading. The picks whose average excess, pooled over 2022 and 2023 together, stays above zero, each year passing the
supply and safety lines (at least 100 trades in each ranking year among them), are ranked by a fixed rule, and the first
four at most make **the short list** (section 9's rule governs these words). Nothing on it is called confirmed: it is a
list of leads, not a finding. Nothing from 2024 on is read.

**After the list (E-385 (1)).** F-14 planned a later exam of each listed trigger on NQ before 2020; the operator
withdrew it (E-385 (1)): 2024-2026 stays sealed and is the one deciding test. A listed trigger enters the combined
survey as a declared input, still labelled exposed and never credited as edge, and the screen's 124 variants are
carried into that survey's count. No older data is read. The text below keeps F-14's planning of that exam (sections
10, 13 and 18) for the record only; where it speaks of the exam, E-385 (1) governs.

**What it can and cannot see (section 10).** At the size the operator fixed, telling a 47 % trigger from a 45 % trigger at one to one takes about
4,900 independent trades for one trigger tested alone, and about 7,000 for each of four listed triggers tested
together. Two years hold about 490 trading sessions; at five trades a day at most, a variant has at most about 2,440
trades there, and trades on one day are not independent. **So 2022-2023 could not confirm a two-point edge even were
they fresh.** With four listed, 2,440 independent trades would detect about 3.4 points of win rate and 488 about 7.6
(section 10 gives the formula).

**What a fail means.** A pick whose pooled 2022-2023 excess is not above zero, or that fails a supply or safety line in
either year, is not listed; nothing of it is rerun, re-tuned or re-chosen. If the list is empty, nothing goes on to the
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
bars (E-394), so it exposes nothing.

**The pin-order condition.** This file is pinned **before** any real-path, per-year or per-side reading of a
2022-2023 outcome of any of its triggers is produced or read, Q-279's practice round included. The pinning row states
that none exists beyond those listed here (the lead's check of `results/`, the read ledger and the worktrees'
outputs), stated again at this file's pin -- Q-281's supply probe (E-386) ran after F-14's pin, and the lead's check
says whether it holds any per-year or per-side outcome of a trigger here (a count of offers exposes nothing).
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
| supply line K1 | trades a year a variant needs | fixed | 100 in each choice year; 100 in each ranking year | declared (section 11) |
| N_list | the most triggers on the short list | fixed | 4 | the brief ("the top few"); the lead's ruling on the fix check |
| the short list's rule | which picks are listed, in what order | fixed | section 9's ranking rule: K1 to K3 in each ranking year, e_bar > 0, ranked by (e_bar - SE) / (1 + w) | the lead's ruling on the fix check |
| the calibration's worlds and R | the check of the deciding statistic | fixed | section 17's W1 to W3, their brackets, R = 2,000 replicates each | B-2 of the red team's read; r-1 to r-3 of its re-read |
| the calibration's null mean mu0 | the centre of its rate checks | estimated per world at w = 1 on stream 6's pilot, R_0 = 2,000 world replicates | FB-2 of the fix check |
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
  category, so at most min(4, 8) = 4), and it is the count F-14's later exam on pre-2020 NQ planned for (sections 10 and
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
  for other questions); the screen is an exploratory ranking inside the search years, not a test of anything; with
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
         the sum is at most zero; otherwise both walk from the next bar as above. The pair is the opposite side at the
         same fill bar and price (the walker's mirror at `rule_fill`).
      4. *Gaps and sub-steps.* A bar gapping through a stop books -S for either side, and through a target +S, so no
         overshoot past a barrier enters either side's booking: the pair's sum depends on which barrier is reached first
         and on the flatten, never on the overshoot.
      5. *One-cancels-other groups* book the worse walked trade (`components._worse`), which only lowers g.
    - (b) **The null mean.** The null is that a trade's side carries no information about the path after its entry.
      (i) If the side is a fair coin independent of the path -- the calibration's worlds: W1 a coin a session, W2 and W3
      a coin a week -- then E[g] = E[g_long + g_short] / 2 <= 0 **whatever the law of the path**: a drift fixed in a
      session or a week, a drift that moves within a session, volatility regimes, any sub-step law. (ii) If the path's
      law is unchanged by its reflection about the entry (a drift law symmetric about zero with symmetric increments, as
      every world's Gaussian drifts are), then, the walker's rules being the same for both sides, a long on the
      reflected path is a short on the path, so E[g_long] = E[g_short] = E[g_long + g_short] / 2 <= 0 for any side rule
      independent of the path. Under either, **E[e] = E[g - x] / S <= E[g] / S <= 0.** No martingale property, no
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
    - (d) **Two residuals, named and bounded.**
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
         not cover. It is second order: it moves a later trade's slot by the minutes between a touch of S and a trade
         through of S + 1. Its sign is expected at or below zero, not proved: under a drift the side the drift favours
         exits later (by the trade through) and so takes fewer and later trades in the sessions the drift helps it,
         the side it hurts more and earlier ones. **It is bounded by a declared check:** section 17's one-sided mean
         check reads the uncentred e_bar through this book in W1 (up to five trades a session, its session drift on), and
         a positive residual beyond 2.576 replicate standard errors fails the calibration, so the screen does not run.
         On real bars, the single-account population (each session's first taken trade, section 12) is the reading (a)
         covers exactly.
    - (e) **E-395 (4): the bars' sub-steps, with stops booked at the stop price.** At T > S with no drift, booking a
      stop at -S credits the trade the overshoot past the stop (a gap, or a sub-step beyond it) while booking a target
      at +T forgoes the overshoot past the target, and the stop is reached more often than the target (about T / (S + T)
      of trades), so the credit outweighs: the gross's mean is positive by about the mean overshoot times the difference
      of the two shares, covered there only by the stop's one exit tick. **At T = S it is nil for every trade**: by case
      4 of (a) both barriers are booked at their prices for both sides, so no overshoot enters the pair's sum, and (b)
      uses no property of the exit price's law. The worlds' bars are built from four sub-steps a minute rounded to whole
      ticks (`extended/ts_calibration.py`), which (a) and (b) cover as they stand.
    - (f) **What "a side independent of the path" asks of real bars.** A trigger's side is not a coin: with a share p
      of long trades and a market that drifts over the read, the pooled null mean of e can be positive by the drift
      times the imbalance -- the market's net move, not the trigger's timing (NQ fell through 2022 and rose through
      2023). F-14 met this by reporting each pick's excess per side and per year (section 12), kept. **Added beside,
      deciding nothing:** each pick's side-balanced mean e_bal = (e_bar_long + e_bar_short) / 2, from section 12's
      per-side figures, whose null mean is at most zero by (a) whatever p, when the long and the short trades'
      post-entry paths share one law; a drift that changes over the read moves it too, which the per-year rows show.
      Whether e_bal should decide is the lead's (section 18 item 12).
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
- **Day clustering.** Trades of one session share its drift and range, so they are not independent. For a variant,
  with E_d the sum and n_d the count of its excesses in session d over D sessions: the mean excess is e_bar = sum E_d /
  sum n_d, and its standard error is the session-clustered ratio form, SE_s^2 = D / (D - 1) x sum (E_d - e_bar n_d)^2
  / (sum n_d)^2; the same with calendar weeks as clusters gives SE_w (G_w weeks), the week of a session the ISO week of
  its trading date (the date of its 08:30 open; a session opening at 17:00 belongs to the next trading date). **SE is
  the larger of SE_s and SE_w**, and its clusters G are that one's (D or G_w). **The effective count** n_eff = s^2 /
  SE^2, s^2 the trade-level variance of the excesses: the number of independent trades the reading is worth.
- **The choice rule (stage B, choice years only).** In each category, among its variants passing K1 to K3 on the
  choice years, the variant with the largest **(e_bar - SE) / (1 + w)** is its **pick** (the one-standard-error lower
  bound in win-rate points, so brackets compare on one scale; ties: more trades, then the lower id in section 6's
  order). One variant a pick: its setting, its entry and its bracket together; every variant being exposed (section
  2), one pick a category, at most eight. A pick whose e_bar is at or below zero is not frozen: the category carries
  nothing to the ranking years and closes there. The choice-year figures are in-sample within the choice block
  (section 12).
- **The freeze (section 16).** The picks -- each variant's id, exposure, rule, entry, k and w values per session,
  thresholds, terciles and cutoff -- are written by run 1 to one freeze file, its sha256 written in run 1's result
  manifest, committed, and pinned in the lead's freeze row with run 1's result file and its manifest **before any
  2022-2023 outcome is read**. Nothing in it is changed after.
- **The ranking rule (stage C, the ranking years only, read once; exploratory).** A frozen pick is **eligible** for the
  short list when K1 to K3 hold in each ranking year (K1: at least 100 trades in each of 2022 and 2023) and **e_bar > 0
  pooled over 2022-2023** (one mean over both years' trades, not a mean a year). The eligible picks are ranked by
  **(e_bar - SE) / (1 + w)** on 2022-2023, largest first (ties: more trades, then the lower id in section 6's order),
  and the first **N_list = 4** are **the short list**. The rule's form is fixed now and reads only these statistics; no
  other figure and no judgement enters it. **Every pick, listed or not, is reported "exposed: not a confirmation": it
  never holds, whatever its LB.** Beside it, deciding nothing: LB = e_bar - t\* x SE, t\* the 1 - 0.025 / N_list
  quantile of Student's t with G - 1 degrees of freedom, G the clusters of whichever SE is larger; n_eff against
  n_req(N_list, 1) of section 10; and e_bar and SE on the choice years.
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
it per pick (r0 against `walk_net`).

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
  **K1** at least 100 trades in each choice year; **K2** the share of trades reaching the 15:10 flatten or a news
  flatten at most 5 % overall and in each choice year (D-212 (2) as D-308 (3) raised it); **K3** realised risk within
  10 % of intended on at least 90 % of trades (D-308); the positive control (section 17) on record.
- **Stage B (choose on the choice years):** section 9's choice rule, one pick a category.
  **Kill B:** a category with no variant past K1 to K3, or whose pick's e_bar is at or below zero, carries nothing to
  the ranking years.
- **The freeze** (section 16): the picks pinned before stage C.
- **Stage C (the ranking years, once; exploratory):** run 2 reads only the frozen picks: K1 to K3 in each ranking
  year (**K1** at least 100 trades in each ranking year; K2 and K3 as at stage A, on each ranking year), e_bar and SE
  pooled over 2022-2023, and LB beside; section 9's ranking rule forms the short list. **Kill C:** a pick with a K
  line failing in either ranking year, or its pooled e_bar at or below zero, is **not listed**, and its category ends
  here.

## 12. Reported beside, never deciding

Per variant, on each half's years it was read on, and per year and per volatility tercile (section 4): the trades;
the real win rate; the realised reward-to-risk (mean win over mean loss, in R); the expectancy per trade in R and in
dollars after costs (one MNQ, one NQ); e_bar, SE_s, SE_w, n_eff; the flatten share; the offers skipped while busy; the
stand-aside days by reason; the share of resting fills whose fill bar touched the stop (the fill-bar rule's reach).
**The single-account population** (each session's first taken trade only) with the same columns. **Each category's
table by entry type and by bracket** on the choice years, so a trigger paired with a poor bracket is visible beside its
best pairing. **For each pick: its excess per side (long, short) and per year** -- NQ fell through 2022 and rose
through 2023, so a pick whose trades lean to one direction can earn from the market's net drift rather than the
trigger; the one-sided p-value at its LB's level; its exposure label; and the walk's zero-edge value beside r0 (section
9), so r0's understatement of its excess is visible; **added by this file (section 9 (d), (f))**: its side-balanced
mean e_bal = (e_bar_long + e_bar_short) / 2, and its trades booked on an unread flatten bar (the bars ending 15:09 and
15:10, a window's flatten bar) that opened beyond the trade's target or stop, their count and their summed excess. These
are Q-294b's reporting items with E-390's (the year and tercile splits, the realised reward-to-risk, the dollars, the
stand-aside days by reason, the fill bar's stop-touch share, the per-side and per-year figures, p at LB's level,
`walk_net` beside r0, `results/variants.jsonl`, and the trades kept at trade level). **The choice-year figures are in-sample
within the choice block:** the thresholds x_q and v_q, the terciles, RL3's cutoff and the brackets' k values are
computed over all of 2020-2021 and applied to 2020-2021's own trades, so a choice-year excess is no causal reading;
only the ranking years' reading of a frozen pick is out of sample, and it too is exposed (section 2). Nothing here
decides; variants not frozen have no ranking-year column.

## 13. The short list, and what a fail means

- **The list:** the first **N_list = 4** eligible picks by section 9's ranking rule, best first; each with its rule,
  its entry type and latency, its bracket (k, 1), its thresholds and cutoff, its figures on both halves, its LB beside
  and its label "exposed: not a confirmation". **Nothing on it is confirmed, credited or carried by this screen.**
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

## 14. Seeds -- by role

The screen's readings draw nothing: the real path, no redraw, no bootstrap (its standard errors are closed-form). **Two
roles**, one block: **the build's synthetic tests** (the positive control's driftless and drifted bars, the
shift-invariance test's random walk) and **the calibration** (section 17's worlds W1 to W3, W1's pilot, W2's pilot, the
null-mean pilot and their replicates). The integer is a fresh block the gatekeeper writes at the pin (the table
below), found nowhere else (the house search over every tree, ref and the vendored snapshot, its record in the pinning
row); **it is not F-14's block** (E-381): F-14's calibration has drawn that block's streams 2 to 7 and its record is on
file (E-394), so reusing it would pin a calibration whose w = 1 readings are already known, and no seed is shared
between declarations. Every stream is a child
`default_rng([seed, stream, i])` (E-171), all of one length, i the replicate or test case. **The streams, fixed now:**
stream 1 the build's synthetic tests; stream 2 W1's pilot (which sets W1's drift spread, apart from every replicate);
streams 3, 4 and 5 the replicates of W1, W2 and W3; **stream 6 the null-mean pilot** (section 17: each world's mu0 at
w = 1, its own world replicates, apart from stream 2 and from every replicate checked), **each (world, bracket) cell on
its own disjoint index range, i = c R_0 + j**, c the cell's index in the order W1 at w = 1, W2 at w = 1, W3 at w = 1
(c = 0 to 2; F-14's five cells less its two at w = 2) and j = 0 to R_0 - 1, so no two cells share a draw; **stream 7 W2's pilot**
(section 17: the week drift's spread s_W for W2 and W3, step s drawing i = s R_P + j, apart from every replicate); the
key lengths are unchanged, every key `[seed, stream, i]`; no other stream is drawn, and no role uses `[seed, stream]`
alone. A failed calibration stays on record; no stream is changed to pass it.

The seeds' table (one row: the block, then "the screen's one block: the build's synthetic tests (stream 1) and the
calibration (streams 2 to 7), every key `[<block>, stream, i]`", the form `ts_screen.seed_block` reads) is written by
the gatekeeper at the pin. No seed value is written in this draft.

## 15. The cost and the machine (E-333's gate, before any plan)

**The multiplier arithmetic at w = 1 only.** Run 1: 62 settings x about 500 choice-year sessions, each setting-session
one day's offers (vectorised over at most 1,440 slots) and, per k (two), one book of at most five walks at that k's one
bracket (k, 1): **at most 2 books a setting-session** (F-14: at most 6). Run 2: at most 8 frozen picks (one a
category) x about 490 sessions, one bracket each. The calibration: three synthetic worlds x R = 2,000 replicates, each
a few hundred synthetic sessions through the same book, walk and r0 at w = 1, the declared statistic and its mutations
read off the same replicates; W1's and W2's pilots (R_P = 200 world replicates a step, at most 20 steps each); and the
null-mean pilot's R_0 = 2,000 world replicates for each of its 3 cells (stream 6; F-14 had 5), at most doubling the
calibration's time. **The guide:** `results/f13_pilot_cost_r10.csv`'s `real:*` rows give per-unit seconds for a journey
unit (a design over starts and coin seeds), not for a trade, so they do not transfer; its `call,world` row's `peak_mb`
gives the memory of one process holding the search years' bars, which the screen's process will resemble. **The
bound:** at a pessimistic one second per setting-bracket-session, run 1 is 62 x 2 x 500 = 62,000 seconds, about 17
hours in one process and about 9 hours at two workers; run 2 under an hour. **It fits under 48 hours in one process**
(F-14's 372 x 500 seconds, about 52 hours, did not).

**The measurement before the pin (the lead's; synthetic, light):** `%LOCALAPPDATA%\stage2-extended-lead\ts_measure_5be1c24.json`,
its log `ts_measure_5be1c24.log` beside it -- F-14's build at 5be1c24 on synthetic sessions: a setting-session at F-14's
six brackets (`setting_session_s`), run 1 on its synthetic sessions at one and two workers (`run1_wall_s`,
`run1_peak_mb`) projected to about 500 sessions (`run1_projection_h`), and the calibration's units
(`calibration_unit_s`, by world for the replicates and pilots and by world and w for the null-mean cells) projected at
one and two workers (`calibration_projection_h`, `calibration_peak_mb`). No figure of it is typed here; the pinning row
states the projected wall times read from it. **How the w = 1 projection follows from it:**

1. *Run 1.* A setting-session at w = 1 only computes the same offers and, per k, walks one bracket where the
   measurement walked three w (from one walk or from several), so it takes at most the measured six-bracket time; run
   1's wall time at a worker count is therefore at most `run1_projection_h` at that count, an upper bound, and
   `run1_peak_mb` bounds its peak per process (fewer bracket columns are held).
2. *The calibration.* Its units at w = 1 only are the measured units less what w = 2 added: the null-mean cells
   `null_W1_2` and `null_W2_2` are dropped, each W1 and W2 replicate walks and reads one bracket where it read two, and
   the pilots (read at w = 1 already) are unchanged; so its wall time is at most `calibration_projection_h` at the same
   worker count, and `calibration_peak_mb` bounds its peak per process.
3. *The workers.* E-320 (4): at most min(cores - 2, (free memory - 2 GB) / the measured peak per process) at the run's
   start, the peak read from the file above (E-394's practice); a pinned worker count, if the pinning row states one,
   governs.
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
   section 9's ranking rule from the per-pick statistics in that same file (each pick's K lines a year, its pooled
   e_bar and SE, its trades and its id); the row's list is that file's, recomputed and equal (section 17's guard).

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
- **The calibration of the deciding statistic** (replacing a single-draw size check; a check that can fail). Synthetic
  worlds whose drifts have mean zero and whose side is a fair coin (F-14 called them "driftless"; they hold a session
  drift in W1 and a week and a session drift in W2 and W3, which is what E-395 (1) found at w = 2 -- the worlds are
  unchanged here, only the word), each walked through the screen's own book, walk, costs, r0 and statistic, R = 2,000
  replicates a world, seeds by role (section 14):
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

  **The null mean, and the centred excess (the fix check's FB-2).** At w = 1 each world's null mean of e is at or
  below zero by section 9's pair argument, whatever the worlds' drifts, and r0's least-cost charge puts it below zero
  by the expected exit ticks above the least (a stop's tick, a flatten's two) over the stop; in a 20-tick world that offset would hide an understated SE. So **every
  rate check -- the declared statistic's and each mutation's -- reads the centred excess e_i - mu0**, mu0 the world's
  null mean at w = 1 of a trade's excess: the mean excess of every trade of R_0 = 2,000 world replicates drawn on
  stream 6 (section 14) by the declared code, once, never from the replicates checked; the same mu0 centres the
  declared statistic and every mutation. Its own error shifts a replicate's centred statistic by about 1 / sqrt(R_0) =
  0.022 of its standard deviation, which moves a rate by under a fifth of the band's half-width at either level.
  **The one-sided mean check reads the uncentred e**, so r0's direction is still checked (mutation (iv) is read there,
  and a defect in the declared r0 that lifted e would show there whatever mu0 is), and the uncentred rates are
  reported beside as the real-data reading.

  **The pass line, for the declared statistic in W1 and W2, at w = 1 (F-14 also read w = 2):** the one-sided rejection rate of
  LB > 0, LB read on the centred excess, at levels 0.05 and 0.01 at most the upper edge of its binomial 99 % band,
  p + 2.576 sqrt(p (1 - p) / R); and **the mean check, one-sided:** the replicates' mean uncentred e_bar at most 2.576
  times its replicate standard deviation over sqrt(R) above zero (r0 never undercharging); a mean below zero is
  reported as conservative (section 9's pair argument and r0's least-cost charge put it there), with its size beside.
  **In W1 this check is also the declared bound on the book's later trades** (section 9 (d) 2): it reads the uncentred
  e_bar through the five-account book with W1's session drift on. The rate at 0.025 / 4, the lower tail and the declared statistic's rates in W3 are reported
  beside; a rate below the band's lower edge is reported as conservative (it costs power, not validity). **Named
  mutations must each fail it, each in its declared world and bracket:**
  - **the unclustered SE** -- the whole deciding SE replaced by the trade-level SE (each trade its own cluster, in
    place of max(SE_s, SE_w), not SE_s alone) -- in W1 at w = 1, the rate check;
  - **the week key shifted by -1 day** -- each session keyed one calendar day earlier, so a Monday falls in the
    previous ISO week (the error of keying a session by its 17:00 calendar date; +1 day would keep every session in its
    week and could not fail) -- in W2 at w = 1, the rate check;
  - **the normal z in place of Student's t** -- in W3 at w = 1, the rate check (F-14 did not read it at w = 2, where
    positive skew thins the studentised upper tail; this file has no w = 2);
  - **r0 charging the costs twice** -- the anti-conservative direction, which lifts every excess -- in W1 at w = 1, the
    rate check and the one-sided mean check.

  **Why mutations (i) and (ii) now fail, by the declared argument** (`tests/test_ts_draft.py` computes it for F-14's
  text, without bars or seeds; the argument is read at w = 1 and is unchanged here). Centred, the declared statistic's null mean is zero and its rates sit at the nominal levels, inside the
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
  of freedom for a smaller normal one; (iv) lifts every excess by the fee and the entry tick over the stop, which the
  uncentred mean check reads whatever mu0 is.

  A mutation that passes means the calibration has no teeth and the build is not accepted. **If the declared statistic
  fails its pass line in W1 or W2, the screen does not run**; the failure protocol diagnoses it, and nothing of the
  calibration is retuned to pass. The calibration is run from a clean checkout of the build's commit and recorded with
  its manifest (synthetic: no bar).
- **The positive control's power half** (kept): with a planted drift in the trigger's direction on synthetic bars, a
  variant's LB is positive.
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
  result file whose membership or order differs from section 9's ranking rule applied to that file's per-pick statistics
  (a pick swapped in, two picks swapped in order, a fifth pick added) refuses the screen's row. Run 1 refuses any
  session after 2021-12-31. A new source called on a 2022 session under an exploratory purpose, and with no purpose,
  refuses; `p14` and `rl3` under this file's id likewise.

## 17a. The build change this pin implies (Q-296's specification; no other code change)

F-14's build (E-390: wt/wt-features 04e7ae6..5be1c24, merged at b115878) becomes this file's build by the changes
below, each a constant or a function that restricts the bracket set or points the build at this file; nothing else in
the code changes. The lead then runs this file's calibration as a new clean run from the build's commit (E-395 (3)).

1. **`extended/ts_screen.py`:**
   - `DECLARATION_REL`, `DECLARATION_ID` and `DECLARATION_SHA256` name this file as pinned (its path, `F-15`, the LF
     sha256 of its pinning row), so `check_pin`, `pinned_text`, `declared_grid` and `seed_block` read this file (its
     section 14 seed row in the form `_block_from` reads);
   - `WS = (1.0,)` (F-14: `(1.0, 1.5, 2.0)`); `W_LABELS` keeps `1.0: "1"`, so a variant's id still ends `:<k>:1`;
   - `NULL_MEAN_CELLS = (("W1", 1.0), ("W2", 1.0), ("W3", 1.0))` (section 14's c = 0 to 2);
   - `declared_grid`: its check `6 * n_set` becomes `len(K_NAMES) * len(WS) * n_set` (2 x n_set), and its and
     `check_count`'s messages say two brackets;
   - unchanged: `STAGED_BRACKET`, `STAGED_TOP`, `N_LIST`, the dates, the purposes, the streams and every other constant.
2. **`extended/ts_calibration.py`:** `BRACKETS = {"W1": (1.0,), "W2": (1.0,), "W3": (1.0,)}`; `MUTATIONS`'
   `unclustered` and `r0_twice` at `("W1", (1.0,))`; its docstring's w = 2 words. `verdict`, `calibrate`, the worlds,
   the pilots and `null_mean` read these and are not edited.
3. **Words only:** docstrings and messages that say "six brackets", "372" or "F-14" where they mean the running
   declaration (`ts_screen`, `ts_runner`'s offer cache, `ts_book`'s usage line, `ts_reader`'s refusal messages), and the
   modules' `TASK` labels.
4. **Following without an edit** (each reads `TSS.WS` or `TSS.NULL_MEAN_CELLS`): `ts_runner`'s stage A (`ceilings`
   computes k\*(1) only; `k_key`), its books and the freeze fields; `ts_freeze`'s staged rule (its second stage is the
   one other bracket); `ts_synthetic`; `scripts/ts_screen.py`'s null-mean loop.
5. **Tests:** the `tests/test_ts_*.py` constants that assume six brackets, 372 variants or five null-mean cells are
   set to this file's counts, each with a planted control (a variant at w = 1.5 or w = 2, and a third bracket per k,
   refused by `check_count`; a fourth null-mean cell refused); a new draft test of this text (section 10's figures and
   section 8's counts recomputed from the formulas, the seed block found nowhere else), tied to this file in
   `tests/draft_ties.txt`; `tests/test_ts_draft.py` stays F-14's, on F-14's unchanged pinned text.
6. **Not changed:** the walker, the book, the sources and their sides, the statistic, the freeze guards, the reader
   door (`ts_reader`), `results.py` and every file frozen until Q-189 (E-384 (3)), `vendor/`.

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
9. **The compute** (section 15): at w = 1 only the pessimistic bound fits in one process; the lead's measurement at
   5be1c24 bounds the projection from above, and the pinning row states the projected wall times from it; the staged
   fallback stays declared and is not expected to apply.
10. The red team's read of this text; the gatekeeper's approval; the seed search at the pin.
11. **The later exam's declaration** (item 1 (d)): withdrawn by E-385 (1); no older data is read.
12. **The side-balanced mean** (section 9 (f)): reported beside, deciding nothing. The pooled e_bar decides, as in
    F-14; on real bars its null mean can be positive by the market's net drift times a pick's side imbalance, which the
    per-side and per-year rows show and e_bal removes when the two sides' post-entry paths share one law. Whether e_bal
    (or a per-year form of it) should decide the choice and ranking rules instead is the lead's ruling before the pin;
    it would change the statistic, not the bracket set, and is not drafted here.
13. **The book's later trades** (section 9 (d) 2): bounded by the calibration's W1 mean check, not by the pair
    argument. The alternatives, each a code change beyond section 17a and so not drafted: a side-symmetric busy rule
    (the book stays busy until both the trade's exit and its mirror's would have come, which makes every later slot
    side-free and the pair argument exact for the whole session), or deciding on the single-account population.
14. **The unread flatten bar** (section 9 (d) 1): reported beside on real bars (section 12). The alternative, a code
    change beyond section 17a and so not drafted: cap the favoured side at its target on an unread flatten bar, and
    book the adverse side at that bar's open when it opened beyond the stop.
15. **A fresh seed block** (section 14): F-14's block is not reused (its calibration drew it and its w = 1 readings are
    on record). The gatekeeper writes the new block and its search at the pin.
16. **The count carried into the combined survey** (E-385 (1)): this file reads E-385 (1)'s "the screen's 372 variants
    are carried into the combined survey's count" as this file's 124, F-14 having read nothing; the combined survey's
    declaration takes it from there.
17. **The pin-order check again** (section 2): Q-281's supply probe (E-386) ran after F-14's pin; the pinning row
    states whether it holds any per-year or per-side outcome of a trigger here.
18. **One build serves one declaration** (section 17a): the build is pointed at this file and F-14 never runs; keeping
    both runnable would need the declaration as a parameter, more code than the bracket set, and is not proposed.

## 19. Anything chosen after seeing results

- **The bracket set** (w = 1 only) was chosen after F-14's calibration record was read (E-394: `results/ts_screen_calibration.csv`,
  synthetic, no bar), by the operator's ruling on E-395's derivation. The reason is the derivation (section 9), not
  the record; no market outcome of any trigger was read, and this file's calibration is a new run on a fresh block
  (section 14).

*(Nothing else. Anything added after a reading is exploratory, reported apart, `exploratory=True` in its manifest, and
recorded in its own decision row -- never added to this file once pinned.)*
