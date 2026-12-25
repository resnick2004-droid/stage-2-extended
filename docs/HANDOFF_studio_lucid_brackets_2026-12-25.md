# For the Campaign Studio chat: show one Lucid design, "Wide brackets, then flip days" (2026-12-25)

**Goal.** The operator looks at ONE new Lucid design in the Studio, on the same screens. It comes from their review of "Big first, then flip
days": accounts with five winning days and no payout, and too few evaluations passed.

**The pin.** Move prop-fastlane's pin from 5003112 to e1d11cb, on the yes your chat's own rule asks for. Make a new checkout beside the old
ones, as before. Leave the earlier checkouts, manifests and runs as they are. Never push prop-fastlane.

**What to load.** `%LOCALAPPDATA%/prop-fastlane-cache/studio_manifest_study_20261225_183449_23e4fde_lucid_flex_50k.json`: one preset,
`lucid_flex_50k_brackets_D1`, with three users' logs (unlucky, typical, lucky) under
`%LOCALAPPDATA%/prop-fastlane-exports/20261225_183449_23e4fde_lucid_flex_50k_brackets_D1/`. They hold licensed prices: read them in place,
never copy or commit them. The manifest's fingerprints are now those of the committed text (`git show`), as you asked. Name on screen: **Wide
brackets, then flip days**. Show it first; "Big first, then flip days" stays as the comparison.

**The ids clash.** This study numbers its designs again: its D1 is not an earlier D1. Always show the name above.

**What is new for the Studio.** All of it is read by the engine at the new pin, and off in every older design.
- `out_after` (evaluation, big funded, small funded), in minutes: a trade still open then is closed at the market. 1440 means held to the
  day's own end. Such trades carry the exit reason `flatten`.
- `late_stop`: the small trade has its own stop, so an account has three different brackets.
- `late_fix`: the small trade is larger while five winning days are done but the account has no profit since its last payout.
- The evaluation's target changes from trade to trade (`need`): each trade's own target is in its log row.
- A design with `out_after` needs a second timing table beside the label table; its name and fingerprint are in the manifest. The stats must be
  recomputed through `ctx.market(...)` or `study.simulate_spec`, never by building the market by hand.
- `result.json` has a `timed` block: the comparison with test 3's design, and both designs with every trade ending as it really did.

**Done when.**
1. The parity suite passes with none skipped, and the design's numbers equal `result.json` in prop-fastlane
   `results/study_lucid_flex_50k_20261225_183449_23e4fde/`.
2. Every tab is filled, each trade shows its own stop and target in points and its time held, and the big, the small and the enlarged small
   funded trades can be told apart.
3. The live screens have been looked at, and this chat is told; it tells the operator.

**Say on the run.**
- Coin-flip direction; 2020 to 2023 timing; no payout is ever refused; no limit on how many evaluations are bought a month.
- By hand: put the last evaluation target half a point further than shown; never place the small funded trade with fewer micros than shown,
  or a win no longer counts as a winning day; close it after two hours if it is still open.
- The big funded trade's stop is wider than the account's loss limit allows, so the account's own limit ends a losing one first. One lost big
  trade on a fresh account ends that account.
- With 3 accounts it keeps the rule that 9 in 10 trades finish within 2 hours, narrowly. With 5 it does not: say so wherever 5 are shown.
- The bankroll it needs is about the same as before. The result file still lists rules the operator confirmed on 2026-12-25 as unconfirmed.

The audit is prop-fastlane `results/AUDIT_lucid_timed_20261225_183449_23e4fde.md` (PASS).
