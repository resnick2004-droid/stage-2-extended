# Red team: the Q-294b build (wt/wt-features c067c2f on 98f25c9) -- 2026-12-11

Target: `git diff 98f25c9..c067c2f` (14 files: `extended/ts_read.py`, `ts_reader.py`, `ts_news.py`, `ts_ceilings.py`,
`ts_runner.py`, `ts_freeze.py`, `ts_screen.py`, `ts_synthetic.py`, `scripts/ts_screen.py` and five test files), against
the brief `docs/briefs/Q-294b_2026-12-11.md` and the pinned `prereg/F-15_trigger_screen_w1.md` (sections 4, 5, 9, 12,
14, 16, 17, 17a). The brief's framing (the worker's departure, "the last gate before run 1") was read as a claim to be
tested, not as the answer.

## Verdict: BLOCK -- one blocking finding, on run 2's path only

**B-1** (blocking): the `ts_rank` once rule is checked only against the clean checkout's own copy of the read ledger.
Section 16 runs run 2 from a checkout of the freeze row's commit, and that copy can never hold a run-2 line. So the
rule never refuses a second run 2 from that commit, whether after a crash or after a finished reading. I demonstrated
this on a synthetic tree.

Nothing in run 1's path (`ts_choose`, the news windows, k\*(1), the reporting items, the gate) was found to be able to
make a result wrong. If the lead wants run 1 before the full fix, the smallest correct change is for
`ReaderDoor.rank` to refuse (`NotBuilt`) until B-1's marker exists. B-1 still needs its full re-read before any run 2.

## Findings

### B-1 (blocking) -- the ranking read's once rule does not reach across clean checkouts

- **Where.** `extended/ts_reader.py:195-216` (`LedgerDoor.rank`: the loop over `self._ledger`) over
  `extended/ts_read.py:109-125` (`TSLedger._lines` reads `R.ledger_path(self.repo)`, the checkout's own
  `results/read_ledger.jsonl`). F-15 `:1213` ("Run 2 (from a clean checkout of the freeze row's commit)") and `:1229`
  ((f): "a crash spends the ranking read; no `repeat=` row is honoured").
