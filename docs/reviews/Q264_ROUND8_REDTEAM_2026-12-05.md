# Red team: Q-264 round 8 (a replay window with no trade), wt/wt-fs1 3e46c5c against master 4160223

Reviewer: red team (wt-scout role), 2026-12-05. Read-only; this note is the only file written, uncommitted.
I read `git diff 4160223..3e46c5c` myself, plus the vendored `propedge/campaign/shared_days.py`
(`TradeRouter.__init__` / `begin_day`, `flat_routing_available`, `SharedDayDraws.__init__`, `ReplayTable`), the
vendored `score_fv3_grid.gate_blocks`, `three_way_baseline.simulate`, `survey_route.route_simulate`,
`survey_reading.starts_of` / `real_arms` / `baseline_arm` / `realised_counts`, `survey_parts`' realised-risk gate,
`topstep_audit`'s reference side, `topstep_fast`'s timed-switch handling, and the failed pilot's log
(`%LOCALAPPDATA%\stage2-extended-runs\f13-pilot.log`). The brief listed questions. I answered them below and did not
take its framing ("the blocks carry the times on every day") as given: I checked it.

## Verdict: **PASS -- stands with readings**

The change cannot move any number a traded window produces, and it cannot lift a switch on a window that routes a
trade. On an empty window the output equals the vendored engine's with the holding and the strict rule on. A
start whose window has no trade is counted: fees are paid, there is no pass, and it stays in `E_h`. The design and
every baseline get identical treatment. Nothing in this round is blocking. Four minor findings follow: three are
test gaps and one is a docstring precision point. None changes a declared rule or a number.

## Findings

### m-1 (minor): `check_vacuous` cannot fail under the shipped `window_draws`, and no test fails without it

- **Where:** `extended/survey_replay.py` 220-228 (`check_vacuous`) and 206 (the precondition
  `if any(len(b) for b in window): return d, False`). The test side is `tests/survey_runner_child.py`
  `empty_window`'s `exemption_widened` mutant.
- **Evidence:** `window_draws` lifts the switches only when every block in the window has length 0. The router's
  `n_trades` is built from those same blocks. `TradeRouter.begin_day` returns before any routing when `m == 0` and no
  flip is present (vendored `shared_days.py`, the `if not keys or (not m and not flips): return` line), and flips are
  refused upstream. So every counter `check_vacuous` reads is 0 by construction. In the widened mutant,
  `killed` comes from either the exception or the test's own router spy, so deleting `check_vacuous` leaves every
  test green. My synthetic check confirmed that the function itself does refuse a router with `routed = 1` and does
  refuse a non-empty log, so it works. Nothing pins it in place.
- **What it allows:** no wrong number today. The guarantee that carries the load is the precondition, together with
  the reference-equality test (`reference_equal: {"empty_lead": true}`). A later edit that widened `window_draws`
  and also reported `lifted = False` would bypass `check_vacuous` entirely. Only the test's spy would catch that.
- **Remedy:** add a unit test that calls `check_vacuous` on a router with each counter non-zero, and on a non-empty
  log, and expects `ReplayRefused`. Reword the module docstring, which says "`check_vacuous` holds that after the
  path": the precondition is what holds it, and `check_vacuous` is defence in depth.

### m-2 (minor): the `prepare` -> `check_block_times` wiring has no mutant

- **Where:** `extended/survey_runner.py` 646-648.
- **Evidence:** the `times_dropped` and `times_defaulted` mutants call `RN.check_block_times(...)` directly. No test
  shows that `prepare` refuses when the blocks' times disagree with the table. A mutant that deletes the three lines
  in `prepare` survives. Dropped times would still be refused by the vendored D-351 check on a traded window
  (`by_engine: true`). Times defaulted to zero would not: the engine accepts them, and only the guard catches them.
- **What it allows:** nothing at this commit. The blocks come from the vendored `gate_blocks` reading the table's
  own columns, and the walk re-run matched all 2131 toy trades on entry and exit. If the wiring were later lost,
  a table defect in the times would route the strict rule on wrong times without any refusal.
- **Remedy:** add one test that patches `_gate_blocks` (or the table's `exit_t_<w>`) to give zeroed times, and
  asserts that `prepare` raises `RunnerRefused` naming Q-264 round 8.
- **Side note on the same lines:** `_gate_blocks`' own "a different number of trades" refusal can never fire.
  The vendored `gate_blocks` returns `int(len(t))` whatever it placed (`score_fv3_grid.py` 1217).
  `check_block_times`' per-day `len(b) != len(rows)` check and its "trades outside the sessions" check now close
  that gap, which is a real gain from this round.

### m-3 (minor): the "pilot's case exactly" (an empty tail window) is not exercised on the toy

- **Where:** `tests/survey_runner_child.py` `_windows` (around 1013-1018) and the `empty_window` reference loop.
- **Evidence:** I ran it. The toy design trades on the block's last session (`first_trade_day: 20`, no `empty_tail`
  key in the output). So the reference equality and the `exemption_removed` mutant run only on `empty_lead`
  (start 0, horizon 20). The docstring calls the tail "the pilot's case exactly", but the run never builds one.
