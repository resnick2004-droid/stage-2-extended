# CLAUDE.md -- read this every session

## The goal (the operator, 2026-12-21, E-461)

Find the best way to run prop firm accounts so the firms' own rules make the user money. A user's loss on each account
is capped at its fees, while payouts can be much larger. We choose the risk, targets, timing and account rotation that
make the most of that gap, without needing to predict the market. Every design must be one a real person can place by
hand, within the firm's rules and contract limits.

Looking for a market edge is not the goal. Entry signals are an optional extra, tested last. Every firm is equal: no firm
has priority, and any order of work is a convenience.

## Where things are

| Place | What it does |
|---|---|
| **The plan**: `pipeline-map.html` (steps down the side, firms across the top) | the one plan; written by `prop-fastlane/scripts/plan_page.py` from `prop-fastlane/plan/plan.json`. Edit the json, never the page |
| [`ROADMAP.md`](ROADMAP.md) | the current stage, what waits on the operator, what must not be broken. **Read it first** |
| **Workshop**: `C:\Users\resni\prop-fastlane` | the firms' rules files and the one shared test. New testing happens there |
| **Studio**: Stage 2C Campaign Studio | shows and compares results; finds nothing |
| **Vault**: this repository | the trusted engine, the sealed years, decisions, history and the final check |
| [`docs/PIPELINE_SPEC.md`](docs/PIPELINE_SPEC.md) | **exact step-by-step playbook** for all 6 firm steps, the autonomous Feature Factory, and the 3 user pathways |
| [`docs/OPERATOR_COMMENTS.md`](docs/OPERATOR_COMMENTS.md), [`DECISIONS.md`](DECISIONS.md), [`PROGRESS.md`](PROGRESS.md) | the operator's words, the decision rows (E-xxx), the log |
| [`docs/ORCHESTRATION.md`](docs/ORCHESTRATION.md), [`CHARTER.md`](CHARTER.md), [`DIRECTIVE.md`](DIRECTIVE.md) | read on need: running workers; the final check's method |

## Staying on the plan

1. **One step open at a time**, its finish line written in the plan before it starts.
2. **A new issue gets one question: does it make this step's answer wrong?** Yes: the smallest fix. No: a row in
   [`PARKING_LOT.md`](PARKING_LOT.md), then back to the step. The same for Studio comments, sorted before any test starts.
