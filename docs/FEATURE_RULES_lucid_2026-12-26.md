# The feature rules, Lucid (2026-12-26)

For the chat that tests entry signals on LucidFlex 50K. **The brackets and account rules are in
[`HANDOFF_features_lucid_brackets_2026-12-26.md`](HANDOFF_features_lucid_brackets_2026-12-26.md)** (approved by the operator, audited) and are not
repeated here: where the two differ, that sheet wins. This file says what a signal is, how it places a trade, and how it is judged.
The operator's words behind it: `docs/OPERATOR_COMMENTS.md`, 2026-12-26. Status: the study was run and audited on 2026-12-26 (E-472); no signal passed.

**Changed while the study was planned, before any signal was read:** entries at 5, 3 and 2 minutes were all tried from the start, on the operator's word (section 1.4 below said 5 only); signals under a market condition and
one vote of all signals, called "later" below, were two more rounds of the same study, each counted as a try. **For a next study:** average the years inside the test. Pooling a falling and a rising year paid signals that
go with the market a little too much. The answer and its limits: prop-fastlane `research/REPORT_lucid_signals_v1_2026-12-26.md`.

**The question:** does any signal make the locked Lucid design earn more than a coin does at the same moments?

Origin of each limit: **[op]** the operator, **[firm]** Lucid, **[own]** our own safeguard.

## 1. What a signal may do

1. It says **when** a trade may be taken and **on which side**. It never changes a stop, a target, a size or an account rule. [op]
2. It reads only one-minute NQ bars that have closed. It is read at each five-minute close. Every threshold is scaled to recent movement or volume at
   the same time of day, never raw points or contracts (skill `feature-rules`).
