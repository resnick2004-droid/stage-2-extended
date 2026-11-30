# Red-team read: F-13's runner, cross tests and playbook writer (wt/wt-fs2 at 46571e3), 2026-11-29

Scope: the build before merge (E-290 (6)). I read `git diff master...wt/wt-fs2`, focusing on the last commit
(2e60814..46571e3: `extended/survey_runner.py`, `extended/survey_playbook.py`, `extended/survey_parts.py` 304-324,
`tests/survey_cross_child.py`, `tests/survey_runner_child.py`, `tests/test_survey_cross.py`,
`tests/test_survey_runner.py`, `tests/test_survey_playbook.py`). I read it against master's E-313, E-315 and E-317 in
full, the F-13 draft on wt-fs1 (head items 2-3, the lever rows 370-411), `docs/plans/LEVER_TABLE_topstep50k.md` and
the vendored engine it calls. The brief listed the worker's mapping claims and said which A3/A18 points the lead had
ruled. I treated the claims as things to test, not as findings, and re-derived each mapping from the code.

## Verdict: **BLOCK**

There are three blocking findings, all on the playbook and the out-of-room end:
- the playbook's C-1 and routing rules are not the engine's, and its refusing test cannot see the difference;
- the playbook page leaves out the design's account-policy values and the components' parameters;
- the engine's out-of-room end reads the minimum stop over the whole replay window, which is a look-ahead for
  range-scaled stops.

The runner's mapping, the cross tests (a), (b) and (c), the sizing refusals, the flip refusal, the policy-read call and
the route-only engine access all hold. Their minors are below.

## Blocking findings

### B-1 (blocking): the playbook's out-of-room end and stand-aside are not the evaluation's, and the refusing test cannot tell them apart

- **The playbook's rule.** `extended/survey_playbook.py` 27-29, 121-124 and 217-218 say a room-capped evaluation ends
  (`out_of_room`) when the room buys no micro **at this trade's stop**. The page prints "then at most the whole micros
  the room above the floor buys (none: the account ends)". Stand-aside is "no trade".
- **The engine's rule** (the registered fidelity, `vendor/stage2/config/fv3_corrected_portfolio.yaml` 149-150, D-318):
  - `TierSizedDraw.out_of_room` (`vendor/stage2/propedge/campaign/sizing.py` 465-488) ends the account only when the
    room is below the **smallest stop's risk a micro offered at its R anywhere in the log**.
  - Otherwise, under `route_able: True` (`extended/survey_runner.py` 137), `SharedDayDraws` passes the trade to the next
    longest-waiting account whose `can_take` is True (`shared_days.py` 252, 378-383; `sizing.py` 490-512). The account
    stays alive and waits for a narrower stop.
  - The build's own C-1 test encodes the engine's rule, not the playbook's: `tests/survey_runner_child.py` 239-267 checks
    room < the table's smallest stop risk.
- **The provenance label is also wrong.** It says A15 is "held at 'longest_waiting'" (`survey_runner.py` 83, 294). The
  config calls the rule that actually runs "able", which is "not 'longest_waiting'" (yaml 150). Neither the page nor the
  provenance says that a trade one account cannot take goes to another account.
- **Why the test cannot see it.** `log_problems` (`survey_playbook.py` 268-301) loops over `taken` only (278), the
  booked trades. A trade the engine passed over, stood aside, or left unsized never reaches the check, and neither does
  an account the engine kept alive. I ran two mutant writers on the build's own toy (`playbook` section of the child,
  three lanes, 1,644 booked trades, all three states present):
  - one that never stands aside;
  - one that never ends an account out of room.
  Both give **zero problems**. The build's mutant set (`state_blind`, `room_blind`, `tier_blind`, `ceiling_blind`,
  `stop_rounds_down`) covers only branches that booked trades exercise.
