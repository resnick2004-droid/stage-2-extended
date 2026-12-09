# F-14: the trigger screen on NQ's search years (family TS, Q-280)

**Status: declared before anything of it is built or read (Q-280: the fourth text, its read's minors t-1 to t-6
answered at ec9b92b).** It was reviewed as `prereg/DRAFT_F-TS_trigger_screen.md`:
`docs/reviews/Q280_REDTEAM_2026-12-07.md`, `docs/reviews/Q280_REREAD_REDTEAM_2026-12-07.md`,
`docs/reviews/Q280_FIXCHECK_REDTEAM_2026-12-07.md` and `docs/reviews/Q280_TEXT4_REDTEAM_2026-12-08.md` (E-376 (2),
E-378 (2)). No bar has been read for it, no offer counted, no level computed and no outcome of any trade computed.
It is pinned by the sha256 of its LF text in its decision row; nothing declared is edited after that, and a change
is a new family under a new row. **It spends no k**: it never reads a session from 2024-01-02 on, which the reader
refuses it (E-204; the held-out test's declaration takes NQ's one k, k = 13 the next).

**Its brief and the rulings it answers.** Q-280's brief (the lead's, 2026-12-07), then the lead's messages of the same
day carrying the operator's rulings, then the lead's rulings on the red team's read, each answered here:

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
wait) and at six brackets (the stop at two widths of the recent daily range, the target at one, one and a half or two
times the stop). Every setting, entry and bracket is written below before any data is read: eight categories, 62
settings, 372 variants in all. All trade on the real price path with the news windows, one position at a time and at
most one trade a day on each of five accounts.

**What it already knows.** Every one of these triggers was studied before on these same years, directly or through a
side very close to its own (Stage 2's breakout and level atlases, its momentum, since-the-17:00-open and gap rules, its
opening-range filters). So for every variant -- all 372 of the 372 -- 2022 and 2023 are not fresh, and a good reading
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

**The later exam.** A listed trigger is tested once, later, on NQ before 2020 -- years the earlier side rules did not
read -- under a separate declaration written after this screen's list and before those years are read (the operator's
ruling, E-375 (1)): its behaviour in R only, era by era, never a money step. That data is a setup item, free (item 7)
or a purchase that is not authorised (item 8). If the list is empty, no older data is read.

**What it can and cannot see (section 10).** Telling a 47 % trigger from a 45 % trigger at one to one takes about
4,900 independent trades for one trigger tested alone, and about 7,000 for each of four listed triggers tested
together. Two years hold about 490 trading sessions; at five trades a day at most, a variant has at most about 2,440
trades there, and trades on one day are not independent. **So 2022-2023 could not confirm a two-point edge even were
they fresh.** What the later exam can see depends on how many sessions the older years hold and how many trades a
session each listed trigger takes (section 10 gives the formula): with four listed, 2,440 independent trades would
detect about 3.4 points of win rate and 488 about 7.6.