- **Evidence.** `scripts/run_clean.py` makes each run with `git worktree add --detach <commit>` (`:219`) and accepts any
  `--commit`. Its own docstring (`:43-46`) expects "two runs made from commits whose copies lack each other's lines".
  The freeze row's commit comes before run 2, so its ledger copy has no `ts_rank` line. My synthetic check
  (scratchpad `b1_demo.py`: the test's own `_tree(freeze=True)`, a second `git worktree` of the same HEAD, `_clean_run`
  and `_run` patched as the test's `clean` fixture does) printed `tree granted ts_rank` and then
  `second granted ts_rank`. Both checkouts were granted. `test_the_reader_door_ledgers_and_holds_the_once_rule`
  (`tests/test_ts_q294b.py:156`) only shows the rule inside one tree, so it cannot fail on this.
- **The failure it allows.** Run 2 crashes or finishes, and another `run_clean.py --commit <freeze row commit>` runs
  run 2 again. The door grants `ts_rank` again and the ranking years are read twice; a better second reading can be the
  one reported. The same happens if the first run's ledger line is dropped by `--remove --discard`, or is not yet
  committed. "A crash spends the ranking read" is then a procedural promise, not a mechanism.
- **Remedy.**
  - Take a create-only marker in the shared git repository before the ledger line, refusing if it exists. Clean
    checkouts are worktrees, so refs are shared. For example `git update-ref refs/s2x/ts-rank/<declaration id> HEAD
    0000000000000000000000000000000000000000`, where the all-zero old value means "must not exist", plus one ref per
    category for the category clause. `--remove` must never delete them.
  - Add a test with two `git worktree`s of one commit: the second `rank` must refuse.
  - The interim fix is `ReaderDoor.rank` raising `NotBuilt`.
  - Out of this build's scope, for the lead: the reader's own held-out `_once` (`extended/reader.py:736`) reads the
    checkout's ledger the same way. Rule 2 and the verdict machinery do not close a second run of the joint test from
    the same commit either.

### Minor findings

- **m-1 (minor) -- the purposes live outside the reader** (the worker's declared departure; `extended/ts_read.py:1-21`,
  `:58-70`).
  - F-15 `:1206-1207` and `:1246-1249` say the reader refuses `ts_choose` from 2022-01-03 on, and that the purposes are
    added to `extended/reader.py`.
  - As built, `reader.read_bars(..., purpose="ts_choose" or "ts_rank" or None)` for 2022-2023 from any caller other
    than the door is a plain choice-block read: not refused, not ledgered, invisible to the `ts_rank` once rule.
  - Run 1's own path is guarded three times: `ts_span` with the door's token; `LedgerDoor.bars` (`:228-240`); and
    `check_session` on every returned day and in every source. So run 1 cannot compute a ranking-year trade.
  - Remedy: a decision row recording the departure (the W42 freeze), its reach (the screen's runs, not every caller),
    and moving the token check into `reader.authorise` when W42 lifts.
- **m-2 (minor, needs the lead's ruling before run 1) -- k\*(1) pools NY's two lever sessions**
  (`extended/ts_ceilings.py:30-34`, `:66-95`; pinned by `test_k_ceiling_hand_computed`, `tests/test_ts_q294b.py:374`).
  - `resolution_range`'s rule (`compute_map`, `map_frame`) computes a ceiling per lever session (`ny_am`, `ny_pm`
    separately). F-15 `:492-494` says "by `resolution_range`'s rule" but keys k by S1 session.
  - The worker chose the pooled share, which is labelled in the docstring as an interpretation. The per-lever-session
    alternative (take the smaller of the two ceilings) gives a lower or equal k\*(1).
  - It was chosen before any read, and K2 still binds per variant, so it cannot pass a variant falsely. But it moves
    k\_1 and k\_2 and NY's supply. The lead should adopt one form under a row before run 1.
- **m-3 (minor) -- k\*(1)'s inputs beyond the two pinned blobs.**
  - `_prod_ceilings` (`extended/ts_runner.py:170-197`) runs `f13_resolution_map.setup()`. That reads
    `prereg/DRAFT_F-13_topstep_survey.md` (through `f13_pilot.block`), F-13's pilot coin seed (it re-draws the base
    design: a reproduction of a pinned object, not a new role), `results/s1_range.csv` (a 2020-2023 range file,
    supplied) and the survey route modules. None of these is pinned by F-15's blob ids.
  - I checked that, at c067c2f, the reference cell's first and last offsets do not move across F-13's S1 box. For
    `ny_am`, `ny_pm` and `london` the (first, last) pair was constant at five k points. The base's global levers are
    firm-path levers that the at-caps route does not read. The S1 box therefore does not enter k\*(1) today.
  - Master's staged Q-282 edits to `survey_parts.py`, `survey_route.py` and `survey_runner.py` were read and are
    additive (job keys, phase-w defaults); `route()` for a one-w design is unchanged.
  - Run 2's recompute catches drift between the two runs, but nothing catches drift before run 1.
  - Remedy: write each lever session's reference route identity (`rt.design_id` and `rt.provenance`) into run 1's
    manifest and the freeze file, with a test holding today's value.
- **m-4 (minor) -- the variants ledger's count.**
  - `variant_rows` is written by run 1 for every variant read (`extended/ts_runner.py:1047`) and again by run 2 for
    each pick (`:1162`). F-15's rows will be 124 + (at most 8). F-15 `:42` says the ledger "holds 124 rows".
  - In the staged mode, only the variants read get rows (at most 94).
  - The ids are distinct and the `run`/`role` fields tell the rows apart. State the counting rule: distinct variant ids
    = 124 (all counted, read or not).
- **m-5 (minor) -- the tercile split is partial.** `summary` writes only `trades_t{k}` and `e_bar_t{k}`
  (`extended/ts_runner.py:604-609`). Section 12 (`:1053-1055`) asks for every column per tercile (win rate, R:R,
  expectancy in R and dollars). These can be recomputed from the trade file, which keeps `trail_ny`. They are beside
  and decide nothing.
- **m-6 (minor) -- walk_net's time limit.** T runs from the fill to the bar ending 15:08 (`extended/ts_runner.py:448`).
  A news window's start, known at the fill, ends a position earlier. Beside only; state it, or use
  `T.rules_for(live, ctx).walk_end`.
- **m-7 (minor) -- the dollars' costs.** `trade_dollars` (`:419-432`) uses `fills.yaml`'s
  `round_turn_by_instrument` (Topstep's all-in fee), while `net_r` uses the `assumed` profile's `fee_by_stop`. This is a
  labelled interpretation of "its own costs"; state it beside.
- **m-8 (minor) -- test weaknesses.**
  - `test_production_ceilings_refuse_a_ranking_year_day` (`tests/test_ts_q294b.py:423`) also accepts `RunRefused`, so a
    blob-check refusal would pass it for the wrong reason. Match `RankingYearsRefused`.
  - No test runs `_prod_ceilings` (`Reference.route` and `counts_on`) end to end, even on synthetic bars, so its first
    real execution is inside run 1, after the `ts_choose` ledger line. I smoke-tested the route's construction without
    bars: all five lever sessions build one `p14` component, market, L = 5. A small synthetic-history test of
    `counts_on` is still owed.
- **m-9 (minor, fail-closed) -- pin parsing in later rows.**
  - `pin_shas` (`extended/ts_screen.py:136`) reads any 64-hex that follows F-15's path in one cell before another path.
    A later row written as "`prereg/F-15_trigger_screen_w1.md` run 1's result sha256 `<hex>`" would make `check_pin`
    refuse every run.
  - `check_freeze_row` needs exactly one row pinning the freeze file in the `` `path` sha256 `hex` `` form.
  - Both fail closed; they are readings for the lead's wording of the run-1 and freeze rows.
- **m-10 (minor) -- the declaration's form.** `ts_authorise` accepts a backslash path, but `LedgerDoor.rank` compares
  the raw declaration string (`extended/ts_reader.py:200-204`), so a backslash form escapes the by-declaration clause.
  The category clause still binds, and run 2 passes `TSS.DECLARATION_REL`. Normalise it.
- **m-11 (minor) -- "parsed from the rows' rules".** `ts_news.RULES` (`:78-95`) types each rule's parameters (10:00,
  3, 7, 14, Thursday) beside a quote that the test holds to the row. The numbers are held by the hand-picked days, not
  by the quote. Acceptable; say so in the hand-back.

## What the lead must state beside run 1's reading

1. **The departure (m-1).** The screen's purposes are enforced by the screen's door, not by `extended/reader.py`.
2. **k\*(1)'s form.** NY's lever sessions are pooled (m-2), under the lead's ruling. The walks use no news window, as
   in `resolution_range`'s world, while K2 counts news flattens.
3. **What run 1 reads besides the grant's bars.** `results/s1_range.csv` is supplied and read only to admit and build
   the reference design (m-3). The calibration record is supplied too. The base design is re-drawn from F-13's pilot
   coin seed (a reproduction).
4. **The reporting interpretations.** The dollars use the Topstep all-in round turn (m-7). `walk_net`'s T runs to 15:08
   (m-6). The tercile split is partial (m-5).
5. **Run 1 has no once rule** (only `ts_rank` does). Its ledger "start" line is written before any bar, so a crash is a
   failure-protocol case: diagnose, never rerun until it passes.
6. **Until B-1 is fixed**, collect run 2's ledger line at once after any run 2 exit, never `--remove --discard` it, and
   never start run 2 from a commit that lacks an earlier run 2's line.

## What I tried that found nothing

- **Held-out and confirmation reach.**
  - `TS_SPANS` end before 2024-01-02 (`ts_choose` 2020-01-02..2021-12-31; `ts_rank` 2021-11-01..2023-12-29), and the
    test ties them to `ts_screen`'s dates.
  - `ts_span`, `LedgerDoor.bars` and `check_session` each refuse 2022-01-03 under `ts_choose` and 2024-01-02 under
    anything.
  - `reader.authorise` refuses the judged block to an F- declaration that is not the market's held-out declaration
    (Q-194e), and refuses 2026-07-17 outright.
  - `ts_news` refuses any date outside 2020-01-02..2023-12-29.
  - A `ts_screen` ledger line (`what.kind` `ts_screen`, `judged_first` None, declaration kind `ts_screen`) is not
    "family", so it cannot spend NQ's held-out window under rule 2 (`_market_once`). It carries every `LEDGER_KEYS`
    field, so `read_ledger`, `ledger_growth` and `--collect` accept it.
- **The grant.**
  - `ts_authorise` needs a clean run (`R._clean_run`) and that run's id, F-15 by path, its LF sha256 equal to the
    constant, and the log's pins exactly that sha. On the real `DECISIONS.md` (and master's staged copy) `R.pins` gives
    `{E-400's sha}`, and `pin_shas` agrees.
  - `ts_rank` needs `check_freeze_row` (one pin row, HEAD's file equal to it, the row's first commit an ancestor
    holding the file).
