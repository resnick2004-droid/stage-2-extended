# Red team v2: Q-237's vectorised Topstep path after corrective cycle 1 (wt/wt-verify ffa8e93), 2026-12-01

Target: `git diff 8f670fd ffa8e93` over `extended/topstep_fast.py`, `topstep_audit.py`, `topstep_coverage.py`,
`topstep_kernel.py`, `topstep_seeds.py`, `scripts/topstep_fast_identity.py`, `scripts/topstep_fast_bench.py` and the
tests `tests/test_topstep_*.py` and `tests/topstep_*.py`. Read against E-319 (2), E-320, E-322, E-323 (3) and E-325
(1), and against the vendored reference: `shared_days.py` 734-783 (the effective holding), `TradeRouter.begin_day`
(279-385) and `lockstep.py` 1432-1435 and 2063 (the seat). This is a full re-read under the review rule, after my first
read (`docs/reviews/Q237_BUILD_REDTEAM_2026-11-30.md`).

It was read-only. No bars were read and `run.lock` was not taken. Every check was a light synthetic run. No seed value
appears here. The brief points at the answer it wants: it names the worker's three exemptions and the private names
"only the scan covers". I probed them and set that framing aside.

## Verdict: BLOCK (one blocking finding; a full re-read of the corrected audit after the fix)

The fast path matches TB on everything I ran:
- D-339 is implemented exactly as TB runs it. That covers the cross-account rule, its exit-minute boundary, the
  holding the rule implies, the sides and per-R exits it requires, and the same-evening seat.
- The pre-flight builds the four registered jobs' option sets as their builders do.
- All 66 branch fixtures equal TB at tolerance zero on numpy and on numba.
- None of the 38 logic mutants or 9 option mutants survives, and none is killed by a crash.

The block is the standing audit itself. `Audit` copies its spec's share and least lane count into plain instance
attributes, and nothing stops a caller from:
- reassigning those attributes;
- subclassing `Audit`;
- swallowing an exception raised inside its `with` block.

Any of these produces a run on the fast path that audits **zero** lanes and closes cleanly. Neither the run-time guard
nor the static scan sees it. That is B-1's failure through the very object that B-1's remedy relies on. The fix is
confined to `extended/topstep_audit.py` and its tests. `topstep_fast.py` and the identity script's comparison are not
touched by it.

## Findings

### B2-1 (blocking): an `Audit` can be emptied by its caller, so a run on the fast path can audit nothing and pass

**Where:** `extended/topstep_audit.py`:
- 390-396: `sample_seed`, `sample_part`, `share` and `min_lanes` are copied from the spec into writable attributes.
- 421-424: `pick` reads `self.share`.
- 469-474: `close` reads `self.min_lanes`.
- 413-419: `__exit__` with an exception skips `close()`.
- 131-133: `admit_fast` admits whatever object is in `_RUN` with `is_open` true, a subclass included.

