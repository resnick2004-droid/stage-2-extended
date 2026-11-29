# Red team, third read: `prereg/DRAFT_F-13_topstep_survey.md` (wt/wt-fs1 adb676b), 2026-11-28

**Verdict: must be re-declared (BLOCK): one blocking finding and five minor ones.** This is the last cycle, so the lead
rules; section 2 states exactly what the ruling needs to settle. B-1 and B-2 are answered. B-3 is answered for the
stop, but not for the contracts.

- **V3-B1 (blocking):** the playbook's contract count leaves out the account's state, and its refusing test compares
  against the route, which holds no contracts. So the contracts half of "the carried playbook is the design tested"
  cannot fail its check.

**What I read.**
- The draft at adb676b. Its LF sha256 (from `git show`, CR stripped) is
  `f5316b8447607b917ed2c8c6bed05c48d5e3992dfef1004d4437fa8ebbcc371c`, which **equals the worker's value**. The worktree
  is clean at adb676b.
- `git diff af99a8e adb676b` (the draft and `tests/test_f13_draft.py` only), and a line diff of 385e6be against
  adb676b.
- The second read, and E-299, E-301 (2), E-305 (5) and E-306, one row at a time.
- On master (dd101d3): `extended/wave42.py` (`DIMENSIONS`, `unit_scores`, `composite_per_seed`, `_z`),
  `extended/wave42_r2.py` (`OVERRIDES`, the rebinding), `extended/three_way_stats.py` (`Dimension`, `composite`,
  `mcdiarmid`, `fallback`), `extended/survey_route.py` (docstring, `route`, `_slot`, `stop_on`, `PNL_READERS`,
  `RL3_PARAMS`), `extended/survey.py` (`read_design`, `read_all`, `plateau_step`, `choose_finalists`),
  `extended/plateau.py` (its refusal handling), `extended/modes_rules.py` (`size`), `extended/lever_space.py`
  (`state_risk`, `latency_cells`), `extended/router.py` (docstring), `extended/walker.py` (`slot`),
  `extended/features.py` (`load_calendars`), `extended/s1_range.py` (`LEVER_SESSIONS`) and `extended/playbook.py`
  (`COMPONENT_KEYS`).

**About the brief.** It is neutral. It names the rulings and asks for a status per finding. I took no status from it:
each finding below was checked against the text and the merged code.

**What I did not do.** I quote no seed value: seeds are named by role. I type no result number. I read nothing under
`vendor/stage2/data/`, no result file, no outcome column, and no NQ from 2026-07-17. I did not load
`results/s1_range.csv`.

Line numbers are the draft's at adb676b.

---

## 1. The second read, finding by finding

