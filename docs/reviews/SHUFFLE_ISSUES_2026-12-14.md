# Scout note: the operator's shuffle issues (document of 2026-12-14), checked against the records

Read 2026-12-14. Sources: `vendor/stage2/DECISIONS.md` (D-rows; line numbers below are that file's), this repo's
`DECISIONS.md` (E-rows), `CHARTER.md`, `prereg/DRAFT_F-XX_combined_survey.md` (the draft about to be F-16; the file on
disk is named F-XX), `prereg/DRAFT_F-R_resolution.md`, `scripts/` and `extended/` code. No bars, atlas or result
values were read (only CSV headers and manifest parameters). Nothing was run.

## Answer in brief

Most of the operator's list of tested levers is correct as a list. Three things need correcting before anyone builds
on it.

1. The records say the one-position rule is NOT what limits trades per account. Two readings on record put the limit
   at the table's one trade per account per session, and say the router is offered far more trades than it routes
   (D-571, D-652 (5), D-649 (4)). The operator's belief that blocking is "the main cause" of payout droughts is not
   supported by anything on record. What the records do show as the cause of slow payouts is the funded opening trade
   (D-652). The records contain no direct test of the blocking story.
2. "09:05 to 15:10 CT removed because every target must resolve by 15:10" is the right effect but the wrong rule.
   The cutoff is a per-mark supply screen, not a rule on each target, and it was applied to P-16's 37.5-point stop.
3. "One signal and one bracket for every stage" is half wrong: P-16 already has per-phase risk and R from a state
   table. Only the stop is one width.

"Never tested" is true for (a) as a clean lever (nobody has varied the gap or same-direction overlap, and the
template refuses overlapping designs). It is partly wrong for (b): several things touched the gap (below).

---

## 1. The one-trade-at-a-time rule: what it is, whose it is

**D-409 (vendor/stage2/DECISIONS.md:428)** -- CONFIRMED, with the owner. Requirement R2: "at most one open trade across
all accounts at any moment -- a trade ends (target, stop or time box) before the next can start, and a signal arriving
while one is open is skipped -- the operator's rule, stricter than the firm's written one (no opposite positions across
accounts, 13747047, 10296582), which it contains". The operator's rulings were "Strict: one trade at a time" and "Same
bracket, Combine size". So: the operator's own rule.

**D-429 (:448)** -- CONFIRMED, plus the 5-minute gap. `TradeRouter(one_at_a_time=gap)` "refuses a trade while any
account holds a position or within `gap` minutes of one closing (D-160's five), each position held to its exit at its
account's R". Off by default. So the operator's wording ("no new entry while any account holds a position, plus the
5-minute gap") is exactly right. D-429 also fixes a detail: each position is held to its own exit at its account's R,
not to the slowest bracket.

**The gap's owner: D-160 (:176)** -- it is our modelling safeguard, not a firm rule. D-160 adopted D-61's 5-minute
flat gap so that "no pair of accounts can hold opposite positions in one market even for the minute a flat-then-enter
would otherwise allow", against Topstep article 13747047 ("even if the overlap is brief or unintentional"). D-429 also
reports the firm-only reading (`firm` rule: only no-opposite-position, D-353) as a screen arm beside `strict`; see
section 6 for what became of it.

**This repo.**
- **E-372 (5)** (DECISIONS.md:379): "One trade per account per day (A3) is the operator's rule (fees and slippage),
  and no two positions open at once across accounts is the operator's rule, stricter than Topstep's. Five accounts in
  all." So both of those are the operator's.
- **E-221 (O-4)** (DECISIONS.md:228): "the one hard rule, conduct tier 1, is that no two of the user's accounts or
  firms hold opposite positions at once" -- that is the firm's rule (Topstep 13747047), carried as conduct tier 1;
  the scheduler refuses a same-moment opposite side.
- CHARTER 3.4 (:187) states both together: hard rule "never opposing positions at once across accounts or firms",
  and "one position at a time across a firm (Stage 2 D-429) stays". CHARTER section 4 (:464) lists "one position at a
  time per firm with five minutes flat between trades" as a contract-fit item.
- So: firm = no opposite positions; operator = one position at a time, one trade per account per day; our safeguard =
  the 5-minute gap.

## 2. D-525: re-entry when flat, and the 09:05 to 15:10 gap

**D-525 (:543)** -- CONFIRMED for re-entry when flat. The coin is "offered every 5 minutes (the strict rule's gap)
through the window"; "the strict one-at-a-time rule takes the next offer at least 5 minutes after the last trade
resolves -- re-entry when flat, no fixed schedule". It replaced D-521/D-523's fixed slots, which "judged each fixed
slot by its slowest trade", so a slow 17:00 night blocked 08:30 and every later slot: "a scheduling fault". This is
also the answer to part of the operator's "slow trades block others" worry: the fixed-slot version of that fault was
found and removed in D-525.

**The cutoff** -- CORRECTED. D-525 (4): "an entry mark is offered only if at it the unresolved share (flattened at
15:08 without a level) is at most 5 % over the window for every R the table offers (D-212), computed from the walk's
kind columns alone." It is a per-mark supply screen on how often the widest target (3R) is still open at the flatten,
not a promise that every target resolves. The flatten is the 15:08 bar in the walk (D-525 (3); CHARTER says 15:10).
Trades opened earlier "hold to [their] bracket or the 15:08 flatten".

**Is the gap real for P-16?** -- CONFIRMED, with the exact edge. D-618 (3) (:636): "every day's last mark is 09:00 CT
(the cutoff, D-525 (4)), so the 'all-session' cell trades 17:00 to 09:00 CT". The first refused mark is 09:05
(`docs/reviews/DRAFT_F-B_multifeature_v2_2026-11-16.md:231` cites `rc_width_screen.csv:198`: the 09:05 mark at 150
ticks, R = 3, unresolved 5.17 % over 2020-2026; `prereg/DRAFT_F-R_resolution.md` line 40 calls the refused population
"the five-minute marks 09:05-15:05 CT"). So the operator's "about 09:00" is right. The cause is the 37.5-point stop at
3R, not a rule against daytime trading. D-539 (1)/D-542 (3) say the US window is nearly empty at 37.5 points and
empty at 50. The 15:10 to 17:00 hole is the firm's session (D-639 (4): "flat by 3:10 PM CT, open at 5:00 PM CT").

## 3. "Tested on P-16, none beat it"

One framing correction first: D-525's re-entry rule and the 37.5-point stop are not tests against P-16; they are how
P-16 came to be (D-544 made the 37.5-point cell the candidate; D-546 registered it as P-16). The rest are tests run on
P-16, all exploratory.

| Range | What was tested | Verdict in words |
|---|---|---|
| D-538 to D-544 | A stop-width screen, 37.5 and 50 points against the 25-point coin; then a diagnostic holding the funded leg's dollars equal (D-539 (2): a wider stop also raises the funded leg's realised risk, a confound) | 37.5 points beat 25; 50 points grew more but failed the every-R-resolves line (D-542). With the funded risk held equal, about half the gain remained (D-544), so the wider stop is a real, smaller gain. This is the origin of P-16. D-540/D-541 are an out-of-memory crash and the robustness study of the 25-point coin. |
| D-594 to D-598 | A finer width screen between 37.5 and 50 (40, 43.75, 47.5 points) | CONFIRMED: no candidate; "P-16's 37.5-point stop stays the best the coin has" (D-598). 40 points grew less; 43.75 and 47.5 failed resolution. Local optimum on both sides. D-595 is a different item (added Lucid seats, built); D-596/D-597 are the build and a crash. |
| D-568 to D-576 | Routing rules for dealing trades across the five seats (R1 to R6, against the current longest-waiting rule as R0), with three guards against hindsight | CONFIRMED, with scope: the six rules are in D-568, D-570, D-576 only. D-569, D-571 to D-575, D-577 are the seat-split and Lucid work in the same range. No rule passed D-568's guards; "how trades are dealt across the five seats moves the result by amounts of the order of the coin draw's own noise" (D-576). The current rule stands. |
| D-559 to D-563 | The state table re-solved for the 37.5-point coin's own outcomes | CONFIRMED: grew only a little more, inside the declared margin; "v12's table is already close to the best this coin can use, and P-16 stands" (D-563). D-560/D-561 in that range are Lucid's rules re-verification. |
| D-564 (to D-566) | Payout policy: keep a buffer and/or request a share of the maximum (six cells) | CONFIRMED: "taking the maximum at the first eligible close -- P-16's rule -- is the best of the six" (D-566); no cell a candidate. |
| D-629 to D-664 (program U) | Families 1 to 9 on P-14's and P-16's trades: purchase budget (D-629/D-634), entry cost (D-630/D-637), seats (D-635/D-638), the user's hours (D-639/D-642), a second firm Lucid (D-643/D-651), the Consistency path (D-646/D-648), flat funded plans (D-653/D-655, and at the size limit D-658/D-661), resolving crippled funded accounts at once (D-659/D-664) | CONFIRMED as a list. Each family "CLOSED at line (3)(i)", nothing carried. The test line was the program's primary measure against R* = P-14 (not "beat P-16" as the operator words it); several readings state the cell was also below P-16's own share ahead (D-651, D-655, D-661, D-664). Two have findings the operator should know (section 6): hours (D-642) and seats (D-571). Also in the range: U2 (D-649 to D-652), U3 (D-656/D-657), the value map (D-668/D-669). |

## 4. D-652 and D-669

**D-652 (:670)** -- CONFIRMED. U2 on P-14, P-15, P-16: "a funded account's fate is settled by its opening trade --
about a quarter win it and nearly all of those are paid about two weeks of sessions later; about three quarters lose
it, live on with little room, and few of those are ever paid, yet their days are the larger part of all funded
account-days before a first payout." The accounts are crippled by the lost opening, mostly not lost on it (D-649's
expectation that most would be lost on it was "wrong: the realised risk is inside the room"). Read item (5), which
bears directly on the operator's blocking theory: "a live funded account trades on about nine sessions in ten; the
router is offered many times what it routes -- confirming the scout's brief: more signals are not the lever." Item (7)
says what U2 could not see: "why a live account took no trade on a session".

