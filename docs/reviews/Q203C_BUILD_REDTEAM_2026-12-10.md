# Red team -- Q-203c build (per-phase reward-to-risk w), wt/wt-levels 90e09b1 -- 2026-12-10

Target: `git diff master...wt/wt-levels` (merge base ea8aa26; 11 files), built to `docs/briefs/Q-203c_2026-12-10.md`
(E-374 (6); the Q-203b review's m-1 and m-5). Read-only; nothing committed. The brief's framing (what to attack) was
used as a checklist only; every point below was checked against the code, not the hand-back.

## Verdict: **stands with readings**

No blocking finding. Each trade is read at its own phase's w, and three independent statements of the phase agree on
the toy: the policy (a balance table read at the session's start), the race log's recount (`check_phase_rr`) and the
ledger oracle in the test. The one-w default goes down master's path object for object, and the pinned digests are
genuine: I recomputed them on the merge base's code, and they match. The tests can fail; every mutant was run and
killed. The records-marker change weakens no check. The seven minors below are guards and rulings to settle before
per-phase w is wired into a survey. None is reachable today: no survey, screen or reading caller passes `phase_w`.

## Findings

### Blocking

None.

### Minor

**m-1 (minor): the survey's design-keyed caches and ids cannot tell two designs apart if they differ only in
`phase_w`.**
- Where: `extended/survey.py:1836` (table cache), `:1910` and `:1937` (prune report cache, prune audit);
  `extended/survey_reading.py:653` (`design_id`); `Route.point_id` (`survey_route.py:468`).
- What: all of these key on `SS.design_id(design)`. Per-phase w is passed to `design_job` as a separate argument, not
  as a lever of the design dict, so it never enters these keys. Only `Route.design_id` and the provenance carry it.
- What could go wrong: once the combined survey runs per-phase archetypes, an archetype that shares its S-levers with
  another would be served the other's cached prune report. It could then be pruned, or its prune audit passed, on the
  other design's reach.
- Today: nothing reaches this; no survey caller passes `phase_w`.
- Remedy, before the wiring:
  - make the per-phase w a lever of the design dict, or key these caches on `Route.design_id`;
  - add a test in which two archetypes differ only in phase w and get two cache entries.

**m-2 (minor): the screen's table keys read every row at the evaluation's w under a per-phase table.**
- Where: `extended/survey_screen.py:179-182`.
- What: `unresolved_share` reads `t["flat"]`, which `build` sets from the evaluation's w (`survey_route.py:14-15`
  of the docstring; `_phase_masked_problems`). The `kind` used for `pair_share` is read at `aux["rr"]`, also the
  evaluation's w. A funded trade taken at 3R is therefore keyed as if it were taken at the evaluation's 1.5R.
- What could go wrong: a gate key is misstated for every per-phase design.
- Unlike the fast evaluator and the playbook, the screen does not refuse a per-phase table.
- Today: not reachable.
- Remedy: refuse `phase_w is not None` in `route_report`, by name, until the screen states per-phase keys.

**m-3 (minor): the probe check and the policy can read their start balance from different classes.**
- Where: `extended/survey_route.py:379`.
- What: `_check_phase_policy` probes at `funded_start_balance()`, the vendored default class. `policy_for` pivots its
  table on `funded_start_balance(funded_cls)`, A18's class (`survey_runner.py`, per-phase branch).
- Today the two are equal: `PPLock` and `PPElig` inherit `B = 0.0`. A future funded class with another start would
  fail loud, but the check would then be testing a different class from the one the policy uses.
- Remedy: pass the path's funded class to the probe, or assert that the two balances are equal.

**m-4 (minor, a ruling to record): a reactivated XFA gets an opening trade of its own.**
- Where: `survey_route.py` docstring.
- What: the docstring rules that a Back2Funded reactivation "is a new account, with an opening of its own". The
  engine agrees: `levers_path.reactivate` gives it a new index at the default balance, so both the policy and
  `check_phase_rr` ask for the opening's w again.
- Why it needs a ruling: this changes the results of every A12 > 0 design. It is a modelling choice the brief does not
  make, and it is recorded in no decision row.
- Remedy: the lead states it in the merge row, or the family that first uses per-phase w declares it.

**m-5 (minor): the policy knows the phase only from the balance.**
- What: the policy asks for the opening's w whenever a funded balance reads exactly the start (`survey_route.py:346`
  in `probe_states`; the balance table in `policy_for`). That also happens when:
  - a booked trade nets exactly $0;
  - two trades sum back to the start;
  - a trade nets less than half a cent under `cents=True` (`risk_policy.account_state`).
- In those cases `check_phase_rr` refuses the lane. This fails loud, never wrong, and the docstring says so, but it
  can kill a survey unit partway.
- Gap in the tests: the end-to-end test never has an unbooked funded record. On the toy, `log_counts["booked"]`
  equals every record logged, so "a missed or stood-aside opening leaves the opening next" is covered only by the
  synthetic log and the day-3 probe.
- Remedy:
  - add an end-to-end case where a funded account's first offer is stood aside or missed (e.g. a toy day with a
    stand-aside stop);
  - optionally, have the run report how often the refusal fires.

