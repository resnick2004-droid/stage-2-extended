# Handoff: the edge loop on Lucid (2026-12-28)

For a new Claude chat. It runs one full round of research, testing and refining for an entry or execution edge on the Lucid brackets, puts every trade in
the Studio, and stops for the operator's review. After their OK it goes on by itself, round after round.

## 1. Goal and permission

**Goal.** Find an entry or execution method that makes the locked Lucid design earn more than the same design with a coin, and that is still ahead on days it
was not built on.

**The operator's words, 2026-12-28** (in full in `docs/OPERATOR_COMMENTS.md`):
- "you keep defaulting to 'give up' instead f refine and rework [...] I get your worry for overfitting which I agree"
- "Complete this loop once and have all the trades mapped out on the campaign studio for me to view and make sure there are no trading or testing errors, from
  there if the results look good I wnt this to just be an automous workflow of constant research, testing, optimizing"

**What that allows**
- All of round 1, with ONE check on 2022 and 2023 at its end. It lifts the stop on Lucid rounds in E-474. Do not ask again.
- On 2020 and 2021, refine and rework as often as needed. The "one run, one redo" rule of `CLAUDE.md` holds for the check, the second calculation and the
  audit, not for building.
- Round 2 and later: only after the operator has reviewed round 1 and said yes.

**What it does not allow**
- No payment, no data purchase, no bar from 2024-01-02 on, nothing deleted or moved.
- No automated or API order entry. Every method must be one a person can place by hand.
- No change to a stop, target, size or account rule. The brackets are locked. Only when, how and on which side to enter may change.
- No opening-range breakouts (closed for good, D-255).
- No reading of the sites named in `CLAUDE.md`, nor of topstep.com. Read any other site's terms on automated reading first.

## 2. Read first

1. `CLAUDE.md`, `ROADMAP.md`, and memory: `refine-not-give-up`, `features-step`, `operator-rules`, `current-state`.
2. `docs/FEATURE_RULES_lucid_2026-12-26.md`: what a signal is and how it places a trade.
3. prop-fastlane `master`: `research/REPORT_lucid_signals_v1_2026-12-26.md` and `research/REPORT_structural_signals_v1_2026-12-26.md`, with their audits.
4. `docs/research/structural_models_2026-12-26.md` and `docs/research/structural_models_2_2026-12-27.md`: what was searched and why ideas were left out. Bring an idea back
   only with a new reason, written down.
5. The brackets: prop-fastlane worktree `lucid-finish-check`, `results/study_lucid_flex_50k_page_20261228_154245_26f38db/READ_FIRST.md` and `answer.md`.

**Where it stands.** The signals that came close share one thing: they go with the day's move. The best two leads are model N (a move from the open that is larger
than usual for the time of day) and `run_5_2|with`. Each version was tried once and never reworked. That is where round 1 begins.

## 3. The base every version is compared with

- **Design:** D17 of the result above, approved by the operator on 2026-12-28 (E-480) and locked. That result's own files still call D1 the approved design; D17 took its place. **Beside it:** D17 with evaluations closed after 120 minutes and small and catch-up trades after 60. The operator dislikes
  long evaluation trades. Run both; do not ask. The shorter limits become the design only on their word.
- **Real endings:** every trade ends as the market really ended it, for the coin and for each version. Never set a real-endings figure beside a fair-odds figure
  without saying so. D17 has no real-endings figure yet: make it first.
- **Same moments:** the coin is judged at the same entry times as the version. Otherwise a better time of day looks like a better side.

## 4. Round 1, step by step

Keep a state file, `research/edge_loop/STATE.md` in the new worktree: the open step, its finish line, what is done, what is next. Read it first and update it last on
every wake-up, so a closed chat or a power loss costs nothing.

**Step 0. Set up.**
- New worktree `%LOCALAPPDATA%\prop-fastlane-wt\edge-loop`, new branch `edge-loop`: prop-fastlane `master` (the signal code) joined with branch
  `lucid-finish-check` (D17). A trial join on 2026-12-28 had no conflicts.
- Prove that nothing changed: every stored answer comes back exactly, D17 and model N included.
- `fastlane/signals.py` was written before D17's options. Check that it handles the catch-up target by need, the oil-report days and the 60-minute news pause.
  With signals off and the same coin it must equal the normal engine, trade for trade.