**D-669 (:687)** -- CONFIRMED. The value map: "a won trade is worth most, by far, over a lost one on the funded
account's opening trade -- several times its worth on an evaluation trade -- so a rare signal is best spent there, and
that place's supply (a few dozen funded openings a year per campaign) caps how often it can be used." Labelled: first
order, table held fixed.

## 5. This repo's items

- **E-402 (:409), per-phase R:R** -- CONFIRMED built (Q-203c merged 2026-12-11, per-phase w through the route and
  runner; not run alone). It is now inside the combined survey: lever S2, "searched, 4 archetypes" (`flat` 1/1/1;
  `table` 1.5/3/1, P-16's own; `wide_eval` 2/3/1; `flat_open` 1.5/1/1), through `survey_route.PhaseW`
  (`prereg/DRAFT_F-XX_combined_survey.md:444`); 36 of the 48 cells are per-phase (section 3 of the draft, lines
  ~704, 894). The draft is not yet pinned (E-413, E-415, E-416 record the pre-pin build; E-417 the resolution map and
  baseline identities). Per-phase cells are costed at a stand-in because the screen refused a per-phase table (draft
  line 908-914).
- **CORRECTION to the operator's finding 1:** P-16 is not one bracket for every stage. D-525/D-538 give one stop
  (150 ticks), but the table's R menu and dollars vary by state (D-559 (1): "the table's R menu and dollar rungs";
  D-652 (1): "the table asks for the full risk at 3R" on a funded opening; E-411 (2)/the draft's S2 row: P-16's fresh
  evaluation R is 1.5, then 3 and 1). What is true is that one coin signal stream feeds all of them, and the stop does
  not change with phase.
