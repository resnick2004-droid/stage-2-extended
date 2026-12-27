# For the Campaign Studio chat: show one Topstep design (2026-12-27)

**Put this first on the run, above every figure:** "A calculation only. This design uses up accounts one after another all year. Topstep's help
pages forbid that: 'Account Stacking. Repeatedly trading aggressively, hitting the Maximum Loss Limit (MLL) in one account, then switching to
another account and repeating.' Topstep can refuse a payout or close every account. The operator decides whether it is ever used."

**Goal.** The operator looks at ONE Topstep design, D1 of the sizing and bracket test, with 5 accounts. The coin picks every side.

**Permission.** The Studio chat asks the operator itself before it builds or loads. This page is not that yes.

**What to read.** prop-fastlane, branch `firms-run` (local only), `results/study_topstep_standard_50k_20261227_104354_c1e231c/`:
- `READ_FIRST.md`, then `answer.md`: the bracket sheet and the first lines.
- `result.json`: the row with id D1 is to be matched exactly before anything is shown.
- The audit: `results/AUDIT_topstep_standard_50k_20261227_104354_c1e231c.md` (the figures hold; its first finding is the warning above).
- Three users' trades (unlucky, typical, lucky): under `%LOCALAPPDATA%/prop-fastlane-exports/`, the folder of this run with the tag `sized`. They
  hold licensed prices: read them in place, never copy or commit them.
- The counts of a year beside the result: `%LOCALAPPDATA%/stage2-extended-runs/beside/beside_study_topstep_standard_50k_20261227_104354_c1e231c_D1.json`
  (accounts lost and bought, the most on one day, the smallest and largest trade).

**Say on the run.**
- The warning above, with the count of accounts lost in a year from the counts file.
- Wins and losses are drawn at fair odds. The year with every trade ending as it really did is in `answer.md`.
- The fee for each funded account is inside the total fees, although `answer.md` does not name it. Sales tax is not counted.
- Topstep can move a user to a live account when it chooses. That closes the funded accounts; the simulation goes on as if it never happens.
- The three lines `READ_FIRST.md` corrects or adds on the sheet: the early close, no trade near a price limit, and the day's close for every trade.
- The unconfirmed rules, from the list at the end of `answer.md`.

**Done when.**
1. D1 on the screen equals `result.json`, and the older designs still match exactly.
2. The label says "Topstep, calculation only", so that it cannot be taken for an approved design.
3. The live screens have been looked at, and the chat "Lucid features study" is told; it checks the numbers and tells the operator.
