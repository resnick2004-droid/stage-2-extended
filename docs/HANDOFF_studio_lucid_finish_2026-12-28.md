# For the Campaign Studio chat: show Lucid's finished test (2026-12-28)

**Goal.** The operator compares the approved Lucid design with two that have fewer days without a trade. All: 5 accounts, a coin picks the side.

**Permission.** The operator asked on 2026-12-28 to be told "when the new campaign is open to review again". Your own rule for loading an audited Lucid
design (their word of 2026-12-25) covers the load. Ask them yourself about any extra mark on the screen.

**What to read.** prop-fastlane (local only), worktree `lucid-finish-check`, `results/study_lucid_flex_50k_page_20261228_154245_26f38db/`:
- `READ_FIRST.md`, then `answer.md` (the three sheets), then `result.json`: rows D1, D5 and D17, to be matched exactly.
- The audit, pass with notes: `results/AUDIT_study_lucid_flex_50k_page_20261228_154245_26f38db.md`.
- Three users' trades of each design: `%LOCALAPPDATA%/prop-fastlane-exports/`, this run's folders with the tag `finish`. Licensed prices: read in place, never copy.
- Every account day without a trade, with its cause: the same place, `idle_days_20261228_154245_26f38db_D1_all.json.gz` and `..._D5_all.json.gz`.
  The keys are described inside, no prices. There is none for D17: show its share only.

**Names on the screen.** D1 "Lucid, approved design". D5 "Lucid, fewer empty days". D17 "Lucid, fewer empty days + catch-up by need". Role texts in
the file say "D4" and mean D1: do not show them. This folder's own D4 is another version: do not load it.

**Say on the runs.**
- D1: "Just under the 2-hour line on these trades (89.997% where 90% is asked)." Do not round it to 90%.
- D5: "The catch-up trade is unchanged: a payout can still be missed by a dollar."
- D17: "The catch-up trade aims for what is missing. Just over the 2-hour line."
- D5 and D17: "About $1,000 of the yearly gain over the approved design is safe to count." And: "Never 5 micros in place of 6 on the small trade."
- The table of causes from `READ_FIRST.md`. It is the only share of empty days to show; leave out `stats.idle_share`.
- Where the last payout is mentioned: whether it closes all funded accounts or only its own is not confirmed by Lucid.

**Words for the new settings.**
- `oil`: in a week with a holiday the oil report moves to a day and hour not fixed in advance. That day is now traded, from 11:45 New York on, so that a
  report at 10:30 or at 11:00 is over.
- `60`: no new trade in the 60 minutes before a scheduled release (120 before). The 30 minutes after it stay.
- `fix_need`: the catch-up trade's target is the smallest that covers what is missing after costs.
- `last_wait`: trading days counted from the first day the last payout could be asked for and is held back. None of the three uses it.

**Done when.**
1. D1, D5 and D17 on the screen equal `result.json`, and the older designs still match exactly.
2. D1's settings equal those of the approved run already in the Studio. Its figures differ a little, because its coin flips are new, and its notice says so.
3. The live screens have been looked at and the chat "Lucid features study" is told. It checks the numbers and tells the operator.