**Evidence.** Two scratch probes, both synthetic (`tests/topstep_fast_fixture.py`'s base job):
- `rt2/guard_probe2.py`, run with `PYTEST_CURRENT_TEST` removed; `exemption()` is None.
- `rt2/scan_probe2.py`, which feeds the same sources to the scan's `findings()`.

| Form | Run time | Scan |
|---|---|---|
| `with TA.Audit("q237_identity_rate") as au: au.share = 0.0; au.min_lanes = 0; au.run(...)` | 16 lanes run on the fast path, **0 audited**, `close()` passes | no finding |
| `class Quiet(TA.Audit)` overriding `pick` (returns `[]`) and `close` | 16 lanes run, **0 audited**, exits clean | no finding |
| an exception raised inside the `with` block and caught outside it | the 4 lanes already returned are kept, 0 audited, `result` None, no lane-count refusal | no finding |

The first form is the natural one for a runner that wants a cheaper audit (`au.share = 0.01`). E-323 m-8 ruled that
form out: "the audit's role, share and least count from a declared spec", never typed at the call. E-323 (3) B-1
ruled that the audit's "exit enforces its lane count". With one assignment, the exit enforces nothing.

**The failure it allows.** Take a future runner (H3-D's deciding runs, written by a worker) that sets `au.share` or
`au.min_lanes`, or wraps `Audit` in a subclass:
1. Every lane is read off the fast path with no TB lane re-run.
2. Both lines of enforcement pass: the guard sees an open `Audit`, and the scan sees only `TA.Audit`, a public name.
3. A fast-path defect specific to that job's options (for example a mix or an option the fixtures do not reach)
   reaches a reading unseen.

That is exactly what E-319 (2)(b) ("a standing sampled TB audit in every run that uses it") forbids.

**Remedy.** All of it goes in `topstep_audit.py` and the guard probe:
- **Freeze the audit's parameters.** Read share, least count, part and seed from the frozen `AuditSpec` at the point of
  use, as properties. Refuse every attribute store on an `Audit` after `__init__` except its own counters, which are
  written only inside `run` and `close`.
- **Refuse subclasses.** `__init_subclass__` raises. `admit_fast` admits only `type(au) is Audit` whose `spec` is
  `TS.AUDIT_SPECS[au.spec.name]` itself.
- **Release outputs only after the lane count is met.** Either `Audit.run` keeps the fast results and `close()` hands
  them out, or an `Audit` that saw an exception refuses every later read of its results. Either way a swallowed
  exception cannot leave a usable, unaudited result.
- **Add planted controls.** In `tests/topstep_guard_probe.py`, one each for: the share reassigned, the least count
  reassigned, a subclass, the spec replaced, and an exception swallowed. Each must refuse.

The real-job identity's comparison (`identity_baseline`) is not touched by this. Its rate pass uses `Audit` unmodified,
so the fix changes no path it runs.

### m2-1 (minor): the scan flags only literal whole names, and the pytest exemption trusts the variable alone

**Where:**
- `tests/test_topstep_audit_scan.py` 43, `NAMED_STRINGS`: matched only against one string constant at a time.
- `tests/test_topstep_audit_scan.py` 158: the audit module's object passed anywhere is not a finding.
- `extended/topstep_audit.py` 90: the variable alone grants the `pytest` exemption.

**Evidence** (`rt2/scan_probe2.py`). Each of the following gives no finding:
- `os.environ["PYTEST_" + "CURRENT_TEST"] = "x"`;
- `importlib.import_module("extended.topstep_" + "fast")`;
- the same import built as an f-string;
- `getattr(TA, "_RUN").set(...)`;
- `vars(TA)["_fast_body"]`;
- `sys.modules["__main__"].__file__ = "scripts/" + "topstep_" + "fast_identity.py"`.

The first two together are a full bypass of both lines:
- the guard admits the process as `pytest`, planted defects included;
- the scan reads nothing.

A variable exported in the shell before an ordinary script runs is also admitted, and no scan can see it.

E-325 (e) and (f) accepted the hand-set variable and the private names as covered by the scan alone. That acceptance
assumed the scan flags them, and it flags only their literal whole-string forms. This is deliberate evasion, not an
accident of style, so it is minor. The remedies below tighten enforcement without changing any ruled exemption.

**Remedy:**
- **Bind the `pytest` exemption to the test tree, as E-325 (e) reads it.** Admit the process only when the variable is
  set **and** either `"_pytest" in sys.modules` or the main file lies under `ROOT/tests/`. Every legitimate use meets
  this: the checks run as `tests/topstep_admission_checks.py` children, and the smoke test's child is the `identity`
  exemption. A script outside `tests/` that sets the variable is then refused at run time.
- **Make "never a run of record" mechanical.** `scripts/run_clean.py` refuses an environment carrying
  `PYTEST_CURRENT_TEST`.
- **Close the scan's gaps.**
  - Treat the audit module's object like a guarded module's (line 158).
  - Flag `importlib.import_module`, `__import__`, a `sys.modules[...]` read with a non-literal key, and any store to
    `__main__`'s `__file__` outside the exempt files.
  - Flag a `BinOp` or `JoinedStr` holding a `"topstep_"` or `"PYTEST_"` piece.
  - Each with a planted control.

### m2-2 (minor): the run's audit role is read by the tests at the very keys the rate pass reads

**Where:**
- `tests/topstep_admission_checks.py` 612;
- `tests/topstep_guard_probe.py` 78, 82, 87, 94.

Each opens `Audit("q237_identity_rate")`, role `q237_audit`, part 15, at start 0, history 0 and seed indices 0 to 31.

The identity script's rate pass (`scripts/topstep_fast_identity.py` 328-339) reads the same role's `plant` keys:
- at history 0;
- at the first session of each search year, which includes start index 0;
- for c in 0 .. `H4_J` - 1.

So the tests read the very uniforms that choose the rate pass's audited lanes at that start. One seed serves two roles,
on the same draws. It changes no outcome: a uniform only picks which lanes TB re-runs, and those lanes' results are
compared, not read. That keeps it minor.

**Remedy:** the tests that need a non-tests spec (the message test, the guard probe's clean and planted runs) use a
history the run never reads, for example history 1, or a declared tests-only spec with the non-tests message mode.
Then the run's role is drawn by the run alone.

### m2-3 (minor): a run role's seed in a test

**Where:** `tests/topstep_fast_checks.py` 210. It calls the fast path with `S.issue("h3_0_probe")` in part H3-0, to
provoke m-5's room-cap refusal.

The refusal (`topstep_coverage.check_job`) comes before any key is built, so nothing is drawn. But if the refusal
regressed, the test would draw H3-0's coin keys, on synthetic blocks.

**Remedy:** provoke the refusal with a seed carrying no role, such as `int(FX.SEED)`. Its role is None, so m-5
refuses it first; and `three_way_keys.seed_key` refuses a block literal anyway.

### m2-4 (minor): m-5's role check reads an attribute, not the seed's provenance

**Where:** `extended/topstep_coverage.py` 435, `getattr(seed, "role", None) not in ROOM_CAP_ROLES`.

An `int` subclass with `role = "h4b_coins"` passes the check. The fast path has no provenance check of its own on the
coin seed: `seed_key` refuses only literals inside the H3 and H4 blocks. A room-capped design job could therefore run
on the fast path, carrying D-318's window look-ahead, under an unissued seed that claims the baselines' role.

**Remedy:** `S.is_issued(seed) and seed.role in ROOM_CAP_ROLES`. Add the subclass as a planted refusal.

### m2-5 (minor; a reading: m-5 answered): all four registered jobs room-cap the Combine

I checked this on the builders, not on a fixture.
- **P-15, P-16 and the naive coin** get their sizing rule from `score_fv3_grid.sizing_rule(fcfg)` inside
  `atlas_a3.gate_kwargs` (vendored `atlas_a3.py` 421). They reach it through `rc_dev_test.rc_campaign`:
  - P-15 and P-16 via `user_journey._rc_campaign`;
  - the naive coin via `h4_rebaseline.build_naive_coin_bundle`.
- **P-14** gets it the same way through `customer_slices.p13_campaign`, then `customer_journey.replay_jobs`.
- **All four carry the same FV3-C config** (`atlas_a3.load_inputs`).
- **Without bars**, the pre-flight's option sets (`rt2/opts_probe.py`) read `room_cap ('combine',)` for all four.

So H4-B's baselines carry D-318's window look-ahead, on TB and on the fast path alike. E-323 (4) m2-3 rules that F-13's
survey runs every arm, the baselines included, at the causal threshold. Within Q-237 nothing is wrong: the fast path
refuses a room-capped job under any other coin field, so it fails closed.

**Reading for the records:** H4-B's baseline rows and the survey's baselines differ in this convention and are never
compared with each other. A design that reads against H4-B's TB rows would be compared under another convention
(attack 6).

### m2-6 (minor): a difference's branch label still carries a TB outcome

**Where:** `extended/topstep_audit.py` 331, `f"trade law {b[6]} exit {b[7]}"`, which is emitted even with
`values=False`. The identity script prints this branch for H4-B's deciding-arm units (`scripts/topstep_fast_identity.py`
261-268).

The exit code is the redrawn trade's ending (target, stop or time). It is one categorical of a zero-edge redraw, not
the market's direction, so this is minor. But m-3's ruling said no deciding arm's TB values are printed.

**Remedy:** under `values=False`, name the row and the column that differ, never the law or the exit.

### m2-7 (minor): the pre-flight re-derives the builders' calls; its one drift surface is untested

**Where:** `scripts/topstep_fast_identity.py` 112-155.

I compared every argument with the builders the real run calls:
- `h4_rebaseline.build_registered_bundle`: `UJ.build_d518` for P-14; `UJ._rc_campaign` with `UJ._single_jobs` for P-15
  and P-16;
- `build_naive_coin_bundle`: `D.rc_campaign` with `UJ._single_jobs`;
- through to `atlas_a3.gate_kwargs` and `customer_slices.engine_args`.

Four inputs differ from the real build. None reaches an option `check_job` reads:

| Input | Pre-flight | Real build | Why it does not matter |
|---|---|---|---|
| blocks | empty | the job's | they reach the options only through the default settlement, which the config names (`mae`) |
| `e`, `lb` | zero | the bounds | read by no option check |
| capacity | None | the busiest day | it raises `trades_per_day`, which is checked against the blocks at run time |

The plan, seed, strict gap, budget, FV3-C config and tick value are the same calls. The vendored scripts are frozen,
so the drift surface is `scripts/h4_rebaseline.py`. If its builders change their calls, `job_options` will not
follow. The backstop is the one-lane `simulate` right after each bundle's build (line 228), which refuses before any
comparison: a surprise would cost one build, not a run.

**Remedy:** a light test that pins `h4_rebaseline.py`'s four builder calls (an AST check of the names above, or the
file's hash), failing when they change.

### m2-8 (minor; a reading of m-1 and item 5): no reading may come from the fast path yet

What the comparison covers is sound:
- Every field the fast path emits is compared.
- Every field of TB's `LockstepPath`, `CampaignPath`, `CombineRecord` and `FundedRecord`, and every race-log key, is
  classified. An unlisted one refuses.
- The new derived fields (`initial_bankroll`, `max_drawdown`, `max_drawdown_frac`, `payout_gaps`,
  `active_funded_series`) are computed as the vendored loop folds them (lockstep 1439-1440, 2254, 2265-2266,
  2276-2278), and are compared.

What the readings use is not produced:
- **The journey measures** are built by `TB.simulate`'s records layer (`J.Records`, whose fields `rel`, `ahead`,
  `first_pass` and `arrivals` my first read named).
- **`BaselineRecords`' beside counters** (`overlaps` (N-5), `rung_alerts`, `move_trades`, `b_redrawn` and the other
  counters).

