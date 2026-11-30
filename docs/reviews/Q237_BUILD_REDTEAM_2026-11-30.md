# Red team: Q-237's vectorised Topstep path, the build (wt/wt-verify 354dd9e), 2026-11-30

Target: `git diff master...wt/wt-verify` (b4bf0df, 8f670fd, 354dd9e), read against E-319 (2), E-320 and E-322 (1)-(3).
TB, the reference, is `extended/three_way_baseline.py` `replay` / `simulate` over the vendored lockstep. Read-only; no
heavy run; no bar read; `run.lock` not taken. The brief named no expected answer, and none was used.

## Verdict: BLOCK (the review rule's "does not stand": two blocking findings, a full re-read after the fix)

The fast path matches TB at tolerance zero on everything I could run. That covers:
- 58 branch fixtures, every compared count equal and every declared branch reached on TB's side;
- all 34 logic mutants, each killed by the identity and not by a crash;
- 32 inert options set to non-default values;
- 5 arm combinations the fixtures do not hold, on numpy and numba.

Two parts of the admission are not yet what E-319 (2)(b) and E-322 (2)(a) ask for:
1. **The scan** that enforces the standing audit misses ordinary ways of calling the fast path.
2. **Two implemented branches** have no fixture that can tell them from their absence, and no mutant.

Neither fix touches `extended/topstep_fast.py`, so the identity stays pinned to 8f670fd. The real-job identity queued
under the lock does not depend on either finding and can run as queued (see m-2 and m-3 for two small fixes to its
script that are worth making first if it has not started).

## Findings

### B-1 (blocking): the static scan misses common call forms, so a run can use the fast path unaudited

**Where:** `tests/test_topstep_audit_scan.py` lines 42-44 (`_exempt`), 63 (`ImportFrom ... and node.module`), 73
(only `ast.Call` nodes are read), 105 (`SKIP_DIRS` at any depth). Also `extended/topstep_audit.py` lines 165 / 175
(`Audit.run` passes `logic_mutant` through) and 194 (`close` is never enforced).

**Evidence.** I loaded `findings()` from the test file and fed it synthetic sources (scratch script
`rt/scan_probe.py`). Each of the following returned **no finding**:
- `sim = TF2.simulate; sim(...)`;
- `functools.partial(TF2.simulate, ...)`;
- `ProcessPoolExecutor().map(TF2.simulate, ...)`;
- `getattr(TF2, "simulate")(...)`;
- `sys.modules["extended.topstep_fast"].simulate(...)`;
- `from . import topstep_fast as TF2; TF2.simulate(...)`;
- `from .topstep_fast import simulate; simulate(...)`;
- `importlib.import_module("extended." + "topstep_fast")`.

`_exempt("extended/topstep_runner.py")` is True: any future module named `extended/topstep_*.py` is exempt, not just
the four modules of the path. Any directory named `tests` or `vendor` at any depth is skipped. A script can also import
an exempt helper under `tests/` that runs the fast path with no TB, such as `topstep_admission_checks.run_fast`, and the
scan does not follow the call.

**What it allows.** A runner written the way this repository writes parallel runners slips past the scan, for example:
- `ex.map(TF2.simulate, ...)`, as `scripts/topstep_fast_identity.py` uses `ex.map(_worker, ...)`;
- a module named `extended/topstep_h3d.py`.

Such a runner runs every lane on the fast path, passes `test_no_module_runs_the_fast_path_outside_the_audit`, and its
output is read without the standing sampled audit that E-319 (2)(b) requires "in every run that uses it".

Two more gaps let a run be unaudited even when it goes through `Audit`:
- **The audit is never closed.** A run that never calls `Audit.close()` never meets its declared least lane count. A
  tiny share can audit nothing.
- **A planted defect can run.** `Audit.run(..., logic_mutant=...)` runs a defect, and only the sampled lanes can catch
  it.

**Remedy.** All of it is in the test file and `topstep_audit.py`; `topstep_fast.py` is untouched.
- Flag every **load** of a guarded attribute or name, not only `Call.func`. That covers attributes, names passed as
  arguments, `partial` and `map`.
- Resolve relative imports (`node.level`) against the file's package.
- Flag `sys.modules[...]` and `getattr` with a guarded module or name.
- Exempt by an explicit list: `extended/topstep_fast.py`, `topstep_kernel.py`, `topstep_audit.py`,
  `topstep_coverage.py`, and only the top-level `tests/`.