- **What it allows:** nothing that I can find. The construction cannot tell a lead window from a tail window. Both
  are `blocks[start:start + horizon]`, replayed from day 0 by `ReplayTable`, and days past the end map to `-1`
  (no trades, no wrap). The vacuity test reads only the slice.
- **Remedy:** build a tail case, for example by emptying the last few blocks or using a design with a late
  `last`. Otherwise, reword the docstring so it does not claim the tail is exercised.

### m-4 (minor, reading): only F-13's replay lifts; `three_way_baseline.replay` still refuses empty windows

- **Where:** `survey_route.route_simulate` (the `levers is None` branch, which goes to `TB.simulate` and then to the
  original `TB.replay`) and `topstep_audit` around 678-685.
- **Evidence:** the lift lives in `survey_replay.replay` only. F-13's design arm (`run_unit`, `real_arms`), every
  baseline arm (`baseline_arm`, through `SRP.simulate`) and the audit's reference side for a lever job all go through
  it. A levers-off caller (H4-era jobs) still meets the vendored D-351 refusal on an empty window. That side fails
  closed. It does not produce a different number.
- **Remedy:** none needed for correctness. Add one sentence to the `survey_replay` docstring saying the levers-off
  TB path keeps the refusal. That way a future comparison of the two paths on a tail start is expected to refuse,
  not read as a disagreement.

## The brief's questions, answered

1. **Can the lifted switches apply to a window that routes a trade, or change any number a traded window
   produces?** No. The lift needs every block in the window to have length 0 (line 206). That is the same slice and
   the same `len(b)` test the vendored `flat_routing_available` uses, so the lift fires exactly when the vendored
   availability is False because no trade day exists. It never fires when trade days exist but lack times: that case
   is not lifted and the vendored check refuses it. I confirmed this synthetically: the untimed traded window gave
   `lifted False`, and `SharedDayDraws` raised D-351. On a traded window the draws dict is returned unchanged. The
   toy run shows a traded window's router timed, held, gap 5.0 and strict (`busy 1575`, `routed 556`). Beyond the
   router, `hold_to_own_exit` and `one_at_a_time` reach only the XFA checks (refused when lifted) and
   `provenance()`. A search of `extended/` and `scripts/` found no reader of `sd.provenance()`, `sd.flat_routing`,
   `sd.one_at_a_time` or `sd.hold_to_own_exit` other than the new `window_check`. `TierSizedDraw` and
   `SharedDayDraw` read the router only through `trade_index`.
2. **Is the vacuity check after the path sufficient?** Yes, and it is more than the path needs: see m-1. What makes
   the lift safe is the precondition plus the vendored early return. The reference test demonstrates the result:
   the empty window under the lift equals, in every record field and in the taken log, a run where the vendored
   availability reads an empty log as timed and the holding is on (`reference_equal: true`).
3. **A start whose window holds no trade: is it treated as the declaration and MEASURES define it?** Yes. Starts come
   from `survey_reading.starts_of`: every stride-th session of the block, with the window running to the block's end.
   That depends only on the calendar, never on the design's trades, so `E_h` (MEASURES 1.1, `obs_u >= h`) is the
   same for the design, every baseline and every seed. On the toy's empty window the unit records `rel = -147` on
   closes 1 to 20 (fees paid), `first_pass = -1` (no pass), and is kept in the records. Before this round such a
   start crashed the run. No version of the code ever dropped one, so there was no earlier selection to undo.
   Pairing: `baseline_arm` runs every baseline through `SRP.simulate`, so the same `window_draws` applies to a
   baseline's empty window. The coin lanes are keyed per start (`J.CoinLanes(..., start, ...)`), so an empty window
   that draws no coin shifts no other unit's coins.
4. **Could it bias pass or ruin, or treat sparse designs differently from dense ones?** No asymmetry is
   introduced. A sparse design's empty tail starts are no-pass, fee-paying units for the design and the baselines
   alike. That is what a user who bought on that day would get, and it counts against the design's pass measures,
   not for them. A design that never trades is refused by the gate's `supply` key ("a search year with no scheduled
   trade"). In the realised-risk gate a no-trade unit contributes W = B = 0 to the pooled share, so it leaves the
   share unchanged. It only lowers the S/(S-1) factor in the clustered standard error. The effect is negligible and
   makes the gate stricter, not looser. Whether a composite that rewards low cost or low ruin could favour idling
   is a question about the pinned composite, not this round. The supply floor keeps an all-idle design out.
