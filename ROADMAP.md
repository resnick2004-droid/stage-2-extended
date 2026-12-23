# ROADMAP -- where the work stands (E-461)

**The goal:** `CLAUDE.md`. **The steps, per firm:** `pipeline-map.html`. This page holds only the stage, what waits on the
operator, and what must not be broken. States: DONE / CODING / REVIEW / BLOCKED BY X / QUEUED. No percentages, no typed
result numbers. The board until 2026-12-21, word for word: `docs/archive/ROADMAP_until_2026-12-21.md`.

## The stages (approved in full by the operator, 2026-12-21)

| Stage | Finish line | State |
|---|---|---|
| 1. One goal, one plan, clear instructions | every instruction file agrees; the old text archived; the full checks pass | DONE (live on `master`; E-463) |
| 2. Fast note saves | a notes-only commit takes under 2 minutes, measured; an independent review finds no safeguard lost | REVIEW (built and reviewed; the timing is measured once live) |
| 3. One shared test for every firm | it reproduces the stored Lucid box and coin-flip results exactly, then runs a second firm from its rules file alone. Extra polish is parked | DONE (live in prop-fastlane; every stored result, version 3 included, reproduced with no difference; practice runs of Topstep and Take Profit Trader ran from their rules files alone and the separate calculation agreed) |
| 4. Test and compare the firms | every firm on the plan page has its steps done or is dropped by the operator; the Studio compares them | CODING (Lucid first) |
| 5. Combine firms in one campaign | one bankroll, accounts from several firms, compared with the best single firm | BLOCKED BY stage 4 |
| 6. Later: signals, the final check, a trial by hand | the Vault can run every finalist, including Lucid with its daily loss limit, before any sealed data is opened | BLOCKED BY stage 5 |

## Now

- **The rebuild is live** in both projects (E-463).
- **Lucid 2.1, version 3** is run and checked (E-462). Its winner is not used: one stability rule had hidden better
  designs. The shared test shows stability and filters nothing, and Lucid is run again with it.
- **Next: Lucid, card 2.1 of `pipeline-map.html`** (the operator, 2026-12-24): continue from version 3's stored results. The
  search is not run again and the pairings it left out are not run. Retest its good designs on fresh trades, stability shown
  and never a filter; then card 2.2 (changing the risk) on the leaders; then the separate calculation, the audit, the Studio
  and the operator's review. No other firm starts before that review.

## Waiting on the operator

1. Read the third-party rules on the firms' own pages before buying an account: Take Profit Trader, Tradeify, Apex and
   Lucid lean on them most. Results for those firms are provisional until then.
2. At stage 6, not before: opening the sealed years, and a payment for data after 2026-07-16 if one is ever wanted.

## Foundations: in use, never break these

| What | Where |
|---|---|
| The trusted engine and its identities, path for path | `vendor/stage2/` (read-only, E-002); `identity/` |
| The sealed-data reader and its ledger; results with manifests; clean runs; the licence guard | `extended/reader.py`, `results/read_ledger.jsonl`, `scripts/run_clean.py` |
| Firm rules and their sources | `vendor/stage2/config/rules.yaml`, `config/rules_extended.yaml`; prop-fastlane `firms/` |
| News, FOMC and early-close calendars | `config/calendar_*` (prop-fastlane reads them) |
| Measures; Topstep's 2020-2023 baselines | `docs/MEASURES.md`; `results/w42_r2_values.csv` (E-393, E-397) |
| The feature library, for signals later | `extended/features.py`, `triggers.py`, `components.py` |

## Paused or set aside

The combined survey, the state solve and the trigger families (E-453, E-458) stay as they are, for the signals step in
stage 6. The full list with reasons is in the archived board.