- **The failure this allows.** Take a combine whose room lies between the smallest stop ever offered and today's
  trade's stop. The playbook tells the user to end the evaluation. The evaluation keeps it and routes the trade to
  another account. The carried playbook then buys more evaluations than the design tested, and pays its subscriptions,
  which moves P, cost and bankroll. Nothing fails. (On this config the stand-aside cannot bind: its cost floor of 45
  ticks equals S1's stop floor and its share is 0. So the stand-aside half is inert today but just as untested.)
- **Remedy.**
  1. State the engine's rule on the page: the longest-waiting account that can take the trade takes it, and an account
     ends only under the out-of-room rule as settled under B-3.
  2. Build the refusing test on every **offered** decision, not on booked trades: the engine's `can_take`, stood-aside
     and unsized outcomes and its out-of-room ends (from `TierSizedDraw.last_trade`/`stats`, or a spy on `can_take` and
     `out_of_room`) against the playbook's.
  3. Add the two mutants above (never stand aside; end at this trade's stop) to the kill list.
  4. Correct A15's provenance to the routing that runs.

### B-2 (blocking): the page does not carry the design's account policy or its components' parameters

- **Account policy.** `write` sets `Playbook.policy = dict(job.provenance)` (`survey_playbook.py` 200), and `render`
  prints it (231). `job.provenance` is `RUNNER_MAP`'s **descriptions**, not the design's values
  (`survey_runner.py` 293-295). I rendered the toy design. Its "Account policy" section reads, for example:
  - "A7: path: max_concurrent_combines -- the vendored argument";
  - "A10: levers: house (survey_replay.levers_of)";
  - "A12: levers: reactivations, their fee and window".
  There is no number of evaluations or seats, no budget, no house rule, no reactivation count, no payout path, no
  first-request rule and no price path.
- **Components.** `Component.params` (the RL3 level kind and cutoff) and T6's limit life are never rendered
  (`render`, 207-213).
- **No test reads any of it.** The page test checks only component names and two execution sentences
  (`tests/survey_runner_child.py` 418-424).
- **The failure this allows.** A carried playbook that a user cannot follow as the design tested, on every A-lever that
  moves the journey. My toy run moves each of A3, A5, A6, A10, A11, A12 and A18. This is the same class as E-308's
  V3-B1, the contracts left out of the playbook.
- **Remedy.**
  1. `write` takes the design's values: each searched and held lever's cell, plus its meaning in the user's terms, for
     example "A7 = 5: at most 5 evaluations running at once".
  2. Render every component's parameters and T6.
  3. Add a test that fails if any searched lever's value or any component parameter is missing from the page, with a
     mutant page that drops one.

### B-3 (blocking): the out-of-room end reads the narrowest stop of the whole replay window, so a design's end decision uses future volatility

- **Evidence.** `_min_offered_rpc` (`sizing.py` 465-481) takes the minimum risk a micro over every trade of the draw's
  log. In the survey's replay that log is `blocks[start:start+horizon]` (`extended/survey_replay.py` 87;
  `three_way_baseline.simulate`), so it includes every day after t. `out_of_room` reads it at each session's start
  (`extended/levers_path.py` 1031-1036).
- **Why it is not paired.** For the baselines the stops are FV3's fixed rungs, so the minimum is a constant known
  beforehand. For a survey design the stop is k x T(d) (S1), so the minimum depends on the lowest-volatility day still
  to come.
- **The failure this allows.** Take an evaluation whose room lies between S1's stop floor (`lever_space.stop_caps()`,
  45 ticks) and the window's narrowest stop. The engine ends it at once, freeing the seat and saving its rebills,
  because it "knows" that no narrower stop will come. A causal rule would keep it waiting. The error favours the designs
  over the baselines, so the comparison is not under one convention. It also cannot be put in a playbook (B-1).
- **This is vendored Stage 2 D-318 behaviour.** It reaches F-13 because S1 makes stops depend on the day. The engine is
  not to be edited.
- **Remedy (the lead's ruling).** Either:
  1. a causal end for range-scaled stops: the room below the risk a micro of the smallest stop the design can be
     offered, S1's floor cap, which is known before any read. This is passed to the draws (for example a pre-filled
     `offered_cache`, which `TierSizedDraw` accepts) by an adapter with its own identity. Or:
  2. a ruling that D-318's window minimum stands, with its effect measured. On the search years only, count the
     out-of-room ends where the two rules disagree for a 64-design sample. That is one light-to-medium run, specified
     here and not run.

## Minor findings

- **m-1 (minor): the joint cap is lifted in every design, and that is not labelled.**
  - `survey_runner.py` 281 passes `max_total_accounts=None`, and the test pins it (`survey_runner_child.py` 145-146).
    The baselines run at 5 (`scripts/h4_rebaseline.py` 809).
  - This follows RD-03 2.2's lever ("the joint cap lifted"), which A7's row cites. But neither `RUNNER_MAP`, the
    provenance, the draft nor the lever table names it.
  - Remedy: one line in `RUNNER_MAP` and in the provenance, and a sentence in the draft's A7 row.