- Flag an import, from outside `tests/`, of the tests helpers that run the fast path: `topstep_admission_checks`,
  `topstep_fast_checks`, `topstep_identity_smoke`.
- Add a planted control for each of these forms.
- In `Audit`, refuse `logic_mutant` except under the tests role.
- Make the audit refuse on exit, for example as a context manager whose `__exit__` calls `close()`, so a run cannot end
  without its lane-count check.

### B-2 (blocking): two implemented branches have no fixture that can tell them from their absence, and no mutant

**Where:** `extended/topstep_coverage.py` rows `params.decision_inputs_cents` (D-328) and `draws.hold_to_own_exit`
(D-351, "on or off"). `tests/topstep_admission_checks.py` `MUTANT_FIXTURES` (266-301) and `extended/topstep_fast.py`
`LOGIC_MUTANTS` (79-114) hold neither.

**Evidence.** I ran option-level mutants in the build's own style (`topstep_fast_checks.MUTANTS`: the fast path reads
a changed value, TB reads the true one). Scratch scripts `rt/mutant_probe.py` and `rt/hold_probe.py`:
- **Cents off.** The fast path with `decision_inputs_cents=False`, against TB with it on, differs in **0 lanes** on
  every fixture that carries cents (`policy_table`, `room_cap_out_of_room`, `hold_queue`).
- **Exits at R ignored.** The fast path with each block's `exit_by_rr` removed, so positions are held to the log's
  exit, differs in **0 lanes** on `no_strict_hold`, the one fixture for holding without the strict rule.
- **With the strict rule** the same defect differs in 12/12 lanes on `base`, `strict_gap_wide` and `route_not_able`.
  The strict-rule case is covered; holding without it is not.