**What a fail means.** A pick whose pooled 2022-2023 excess is not above zero, or that fails a supply or safety line in
either year, is not listed; nothing of it is rerun, re-tuned or re-chosen. If the list is empty, nothing goes on to the
exam, no older data is read, and the survey keeps its two triggers (`p14` and `rl3`) as declared. The screen removes
nothing from the survey.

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
and 13; the short list of section 13 is the later exam's agenda, not a forward slot). The exposed set is fixed at the
pin, variant by variant (section 6.9's column): **it is every variant, so the confirmable set is empty.** A reading on
data its exposure did not cover could confirm an exposed variant; this screen has none (section 18 item 1 (d)).

**The mirror's exception of the third text is dropped: it saves nothing here** (the fix check's FB-1). It kept a side
confirmable (a) where nothing else exposed it, or (b) where its only prior reading found the effect running against
it. Neither holds for any variant: (a) ground 1 through S1 reaches every side it saved (the `sweep`, `vwap` and `rl3`
rows below); (b) S1's `glbx`, `mom30`, `mom60`, `mom120` and `rng60` rules found nothing either way (D-580 (1)), and
the follow sides that survived S1 grew less than the coin plan on 2020-2023 and more only on the later span (D-580 (5)
and (6); S3's follow candidate was "on 2020-2023 only slightly above", D-588) -- on the span holding 2022-2023 the
reading did not run against the fades; if anything it ran their way, which is what exposure guards against. Whether
such an exception holds on pre-2020 NQ is the later exam's declaration's to rule, on its own ledger (section 18).

**The ledger, by category** (searched 2026-12-07: Stage 2's vendored `DECISIONS.md`, its configs, the RL3 draft's
sections 2 and 9 and this repository's decision log and result manifests; no result body read).

| category | prior reading, its window and its row | ground | exposed variants |
|---|---|---|---|
| `p14` | Stage 2's P-14, chosen and registered on Stage 2's whole development window through mid-2026 (F-13's section 0); A4's `brk` at k = 30 (Stage 2 D-550, read D-555: NQ 2020-01-01 to mid-2026); in this repository, `results/f13_resolution_map.csv` (trigger-side flatten counts by year) and Q-263's walk logs (real-path stop and target counts, 2020-2023) read direction weakly | 1, 2 | all 48 |
| `pdhl` | A1's prior day's high and low break, five bars late (Stage 2 D-460, screened and rescreened D-469 on the development days) and A4's `pdhl` at entry delays 0 and 5, follow and fade one test (D-550, D-553, read D-555, NQ 2020 to mid-2026) | 1 | all 24 |
| `sweep` | the same A1 and A4 readings of the `pd` level (both sides, ground 1); at `on`, the overnight high and low were never read as a level by Stage 2 (F-02 section 2, searched 2026-11-15; the RL3 draft section 2), but a `follow` after the sweep trades the break's direction at that extreme (ground 2), and **both sides at `on` are S1's `glbx` side, or its fade, at their own moment** (D-578 (3), read D-580; NQ 2020-01-01 to mid-2026): the overnight high is the highest price of the bars stamped 17:00-08:29, so at or above the 17:00 open, and a close back just inside it is above that open on all but a rare edge (and below it at the low), so the `fade` sells where `glbx` says buy -- minus `glbx`'s side, ground 1's "at any moment" (the fix check's FB-1) | 1; 2 at `on`'s `follow` | all 48 |
| `vwap` | ORB6's VWAP filter: the side of the Globex session's VWAP from 17:00 CT at the opening range's close, on ORB trades (Stage 2 D-276, D-278, `config/orb6_grid.yaml` `state: vwap_with`; scored D-280, read D-281, NQ to June 2025) -- the `day` anchor's side (ground 1); at the `session` anchor, a `continue` past a band is a follow beyond a reference (ground 2), and FV2's continuation entries at the open (D-283, D-286, NQ through June 2025) read that side; **the `session` anchor's `revert`** takes the side -sign(c - VWAP_session), the mean anchored at 08:30: at an alert near 09:30 it is `ext`'s side up to the weights (a volume-weighted against a plain mean of the same hour's closes), later in the morning the fade of S1's `mom60` and `mom120` sides (D-578 (3), read D-580) -- at least as close as `ext`'s row below calls exposure (ground 1; FB-1). The open-reversion model (D-124, D-125, `config/open_reversion_nq.yaml`: NQ 2009-06-01 to 2014-05-27) and IM2's VWAP (D-193, D-202, NQ 2009-06 to 2019) are priors, no exposure of these years | 1; 2 at `session`'s `continue` | all 144 |
| `gap` | program S's batch S3: the overnight gap and the regular-hours gap as a side all day, follow and fade one test (D-586, read D-588, NQ 2020 to mid-2026); ORB6's `gap_with` and `overnight_with` states (`config/orb6_grid.yaml`, D-278 to D-281); the opening-gap reversal (D-105 to D-112) read ES 2009-06 to 2014-05 only, a prior | 1 | all 24 |
| `rl3` | the RL3 lineage (E-022; the RL3 draft section 2, item 2): `break` at `on`, `pd` and `pdc` spent by Stage 2's reads (D-555's and D-592's follow effect; F-02's G1 at `pdc`), `pd` being `pdhl`'s here; `break` at `rn100` is a breakout follow (ground 2; the lineage keeps it only behind its C1' line, which this screen has not); **`pdc`'s `fade`** takes its side from sign(P_ref - pdc), P_ref the close of the bar stamped 08:29 (`triggers.RL3Tickets`) -- the gap's sign S3 read (ground 1; the RL3 draft's G1: "the fade at `pdc` carries no level claim"); **`fade` at `on`** is minus S1's `glbx` side at the fill, as `sweep`'s is; **`fade` at `rn100`** takes the side -sign(c - P_ref) at the fill, the fade of the move since 08:29: S1's `mom60` exactly for a fill at 09:29 and `mom120` at 10:29, very close to `mom30`, `mom60`, `mom120` and `rng60` between (ground 1; FB-1); Q-213's early look at `rl3_pd_fade` (E-291) ran under zero edge, at `pd` | 1; 2 at every `break` | all 36 |
| `ext` | program S's batch S1 read fifteen sides at P-16's offer marks, follow and fade one test (D-578 (3), read D-580, NQ 2020-01-01 to mid-2026; `vendor/stage2/config/search_program.yaml`): momentum over 1 to 120 minutes, `glbx` (the move since the 17:00 CT open), `pday` (the prior session's direction, one side all day), the position in the last 15 and 60 bars' range and the latest 5- and 15-minute breakout's side; `ext`'s side, sign(c - MA60), is very close to the 60-minute momentum and range-position sides, and no reading found either running against one side | 1 (the safe reading) | all 24 |
| `vsurge` | S1's five-minute momentum (above): `vsurge`'s side is `ret_5`'s sign, filtered by volume (the `gap` precedent: a filter does not excuse a side); the volume states read: ORB3's and ORB5's relative-volume filter (`relative_volume_min`, `config/orb3_search.yaml`, `config/orb5_grid.yaml`, NQ to June 2025) and D-128's volume surge (2009-2014, a prior); S3's range-expansion bar's body sign (D-586, D-588) beside | 1 | all 24 |

**Totals:** 372 exposed variants, 0 confirmable: every category is wholly exposed and read beside only, and m_conf =
0 (section 8). The 60 variants the third text kept confirmable (`vwap`'s session-anchored `revert`, `sweep`'s `fade` at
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
recomputes both on 2020-2021 (section 5).

**The pin-order condition.** This file is pinned **before** any real-path, per-year or per-side reading of a
2022-2023 outcome of any of its triggers is produced or read, Q-279's practice round included. The pinning row states
that none exists beyond those listed here (the lead's check of `results/`, the read ledger and the worktrees'
outputs). **A reading of a kind exposes that kind**, at the pin and never after: a reading of `rl3` at one level kind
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
- **The brackets** -- six for every setting and entry, each a counted variant: **the stop** k x T_s(d), T_s(d) the
  session's `trail20_range_pts` of the session the order goes live in (`s1_range.LEVER_SESSIONS`), read from bars closed
  before the alert, rounded half up to whole ticks, at least one, refused outside the caps (`survey_route.stop_on`); **k
  in {k_1, k_2}**, the geometric third points of that session's k range, k_1 = lo^(2/3) hi^(1/3) and k_2 = lo^(1/3)
  hi^(2/3), **with lo and hi computed at stage A on the choice years' sessions only** by `s1_range`'s own rule
  (`k_bounds` and `k_range` at its `SHARE`, the caps `lever_space.stop_caps()`), never read from `results/s1_range.csv`
  (whose span includes 2022-2023); each **capped at k\*(w)**, the resolution ceiling computed at stage A by
  `resolution_range`'s rule (`unresolved_share` over the years 2020 and 2021 only, `k_ceiling` at K2's line) on the
  walks of **the reference design** of the choice years -- pinned now as `resolution_range.reference_design` (its
  `MAP_SOURCE` `p14`, `MAP_ENTRY` `market`, `MAP_LATENCY` 5) at the base `scripts/f13_resolution_map.py` builds, **both
  pinned by their git blob ids** (the fix check's f-1): `extended/resolution_range.py` at blob
  `b42f27ee9ac46f389676970187b4eae9d9f61118` and `scripts/f13_resolution_map.py` at blob
  `edc78302a8ba2e751913cf25f3fcf0fef31cd701`, the files as this text is written (master's E-374 commit aaaed2e and this
  branch alike); a build whose files hash otherwise refuses stage A -- a resolution share, never read from
  `results/f13_resolution_map.csv`. The values are written in the freeze file (section 16), never typed here. **The
  target w in {1, 1.5, 2}**: floor(w x stop) whole ticks. **6 brackets** = 2 x 3. No breakeven move, no time stop, no
  partial exit.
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
  - EIA's weekly petroleum report, `vendor/stage2/config/sources/eia_wpsr_release_dates.txt` (dates only: its release
    time is a build data item, below); `vendor/stage2/config/im2_release_calendar.csv` holds no row of 2020-2023 and
    is not used.

  **A build data item before any bar is read:** the non-BLS releases at 10:00 ET (ISM's manufacturing and services
  reports, the Conference Board's consumer confidence, the Census Bureau's new home sales and construction spending,
  the pending home sales index, the University of Michigan's sentiment survey) and EIA's weekly release times (the
  petroleum report, the natural gas storage report), each from its publisher's official calendar, cited by address and
  read date, under a decision row, for 2020-2023. **And the closed window**, the bars stamped 08:30-08:59 every day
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
at one of the six brackets. A variant's id is `<category>:<axis levels in the order written>:<k>:<w>`; its exposure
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
- **Axes:** entry in {`market`, `ticket`}; side in {`break`, `fade`}. **2 x 2 = 4 settings; x 6 brackets = 24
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
  in {1, 2, 3}; event in {`beyond`, `reject`}; side in {`revert`, `continue`}. **2 x 3 x 2 x 2 = 24 settings; x 6
  brackets = 144 variants.** Alerts 09:00 to 13:00 CT. **All exposed** (section 2: the `session` anchor's `revert`
  through S1's sides). A target "back to VWAP" is not a bracket here: the six brackets are the screen's, and the survey
  searches the trade's shape (section 7).
- **Bars read:** the anchor's bars stamped to alert - 1 (volume included).

### 6.3 `sweep` -- the failed breakout

- **The level:** `pd` (the prior regular session's high and low) or `on` (the overnight high and low, bars stamped
  17:00-08:29, frozen at 08:30), as `triggers.rl3_levels` computes them.
- **The event:** from 09:00, a bar trades beyond the level by at least one tick (the previous close inside), then,
  within W minutes of that bar, the first one-minute close back inside; alert at that close's bar end. Each level arms
  once a session. The event is known only at the close back inside, so **the entry is `market`, L = 5**.
- **The side:** `fade` -- back inside (a sell after a failed high sweep); `follow` -- with the sweep.
- **Axes:** level in {`pd`, `on`}; W in {5, 15} minutes; side in {`fade`, `follow`}. **2 x 2 x 2 = 8 settings; x 6
  brackets = 48 variants.** Alerts 09:00 to 13:00 CT. **All exposed** (section 2: both sides at `on` through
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
  settings; x 6 brackets = 48 variants.** **All exposed** (section 2).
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
  **3 x 2 = 6 settings; x 6 brackets = 36 variants.** **All exposed** (section 2: `fade` at `on` and at `rn100`
  through S1's sides).
- **Bars read:** the bars stamped at or before 08:29 of the day; the prior day's regular session (`pdc`).

### 6.6 `gap` -- the opening gap, from the feature library

- **The trigger:** the library's `gap` = (the last close stamped at or before 08:29 - the prior regular close) /
  atr14, frozen at 08:30; an offer when |gap| is at least g. **Entry `scheduled`, latency-free:** the decision is
  known at 08:30 and the market order goes in at 09:00 (the first minute after the closed window), at least five
  minutes later, or at the first minute after a window covering 09:00 (section 5). At most one trade a session.
- **The side:** `fill` -- toward the prior close; `extend` -- away from it.
- **Axes:** g in {0.25, 0.5}; side in {`fill`, `extend`}. **2 x 2 = 4 settings; x 6 brackets = 24 variants.** **All
  exposed** (section 2).
- **Bars read:** the prior day's bars stamped to 14:59; the day's bars stamped to 08:29; atr14's 14 prior days.

### 6.7 `ext` -- the extension from the trailing hour's mean, from the feature library

- **The trigger:** the library's `ext_ma60` = (c - the mean close of the bars stamped t - 60 .. t - 1) / atr14, c the
  close of the bar stamped t - 1 (`features.py`, causal), read at the library's five-minute alert marks from 09:30 to
  13:00 CT; an offer when |ext_ma60| is at least x_q, **x_q its q-quantile over every choice-year mark in that span**
  (a feature's distribution, no outcome, computed at stage A and written in the freeze file); a side re-arms after
  |ext_ma60| falls below x_q. **Entry `market`, L = 5.**
- **The side:** `revert` -- against the extension; `continue` -- with it.
- **Axes:** q in {0.90, 0.97}; side in {`revert`, `continue`}. **2 x 2 = 4 settings; x 6 brackets = 24 variants.**
  **All exposed** (section 2).
- **Bars read:** the day's bars stamped t - 60 .. t - 1; atr14's 14 prior days.

### 6.8 `vsurge` -- the volume surge, from the feature library

- **The trigger:** the library's `vol_5` (log of the last five minutes' volume over its time-of-day median of the 20
  prior days) at least v_q, **v_q its q-quantile over every choice-year mark from 09:00 to 13:00** (stage A, written
  in the freeze file), with `ret_5` not zero; its sign is the move's direction; a side re-arms after `vol_5` falls
  below v_q. **Entry `market`, L = 5.**
- **The side:** `with` -- the move's direction; `against` -- its opposite.
- **Axes:** q in {0.95, 0.99}; side in {`with`, `against`}. **2 x 2 = 4 settings; x 6 brackets = 24 variants.**
  **All exposed** (section 2).
- **Bars read:** the day's bars stamped t - 5 .. t - 1; the same slots of the 20 prior days; atr14's 14 prior days.

### 6.9 The table

| category | axes and their levels | product | settings | variants | exposed | entry types (latency) | at most trades a session | builds on |
|---|---|---|---|---|---|---|---|---|
| `pdhl` | entry {market, ticket}; side {break, fade} | 2 x 2 | 4 | 24 | 24 | market (L = 5); ticket (latency-free) | 2 | `rl3_levels`, `RL3Tickets` |
| `vwap` | anchor {session, day}; b {1, 2, 3}; event {beyond, reject}; side {revert, continue} | 2 x 3 x 2 x 2 | 24 | 144 | 144 | market (L = 5) | 5 | new source |
| `sweep` | level {pd, on}; W {5, 15}; side {fade, follow} | 2 x 2 x 2 | 8 | 48 | 48 | market (L = 5) | 2 | `rl3_levels` |
| `p14` | side {with, against}; entry {market, limit}; span {day, registered} | 2 x 2 x 2 | 8 | 48 | 48 | market, limit (L = 5) | 5 | `P14Breakout` |
| `rl3` | kind {on, pdc, rn100}; rule {fade, break} | 3 x 2 | 6 | 36 | 36 | ticket (latency-free) | 1 | `RL3Tickets` |
| `gap` | g {0.25, 0.5}; side {fill, extend} | 2 x 2 | 4 | 24 | 24 | scheduled (latency-free) | 1 | `features` |
| `ext` | q {0.90, 0.97}; side {revert, continue} | 2 x 2 | 4 | 24 | 24 | market (L = 5) | 5 | `features` |
| `vsurge` | q {0.95, 0.99}; side {with, against} | 2 x 2 | 4 | 24 | 24 | market (L = 5) | 5 | `features` |

Every setting is crossed with the same **6 brackets** (k {k_1, k_2} x w {1, 1.5, 2}, section 5). **The totals: 62
settings and 372 variants in eight categories; 372 exposed and 0 confirmable: every variant is exposed (section 2).**
The trade ceilings are read from each rule and the book alone; how many trades each variant really has is found without
reading an outcome, at stage A, by counting each setting's admitted offers on the choice years (section 11).

## 7. Parameters: fixed / searched / dropped (every one)

| parameter | what it is, in a phrase | fixed / searched / dropped | value or grid | source |
|---|---|---|---|---|
| the categories' axes and entries | the settings of each trigger | searched, on the choice years only | section 6's grids | declared here |
| the bracket's k | the stop's multiple of the trailing range | searched, on the choice years only | {k_1, k_2}, section 5's rule on 2020-2021, values in the freeze file | Q-171 (E-211); Q-264's k\*(w) rule |
| the bracket's w | target over stop | searched, on the choice years only | {1, 1.5, 2} | the operator, 2026-12-07 |
| the choice-year thresholds x_q, v_q | the feature levels that trigger `ext` and `vsurge` | computed on the choice years at stage A, frozen in the freeze file | quantiles q of section 6 | a search-year reading, no outcome |
| RL3's cutoff | when unfilled tickets are cancelled | computed on the choice years at stage A, frozen | RL3 7.2's rule | `prereg/DRAFT_F-RL3_resting_levels.md` |
| L | alert to order | fixed by entry type | 5 for `market` and `limit`; latency-free for `ticket` and `scheduled` | E-202 (2)(c); the operator, 2026-12-07 |
| `limit_window_min` | how long a `limit` entry works | fixed | 30 minutes | `lever_space.py` (F-04 6.1, lever T6) |
| the target "back to VWAP" | a level target | dropped | -- | the survey searches the shape (Q-203b) |
| L = 3 and 2, the account policy | the survey's levers | dropped here | -- | the full survey's declaration |
| the accounts | the book's counting device | fixed | 5 in total | the operator's ruling, 2026-12-07 |
| the news windows | no entry or fill | fixed | 5 minutes either side of every release of section 5's calendars; the closed window; a flatten at a window's start | `tier1_news_window_bounds`; the lead's default; E-223 M-4 (ours) |
| the exposed set | the variants that can never hold | fixed at the pin | every variant (section 2, section 6.9's column) | B-1 of the red team's read; RB-1 of its re-read; FB-1 of its fix check |
| the size that matters | the edge the screen is asked to see | fixed | two points of win rate at every w: 0.02 x (1 + w) R per trade, 0.04 R at w = 1 (the 47 % against 45 % at one to one) | the operator, 2026-12-07 |
| the power target and the one-sided level | the later exam's planning (section 10) and LB beside (section 9) | fixed | 80 %; 0.025 / N_list, read at Student's t (section 9) | the brief; the lead's rulings |
| supply line K1 | trades a year a variant needs | fixed | 100 in each choice year; 100 in each ranking year | declared (section 11) |
| N_list | the most triggers on the short list | fixed | 4 | the brief ("the top few"); the lead's ruling on the fix check |
| the short list's rule | which picks are listed, in what order | fixed | section 9's ranking rule: K1 to K3 in each ranking year, e_bar > 0, ranked by (e_bar - SE) / (1 + w) | the lead's ruling on the fix check |
| the calibration's worlds and R | the check of the deciding statistic | fixed | section 17's W1 to W3, their brackets, R = 2,000 replicates each | B-2 of the red team's read; r-1 to r-3 of its re-read |
| the calibration's null mean mu0 | the centre of its rate checks | estimated per world and bracket on stream 6's pilot, R_0 = 2,000 world replicates | FB-2 of the fix check |
| r0 | the zero-edge value an excess is measured from | fixed | the least cost (section 9); no volatility | RB-2 of the re-read; the lead's ruling |
| sigma's lookback (the beside reading only) | the volatility window of `walk_net` beside | fixed | 60 bars (`h4_coin_source.SIGMA_LOOKBACK_BARS`) | H4's convention |
| the cost profile | the fees and slippage | fixed | `fills.yaml`'s `assumed` | Stage 2's active profile |

No fitted value enters a grid. Nothing is chosen on 2022-2023 or later.

## 8. The cells and the count

- **k_cells** = 62 x 6 = **372** -- the settings of section 6.9's table (4, 24, 8, 8, 6, 4, 4 and 4) times the six
  brackets. Every variant is counted whether killed at stage A, not chosen at stage B, exposed, or read at stage C;
  every variant run is recorded in `results/variants.jsonl` (CHARTER 3.3 (f)), search years only, with its exposure.
- **The confirmation's count on 2022-2023 is m_conf = 0**: every variant is exposed (section 2), so nothing is
  confirmed on these years and no margin for multiple comparisons is spent here. Run 2's reading ranks the frozen picks
  (section 9); its LB at one-sided 0.025 / N_list is reported beside, deciding nothing.
- **The short list's count is N_list = 4**, the most triggers it holds, and it is the count the later exam on pre-2020
  NQ plans for (sections 10 and 18): each listed trigger one variant, its side part of it, so one one-sided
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
  for other questions); the screen is an exploratory ranking inside the search years, not a test of anything; what
  decides a listed trigger is the later exam on pre-2020 NQ, and what decides a carried design is the held-out test and
  then the confirmation on unread data.

## 9. The statistic, day clustering, the choice rule and the ranking rule

- **The trade's excess** e_i = r_i - r0_i: r_i its realised net R on the real path (the walker's `net_r`, its own
  side); r0_i **its zero-edge value, charged at the least cost the trade can have** (the lead's ruling on the re-read's
  RB-2): gross zero, less the costs every exit of the trade pays whatever it is -- its entry ticks (one on a market
  fill, none on a resting fill, `walker.Costs`), the fee at its stop (`atlas_a3.fee_by_stop`, the profile of section
  5) and the least of its exits' exit ticks (`walker.EXIT_TICKS`: the target's, none) -- over its stop in R. **No
  volatility, no time to the flatten and no walk enter r0**, so nothing in it can be estimated wrong.
  - **Why it is conservative.** Under a driftless price the real path's gross expectation is at most zero: every one of
    its conventions runs against the trade (a tie reads the stop first; a resting fill's bar counts a stop and not a
    target; a stop gapped through fills at the bar's open; a limit fills only on a trade through; the 15:10 flatten is
    at the worst of the bars ending 15:08-15:10 less two ticks, never better than the price at 15:08 less two ticks;
    a window flatten is at the window's first bar's adverse extreme, `triggers.window_flatten_trade`). And every real
    exit costs at least the least exit cost. So **E[e] <= 0 under the null, whatever the volatility**: r0 never
    overcharges, and a bias can only lower e (it costs power, never validity).
  - **What it costs.** The excess is understated by the expected exit costs above the least one (a stop's tick, a
    flatten's ticks and the adverse excursions, weighted by their shares) over the stop in ticks: a few thousandths of
    an R at the brackets' stops, a share of the size; the calibration reports it (section 17).
  - **Beside, deciding nothing:** the walk's zero-edge value `extended.three_way_redraw.walk_net` (R-10's stopped
    walk), with L = l (no account), x_flat the flatten's least cost (`walker.EXIT_TICKS` at a flatten), T the minutes
    from the fill to the bar ending 15:08 CT, and sigma pinned as `three_way_baseline.alert_sigma` over the
    `h4_coin_source.SIGMA_LOOKBACK_BARS` bars (60) whose end lies at or before the alert -- reported per pick so the
    understatement is visible.

  At w, an excess of Delta R is a win rate Delta / (1 + w) above the bracket's fair odds 1 / (1 + w); the operator's
  two points are 0.02 x (1 + w) R.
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
  n_req(N_list, w) of section 10; and e_bar and SE on the choice years.
- **What the list is.** A listed trigger is a lead, not a finding. The screen credits nothing, and no later
  declaration may credit a figure of this screen (of 2020-2021 or of 2022-2023) as edge. What a later declaration may
  weigh is the pre-2020 exam's own reading, on years its own exposure ledger clears (behaviour in R only, never a
  money step, E-375 (1); section 18 item 1 (d)); whether any edge is ever credited in the survey is the survey's
  declaration's, under the operator's choice (section 18 item 4).

## 10. Power before the pin: the ranking years, the later exam and how the trades needed scale with the count

**The arithmetic of the declared parameters** (one-sided level 0.025 / m, power 80 %, the size two points of win rate
at fair odds 1 / (1 + w), whose trade-level standard deviation is sqrt(w) R; planned with the normal law, which the
t quantile at the clusters' degrees of freedom raises slightly): **n_req(m, w) = w (z_{1 - 0.025/m} + z_{0.80})^2 /
((1 + w)^2 0.02^2)** independent trades; at w = 1 it is ((z_{1 - 0.025/m} + z_{0.80}) / 0.04)^2. Held by
`tests/test_ts_draft.py`, which recomputes every figure of this section from the formula.

**Upper bounds (the fix check's f-2).** Every figure here assumes E[e] = 0 under the null. With r0 charged at the
least cost (section 9), a trade's null mean is below zero by its expected exit costs above the least one (a stop's
tick, a flatten's ticks, the adverse conventions) over its stop in ticks, so a true edge of the size reads smaller by
that offset. **Each power figure is therefore an upper bound, and each n_req and MDE a lower bound**, on what the
declared reading achieves; the offset is largest at the narrowest stop of the stage A range, and section 12 reports
it per pick (r0 against `walk_net`).

| m (hypotheses counted) | z_{1 - 0.025/m} | n_req at w = 1 | n_req at w = 1.5 | n_req at w = 2 | source |
|---|---|---|---|---|---|
| 1 | 1.960 | 4,906 | 4,710 | 4,361 | the known answer of `test_ts_draft` |
| 4 (the short list's size: the later exam's count) | 2.498 | 6,970 | 6,691 | 6,196 | the known answer of `test_ts_draft` |
| 372 (every variant, had the grid been counted) | 3.818 | 13,572 | 13,029 | 12,064 | the known answer of `test_ts_draft` |

**How it scales:** n_req grows with (z_{1 - 0.025/m} + z_{0.80})^2, roughly with the logarithm of m: from 1 to 372
hypotheses the trades needed rise by less than three times, and counting the list rather than the grid makes the
margin about 30 % smaller. **The count is not what binds; the supply is.** A wider target makes the two points
slightly easier to see (fewer trades at w = 2), not enough to matter.

**The supply on 2022-2023, without a read.** About 250 trading sessions a year less the FOMC statement days gives
about 490 sessions (the exact count is the day calendar's, computed by the build from the calendar alone). A category
at one trade a session has at most about 490 trades; at five a session (the book's ceiling), at most about 2,440, and
fewer independent ones. **At w = 1, the minimum detectable excess at 80 % power, MDE = (z_{1 - 0.025/m} + z_{0.80}) /
sqrt(n_eff), in R (half of it in win-rate points), and the power at the size, Phi(0.04 sqrt(n_eff) - z_{1 - 0.025/m}),
each an upper bound on power as above:**

| n_eff | MDE at m = 1 | MDE at m = 4 | MDE at m = 372 | power at the size, m = 4 | source |
|---|---|---|---|---|---|
| 488 (one a session) | 0.1268 R | 0.1512 R | 0.2109 R | 0.0533 | the known answer of `test_ts_draft` |
| 976 (two a session, independent) | 0.0897 R | 0.1069 R | 0.1492 R | 0.1060 | the known answer of `test_ts_draft` |
| 2,440 (five a session, independent) | 0.0567 R | 0.0676 R | 0.0943 R | 0.3009 | the known answer of `test_ts_draft` |
| 4,880 (ten a session: beyond the book) | 0.0401 R | 0.0478 R | 0.0667 R | 0.6166 | the known answer of `test_ts_draft` |

**So 2022-2023 could not have confirmed the operator's two points at any count, one included, even were they fresh:**
one variant tested alone would need about ten independent trades a session there. The rows read the same way for the
later exam once its effective count is known.

**The later exam, planned per listed trigger at the list's size (m = N_list = 4).** A listed trigger c with n_eff,exam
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
  refusals); the brackets' k_1, k_2 and k\*(w), the terciles, each variant's thresholds and cutoff computed (sections
  4, 5, 6.5, 6.7, 6.8); **each setting's admitted offers counted per session and year** -- the supply, from the bars
  and the calendar alone -- and from them each setting's expected trade ceiling on 2022-2023 (the choice years' offers
  a session times the ranking years' calendar sessions, capped at five a session), written beside n_req(N_list, w);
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
9), so r0's understatement of its excess is visible. **The choice-year figures are in-sample
within the choice block:** the thresholds x_q and v_q, the terciles, RL3's cutoff and the brackets' k values are
computed over all of 2020-2021 and applied to 2020-2021's own trades, so a choice-year excess is no causal reading;
only the ranking years' reading of a frozen pick is out of sample, and it too is exposed (section 2). Nothing here
decides; variants not frozen have no ranking-year column.

## 13. The short list, and what a fail means

- **The list:** the first **N_list = 4** eligible picks by section 9's ranking rule, best first; each with its rule,
  its entry type and latency, its bracket (k, w), its thresholds and cutoff, its figures on both halves, its LB beside
  and its label "exposed: not a confirmation". **Nothing on it is confirmed, credited or carried by this screen.** The
  list is the agenda of the later exam on pre-2020 NQ (section 18 item 1 (d)), a separate declaration under E-375 (1);
  a listed trigger enters the full survey only by that exam's result and the survey's own declaration, and no figure
  of this screen is ever credited as edge (section 9). **An exposed pick never goes forward from this screen**: the
  list is not a forward slot, and `p14` and `rl3` stay in the survey as declared there.
- **A fail ends the category here:** a pick that is not listed is not rerun, re-tuned, re-chosen or re-frozen on these
  years -- not another of its variants, not another bracket or entry. A new grid for the same mechanism is a new
  declaration citing this one, and it treats 2020-2023 as read for that mechanism. **If the list is empty, nothing
  goes on to the exam and no older data is read** (E-375 (1)); the survey keeps `p14` and `rl3` as declared.
- **The screen removes nothing from the survey:** `p14` and `rl3` stay there whatever their rows here read.

## 14. Seeds -- by role

The screen's readings draw nothing: the real path, no redraw, no bootstrap (its standard errors are closed-form). **Two
roles**, one block: **the build's synthetic tests** (the positive control's driftless and drifted bars, the
shift-invariance test's random walk) and **the calibration** (section 17's worlds W1 to W3, W1's pilot, W2's pilot, the
null-mean pilot and their replicates). The integer is a fresh block the gatekeeper wrote at the pin (the table below),
found nowhere else (the house search over every tree, ref and the vendored snapshot, its record in the pinning row);
every stream is a child
`default_rng([seed, stream, i])` (E-171), all of one length, i the replicate or test case. **The streams, fixed now:**
stream 1 the build's synthetic tests; stream 2 W1's pilot (which sets W1's drift spread, apart from every replicate);
streams 3, 4 and 5 the replicates of W1, W2 and W3; **stream 6 the null-mean pilot** (section 17: each world's and
bracket's mu0, its own world replicates, apart from stream 2 and from every replicate checked), **each (world, bracket)
cell on its own disjoint index range, i = c R_0 + j**, c the cell's index in the order W1 at w = 1, W1 at w = 2, W2 at
w = 1, W2 at w = 2, W3 at w = 1 (c = 0 to 4) and j = 0 to R_0 - 1, so no two cells share a draw; **stream 7 W2's pilot**
(section 17: the week drift's spread s_W for W2 and W3, step s drawing i = s R_P + j, apart from every replicate); the
key lengths are unchanged, every key `[seed, stream, i]`; no other stream is drawn, and no role uses `[seed, stream]`
alone. A failed calibration stays on record; no stream is changed to pass it.

| seed | its role |
|---|---|
| 20267731 | the screen's one block: the build's synthetic tests (stream 1) and the calibration (streams 2 to 7), every key `[20267731, stream, i]` |

## 15. The cost and the machine (E-333's gate, before any plan)

**The multiplier arithmetic.** Run 1: 62 settings x about 500 choice-year sessions, each setting-session one day's
offers (vectorised over at most 1,440 slots) and, per k (two), one book of at most five walks -- the three w of one k
read from one walk where the book takes the same trades (`walker.trade` takes several R at once), else one walk per
bracket, so at most 6 books a setting-session. Run 2: at most 8 frozen picks (one a category) x about 490 sessions.
The calibration: three synthetic worlds x R = 2,000 replicates, each a few hundred synthetic sessions through the same
book, walk and r0, the declared statistic and its mutations read off the same replicates, and the null-mean pilot's
R_0 = 2,000 world replicates a world and bracket (stream 6), at most doubling the calibration's time. **The
guide:** `results/f13_pilot_cost_r10.csv`'s `real:*` rows give per-unit seconds for a journey unit (a design over
starts and coin seeds), not for a trade, so they do not transfer; its `call,world` row's `peak_mb` gives the memory of
one process holding the search years' bars, which the screen's process will resemble. **The bound:** at a pessimistic
one second per setting-bracket-session, run 1 is 372 x 500 seconds, about 52 hours in one process, about 26 hours at
two workers (E-320 (4), unmeasured: at most 2); run 2 under an hour. **At two workers this fits under 48 hours; in one
process it does not** -- so the measurement below decides, before the pin.

**The measurement before the pin:** the build times a setting-session at its six brackets on synthetic bars (light)
and the calibration's replicate, and the lead's pinning row states the projected wall times at two workers. **The
declared staged fallback, if run 1's projection exceeds 48 hours:** on the choice years only, run 1 first reads every
setting at one bracket (k_1, w = 1), then the six brackets of each category's best four settings by section 9's rule
at that bracket; every variant read is counted. The staged rule changes no count (N_list is fixed) and is used only if
the projection requires it; the pinning row says which.
The calibration's R is never reduced for time.

## 16. The run order, the freeze and the refusals

1. **Refusals first**, each refusing: this file pinned and unedited (`tests/test_declarations_fixed.py`); the walker's
   and the trigger library's identities on record (`identity/stage2_identity.py`'s covers; the walker's against Stage
   2's walks, feature-rules section 3); every new source's shift-invariance test passing; **the calibration's record
   passed** (section 17); a clean checkout of a named commit (`scripts/run_clean.py`); the run lock held.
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
     bar-derived field -- the brackets' k_1, k_2 and k\*(w), the thresholds x_q and v_q, the terciles and RL3's cutoffs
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
  driftless worlds, each walked through the screen's own book, walk, costs, r0 and statistic, R = 2,000 replicates a
  world, seeds by role (section 14):
  - **The bracket every world trades:** a stop of 20 ticks, its target at w = 1 and, separately, at w = 2 (W3 at
    w = 1 only), with Stage 2's MNQ costs at that stop (section 5's profile), so a tick of cost is a material share of
    an R and a cost mutation is visible.
  - **W1, sessions and the book:** 500 sessions; each session's minute volatility from a two-state regime (a calm and
    a stressed state, the stressed sigma twice the calm one, a state lasting a geometric number of sessions with mean
    10); a session drift with mean zero whose spread the build sets on a synthetic pilot (its own stream, section 14)
    so that the within-session correlation of excesses at the five-a-session book is about 0.3; a synthetic trigger
    offering up to eight alerts a session, its side one fair coin a session (so a session's trades share its drift and
    the null holds on average).
  - **W2, weeks:** 104 weeks of five sessions, one trade a session, a week drift carrying about half the excess
    variance, the session drift small. **The week drift is Gaussian**, mean zero, one draw a week shared by its five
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

  **The null mean, and the centred excess (the fix check's FB-2).** r0's least-cost charge puts each world's null mean
  of e below zero by design (section 9), and in a 20-tick world that offset would hide an understated SE. So **every
  rate check -- the declared statistic's and each mutation's -- reads the centred excess e_i - mu0**, mu0 the world's
  and bracket's null mean of a trade's excess: the mean excess of every trade of R_0 = 2,000 world replicates drawn on
  stream 6 (section 14) by the declared code, once, never from the replicates checked; the same mu0 centres the
  declared statistic and every mutation. Its own error shifts a replicate's centred statistic by about 1 / sqrt(R_0) =
  0.022 of its standard deviation, which moves a rate by under a fifth of the band's half-width at either level.
  **The one-sided mean check reads the uncentred e**, so r0's direction is still checked (mutation (iv) is read there,
  and a defect in the declared r0 that lifted e would show there whatever mu0 is), and the uncentred rates are
  reported beside as the real-data reading.

  **The pass line, for the declared statistic in W1 and W2, at w = 1 and at w = 2:** the one-sided rejection rate of
  LB > 0, LB read on the centred excess, at levels 0.05 and 0.01 at most the upper edge of its binomial 99 % band,
  p + 2.576 sqrt(p (1 - p) / R); and **the mean check, one-sided:** the replicates' mean uncentred e_bar at most 2.576
  times its replicate standard deviation over sqrt(R) above zero (r0 never undercharging); a mean below zero is
  reported as conservative (the real path's adverse conventions and r0's least-cost charge put it there by design),
  with its size beside. The rate at 0.025 / 4, the lower tail and the declared statistic's rates in W3 are reported
  beside; a rate below the band's lower edge is reported as conservative (it costs power, not validity). **Named
  mutations must each fail it, each in its declared world and bracket:**
  - **the unclustered SE** -- the whole deciding SE replaced by the trade-level SE (each trade its own cluster, in
    place of max(SE_s, SE_w), not SE_s alone) -- in W1, the rate check;
  - **the week key shifted by -1 day** -- each session keyed one calendar day earlier, so a Monday falls in the
    previous ISO week (the error of keying a session by its 17:00 calendar date; +1 day would keep every session in its
    week and could not fail) -- in W2 at w = 1, the rate check;
  - **the normal z in place of Student's t** -- in W3 at w = 1, the rate check (at w = 2 positive skew thins the
    studentised upper tail, so the mutation is not read there);
  - **r0 charging the costs twice** -- the anti-conservative direction, which lifts every excess -- in W1, the rate
    check and the one-sided mean check.

  **Why mutations (i) and (ii) now fail, by the declared argument** (`tests/test_ts_draft.py` computes it, without bars
  or seeds). Centred, the declared statistic's null mean is zero and its rates sit at the nominal levels, inside the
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
- **The count:** the run's variant list equals section 6's grids crossed with the six brackets, id for id, each with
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

## 18. The pin's conditions and the open questions (the lead's)

1. **The power of the operator's size, and where confirmation goes (sections 8 and 10).** Every variant being exposed,
   nothing is confirmed on 2022-2023 (m_conf = 0), and those years could not have confirmed the operator's two points at
   any count, one included, even were they fresh. **The alternatives, each the lead's to rule or to put to the
   operator:**
   - (a) **count every variant** (m = 372) or (b) **count the confirmable picks** (the third text's m_conf at most 3):
     both moot -- nothing is confirmable (the fix check's FB-1).
   - (c) **cross-fit** -- choose on 2020-2021 and read on 2022-2023, then the reverse, and test each category's choice
     procedure on both halves together: **not adopted** (it departs from E-372 (8)'s "chosen on 2020-2021, confirmed
     once on 2022-2023"); described only. Every variant being exposed, it could rank but never confirm; it would read
     every variant on 2022-2023 and needs a calibrated combination of two dependent statistics.
   - (d) **The later exam on pre-2020 NQ -- the route to confirmation the lead ruled; a separate, later, read-once
     declaration, not drafted here** (a future queue item). Under the operator's ruling E-375 (1) and Stage 2 D-271's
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
   earns nothing there; the screen's LB is never credited (section 9), and a listed trigger's pre-2020 exam reading
   matters only if the full survey's declaration credits it (the operator-intent audit, item 2, option (i)). That is
   the survey's declaration, under the operator's choice.
5. **`tier1_news_window_bounds`** is in `config/rules_extended.yaml` on master since E-373 (from wt/wt-firms
   8e979fe), structured and adopted with status `changed` under E-376 (1), and read only through
   `extended.tier1_window.load()` (the key in its `ADOPTED_CHANGED`); MNQ's line is unread (section 5).
6. **The news data item** (section 5): the non-BLS 10:00 ET releases and EIA's weekly release times, from official
   calendars under a decision row, before any bar is read.
7. **The membership event.** The full survey that takes these triggers must be Topstep's one member search of the NQ
   held-out test (the design-search template section 2: at most one per firm before the membership event); if F-13
   pins first as drafted, a second Topstep search would not be a member.
8. **The reader's purposes** `ts_choose` and `ts_rank` (section 16), added under their row before the build reads a
   bar.
9. **The compute** (section 15): the pessimistic bound fits at two workers only; the build's timing decides, and the
   staged fallback is declared.
10. The red team's read of this text; the gatekeeper's approval; the seed search at the pin.
11. **The later exam's declaration** (item 1 (d)): a future item, written after this screen's list and before any
    pre-2020 bar is read; its data source open (setup item 7, free, or item 8, a purchase, not authorised); not
    drafted here.

## 19. Anything chosen after seeing results

*(Empty at the pin. Anything added after a reading is exploratory, reported apart, `exploratory=True` in its manifest,
and recorded in its own decision row -- never added to this file once pinned.)*
