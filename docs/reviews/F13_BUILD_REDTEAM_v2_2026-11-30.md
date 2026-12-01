# Red-team read, second: F-13's whole build branch (wt/wt-fs2 at febb0c0), 2026-11-30

## Scope

This is the build read E-321 (8) asks for: the whole of `git diff master...wt/wt-fs2` (26 files), including the two
earlier commits no build read had covered:
- 94f4d40: `survey_parts.py`, `survey_seeds.py`, the screen in `survey.py` and `search_space.py`, and the S1 pin;
- 40c4ab4: `survey_replay.py`, S5 held at the mix, and the A10×A12 refusal.

I also read the two fix rounds, 56dc859 and febb0c0. I read them against:
- E-313, E-315, E-317, E-321 and E-322 on master;
- my first note, `docs/reviews/F13_BUILD_REDTEAM_2026-11-29.md`;
- the draft on wt-fs1 at cf0de24 (the lever rows, section 7's k_max, the count at 1005-1020);
- `docs/plans/LEVER_TABLE_topstep50k.md`;
- the vendored engine the build calls.

The brief told me which fixes the worker claims and how the lead ruled. I treated those claims as things to test, not
as findings. I put every probe I could on a toy and ran it.

## Verdict: **PASS with minors** (stands with readings)

No finding is blocking.
- Each of the first read's three blocking findings is answered, and I re-ran the probes that apply.
- **The causal out-of-room threshold** is S1's declared floor for every design. A run that reads the log through the
  shared cache is refused. A playbook that ends at the log minimum is killed by the decision check.
- 94f4d40 and 40c4ab4 hold: the replay's identity, the A10×A12 refusal, S5, the seeds, the screen and the parts. I found
  no look-ahead in `levers_of` or in the replay's inputs.
- **All 323 of the build's tests pass**, run one file at a time.

There are eleven minors (m2-1 to m2-11). Three of them matter more than wording:
- **m2-1:** the "unchanged after" check and the source pin do not cover the link from the path to the draws. My probe
  restores the log minimum through that link and neither check fires. Today the vendored tree's byte pin is what
  protects this.
- **m2-2:** `min_rpc` defaults to the vendored rule. The survey's reading call (not yet built) gets the look-ahead if it
  leaves the argument out.
- **m2-3:** E-321 (4) treats every baseline's stop as fixed. P-14 trades FV3's three rungs, so that premise is not exact.

## How the first read's findings stand

**B-1 (blocking: the playbook's routing, stand-aside and end differed from the engine's) — answered.**
- `log_problems` now checks every engine decision, not only booked trades (`survey_playbook.py` 417-474):
  - every `can_take`;
  - every `out_of_room` call, at the session's start and at its close;
  - every sizing call, whether taken, stood aside or unsized.
- These come from a test spy on `TierSizedDraw` (`survey_runner_child.py` 246-289).
- Each mutant writer is killed by its check:
  - `never_end` and `end_at_trade_stop` on the registered job;
  - `never_stand_aside` on a variant job whose stand-aside binds.
- My own mutant, a playbook that ends at the window's log minimum (26.5 dollars against the floor's 22.5), gives 1,880
  problems. The real playbook gives 0.
- A15's label now names the `able` routing (`survey_runner.py` 94-98; the page's routing lines).