**What it allows.** Either defect passes every admission check:
- a fast path that reads a policy's dollar inputs unrounded, so a balance at a tier edge carrying float residue
  goes to the wrong tier (D-328's own case);
- a fast path that, without the strict rule, holds a position only to the log's 1.5R exit when its account trades
  another R (D-349/D-351's case).

Only a sampled audit lane that happens to land on one would catch it. The admission says it shows "branch fixtures
covering every rule branch" and "a mutant for each rule". For these two rows a fixture runs the branch but cannot fail.

**Smaller part (documentation, not a hole).** E-322 (1) says "at least one [mutant] per rule". Four ledger fields
the path implements have no mutant: `rules.cons_cap`, `cons_min_days`, `payout_fee`, `require_profit_since_payout`.
My option-mutants show the identity already catches each:

| Mutant | Lanes differing |
|---|---|
| `cons_cap` +500 | 2 on four of the five consistency fixtures (0 on `keep_balance`) |
| `cons_cap` -500 | 2 to 6 on all five |
| `cons_min_days` +1 | 1 to 2 on four of the five (0 on `consistency_blocked`) |
| `payout_fee` +5 | 11 on each of two fixtures |
| `require_profit_since_payout` flipped | 1 each on two fixtures |

`cons_min_days` -1 is caught nowhere, but it is equivalent on Topstep's ledger. With a 40 % best-day share, two
trading days can never qualify: the best day is at least half of a positive total. So it is not required.

**Remedy.** Add the following, all as option-level mutants, so 8f670fd's `topstep_fast.py` stays the admitted file:
- **A cents fixture.** A planted fixture whose day P&Ls sum to a policy tier edge with float residue, for example a
  tier at a sum like 0.1 + 0.2 dollars scaled, and a cents-off mutant killed on it.
- **A holding fixture without the strict rule.** One seat and one Combine, where a funded account at R = 2 (exit at R
  later than the 1.5R log exit) is offered the next trade between the two exits. Kill an "exits at R ignored" mutant on
  it.
- **Four ledger mutants.** Add the four ledger fields to `topstep_fast_checks.MUTANTS`, on the consistency and
  payout fixtures.

### m-1 (minor): the comparison covers the fields the fast path emits, not "every total" TB produces

**Where:** `extended/topstep_fast.py` 453-467 (`_C_FIELDS`, `_F_FIELDS`, `PATH_FIELDS`) and
`extended/topstep_audit.py` 57-60 and 91-109. The field lists are taken from the fast module itself, so a field
dropped there is dropped from both sides.

**TB fields the comparison skips:**
- `CampaignPath`:
  - risk and sizing totals: `trades_sized`, `trades_at_tier_cap`, `trades_unsized`, `trades_stood_aside`,
    `trades_need_exits`, `trades_room_capped`, `intended_risk_total`, `intended_capped_risk_total`,
    `realised_risk_total`;
  - breach counts: `same_day_multi_breach_days`, `max_breaches_in_one_day`;
  - fields that can be derived from compared ones: `max_drawdown`, `max_drawdown_frac`, `payout_gaps`;
  - the series `active_funded_series`;
  - `funded_flips` and `funded_flips_won`, which stay 0 under the refused options.
- `LockstepPath`: `breaches_per_day` and the `purchase_budget` dict.
- Each record's `sizing` dict.
- `BaselineRecords`' counters: `move_trades`, `b_redrawn`, `b_historical`, `be_differs`, `be_unrecorded`, `overlaps`
  (N-5), `rung_alerts` and `fill_failures`.
- The records layer itself (`TF.records_of`). The fast path refuses `tb.budget`, so `rel` / `ahead` /
  `first_pass` / `arrivals` built from fast lanes would come from a new adapter.

The fast path does not produce any of these, so nothing can be read wrongly from it today. But E-322 (3)'s "every
trade, record, total and cash series" overstates the identity. P4's realised / intended-capped risk and the gate's
at-cap share would need their own identity before H3-D reads them on this path.

**Remedy:**
- Take the compared fields from the vendored dataclasses minus an explicit, reasoned exclusion list, so a new field
  fails the comparison.
- Say in the row that the fast path emits no sizing or risk totals.
- Give any records adapter its own identity against `TB.simulate`'s `BaselineRecords`.

### m-2 (minor): the identity script can print HOLDS with an arm or a baseline uncompared

**Where:** `scripts/topstep_fast_identity.py` 91 and 242.
- **Line 91:** an `--arms` name not in `H4R.ARM_SPECS` is dropped silently.
- **Line 242:** HOLDS needs only `total > 0`, so a baseline with 0 compared lanes, or a requested arm never run, still
  ends in HOLDS.

The queued command (default arms, `--workers 1`) is not exposed to a typo. A sample with no units for a baseline is
very unlikely at a share of 0.125 over about 48 month starts.

**Remedy:**
- Refuse an unknown arm.
- Print HOLDS only when every requested baseline x arm has compared more than 0 lanes and none differ.

Any exception or refusal inside the loop crashes the run before the exit line, so no HOLDS is printed then.

### m-3 (minor): the identity script's rate pass is uncompared, the allow-list says otherwise, and a difference prints H4-B values

**Where:** `scripts/topstep_fast_identity.py` 171-198 and 147; `tests/test_topstep_audit_scan.py` 33-36.

**The rate pass is uncompared.** It runs the fast path on all `H4_J` lanes at each search year's first start with no
TB beside it. The allow-list entry says "every lane it runs on the fast path is run on TB and compared at tolerance
zero (a full audit, not a sample)", which is false for this part.

**Its figures are fast-path readings taken before admission.** E-322 (2)(e) prices text 4 on "H4-B's baselines'
measured mix". The pass's `share_move`, `share_walk` and `trades_per_lane_session` are read off the unadmitted path,
which E-319 (2) says is read for nothing until admitted.

**A difference prints values.** On a difference, `examples[].detail` prints TB's values (a trade's P&L, a cash day,
a path total) for H4-B's deciding-arm units. E-322 (2)(c) says that use "reads no outcome". The values are search-year
values and W42-R2 is pinned (E-296), so no limit can move, which keeps this minor.

**Remedy:**
- Correct the allow-list reason.
- Price on the identity sample's TB-side mix (`laws_sampled` is taken from `theirs`, TB), or run the rate pass
  through `Audit`.
- Print the branch and field name, start and seed index on a difference, never the values.

### m-4 (minor): test generator words collide with the fixtures' streams

**Where:** `tests/topstep_fast_fixture.py` 58-59 draws `default_rng([tests, 237, VARIANTS.index(v)])`, with indices 0
to 4. The same keys are reused by:
- `tests/test_topstep_fast.py:68` and `:93`, keys 1 and 2 (the "table" and "tight" fixture streams);
- `tests/test_topstep_kernel.py:78` and `:108`, keys 3 and 4 (the "race" and "paths" fixture streams).

Two roles read one stream. It is synthetic only and changes no result.

**Remedy:** give each test its own word.

### m-5 (minor): look-ahead carried from TB in `sizing.room_cap`

**Where:**
- `extended/topstep_fast.py` 218-225 (`min_rpc` over the window) and 746-755 (`oor`);
- vendored `propedge/campaign/sizing.py` 465-488 (`_min_offered_rpc`: "the smallest stop at which the account's R is
  ever offered").

**What it reads.** D-318's out-of-room end compares a room-capped Combine's room with the least stop offering its R
over the whole window. That includes the stops of sessions after the current one. The fast path copies TB exactly, so
the identity is right. But the coverage row calls the option `implemented` without naming the look-ahead that E-321 /
E-322 (4) removed for F-13 (the causal offered cache).

**Remedy:**
- Name the look-ahead in the row.
- Refuse room-capped jobs on the fast path outside the registered baselines until the causal end is ruled for TB too.

I could not check whether any H4-B job room-caps the Combine.

### m-6 (minor): `KN.require` checks only numba's version

**Where:** `extended/topstep_kernel.py` 46-53. It checks numba's version but not llvmlite's (pinned 0.50.0 beside it,
E-320 (2)). **Remedy:** check `llvmlite.__version__` too.

### m-7 (minor): the lane comparisons have no length check

**Where:** `tests/topstep_admission_checks.py` 241, `scripts/topstep_fast_identity.py` 139, `extended/topstep_audit.py`
185. Each zips the two lane lists with no length check. The lists are equal by construction today; an assert costs
nothing.

### m-8 (minor, a reading for runners): the audit's role, share and least lane count are free at the call

**Where:** `extended/topstep_audit.py` 138-156. `Audit` admits any issued role. That includes:
- the `tests` role, whose `check_use` admits any part;
- a role that also plants. The sample's key is `seed_key(role, "plant", plant=start, replicate=c)`, so a run using
  H3-D's plant role would select its audited lanes on the very uniforms its plants draw.

**Reading:** each run's family file pins the audit role (used for nothing else), its part, its share and its least lane
count, and `Audit` refuses the `tests` role outside tests.

## What I tried that found nothing

**Tests run (one file at a time, `OMP_NUM_THREADS=1`, `-o addopts= -p no:cacheprovider`):**

| File | What | Result |
|---|---|---|
| `test_topstep_audit_scan.py` | fast tier | 3 passed |
| `test_topstep_fast.py` | fast tier | 14 passed |
| `test_topstep_kernel.py` | fast tier | 23 passed |
| `test_topstep_admission.py` | fast tier | 7 passed |
| `test_topstep_admission.py` | slow `-k "audit or second_rung or real_job"` | 7 passed |

**Admission fixtures run directly:**
- `tests/topstep_admission_checks.py fixtures numpy`: 58 fixtures, 0 differing lanes, every count pair equal,
  `derived_equal` true, every `must_fire` count above 0 on TB's side.
- All 34 logic mutants were killed with `error` None.
- The second rung of one alert was refused by both paths.
- `fixtures numba`: the same result: 58 fixtures with 0 differing lanes, every mutant killed with no error. Each fixture's branch counts and each mutant's per-fixture kill counts are identical to numpy's, which shows the compiled kernel equal to the prototype on every fixture and mutant (both equal TB). The kernel's own mutants are caught in `test_topstep_kernel.py`, against the prototype and against TB.

**Can the identity pass vacuously?**
- `first_difference` compares every booked or refused trade's (block day, trade, account kind and index, room, P&L,
  law, exit, R, fee). It then compares record counts and every listed field, the path totals, trades by day and the
  cash series (shapes included).
- NaN equals only NaN, and None equals only None.
- The trade rows are sorted the same way on both sides. TB's log has a row for every law outcome, including missed,
  fill failure and day end. Takes skipped after a day end write no row on either side.
- `TB_EQUAL`'s pairs read TB's side from its records, its log and wrappers that only read the vendored draws and
  accounts. I found no pair whose two sides count different events.
- `must_fire` is read on TB's side.
- A mutant that raises is recorded as an error and fails its test; it is never counted as a kill.
- Fast-path branches that never fire across the fixtures: the session-start out-of-room and abandon branches, which
  the close already reads at the same state (equivalent), and the allowance-before-trade branch, which a trade's own
  stop pre-empts. The protocol's `trades_per_day` never binds, because TB refuses it below the busiest day.

**Inert rows (`rt/inert_probe.py`, base fixture, 6 lanes, 126 sessions).** Each was set to a non-default value. Every
case left TB unchanged (0 lanes) and the fast path equal to TB:
- the job: `args.seed`, `path.edge`;
- the protocol: `protocol.combine_rr`, `funded_rr`, `sizing_rule`, `max_concurrent_accounts`, `name`;
- `params.no_trade_standard_path_only`;
- the rules: `rules.subscription`, `billing_days`, `activation`, `reset_fee`, `b2f_fee`, `b2f_max`, `edge_mode`, and
  `floor_mode = resize`;
- the conduct model with the RTP off: all seven `conduct.*` rows;
- the draws: `draws.group_of`, and `draws.settlement` set to pessimistic, legacy and mae;
- the path: `path.record_trades = False`, `record_days = True`, `near_miss_frac`, `household_closure = False`,
  `reset_fee`;
- the facts: `facts.be_vendored` +3.

`no_trade_standard_path_only` is live only through `policy_override`, which only the RTP sets (vendored lockstep 1657).

**Arms (`rt/arm_combo.py`).** These combinations are not in the fixtures: twin + missed, twin + plant, twin + worse,
worse 2 + missed 0.3, and plant + missed + worse. Each gave 0 differing lanes on numpy and on numba, over about 2,100
trades each.

**Refusal asymmetry.** I checked whether a zero-risk strategy leaf runs on the fast path where TB raises. Both refuse
it at the policy's tier-1 validation.

**Coverage.** I ran the coverage check directly:
- nothing is missing from the vendored signatures, and the builder hands out no unlisted option;
- every refused row refuses by name, and unknown `path`, `params` and `args` keys refuse;
- the inert values are admitted.

The `DayBlock` fields are not rows. `markets` only gates the vendored layout refusals, which flat routing satisfies, and
`mae` / `mae_by_rr` act only through the settlement, which is inert.

**The kernel:**
- no `fastmath`, no `parallel`, no on-disk `cache`;
- the 128-bit `umulhi` is exact;
- `(2i + 1) 2^-53` is exact for i < 2^52;
- the plain step `ib < 2^51` is exactly `u < 1/2`;
- the `q_top`, `q_bot` and `q_both` handling equals `RD._walk_lanes`;
- the router key `stamp * 2^42 + tie` stays below 2^63 for about 2 x 10^6 routed trades a lane;
- the numpy `_Streams` re-key and the kernel's counter offset `n1` agree (tested bit for bit, both phases);
- every expression in `law` has the same operand order as `RaceOver._law`;
- lane results do not depend on which other lanes share a call: the audit test runs the fast path on 8 lanes and TB
  on a subset.

**The real-job identity script (read, not run):**
- Its bars come through `h4_rebaseline.build_bundle` at `W42.SEARCH_LAST` (2023-12-29) inside
  `search_cut.pass_through`, whose `authorise` refuses a cut past its last day. It reads nothing from 2026-07-17.
- It writes no file. `results/` is not touched; it prints JSON lines to stdout.
- Its sample is fixed in the committed script: month-first starts, role `h4_sample`, part H4-U, share 0.125.
- TB and the fast path take the same keywords.
- The arm names match `ARM_SPECS`.
- `topstep_fast.py` is unchanged from 8f670fd to 354dd9e.

**The never lines:**
- nothing under `vendor/` is in the diff;
- no results or record file is in the diff;
- none of `H3_BUILD_FILES` is touched;
- the only roles issued are `tests`, `h4b_coins` and `h4_sample`, with no H3 or H3-D role;
- `"seed": 1` in `tests/topstep_admission_checks.py:393` only builds an args dict to list its keys (the inert
  `args.seed`); nothing is drawn with it.

## What I could not check

- **The real-job identity itself.** It is heavy and queued under the lock. That includes the real mix, empty trading
  days (the fixtures have 1 to 4 trades every day) and the real jobs' option values. In particular I could not see
  whether any H4-B job room-caps (m-5), carries cents or holds without the strict rule (B-2).
- **Horizons beyond 252 sessions.** No fixture runs one.
- **The kernel on another CPU or numba build.** It was not run there.
- **The pyproject wheel hashes.** They were not re-read against PyPI.