- **E-021 (:28), resolution-speed mechanisms** -- CONFIRMED as a read of `docs/research/mechanisms_2026-11-15.md`.
  The frame: with no drift a coin-sided bracket wins 1/(1+R) at any volatility; "volatility changes only the time to
  resolve -- so resolution speed needs a volatility forecast". Ranked A1 (a side-free timing filter for the 3R funded
  opening) first; B1 (resolution forecasts to admit marks, choose the opening's R where it resolves and "free the
  firm's slot sooner") second, "modest value". It queued family R's draft (Q-38).
- **Family R -- CORRECTED: not in progress.** `prereg/DRAFT_F-R_resolution.md` exists (second draft, not pinned). **E-086
  (:93): "Family R closed before its pin: 'not judgeable on this block'"** -- its own drop rule removed all three cells
  because the placebo-selection test cannot reach 80 % power on the judged block for any effect the grid holds. It
  stays on record, unpinned; "Revisiting it needs more history ... or a shorter-memory admission rule, under a new
  declaration". E-253 (:260) then refitted its HAR admission forecast on the search years only (T7,
  `results/t7_forecast.csv`, "loads as off / admit") as a combined-survey lever input; I did not find that the combined
  survey's S/T/A tables use T7 (grep of the draft's lever rows found no T7 row, not exhaustively).