5. **Do the tests and mutants fail without each guard? Is `check_block_times`' claim right?** Both sections pass. I
   ran them directly with `timeout 900`, one process at a time: `empty-window` returned ok (times 2131/2131/2131,
   all four mutants killed) and `window-check` returned ok (all three mutants killed). The gaps are m-1 and m-2. The
   claim is right. The vendored `gate_blocks` sets `entry_t` and `exit_t` from the table's `entry_t` and `exit_t`
   and `exit_by_rr[k]` from `exit_t_<k>`, ordering each day by a stable sort on `entry_t`. `check_block_times`
   re-derives the same order (a stable argsort of the day's rows on `entry_t`). It also checks the table's own
   `exit_t` against `exit_t_<own w>`, which is a consistency claim about `survey_route.build`. The independent
   re-walk confirms it on all 2131 toy trades, 1698 of them shortened by a window's flatten. A mismatch on real bars
   would refuse in `prepare`; it could not mislead.
6. **Any look-ahead introduced?** None in any number. `window_draws` does read the whole window, so it uses sessions
   after the start to choose the draws' configuration. That configuration has no effect on any output whenever it
   is chosen (questions 1 and 2), and the vendored availability already reads the whole window the same way. The
   cut-run identity (MEASURES 1.1) also holds. Take an exact-h run that is empty while its long run trades after
   h: the exact run is lifted and the long run is not, but both route nothing on days before h. So the events up to
   h are equal.

## What I tried that found nothing

- **The premise and the diagnosis.** The failed log shows the refusal raised in `SharedDayDraws.__init__` from
  `survey_replay.replay` line 198. A synthetic `gate_blocks` window with no trade gives empty-array `entry_t` on
  every day, `flat_routing_available` returns False, and the vendored code refuses D-351. That reproduces the
  pilot's error. The other explanation, trade days without times (which E-358's title suggests), is now refused in
  `prepare` by `check_block_times`. It is never lifted. So either cause ends in a refusal or in an exactly
  equivalent run.
- **Path tails:** `ReplayTable.historical_day` returns -1 past the window, with no wrap, so the extra day
  (`horizon_days = n + 1`) holds no trade.
- **Refusal branches:** the flip, cross-account and XFA second-trade or collect branches are refused when lifted. In
  F-13 a flip leaf is refused upstream (`refuse_flip`). No F-13 module sets `xfa_second_trade`, `xfa_collect_from`
  or `cross_account`, and no baseline job sets `cross_account`. These branches are unreachable, so they cannot
  silently drop a design.
- **Gap edge case:** `one_at_a_time = 0.0` counts as on (`is not None`) and is lifted correctly.
- **The race log** is a fresh list per lane in `TB.simulate`, so `check_vacuous`' `log` test cannot be tripped by
  another lane's or another start's entries.
- **The fast evaluator** (`topstep_fast`) never refused an empty window: its D-351 check reads only trade days. The
  replay now agrees with the screen's evaluator on tail starts instead of refusing where the screen produced a
  number. The audit's lever side compares through `SRP.simulate`.
- **Seeds:** the preflight's `window_check` uses `base_job(seed=pilot_coin()[0])`, the same seed the pilot already
  gives its base job (`f13_pilot.py` 304-306). With `replay=True` and no routing rule the draws use no randomness.
  No new seed and no new role.
- **Vendored tree and held-out years:** nothing under `vendor/` is touched (the diff stat shows six files under
  `extended/`, `scripts/` and `tests/`). The synthetic check's days are 2021 search-year weekdays, and no bar is
  read.
- **Typed figures:** the code has none. `WINDOW_CHECK_*` are fixtures of a synthetic check, not results.

## What I could not check

- **The real-bar route table.** On the real bars, I could not confirm that the table's `exit_t` equals
  `exit_t_<own w>` on every trade, or which start and window the pilot failed on. That would need a real-bar read
  during a heavy run that is already holding `run.lock`. Proposed check, light once the lock is free: call
  `prepare` on the pilot's first failing design and report `check_block_times` and the failing start's
  `sum(len(b))`. Expected: empty, and 0.
- **The full pytest wrappers.** I ran the two child sections the new tests wrap, and they returned the values those
  tests assert. I did not run `pytest` itself or the rest of the suite, because of the memory headroom under the
  running pilot (about 3.1 GB free).
- **Timing.** The lead's `f13-pilot-r8` run was already going when this review began. This note reviews the code,
  not that run.