3. It is an event: it fires when its condition becomes true, and can fire again once the condition has been false.
   A rule that is always long or short (momentum's sign, for example) is read on the quarter hours.
4. **The entry is exactly 5 minutes after the signal's close.** 3 and 2 minutes are tried only later, on a signal that passed everything. [op]
5. The entry, not the signal, must obey the sheet's entry window and news rule. A signal that would enter while a trade is open, or in a
   closed window, is skipped and counted.
6. Following a signal and going against it are one two-sided test. The side is fixed on the choosing years.

## 2. Two ways to use a signal

Both are tested, and both are counted as tries.

| Way | Entry time | Side | No signal |
|---|---|---|---|
| **Side only** | the approved design's own quarter hours, unchanged | the latest signal that is 5 to 30 minutes old at the entry | the coin picks the side |
| **Wait for it** | 5 minutes after the signal | the signal's | the account does not trade that day |

- *Side only* exists because the 2-hour rule has almost no room: it leaves the entry times alone. The 30 minutes is [own].
- A signal is used only on the brackets where it passed (section 5). An account on another bracket trades as approved: coin, first allowed
  quarter hour. The turn order is the sheet's; an account that is waiting does not hold up one that is not.

## 3. The library: broad, old and new under the same rules

The operator (2026-12-26): a broad library through strict guardrails, never a small hand-picked list. No old test used these brackets, so an old
result decides nothing; it is only a source of ideas.

**Existing** (definitions in `vendor/stage2/propedge/research/`, `vendor/stage2/config/search_program*.yaml`, `extended/ts_sources.py`, `extended/triggers.py`)

| Group | Signals |
|---|---|
| A. Short breakouts and runs | breakouts of 1, 2, 3, 5, 10, 15, 30, 60, 90 minute bars; runs of bars: 1 and 3 minute x 4, 8; 5, 15, 30 minute x 2, 4, 8 |
| B. Bar shapes | inside bars and engulfing bars at 5, 15, 30, 60 minutes; outside bars and unusually large bars at 5, 15 |
| C. Direction so far | momentum over 1, 2, 3, 5, 10, 15, 30, 60, 120 minutes; position in the last 15 and 60 minutes; since the overnight open |
| D. Point and figure | catapults and triple tops or bottoms, five box sizes each |
| E. Levels, VWAP, volume | F-15's `pdhl`, `rl3`, `sweep`, `vwap`, `ext`, `vsurge` settings |

**New** (from `extended/features.py`; two or three settings on each axis, so each has a neighbour to compare with)

| Group | The idea |
|---|---|
| F. Stretched, then back | price unusually far from its last 30 or 60 minute average or from VWAP |
| G. Pullback in a trend | a clean move over 60 or 120 minutes, then a partial step back |
| H. Failed break | breaks a 15, 30 or 60 minute high or low, then closes back inside within 5 or 10 minutes |
| I. Quiet, then a break | an unusually narrow 15 or 30 minutes, then a close outside it |
| J. Volume against movement | unusual volume with a large move, and with almost none; a move on drying volume |
| K. Edge of the range | in the top or bottom tenth or fifth of the last hour or the day |
| L. Trend quality | how straight the last 30 or 60 minutes were, with their direction |
| M. Speeding up, slowing down | the last 5 minutes against the 30 before |
| N. Repeat visits to a level | VWAP, overnight and prior-day highs and lows, touched again after moving away: bounce and break |

**Left out:** opening-range breakouts (closed for good by the operator, D-255), and anything that fires about once a day (gaps, overnight opening ranges, the prior day's
direction). **Later, not in this study:** two signals together, a model that blends all measurements, bracket changes by market speed.

The study's plan writes every signal and setting out exactly, with its count, **before any profit is read. Nothing is added after that.**

## 4. The data

| Years | Use |
|---|---|
| 2020 and 2021 | choosing |
| 2022 and 2023 | checking: opened once, after the picks are frozen in a committed file |
| 2024 on | sealed, never read. The seal in prop-fastlane `fastlane/guard.py` and the reader here stay on |

Earlier projects have read 2020 to 2023, and Stage 2's groups A to D were also read on 2024 to mid-2026. So a pass is good evidence, not proof, and the report
says so for each signal.

## 5. The steps, in this order

**Step 1. Join the two halves, and prove it.**
- This repository makes a price-free table: day, minute, signal, side. prop-fastlane reads it. Off by default, and proven to change nothing while off.
- New trade tables for entries on every 5 minutes, both sides, all brackets, with the real ends. On the quarter hours they must equal the study's.
- With the coin as the "signal" on the quarter hours, the approved design's own real-ends result comes back exactly.
- Pure noise passes no more often than the stated rate. A planted edge is found. A signal that peeks one bar ahead is caught.
- **The smallest edge it can find**: plant edges of 1, 2, 3 and 5 points of win rate on each bracket. Report which are found 8 times in 10, and what each
  is worth a year in the Lucid accounts. If only edges larger than any earlier lead can be found, the report's first line says so.

**Step 2. Count, with no profit shown.** On 2020 and 2021, each year apart, a signal stays only if
- it fires at least 10 times on a typical day, over the whole trading day [op];
- at least 5 of those can be entered in the sheet's window, so each account can take one [op, 2026-10-20];
- there are at least 100 entries a year, at least 50 on each side [own];
- for *wait for it*: with coin sides, the accounts still make at least nine in ten of the approved design's trades [own], and at least 90 % of trades
  finish within 2 hours, evaluation and funded apart [op]. A signal that fails only this goes on as *side only*.

The count for London and Asia is reported, but no trade is taken there: the locked brackets do not finish in time.

**Step 3. Choose, on 2020 and 2021.** Every remaining signal, on each bracket apart (40 / 23.5; 50 / 125; 60 / 15 closed after 2 hours).
- **The measure:** the result on the signal's side less the average of both sides at the same entry, after costs, as a share of the stop. That is the
  coin at the same moments, exactly. Longs and shorts count equally, so a rising market is not read as skill.
- **The luck check:** one test over every signal and bracket together, at 5 %, by whole days in blocks of 21 (`a4_coin_atlas.maxstat_test`'s method).
- **Carried on:** at most 6 signal-and-bracket pairs, at most 2 from one group [own], the best by the measure over its noise, each ahead of the coin in
  2020 and in 2021, with its neighbouring settings ahead too. Following a short move is known already: a pick from another group is also shown
  against group A's best.
- The picks, sides and settings are frozen in a committed file.

**Step 4. Check once, on 2022 and 2023.** Nothing changes. A pair passes if it beats the coin at 5 %, corrected for the number carried, and is ahead in each year.

| Result | Name on the report |
|---|---|
| passes step 4 and the luck check of step 3 | **Passed** |
| passes step 4 only | **Promising**; never called proven |
| anything else | **Out**, with the reason |

**Step 5. The Lucid accounts.** Each *passed* or *promising* signal, in both ways, and one design with the best signal on each bracket.
- Real ends for the signal and for the coin. Beside each: the approved design with its coin, and the coin at the signal's own moments. The first gap is what the user
  gains; the second is what the side adds.
- A signal has one history, so fresh coins do not test it. Its luck is measured by redrawing whole blocks of 21 days, the same blocks for both.
- The money shown first is 2022 and 2023 alone; all four years stand beside, marked as partly used for choosing.
- The measures are `CLAUDE.md`'s. The 2-hour rule is judged as for the approved design. A share within its own noise of 90 % is shown as "too close to call".

**Step 6. Finish.** A separate calculation, one independent audit, then the Studio. The operator picks. Only then 3 and 2 minutes, on what they picked.

**If nothing passes,** the approved design with its coin stands, and the report says that plainly. No threshold is loosened and no signal added to get a pass.
One run, at most one redo, and a redo only for a fault.

## 6. Traps already met

- A signal's gain can be its schedule, not its side (D-557, D-558). Hence the coin at the same moments, twice.
- Far targets gain from drift. Hence longs and shorts counted equally.
- The newer signal tester sized its stop by market movement and only knew a target equal to the stop. Reuse its signals and entry rules, not its brackets.
- The evaluation's loss limit usually ends a losing trade before 40 points. Step 3 uses the plain bracket and shows 38 points beside; step 5 uses the
  account's real limit.
- A minute that reaches both the stop and the target is a loss.
- `family_stats`'s B2 statistic has a recorded weakness: do not use it. The final check's k is not spent here.

## 7. Settled, and still open

- **The big trade's target is 125 points** (the operator, 2026-12-26). The 120 version is not tested here.
- Lucid's unconfirmed rules stay as in the sheet, warning 4, and are named beside every result.