**m-6 (minor): a per-phase design does not require positions to be held to their own exit.**
- What: under a per-phase table, a block's single `exit_t` is the evaluation's w exit. Routing without
  `hold_to_own_exit` or `one_at_a_time` would close a funded 3R position at the 1.5R exit. That is the defect
  D-349/D-351 describe, and it would weaken the cross-account and one-position guards.
- Today: `BaseJob`'s default draws set both switches (`survey_runner.py:327-328`), and the conduct test passes on them.
  But `job_args` does not refuse a per-phase design on a base without them.
- Remedy: in the per-phase branch, refuse unless `hold_to_own_exit` or `one_at_a_time` is on.

**m-7 (minor, note only): the records-marker change is not a weakening.**
- What changed: three exemption lines were removed from `tests/records_marker_exempt.txt`, and the three modules are
  now marked `records`.
- Why the exemptions went: they were voided by the digest of the package code the modules use, which this branch
  changed.
- Why this is safe: a `records`-marked module still runs in the full fast tier (`-m "not slow and not heavy"`) on
  every code commit. The marker only adds it to the records-only tier (`scripts/pre-commit:570-583`). This is the
  E-371 fail-safe, with E-374 (1) and (6) as precedent.
- Other guards: none of the three modules is in `tests/quarantine.txt`. `tests/test_records_marker.py` passes on the
  branch (run).
- Cost: records-only commits now also run `test_survey_parallel.py`, which has run-to-finish tests, and two other
  modules.
- Separate issue: the records tier already ran 1:12 to 1:46 h in the verdict log (e.g. 2026-12-09, 6390 s), far past
  E-384 (6)(c)'s 10-minute alarm. That was the case before this branch and is flagged separately, not here.
- Remedy: none required now. If records-commit time matters, re-measure the three modules by Q-270's procedure later.

## What I tried that found nothing

- **Each phase's w on each trade.**
  - `PhaseW.of` and `allowed` give the right w per phase.
  - `policy_for`'s table is `(-NO_LINE: after; start: opening; nextafter(start): after)`, and paid accounts get the
    after's w.
  - `AccountingDraw` allows only the account kind's own w. `check_phase_rr` recounts booked records per account.
  - Run on the toy, `phases` gave: 1622 booked trades (1032 evaluation, 61 openings, 529 after). The oracle,
    `policy_rr` and `race_R` all agreed with the phase, and the accounts crossed every boundary.
- **The race at the phase's w.**
  - `facts` carries a kind at every phase w. `_decide` calls `set_risk(dec.risk, dec.rr)`. The router's holds
    (`three_way_baseline.hold`, vendored `exits_by_rr`) read the exit at that R.
  - `check_block_times` checks `exit_by_rr` at every phase w.
  - The walk is column-wise per R (`design_trades.build_trades`), and the time limit does not depend on R.
- **Look-ahead.**
  - The phase comes from `account.B` at `_decide` (D-147: the session's start), before any alert, and A3 `one` is
    required.
  - The D-334/D-335 close-time pre-decisions read only that close's state.
  - Nothing reads a later trade.
- **The one-w default.**
  - Every new branch is gated on `pw is None` or `pw is not None`.
  - `phase_w_of` returns None for one w, so `design_id`, args, policy and table are unchanged.
  - `one-w` ran and was object-equal.
  - The pinned `MASTER_DIGESTS` were recomputed by me on a scratch export of ea8aa26: equal. No code changed between
    the pin's 12ae7b2 and ea8aa26, and master since ea8aa26 adds only `tests/test_ts15_seed.py`.
  - The playbook's new `len(rrs) > 1` refusal cannot fire on the survey's one-w policy, whose legs share one w.
- **The tests can fail.**
  - All 7 mutants were run and killed, including "opening = first session" and "after w on the opening", by the
    engine checks and by the oracle with every module check bypassed.
  - The paid mutant is killed by the probe check only, as the code states.
  - The m-5 router test was killed in its mutant (2669 direct calls, 0 through the wrapper).
  - The 18 in-process tests pass.
- **Other refusals.**
  - The pnl channel stays refused (`own_ws` has more than one w, so `pnl_channel_is_own` is False).
  - A3 `all` and `cap`, the fast evaluator, the playbook and the one-w policy on a per-phase table are all refused.
  - A w the phases do not declare is refused, both by the leaf check and by the state-R check.
- **The m-1 docstring.** Checked against `check_sizing`/`registered_sizing` (the room cap is on combine only):
  accurate.
- **Seeds, held-out years, vendored code.**
  - No new seed literal; the child uses `RC.coin_seed()`.
  - No bar is read: synthetic world only, and nothing from 2024-01-02.
  - No file under `vendor/` is changed.
  - Nothing is written to `results/`.
- **Edge case.** A `PhaseW.evaluation` within `RR_TOL` of S2 but not bit-equal walks a duplicate label. This is
  harmless (same floor(R x stop)) and not reported.

## What I could not check

- The 4-path identity (`identity/stage2_identity.py` under `run.lock`), the golden snapshot and the screen identity.
  These are heavy, and I take them from the hand-back.
- The tip's fast-tier verdict line.
- A per-phase design on real bars, and the combinations per-phase w + A17 and per-phase w + A12 end to end. Specified,
  not run: one toy unit each with `phase_w=PHASES`, `a17="floor"` and `A12 = 1`. That is light, about 20 s each on
  `tests/survey_runner_child.py`'s world. Assert the ledger oracle (with reactivations keyed as new indices) and
  `check_phase_rr`.
