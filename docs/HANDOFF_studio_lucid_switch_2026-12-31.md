# For the Campaign Studio chat: show Lucid's low-bankroll design, the switch (2026-12-31)

**Goal.** The operator looks at ONE new design beside the approved one (D17) and then says whether it becomes a second approved design, for a start with
less money. LucidFlex 50K, 5 accounts, a coin picks the side, 2020 to 2023, fair ends.

**Permission.** On 2026-12-31 the operator approved this test and asked for one page of its best version in the Studio. They approved it in the chat
"Lucid fast rework"; the Studio chat goes by its own rules. Whether a page may hold two designs is its own question to them.

**What to read.** prop-fastlane (local only), worktree `two-step`, branch `two-step`:
- `results/study_lucid_flex_50k_switch_20261231_202406_c173412/`: `READ_FIRST.md` (what it is, how to do it by hand, a sheet for each of the two designs), `result.json`
  (`kind` is "switch"; `two_designs` holds both designs' specs, stops, daily limit and price), `manifest.json`.
- The audit: `results/AUDIT_study_lucid_flex_50k_switch_20261231_202406_c173412.md`, verdict PASS.
- For the recorder: `research/lowbank_v1/export_switch.py`, `run(start, seed, ...)`, which returns the result, the market and the day of the switch for every user. The run to
  repeat: every start day times 20, seed 39103, the fifth payout closes all. Each row of `trade_log` carries `design`, 0 for the cheap one and 1 for D17.
- Three users' logs to compare with: `%LOCALAPPDATA%/prop-fastlane-exports/20261231_202406_c173412_lucid_flex_50k_switch/`. Licensed prices: read in place, never copy.
- An export of the same name with the time 200611 is older and has the same trades. Do not use it.
- The test behind it: `research/lowbank_v1/`: the plan `DECL_lucid_lowbank_v1.md`, `lowbank_v1.json`, `AUDIT_lowbank_v1.md`. The decision: E-500.

**Name on the screen:** "Lucid, start cheap then switch". Beside it, for comparison only: the approved design D17, already in the Studio.

**Say on the run** (figures from `READ_FIRST.md` and the result files, never from this note):
- "Starts with the cheap design, then buys the approved design's accounts." And how the switch is decided: each morning, on money that has arrived.
- "Needs accounts with and without Lucid's daily limit side by side. Lucid has not confirmed that this is allowed." Also unconfirmed: the price of the limit account, new and
  reset; that reaching the limit ends only the day; whether the fifth payout closes all funded accounts or only its own.
- "Less money needed than the approved design, a little less profit after a year, and behind it in the third month."
- "The parts of this design were found on these same years: no fresh proof." And: "2023 has only a handful of start days."
- "The two-hour rule holds by a hair in 2021, as the approved design's does."
- "The approved design stays approved."

**On the trades and accounts:** each account shows which of the two sheets it follows; stop, target, time limit, daily limit and price by that sheet.

**Done when.**
1. The page's figures equal `result.json`, the run shows as audited, and every older design still matches exactly.
2. The three users' trades equal the logs, and the first account bought after the switch shows D17's sheet and price.
3. The live screens have been looked at and the chat "Lucid fast rework" is told, with the address of the one page. It checks the numbers and tells the operator.