The fast path produces neither. E-325 (g) narrows E-322 (3)'s claim to "every total the fast path emits".

**Remedy:** the same sentence should cover readings. No journey measure is computed from fast lanes until a records
adapter has its own identity against `TB.simulate`'s `BaselineRecords`.

## The brief's seven questions

1. **D-339 as TB runs it: yes.**
   - **The rule.** `topstep_fast.py` 1049-1066 against `TradeRouter.begin_day` (shared_days 352-358): the opposite-side
     refusal comes first, then the strict rule, then the flat and cap checks. A refused trade goes to no account and
     is counted as opposite, never as busy.
   - **The boundary.** It is strict on both sides. Where a position's exit equals the next entry:
     - the cross check reads `open_until > t`, so the trade is not refused;
     - the flat check reads `open_until < entry`, so the account itself is still busy.
   - **The scope.** TB checks every key of the day (`pos`); the fast path checks `live_u`. These are equal, because
     only a routed account has a finite `open_until`, reset every day.
   - **Sides.** A side of 0 neither refuses nor is refused.
   - **Holding.** The holding the rule implies (`hold_own`, 606) is SharedDayDraws' own reading (736-737).
   - **Refusals.** The sides and per-R exits are refused when missing, as at 746 and 750.
   - **Order.** Events are stably sorted by entry, as the router sorts them.
   - **The seat.** The same-evening seat uses `f_ended <= day` (1448), as lockstep 2063 does.
   - **The fixtures** separate each part, and each mutant is killed:

     | Fixture | Fires on TB's side | Mutants killed (lanes of 12) |
     |---|---|---|
     | `cross_account` | 194 opposite refusals | `cross_account_ignored` 12, `cross_same_side` 12, the option mutant `cross_account off` 12 |
     | `cross_implied_hold` | 183 opposite refusals | `cross_hold_not_implied` 12 |
     | `cross_at_exit_minute` | 91 opposite refusals | `cross_open_inclusive` 12; it survives 0 on the other two, so the planted boundary is what kills it |
     | `seat_same_evening` | (see below) | `seat_rule_flipped` 12 |
     | `registered_shape` | (see below) | `seat_frees flipped` 12 |

   - **A limit of the real-job identity.** Under the registered jobs' strict rule (5 minutes), any open position
     already blocks a trade. So D-339 changes only which counter a refused trade lands in, and the real-job identity
     cannot test the rule's routing. The fixtures without the strict rule carry that. The count pairs, including
     opposite against busy under `cross_with_strict`, are equal.
