# Narrowing F-13 to the answers already on record: a scout's read (2026-12-07)

Read-only research for the lead. Nothing in the repository was written or edited. No bars were opened. No held-out
result was read: every statement about 2024 onward below is what a source says about its own data. Every cost figure is
computed from `results/f13_pilot_cost_r10.csv` (rows named in section 5); no other number is typed from memory.
Draft read: `prereg/DRAFT_F-13_topstep_survey.md` lines 1-774 and 1090-1160 (sections 0-4 and the survey-spec block).
Sections 5-16 of the draft were NOT read in full; section 6's cost model I took from `scripts/f13_pilot.py` instead.

## 0. In plain words (for the operator)

**What I found.** Stage 2 already tried most of the "account" dials (how many accounts, how many evaluations to buy,
the payout path, trading hours, stop widths). Every one of them ended the same way: the plan P-14 uses stayed best or
nothing beat it. So for those dials there is an answer, and it is reasonable to stop searching them.

**The catch.** Almost all of those answers were chosen or checked on the whole 2020 to mid-2026 history, which
includes the 2024 to 2026 years we keep sealed for the final test. Fixing a dial at such an answer means the sealed
test is no longer a clean test of that dial. The repository's own charter (3.3 (a), 3.6 (a)) says exactly this.

**What I recommend.** Fix only the dials whose answer is a firm rule, an engine default, or the operator's own
constraint (so no data chose them): five-minute delay, market orders, one trade per account per day, Standard payout
path, five funded accounts, five evaluations at once, replace a failed evaluation. Keep every dial whose answer came
from data (stop width, trading hours, how many evaluations to buy a month, risk size) searched, but search it on 2020
to 2023 only, on a small grid of three settings each. That leaves four main dials (which sessions, stop width, target
ratio, risk size) at three settings each: **81 designs**, plus about 20 one-at-a-time side checks of the remaining
dials (budget, Back2Funded, payout timing, price path, limit orders, delay 3 and 2, the RL3 trigger, the inventory lift).

**What it costs.** The number of designs is not what makes F-13 expensive. Two fixed costs are: running the four
comparison plans on the re-read seeds (about 42 hours of one machine on their own) and re-reading each finalist on 64
fresh coin seeds (about 15 hours per reading). The narrowed search cuts the pilot's 1,502-hour projection to about 213
hours at one machine for two finalists. **It does not fit 48 hours with two workers on the present code.** It fits at
five workers, or at two workers if the deciding, re-read and neighbour checks use every fourth start day (about 46
hours). That stride costs resolution on the search years only. The compiled path (Q-274) is the other route.

**The final check.** If only rule-based and default dials are fixed, the sealed 2024 to 2026 test stays as clean as it
was designed to be: the same defaults sit under the naive coin and P-14, P-15 and P-16. If you fix data-chosen dials
instead, the test can still run but its level must be called nominal for those dials. The only clean data left is NQ
from 2026-07-17 (the confirmation window), which is a purchase for you to decide; I do not authorise it.

## 1. The question

For every lever of the draft's section 3 table (T-, S-, A-rows) and the section 4 session schedule: is there an
answer already on record, did it use 2024-01-02 onward or 2026-07-17 onward data, and should the lever be fixed,
searched or dropped? Then the narrowed search's size and cost, and what fixing does to the held-out pass line.

## 2. The answer in a few sentences

