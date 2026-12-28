# Prop Firm Pipeline & Autonomous Feature Factory Spec (E-481)

Plain-English operating manual for testing any prop firm from verified rules to a hand-traded playbook, and for running the autonomous Feature Factory around locked brackets.

**Where this fits:**
- [`CLAUDE.md`](../CLAUDE.md) — standing rules, hard limits, and safety walls.
- [`ROADMAP.md`](../ROADMAP.md) — live status of what is open, done, parked, and waiting on the operator.
- [`pipeline-map.html`](../pipeline-map.html) — visual 6-step checklist across every firm (generated from `prop-fastlane/plan/plan.json`).
- **This file** — the exact step-by-step recipe so every chat, agent, and firm follows the same process.

---

## Hard Walls (Never Crossed)

- **No payments or data purchases** without the operator's explicit yes.
- **No automated or API order entry.** Every trade must be placed by hand with a 5, 3, or 2 minute grace period.
- **No opening-range breakouts** (closed for good, D-255).
- **No fetching banned firm sites** (`CLAUDE.md`, E-020, E-454).
- **Sealed data:** 2024-01-02 onward is read once, only on the operator's explicit yes, for the final joint check across finalists. NQ from 2026-07-17 onward is never read.
- **Public repository:** no private details, passwords, or licensed NQ price levels anywhere.
- **No unverified result numbers** typed into documents. Cite result file paths and manifests instead.

---

## The 6-Step Per-Firm Pipeline

Every firm goes through the exact same six steps in order. A new issue found during a step is fixed right away only if it makes that step's answer wrong; otherwise it goes to [`PARKING_LOT.md`](../PARKING_LOT.md).

### Step 1 — Rules & Warning Flags