- **E-240 (:247), stop as a multiple k of the trailing range** -- CONFIRMED, as a measurement not a performance test:
  `results/s1_range.csv` (counts, shares and multiples per session, no level), the share 0.95 declared before the run.
  In the combined survey S1 is fixed per session at the middle of each session's feasible span, not searched (draft
  line 443).
- **F-13's resolution map** -- F-13 was shelved (E-384 (1)). Its map `results/f13_resolution_map.csv` (Q-264) exists.
  **The combined survey's re-run (Q-297b item 8) is DONE:** E-417 (2) -- `results/combined_resolution_map.csv` and
  `results/combined_stop_reference.csv` at 714176c, `verify_result` passing, clean, "every session feasible". Manifest
  header: columns section, session, w, k, trades, flat, share, k_lo, k_hi, ceiling, envelope; the news rule
  `combined_news.NewsRule.load("hold")`. The map's values were not opened; w_max and k*(3) per session are printed by
  the run and set the stops (draft line 443).
- **E-386 (:393), the supply probe (Q-281)** -- CONFIRMED, what it measured in words: on the search years only
  (2020 to 2023), "how many trades a day five accounts get under the operator's rules, and how often an account sits
  idle, and why" (`scripts/supply_probe.py` docstring; queue row Q-281 in `docs/archive/TASK_QUEUE_ARCHIVE.md:360`:
  "how often five accounts under one position at a time and one trade a day are left without a trade"). 24
  configurations (3 schedules x 2 brackets x 2 source mixes x 2 news readings). Exploratory, decides nothing, "an input
  to the combined survey's rotation and sizing settings (E-385 (2))". I did not open `results/supply_probe.csv`
  (header only: section, schedule, bracket, sources, news_rule, period, measure, unit, value), so what it found is not
  stated here; the lead should read it, since it is the closest thing on record to the operator's idle-account
  question under the strict rule.

## 6. "Never tested" claims

