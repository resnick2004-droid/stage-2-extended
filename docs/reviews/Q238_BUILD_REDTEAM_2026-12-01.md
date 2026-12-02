# Q-238 build red-team read (2026-12-01)

**Target:** `git diff 94adeaf..9bc6941` on wt/wt-verify. This is Q-238: Q-237's fast Topstep path widened to F-13's
design options (A10, A12, the causal out-of-room threshold, the room cap under any role when that threshold is
declared, a hold queue that grows, a vectorised `_cents`). It is wired as F-13's stage-1 evaluator through
`survey_runner.run_units(evaluator="fast")`, and it answers the fix check's m3-1 to m3-3.

**Rule:** E-326 (5). I block only on the five material classes: held-out or confirmation leakage; look-ahead; math,
EV or false-pass errors; engine or rule identity drift; seed collisions or vendored tampering. Everything else is a
minor note. I ignored the brief's framing and read the code against the reference itself
(`extended/levers_path.py` `LeverState` and its copied path; `extended/survey_replay.py`).

## Verdict: **PASS**

No finding is blocking.
- **A10 and A12 match the lever path.** On the fast path they reproduce it step for step: the same order, the same
  conditions, the same EPS arithmetic, the same eligibility, the same window on the same day ordinals, and the same
  root and limit, seat, cash and fee handling.
- **The causal threshold reads no later session.** It is `survey_replay.causal_offered`'s cache value exactly. A lookup
  at an undeclared R refuses, as `check_offered` refuses.
- **The vectorised `_cents` is exact** by argument and in 16.8 million probes.
- **D-318's log minimum is still refused for F-13's role.**
- **The new seeds collide with nothing.**

Seven minor notes follow. m-1 and m-3 should be fixed before the heavy identity is run, so that its HOLDS is not
vacuous on a branch.

## Findings

### Blocking

None.

### Minor

**m-1 (minor): one A12 branch, a waiting reactivation refused for want of a seat, is reached by no fixture.**
- **Where:** `extended/topstep_fast.py` (the `r_wait` loop, `if not present and int(f_occ[q].sum()) >= Cf`) and
  `tests/topstep_lever_fixture.py` (`react_seat`).
- **Evidence:** I dumped every fixture's lever counts (numpy). `reactivations_refused_seat` is 0 on both sides in all
  12 fixtures. `react_seat` (one seat, `same_evening`) reactivates only in the lost account's own seat: every
  reactivation there comes at a gap of 0 engine days. So its "no seat" path is never taken by the reference.
  `test_topstep_levers.py`'s docstring claims "one with no seat", and `react_seat`'s `fire` list does not include the
  branch. The `reactivation_seat_not_kept` mutant is killed, but it is killed by forcing the refusal onto the
  present-account path. It is not a comparison of the true refusal against the reference.
- **What I checked:** the other two cases are reached. The not-present, free-seat path fires in `react_cash` (gaps of
  7 to 19 engine days).
- **Why it is not blocking:** by reading, the code is equivalent. The vendored `len(out) >= cap` and the fast
  `f_occ.sum() >= Cf` both count accounts that have ended but have not yet been freed, at the same point of the
  evening.
- **The failure it allows:** a future edit to that branch would pass every fixture while the reference differs. On
  F-13's real shape (five seats, `max_total_accounts` None, A8 `on`) the branch can occur.
- **Remedy:**
  1. Add a fixture that fires it: one seat, `next_session` seat freeing, `stop_buying_when_queued=False`, a cash
     refusal on the loss evening, then a pass activated into the freed seat.
  2. Add `reactivations_refused_seat` to that fixture's `fire` list.
  3. Correct the docstring.

**m-2 (minor): the audit's new TB side is outside the scan's DEPS and outside `_MODULE_OWN`.**
- **Where:** `tests/test_topstep_audit_scan.py` (`DEPS`) and `extended/topstep_audit.py` (`_MODULE_OWN`, `Audit.run`).
- **Evidence:** for a lever job, `Audit.run` compares against `survey_replay.simulate`, which reaches
  `levers_path.simulate_lockstep_path` and `LeverState`. Each of these planted stores gives **no finding** from the
  scan, and none is checked at run time:
  - `SRP.simulate = ...`
  - `SRP.replay = ...`
  - `SRP.REPLAY = None`
  - `LP.simulate_lockstep_path = None`
  - `setattr(LP, "LeverState", None)`
  - `LP.LeverState.reactivate = ...`
  - the chained `SRP.TB.replay = None`
- **The failure it allows:** a runner that wraps the lever replay, for example to count calls as
  `scripts/q233_h3a_twin_check.py` wraps the coin reader, could make the audit compare the fast lanes against an
  altered reference, and the audit would still pass.
- **Why it is minor:** it is the same form as the fix check's m3-1, which was minor, and the scan's own docstring says
  it does not defend against deliberate evasion.