- **m-2 (minor): A3 is read twice, and the policy that runs is not the policy checked.**
  - `prepare` checks the job's policy (365), then builds a new one from `job.design.get("A3", "all")` (373-374). The
    default `"all"` is a silent fallback.
  - No test runs `prepare` at A3 `one` or `cap`: the mapping test reads `design_job` only.
  - The code is right today. My run gives at most 1 trade an account-day at `one`, against 3 at the base.
  - Remedy: read A3 from the job's own policy or protocol, with no default; call `check_policy_reads` and `refuse_flip`
    on the policy that runs; add a test of `prepare` at `one`.
- **m-3 (minor): A9 and A19 are not checked against the design.** `DECLARED_READINGS` (86) are applied but never
  compared with the design's A9 or A19 (`job_args` 251-255), so a design carrying A19 `half` would run as `max` in
  silence. Remedy: refuse a design whose A9 or A19 differs from the declared reading.
- **m-4 (minor): the cross child's docstring claims controls its code does not run.** `controls()` docstring
  (`survey_cross_child.py` 188-189) claims "A4 standard's subscriptions are not naf's" and the A4 `naf` with A12
  refusal; the code (190-198) checks neither. I checked both:
  - A mutant `job_args` that ignores A4 is caught by (a)'s naf-price check on both house cells.
  - The naf x A12 refusal is `lever_space.py` 886.
  Remedy: add both controls, or correct the text.
- **m-5 (minor): (c) has no planted mutant for two of (a)'s counters.**
  - No planted mutant makes `house_fees_not_ahead` or `house_closes_not_ahead` fire.
  - I planted one: the purchase loop's house-money check removed (`levers_path.py` 1497). Both counters fire on every
    crossed house cell. `house_purchases_after_trigger` went from 0 to 74-205 under `house_stop`.
  So the counters do bite. Remedy: add that mutant to (c). Add `house_purchases_after_trigger == 0` under `house_stop`
  to (a): it is the direct check of the stop rule under a crossed inventory.
- **m-6 (minor): admitted crosses outside E-317 (2)'s three levers have no cross case.**
  - A5, A6, A11 and A18 crossed with A10 or A12 are admitted by the space but have no cross case. (A6 = 1 appears only
    inside the A8 toy.)
  - I ran seven such crosses on the cross child's binary toys, two seeds each: A18 `lock` x A12/A10, A5 `consistency`
    x A12/A10, A11 = 1 x A10/A12, A6 = 1 x A12 = 2. All three counters stayed zero, cash and fees reconciled to 0.0,
    and nothing crashed.
  - Remedy: the lead rules whether E-317 (2) covers these vendored arguments. If it does, add them to `PAIRS`.
- **m-7 (minor): the path's seed has no declared role.**
  - `base_job(seed=...)` takes any integer (141, 153). It becomes `args["seed"]` for `SharedDayDraws` and the path,
    the same for every lane.
  - The tests pass the tests' role's one value as the job seed, the race's coin seed and the Sobol sampler's seed
    (`survey_runner_child.py` 60-61, 107, 126, 211).
  - Test-only, but the survey's call (not built) must bind it.
  - Remedy: derive it from a declared role, or show it inert (two seeds, identical records), before the survey's call.
- **m-8 (minor): `run_unit` lets non-race outcomes through.** It forwards `**kw` and refuses only
  `outcome="vendored"` (417-418). `"as_walked"` and `"rebooked"` reach `route_simulate`. Nothing calls them, and the
  survey's reading (`__call__`) is unbuilt. Remedy: refuse every outcome but `"race"` in `run_unit`, and give the
  beside readings their own named function.
- **m-9 (minor): the third account state is the worker's own substitute.**
  - The draft (head item 2) and E-313 (2) name three states, one of them "the daily limit binding". E-315 (4) struck
    the daily-limit state.
  - The build substitutes `eval_ceiling` (`survey_playbook.py` 53). It is sound: present 303 times, its mutant killed.
    But it is not on record.
  - Remedy: the lead confirms it in the row that merges, and the draft's text follows (E-315 (5)).