**(a) Loosening one-at-a-time while keeping no-opposite-positions (same-direction overlap, no 5-minute gap).**
Not found as a family. Evidence:
- The template and survey refuse overlapping designs outright. `prereg/TEMPLATE_design_search.md:286-294`: "no design
  with overlapping positions is run: the runner refuses any design that can hold two positions"; the draft fixes
  `overlap` at `refused` and `firms` at one (`DRAFT_F-XX_combined_survey.md:653-656`, and `:622` "the per-unit overlap
  count on the taken-trade log must be zero, refusing"). E-208 (via E-210 m-2): "trades open at once on one
  instrument redrawn jointly; no overlapping design until defined". So an overlap lever would first need a joint-redraw
  definition (the zero-edge outcomes of two simultaneous same-instrument trades are not independent).
- Closest relatives on record: D-429's own `firm` rule (no opposite positions only, D-353) was a screen arm in T24's
  wide screen (`scripts/t24_wide.py`, 12 configurations: 3 widths x 2 families x 2 rules, exploratory, development
  data only to 2025-06-30, on a different design, FV3-class). I did not read its verdict. And **D-567/D-571 (:585,
  :589)**: splitting seats across two firms lets "two firms hold two positions at once -- the mechanism a split can add
  without seats". Verdict: "trades taken a session barely change (the table's one trade an account a session binds,
  not one position a firm), so the second simultaneous position adds little". D-577 repeats it for Lucid; D-651 closed
  the adjacent Lucid-added families. That is a real but indirect read of what overlap buys, and it says one trade per
  account per day is the binding limit, not the one-position rule.
- The one-trade-per-account-per-day rule (A3) is fixed at `one` (draft line 453; required by the per-phase w, E-402
  (2) m-6). The operator's finding (2) needs both rules relaxed to test their story, but only one is in question
  in his text.

**(b) Filling the 09:05 to 15:10 CT gap.** Not as the operator words it, but touched by:
- **The combined survey already puts signals inside 09:05 to 15:10 CT.** All five sessions are searched ("evening,
  asia, london, ny_am, ny_pm", draft T2 row, line 435; section 4 lines 534-553), each running P-14's 30-minute
  breakout (`triggers.P14_K` = 30) whose last decision is 14:00 CT (`P14_LAST`, `extended/triggers.py:146-147`; "17:00
  to 14:00 CT" in the draft, line 541). ny_am starts 09:30 New York (08:30 CT); ny_pm runs from noon New York to the
  last new entry. Offers are not screened by D-525's cutoff here; instead each session's stop is a multiple k set by
  the resolution map so the trade resolves.
- **How ny_am and ny_pm resolve before the close.** S1 (line 443): k_s is set per session at the middle of the feasible
  span [box low, min(box high, k*_s(w_ref,s))] with w_ref,s = min(3, w_max,s): 3 is the largest w any archetype asks,
  so a stop resolved at it is resolved at every phase's w; k*(w) is non-increasing in w. Gate (line 623): "at most 5 %
  reach the 15:10 CT flatten (D-212 as D-308 raised it); no time stops", checked on every design overall and in every
  search year, on every phase's trades at that phase's own w. Stated consequence (m-8): where w_max is below 3, the
  funded opening at w = 3 "can be unresolvable at that session's k, so those cells can fail the per-phase resolution
  gate by construction there"; w_max per session was to be printed before the pin (done by the map run, E-417). The
  rl3 probe's NY AM tickets work to a 14:30 CT cutoff (draft line 552). I could not state w_max per session without
  reading the map's values.
- **D-429's skipped-while-busy count: the survey reports it.** Confirmed in code: `extended/combined_engine.py:36`
  ("the race router's D-429 count (skipped while busy, `survey_reading.busy_add`)"), `:166-171` (`busy_out`), `:273-285`,
  `:306-314` (`_supply` passes `skipped_busy`), `extended/combined_reading.py:125-128, 160-191` (SUPPLY_KEYS includes
  `skipped_busy`; if the router did not surface it the key reads "not surfaced: the router's D-429 count is not on the
  firm path's records"). `scripts/combined_survey_run.py`'s docstring says the readings carry "the D-429 count".
  Draft line 580 also promises the conduct rule's "supply cost reported with (37)", and E-409 (3)/draft item 13 added
  "offers skipped while busy". Baseline arms carry `busy` too (`combined_engine.py:354-362`). The count is per-lever
  context, not a lever.
- **Other things that touched the gap.** (i) Family 4 (D-639/D-642): single-window coins; the 25-point US window
  (marks 08:30 to 12:00 CT, R capped at 2.5) "gives a user who trades only those hours a scorecard about level with
  P-15's, with the largest share of starts paid by session 21 of any design or cell read so far and less cash before
  the first payout"; not carried (it did not beat R*, its growth at the bound with the cap was not read, one coin
  sequence). D-642's last sentence: "If the operator wants a US-hours design carried, it is declared as its own cell".
  The 37.5-point US cell is far worse. This is the strongest record against the operator's line that the US day gets
  no signal "at all": at 25 points it was tested and is competitive for a US-hours user. (ii) Family R (E-086): admit
  late marks on forecast-fast days; closed as not judgeable on the block. (iii) D-525's windows `us`, `london`,
  `asia` and D-538/D-542 (US window fails resolution at 37.5). (iv) The operator's variant, "offer late marks only to
  accounts on short targets that resolve in time", is close to the per-phase archetype `flat` (1/1/1) or `flat_open`
  (1.5/1/1) in NY sessions in the combined survey, but no row ties a late session to the short-target phases. It is
  not in a grid as a rule ("late sessions on only for phases with w up to X").

## 7. Payout droughts: what is on record

- There is a measure: (20) "Longest run of months without a payout" (`docs/MEASURES.md:654`, row 1238, code
  `extended/user_measures.py::evenness`). It is read in the stage-2 scoreboards. `vendor/stage2/DECISIONS.md:642` (a
  Topstep seat-count result row) gives the multi-seat result: "Topstep 1 seat ... 18 % of months without a payout; 3
  seats ... 6 %; 5 seats ... 5 %" (row states them; I type them as they appear). The static-firm rows there leave
  54 to 84 % of months without a payout.
- Causes on record: (i) D-652 -- the funded opening decides it: roughly three quarters of funded accounts lose the 3R
  opening, live on crippled, and few are paid; their days are most of the account-days before a first payout; the
  survivors then need about nine to ten sessions to the fifth winning day. (ii) D-571 -- fewer seats or a split firm
  give "months without a payout more frequent". (iii) D-648 -- the Consistency path pays "almost no one" on tables
  built for the Standard path. (iv) D-649 (4)/D-652 (5) -- supply is not the lever: "the router is offered many times
  what it routes".
- Not on record: any row that attributes droughts to blocking by a slow bracket. No test varies the gap or the
  overlap. D-652 (7) lists as "Missing, as built": "why a live account took no trade on a session". That is the
  one gap in the evidence that matters here: an idle live account is on record at about one session in ten, but the
  reason (busy, no signal, table sat-out, out of room) is not.
- The operator's randomised journeys use start days spread by year and a user acting from push notifications "anywhere
  in the world". On record: `docs/MEASURES.md` (16)-(23) steady-income measures, and D-657 (U3): "inside a design a
  user's first three months are mostly the start day, not the design". A drought in a randomised journey is therefore
  as likely to be a start-day effect as a blocking effect. The check is a decomposition by cause, not a new lever.

---

## What the records say is untested

1. **Same-direction overlap and/or no 5-minute gap** as a lever. Needs a declared joint-redraw definition for
   simultaneous same-instrument trades (E-210 m-2), a change to the overlap=`refused` fixing, and the open question of
   how the gap interacts with the firm-conduct safeguard (D-160). Not queued. The existing D-571 read says only that
   a second simultaneous position adds little when one trade per account a day binds.
2. **The one-trade-per-account-per-day rule (A3) as a lever** (fixed `one`, operator's rule, E-372 (5)). Together with 1
   this is the real "how many trades does a funded account get" lever. Not queued; A3 `one` is also what per-phase w
   requires (E-402 m-6).
3. **Why an idle live account is idle.** D-652 (7) and the supply probe (E-386, which I did not read) are the two
   places this could be answered cheaply. A worker could add a reason code (busy / no signal / stand-aside / out of
   room) to the readings the combined survey already writes (`skipped_busy`, stand-aside days by reason) and read it
   per phase. This is a count, not an outcome statistic.
4. **Payout droughts by cause** (blocking vs. start day vs. opening trade vs. seats). No row decomposes the
   longest-months-without-payout measure.
5. **Daytime supply for the funded and evaluation phases separately** (the operator's "late marks for short targets
   only"): the pieces exist (per-phase w, S1 per session, the resolution map, ny_am/ny_pm) but no declared cell
   makes "late sessions open only to phases whose w resolves there". Family R's forecast route is closed on power
   (E-086); the per-phase route is not.
6. **A US-hours design carried as its own cell** (D-642's last line). Open; operator choice.
7. **Time to first payout, executions per day and fees per payout as the judged measures for any of the above.**
   MEASURES.md has payouts per fee dollar, first-payout timing and fees; I did not check that "executions per day" is
   a named measure, and the supply-probe row suggests only trade counts a session. The lead should check `docs/MEASURES.md`
   for the exact names before the operator's question 2(a) is answered.
8. **A trade export for the Campaign Studio with per-R outcomes and exit times** (operator's question 3): D-618 records
   an earlier export for P-16 (`scripts/rc150_export.py`). I did not check whether a combined-survey export exists.

## Not verified

- E-402's "built 11 Dec, not yet run": E-402 is dated 2026-12-11 and says per-phase w is built and merged; whether any
  clean run of a per-phase cell has happened since is not shown by the rows I read (Q-297a's first run failed at the
  per-phase cell, the second wrote `results/q297_pilot_cost_r2.csv` with a stand-in, E-413).
- The pilot's and supply probe's result values were not opened (header and manifest only).
- T24's verdict on the `firm` rule vs. the `strict` rule was not read (D-429's follow-up rows between D-430 and D-445
  were not searched).