- **The once rule within one tree.** By declaration and by category; the recompute first and finished; a second door
  over the same ledger refuses. All of these pass.
- **Look-ahead.**
  - The news windows are calendars published in advance. The blocks read only their own month or week. The month-end
    shift test kills its planted mutant.
  - `Window` spans the bars stamped release - 5 to release + 5 inclusive, the same as `triggers.release_window`. ET to
    CT conversion is on each date.
  - The BLS holiday rows (2020-2023) include Juneteenth 2022 and 2023 and Inauguration Day 2021. 2021-06-18 is absent,
    which is the conservative side.
  - `walk_net`'s sigma reads bars with END index at or before the alert (the arrays are END-indexed, per the walker's
    docstring). The test moves bars from index 600 (alert 599) and changes nothing.
  - k\*(1) checks every history day against the choice years and filters counts to 2020 and 2021 (a planted 2022 count
    is ignored).
  - The m-3 own-bar rule uses `fill_slot + 1`, which is `fill.bar` (`triggers.Execution.fill_slot = fill.bar - 1`).
- **Mathematics.**
  - `trade_dollars` matches `net_r`'s tick accounting (entry 1 market / 0 resting, exit by kind, flatten 2).
  - `walk_net` passes c = 10^9 (L = l), x_target 0, x_stop `STOP_EXIT_TICKS`, x_flat 2; R-10's step and steps come
    from sigma, T and `WALK_MAX` only. Timed: 0.02-0.09 s a call, so the cost is negligible.
  - `record_verdict` rebuilds `band_hi` from level and R and uses `CAL.verdict` (missing lines refuse). The mean check
    is one-sided, as `pass_line` is.