3. **One run and at most one redo.** After that the operator picks: accept, simplify or drop. (The Feature
   Factory on 2020-2021 may rework without end, inside each round's list written beforehand: `docs/PIPELINE_SPEC.md`.)
4. **Reviews:** one plan review, one separate calculation, one result audit. A blocking finding gets one fix check on the
   changed lines and what they affect; if it still blocks, simplify or ask. Never run over a known blocker.
5. **A new feature** follows the steps at the top of `PARKING_LOT.md`: built apart, off by default, and proven to change
   nothing while off.
6. A finished step updates the plan and `ROADMAP.md` in the same commit.

## How results are judged (the operator, 2026-12-21)

- **No preset budget, weighted score or other limit inside a search.** Run the figures, then read them.
- A design is set aside only when another is at least as good on every measure and better on one by more than luck (**Winner's Shelf**).
- **Better Engine vs. Gas Pedal (E-481):** a new feature is kept only if it pushes the Winner's Shelf outward or raises **Yearly Profit ÷ Worst-Case Bankroll Needed** ("Profit per Dollar of Bankroll"), by more than luck, never if it merely trades bankroll for speed at a worse ratio. The same ratio with the 9-in-10 bankroll stands beside it.
- **3 User Pathways (E-481):** every final comparison highlights **Low Bankroll / Steady**, **The Sweet Spot** (highest profit per dollar of worst-case bankroll), and **Max Profit / Fast Cycle** from the Winner's Shelf.
- **Step 1 rule warnings (E-481):** firm deal-breakers (live-call-up rules, account-stacking clauses, sale-price reliance, unconfirmed rules) are flagged prominently up front, never used to halt testing a firm. An open one does stop buying an account there.
- **Empty days & hygiene (E-481):** every audited run reports empty-day share with causes and checks for missed-by-a-dollar payouts, stuck payout waits, and longest trade lengths.
- **Measures:** net cash at months 1, 3 and 12 (typical, unlucky, worst start date); time to first pass and first payout;
  the bankroll that covers half of users, 9 in 10 and the worst start; share of months in profit.
- **Bankroll is an answer the figures give, never an input.** Three accounts per firm to compare, 1 and 5 beside.
- The numbers shown come from fresh seeds, never from the run that picked the winner.
- At least 90 % of trades finish within 2 hours, each year; the best design that breaks this is shown beside.
- The Studio leads with the leader on each measure. The operator makes the final pick.

## Working with the operator

- They are not a programmer or a quant. Plain words, short, visual. No unexplained ids, and no choices of method put to
  them: decide, record, report.
- Log each rule or decision they state in `docs/OPERATOR_COMMENTS.md` before replying (standing ones also in memory).
- New work needs their yes (E-457). The rebuild and testing plan in `ROADMAP.md` has it in full (E-461), so its stages
  continue without asking. Nothing is deleted or moved without a yes.
- **The operator's authority:** quality and efficiency fixes inside approved work need no asking, **except a payment**:
  never authorise a purchase, subscription, billing change or credit draw; state the cost and wait.
- **Tell them before** any task above **48 wall-clock hours** (first redesign it to be faster, E-333), or when a build is
  blocked twice in review (E-326). A pre-commit over 45 minutes, or a notes commit over 10, is a fault to report (E-384).
- P is the share of simulated users ahead in cash, never a payout chance. Every limit names its origin: the firm, the
  operator, or our own safeguard.

## Standing trading and reporting rules (the operator)

- **No progress messages.** Speak only when something is needed from them, or a Studio review is ready.
- **One trade per account every day.** An account waits only where waiting measurably improves the win rate or the return.
- **After a payout request**, that account does not trade until the payout clears.
- **Brackets are fixed** in points and contracts for each account state (the approved catch-up trade, E-480, is one). They
  are never sized by market speed or any market reading: a signal decides only whether, when or which side to trade.
- **Evaluations are priced at promo prices**, list price beside. Never buy or reset an account and blow it the same day.
- **Never use P-14 or P-15 as a Lucid baseline.**

## Rules that have teeth

- **No automated or API order entry.** It gets prop accounts banned.
- **Sealed data.** 2024-01-02 on is read once, for the final check, by one joint test of every firm's finalists (E-221);
  NQ from 2026-07-17 is never read (a purchase). Opening the sealed years needs the operator's yes at that moment.
- **`vendor/` is read-only** (E-002); `tests/test_vendor_integrity.py` checks every byte. The bars and atlas are
  licensed: never committed, copied into a worktree or shown in a screenshot; worktrees link them as directory junctions.
- **This repository is public** (E-406) and every commit is pushed. No private details, travel, passwords or licensed
  prices in any file.
- **Firm sites:** never fetch Apex, Tradeify, Lucid, Take Profit Trader, Alpha, FundedNext, Bulenox or Earn2Trade
  (E-020, E-454). Rules carry a source and status; an unconfirmed one is shown, and the operator reads it before buying.
- **Conduct:** no hedging, and no two of the user's accounts or firms hold opposite positions at once (E-221); never copy
  trades; one trade per account a day, one position at a time, five accounts in all; entry delay 5, 3 or 2 minutes.
- **Results** come from a clean checkout of a named commit with a manifest. No result number is typed into a document.
  A declaration under `prereg/` and a decision row are never edited; a failed check is diagnosed, never rerun until it
  passes. Every random draw takes a seed fixed beforehand. The final check's k: 10 to 12 are taken; next 13.
  On trade sides, the coin is the evaluation's, not the playbook's (E-221).
- **Heavy runs one at a time under `run.lock`** (skill `run-lock`), launched detached so a closed chat cannot kill them.
- Never `--no-verify`.

## Machine

Windows 11, 32 GB; OneDrive locks files under a running job, so runs and worktrees live in `%LOCALAPPDATA%`
(`stage2-extended-runs`, `stage2-extended-wt`). Unlink a worktree's junctions before removing it. Python 3.12,
`python -m pytest -q`; vendored imports run in their own process; one BLAS thread per process. One lead on `master` writes
`DECISIONS.md`, `ROADMAP.md`, `TASK_QUEUE.md` and `PROGRESS.md`; workers commit on their own branch and never merge.
