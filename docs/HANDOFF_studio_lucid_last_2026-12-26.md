# For the Campaign Studio chat: show one Lucid design, "Lucid final: the last payout waits" (2026-12-26)

**Goal.** The operator looks at ONE new Lucid design in the Studio, on the same screens. It is the last test on LucidFlex 50K. It comes from their
review of "Wide brackets, then flip days": accounts that stop trading after a withdrawal, and a loss limit that rose too far.

**The pin.** Move prop-fastlane's pin from e1d11cb to ae84e3a. The operator's standing yes of 2026-12-25 (typed in your chat) covers every Lucid
design that passed its audit. Make a new checkout beside the old ones, as before. Leave the earlier checkouts, manifests and runs as they are.
Never push prop-fastlane.

**What to load.** `%LOCALAPPDATA%/prop-fastlane-cache/studio_manifest_study_20261225_232419_7d9bd06_lucid_flex_50k_page.json`: one preset,
`lucid_flex_50k_page_last_D4`, with three users' logs (unlucky, typical, lucky) under
`%LOCALAPPDATA%/prop-fastlane-exports/20261225_232419_7d9bd06_lucid_flex_50k_page_last_D4/`. They hold licensed prices: read them in place,
never copy or commit them. Show it first; "Wide brackets, then flip days" stays as the comparison.

**The ids clash.** This study numbers its designs again: its D4 is not an earlier D4. Always show the name above.

**What is new for the Studio.** All of it is read by the engine at the new pin, and off in every older design.
- **A second rules file for the same firm:** `firms/lucid_flex_50k_page.yaml`. It is `lucid_flex_50k.yaml` with one rule changed: a funded account's
  loss limit stops rising at $50,100 once the account has closed a day above $52,100, also before its first payout. Show the firm as Lucid, as
  before. The loss-limit line on the charts must follow this file: it never goes above $50,100. The older designs keep their old file.
- `fifth=trade`: while another funded account is running, an account's fifth payout is not asked for and the account trades on. "Running" is
  defined in the plan, `research/DECL_lucid_last_v1_2026-12-25.md`. The fifth payout still closes every other funded account.
- **Five accounts**, where the design on the screen now has three. Say so beside every comparison of the two.
- `result.json` has a `last` block: the comparison with the two earlier answers, the same design with 1, 3, 4 and 5 accounts, and the same
  design under other readings of the rules.

**Done when.**
1. The parity suite passes with none skipped, and the design's numbers equal `result.json` in prop-fastlane
   `results/study_lucid_flex_50k_page_20261225_232419_7d9bd06/`.
2. Every tab is filled; the big, the small and the enlarged small funded trades can be told apart; a payout that is being held back can be told
   from one that is blocked.
3. The loss-limit line on a funded account that has closed above $52,100 stands at $50,100.
4. The live screens have been looked at, and this chat is told; it tells the operator.

**Say on the run.**
- Coin-flip direction; 2020 to 2023 timing; no payout is ever refused; no limit on how many evaluations are bought a month.
- Five accounts use all of the operator's five.
- Lucid decides itself when it moves a trader to a live account. It can come before a fifth payout, and it closes every simulated account,
  evaluations too. That is not in the figures.
- By hand: put the last evaluation target half a point further than shown; never place the small funded trade with fewer micros than shown, or a
  win no longer counts as a winning day; close it after two hours if it is still open.
- The big funded trade's stop is wider than the account's loss limit allows, so the account's own limit ends a losing one first. One lost big
  trade on a fresh account ends that account.
- A payout can take an account back below the switch; the big trade then comes back. The design's own words leave this out.
- It keeps the rule that 9 in 10 trades finish within 2 hours by a hair. Show that share with two decimals, never as "90%".
- **The loss-limit rule above is not confirmed by the operator,** and the result file's list of unconfirmed rules does not name it. Name it on the
  screen beside the others. Under the earlier reading the design still makes more than test 5's answer, but breaks the 2-hour rule.
- Putting the fifth payout off pays only if Lucid closes the other accounts at a fifth payout; otherwise it costs money.
- The larger trade for a blocked payout can end the account.
- A design with a slightly nearer first target (D6 of the study) is level with this one. One design is shown, by the plan's own rule.

The audit is prop-fastlane `results/AUDIT_lucid_last_20261225_232419_7d9bd06.md` (PASS, fourteen minor findings).
