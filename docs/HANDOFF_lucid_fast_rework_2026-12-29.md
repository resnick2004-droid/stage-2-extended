# Lucid fast rework: every trade finishes quickly (handoff, 2026-12-29)

For a new Claude session. It runs this one test from start to finish, on its own, then sends the operator one short message and stops.

**State:** approved by the operator on 2026-12-29 (E-484). Nothing is declared, built or run yet. The next step is section 7, step 1.

## 1. Why

In the Studio the operator saw big funded trades open for more than 400 minutes. The user may hold one position at a time, so one open trade
stops all their other accounts from trading. Their rule: no trade may last 4 hours, and every trade must resolve quickly. The approved design
(D17, E-480) breaks it: its big trade has no time limit and its evaluation trade may run 240 minutes.

**The question:** with a hard time limit on every trade, which big funded trade and which limits make the most of the account rules?

## 2. The operator's order, word for word

> Yes — run the Lucid rework and allow changing the Big Funded trade's stop, target, and size for the shorter time limits (keep the Evaluation and Small Funded brackets locked since they already finish in ~10–11 minutes).
>
> Please include these four things in the rework test:
> 1. Hard time limit on EVERY trade — compare 60 minutes, 90 minutes, and 2 hours (no trade may last 4 hours or sit until the close).
> 2. Always test "fast accounts first / Big Funded goes last" in the turn order, so Evals and Small Funded trades finish early in the morning and never get blocked by a slower Big Funded trade.
> 3. For the Big Funded trade, test both smaller single targets (that realistically finish inside 60–120 minutes) and taking two smaller/faster funded wins instead of one giant 125-point target.
> 4. Add a market-speed / price-level workaround without opening any sealed 2024–2026 data:
>    - Break down resolution speed, empty days, and yearly results separately by recent daily point-range regime inside 2020–2023 (Calm vs. Normal vs. Fast / Today-like 300+ pt days), plus show how the top designs look on the already-opened September 2025 speed check.
>    - Show a clearly labelled side-by-side "today's NQ price level" sensitivity check (matching the same percentage move that the fixed-point bracket equals at today's higher NQ level), while keeping the unadjusted 2020–2023 results as the main deciding floor.
>
> Judge the results using our Winner's Shelf and 3 User Pathways (showing yearly profit, Profit ÷ 9-in-10 Bankroll, Profit ÷ Worst-Case Bankroll, empty-day share, and longest trade time), retest the leaders on fresh simulations, audit them, and load the best fast-resolving options into the Studio beside the old design so I can compare them. Round 2 and other firms wait until this is settled.

## 3. What may change and what may not

| Part of D17 | Now | In this test |
|---|---|---|
| Evaluation trade | 2 minis + 6 micros, stop 40, target 23.5 or what is missing (at least 5) | **locked**; only its time limit changes |
| Small funded trade | 6 micros, stop 60, target 15 | **locked**; only its time limit changes |
| Catch-up trade | 2 minis, stop 60, target what is missing (5 to 60) | **locked** (not named in the yes); only its time limit changes |
| Big funded trade | 2 minis, stop 50, target 125, open until the close | **stop, target and size are free**, within Lucid's contract tiers |
| Switch from big to small trades | at $1,000 ahead | free **only** to make "two smaller wins" possible (section 5) |
| Turn order | the day's rotation | big trade last, always; today's rotation shown beside |
| Time limits | 240 / none / 90 / 90 minutes | 60, 90 or 120 for every trade; the small and catch-up trade never longer than their present 90 |
| Everything else | 5 accounts; one position at a time; one trade an account a day; every 15 minutes from 09:30 to 14:45 New York; news and oil rules; no trade while a payout is on its way; coin for the side | **locked** |

D17's full label, from its result file: `E 2080@0.5875n | F1 2400@2.5 | F 2400@2.5 | dll=off | path=- | accounts=5 | cap=cut | late=ahead>=1000:720@0.25 | small stop=60 | fix=2400 | fifth=trade | fix target=need | out=240/1440/90 | stops=40/50 | from ny_am 09:30 | news=oil+60`

## 4. Read first, in this order

1. `CLAUDE.md`, `ROADMAP.md`, [`PIPELINE_SPEC.md`](PIPELINE_SPEC.md) (steps 3, 4 and 6), and in `DECISIONS.md` the rows E-464 to E-466, E-479, E-480, E-483 and E-484.
2. The last Lucid test, which this one copies in method. All of it is in the worktree `%LOCALAPPDATA%\prop-fastlane-wt\lucid-finish-check` (branch `lucid-finish-check`, dc814dc):
   - `research/DECL_lucid_finish_v1_2026-12-28.md`, the declaration to use as a pattern;
   - `results/study_lucid_flex_50k_page_20261228_154245_26f38db/READ_FIRST.md`, then `answer.md`;
   - `scripts/lucid_finish.py` (the run), `scripts/second_opinion.py` (the separate calculation), `scripts/idle_days.py` (empty days by cause), `scripts/studio_export.py`, `firms/lucid_flex_50k_page.yaml`, `config/`.
3. For the September 2025 check: `research/DECL_market_speed_v1_2026-12-24.md` and `scripts/market_speed.py` in the worktree `market-speed` (33dc054).

Start a new branch and worktree from dc814dc, for example `lucid-fast`. Do not work in the main `prop-fastlane` folder: other chats have unsaved files there.

## 5. What to test

**Already built, no new engine code needed:** big trade last (`big_last`); time limits for evaluation / big / small-and-catch-up (`out_after`);
separate stops for evaluation and funded trades (`stops`); the big trade repeated until a switch level (`late=ahead>=X`).
Check first that the timed tables hold 60- and 90-minute limits for the brackets listed; build them the usual way if not.

**The big trade.** Write a full list of stops, targets and sizes before any result is seen. Two guides for it:
- Before the list is fixed, measure for each stop and target only the share that finishes inside 60, 90 and 120 minutes. That is how "realistically finish" becomes a number, written in the declaration. Read no profit there.
- Contracts: 2 minis below $1,000 ahead, 3 from $1,000, 4 from $2,000, updated at the day's end (`contract_tiers`). A whole-account stop is 50 points at 2 minis.

**One win or two.** An account trades once a day, so two wins mean two days. One win: the target reaches the switch level in one trade. Two wins: a
smaller target, with the same big trade repeated until a switch level that takes two wins to reach. Test each target both ways where the
sums allow it, and report how often an account loses between the first and second win.

**Time limits.** 60, 90 and 120 minutes for all trades alike, and mixes by trade type (the engine takes three numbers), as long as none is above
120. A trade that reaches its limit is closed at the market price. No version may have a trade open past its limit; count this in the trade lists.

**Turn order.** Every version with the big trade last. The leaders also in today's rotation, so the effect of the order can be seen alone. Report
how often the big trade gets no turn that day because the day is used up.

**Always beside:** D17 as approved, and D17's own brackets with every trade limited to 120 minutes. They show what the new rule costs and how much
of it a better big trade wins back.

**Known already** (search draws in the last test's `designs.csv.gz`, so a guide and not an answer):
- D17's brackets with everything inside 2 hours earn clearly less than D17 and have fewer empty days. Almost all of the loss comes from cutting the big trade; limits on the evaluation cost little.
- Big trade last gives fewer empty days and, under these limits, slightly more money.
- Two earlier searches kept every trade within 120 minutes, with five accounts: `study_lucid_flex_50k_page_20261226_063315_7a496ad` and `..._20261226_130356_7c5e4ea` (in the `firm-test` worktree's `results/`). None reached the slower designs.
- A big trade limited to 60 or 90 minutes was never run.

So expect some loss of profit. If so, tell the operator plainly and never soften the time rule to avoid it.

## 6. Market speed and today's price level

**a. Calm, normal and fast days (2020-2023).** For each trading day take the average daily range in points of the days before it, known before that day
opens. Fix the number of days and the two cut-offs in the declaration, with 300 points or more as the fast group's floor. For the leaders and D17,
show in each group: minutes to finish, share finished, share closed by the clock, empty days, and results. A year of a user's life runs through
several groups, so state how "yearly results" is split (for example profit per account day in each group, and the calendar years beside).
Say how many days each group holds: the 300-point group may be small and mostly from one year.

**b. September 2025: finishing speed only.** The month was opened for price movement and for how fast brackets finish, nothing else (E-464). For each
leader's brackets show the share finished in 60, 90 and 120 minutes and the median minutes, beside 2020-2023 measured the same way. **Never show
profit, a design's result, direction or the side reached for that month.** `finish.csv` in the market-speed results holds 120 minutes and
stops in steps of 5. For other brackets or limits, read only session days 2025-09-02 to 2025-09-30, through `read_opened` in `fastlane/bars.py`, with the
brackets written down first and the opening logged in `market_speed_openings.jsonl`. No other day from 2024-01-02 on is read.

**c. Today's price level: a labelled side view.** The same percentage move is more points when NQ is higher. Stretch each 2020-2023 trade's price path
around its entry by (assumed level ÷ price at entry), and keep the bracket in points. Slippage, the one tick a target must trade through and commissions
are not stretched. The method was written, but not run, in the market-speed declaration; no code for it was found, so it is a new option, off by
default and proven to change nothing while off.
- Do not take today's level from the sealed bars. Use round assumed levels, for example 20,000, 25,000, 30,000 and 35,000, so the operator can read the line that fits.
- Say beside it: September 2025 did **not** finish brackets faster than 2020-2023 (E-466), so this view may be too hopeful.
- It never chooses a design. The unadjusted 2020-2023 results decide.

## 7. Steps

1. **Declare.** One declaration in prop-fastlane `research/`: the full list of versions, the groups of section 6, seeds never used before (search, pick, report and practice), the stages, how leaders are chosen, what "more than luck" means (as in the last test), and the expected running time. No result is seen before it is fixed.
2. **One plan review** by the red-team agent; one fix check on what it blocks.
3. **Build and test,** then a practice run with practice seeds. D17 must come out equal to its stored figures.
4. **The run:** part by part, then together, then 20 fresh streams on two new seeds, one to pick and one to show. Both readings of Lucid's fifth payout, as before. One run, at most one redo.
5. **Check:** the separate calculation, then the auditor agent, then the leaders' shown trades bar by bar on real bars. The audit note must hold the line `**Verdict: PASS**`, or the Studio shows the run as not audited.
6. **Studio.** Write `docs/HANDOFF_studio_lucid_fast_<date>.md` and send it to the Studio chat ("Lucid retest designs, prop-fastlane pin"): folder names, commit, a clean checkout, the audit, plain design names. The best fast designs stand beside D17. Compare every figure on the screen with the result file.
7. **Records and one message.** A decision row, `ROADMAP.md`, `PROGRESS.md`, `plan/plan.json` and its page. Then one short, plain message to the operator, and stop.

## 8. How it is judged

- **The time limit is a wall, not a measure.** D17 is shown but cannot win.
- **The Winner's Shelf:** a design is set aside only when another is at least as good on every measure and better on one by more than luck. No weighted score, no bankroll limit.
- **The three pathways:** Low Bankroll / Steady, The Sweet Spot (highest profit per dollar of worst-case bankroll), Max Profit / Fast Cycle.
- **In one table for each leader:** typical, unlucky and worst-start year; profit ÷ 9-in-10 bankroll; profit ÷ worst-case bankroll; empty-day share with causes; longest trade, median trade and share finished by its target or stop. Also net cash at months 1 and 3, time to first pass and first payout, and share of months in profit.
- Worst-case bankroll here is the average need of users who start on the worst day, so the 9-in-10 bankroll can be the higher of the two. Say so where both are shown.
- Numbers shown come from the fresh report seed only.
- The usual hygiene check: payouts missed by a dollar, stuck payouts, days without a trade.

## 9. Walls

- `prop-fastlane` is never pushed. The Vault repository is public and pushes every commit: no licensed prices, private details or typed result figures.
- No data from 2024-01-02 on, except September 2025 as in section 6b. NQ from 2026-07-17 is never read.
- No payment, purchase or data order. No automated or API order entry. Never `--no-verify`. Nothing is deleted or moved without a yes. `vendor/` is read-only.
- Never fetch the firms' sites listed in `CLAUDE.md`, nor topstep.com.
- Round 2 of the edge loop and all other firms wait. No entry signals in this test: a coin picks the side.
- No progress messages. Speak only if blocked twice, if a run would take over 48 hours, or when it is ready in the Studio.

## 10. Lessons from the last runs

- One heavy run at a time: `python scripts/run_lock.py status`, then `take`, `set-pid`, `release`, from the Vault's folder. Launch it detached and hidden, so a closed chat cannot stop it.
- Hidden programs were put on the PC's slow cores until `full_speed()` was called, and memory once ran out. See `scripts/edge_resume.py` in the `edge-export` worktree; six workers were safe in the edge loop. Save finished pieces, so a cut run goes on where it stopped. The last Lucid test took under an hour.
- A commit in prop-fastlane runs the full tests, about 12 minutes; a Vault commit can take about half an hour. Bundle them. Only one chat commits to the Vault's `master` at a time.
- In the last result folder, "D4" is not the design that older texts call D4. Use D17 by its full label.

## 11. Finish line

The leaders keep a hard limit of at most 120 minutes on every trade, hold up on fresh simulations, are audited with PASS, and are open in the Studio beside D17 with matching figures.
The operator has one plain message that says what the quick rule costs or gains, which design fits each pathway, and one question: which one takes D17's place.