**Step 1. Research: how professionals test, and how they avoid fooling themselves.** A team of agents, one topic each, on primary sources (papers, regulators,
exchanges, textbooks):

| Topic | It must answer |
|---|---|
| Testing many ideas | How to correct for the number of tries: White's reality check, Hansen's SPA test, deflated Sharpe ratio, probability of backtest overfitting, Harvey and Liu |
| Splitting the data | Walk-forward, purged and embargoed splits, combinatorial splits: which suits two building years and trades of minutes to hours |
| Choosing settings | How to pick which settings to try and how many values; flat areas against lucky peaks; removing one part at a time |
| Execution | How limit orders fill, why the filled ones are often the worse trades, how to model that honestly on one-minute bars |
| Evidence on this market | Intraday momentum, pullbacks and time of day in index futures, with costs |
| How firms run it | Model review, reasons to retire a model, tracking on paper, learning from a failed model |

Then one skeptic reads all of it and strikes out what does not fit our data or cannot be checked. Output: `research/edge_loop/STANDARDS.md`, at most three pages. Each rule has
its source, how we apply it, and the check in the code that enforces it. Papers with results after 2023 on this market: write down that they were seen; use none of their figures.

**Step 2. The test map,** `research/edge_loop/ROUND1.md`, written before any outcome is read. For each item below: why it should work, the exact rule, the few values
to try and why those, what would prove it wrong, and what it builds on. The research may add at most two new ideas. It may also change or drop an item, with the reason.

| Layer | What is tested | Builds on |
|---|---|---|
| 0. Base | D17 and D17 with the shorter limits, a coin, real endings | |
| 1. Execution | A limit order at the price, or a little better; if it is not filled in time, enter at market or skip | 0 |
| 2. Side | Model N reworked: how large a move counts, earlier hours, more of the day covered | 0 |
| 3. Agreement | Model N with the other near misses, equal votes, no fitted weights | 2 |
| 4. Timing | With a side known, wait for a small pullback before entering | 2 or 3 |
| 5. When not to trade | Hours or slow days on which the trade does badly or gets stuck | the best so far |

How they build on each other:
- Test each layer alone on the base first, then add it to the stack in this order.
- A layer stays only if the stack is better with it, and worse when it alone is taken out again.
- One change at a time. Each version has a number, a parent and a one-line reason in the ledger.
- Layer 5 leaves accounts idle, which the operator dislikes. Keep it only if it clearly improves the win rate or the money, and show the empty days.

**Step 3. One plan review** (agent `red-team`) of the standards and the map. A blocking finding gets one fix check.

**Step 4. Build and refine on 2020 and 2021.** The rules in section 5 apply. When something fails, write down why it failed and what the next version changes. End the step when two
reworks in a row of every layer bring nothing, or when the best stack is stable. Freeze at most three finalists by file hash.

**Step 5. The one check on 2022 and 2023.** The rule is written and pinned before the read. Average the years inside the test, never pool them. Read only what the rule needs.

**Step 6. A separate calculation and one audit** (agent `auditor`): figures, rule, tries counted, no look-ahead, fills, leftover luck.

**Step 7. The Studio** (section 6). Then stop and tell the operator.

## 5. Rules against overfitting

The research may make these stricter, never looser.

1. **Build on 2020 and 2021 only.** 2022 and 2023 are read once a round, for frozen finalists. They have been read before, so a pass is good evidence, not proof. Say so.
2. **Both years, and most quarters.** A version that is ahead because of one year or a few days is out. The largest five days may not carry it.
3. **Flat, not a peak.** The neighbouring settings must work nearly as well.
4. **A reason first.** The cause is written before the test. No idea enters because its number looked good.
5. **Few values.** At most three values a setting, at most two settings a version.
6. **Count every try,** the failed ones and those of the earlier studies too. The bar rises with the count.
7. **Test the tester.** Run the whole process, search included, on signals without any edge. It may find a false edge in at most 1 case in 20.
8. **Fresh coins** for the figures shown, never those that picked the winner.
9. **The check wears out.** Over all rounds together the chance of one false pass stays at most 5 in 100, so each new round gets a smaller share. Fix the shares in round 1.
10. **Never build on the check.** After a failed check only pass or fail and the size by year may be used. No version is made to fit those two years.
11. **Say what cannot be seen.** Before each test, write the smallest edge it would find 8 times in 10.