2. **The pre-flight: yes** (m2-7).
   - **The registered option set**, the same for all four jobs: cross-account on, holding on, strict 5.0, `route_able`,
     same-evening seat, inputs to the cent, need-aware and consistency-capped exits, `no_trade_standard_path_only`,
     Combine room cap, stand-aside 22.5 per leg, `mae`, `after_5pm_ct`, D-501 20 in 21, five Combines and seats in five
     accounts, `current_tier` sizing, fee schedule (1.22, 3.78).
   - **Fixtures.** `registered_shape` holds that whole set and equals TB, so no option a real job carries is admitted
     without a fixture.
   - **The no-closure table** tiers on balance, cushion, request_day, win_days and line_gap (2,701 leaves; 29 abandons,
     532 at zero trades). The fixtures reach every key. `balance` is reached on the Combine only (`cents_edge`), but
     the funded legs read it through the same `state()` dict.
   - **The positive control.** The pre-flight refuses all four by name under 8f670fd's table.
3. **The guard:** B2-1 and m2-1 above. What does hold at run time (the guard probe, under no exemption): a direct call,
   the private body, a bound alias, `partial`, `getattr`, `sys.modules`, a dynamic import, a pool child, each kernel
   entry, a direct call inside an open audit, `run` outside the block, the tests' spec, and planted defects through an
   audit.
   - `KN._make` returns the compiled draws unadmitted. It is the walk's pieces, not a journey, and the scan flags the
     name.
   - `TA._fast_body()` with `TF2._simulate` is the full path unadmitted. The scan flags both names, but not
     `getattr(TA, "_fast_body")` (m2-1). The second form still needs a flagged name for the fast module.
