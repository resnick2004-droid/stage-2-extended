# For the Campaign Studio chat: show one Lucid design, "Big first, then flip days" (2026-12-25)

**Goal.** The operator looks at ONE new Lucid design in the Studio, on the same screens. They asked for the single best design, not a list.

**The pin.** Move prop-fastlane's pin from a10d6e0 to 5003112, only on the operator's yes typed in the Studio chat. Make a new checkout
beside the old ones, as before. Leave the earlier checkouts, manifests and runs as they are. Never push prop-fastlane.

**What to load.** `%LOCALAPPDATA%/prop-fastlane-cache/studio_manifest_study_20261225_004128_3a1b759_lucid_flex_50k.json`: one preset,
`lucid_flex_50k_bigfirst_D1`, with three users' logs (unlucky, typical, lucky) under
`%LOCALAPPDATA%/prop-fastlane-exports/20261225_004128_3a1b759_lucid_flex_50k_bigfirst_D1/`. They hold licensed prices: read them in
place, never copy or commit them. Name on screen: **Big first, then flip days**. Show it first; "D84, growing" stays as the comparison.

**The ids clash.** This study numbers its designs again: its D1 is not an earlier D1. Always show the name above.

**What is new for the Studio.** `late_on` can now be `ahead`: the later trade is used while the account's opening balance that day is at
least `late_at` above its start, and the big trade otherwise. So a funded account can go back to the big trade after a loss or a payout.
The engine at the new pin reads it; the older pin does not. In the export's trades file the later trade is marked `F`, not `L`, in
`fl_bracket` (known, not fixed): tell the two apart by size and target.

**Done when.**
1. The parity suite passes with none skipped, and the design's numbers equal `result.json` in prop-fastlane
   `results/study_lucid_flex_50k_20261225_004128_3a1b759/`.
2. Every tab is filled, each trade shows its stop and target in points and its time held, and the big and the small funded trades can be
   told apart.
3. The live screens have been looked at, and the operator is told it is ready, in plain words.

**Say on the run.**
- Coin-flip direction; 2020 to 2023 timing; no payout is ever refused; no delay for placing a trade by hand yet.
- By hand: put the evaluation target one tick further than shown, because three wins clear the firm's target by less than one tick. On the
  small funded trade never use fewer micros than shown, or a win no longer counts as a winning day.
- With 3 accounts it only just keeps the rule that 9 in 10 trades finish within 2 hours. With 4 or 5 accounts it does not: say so wherever
  those are shown.
- The operator confirmed on 2026-12-25: no best-day limit once funded, 5 days of at least $150, and the loss limit at $50,100 after a
  payout. The result file still lists these as unconfirmed. The design does not wait for a larger payout, so the open question about
  winning days does not touch it.

The audit is prop-fastlane `results/AUDIT_lucid_bigfirst_20261225_004128_3a1b759.md` (PASS).
