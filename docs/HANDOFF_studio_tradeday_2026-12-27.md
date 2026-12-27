# For the Campaign Studio chat: show one TradeDay design (2026-12-27)

**Put this first on the run, above every figure:** "Needs the sale price all year. At the list price this design loses money. TradeDay looks at
every lost funded account before it sells another, and can move a user to a live account early; the test counts neither. Read the warnings
before the figures."

**Goal.** The operator looks at ONE TradeDay FastPass design, D1 of the repaired sizing and bracket test, with 5 accounts. The coin picks every side.

**Permission.** The Studio chat asks the operator itself before it builds or loads. This page is not that yes.

**What to read.** prop-fastlane, branch `firms-run` (local only), `results/study_tradeday_fastpass_eod_50k_sale_four_20261227_183408_c36477b/`:
- `READ_FIRST.md`, then `answer.md`: the bracket sheet and the first lines. The first page adds one line to the sheet: show it with the sheet.
- `result.json`: the row with id D1 is to be matched exactly before anything is shown.
- The audit: `results/AUDIT_tradeday_fastpass_eod_50k_sale_four_20261227_183408_c36477b.md`.
- Three users' trades (unlucky, typical, lucky): under `%LOCALAPPDATA%/prop-fastlane-exports/`, the folder of this run with the tag `sized`. They
  hold licensed prices: read them in place, never copy or commit them.
- The counts of a year and the year at the list price: `%LOCALAPPDATA%/stage2-extended-runs/beside/`, the file with this run's name.

The first run, `study_tradeday_fastpass_eod_50k_sale_20261227_125714_654a79d`, was blocked by its audit. Never show it.

**Say on the run.**
- The warning above and the numbered warnings of `READ_FIRST.md`.
- The year at the list price beside the year at the sale price, from the counts file.
- Each account is left after its fourth payout. The user never asks for a fifth.
- Wins and losses are drawn at fair odds. The year with every trade ending as it really did is in `answer.md`.
- Leave out of D1's words: "If only a trading day is missing, 1 micro for 5 points". The firm forbids it and the test did not use it.
- The unconfirmed rules, from `answer.md`.

**Done when.**
1. D1 on the screen equals `result.json`, and the older designs still match exactly.
2. The label says "TradeDay, sale price only".
3. The live screens have been looked at, and the chat "Lucid features study" is told; it checks the numbers and tells the operator.