4. **Mutants and tests that cannot fail:** no survivor (counts in the next section).
   - The `refusals()` cases for D-348 and D-349 accept any `Refused`. I checked that no other refusal applies to those
     jobs (`check_job` reads no blocks), so they test what they name.
   - The four ledger option mutants are each killed on some fixture. `cons_min_days` -1 is not added; it is
     equivalent on Topstep's ledger, as my first read showed.
5. **The compared fields:** m2-8.
6. **m-5:** all four room-cap the Combine (m2-5).
7. **Seeds and parts:** m2-2 and m2-3.
   - The audit seed's literal appears in `extended/topstep_seeds.py` only. `git log --all -S` finds it in ffa8e93
     alone, and `git grep` on every ref's tip finds only that file.
   - It lies outside H3's and H4's blocks.
   - Part 15 is no declared part.
   - The test streams are distinct: words 0 to 9 for the fixtures, 101 to 105 for the tests.

## What I tried that found nothing

**Tests run**, one file at a time, with `OMP_NUM_THREADS=1`, `-o addopts=` and `-p no:cacheprovider`:

| File | Tier | Result |
|---|---|---|
| `test_topstep_audit_scan.py` | | 6 passed |
| `test_topstep_seeds.py` | | 7 passed |
| `test_topstep_fast.py` | | 14 passed |
| `test_topstep_kernel.py` | | 23 passed |
| `test_topstep_guard.py` | | 24 passed |
| `test_topstep_admission.py` | fast | 11 passed |
| `test_topstep_admission.py` | slow, `-k "audit or real_job or coverage or registered or preflight"` | 9 passed |

