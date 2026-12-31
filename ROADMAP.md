# ROADMAP -- where the work stands (E-461)

**The goal:** `CLAUDE.md`. **The steps, per firm:** `pipeline-map.html` and [`docs/PIPELINE_SPEC.md`](docs/PIPELINE_SPEC.md). This page holds only the stage, what waits on the
operator, and what must not be broken. States: DONE / CODING / REVIEW / BLOCKED BY X / QUEUED. No percentages, no typed
result numbers. The board until 2026-12-21, word for word: `docs/archive/ROADMAP_until_2026-12-21.md`.

## The stages (approved in full by the operator, 2026-12-21)

| Stage | Finish line | State |
|---|---|---|
| 1. One goal, one plan, clear instructions | every instruction file agrees; the old text archived; the full checks pass | DONE (live on `master`; E-463) |
| 2. Fast note saves | a notes-only commit takes under 2 minutes, measured; an independent review finds no safeguard lost | REVIEW (built and reviewed; the timing is measured once live) |
| 3. One shared test for every firm | it reproduces the stored Lucid box and coin-flip results exactly, then runs a second firm from its rules file alone. Extra polish is parked | DONE (live in prop-fastlane; every stored result, version 3 included, reproduced with no difference; practice runs of Topstep and Take Profit Trader ran from their rules files alone and the separate calculation agreed) |
| 4. Test and compare the firms | every firm on the plan page has its steps done or is dropped by the operator; the Studio compares them | CODING (Lucid first) |
| 5. Combine firms in one campaign | one bankroll, accounts from several firms, compared with the best single firm | BLOCKED BY stage 4 |
| 6. Later: signals, the final check, a trial by hand | the Vault can run every finalist, including Lucid with its daily loss limit, before any sealed data is opened; the check leaves out September 2025, already read for its speed (E-464) | BLOCKED BY stage 5 |

## Now

- **The rebuild is live** in both projects (E-463).
- **Lucid, card 2.1 of `pipeline-map.html`: REVIEW.** Version 3's stored designs (E-462) were retested on fresh trades, with nothing
  searched again and stability shown, never a filter. The first run was blocked by its audit and redone once; the redo passed the
  separate calculation and the audit: prop-fastlane `results/study_lucid_flex_50k_20261224_070503_125bbd6/` and its `AUDIT_` note.
- **Market speed: DONE.** September 2025 did not finish stops and targets faster than 2020-2023, so the old speed stands and no other month
  is opened (E-466).
- **Lucid test 1, bolder trades: DONE.** Wide stops and more risk do better for the typical user than the reviewed designs. Audit PASS.
- **Lucid test 2, card 2.2, changing the risk as the account grows: REVIEW.** Small trades until the five winning days are done, then one
  bigger trade, beats the same design kept fixed in all five cases. Separate calculation and audit PASS (E-466). prop-fastlane
  `results/study_lucid_flex_50k_20261224_202514_fd13d13/`; the operator found its risk too small (2026-12-24).
- **Lucid test 3, start big, then flip days: REVIEWED (2026-12-25).** The operator's idea, searched in full: a big evaluation trade, big funded trades
  until the account is well ahead, then small trades for the winning days. One design is far ahead of every earlier Lucid design. Separate
  calculation and audit PASS (E-467). prop-fastlane `results/study_lucid_flex_50k_20261225_004128_3a1b759/`; it is in the Studio.
