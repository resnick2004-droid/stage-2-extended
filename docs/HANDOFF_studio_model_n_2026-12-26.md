# For the Campaign Studio chat: show one Lucid design with an entry signal, "Lucid final, with model N's side" (2026-12-26)

**Goal.** The operator looks at ONE design beside the approved one. It is the approved Lucid design (D4 of the last test) with one change: where
model N has a signal, it picks the side instead of the coin. Stops, targets, sizes, entry times, accounts and payouts are the same.

**Permission.** This needs a new market path and new wording in the Studio. The Studio chat asks the operator itself before it builds. This page is
not that yes.

**The pin.** prop-fastlane `master` at 183e84f (local only, never pushed, never rebased). It crosses changes in the engine files since ae84e3a, so the
parity suite on every older design comes first. Make a new checkout beside the old ones; leave the old ones, their manifests and runs as they are.

**What to read.** prop-fastlane `results/signal_lucid_flex_50k_page_20261226_215403_ffc2502/`:
- `result.json`, key `design`: the row. `spec` is D4's own. `signal` names the way for each leg, the sides' file, the outcome table and a hash for
  each. `fastlane.signals.from_row(ctx, sp, row, start, folder, trade_log=, log_users=)` builds the market from it and refuses any other file.
- `replay`: seed, coin streams, every start day. `stats` are to be matched exactly before anything is shown. `gate` has your form (`gate_cells()`).
- `coin`: the approved design with its coin on the same days, entries and coins, at real ends. **This is the comparison to show.**
- `later_years`: 2022 and 2023 alone. `luck`: the reshuffled histories. `words`, `headline`: the texts to show.
- `sides.npz`: the sides, with their days and marks. No price in it.
- Three users' trades (unlucky, typical, lucky): `%LOCALAPPDATA%/prop-fastlane-exports/20261226_215403_ffc2502_lucid_flex_50k_page_model_n/`. They hold licensed prices: read them in
  place, never copy or commit them.

**The market.** `SignalMarket` now has `trade_log`, `log_users`, `days`, `years`, `kinds` and `gate_cells()`. The log has BoxMarket's keys, your sizing
fields and `signal` (+1, -1, or 0 for the coin). `tests/test_signals.py` shows that it equals BoxMarket's log trade for trade when it is fed the same
coin, and that nothing changes with the log on or off. `gate()` keeps its old form, because the study's scripts read it.

**Answers to your questions.**
- The coin is still used where there is no signal, so the coin streams are real copies here, not identical ones. The figures use every start day with a
  full year ahead, times all the streams.
- Every trade ends as it really did. Nothing is drawn at fair odds. The approved design's page is at fair odds: never put the two side by side
  without saying so.
- Every leg follows the same rule. Entries stay on the quarter hours, from 09:30.

**Done when.**
1. The parity suite passes with none skipped, and the design and its coin equal `result.json`.
2. The label names model N everywhere, so that it cannot be taken for the approved design.
3. No text on this run says "coin flip" alone, "fair odds" or "zero edge". Each trade shows whether N or the coin picked its side.
4. The live screens have been looked at, and this chat is told; it tells the operator.

**Say on the run.**
- 2022 and 2023 beside the four years. "N earns more than the coin" holds for the four years only; for 2022 and 2023 it is "ahead, not proven".
- 2021 carries most of the gain; the fairer, smaller size is in `words`.
- The same years were used to test N, five ways of using it were tried, and many signals before it.
- It is one more way of following the day's move. That it beats simply following the move is not shown.
- It is a little worse on some worst start dates.
- A page seen in the search showed this rule on this market after 2023. No figure was used.
- Everything the approved design's run says about Lucid's rules is true here too, with the unconfirmed ones.

The audits are prop-fastlane `research/AUDIT_structural_accounts_v1_2026-12-26.md` (PASS, six minor findings) and
`research/AUDIT_structural_signals_v1_2026-12-26.md` (PASS with caveats, five minor findings). The plain report is
`research/REPORT_structural_signals_v1_2026-12-26.md`.