- **Goal:** Capture every rule, fee, contract limit, payout rule, and daily close time in one YAML rules file (`prop-fastlane/firms/<firm>.yaml`).
- **Tag every rule's source:** `firm's page`, `earlier read`, `third party`, or `cautious reading`.
- **Mandatory Warning / Deal-Breaker Flag Check:** Explicitly check and list at the top of the firm's card and Studio screen:
  - Live-call-up rules (whether moving to a live account closes simulated accounts or stops new purchases).
  - Account-stacking or "high-risk attempt" clauses.
  - Sale price vs. list price dependence (does the design still make money at full list price?).
  - Unconfirmed loss-floor, payout-eligibility, or consistency rules.
  - Daily close time conflicts or unverified closing hours.
- **Standing operator rule (2026-12-28):** Warning and deal-breaker flags are shown clearly up front so nothing is hidden — **they NEVER halt or block a firm from moving forward through testing.** An open deal-breaker does stop one thing: **buying an account there.** The operator buys nothing at a firm until its open warnings are answered.
- **Finish line:** Every rule has a source tag, the closing time is set, and all warning flags are written on the firm's card.

### Step 2 — Trade Setups

- **Goal:** Measure which fixed point stops and targets actually finish within 2 hours in real trading, using whole contracts inside the firm's limits.
- **How it runs:**
  - Fixed stops and targets in points (never volatility-scaled stops for the locked bracket layer).
  - Scheduled news windows enforced (no new trades during blocked release windows).
  - Costs and realistic slippage included (entry fills one tick worse, stop two ticks worse, clock close one tick worse, target needs one tick through).
  - 2020–2023 timing only; 2024+ stays sealed.
- **Finish line:** At least 90% of trades finish within 2 hours in each year (2020, 2021, 2022, 2023), costs stay at most 10% of the stop, and the check agrees with the independent recount.

### Step 3 — Risk & Targets (Coin-Flip Baseline)

- **Goal:** Prove the firm's fee asymmetry makes money *without* predicting market direction.
- **How it runs:**
  - Run `prop-fastlane/scripts/test_firm.py` from the firm's rules file alone.
  - A coin chooses long or short so the result reflects only the firm's rules, fees, and bracket math.
  - Evaluation, first funded trade, and later funded trades are sized separately.
  - Compare 3 accounts per firm across firms, with 1 and 5 accounts shown beside.
  - Daily loss limit tested both on and off where the firm offers that choice.
  - Leaders are retested on fresh coin draws (never the draws that picked the winner).
- **Finish line:** Automated run completes, separate calculation agrees, and audit passes.

### Step 4 — Changing Risk & Operational Hygiene

- **Goal:** Test whether changing risk by balance, stage, or payout state beats staying fixed — and clean up real-world friction automatically before anyone reviews the run.
- **State changes tested:**
  - Balance-triggered switches (e.g., big funded trade below a cushion, small flip-day trade above it).
  - Catch-up-by-need target (aim for the exact smallest target that clears what is missing after costs so payouts are not missed by a dollar).
  - Payout-wait handling and loss-floor transitions.
- **Mandatory Operational Hygiene Check** (built into every firm run before Step 4 closes):
  - **Empty-day share with causes:** oil-report days, news pauses, long trades clogging the single-position queue, payout waits, and missing signals.
  - **Missed-by-a-dollar payouts:** flag any account that completes winning days but misses payout eligibility by a tiny balance gap.
  - **Stuck payout waits:** report how long any payout sits held back while other accounts run.
  - **Longest trade lengths:** show evaluation and funded hold times (max and tail) beside the 90% 2-hour rule.
  - Remember: an account waits only when waiting measurably improves results; otherwise fill empty days cleanly.
- **Finish line:** Changing-risk designs beat fixed designs on the same draws by more than luck, the hygiene report has no unexplained dead days or stuck payouts, separate calculation agrees, and audit passes. The operator approves the locked brackets before Step 5 begins.

---

### Step 5 — Feature Engineering ("The Feature Factory")

A standardized, autonomous improvement loop built around the firm's **locked brackets** from Step 4. Stops, targets, contract sizes, and firm rules never change — only **when** to enter, **which waiting account** takes the next slot, and **which side** to take may change.

#### Core Structural Principle

Do **not** waste time chasing generic directional signals across all trades, and **drop passive limit-order micro-optimization** on full-port brackets (pinching 1–2 ticks risks missing big winners and barely moves pass rates on wide stops/targets).

Instead, match each bracket's shape to the market mood that helps it win above fair odds:
- **Wide-target brackets** (e.g., Lucid Big Funded: 50 SL / 125 TP) benefit from **clean, trending, fast-expanding** markets.
- **Close-target brackets** (e.g., Lucid Eval: 40 SL / 23.5 TP; Small/Catch-Up Funded: 60 SL / 15 TP) benefit from **choppy, sideways, bouncing** markets.
- **Multi-account queue** (e.g., 5 accounts, 1 position open at a time): skipping days hurts yearly cash; **routing** which waiting account takes the next slot matches each bracket to its favored market mood. Routing is not free: a big funded trade can stay open until the close and leave other accounts without a trade that day, so lost trades are always counted.

#### Standard Ordered Layer Stack

Reuse causal, normalized features in [`extended/features.py`](../extended/features.py) first (`eff_30`, `rv_ratio`, `rv_tod`, `atr_ratio`, `rng_15`, `rng_60`, `ret_rth`, `range_rth`, `pos_rth`, `vol_30`, `vol_accel`, `range_on`) before adding any new closed-bar feature.

Test every layer **solo against Base first**, then stack **strictly one change at a time** (keep a layer only if adding it improves the stack AND taking it out again worsens the stack). Always score **Evaluation**, **Big Funded**, and **Small/Catch-Up** separately so gains on one stage are never hidden by losses on another.

| Layer | Name | What It Does | Side-Free or Directional? |
|---|---|---|---|
| **0** | **Base** | Locked approved design (for Lucid: D17 + shorter-limit twin), coin side, real bar endings, 5 accounts | Baseline |
| **1** | **Smart Turn Order** | Slow closed-bar regime clues (path straightness/efficiency, volatility jumps, range expansion) pick *which waiting account* goes next: trending tape → Big Funded; choppy tape → Eval or Small. No clue: the usual turn order | Side-free (lost trades counted) |
| **2** | **Queue Protection** | Keep slow wide-target Big Funded trades out of dead/quiet midday windows so they do not clog the 5-account queue or break the 2-hour rule; let faster Eval or Small accounts use those windows instead | Side-free |
| **3** | **Account Spacing & Extreme-Spike Guard** | (a) Test clean spacing between the 5 accounts across the day to smooth worst-case bankroll dips (without losing daily trade volume); (b) a simple 5-minute pause right after extreme 1-minute spikes: a **safety rule**. The simulator charges the same small slippage on every trade, so it cannot show the pause saving anything; only what the pause **costs** is measured, and it is kept if that cost is no more than luck. It is never counted as an improvement | Side-free |
| **4** | **Stage-Specific Direction** | Reworked Model N (unusual move from the 09:30 open) and aligned short runs (`run_5_2|with`), applied specifically to the **Big Funded** trade during trending tape (plus optional small pullback). Do not force it onto Eval or Small if it hurts them | Directional |
| **5** | **Hard "Skip Slow Window" Filter** | Last resort only. Kept only if it pushes the Winner's Shelf outward *after* counting lost trades / empty days | Side-free |

#### Two-Room Autonomous Architecture (Never Quits, Never Overfits)

1. **The Workshop (2020–2021 only — runs continuously, never gives up):**
   - Tracks state across three persistent files in `prop-fastlane` branch `edge-loop` under `research/edge_loop/`:
     - `STATE.md` — current phase, active detached run, exact next step.
     - `LEDGER.csv` — every version ever tried (number, parent, reason, exact results, why it passed/failed). **Written by the code only.** `LEDGER.md` — a short summary, also written by the code from `LEDGER.csv`, with the **running total try count** including earlier studies E-472 & E-473. No result is typed by hand.
     - `BACKLOG.md` — ranked queue of untested structural categories and angles.
   - **Anti-quit rule:** Never stop and say "we tried everything, time to give up." Diagnose why a version failed and design the next rework. If **3 rounds in a row** on one category bring nothing, mark that angle closed, move to the next category in `BACKLOG.md`, and dispatch `scout` agents to research and add fresh angles to `BACKLOG.md`.
   - **Anti-overfitting guardrails inside the Workshop:**
     - **Test the tester first:** run the full search procedure on fake noise signals and verify false passes stay at or below 5%.
     - **Each round's full list of ideas, reworks included, is written and committed before that round reads a result.** Between rounds anything may be invented; inside a round nothing outside the list can be chosen. Counting tries alone does not correct for ideas invented after seeing results.
     - Every new try, in every round, raises the Workshop graduation bar automatically.
     - At most **3 values per setting**, at most **2 settings per version**.
     - Must beat the matched fair comparison in **both 2020 and 2021**.
     - Must survive removing the **5 luckiest days**.
     - Must sit on a **flat plateau** across neighboring settings (no lone lucky spike).
     - Must keep **>= 90% of trades finished within 2 hours each year**.
     - **Matched fair comparisons (required):**
       - Side-free rules (Smart Turn Order, Queue Protection, Spacing) are judged by **replaying whole days in the five accounts, with the same days and the same coin flips**. They MUST beat the fixed-turn baseline, a **random turn order**, AND **the same rule fed another day's market clue** (so it changes the order as often and at the same hours, but knows nothing). Entry times cannot be held equal: a changed order moves every later trade of the day. Trades lost or gained per account are shown beside the money.
       - The false-alarm test covers each kind of rule used: turn order, queue protection, spacing and direction.
       - Directional rules MUST beat **coin flips at the exact same entry times** (longs and shorts averaged equally).

2. **The Exam Room (2022–2023 — strict promotion gate):**
   - Opened **only** when the Workshop freezes a **Promotion Batch** (at most 3 finalists locked by file hash) that cleared the rising Workshop bar.
   - **The check wears out, so each new look is stricter.** Round *r* may use a chance of a lucky pass of 5% ÷ (r × (r + 1)): 2.5% in round 1, then 0.83%, 0.42%, and so on, at most 5% over all rounds together. A round without a finalist does not open these years and spends nothing.
   - Average 2022 and 2023 inside the test (never pool them).
   - Never tune or rework a design to fit 2022–2023. After a check, only pass/fail and year-level size inform the next Workshop round.

#### Exact Agent & Skill Pipeline (Executed in Order)

1. **Research (`scout` agents in parallel + 1 skeptic `scout`):**
   - Topics: asymmetric fixed-bracket path math (trend vs. chop), volatility clocks & queue resolution speed, multi-account de-clustering & extreme-spike protection, and matched-comparison / multiple-testing rules for both directional and side-free rules.
   - Skeptic strikes anything needing missing data, breaking 2–5 minute hand entry, or repeating closed dead ends (`docs/research/structural_models_2026-12-26.md`, `docs/research/structural_models_2_2026-12-27.md`).
   - Outputs: `research/edge_loop/STANDARDS.md` (<= 3 pages, each rule tied to its code check) and `research/edge_loop/ROUND1.md`.
2. **Plan Review (`red-team` agent):**
   - Reviews `STANDARDS.md` and `ROUND1.md` before any outcome is read (at most 1 fix check for blockers).
   - Confirms shift-invariance tests (`timestamp <= t - 1 min`), matched nulls for side-free vs. directional rules, running try count including E-472 & E-473, and zero post-2023 leakage.
3. **Build & Run (`worker-builder` under `run.lock`):**
   - Skills required: `feature-rules` (closed bars only, normalized features, shift-invariance test), `worker-protocol` (tests first, fixed seeds), and `run-lock` (one heavy job at a time, detached).
4. **Independent Verification & Audit:**
   - Independent recalculation script (zero shared engine helpers).
   - `auditor` agent review.
   - Trade-by-trade real-bar checker verifying **every trade of 3 users (unlucky, typical, lucky)** (bar closed before entry, delay exact, inside hours/outside news, bracket matches sheet, prices reached in order, result matches to the cent, no opposite positions, every payout/blowup/empty day explained).
   - Independent visual inspection of 30 random trades and the 10 biggest wins/losses on the real bars.
5. **Campaign Studio Hand-Over:**
   - Load Base, shorter-limit twin, and Best Version / 3 Pathways (clearly labeled if a check failed). Check live screens and match every figure against result files before pinging the operator.

---

### Step 6 — Compare, 3 User Pathways & Decide (Campaign Studio)

#### Objective Judging: "Better Engine" vs. "Gas Pedal"

Never treat a speed-vs-bankroll trade-off as a real edge, and never rely on personal opinions or arbitrary budget caps / made-up weights.

1. **The Winner's Shelf:**
   - Drop a design **only** when another is at least as good on every benchmark and better on one by more than luck.
   - A new feature is kept **only** if it **pushes the Winner's Shelf outward** compared to the coin baseline (more profit at the same bankroll, OR less bankroll for the same profit, OR higher pass rate / steadier months without hurting the rest).
2. **The Mathematical Middle Ground:**
   - Use **Yearly Profit ÷ Worst-Case Bankroll Needed** ("Profit per Dollar of Bankroll") as the objective efficiency measure: average net cash after 12 months ÷ the bankroll that covers the worst starting date.
   - The worst starting date is one day and can be luck. So the same figure with the **9-in-10 bankroll** always stands beside it, and a gain counts only when it is **bigger than luck** (ahead in at least 95 of 100 reshuffled histories).
   - If a change adds 10% more profit but demands 40% more bankroll, efficiency drops — it is just pressing the gas pedal, not a better engine.
3. **Output 3 Standard User Pathways from the Winner's Shelf:**

| Pathway | Who It Serves | What It Optimizes |
|---|---|---|
| **1. Low Bankroll / Steady** | Smaller bankroll, smoother months, okay with slower growth | Lowest worst-case bankroll & highest share of profitable months |
| **2. The Sweet Spot (Default)** | Best mathematical middle ground | Highest **Yearly Profit ÷ Worst-Case Bankroll Needed** |
| **3. Max Profit / Fast Cycle** | Comfortable with larger bankroll, wants fastest cash | Highest yearly net profit & fastest time to first payout |

#### Required Benchmark Card (Always Shown Together)

- Evaluation pass rate
- Bankroll needed: typical, 9-in-10, and worst starting date
- Net cash at months 1, 3, and 12: unlucky, typical, and worst starting date
- Time to first pass and first payout
- **Yearly Profit ÷ Worst-Case Bankroll Needed**, and ÷ the 9-in-10 bankroll beside it
- Share of months in profit
- 2-hour rule compliance (>= 90% each year, evaluation and funded separately)
- Empty-day share with causes
- All Step 1 rule warnings / deal-breaker flags, with the ones that must be answered before buying

---

## After Single Firms (Stages 5 & 6)

- **Stage 5 — Combine Firms:** One shared bankroll across the best completed firms, compared directly with the best single firm on the exact same 3 Pathways. No opposite positions across accounts or firms at once (`E-221`).
- **Stage 6 — Engine Cross-Check, Sealed Exam & Manual Playbook:**
  - Confirm `prop-fastlane` and the Vault engine agree trade for trade before opening sealed data.
  - Build and verify the one-shot sealed check script (excluding September 2025, already read for speed, `E-464`).
  - Ask the operator's **explicit yes** before opening sealed 2024–2026 data once for all finalists together.
  - Produce a one-page manual trading playbook and optional paper-tracking log for forward demo trading.

---

## Human-in-the-Loop Stop Triggers

The autonomous orchestrator works silently (no routine progress spam) and stops to message the operator **only** when:

1. An audited run or **new Promotion Batch** is loaded and verified in the **Campaign Studio** for visual review.
2. Unconfirmed firm rules need the operator's check before buying an account.
3. Something requires a **payment/purchase**, opening **sealed 2024+ data**, **deleting/moving files**, or a job estimated over **48 wall-clock hours**.
4. A build or plan is **blocked twice in review** (reported as a 3-line "simplify vs. drop" choice).