| finding | status | the draft's answering line |
|---|---|---|
| **B-1** c_u in one unit system; the composite named | **answered** | 762-779: "**Delta-hat, declared** ... `wave42.composite_per_seed` ... the weighted mean of the **per-unit** clipped z"; the mapping: "a_d = lo_d and **r_d = hi_d - lo_d, the pinned caps' span**", a "lower" dimension entering as lo_d + hi_d - x_d(u), B-5 per unit; c_u "= **the sum of 1[u in E_{h_d}] times 2 w_d / (J \|E_{h_d}\|)**"; the fallback 2 / (J \|E_63\|); the build's refusing test, item 11 (89-92); row 748 says the same. Checked against the code (section 4) |
| **B-2** one rule for a `RouteRefused` | **answered** | 569: "every route refusal, at any point of the declared space, **stops the run as a defect** ... never recorded as a refused or infeasible cell, never scored, and never narrows the space"; 72: "a refusal stops the run"; 57-59: the synthetic reachability check. The old line and its test are gone (`test_v2_b2_...` asserts the absence). How wide the check is: minor n-3 |
| **B-3** the playbook states the evaluated stop and contracts | **partly answered** | 48-56: the stop is answered (T(d), k x T(d) half up, at least one, stand aside outside `stop_caps()`, a refusing test against the route). **The contracts are not:** "the contracts from S3 or S4 and S5 at that day's stop" and the test "equal to the route's". Blocking V3-B1 |
| m-1 k_max counts T7 | **answered** | 743: "23 + 4 x 10 + 11 = 74 at most; **75 is kept as the declared bound**", T7 named among the held levers; `test_k_max_is_the_loaded_spaces` skips T7 and asserts 74 |
| m-2 the major-news calendars' years | **answered, one residue** | 165 adds `release_days_0830_2026.csv`, `fomc_statements.csv` and `fomc_statements_2026q3.csv`; 489 names all five files "for the search years and the held-out years alike", BEA "covering 2020-01-02 to the end of the development window and nothing later", and "the count refuses any day its calendars do not cover". Line 487 still names only the two search-year files: minor n-1 |
| m-3 W42-R2 merged and pinned | **answered** | 19 and 39: E-299, `5ae351d`, three sha256s, each equal to E-299's |
| m-4 "declared before H4 is read" | **answered** | 736: "**its added floor's form was set after P-14's early-look figures were seen**"; 739 qualified the same way; no unqualified claim remains |
| m-5 S1's supply wording | **answered** | 79-82 and 373: `run_clean.py --supply`, "never a read in place"; the cited-hash comparison kept as the item to build |
| m-6 E-301 (2) in the ledger | **answered** | 322, in leak-clause form, with E-301's own classification (it matches the row) |
| m-7 RL3's parameter keys | **answered** | 716: `{"kind": "pd", "cutoff": "<...> the build's: walker.slot(14, 30)"}`. `walker.slot` is a CT time on the trading-day clock (`walker.py:131`), so this is 14:30 CT, the route's integer slot |
| m-8 the flip-leaf refusal; the readers tuple whole | **answered** | 66-71: the tuple quoted whole, equal to `survey_route.PNL_READERS`; "it **refuses a flip leaf by name** before the job is built", with a mutant |
| m-9 "moves no expectation" | **answered** | 201: "moves no trade's expectation, only the spread of outcomes through the contract (which does move the journey's composite)" |
| m-10 three loose phrases | **answered** | 469-470: the departure from O-4 stated; 489: "no flip trade is in the space"; 488: "the house's enforcement for Topstep's accounts ... not a Topstep rule" |
| m-11 RL3 past its window | **answered, one wording slip** | 436-439. It attributes the rule to "an account is busy"; the chain is firm-wide: minor n-2 |
| m-12 the gate's planted neighbours; "screen" | **partly answered** | 845: "**the planted design's neighbours planted with it** (equal to it within the plateau's tolerance ...)", which leaves a range (minor n-4); 833: "deciding-size reading" |
| m-13 role letters; the gate's fresh block; the twins' indices | **answered** | 942-948: `SEED-0` to `SEED-6`; 809: "a fresh H3-D part id registered for the successor declaration"; 993: the twins on the re-read indices, paired |

---

## 2. Blocking finding

### V3-B1 (blocking): the playbook's contract count leaves out the account's state, and its test's comparator holds no contracts

- **Where.** Head item 2, lines 52-56: "and the contracts from S3 or S4 and S5 at that day's stop
  (`modes_rules.size`) ... **a refusing test holds the playbook's stop and contracts equal to the route's, day by day,
  on synthetic bars** ... so **the carried playbook is the design tested**". The lead's ruling E-305 (5) B-3 has the
  same wording: "a build item ties the playbook to the route day by day".
- **Evidence.**
  - The route sizes nothing. `survey_route.py:20-26` passes S3 to S5 on to the firm path unchanged ("returned
    unchanged in `Route.firm_levers`") and notes "the contracts derived downstream". `stops()` and `stop_on` give a
    stop or a stand-aside reason per day, never a contract count. So "equal to the route's" has nothing to compare for
    contracts.
  - The evaluation sizes each trade at **the account's state at that trade**. `modes_rules.size(st, r, s, mix, ...)`
    (`modes_rules.py:340-385`) takes the smallest of four counts:
    - the dollar risk r (S3 in the evaluation, S4 when funded);
    - the allowance (`st.micros` / `st.minis`, the scaling plan's tier for the balance);
    - **the room**, `floor(st.room / (s x tick value))`, which is D-313's cut;
    - the daily limit, where one binds.
  - It then stands the trade aside by D-212 and D-272 (`share_ok`, `floor_ok`).
  - `lever_space.state_risk`'s docstring (715) names the same "base's cuts".
  - Section 3's C-1 paragraph (418-420) adds that a zero-contract size at a positive room ends the account.
  - None of these inputs depends on the day's stop alone. "At that day's stop" states one input of five.
  - The route also stands a day aside when T(d) is undefined (`no_trail`, `survey_route.py:49`), and NY AM and NY PM
    read `ny`'s trailing range (`s1_range.LEVER_SESSIONS`). The item says "the day's T(d)" and lists only the caps'
    stand-aside.
- **The failure it allows.**
  - A finalist is carried. Its funded account is near the floor: little room left, S4 above it.
  - The evaluation sized that trade by the room cut to a few micros, or ended the account under C-1 at zero.
  - The playbook, built to the text, prints "contracts from S4 and S5 at today's stop" and gives the full S4 count.
  - The user trades it. A stop-out breaches the MLL, an outcome the evaluation never booked.
  - In the same way, a balance in a lower scaling tier gets a size the plan does not allow.
  - The declared test passes. Its comparator, the route, holds no contracts, so it compares stops only. On contracts
    it either compares nothing or compares a state-free size with itself.
  - The verdict "this playbook gives this journey" (line 56's claim) is then not true, and no check fails. That is the
    second read's B-3 failure, left open for the size.
- **What the lead's ruling needs to settle.** Four points, inside the frozen scope. The playbook writer is already a
  build item, so none of them is new scope.
  1. **The contracts rule the playbook states:**
     - `modes_rules.size` at the account's state at the trade: the room to the floor in force (D-313), the daily loss
       limit where one binds, the allowance under `funded_scaling_plan` and the headroom (D-117), and D-212's and
       D-272's stand-aside;
     - S3 in the evaluation and S4 when funded, with S5's mix;
     - C-1's end: zero contracts at a positive room ends that account.
  2. **The stop rule's missing pieces:** the route's three stand-aside reasons (`no_trail`, `below_floor`, `above_cap`),
     with T(d) read per session as `s1_range.LEVER_SESSIONS` reads it (`ny` for NY AM and NY PM, each overnight
     session its own).
  3. **The refusing test's comparators:**
     - the stop, against the route's `stops` per session and day (as now);
     - the contracts, against **the firm path's taken-trade log, per trade** (its per-trade `contracts`, as
       `three_way_baseline.py:445-450` already reads them), never the route.
     - The test runs on synthetic bars and synthetic accounts in at least three states: near the floor, in a lower
       scaling tier, and with the daily limit binding.
     - A mutant writer that prints a size without the state must fail it.
  4. **Whether the ruling is a reading or a re-declaration.** My label is blocking because the fix changes a declared
     check's comparator and a declared playbook rule. The lead decides whether the ruling's text enters the file
     before the pin as a correction under E-305's last-cycle rule.

---

## 3. Minor findings

Each is fixed and only its diff is checked. None changes a declared rule or a number.

- **n-1 (minor), the void calendar's row still names only the search-year calendars** (line 487).
  - The row cites `release_days_0830_2009_2025.csv` and `fomc_statements_2020_2024q1.csv` "as
    `features.load_calendars` reads them".
  - `load_calendars` reads all five files (`features.py:347`, 355), and line 489 now names them.
  - The search is unaffected: its years are inside the two files named. The citation is incomplete for the held-out
    door, which must hold this calendar equal.
  - Fix: name the five files, as 489 does.
- **n-2 (minor), the busy rule is the firm's, not an account's** (line 438).
  - The text says "the router's rule that an account is busy until its last working stretch ends".
  - `router.py:9` says each firm's day is chained "one position (or working order) at a time across the firm"
    (`components.schedule_day`; D-429). The route's docstring (`survey_route.py:36`) says the same.
  - The playbook's instruction ("skip NY PM alerts while an RL3 ticket or its position is live") matches the
    firm-wide chain, so nothing changes but the attribution.
  - Fix: "the firm is busy (one position or working order at a time across the firm) until RL3's last working stretch
    ends".
- **n-3 (minor), the reachability check is unsized and checks only `route`'s point-level refusals** (57-59, 569).
  - "A large sample" names no size, sampler or seed. The build's unit-test role can seed it.
  - `route` with no bars exercises the point refusals in `route` and `_slot`. The boundary refusals with bars do not
    run there: `check_policy_reads`, `check_taken_rr`, `AccountingDraw`, `reconcile`, `check_caps`, `check_trail` and
    `stop_on`'s tick and rounding guards.
  - Under B-2's rule, a boundary refusal first met in the survey stops the run after the go row. Fixing it changes
    deciding code (U-1), so it closes the search as `defect-on-record` (1057) and costs Topstep's F-HT membership.
  - That is a stall, not a wrong result.
  - Fix: declare the sample's size and seed role, and add a small end-to-end run of sampled points through
    `route_simulate` on synthetic bars, so every boundary check runs before the pin.
- **n-4 (minor), the gate's planted neighbours are "equal ... within the plateau's tolerance"** (845).
  - That phrase admits values anywhere up to the margin, so the plateau stage's power still depends on a choice
    H3-D makes.
  - Fix: "equal to it in expectation (a true plateau)". If H3-D plants neighbours worse than that, it states the
    gap and the power the gate reports is at that gap.
  - This touches power only, not the level.
- **n-5 (minor), the plateau's gate-refused-neighbour rule is not in section 7** (743).
  - `survey.choose_finalists` refuses a candidate when a plateau neighbour is refused by the book or a gate (supply,
    stop band, pair cap, overlap, tier 1; the `except _Refused` around `plateau_step`). That is stricter than section
    7's "accepted when every neighbour read holds".
  - The power gate must model it ("no stage left unmodelled", 846).
  - Fix: add one clause to section 7's plateau rule and to section 9's list of the gate's stages.
  - It lowers power only. It cannot pass a design that should fail.

---

## 4. What I tried that found nothing

- **Hashes.** The draft's LF sha256 equals the worker's value. E-299's three sha256s and `5ae351d` equal the draft's
  line 19. The E-301 (2) row's classification is E-301's own wording.
- **B-1 against the code.**
  - Money (P_B) reads at horizon 63 (`wave42.DIMENSIONS`), which matches the fallback's E_63 and
    `three_way_stats.fallback()`.
  - `unit_scores` applies B-5 per unit, as `np.where(first_pass_days <= W, zd, 0)` on cost.
  - `composite_per_seed` is the weighted per-seed mean of per-unit z over E_{h_d}.
  - `three_way_stats.Dimension` has no direction, so the declared reflection lo + hi - x is needed, and it gives
    1 - z exactly.
  - With a = lo and r = hi - lo, `mcdiarmid`'s `c = w 2 r / ((hi - lo) J n_d)` reduces to 2 w / (J n_d), and its
    `composite` (clip of the mean) equals the mean of per-unit z, because every value is inside the caps.
  - Its `estimate` equals the seed mean of `composite_per_seed`'s difference when every seed has the same starts,
    which `mcdiarmid` enforces.
  - W42-R2 rebinds `composite_per_seed` from W42-R1's code object, and `DIMENSIONS` is not in `OVERRIDES`, so the two
    are one function.
  - The bound is valid under the per-start keying: a unit's values depend on its own coin field only, and both arms
    move with it, hence the 2.
- **B-2 against the code.**
  - `RouteRefused` is not a `_Refused`.
  - `read_all`, `choose_finalists`' re-read and `plateau_step` catch only `_Refused`, so a route refusal propagates.
  - `plateau.check` checks a neighbour against the space before it reads it, so a space-refused neighbour never
    reaches `route`.
  - Two candidate reachable refusals do not arise: `rl3`'s latency cell is `None` (`latency_cells`), as `_slot`
    requires, and every declared session is in `s1_range.LEVER_SESSIONS`.
- **Look-ahead.**
  - T(d) is read from bars closed before the day's 17:00 CT reopen (`s1_range.py:25`), and the route reads earlier
    days only.
  - The cycle adds no quantity read at an alert.
  - `walker.slot(14, 30)` is a CT slot; nothing reads after RL3's cutoff.
- **Leakage.**
  - The cycle adds no held-out read and no held-out date, except calendar files of scheduled event dates, which are
    published in advance and are not bars.
  - The E-301 (2) row is a disclosure, not a read.
  - No `Judged-block reads:` line; k stays F-HT's.
- **Seeds.**
  - I searched the block's ten values, word-bounded, on all 61 refs (`git grep`, anchored to `extended scripts prereg
    tests docs identity config`), in every worktree under `%LOCALAPPDATA%\stage2-extended-wt` (excluding `.git`,
    `data`, `results`) and in the main tree. The only hit is this draft on wt/wt-fs1 and its origin.
  - The renaming changed no value and no role.
  - The successor's fresh gate block (809) is a new H3-D part id, so the stream is not reused.
- **Pairing, limits, peak-picking, count.**
  - The cycle changes no size, index range, limit, weight or margin.
  - k_max is recomputed by the test as 74, under the declared bound 75, and 300 and 1072 still bound.
  - The order rule, the keep rule and the plateau's metric and radius are unchanged.
- **CHARTER 3.10.** Nothing decides on lift. `extended/lift_bound.py` enters the closure only through
  `family_stats.MDL_POWER` (the power target's constant). The pair rule's "zero lift" is a settlement, not a test.
- **Tests.** `tests/test_f13_draft.py` at adb676b: 41 passed (`OMP_NUM_THREADS=1`, no cache provider, a 15-minute
  limit). The worktree stayed clean.

## 5. What I could not check

- **The build items.** The playbook writer, the reachability check, the deciding-bound test (item 11), `survey_parts`
  and the BEA calendar are not built. Whether the taken-trade log of `route_simulate` carries per-trade contracts for
  designs, as it does for the baselines (`three_way_baseline.py:445-450`), is a build question; V3-B1's remedy needs
  it.
- **Reachability with S1 loaded.** I did not route a sample of the declared space, because that needs
  `results/s1_range.csv`. The light check is n-3's: a Sobol sample of the space from `make_space`, through `route`,
  then a few points through `route_simulate` on synthetic bars, in minutes.
- **H3-D.** It is not written, so the gate's plants and replicate counts cannot be read.

**Verdict: BLOCK -- 1 blocking, 5 minor.**