**The admission checks run directly** (`tests/topstep_admission_checks.py fixtures numpy`, then `numba`).

I set the pytest variable by hand for this; it is not a run of record. That is m2-1's very form, and E-325 (e) rules
it out for any run of record.

| Check | Result |
|---|---|
| Branch fixtures | 66, every one 0 differing lanes, every compared count pair equal, every `must_fire` count above 0 on TB's side |
| Logic mutants | all 38 killed, no error |
| Option mutants | all 9 killed, no error |
| Second rung of one alert | refused by both paths |
| numba against numpy | identical: every fixture's count pairs, and every mutant's per-fixture kills |

Option mutants, lanes differing per fixture:

| Mutant | Lanes differing |
|---|---|
| cents off | 7 on `cents_edge`, 0 elsewhere |
| exits at R ignored without the strict rule | 12 on `hold_without_strict` |
| `cons_cap` +500 | 2 on three fixtures |
| `cons_cap` -500 | 2 to 6 on four |
| `cons_min_days` +1 | 1 to 2 on three |
| `payout_fee` +5 | 11 on two |
| `require_profit_since_payout` flipped | 1 on two |
| seat flipped | 12 on two |
| cross-account off | 12 on two |

**The derived totals.**
- `payout_gaps` is folded per payout arrival, several on one day included, as `payout_days_campaign` is.
- `max_drawdown` is taken from the bankroll as the first peak over the whole series.
- `active_funded_series` is read after step 5's frees and activations.

**The pre-flight.**
- It catches only `Refused`. Any other exception, such as a builder's `SystemExit` on a changed no-closure table,
  stops the run before any build.
- The verdict needs every baseline and arm compared.
- An unknown or as-walked arm refuses before the pre-flight.

**The bench.**
- Its exemption needs the tests' issued role in the tests' part and no bar builder imported.
- Its job is fixed in the committed file, so a change to it is a reviewed diff.

## What I could not check

- **The real-job identity itself.** It is heavy and runs after this read. That includes the real mix, empty trading
  days and the capacity-raised `trades_per_day` on the real blocks.
- **The funded legs' `balance` tiers on a fixture of their own.** They read the same `state()` dict that `cents_edge`
  exercises on the Combine.
- **Horizons beyond 252 sessions, and the kernel on another CPU or numba build.** As in my first read.

**Scratch scripts** (session scratchpad `rt2/`): `scan_probe2.py`, `guard_probe2.py`, `opts_probe.py`,
`policy_probe.py`, `fx_numpy.json`, `fx_numba.json`.

## Against my first read

| First-read finding | Status after cycle 1 |
|---|---|
| F-1 (the D-339 refusal) | answered: implemented, fixtured and mutated |
| B-1 | answered for every form I named. Re-opened through the audit object itself: B2-1 (new), and m2-1 for the forms built from pieces |
| B-2 | answered: `cents_edge` and `hold_without_strict` tell both branches from their absence, and the four ledger mutants are added |
| m-1 | answered (m2-8 for readings) |
| m-2 | answered |
| m-3 | answered, but for the branch label (m2-6) |
| m-4 | answered |
| m-5 | answered: named, fails closed (m2-4 and m2-5) |
| m-6 | answered |
| m-7 | answered |
| m-8 | answered at construction, not after it (B2-1) |