- **Remedy:**
  1. Add `extended.survey_replay` and `extended.levers_path` to `DEPS`, keeping `survey_replay`'s locked swap
     allow-listed as it is now.
  2. Follow chained aliases in `_root_alias` (`SRP.TB.replay`).
  3. In `Audit.run`, pin `SRP.simulate`, `SRP.replay` and `LP.simulate_lockstep_path` to the objects that were there
     at import, as `_MODULE_OWN` does for the audit's own functions.

**m-3 (minor): the real-bar identity neither reports nor requires that the levers act.**
- **Where:** `identity/topstep_fast_levers_identity.py` (`run_variant`).
- **Evidence:** each variant's verdict is `audited == lanes`, and a difference refuses. No branch count is printed or
  required, and `run_units` drops `FastResult.branches`.
- **The failure it allows:** A10_stop, A10_zero, A12_1 and A12_2 can each print HOLDS on 64 lanes in which house money
  never triggers or no account is reactivated. The replay is to stay the default "until the widened path's real-bar
  identity holds", so a vacuous HOLDS would switch F-13's stage-1 evaluator to the fast path without real-bar evidence
  on those branches. The synthetic fixtures do require each branch to fire, which is why this is minor.
- **Remedy:**
  1. Carry the lever branch counts into each variant's line. Use the counts only, from the fast result or from the
     replay's `published` counts.
  2. Make HOLDS require each variant's own lever branch to have fired:
     - A10: a trigger and a withholding;
     - A12: an eligible loss and a reactivation;
     - A3 `cap` and A8 `on`: their own branches;
     - the hold queue past eight, if expected.

**m-4 (minor): the identity draws F-13's reading coin role on real bars, and its seed check will go stale on master.**
- **Where:** `identity/topstep_fast_levers_identity.py` (`IDENTITY_SEEDS`, `check_seeds`, lines 137 and 156).
- **Evidence that there is no collision:**
  - The keys are full words (`three_way_fastkeys.key_matrix`).
  - The identity's sixteen indices lie far above every survey range: deciding, reread and screen on this branch, and
    the screen's indices from master's pending `screen_range` at its widest count.
  - No other file draws the coin role at those indices.
- **The problem:** master's pending `extended/survey_seeds.py` (the m-5 remedy of
  `docs/reviews/Q223_Q234_BUILD_REDTEAM_2026-12-01.md`) gives real-bar identities their own role,
  `survey_topstep_identity`, in part SV-I. Its status reads "never a survey reading". This identity instead uses the
  reading role, `survey_topstep_coins`, in part SV-C. Master also drops `screen` from `INDEX_RANGES`, so after the
  merge `check_seeds` and the light test would no longer check the screen's indices.
- **Remedy:**
  1. At the merge, issue the identity role (SV-I).
  2. Have `check_seeds` also refuse indices inside `screen_range(SCREEN_SEED_COUNT[1])`.

**m-5 (minor): `FastUnits.lanes` exposes journey inputs; E-328 (4)(b) holds only by convention.**
- **Where:** `extended/survey_runner.py` (`FastUnits`).
- **Evidence:** `records` refuses, but `lanes` holds each lane's cash series, path totals and every account's record.
  A screen could compute a journey measure from them without the records adapter whose identity E-328 (4)(b)
  requires.
- **Why it is minor:** nothing on this branch reads them that way; only the taken-trade check does.
- **Remedy (either):**
  - expose only the audit summary and the taken-trade check until a records adapter passes its identity; or
  - add a scan rule refusing reads of `.lanes` outside the adapter.

**m-6 (minor): the refusal check's "another role" probe uses the tests role, not F-13's coin role.**
- **Where:** `tests/topstep_lever_checks.py` (`refusals`).
- **Evidence:** the comment says "F-13's own coin role", but the probe issues `survey_topstep_tests`.
- **Why it matters:** the role the claim is about is `survey_topstep_coins`. Under it, D-318's log minimum should
  refuse and the causal threshold should run. By reading, it behaves the same (that role is not in `ROOM_CAP_ROLES`),
  but the test does not hold it.
- **Remedy:** issue `SVS.COIN_ROLE` in the probe, or add it as a second probe.

**m-7 (minor): the room-cap gate's relaxation keys on the threshold's type, not its provenance.**
- **Where:** `extended/topstep_coverage.py` (`causal_threshold`, `check_job`).
- **Evidence:** any numeric `min_rpc` together with levers admits a room-capped job under any role.
- **Today this is safe:** F-13's runner passes `causal_min_rpc`, a value fixed from the declaration (S1's stop floor),
  and `run_unit` and `run_units` refuse any other.
- **The failure it allows:** a caller of `Audit.run` that passes a number computed from the window's log (its least
  stop) would bring back D-318's look-ahead with no role gate. `survey_replay` has the same property, so the fast path
  and its reference agree.
