# The locked Lucid brackets, for the features step (2026-12-26)

For the chat that builds and tests the entry signals. The operator approved these figures on 2026-12-26, subject to one final audit
(`docs/OPERATOR_COMMENTS.md`). They are design D4 of prop-fastlane `results/study_lucid_flex_50k_page_20261225_232419_7d9bd06/`
(E-470; "Lucid final: the last payout waits" in the Studio). A signal may choose when a trade is taken and on which side. It never changes a
stop, a target or a size.

## The brackets

Points are NQ points. 1 mini is $20 a point, 1 micro $2 a point; 10 micros are one mini.

| Which trade | When | Contracts | Stop | Target | Closed by hand |
|---|---|---|---|---|---|
| **Evaluation** | every evaluation trade | 2 minis + 6 micros | 40 | 23.5, or less when less is enough (below) | at the day's close, or 2 minutes before scheduled news if that is sooner |
| **Funded, big** | the account starts the day less than $1,000 ahead | 2 minis | 50 | 125 | at the day's close, or 2 minutes before scheduled news if that is sooner |
| **Funded, small** | the account starts the day $1,000 or more ahead | 6 micros | 60 | 15 | 2 hours after entry |
| **Funded, catch-up** | as small, but five winning days ($150 or more after costs) are done since the last payout, and the balance is not above what the last payout left | 2 minis | 60 | 15 | 2 hours after entry |

- **"Ahead"** is the balance over the $50,000 start, at the start of the day. A payout can take an account back under $1,000; the big trade then
  comes back.
- **The day's close** is 16:45 New York, or 5 minutes before the exchange's close on a short day.
- **The evaluation's target.** The smallest target, in half points from 5 to 23.5, whose win after costs covers what is missing: $3,000, or the
  best day divided by 40 % if that is more, less what the account has made. If even 23.5 does not cover it, 23.5. So a new account uses 23.5,
  then 23.5 again, then 12 if its only two trades were full wins. After any other day, work it out again.
- **Code the test exactly like that.** Only when placing orders by hand, and only when that target is under 23.5, put it half a point further
  (12.5 instead of 12): if each of the three wins loses one tick, 12 points leaves the account just short.
- **The account's loss limit can end a trade before its stop, and the account with it.** Big trade: always, at about 50 points or sooner.
  Evaluation: most lost trades, at about 38 points on a new account. Catch-up: often. Small: never. A test must end the trade there, not at
  the stop.
- **Never fewer than 6 micros or less than 13 points on the small trade:** the win would no longer be a $150 winning day.

## The rules around them

- Five accounts. One trade per account a day, one position at a time over all accounts. No two accounts hold opposite sides.
- The accounts take turns, and the first turn moves on by one account each day.
- Entries are on the quarter hours from 09:30 New York; the next account enters at the first allowed quarter hour after the last trade has
  closed. The last entry is two hours before the day's close (14:45 on a normal day).
- No entry from two hours before a scheduled release until more than 30 minutes after it, and none on a day whose release has no known time. So
  the first entry is at 09:30 on about 6 days in 10; on most others it is 10:45 or 11:15. The list of releases and short days is the one
  the tested design used: `load_calendar` in prop-fastlane `scripts/lucid_brackets.py`.
- A payout is asked for at the end of the first day on which the account has five winning days since its last payout, is above what that payout
  left, and is at least $1,000 ahead. It is half of what the account is ahead, at most $2,000; the user gets 90 %. The account then stands
  aside for two trading days.
- An account's fifth payout is not asked for while another funded account is running (the exact words are in the plan,
  `research/DECL_lucid_last_v1_2026-12-25.md`).
- No daily loss limit option.
- The rules file is `firms/lucid_flex_50k_page.yaml`.

## What the features step must watch

1. **The 2-hour rule has almost no room.** With the coin at 09:30 the design keeps it by a hair, and starting at 09:45 breaks it. Waiting for a
   signal, or five minutes after it, moves entries later. Measure the share of trades that finish within 2 hours before anything else. The
   rule is at least 90 % in each year, evaluation and funded apart. The small trades always finish in time, because the clock closes
   them, and they carry the big ones, so fewer small trades is enough to break it.
2. **Compare like with like.** The coin must enter at the same moments as the signal. A signal compared with the 09:30 coin mixes the side with
   the time of day.
3. **The three brackets answer to different things.** In the tested design the coin's big trade reaches its target about one time in six, the
   small trade about three times in four, and the evaluation about six times in ten. A signal that helps one can hurt the other: show each
   apart.
4. **Lucid's rules here are not all confirmed by the operator.** The two this design leans on: that the loss limit stops at $50,100 once a day closes above $52,100, and
   that a fifth payout closes the other accounts. The 4-mini limit in the evaluation and the 16:45 close are accepted for modelling only. The others are
   under `unconfirmed` in the study's `result.json`.
5. **Judge on the real path.** The study's figures come from wins and losses drawn at fair odds. A signal can only be judged on what the price
   really did, so the coin beside it must be too. The study holds that version of the coin as well (`real_ends` in the `last` block).
6. **The delay.** The 2-hour clock, the stop and the target all start at the fill, after the delay. The last entry time and the news rule apply
   to the entry, not to the signal. The study's tables hold quarter-hour entries only, so any other minute needs new ones. Fix before the test
   what an account does on a day without a signal.
7. **Costs in the test.** $3.50 a mini and $1 a micro, in and out. The entry fills one tick worse, a stop two ticks worse, a close by the clock
   one tick worse, and a target only counts when the price goes one tick past it.

The sheet's own audit, with its figures: prop-fastlane `results/AUDIT_lucid_bracket_sheet_2026-12-26.md`.