- **Not re-raised (per the brief):**
  - A3 `one` read per trading day and `cap` read as the evaluation's D-313 cap only (`survey_runner.py` 23-26, 69-71);
  - A18 `lock` being a no-op under A5 `consistency`. My run confirms it: identical to A5 `consistency` alone.
  I found no row on master (E-313 to E-320) recording these rulings. The merging row should carry them.

## What I tried that found nothing

- **The build's tests, with a time limit.**
  - `tests/test_survey_cross.py`: 2 passed in 25 s.
  - `tests/test_survey_runner.py` with `tests/test_survey_playbook.py`: 20 passed in 132 s.
- **Cross test (c): each kill is real, not a crash.** Each of the five planted mutants is killed by its intended check:
  - fees by kind, plus cash against fees;
  - "house money never triggers";
  - fees by kind, cash against fees, and (b)'s `total_fees`;
  - `max_running` 1 is not 7;
  - "no evaluation bought while a pass waited".
- **Cross tests (a) and (b) are not vacuous.**
  - (a): every pair triggers both levers on every seed.
  - (b) compares `levers_path` (its Q-119 lines live because the counters are on) with the vendored function, every
    field. (b)'s second form compares `route_simulate` with levers against levers None.
- **Mapping, end to end** on the route's toy: A3 `one`/`cap`, A5, A6, A10, A11, A12 and A18 each move the run. Taken
  trades, purchases, payouts and fees differ from the base. The only no-op is A18 under A5 `consistency`.
- **Mapping, against the source.**
  - A8's direction matches `lockstep.py` 2100.
  - A4's prices are the ledger's.
  - A11's window is in trading days, matching D-501's sessions (`levers_path.py` 878-880).
  - `trades_per_day`, raised to the table's busiest day, is a slot capacity only (`session_slots`, `_capped`), so it is
    not a whole-sample tuning.
- **Sizing.**
  - `check_sizing` compares every field with `score_fv3_grid.sizing_rule` on the registered config, and it bites on a
    toy sizing.
  - `room_cap` and `stand_aside` are set in 64 of 64 sampled designs.
  - The race's accounting refuses any draw but `TierSizedDraw` (E-315's citation).
- **Item 3.** The flip leaf is refused by name before the table is built. The R check comes before the facts. The
  static scan and its three planted bypasses work. The stress arms equal H4's `ARM_SPECS` text and reach the race.
- **Look-ahead in the playbook writer.** None found.
  - `write`/`render` read only the job.
  - `log_problems` reads per trade only its state at placement: `balance_before`, `floor`, `room` (checked equal to
    balance less floor), and the session-start balance (the first booked trade's `balance_before` that day, which is
    the engine's `begin_session` balance).
  - It reads the route's T(d) by the trade's day.
  - No exit and no later trade of the session is read.
- **Held-out guard.** `prepare` goes through `SR.build`, which calls `check_search_days` (`survey_route.py` 458), so
  the runner refuses any day after the search years.
- **Seeds.**
  - Every seed in the new tests derives from the survey build's tests' role (`survey_parts_world.derived`, stream 2 for
    the cross child, distinct from the world's 0 and 1), or from `survey_seeds.issue` of that role.
  - There is no new literal seed in the new modules.
  - Nothing from H3's or H3-D's roles. (No seed value is quoted here.)
- **Hygiene.** No vendored, result, record, config or prereg file changed (`git diff master...wt/wt-fs2 --stat` on
  those paths is empty), and the worktree is clean. Neither new module opens a file or a bar. The tests use synthetic
  bars only. I read no NQ, and in particular nothing from 2026-07-17.

## What I could not check

- **The size of B-3's effect on real stops.** It needs the search years' run; the run is specified in B-3's remedy.
- **Earlier commits on the branch.** 94f4d40 and 40c4ab4 (`survey_replay.py`, `survey_seeds.py`, the space and gate
  changes) are in the branch diff. I read only what the new pieces call: `levers_of`, `replay`, `simulate`,
  `uncrossed`. If no one has red-teamed those commits, that read is still owed.
- **Whether the S1 file and `stop_caps` match the pinned values.** The toy uses the route world's S1 stand-in.

All probes were synthetic, light, and run from `scratchpad/rt/`: `probe_cross.py`, `probe_pb.py`, `probe_sa.py`,
`probe_house.py`, `probe_moves.py`.