- **Remedy:** carry the threshold as a declared, typed value (for example a provenance-checked wrapper made only by
  `causal_min_rpc` or `arm_min_rpc`), and gate on that; or record the reliance on the caller in the coverage row.

## What I tried that found nothing

**(1) Fast path against the lever path, read line by line.** Every step matched:
- the trigger after the day's arrivals (EPS, `(cash - fee) - initial`);
- the rebill withheld after the cash check, abandoned at the start of the billing day and not counted with the cash
  abandons;
- the activation withheld under either rule only when net cash after the fee is at or below zero, with the pass
  waiting (the new `stopped` mask equals the vendored `break`);
- the purchase withheld inside the `while` on the current cash;
- eligibility: `closed`, not abandoned, no payout requested in its life (`f_np` counts requests, as `n_payouts` does).
  Denial, household and FTP are refused, so the remaining clauses are inert;
- eligible losses taken in funded-list order (always index order, so the sort by `f_idx` is the same);
- the limit checked at the loss;
- the waiting list processed oldest first: the lapse first, then present or seat, then cash;
- the fee booked to `fees_tot`;
- the new account's index, Combine index and purchase day, activation day and risk;
- `day_ord` equal to `Levers.with_dates` (day 0 takes the first session's date);
- ruin unchanged, with the loop continuing past ruin on both paths.

**Every new logic mutant is a real behavioural change,** and each was killed by a lane difference with no exception.

**The fixtures pass** at tolerance zero with every branch count pair equal:
- `-k "every_branch_count_equal or new_logic_mutant or option_mutant"`: 24 passed (numpy);
- `-k "compiled_kernel or audit_runs or fast_evaluator_equals"`: 14 passed (numba fixtures, the audit with its mutant,
  and the runner against the replay evaluator);
- the fast tier of `tests/test_topstep_levers.py`: 21 passed.

**Branch reach, measured:** house trigger, rebill, activation and purchase withholding fire. So do eligible losses,
first and later reactivations, the limit, cash and lapse refusals, the not-present free-seat path, and the hold queue
past eight. The only branch that never fires is the seat refusal (m-1).

**(2) `_cents`.**
- **The argument holds.** For |x| < 1e8, the error of `100x` is below 1.1e-6, so outside 1e-4 of a half-integer
  `rint` gives the exact decimal rounding's integer. `k/100.0` is then the nearest double, which is what CPython's
  `round(x, 2)` returns.
- **The probe:** 16.8 million values, all bit for bit with `_cents_py` (0 differences). They covered:
  - every exact half-cent in ±20,000 and its two float neighbours;
  - uniforms at every magnitude from 1e-12 to 1e8;
  - the 1e8 boundary;
  - NaN, ±inf, subnormals and ±0;
  - classic ties (1.005, 2.675).
- Scalars, 0-d arrays, empty arrays and 2-D shapes are kept, including the sign of zero.

**(3) Look-ahead.**
- The new code reads only today's cash, today's date ordinal and the account's own state.
- Under the causal threshold, `oor` reads a constant. The vendored `_min_offered_rpc` is the only reader of the cache,
  and the fast path's window minimum is unused unless the `causal_threshold_log` mutant is set.
- **F-13's role and the log minimum:**
  - `causal_threshold` is False for `VENDORED_D318`, so the role gate applies and F-13's role is refused;
  - `run_units` takes `float(prep.job.min_rpc)`, so a label cannot pass;
  - `run_unit` refuses a `min_rpc` keyword.

**(4) Bypasses.**
- A direct `TF2.simulate` is refused outside the exemptions, and the heavy identity runs through an `Audit`.
- The seven new allow-list entries are each scoped to one file and one finding:
  - `survey_replay` and `survey_route` swap under a lock, refuse unless the original is in place, and restore it;
  - `AccountingDraw` only tallies (the runner test shows fast equals the replay evaluator through it);
  - the other five are reads, or diagnostics in their own processes.
- m3-1 to m3-3 refuse at run time (`tests/test_topstep_guard.py`: 50 passed).
- `tests/test_topstep_audit_scan.py`: 10 passed.

**(5) Seeds.**
- `q238_levers_identity` shares `q237_identity_rate`'s audit role and part. At share one the sample's uniforms choose
  nothing, so that reuse is inert.
- The cents check's stream has its own third word (the scan test holds six distinct words).
- The fixture dates are labels inside 2020. No index of the identity is used by any other file.

**Search years only.**
- The identity reads bars inside `search_cut.cut(last="2023-12-29")` after `authorise`, and checks the calendar and
  the cut's problems.
- `day_calendar.load_sources` keeps search-year days only.
- It writes nothing and reads no measure.

## What I could not check

- **The heavy real-bar identity:** not run (the lead's, under the lock).
- **Real-bar branch frequencies:** unknown, see m-3.
- **The numba kernel** beyond the fixtures.
- **Master's pending `survey_seeds` changes:** I only read them, to check them against this branch (m-4). I ran no
  merged build.