**Execution must be honest**
- Read signals only from bars that have closed. Try entry delays of 5, 3 and 2 minutes from the start.
- A limit order counts as filled only when price trades at least one tick through it. If the same minute could hold the fill and the stop, take the worse case.
- Count missed trades, and what they would have earned.
- All costs, the news pauses, the oil-report rule, the contract limits, one trade per account a day and one position at a time stay as they are.
- At least 90% of trades finish within 2 hours, each year. The operator set this line.

**What counts as better:** more money in the five accounts after 12 months than the coin at the same moments, by more than luck, with no measure of `CLAUDE.md` clearly worse. Report the
extra wins in 100, the unlucky year, the worst start date, the bankroll needed, and the share of account days without a trade with its causes.

## 6. The Studio: every trade, for the operator to check

The operator reviews by eye and wants to find trading or testing errors. Hand over to the chat "Lucid retest designs, prop-fastlane pin" with a page like
`docs/HANDOFF_studio_lucid_finish_2026-12-28.md`. Tell that chat at the start of the round what it will need, so that a change on its side does not hold up the end.

**Show:** the base with its coin, the same base with the shorter limits, and the best version. Show the best version even if it failed the check, and say so in its name.

**For each of three users (unlucky, typical, lucky), every trade of the year:** date, account, kind of trade, what the signal saw and when, coin or signal, order type, entry,
stop, target, contracts, exit time, why it ended, and the result after costs. Endings are real, so each trade can be drawn on the real bars.

**Before the hand-over, a separate script checks every trade of every user.** One failure blocks the hand-over:
- the signal's bar had closed before the entry; the delay is right
- the entry is inside the allowed hours, outside the news pause, and closed by its limit
- stop, target and contracts equal the sheet; the account's own limits hold
- entry and exit are at prices the bars really reached, in the right order; the result recomputes to the cent
- one position at a time, one trade per account a day, no two accounts on opposite sides
- every payout, lost account and empty day has its cause

Then an agent that did not build it looks at 30 random trades and the 10 largest wins and losses on the bars. After loading, compare every figure and user in the Studio with
the result files and look at the screens yourself. Never copy, commit or screenshot licensed prices into a repository or OneDrive.

**The message to the operator:** short and plain. A link to each run, what was tried, what worked, what failed and why, what to look at first, and what round 2 would do. End with one question: may the loop
now run by itself?

## 7. After their yes: the standing loop

Each round: **learn** (why did the last round end as it did; search for what is new) → **map** (rework near misses first, then at most two new ideas) → **review → build → check once → second
calculation and audit → Studio → a half-page summary → next round.** No question between rounds.

- A failed round leads to the next version. "No edge yet" is an honest result, never a reason to end the loop.
- If three rounds in a row bring nothing, change the kind of idea, not the bar.
- A version that passes is offered to the operator beside the approved design. They pick; the loop goes on.
- New days are the only data nobody has fitted to. NQ bars from 2026-07-17 on would be a purchase, so make a one-page paper log of the best version for the operator to fill in by hand while they trade
  a demo account. That is their choice, not a condition.

**Stop and ask only for:** a payment, the locked years, deleting something, a run over 48 hours, a build blocked twice in review, or a fault in the approved design itself.

## 8. Working rules

- One heavy run at a time under `run.lock` (skill `run-lock`), started detached and hidden. Watch the exact process.
- Split checks into parts that run at the same time. Keep own check scripts to about a minute.
- prop-fastlane is local only: never push it. Its main folder holds other chats' unsaved files: never overwrite them. Warn the Studio chat before a commit to its `master`.
- The Vault is public: no licensed prices, no private details, no typed result figures. Log the operator's words before replying. A finished step updates `ROADMAP.md` in the same commit.
- Never `--no-verify`. A failed check is diagnosed, never repeated until it passes.
- Between the start and the review: no progress messages, unless something blocks.

## 9. Round 1 is done when

1. `STANDARDS.md`, `ROUND1.md` and the ledger of every version tried are committed on branch `edge-loop`.
2. The tester was run on signals without an edge and stayed within its limit.
3. The finalists were checked once on 2022 and 2023; the separate calculation agrees; the audit passed.
4. The trade checker found no fault in any trade, and the trades are open in the Studio.
5. The decision row, `ROADMAP.md`, `PROGRESS.md` and memory are up to date, and the operator has the message of section 6.
