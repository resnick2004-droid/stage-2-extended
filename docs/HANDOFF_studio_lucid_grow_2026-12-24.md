# For the Campaign Studio chat: show the changed-risk Lucid designs (2026-12-24)

**Goal.** The operator reviews five more Lucid designs in the Studio, as ordinary runs on the same screens, beside the six already there.

**The pin.** Move prop-fastlane's pin from feac25b to a10d6e0, only on the operator's yes typed in the Studio chat. Make a new checkout
beside the old ones, as before. Leave the earlier checkouts, manifests and runs as they are. Never push prop-fastlane.

**What to load.** `%LOCALAPPDATA%/prop-fastlane-cache/studio_manifest_study_20261224_202514_fd13d13_lucid_flex_50k.json`. Each preset has
three users' logs (unlucky, typical, lucky) under `%LOCALAPPDATA%/prop-fastlane-exports/20261224_202514_fd13d13_<preset>/`. They hold
licensed prices: read them in place, never copy or commit them.

| Preset | What it is | Suggested name on screen |
|---|---|---|
| `lucid_flex_50k_grow_D10` | D84 with small trades first, one bigger trade later, and a wait for a larger payout. **Show first** | D84, growing |
| `lucid_flex_50k_grow_D100` | the same without the wait | D84, growing, no wait |
| `lucid_flex_50k_grow_D13` | the Studio's D7 changed the same way (afternoon) | D7, growing |
| `lucid_flex_50k_grow_D88` | test 1's bolder design, risk kept the same | Bolder, wide stops |
| `lucid_flex_50k_grow_D7` | that bolder design changed the same way | Bolder, growing |

**The numbers clash.** This study numbers its designs again: its D7 is not the Studio's D7. Always show the `grow` names or the names above.

**What is new for the Studio.** A design can hold a fourth trade, `late` ("Once the winning days for a payout are done"), and `hold` (a
payout is asked for only once that much can be paid). Both are in `spec`, `box.points` (`L`) and the description. The engine at the new
pin reads them; the older pin does not.

**Done when.**
1. The parity suite passes with none skipped, and each design's numbers equal `result.json` in prop-fastlane
   `results/study_lucid_flex_50k_20261224_202514_fd13d13/`.
2. Every tab is filled, each trade shows its stop and target in points and its time held, and the bigger later trade can be told apart.
3. The live screens have been looked at, and the operator is told it is ready, in plain words.

**Say on the runs.** Coin-flip direction; 2020 to 2023 timing; no payout is ever refused; no delay for placing a trade by hand yet.
Provisional on three Lucid rules the operator reads on Lucid's own pages before buying: no limit on the best day once funded, where the
loss limit goes after a payout, and winning days still counting while a payout is not asked for. The bigger later trades alone finish
within 2 hours less often than 9 in 10; all of a design's trades together pass. The audit is prop-fastlane
`results/AUDIT_lucid_grow_20261224_202514_fd13d13.md`.
