# For the Campaign Studio chat: show the Lucid 2.1 retest (2026-12-24)

**Goal.** The operator reviews six Lucid designs in the Studio as ordinary runs, on the same screens as a Topstep run: no side section and
no separate page.

**The pin.** Move prop-fastlane's pin from 14c4d2f to `feac25b49c3a90d5da254bc6312f9d0394f72840` (feac25b), only on the operator's yes typed in the
Studio chat. Make a new checkout beside the old ones (`%LOCALAPPDATA%/prop-fastlane-pin-feac25b`), its data links as in the
14c4d2f one. Leave the earlier checkouts, their manifests and their runs as they are, and add 14c4d2f to the earlier pins. Never push
prop-fastlane, and do not touch the unsaved files in its main folder.

**What to load.** `%LOCALAPPDATA%/prop-fastlane-cache/studio_manifest_study_20261224_070503_125bbd6_lucid_flex_50k.json`: presets
`lucid_flex_50k_D84`, `D4`, `D21` (New York morning), `D7`, `D9` (afternoon) and `D77` (first to a payout). Each has three users'
logs (unlucky, typical, lucky) under `%LOCALAPPDATA%/prop-fastlane-exports/20261224_070503_125bbd6_<preset>/`. They hold licensed
prices: read them in place, never copy or commit them. Show D84 and D7 first.

**What is new for the Studio.** This manifest is written by `scripts/studio_export.py`, not by the older tool. Its presets say
`"market": "study"`. They have no `coin`, `row` or `min_target_ticks` block and no `schedule.yaml` entry. The settings are in `spec`,
`box` and `replay` (seed, streams, days). The market is still `fastlane/boxmarket.py`, as for the 2.1 winner (SD-132, SD-133), and
`replay()` in the export script shows exactly how a design is run.

**Done when.**
1. The parity suite passes with none skipped, and each design's numbers equal `result.json` in prop-fastlane
   `results/study_lucid_flex_50k_20261224_070503_125bbd6/`.
2. Every tab is filled, each trade shows its stop and target in points and its time held, and no candles are drawn (SD-133).
3. The live screens have been looked at.
4. The operator is told it is ready, in plain words.

**Say on the runs.** Coin-flip direction; 2020 to 2023 timing; provisional, because some of Lucid's rules are not confirmed on its own
pages; no delay for placing a trade by hand is modelled yet. The audit's notes for the reader are in prop-fastlane
`results/AUDIT_study_lucid_flex_50k_20261224_070503_125bbd6.md`.