**B-2 (blocking: the page left out the design's values) — answered.**
- `lever_lines` (`survey_playbook.py` 227-290) prints every searched, held and declared lever with its value, read from
  the job. It refuses if the set of levers differs from the runner's.
- Component parameters and T6 are rendered.
- `page_problems` reads each value again from the job. Three dropped-lever pages and a dropped-cutoff page are killed.
- Ten single-lever moves each change the page.
- I rendered the toy design and a house_stop/Consistency design. Every value is present. The wording residue is m2-5.

**B-3 (blocking: the out-of-room end read the whole window's narrowest stop) — answered, with m2-1 to m2-3.**
- `causal_offered` fills `SharedDayDraws._offered[0]` with S1's floor (45 ticks × 0.5 = 22.5 dollars a micro) at
  every R the policy asks for. It refuses unless the cache is one empty dict.
- `check_offered` refuses after the path if the cache gained a key or changed a value (`survey_replay.py` 130-151).
- `causal_min_rpc` (`survey_runner.py` 344-352) is the floor for every design. It refuses a component without S1's k.
  `run_unit` refuses a caller-supplied `min_rpc` (458-459).
- Every issued stop is at least the floor: `stop_on` refuses a rounded stop outside the caps (`survey_route.py`
  469-484). The blocks' risk a micro is `stop_ticks × tick_value` (`score_fv3_grid.py` 1205), in the same unit.
  So the causal threshold is never above the log minimum: an account ends no earlier than under D-318, only later.
- Tests (a), (b) and (c) pass. I checked that (c)'s kill comes from `check_offered`: the mutant run raises
  `ReplayRefused`, and nothing else in the path raises it.

**The minors:**
- **m-1 — answered.** `JOINT_CAP` is in `RUNNER_MAP` A7, the provenance and the page. The draft's sentence is still
  owed with the fills.
- **m-2 — answered.** `prepare` no longer rebuilds the policy, and tests run at A3 `one` and `cap`. The guard it added
  cannot fail (m2-7).
- **m-3 — answered.** A9 and A19 off their readings are refused.
- **m-4 — answered.** The controls run. On the A4 `naf` control I checked that the loader refuses by the right term
  (`back2funded_fee_by_pricing_path`) and admits `naf` with A12 = 0 (m2-9).
- **m-5 — answered.** My probe shows the planted house-check mutant is killed by
  `house_purchases_after_trigger = 82`, `house_fees_not_ahead = 9` and `house_closes_not_ahead = 116`, not by a crash.
- **m-6 — answered.** There are 26 pairs, each on three toys.
- **m-7 — answered.** The seed is shown inert by `seed-inert` (two derived path seeds, every field equal). The
  survey's call is still unbuilt.
- **m-8 — answered.** `run_unit` refuses `as_walked`, `rebooked`, `vendored` and `min_rpc`.
- **m-9 — confirmed** by E-321 (6).

## Blocking findings

None.

## Minor findings

### m2-1 (minor): the cache check and the source pin do not see a draw built off the shared cache

- **Where:** `extended/survey_replay.py` 92-101 (`CACHE_SOURCES_SHA256`), 146-151 (`check_offered`), 186-187 (the factory
  wrappers).
- **What is pinned:** `SharedDayDraws.__init__`, `draw_for`, `TierSizedDraw.__init__` and `_min_offered_rpc`.
- **What is not pinned:**
  - the path's link to `draw_for` (`SharedDayDraws.factories`, `lockstep_kwargs`);
  - the reader that chooses the key and compares (`TierSizedDraw.out_of_room`, `set_risk`).
- **Why the run check cannot help:** `check_offered` inspects only the shared dict. A draw holding a private cache can
  read its own log and the check stays silent.
- **Probe** (`scratchpad/rt2/probe_cache.py factories`): I patched `factories` in-process so that each draw holds its
  own empty cache. On the range-scaled toy (`WIDE`):
  - the run completed;
  - `cache_source_problems()` returned [];
  - `check_offered` passed;
  - out-of-room ends went from 57 (causal) to 79, which is the log minimum restored.
- **Why minor:** `tests/test_vendor_integrity.py` byte-pins the vendored tree, the pre-commit hook runs it, and clean
  runs come from committed commits. So no clean run can carry such a change. The residual risk is a change in this
  repository's own wrappers: `AccountingDraw.__setattr__` and `RaceOver.__setattr__` forward attribute writes to the
  vendored draw.
- **Remedy:**
  1. In `replay`'s two factory lambdas, refuse a draw whose `_min_rpc is not cache`. Check this at construction and
     again after the path, keeping a list of the draws.
  2. Add `out_of_room` and `factories` to the pin.
  3. Plant my probe's mutant in (c).

### m2-2 (minor): the replay's `min_rpc` defaults to the vendored log minimum

- **Where:** `extended/survey_replay.py` 157 and 201 (`min_rpc: float | None = None`); `survey_route.route_simulate`
  passes `**kw` through.
- **The failure:** today's runner always passes the threshold, and `run_unit` refuses an override. The survey's
  reading call (`DesignRunner.__call__`) and the baselines' runs at the survey are not built yet. A later caller of
  `SR.route_simulate(..., levers=...)` or `SRP.simulate` that leaves `min_rpc` out gets D-318's whole-window minimum
  silently, which is the B-3 look-ahead.
- **Remedy:**
  - make `min_rpc` a required keyword;
  - pass an explicit `VENDORED` sentinel in the identities;
  - or have the reading item's static scan require `min_rpc=` on every call.

### m2-3 (minor): not every baseline's stop is fixed (P-14 trades three rungs)

- **The premise:** E-321 (4) says the baselines' stops are fixed, so the vendored window minimum equals "a fixed
  stop's own value". Identity (a) tests that only on one-stop toys (`tests/survey_runner_child.py` 392: 50 and 80
  ticks).
- **P-14 is not one-stop.** Its row in `results/h4_registered_constants.csv` has `stop_ticks` 0. It is "FV3-C's design
  on the 30-minute breakout" (`vendor/stage2/config/scoreboard.yaml`). FV3's ladder has three rungs, chosen per trade by
  the room to a level: half 50, full 100, double 200 ticks (`fv3_corrected_portfolio.yaml` 122-126), and each rung's
  availability depends on R (D-318). P-15 and P-16 are fixed (100 and 150).
- **The failure:** for P-14, the vendored threshold is the narrowest rung that occurs in the start's window at the
  state's R. A short window, or a high-volatility stretch, with no half-rung trade reads 100 ticks, not 50. Combines with
  room in [25, 50) dollars then end under the baseline and would sit under the designs' rule. The conventions differ.
  The direction favours the baseline, so this is conservative for a design's pass, and the band is narrow.
- **Remedy (for the reading item, not this build):**
  - run P-14 at the survey with `min_rpc` set to its narrowest rung offered at the R, declared;
  - or show, on the search years' stop columns only, that every H4-B start window holds a 50-tick trade at the
    combine's R.
  The check reads no outcome, only `stop_ticks` and the R availability on 2020-2023. It is light: one pass over P-14's
  search-year trades.

### m2-4 (minor): data-dependent dead steps of A18's shape exist for A3 and A8

- **The question:** E-321 (3) and E-322 removed A18's one structural no-op. I asked whether any other lever has the same
  shape and probed the likely ones (`scratchpad/rt2/probe_noop.py`).
- **No other structural no-op.** I checked A3 `cap`, A4, A5, A10, A11, A12 and A18 under the others against the code:
  - A3 `cap` acts on the evaluation whatever A5 is;
  - Back2Funded eligibility reads `n_payouts`, not the path;
  - house money's three rules differ.
- **Two data-dependent ones:**
  - **A3 `one` = `all`** whenever no account ever gets two trades in a trading day. On the single-slot toy (only the NY
    AM `rl3` slot; the table's busiest day is one trade):
    - the two runs book the same 330 trades;
    - every journey field (`rel`, `first_pass`, `first_pay`, `accounts`, `balance`) is equal;
    - the only differences are the trade rows' labels `policy_id` and `policy_max_trades`.
  - **A8 `on` = `off`** whenever no pass ever waits for a funded seat. On the three-slot toy, every record field and
    the taken log are identical.
- **The failure:** the plateau reads such a neighbour, and it holds trivially. It counts toward "at least 4 read"
  without information. A3 always has the real `cap` neighbour as well, so no lever is left untested. The ledger counts
  both cells, which is conservative.
- **Remedy:** the plateau's record marks a neighbour whose journey equals the centre's in every field as a dead step,
  beside the verdict. The lead rules whether a dead step counts toward `min_neighbours`. That rule belongs to the draft,
  and the draft is not yet pinned.

### m2-5 (minor): three page sentences understate what the design does (`extended/survey_playbook.py`)

- **240-242:** `house_stop` says "buy no more evaluations and pay no rebill". It leaves out the activation rule that
  both house rules apply (`levers_path.py` `withholds_activation`): after the trigger, a pass is activated only if net
  cash stays above zero after the fee; otherwise it waits.
- **265-266:** A7 states a ceiling, "at most N evaluations running at once". The engine fills every free slot each
  evening while the cash, the budget, the house rule and A8 allow (`levers_path.py` 1486-1500). A reader could run
  fewer.
- **355-357:** "sits until a rule ends it" names no rule. On this job, what ends a sitting evaluation is a rebill
  withheld under house money, or the horizon. Meanwhile it is still billed and holds an A7 slot.
- **Remedy:** wording only, under `page_problems`:
  - "keep A7 evaluations running: buy one each evening a slot is free, the cash, the budget and the house rule
    permitting";
  - add the activation clause to `house_stop`;
  - name what ends a sitting evaluation.

### m2-6 (minor): the parts' shift-invariance test cannot catch a one-bar look-ahead

- **Where:** `tests/test_survey_parts.py` 242 keeps `r["alert"] < t` after replacing the bars stamped at t or later,
  with the cuts at fixed slots (229).
- **Why it misses:** a decision at alert a that reads the bar stamped a (still open at a) would need t ≤ a < t to be
  caught, which is impossible.
- **Why minor:** the route's own test holds the same function `SR.decisions` at `alert <= t`, with cuts at the
  offers' own alerts (`tests/test_survey_route.py` 849, 822-835), so nothing is uncovered today.
- **Remedy:** `<=`, with the alerts among the cuts.

### m2-7 (minor): `prepare`'s "policy that runs is the policy checked" guard cannot fail

- **Where:** `extended/survey_runner.py` 413-414.
- **Why:** `args = {**job.args, "draws": ...}` shares `path` by reference, so the identity always holds.
- **What answers m-2:** `prepare` no longer rebuilds the policy, and the A3 tests hold the policy that runs. This
  guard is only a tautology.
- **Remedy:** delete it, or compare against the policy `check_policy_reads` was handed.

### m2-8 (minor): one replay-identity mutant is killed by a crash, not by the identity

- **Where:** `tests/survey_replay_child.py` 119 and 149.
- **What I saw:** my probe shows `horizon-short` raises `ValueError: cannot reshape array of size 195 into shape
  (3,66)` in `three_way_baseline.simulate` (`n_diffs` -1). The other three mutants are killed by diffs (122, 9 and 65).
- **Remedy:** assert `n_diffs > 0` for each mutant, or record the crash as that mutant's declared refusal.

### m2-9 (minor): the cross child's naf control catches any exception

- **Where:** `tests/survey_cross_child.py` 218-220 has `except Exception`.
- **What I saw:** today the refusal is the right one (`UnverifiedTerm back2funded_fee_by_pricing_path`), and the
  loader admits `naf` with A12 = 0. But a crash would also pass the control.
- **Remedy:** match the term.

### m2-10 (minor): the engine's label still names 3452952

- **Where:** `extended/survey.py` 136 and 2165.
- **What I saw:** Q-234 changed `search_space` (`Screen`, `Protocol.start_stride`, `CellLedger.promote`), but the
  survey's params record the engine as `wave34+q192@3452952`.
- **Why minor:** what binds is `engine_sha`, the code closure, so no check is affected.
- **Remedy:** a label naming Q-234's change.

### m2-11 (minor): `prepare` admits `news_windows=None`

- **Where:** `extended/survey_runner.py` 394-401, passed to `SR.build`.
- **What I saw:** with None the route opens no news window (`survey_route.py` 540), so there is no E-202 (2)(a) blackout
  and no flatten. The tests pass None on synthetic bars, which is right there.
- **Remedy:** the survey's reading call (unbuilt) must pass the declared windows. Have `prepare` refuse None outside a
  test marker, or let the reading item's static scan require them.

## What I tried that found nothing

- **The build's tests, one file at a time** (`OMP_NUM_THREADS=1`, `timeout 1500`, `-o addopts= -p no:cacheprovider`),
  all passing, 323 in all:

  | File | Passed | Time |
  |---|---|---|
  | `test_survey_seeds` | 6 | |
  | `test_survey_replay` | 8 | 76 s |
  | `test_survey_runner` | 13 | 199 s |
  | `test_survey_playbook` | 10 | 25 s |
  | `test_survey_cross` | 2 | 68 s |
  | `test_survey_parts` | 29 | 98 s |
  | `test_survey_bound` | 7 | |
  | `test_survey_news` | 10 | 71 s |
  | `test_s1_range` | 27 | 22 s |
  | `test_survey_route` | 46 | 47 s |
  | `test_survey` | 165 | 331 s |

- **Can any path still reach the log minimum?**
  - `out_of_room` is the only reader of `_min_offered_rpc`. The session-start check (`levers_path.py` 1033) and the
    close check (1252) both use it.
  - Funded draws return before reading it, because their room is not capped.
  - `can_take` reads no minimum.
  - Reactivated accounts get their draws from the same factory, so they use the same cache.
  - `route_simulate` with `levers=None` and a `min_rpc` keyword raises a TypeError; the runner always passes levers.
  - `DesignJob.min_rpc` 0.0 is refused by `causal_offered`.
  - An unset R (`_rr` None) at an end check would miss the cache and be refused, not run silently. Policy leaves are
    decided before the end check (1016-1036).
  - The units are consistent: `micro_tick_value()` = `stop_caps()["tick_value_mnq"]` = 0.5; `registered_sizing`
    depends on the tick value, so `check_sizing` refuses a mismatched one (probe).
- **The playbook on its own check:** zero problems on the toy, with 10,908 offers, 4,089 end checks and 1,096 sizing
  calls.
- **A18:**
  - `cells(A5, A18)` = 3, and `cells(A3, A5, A18)` = 9.
  - `k_max` = 73, equal to the draft's 74 less S5.
  - From a Standard+lock design, the A5 step to Consistency repairs A18 to None.
  - From a Consistency design, there is no A18 step. Its A5 step re-activates A18 at `lock` (the categorical centre).
    That is a one-step neighbour of the same cell, because Consistency with either A18 value is one cell.
  - A toy design carrying `lock` under Consistency is refused by the space.
  - A18 `elig` runs the vendored `FundedAccount`, which RD-02's identity equates with `PPElig`. `lock` runs `PPLock`.
    The step therefore differs by L1 and its declared held-state rule only.
- **The first read's moves probe, re-run** (`scratchpad/rt/probe_moves.py`): A3 `one` and `cap`, A5, A18, A11, A6, A10
  and A12 each move the run.
- **Mutant kills are real:**
  - the five bound mutants each fail `bound_problems` by its estimate or its sum of c_u², not by a crash;
  - all six cross mutants are killed by their counters or comparisons;
  - the space refuses A10×A12 and `naf`×A12 (class `rule`).
- **94f4d40 and 40c4ab4:**
  - The replay equals the baseline mode path for path with every lever off.
  - The swaps of `TB.replay` and `TB.RaceOver` are under locks, are refused unless the original is in place, and are
    restored in `finally`.
  - The two locks are always taken in one order.
  - `levers_of` reads only the design and the record's fee and window, and refuses A10 with A12.
  - Each lever alone moves its counter.
  - S5 is held at `mixed` by the space (fixed) and by the runner (`HELD_CELLS`).
  - `s1_range.load_range` refuses any file other than the pinned sha256.
- **The screen:**
  - its seeds are disjoint from the deciding and re-read indices;
  - it is bound in the protocol's sha256;
  - promotion applies the floors on the screen reading;
  - later rounds and the finalist order read the deciding size only;
  - `check_starts` holds each size to one start set;
  - the memo is keyed by the starts;
  - the keep rule is the point estimate against every baseline, with the one-sided check beside it and not deciding.
- **Leakage:**
  - `SR.build` refuses days past the search years (`check_search_days`);
  - `Protocol` refuses held-out blocks;
  - `run_survey` refuses a variants ledger holding a held-out row;
  - no `heldout` role is issued (`issue` refuses it as a spare).
- **Seeds:**
  - the block appears only in `survey_seeds.py`, the draft, and the gatekeeper review, across every branch and remote
    ref;
  - no neighbouring value appears anywhere;
  - the block is disjoint from `three_way_seeds`' H3 and H4 roles and parts (refused at import);
  - the three index ranges are disjoint;
  - every new random draw in the tests derives from the tests' role.
  - `tests/test_survey.py`'s screen fixture seeds are the survey world's own small indices, already present in that
    file (line 1929). No new seed role. No seed value is quoted here.
- **Hygiene:**
  - `git diff master...wt/wt-fs2 --stat` on `vendor/`, `results/`, `prereg/`, `config/`, `data/`, `docs/` and the
    record files is empty;
  - the worktree is clean at febb0c0;
  - no H3 build file (`h3a_report.H3_BUILD_FILES`) changed;
  - the tests use synthetic bars only;
  - I read no NQ bar and nothing from 2026-07-17. The only result file I opened is the registered-constants file's
    four rows.

## What I could not check

- **The draft's fills.** wt-fs1 is still at cf0de24. The draft still lists S5 as searched and A15's old label, and has
  neither A18's condition, nor the A3 ruling, nor the causal end, nor m-1's sentence. Its count at 1005-1020 and its
  k_max at 761 are consistent with the code (74 less S5 is 73). The rest is owed to the fill's read (E-311, E-315 (5)).
- **The size of m2-3** on P-14's real windows. The check is specified there.
- **The survey's reading call and the baselines' runs at the survey.** They are not built. m2-2, m2-3 and m2-11 are
  their preconditions.
- **The route's redraw and overlap conventions** (the router holds positions to the log's exit times while the race
  redraws them; N-5's overlaps are kept beside). These are Q-215's and H3's, reviewed before, and not this build's.

Probes, all synthetic and light, are in `scratchpad/rt2/`: `probe_cache.py`, `probe_noop.py`, `probe_kills.py`,
`probe_a18.py`, `probe_space.py`, `probe_ctrl.py`, `probe_tv.py`, `probe_page.py`. The first read's `probe_moves.py` is
in `scratchpad/rt/`.