- **The gate (m-1, m-2 of the Q-296 read).**
  - A gate passed inside a clean run is refused, and an AST test keeps `scripts/ts_screen.py` from passing one.
  - `check_same_calibration` compares sha256s.
  - Planted records (sizes, declaration sha, lying rows, code changed and committed or dirty, an unknown commit) are
    each refused by name.
  - None of `CALIBRATED_CODE` changed in this commit; `ts_synthetic.py`'s two-line change only adds an argument.
- **Seeds and vendor.**
  - No new draw. The m-5 test re-uses W4's stream-1 index on purpose (a test, same draw).
  - The record, the results and the variants rows carry F-15's block as metadata only.
  - No file under `vendor/` changed.
- **Tests.** I ran `tests/test_ts_q294b.py` in the worktree (`OMP_NUM_THREADS=1`, timeout 900): 38 passed in 142 s. I
  traced the mutants: dropping `ts_span` in `_read`, the window ±1 bar, business days without holidays, `own_bar` at
  `fill_slot`, the dollars without exit ticks, and the years unfiltered in the ceilings. Each breaks a named assertion.

## What I could not check

- The identity at 4 paths, the fast tier at the tip, and `tests/test_ts_runner.py` / `tests/test_ts15_build.py` (not
  re-run: one test process at a time; the hook was running).
- Run 1's real cost and memory with production k\*(1) and the news calendar.
- `price_levels` on a real trade file. Real columns such as `trail_ny` and `held` were not scanned; scan run 1's trades
  file before it is committed.
- E-383 and E-387 (1) beyond the quoted phrases.
- Whether F-13's DRAFT space part changes before run 1 (m-3's fingerprint would catch it).