- **Lucid test 4, better brackets: REVIEWED** (the operator's yes, 2026-12-25). Their review of test 3's design found accounts with five winning
  days and no payout. Wider brackets, uneven evaluation targets and a fix for that payout give one design clearly ahead of test 3's; the
  bankroll it needs is hardly lower. Separate calculation and audit PASS (E-468). prop-fastlane
  `results/study_lucid_flex_50k_20261225_183449_23e4fde/`; exported for the Studio (`docs/HANDOFF_studio_lucid_brackets_2026-12-25.md`).
- **Lucid test 5, steadier cash: DONE.** More accounts side by side make the cash steadier; the design itself adds little. Separate calculation and
  audit PASS (E-469). prop-fastlane `results/study_lucid_flex_50k_20261225_205522_3f05b63/`; not in the Studio, test 6 takes its place.
- **Lucid test 6, the last one on LucidFlex 50K: REVIEWED** (the operator approved the brackets, 2026-12-26)**.** The fifth payout waits while another funded account runs, and the loss limit stops where
  Lucid's page says. One design with 5 accounts is ahead of every earlier one; it keeps the 2-hour rule only by a hair. Separate calculation and
  audit PASS (E-470). prop-fastlane `results/study_lucid_flex_50k_page_20261225_232419_7d9bd06/`; for the Studio:
  `docs/HANDOFF_studio_lucid_last_2026-12-26.md`.
- **One command for every other firm: DONE** (the operator's yes, 2026-12-26; E-471)**.** The six Lucid tests become one: from a firm's rules file alone it lists what to
  ask the firm, searches every size, stop, target, switch and number of accounts in one go, makes the checks the audits used to make, and writes one answer
  with its bracket sheet. One fixed method, so a new firm needs one run and one audit. Proven on Lucid from its rules alone: it reaches the level of the approved design, which stays.
  Audit PASS. prop-fastlane `scripts/test_firm.py`; the proof: `results/study_lucid_flex_50k_page_20261226_130356_7c5e4ea/`.
- **The features step on Lucid: DONE** (the operator's order, 2026-12-26; E-472)**.** No entry signal passed, so the coin stands and the approved design does not change. The library alone, under four
  market conditions and as one vote was tried at 5, 3 and 2 minutes on 2020 and 2021, and most of it fires too rarely to be measured; the six picks were frozen and checked once on 2022 and 2023. All six stayed ahead of a coin in both years, by too
  little to tell from luck; a small edge may be left that this study cannot show. Separate calculation and audit PASS. prop-fastlane `research/REPORT_lucid_signals_v1_2026-12-26.md`. Those two years are now
  used for this question: another round needs new years or a new yes. The signal maker: `extended/signal_library.py`.
- **More signal models, the search: DONE** (the operator's order, 2026-12-26)**.** Large teams searched published work for models with a structural cause. Two are worth one small test: the
  rebalancing fade and the unusual move from the open. Both are expected to be smaller than the data held can prove. Nothing was tested on prices. `docs/research/structural_models_2026-12-26.md`.
- **The two structural models on Lucid: DONE** (the operator's yes, 2026-12-26; E-473)**.** The rebalancing fade did not pass. The unusual move from the open picks the side a little better than a coin and
  adds a little money in the five accounts, but most of it comes from one year and hardly any from 2022 and 2023. The approved design stays. Separate calculation and two audits PASS. prop-fastlane
  `research/REPORT_structural_signals_v1_2026-12-26.md`. For the Studio, beside the approved design: `docs/HANDOFF_studio_model_n_2026-12-26.md`; on the screen since 2026-12-28, REVIEW.
- **One more round of Lucid models: DONE, nothing to test** (the operator's order, 2026-12-27; E-474)**.** Six teams searched and two skeptics refused every idea. No price was read, and 2022 and 2023 stayed
  closed. `docs/research/structural_models_2_2026-12-27.md`. No further Lucid round without a new order.
- **Lucid first, to a finished product; every other firm is PARKED** (the operator's order, 2026-12-28). Found in their review of an account: after five winning days and two losses the catch-up trade's fixed target can leave the
  account one dollar short of a payout. A second account they
  found stood ready for its last payout for about three months: the design holds that payout back while another funded account runs. **DONE: one test against the design approved before** (the operator's yes, 2026-12-28; E-479)**; the operator approved its second new design, the one with the catch-up trade by need (E-480).** One run, the separate
  calculation agrees everywhere, audit PASS with notes. The test's answer trades the oil report days, shortens the pause before news and closes long evaluation and small trades sooner: fewer empty days and a little more money. A second
  design, nearly the same, also aims the catch-up trade at what is missing. A limit on the last payout's wait did not help. Filling the empty days behind long trades as well costs far more than it brings, so those stay. The approved
  design falls just under the 2-hour line on the shown trades. prop-fastlane `results/study_lucid_flex_50k_page_20261228_154245_26f38db/`; for the Studio: `docs/HANDOFF_studio_lucid_finish_2026-12-28.md`; open there since 2026-12-28, every figure and simulated user compared with the result file and the same.
- **Pipeline & repo cleanup: DONE (2026-12-28, E-481, reviewed and corrected in E-482).** One playbook for all six steps ([`docs/PIPELINE_SPEC.md`](docs/PIPELINE_SPEC.md)); `pipeline-map.html` and `prop-fastlane/plan/plan.json` agree. Warnings never stop testing a firm; an open one stops buying there.
- **Lucid fast rework: DONE, audited (PASS); the operator keeps the approved design D17** (2026-12-30; E-484, E-485, E-486)**.** Their rule: no trade may last 4 hours, every trade ends quickly. Tested with a limit of 60, 90 or 120
  minutes on every trade, the big funded trade last in the turns, and a new stop, target and size for it alone. Two hours is the best limit. It costs a good part of the yearly profit, and no new big trade wins that back; in return about
  half of the empty days go. One bigger win beats two smaller ones. No fast design is a real low-bankroll one. The best fast designs stay in the Studio beside the approved one, not used: the operator chose its better earnings and accepts its long trades. Round 2 of the edge
  loop and all other firms wait. prop-fastlane branch `lucid-fast`, `results/study_lucid_flex_50k_page_20261229_180244_0224b77/`; [`docs/HANDOFF_studio_lucid_fast_2026-12-30.md`](docs/HANDOFF_studio_lucid_fast_2026-12-30.md).
- **The edge loop on Lucid, round 1: DONE, audited (PASS), REVIEWED by the operator in the Studio (2026-12-29; E-483).** No version of 195 beat the approved design by more than luck, so there was no finalist and 2022 and 2023 stay closed. The nearest miss, a side for the big trade from the day's move since the open, is shown as **not proven** beside the approved design and its twin with shorter time limits, all on 2020 and 2021. The test mostly misses small effects, so not proven is not useless. Every figure and trade was checked. prop-fastlane branch `edge-export`, `research/edge_loop/` (`STATE.md`, `LEDGER.md`, `AUDIT_ROUND1.md`, `BACKLOG.md`); [`docs/HANDOFF_studio_edge_loop_round1_2026-12-29.md`](docs/HANDOFF_studio_edge_loop_round1_2026-12-29.md). **Round 2 on D17: DONE, audited (PASS), no finalist (E-488).** Following the day's move with the evaluation and small trades stands on the line of the bar for luck: undecided, not proven. Only days nobody has looked at can settle it. **Round 3, who trades next and how soon: DONE, audited, no finalist (E-489):** both versions that seemed to pass hung on the draw. **Round 4, later entries for the short trades: RUNNING, the last round about timing.** The operator asked for the update on 2026-12-30, which ends the rounds without a stop (E-487), and wants features that decide the **direction**: real strategies with a reason in the market. **Round 5: the research is under way** (breakouts, mean reversion, averages and trend, price levels, forced flows, a wide survey: `research/edge_loop/notes/strategies_*.md`); done 2026-12-30. The operator's yes of the same day: test, and a **wide** list of strategies, not a handful. Now: the full list is written and reviewed, then built and run on 2020 and 2021. prop-fastlane branches `edge-round2`, `edge-round3` and `edge-round4`, `research/edge_loop/STATE.md`.
- **The edge loop, round 5, real strategies for long or short: DONE, rebuilt, audited (2026-12-30, E-490).** 86 strategies on 2020 and 2021; one passed, following the day's move when the night agrees. On its one check on 2022 and 2023 it was ahead in both years but far smaller, so it did **not pass**; the coin stays. Rounds 2 and 3: no finalist (E-488, E-489). Round 4, later entries for the short trades: rebuilt and audited; the operator declined it, the last entry stays 14:45 (E-493).
- **The new direction of the edge search (the operator, 2026-12-30, E-491).** No more hunting for a direction by itself on NQ 2020-2023. Clues for speed and for trend or chop, judged with the locked brackets and the five accounts. Small clues in two steps: first alone on long free history with stops and targets as a share of the price, then in the Lucid test; a paper log of new days beside. **The plan is approved (E-493): [`docs/PLAN_two_step_clue_test.md`](docs/PLAN_two_step_clue_test.md).** **DONE and audited (E-495, E-496).** On 2010 to 2019 four rules that follow the move held, and two of them would pay in the Lucid test if that strength is true. None passed a check on fresh data, so **no direction rule is proven and the coin stays**. More searching on the same years cannot prove one. The paper log for new days is ready: [`paper-log.html`](paper-log.html). prop-fastlane branch `two-step`.
- **Lucid on ten more years: DONE, recalculated and audited (2026-12-31, E-497).** D17 earns in every start year of 2010 to 2018, less when the market is calm. No other design is shown to beat it on money, and no chart rule says whose turn it is. Two things wait for the operator: a **low-bankroll mix** that needs a little over half of D17's bankroll (a near miss of its own bar, and only at the lower price of the account with Lucid's daily loss limit; since E-498 with its own stops, so that it no longer matters how that limit works unless a stop slips far), and **small trades first** as D17's daily order. prop-fastlane branch `two-step`, `research/long_lucid/`.
- **Start with the low-bankroll mix, then go over to D17: DONE, audited (PASS with notes)** (the operator's yes, 2026-12-31; E-499). An account keeps the design it was bought for; once a payout has arrived and the cash of all accounts together reaches 4,500 dollars, new accounts are D17's. It keeps the small bankroll and wins back part of the money. It needs accounts with and without the daily limit side by side, which Lucid has not confirmed. prop-fastlane branch `two-step`, `research/long_lucid/LONG_14.md`.
- **The standard Lucid test on 2020 to 2023: DONE, audited (PASS with notes); handed to the Studio, [`docs/HANDOFF_studio_lucid_switch_2026-12-31.md`](docs/HANDOFF_studio_lucid_switch_2026-12-31.md)** (the operator's yes, 2026-12-31; E-500). Put forward as the low-bankroll design beside D17: start with the mix, then buy D17's accounts. The mix alone also stands beside D17; small trades first is not taken. prop-fastlane branch `two-step`, `research/lowbank_v1/`.
- **Hedging between two firms, a calculation only: DONE, audited (PASS with notes)** (the operator's order, 2026-12-31; E-501). The gain comes from placing more trades, not from the opposite side; the pass rate does not move. Both firms forbid it: it enters no sheet, no design and no comparison. prop-fastlane branch `hedge`, `research/hedge_study/`.
- **Take Profit Trader, steps 2 to 4: DONE, audited (PASS); not yet in the Studio** (2027-01-01, E-502). It earns money at the rules held here, but one of them, known only from third parties, decides whether it works at all: nobody buys there before it is read on the firm's page (item 5 below). prop-fastlane branch `firms-run`, `results/study_tpt_eod_50k_20261231_231141_d0cc5e0/`, `READ_FIRST.md` first.
- **Tradeify, steps 2 to 4: CODING** (since 2027-01-01, the test is running). Then Apex.
- **Lucid's other accounts: QUEUED** (the operator, 2026-12-31). They supply the rules and prices; each account type then goes through the plan page from step 1.
- **The order of work from 2026-12-31** (the operator: go on alone along the plan page): the switch test, the standard Lucid test on 2020 to 2023 with one page in the Studio, the hedging calculation, then Take Profit Trader, Tradeify and Apex (steps 2 to 4), Lucid's other accounts as soon as their rules are here, the comparison of all firms, and several firms with one bankroll. Stops: a payment, the sealed years, a deletion, a change of D17.
- **The other firms, one at a time** (the operator's order, 2026-12-27)**: PARKED (2026-12-28), results kept.** Topstep is done and audited (E-475): the figures hold, but its design runs against Topstep's rule on account stacking (item 3 below). TradeDay FastPass and DayTraders are done: the first runs were blocked (E-476), the redos are audited and cleared (E-477). TradeDay earns money at its sale price only; DayTraders is weak. MFFU Rapid's first run was blocked for asking a payout too early; its redo is audited and cleared (E-478), and leans on the sale price and on not being called to live at the tenth payout. All four are in the Studio, with their warnings above the figures; every figure and every simulated user was compared with the result files and is the same (2026-12-28). Hand-overs: `docs/HANDOFF_studio_mffu_2026-12-28.md`, `docs/HANDOFF_studio_topstep_2026-12-27.md`, `docs/HANDOFF_studio_tradeday_2026-12-27.md`, `docs/HANDOFF_studio_daytraders_2026-12-27.md`.

## Waiting on the operator

1. **Lucid:** the design is settled, D17 (E-480, E-486). 2025 stays sealed; older prices are used with stops and targets as a share of the price, since fixed ones do not carry over (the operator, 2026-12-30), and the direction rule of round 5 (E-490) stays unproven. D17 is also the base of the new edge search, the fast design a reference only (E-492). The last entry stays 14:45 (E-493). The edge search on the data at hand is done (E-495, E-496). **Waiting on the operator:** whether "start with the low-bankroll mix, then D17" becomes a second approved design, for a start with less money (E-500; asked once its Studio page is ready); whether they keep the paper log, and whether a rule may give the side in place of the coin although it is unproven. Still open: the question to Lucid, whether a fifth payout closes the other accounts; later the coin or the signal model. The other firms' designs stay in the Studio; no pick is asked for them while they are parked. (Their yes to the import button and to loading was typed in the Studio chat, 2026-12-27.)
2. Read the third-party rules on the firms' own pages before buying an account: Take Profit Trader, Tradeify and Apex lean on
   them most. Results for those firms are provisional until then. Lucid Flex, confirmed by the operator on 2026-12-25: no best-day
   limit once funded, 5 days of at least $150, and the loss limit fixed at $50,100 after a payout. For the low-bankroll mix (E-497): what an account with the optional daily loss limit costs now, new and as a reset, and whether reaching that limit only closes the day and never the account. The version with its own stops (E-498) holds either way unless a stop slips far; the price decides whether the mix is worth it. Still open there: whether the limit also stops
   at $50,100 once a day closes above $52,100 (the last design leans on it), whether a fifth payout, or a move to a live account, closes the other accounts, running evaluations too, and
   whether new ones may be bought after it, and whether winning
   days keep counting while a payout is not asked for (it matters only for designs that wait for a larger payout).
3. **Topstep, before any account is bought there** (its own pages, read 2026-12-27). It forbids "account stacking": losing one account, going on to the next, and running high-risk attempts until a
   large win comes. It names no number, and it can close accounts or refuse a payout. Taking accounts in turn with large trades can be read that way, and every design of the test that earns real money does it, so Topstep's result is only a calculation until they
   decide, best after asking Topstep. A move to a live account, at its choice, also closes every funded account.
4. **Topstep's terms forbid automated reading of its site.** The reader found this after saving about 40 pages, and stopped. No chat or worker reads that site by software again; a person reads it in a browser.
5. **Questions for the firms, before any account is bought there.** TradeDay: how long is the review after a lost funded account, how many accounts may be bought and lost, does the sale go on after 1 January (without it the design loses money). DayTraders: how
   many evaluations a day are too many, does reaching the daily limit again and again count against the user, how long does a payout take, does the code for the lower price of several accounts work.
   TradeDay too: when does it move a user to a live account before the fifth payout request, and may an account be left after its fourth payout. DayTraders too: is a plan that trades a little larger after some losses a martingale to them. MFFU: how often does it call a user to live
   at the tenth payout, how many evaluations may be bought and lost in a month, is going from about one mini to three "substantially larger", may the other accounts trade while a payout is pending, does the sale price hold all year.
   **Take Profit Trader, first of all:** on the EOD plan, does a funded account's loss limit follow only the day's closing balance, or the open profit too? Then: what its rules on sustainable trading and on structuring accounts forbid, and how many evaluations may be bought in a month; when an
   account is moved to PRO+ and what happens to the others; whether the code gives the lower price on every purchase with no fee for a funded account; whether the daily limit ends the day or the account; whether a payout can be refused. In full: `READ_FIRST.md` of its run (E-502).
6. At stage 6, not before: opening the sealed years, and a payment for data after 2026-07-16 if one is ever wanted.

## Foundations: in use, never break these

| What | Where |
|---|---|
| The trusted engine and its identities, path for path | `vendor/stage2/` (read-only, E-002); `identity/` |
| The sealed-data reader and its ledger; results with manifests; clean runs; the licence guard | `extended/reader.py`, `results/read_ledger.jsonl`, `scripts/run_clean.py` |
| Firm rules and their sources | `vendor/stage2/config/rules.yaml`, `config/rules_extended.yaml`; prop-fastlane `firms/` |
| News, FOMC and early-close calendars | `config/calendar_*` (prop-fastlane reads them) |
| Measures; Topstep's 2020-2023 baselines | `docs/MEASURES.md`; `results/w42_r2_values.csv` (E-393, E-397) |
| The feature library, for signals later | `extended/features.py`, `triggers.py`, `components.py` |

## Paused or set aside

The combined survey, the state solve and the trigger families (E-453, E-458) stay as they are, for the signals step in
stage 6. The full list with reasons is in the archived board.