- Stage 2's nine closed U-families (Stage 2 D-629 to D-667, handoff section 3.1) are the only existing answers to the
  account-policy levers. Each says "P-14's setting stays" or "a trade-off, nothing carried". None was run at zero edge
  under this repository's martingale-outcome redraw: they were read on the "bound arm" (real trades, each R shifted
  to its edge's lower bound) and on P alone. All nine chose on starts 2020-2023 and **judged on starts from 2024**
  (handoff section 3.1 intro). P-14, P-15 and P-16 themselves were chosen on the whole window
  (`vendor/stage2/prereg/P-14_a3-brk30-cb20.md` machine-checked field `development_period`: "every study of the pool
  read all of it"; P-16's file, same field).
- This repository has produced **no zero-edge, search-year answer for any account-policy lever**. RD-06 to RD-10 (the
  search-year re-declarations, E-268 to E-272) were declared but, per E-270's own text for RD-08 ("superseded, never
  run ... no `results/cl_*.csv` is written") and the absence of any `cls_*`, `pps_*`, `fcs_*` or `vds_*` file in
  `results/`, never produced readings. E-134 (Q-114's note) lists which levers Stage 2 had NOT closed: Back2Funded,
  the evaluation inventory (lifting D-34's cap of five), house money, the pricing path, DLL, resets, a journey-solved
  table, a session filter.
- So the honest narrowing is by **kind of answer**: fix what a rule, a default or the operator decided; keep searched
  (on search years) what data decided or nobody has answered.

## 3. The table: every lever of section 3, plus the section 4 schedule

"Data" = what the source says about the data its answer used. "Held-out" = 2024-01-02 to 2026-07-16.
Recommendation: FIX / SEARCH (grid) / PROBE (one-at-a-time side check, counted) / DROP / HELD (no action, already held
or dropped by the draft).

| lever | existing answer, with source | data it used | recommendation and why |
|---|---|---|---|
| T1 source | `p14` is P-14's 30-minute breakout followed five bars late (P-14 registration, section 1 Question, lines 123-126). `rl3` has only the search-year early look `results/early_look_rl3_pd_fade.csv` (exploratory, deciding nothing; draft section 1 last bullet; E-290 (4), E-291). Draft already narrows T1 to these two (E-297 (2)) | `p14`: whole window (ledger row "Stage 2's signal search"; E-203 S-2). `rl3`: levels built on the whole window (ledger row "RL3's level choice", E-204, E-208) but the look read search years | **FIX `p14` in the 81-grid; PROBE `rl3` in NY AM** (swap the NY AM component; it has no answer and a different supply). Under the redraw `p14` only supplies timing, so fixing it is the baselines' own convention; it is on the ledger already |
| T2 session on/off, and section 4 schedule | Stage 2 D-639 / D-642 (u_hours): no single-window coin beat R*, "US hours about level; other windows worse" (handoff 3.1 row 4); D-525 (3) / D-527 / D-542: the all-day coin beats single windows. Draft section 4: all five sessions allowed, any hour (CHARTER 3.5) | choice 2020-2023, **judged 2024+** (D-642; handoff 3.1 intro); D-525/D-527 whole-window | **SEARCH, 3 nested schedules**: `ny_am` only; `ny_am`+`ny_pm`; all five. Reason it stays open: answered on real trades at the bound arm, not at zero-edge supply, and it is the operator's "multiple sessions" lever. Dependence real: each on session adds its own k box and caps S2 at the least w_max of the on sessions (draft section 3, S1/S2 rows) |
| T2b NY boundary | declared noon New York (E-261) | no data | HELD (fixed) |
| T3 window in session | D-525 (3): window `all`; D-525 (4): the cutoff is a resolution rule on kind columns only (P-16 registration, "Entry" bullet) | whole window (ledger: "P-16's window `all`", Stage 2 D-525 (3); "P-14's rung map and P-16's mark cutoff", E-203 S-2) | **FIX at the whole session window up to the last entry this repository's search-year resolution map admits** (`results/f13_resolution_map.csv`, Q-264). The search-year map is the clean answer; Stage 2's is not used |
| T4 latency L | D-266: the operator's own five minutes, verdict at L (Stage 2 DECISIONS, D-266 (1)) | no data: the operator's constraint | **FIX L = 5**. L = 3 and 2 become PROBES on the finalists (CHARTER 3.3 (g) and E-202 (2)(c) make L a searched lever, so dropping it from the grid needs the lead's decision row; under the redraw a shorter L moves only timing and supply) |
| T5 entry type | all Stage 2 baselines enter at market (D-525 (2), P-14 registration); no limit-entry answer for these designs | n/a | **FIX `market` in the grid; PROBE `limit`** on the top two (no answer exists). `rl3` is resting by construction |
| T6 limit duration | declared (F-04 6.1) | none | HELD |
| T7 admission | held `off` by the draft (route maps only `off`) | none | HELD |
| T8 side rule | declared (CHARTER 3.2, 3.5) | none | HELD |
| S1 stop k | Stage 2 answers are in points, not range units: 12.5-pt loses to costs (D-527), 37.5-pt best all day, 40/50 worse or unresolved (handoff 2.2; D-538, D-542, D-544). This repository: `results/s1_range.csv` (Q-171, E-240) and the resolution region k*(w) (`results/f13_resolution_map.csv`, Q-264), both search years | Stage 2 stop choice: whole window (ledger "P-16's stop, chosen on each block", D-554). F-13's own region: search years only | **SEARCH, 3 levels** at fractions of each session's feasible span (the draft's dependent-bound draw). Stage 2's point widths are a different parametrisation and whole-window; not adopted |
| S2 reward-to-risk w | Stage 2 sizes by a solved state table (evaluation asks 1.5R, funded opening 3R, then about 1R; handoff 2.5, D-652) solved at an edge of -0.05 (`state_dp_e-0.050_lamstar`, D-502) | table built on FV3-C's development rungs, whole window | **SEARCH, 3 levels**, design-wide (one w a design, draft S2 row). Different setting (one w, zero edge) so the table's answer does not carry. Real coupling to S1 through k*(w) |
| S3 evaluation risk | table asks $2,000 fresh, realised about $1,000 (P-14), $1,500 (P-16), size limit binding (handoff 2.5) | whole window | **SEARCH, 3 levels** of the draft's bound min(room, cap_micros x tick x s_ref). Real coupling: the bound depends on the stops (draft S3 row) |
| S4 funded risk | funded opening asks 3R at $2,000, realised $1,000-1,500 (handoff 2.5, 2.7: the opening trade is where the money is) | whole window | **SEARCH, tied to S3's level in the grid** (same fraction of its own bound); **PROBE** S4 at its maximum with S3 at the best level (the tie hides the bold-opening cell Stage 2 found valuable) |
| S5 mix | held `mixed` (E-315 (2)) | none | HELD |
| S6, S7, S8, S9 | dropped (CHARTER 4, conduct, derived) | none | DROP / HELD as the draft |
| A1, A2 steady/flip | held `steady` (flip stream not wired) | none | HELD |
| A3 session rule | the registered protocols run "at most one trade an account a day" and the consistency cap (P-14 registration lines 234-236, which cite D-352; D-352's own row is about hold-to-own-exit, so the one-a-day clause's origin is NOT verified by me) | a protocol constant, no data claim | **FIX `one`** (the baselines' own). `all` and `cap` are the draft's other cells; no answer exists, but they change supply, not the firm's shape. Dependence to watch: five sessions cannot trade more than five a day under `one` with five accounts |
| A4 price path | baselines: `standard` prices. `naf` has no reading (E-134 lists "the pricing path" as unread) | none | **FIX `standard`; PROBE `naf`** |
| A5 payout path | D-646 / D-648 (u_consistency): Consistency path pays almost no one on the tables on file; P far below R*; "a finding about those tables" (D-648 (1)). F-13 uses the same registered sizing table (draft section 1, E-313 (2)) so the finding applies | choice 2020-2023, **judged 2024+** (D-648; handoff 3.1 row 6). Mechanism is arithmetic: the bold opening breaks the 40 % rule | **FIX `standard`** (also the registered baselines' value; null choice). Label it as read on the held-out judged block |
| A6 funded seats | D-635 / D-638 (u_seats): fewer than five is worse on everything except cash; five is the firm's cap (`max_active_funded_accounts`) | choice 2020-2023, **judged 2024+**; the cap is a verified rule | **FIX 5.** It is the rule's maximum; D-638's trade (less cash, everything else worse) is the budget trade-off A11 already carries |
| A7 evaluations at once | P-14: up to five Combines at once, five accounts in all (P-14 registration lines 235-238); D-34 caps at five including evaluations as operating policy (no data); E-134 ranks lifting that cap as an UNREAD lever | D-34: no data stated | **FIX 5 and restore the registered joint cap of five** (draft section 1 itself says lifting it "can favour the designs"). **PROBE** the lift (A7 up to 7, A8 `on`, cap lifted) as E-134's open lever |
| A8 banking | D-08: default stops buying while a pass waits, "found by a test" (the data, if any, not stated; probably engine-level) | not stated | **FIX the engine default** (the baselines'); included in the inventory probe |
| A9 hold expiry | U-1 `exp_none` as deciding (draft) | none | HELD |
| A10 purchase rule | baselines: `replace`. `house_stop`, `house_zero`: labelled "gaming P" by E-134 (2) | none | **FIX `replace`; DROP `house_*`** (an absorbing "ahead" makes P rise by construction; E-134 (2) requires the label; the lead may keep them as a labelled probe) |
| A11 purchase budget | P-14: 20 purchases in 21 sessions, no closure (D-501, D-504, D-509; P-14 registration). D-629 / D-634 (u_budget): the budget "does not move the primary measure; it trades the cash needed against the speed and steadiness of payouts. Nothing is carried"; K = 10 is the handoff's "balanced" pick under a bankroll limit (handoff 1.4) | D-501 / D-504 / D-509: whole window (P-14 `development_period`). D-634: choice 2020-2023, **judged 2024+** | **FIX K = 20 only as the TOP OF THE DECLARED RANGE** (the table's A11 range ends at 20, `docs/plans/LEVER_TABLE_topstep50k.md` 2.3 A11); **PROBE K = 10** (and 15) on the top two. It is exactly the lever the bankroll stop `P_B` prices, so it must be read on search years; it is NOT fixed at P-14's value as an answer |
| A12 Back2Funded | none (E-134: "ranked first" among unread levers) | none | **FIX 0; PROBE the maximum** (needs A10 `replace` and A4 `standard`, both fixed, so the cross rule is met) |
| A13, A14 | dropped (no adapter / different account) | none | DROP |
| A15 routing, A17 state rule | held `longest_waiting` / `none` until wired | none | HELD |
| A16 mix | `dealt` | none | HELD |
| A18 first payout request | RD-02 6.1; RD-07 (search-year) declared, never run | none | **FIX `elig`; PROBE `lock`** (no answer exists; active only under Standard, which A5 fixes) |
| A19, A20, A21 | held `max`; every eligible close; Aeropay | none | HELD |

## 4. Why each "keep searched" is real, and each "fix" is safe (the dependence test)

- **S1, S2, S3, S4 and the schedule are coupled, not independent.** S2's ceiling is the least w_max of the on sessions;
  each session's k is capped by k*(w) at the drawn w; S3's and S4's ceilings are cap_micros x tick x s_ref, where s_ref
  is the median of the day's smallest stop (draft section 3: S2, S3, S4 rows; Q-264). A grid has to be laid on these
  dependent spans (fractions of the feasible span), not on fixed numbers. That is why they stay searched together.
- **Fixing the account levers also removes a fairness problem.** The draft names the joint account cap as a difference
  "that can favour the designs" (section 1). With A6, A7, A8, A10, A11 (top), A12 at the baselines' registered values,
  the design differs from the four baselines only in trade design, so a finalist cannot be "a baseline plus one
  setting" through the account lever (challenger brief point 2).
- **The cost of fixing:** the plateau rule (CHARTER 3.3 (e)) steps only searched levers, so it no longer tests the
  robustness of the fixed ones. The probes are the substitute: each fixed lever with an open question (A11, A12, A18,
  A4, T4, T5, rl3, inventory) gets one neighbour reading on the top two designs, counted in the variants ledger.
- **Not covered:** a lever fixed here that is wrongly dominated by another (point 3, non-monotone responses). A grid of
  three levels cannot see a cliff between levels. I flag it as a limit of the narrowed design, not a proof.

## 5. The narrowed search's size and cost (arithmetic shown; every unit cost from the file)

**Source rows used** (`results/f13_pilot_cost_r10.csv`, kind `call`; I used the same rule as `scripts/f13_pilot.py`
`project`, lines 659-716, per unit = `wall_s / units`):

| size | design arm s/unit | real path s/unit | baselines s/unit | file `per_unit_s` rows |
|---|---|---|---|---|
| screen | 0.3364 | 0.5242 | 1.5571 | `design:screen` 0.33642, `real:screen` 0.52417, `baselines:screen` 1.55713 |
| deciding | 0.2993 | 0.5172 | 1.4978 | `design:deciding` 0.29928, `real:deciding` 0.51717, `baselines:deciding` 1.49783 |
| re-read (measured) | 0.2783 | 0.4986 | 1.3181 | `design:reread`, `real:reread`, `baselines:reread` (the code's projection uses the deciding rates; at the measured re-read rates the re-read phase is 138.5 h not 147.6 h, 6 % lower) |

Table gate plus prune: `table:design` + `prune:screen` wall = 10.065 s. World load: `world` wall = 636.18 s
(projection adds world x (w+3)/2). Units recovered from the file's own projection rows by inverting `project`:
**screen = 2,080 units** (16 seeds x 130 starts: stride 8 on the calendar, `screen.start_stride` in the block) and
**deciding = 16,544 units** (16 seeds x 1,034 starts). Re-read = 64 seeds x 1,034 = 66,176 units; plateau seeds
16 x 1,034 = 16,544 units. Check: my reconstruction of the declared survey gives total 1,502 h at one worker, the file's
`projection total:w1 hours` = 1502.26 (re-read phase 147.6 h and plateau 414.8 h match the file exactly).

**Cost of one reading, one worker:** screen reading 0.50 h; deciding reading 3.75 h; re-read reading 15.0 h; a plateau
neighbour reading (design arm only, no real path) 1.38 h.

**Fixed floors that no narrowing removes (the four baselines are run once per protocol):** screen 0.90 h + deciding
6.88 h + re-read 27.5 h + plateau seeds 6.88 h = **42.2 h at one worker, 21.1 h at two**, before one design is read.

**The proposal (primary).** Open levers: schedule (3), k (3), w (3), risk level S3 with S4 tied (3):
3 x 3 x 3 x 3 = **81 designs**, all fixed levers at the baselines' registered values, T4 = 5, T5 `market`, A11 at 20.
- Screen: the 81 designs at the screen size (16 seeds, stride 8) = 81 x (10.065 + 2,080 x (0.3364 + 0.5242)) s + the
  baselines once (2,080 x 1.5571) = 41.4 h w1.
- Probes: 10 side checks x top 2 designs = 20 screen-size readings = 10.0 h w1.
- Deciding: promote 8 (the draft promotes 32): 8 x 16,544 x (0.2993 + 0.5172) + 16,544 x 1.4978 = 36.9 h w1.
- Re-read: 2 candidates + 2 twins at 64 seeds + baselines = 87.6 h w1 (4 candidates + 4 twins: 147.6 h).
- Plateau: a grid neighbour reading needs a centre plus at most 2 neighbours on each of the 4 ordinal levers: bound 9
  readings a candidate. 2 x 9 x (10.065 + 16,544 x 0.2993) + 16,544 x 1.4978 = 31.7 h w1 (the draft's own rule
  charges the plateau at the space's bound; the true neighbour count at the grid's edges is smaller, so this is an
  upper bound).
- Stress arms (2 per candidate at the deciding size): 5.5 h w1.
- Total w1 = 213.4 h; **w2 = 107.0 h**; w3 = 71.6 h; w4 = 53.9 h; the first worker count at or under 48 h is **5**
  (T(w) = S / w + 636.18 x (w + 3) / 2 s).

| variant (all with 81 designs, 20 probes, promote 8) | w1 | w2 | smallest w for 48 h |
|---|---|---|---|
| 2 candidates, every start (stride 1) | 213.4 h | 107.0 h | 5 |
| 2 candidates, every 2nd start in deciding, re-read and plateau | 132.6 h | 66.6 h | 3 |
| 2 candidates, every 4th start (259 starts) | 92.2 h | 46.4 h | 2 |
| 4 candidates (the draft's number), every start | 303.8 h | 152.1 h | 7 |
| 4 candidates, every 4th start | 114.8 h | 57.7 h | 3 |
| 27-design grid (3 levers), no probes, 2 candidates, every 4th start | 51.9 h | 26.2 h | 2 |

**Does it fit 48 h on the current code with no compiled path (Q-274)?** Not as a strict, every-start design at one or
two workers: 213 h and 107 h. The machine's own row says one worker is 3.36 GB (`machine,peak:at_measured_sizes,
peak_gb_a_worker`), so five workers is not obviously available (`machine,available,gb` at that measurement was 2.41);
the Mac (Q-267) is the other seat. It fits at two workers only with the starts strided by four (46.4 h, 96.7 % of the
budget, no slack) or with the number of candidates and re-read seeds also cut. The stride is the E-365 redesign's
declared "resolution only" cost: it changes how finely the search years are read, not what the held-out test reads.
The two phases that dominate and do not shrink with fewer designs are the baselines on 64 re-read seeds (27.5 h w1) and
each finalist's re-read (15 h each); the cut that matters is the number of re-read readings, not the design count.
A reduction of re-read seeds changes H3-D's calibrated input (`plateau.critical_value(0.05, 44, 16)` in the block); I
did not check what it would need, so treat it as a lead's decision with the power-gate owner.

**Counting** (the grid is declared, so every cell counts): 81 grid designs + 20 probe readings + the plateau and stress
readings the draft already counts; no k is spent by the search (E-204).

## 6. The final check: what fixing does to the held-out pass line

- **CHARTER 3.6 (a):** "held out" means unread by the search's code and *unused by any choice in its declaration
  (lever ranges, volatility units, regime thresholds, schedules, limits, budgets, weights)*. **CHARTER 3.3 (a):** "A
  range drawn from a whole-window row is redrawn on the search years, and its source is entered in the held-out read
  ledger." A fixed value is a range of one point, so a value taken from an answer chosen or judged on 2024+ breaks
  3.6 (a) for that lever unless it is redrawn on the search years.
- **What my recommendation does about it.** It fixes only: T4 (the operator's five minutes), T5 `market` (every
  baseline's convention), A3 `one` (a registered constant), A5 `standard`, A6 5 (a verified rule cap), A7 5, A8
  default, A10 `replace`, A12 0 (registered engine defaults). None of those was chosen by a read of 2024+ outcomes; but
  A5 and A6 were also *judged* against the 2024+ block (D-648, D-638), so they go on the ledger as such. Every
  data-chosen lever stays searched on search years (S1, S2, S3, S4, schedule, and A11 via its probe), so the held-out
  test is as clean for them as it is today.
- **What stays contaminated either way.** The four baselines and the registered stops, rungs and marks (ledger rows
  of draft section 2). The pass line already prints the level as nominal because of this (CHARTER 3.6 (b), last
  paragraph). Fixing the account levers at the baselines' values does not add to that: it puts the same values under
  designs and baselines, so the comparison measures only the trade design.
- **If the lead fixes a data-chosen lever anyway** (A11 at P-14's 20 as "the answer", the all-day window as "the
  answer", a Stage 2 stop width): the sealed 2024-2026 test remains runnable and its level (0.05 / (k (k+1)), k = 13
  per CHARTER 3.7) does not change, but a pass then also credits that setting's whole-window selection, which the coin-seed
  test does not bound (it bounds coin luck, not a lucky or contaminated history; CHARTER 3.6 (f) (i)). The honest
  wording is "a pass at nominal level for that lever", with the lever named on the finalists' row.
- **Clean options remaining** (never authorised by me): (1) NQ from 2026-07-17, the confirmation window: a data
  purchase, the operator's call, read once for carried designs only (CHARTER 3.6 (c), draft section 2 "The confirmation
  window"). (2) More history before 2020 (QuantConnect's free NQ/ES from 2009 needs the operator's setup; or a Databento
  purchase) held by the operator (CHARTER 3.7 "The data decision"). (3) The reverse reading as a description only,
  after the held-out verdict (CHARTER 3.6 (g)).

## 7. What I could not establish, and how to find it

1. **Whether Stage 2's U-family judged blocks read held-out outcomes for the pick or only for the check.** The handoff
   says "chosen on starts in 2020-2023 and judged on starts from 2024" for every family; I did not open the u_*.csv
   files (they hold judged-block rows). The source statement is enough to classify them as contaminated for 2024+.
2. **Origin of "one trade per account per day" (A3).** P-14's file cites D-352, whose own row is about
   hold-to-own-exit. A worker could trace it (D-418's `trades_per_day` note in Stage 2 DECISIONS is the nearest text).
3. **D-08's evidence** ("found by a test") - not stated whether data or synthetic. Cheap to read in Stage 2's
   decision-log row's linked test.
4. **Draft sections 5-16** (the count in section 13, the held-out ledger in section 16, the power gate in section 9)
   were not read. If section 13 or the power gate ties to 512 + 8 x 32 designs or to the surrogate rounds, a grid
   changes those counts; the draft is unpinned so this is an edit, but it needs a red-team read.
5. **A grid cannot show a cliff between its levels** (challenger point 3), and three levels is coarse for k and w.
   A worker could check: on the narrowed space, a 5-level one-lever sweep at the mid cell, at screen size (0.5 h per
   reading, 4 levers x 5 levels = about 10 h w1).
6. **What the data cannot show:** the pass line tests a design against the baselines on one 2.5-year history; fixing
   levers narrows what a pass can say about those levers, not what it says about the trade design.

## 8. What each new piece would need to declare (for a declaration, per the template)

- **The grid search** replaces the Sobol sample and the 8 surrogate rounds (the draft's `survey` and `rounds` blocks and
  its plateau rule, section 6). It needs: the three levels per lever as fractions of the dependent feasible span
  (same draw rule as Q-264's unit coordinates); the schedule's three nested sets; the promote count; the probe list
  and its counting; the plateau neighbourhood on the grid (axes, radius one level); candidates and twins count. Place
  in the lever space: the same space, fewer levers searched; contract-fit constraints of CHARTER 4 unchanged (stops in
  the band, resolution, news, conduct). Journey effect: a design differs from the baselines only in trade design.
- **The one-at-a-time probes** are an adaptive step and must be declared before the screen: the exact lever settings,
  the designs they are applied to (top two by the screen's rule), their count, and that they decide nothing alone but
  can replace a finalist's setting only by the declared rule.
- **A decision row for T4:** the grid fixes L = 5; L = 3 and 2 move to finalists' probes (CHARTER 3.3 (g) wording).

## 9. Proposed TASK_QUEUE line

| Q-279 | Redraft F-13 on the answers on record: narrow to an 81-design grid over schedule, k, w and risk with account levers at the baselines' registered values and ten counted probes; decide the start stride or worker count against the 48 h line (section 5 of the scout note); red-team the redraft before any pin | wt-scout (drafter) | queued, LIGHT | E-365, Q-274 held | light | 0 | NARROWED_SURVEY_SCOUT_2026-12-07 |

## 10. Sources

- `prereg/DRAFT_F-13_topstep_survey.md` (sections 1-4, survey-spec block, lines 1104-1155); `docs/plans/LEVER_TABLE_topstep50k.md`.
- `results/f13_pilot_cost_r10.csv` (rows quoted above); `scripts/f13_pilot.py` lines 381-449 (sizes, protocols) and 659-716 (`project`).
- `vendor/stage2/docs/HANDOFF_NEW_REPO_2026-11-15.md` sections 1.3, 1.4, 2.2, 2.5, 3.1.
- `vendor/stage2/prereg/P-14_a3-brk30-cb20.md` (machine-checked fields; Question; lines 222-238); `P-16_rc-s150-all-nr.md` (fields `development_period`, `data_period`; multiplicity plan; Entry bullet).
- `vendor/stage2/DECISIONS.md`: D-08, D-34, D-266, D-501, D-502, D-504, D-509, D-525, D-527, D-538, D-542, D-544, D-626, D-629, D-634, D-635, D-638, D-639, D-642, D-646, D-648, D-652.
- `DECISIONS.md`: E-134 (2), E-208, E-268 to E-272 (RD-06 to RD-10 declared; RD-08 "never run"), E-297 (2), E-313, E-315, E-365, E-366.
- `CHARTER.md` 3.2, 3.3 (a), (e), (g), 3.5, 3.6 (a)-(g), 3.7, 3.8.
- Cost arithmetic: scratch script `C:\Users\resni\AppData\Local\Temp\claude\197752aa8b2362c7\6f0cd798-5de7-4477-904b-098db415d2bc\scratchpad\cost.py` (reads the file above; not in the repository).
