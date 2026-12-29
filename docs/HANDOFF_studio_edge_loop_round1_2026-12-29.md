# For the Campaign Studio chat: show round 1 of the edge loop on Lucid (2026-12-29)

**Goal.** The operator reviews round 1: no version beat the approved Lucid design by more than luck. They see the approved design, the same design with shorter time limits, and the version that came nearest, marked **not proven**.

**Permission.** The operator's order of 2026-12-28: "message me [...] once Round 1 is audited, checked trade-by-trade on real bars, and open in the Campaign Studio for my review."

**What to read.** prop-fastlane (local only, never pushed), worktree `edge-export`, commit `1c11fa9`, nothing uncommitted under `fastlane/`, `firms/` or `config/`:

| Folder under `results/` | Name on the screen |
|---|---|
| `edge_20261229_150543_1c11fa9_D17_base` | Lucid, approved design (coin, 2020 and 2021 only) |
| `edge_20261229_150608_1c11fa9_D17_short_base` | Lucid, shorter time limits (coin, 2020 and 2021 only) |
| `edge_20261229_150634_1c11fa9_D17_version` | Lucid, big trade follows the day's move: NOT PROVEN |

- The audit: `research/edge_loop/AUDIT_ROUND1.md`, PASS. Reasons for each kind of rule: `research/edge_loop/BACKLOG.md`, last section.
- Three users' trades of each folder: `%LOCALAPPDATA%/prop-fastlane-exports/edge_users_<folder>.json`. No price in them; read in place.

**Say on the runs.**
- All three: "2020 and 2021 only. Compare these three with each other, not with runs over four years."
- The version: the file's own words, "How sure is it" where it is seen first. It never passed the test for luck; never call it a finalist, a winner or better.
- The shorter design: "Its worst start after 3 months is an unlucky draw of the coins and looks gloomier than the design is." The figure stays as it is.
- "Worst start" bankroll is the average user's need on the worst start day. The 9-in-10 figure stands beside it.

**Done when.**
1. Every figure on the screen equals `result.json`, and the older designs still match exactly.
2. Every trade shown agrees with the real bars.
3. The live screens have been looked at. Then tell the chat "Edge loop v2 pipeline review"; it checks the numbers and tells the operator.
