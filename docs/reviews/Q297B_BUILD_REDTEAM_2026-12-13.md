# Red-team review: Q-297b, the combined survey's pre-pin build (wt/wt-features d4ba541)

**Target:** `git diff master...wt/wt-features` at d4ba541 (19 commits, 55 files, wt/wt-levels' parts 3 and 3b merged
in), against the draft it builds, `prereg/DRAFT_F-XX_combined_survey.md` (the deciding-files line amended, the rest
frozen at a4ca293 under E-413 (3)). Rulings read: E-411 to E-415. Briefs read: Q-297b, part 2, part 3.

**Scope:** what the brief allows. I block only on the five material classes: held-out or confirmation leakage;
look-ahead; math, EV or false-pass errors; engine or rule identity drift; seed collisions or vendored tampering. I
judged the code against the draft, not the draft itself. The brief listed nine points to examine and said they were
not expected answers. I treated them as places to look and formed my own view on each.

## Verdict: BLOCK

There are two blocking findings, both of the false-pass kind.

- **B-1.** The registered baselines are not read under the declared news calendar. The build removes their offers that
  fall in a window, but it never adds back the offers that their own registered calendar excluded and the family's
  rule admits. Those are FOMC days and the BLS-morning cut. The designs trade those offers; P-14, P-15, P-16, P-14e and
  P-16e do not.
- **B-2.** The survey's run takes every non-grid lever from a `--base-design` JSON given at run time. Nothing checks
  that file against the declaration. Neither the code nor the spec check holds the declared fixed levers (sessions,
  L = 5, entry type, A4 to A18, S5, S1's stops).

The minor findings, m-1 to m-9, are listed after them. m-1 is minor by label, because it causes no false result, but it
kills the run. I recommend fixing it in the same round.

This is the build's first red-team block (E-326's count starts here).

---

## Blocking findings

### B-1 (blocking: false-pass; the baselines are not on the design's convention). The rule only removes offers from the registered baselines; it never adds the offers it admits

**Where:**
- `extended/combined_news.py:169-179` (`NewsRule.registered_cut`).
- `extended/combined_news.py:287-305` (`registered_removals`, whose docstring says: "The offers the registered calendar
  removed and the rule admits are not here").
- `extended/combined_news.py:326-363` (`check_rule_bundle`, which admits only removals).
- `scripts/h4_rebaseline.py` `registered_parts` (new, about line 431), `build_rule_bundle` (about line 743).
- `tests/test_combined_rebaseline.py:161` (`test_a_planted_extra_change_is_caught`, which makes an added row a failure).

**Evidence:**
- **Designs.** They are read under `NewsRule.apply`, which sets `fomc=False` and `bls=False`
  (`combined_news.py:148`). So a design's `p14` component admits offers on FOMC statement days and before 07:35 CT on
  BLS 08:30 days.
- **Naive coin.** It is rebuilt under the rule's day context (`coin_context_fn`), so it too gets those offers.
- **Registered baselines.** P-14, P-15 and P-16 are cut from their registered trade tables. Those tables were built
  under the registered calendar. `vendor/stage2/scripts/a3_brk30.py:11` says of P-14 (and P-16, which uses the same
  events): "events from 17:00 to 14:00 CT, FOMC days and early closes out, no trade before the 07:30 CT cut on a BLS
  report day". So on every FOMC statement day the registered P-14 and P-16 have no trade at all. On every BLS 08:30
  day they have none in the evening, Asia or London sessions, nor in NY before 07:30. The designs trade all of these.
  P-14e and P-16e are elected from the same cut bundles and inherit the gap.

**What the draft requires:**
- Section 1: the baselines run with "this family's news calendar (section 4: designs and baselines on one calendar)".
- Section 4's contract-fit row: "no entry before 07:35:00 CT on a BLS 08:30 release day; FOMC days out" is "**replaced,
  for designs and baselines alike**, by the news rule above".
- E-415 (3) dispatched part 3b as "the registered baselines rebuilt under the family's calendar". The build is only
  half of that.

**The failure it allows (concrete):**
- Take a cell whose levers equal P-14's apart from section 1's three named keys, for example one of the control cell's
  S3 or setting neighbours.
- It gets a whole trading day more on every FOMC day, and overnight offers on every BLS morning, that the P-14 and P-16
  baselines cannot take. Under zero edge, supply and timing are the deciding reading's only channel (section 6, "Why
  T1 is a probe").
- So the keep rule, "the re-read point estimate beats each baseline", can be met by the calendar difference alone, with
  no searched lever contributing. A design can pass that a same-calendar baseline would have tied.
- The same asymmetry carries to:
  - E-015's best-baseline check;
  - the pre-gate reading and the power gate's inputs it feeds (section 9);
  - the control cell's "identity-like" paired difference with P-14 (section 6), which then measures the calendar, not
    the route.
- `combined_baselines.control_check` compares job arguments only, so it reports the control as reproducing P-14 while
  the two trade different day sets.

**Smallest fix (either; the lead chooses):**
- **(a) Code, keeping the declared rule.** Build each registered baseline's table under the rule by also adding the
  offers its registered calendar excluded and the rule admits. These are the FOMC-day events and the BLS pre-cut events,
  produced by the registered generator, or by `triggers.P14Breakout`, whose B-I1 identity holds it equal to P-14 on the
  registered days. Each added offer is then walked, cut by `registered_removals` and keyed like the rest. Then:
  - extend `check_rule_bundle` to "the house's rows less the removals, plus exactly the admitted additions";
  - replace the planted-addition test with one that a *missing* addition is caught.
- First check whether the vendored A1/A3 caches hold those events at all. If they do not, (a) needs the repository's
  own builders, at heavy-run cost.
- **(b) Rule.** Read the designs under the registered exclusions as well: FOMC days out, and no entry before the cut on
  BLS days. That changes section 4's declared rule, so it is a re-declaration with a full re-read.
- **Either way, a cheap check first (light: calendars and trade tables, search years only):** count, per baseline, the
  offers the rule admits that the registered table lacks.

### B-2 (blocking: false-pass; the deciding run's fixed levers are not bound to the declaration). The base design is an unchecked runtime input

**Where:**
- `scripts/combined_survey_run.py:337` (`--base-design`).
- `scripts/combined_survey_run.py:143-148`: the preflight checks only that the file "is a JSON object of levers".
- `scripts/combined_survey_run.py:361,393-395` (`base` passed to `EngineReader`).
- `extended/combined_space.py:120-131`: `design_of` overlays only the grid's keys on `base`.
- `extended/combined_survey.py:131-133`: `spec_problems` checks only `T1`, `A3`, `band` and `A12` of the block's
  `grid.fixed`.

**Evidence:**
- Section 6's spec block declares `grid.fixed`: T2 all five sessions, T4 = 5, T5 market, A4 to A12, A18 and S5.
- Section 3 fixes S1's stops by its rule from the re-run map.
- In the run, every one of those levers comes from the JSON file the lead hands over at run time. No code compares the
  file's values with `grid.fixed`, with the lever table's cited values or with the map's result.
- No decision row pins the file's hash before the run. The hash is written into the manifest afterwards
  (`base_design_sha256`).
- `survey_route.route`'s `space.check` accepts any value inside the lever table's ranges. For example, T4 = 3 or 2, or a
  session switched off, is a legal design.

**The failure it allows (concrete):**
- A base with T4 = 3 on every slot, a session dropped, or S1's k taken from another map would run all 48 cells, the
  baselines and the probes on undeclared levers.
- The results would still be reported and promoted as the declared family's cells.
- The latency probes would then compare 3 or 2 against that base's L, not against 5.
- The file is also written after the pin and after the pre-gate reading. So it is a choice the procedure leaves open
  after a search-year result has been seen.

**Smallest fix:**
- Build the base in code from the spec block's `grid.fixed`, plus S1's stops read from the re-run map's result, cited by
  its sha256 in the go row; or keep the file but refuse it unless both of these hold:
  - every key of `grid.fixed` equals the base's value, slot by slot where the key is per slot, and S1's stops equal the
    map result's;
  - the go row names the file's sha256.
- Extend `spec_problems` to hold every `grid.fixed` value to the modules or to section 3's prose (m-8 below).
- Add a test with a planted base (for example, T4 = 3) that the preflight refuses.

---

## Minor findings

**m-1 (minor; it kills the run, it does not give a false result). A refused probe, re-read or plateau candidate raises
inside the driver instead of being "not adopted" or "not kept".**
- **Where:** `extended/combined_survey.py:383` (`adopt_probe` calls `paired` before it checks `probe.refused`), `:519`
  (`beats` on a refused re-read) and `:525` (`plateau` with a refused candidate and at least one neighbour).
- **Evidence:** the engine's `Scorer.reading(..., refused=...)` returns `np.zeros(0)` (`combined_engine.py:195`). The
  tests' `Synthetic` reader gives refused readings a full composite, so this path is never exercised.
- **What I ran:** a synthetic check in the scratchpad.
  - `adopt_probe` with an engine-shaped refused probe: raises `CombinedRefused` "not paired on the same seeds ((0,),
    (16,))".
  - `beats` on a refused re-read: raises the same way.
- **The failure:** a finalist's `rl3` probe that fails the pair-cap gate (plausible for a resting component), or a
  re-read refused by the book, aborts the whole survey after every screen, deciding and re-read reading has been taken.
  The once-record is already written, so the declaration cannot be run again (`survey.check_once_record`).
- **Fix:**
  - test `refused` first in `adopt_probe` (not adopted, condition (v));
  - test it in the keep rule (not kept, recorded);
  - test the candidate in `plateau` (refused);
  - add engine-shaped refusals to the tests.

**m-2 (minor). The rule bundles' session dates are never held equal to the world's.**
- **Where:** `combined_news.rule_baseline_job` (`:605`) builds the job on `bundle.dates`.
- **The gap:** `survey_reading.check_world` checks this only for the house bundles in `world.baselines`.
  `baseline_arm` indexes `job.dates` by the world's `Start.index`, so any difference in the day set would pair a
  design's start with another date in the baseline.
- **Today:** the code path gives the same `days`, so nothing goes wrong now.
- **Fix:** refuse in `survey_jobs` unless `tuple(bundle.dates) == world.dates`.

**m-3 (minor). `combined_survey.paired` checks only shapes.**
- **The gap:** the screen, deciding, plateau and F2-probe readings all have 16 seeds, and a `Reading` carries no size,
  seed indices or starts. So a wiring slip that pairs readings across sizes would pass silently.
- **Today:** the wiring is right.
- **Fix:** carry (size, seeds, starts) on `Reading` and refuse a mismatch, admitting only the declared pairing of the
  plateau with the re-read's first 16.

**m-4 (minor). `survey_route.route_simulate` (`:1316-1321`) has no M3 guard.**
- **The gap:** it refuses A17 and the election without `levers`, but not a job carrying `m3`. Without levers, the house's
  `three_way_baseline.replay` would silently drop M3.
- **Today:** this cannot happen, because `survey_replay.levers_of` always gives levers. If it did, `news_check` would
  refuse; it could not pass.
- **Fix:** add the same refusal for `args.get("m3")`.

**m-5 (minor; your point 7). The BEA flip.**
- **Is the flip safe?** Yes. It fails closed: `survey_parts.load_news` refuses BEA when it is declared but its file is
  absent, and when the file is present but BEA is undeclared. `survey._news_one` and both preflights refuse every
  Topstep count while BEA is undeclared. `CombinedRunner.world` refuses unless M3's minutes equal the floor's calendar.
- **Three things the pin commit must get right:**
  - **(i)** The file M3 and the floor read is the *derived* `config/calendar_bea_gdp.csv` (`survey_parts.BEA_CALENDAR`,
    made by `scripts/bea_gdp_derive.py`). It is not `config/calendar_bea_gdp_releases.csv`, which is already present and
    feeds only `ts_news`' windows. Flipping `BEA_DECLARED` with only the releases file refuses every run.
  - **(ii)** The derived file must join the deciding-files line. The combined guard has no equivalent of
    `tests/test_f13_draft.py:1899`, nor of F-13's `data_path_problems`, so an unlisted landed file goes uncaught.
  - **(iii)** The same commit must flip `tests/test_survey_news.py`'s `BEA_LANDED`. Landing the file also fails
    `tests/test_f13_draft.py:1899` (F-13's shelved line lacks it) unless that frozen test is retired or tiered.
- **Your question about a narrower floor.** M3 and `survey.news_check` read BLS 08:30, FOMC statements and BEA GDP.
  That is narrower than the news rule's windows, but it is exactly the draft's M3 list (section 4's conduct row), so the
  code matches the draft.
- **A draft-level point for the lead (not a code defect):** under the hold rule, a full-size position entered after the
  FOMC 13:00 CT window and held into the 13:30 CT press conference is neither stood aside nor counted. Topstep's Tier 1
  record lists the press conference, and holding positions through windows makes this reachable for the first time.

**m-6 (minor; fill realism, the `rl3` probe only).**
- **What happens:** an `rl3` ticket whose 09:00 CT live falls inside a news window starts its first stretch after the
  window, through `post_window_fill`. That function never voids and fills at the open when the open is already beyond
  the level. On a day with no window at 09:00, the same ticket goes through `walker.fill_order`, which voids it when the
  price at live is already through.
- **The effect:** whether a marketable ticket fills depends on the day's calendar.
- **Is it against the draft?** No. It matches n-3's text and E-415 (2) accepts the fill as stated. Under zero edge it
  changes supply only.
- **Fix:** state it beside the probe's supply.

**m-7 (minor). The naive coin under the hold rule leaves one case open.**
- **Where:** `extended/h4_coin_source.py:486`.
- **The gap:** the coin refuses only a fill bar stamped inside a window. It does not refuse a market order going live
  before a window and first filling after it, across a gap in the bars. `registered_removals` (`live < w.first <=
  stamp`) and `_hold_segments` (the stretch ends at the window) both refuse that case.
- **Effect:** a negligible supply difference, which happens only on missing bars.
- **Fix:** add the same clause.

**m-8 (minor; goes with B-2).** `spec_problems` should hold every `grid.fixed` key of the spec block, not four of them.

**m-9 (minor). Pre-existing, not from this build.**
- **What:** `scripts/run_clean.py` on the deciding-files line imports `extended/clean_stamp.py`, `mac_checks.py` and
  `mac_supply.py`, which are not on the line. My closure scan of the line's scripts found these.
- **Effect:** infrastructure only, not on the decision path. It is inherited from F-13's line.
- **What I did and found:** I ran the static-import closure over the line's scripts as well as its `extended` modules.
  Every new script's closure, including `scripts/combined_survey_run.py`, `scripts/combined_pregate.py` and
  `scripts/combined_resolution_map.py`, is on the line.

---

## What I tried that found nothing (each point the brief named)

1. **The post-window fill (n-3).**
   - **The code:** `triggers.post_window_fill` and `_hold_segments`, `design_trades._fill`.
   - **The fill rules:** a limit fills at the open when the open is beyond the level (better than the level), else on a
     trade-through of one tick, at the level. A stop fills at the open plus slippage when the open is beyond the level,
     else on a touch, at the level plus slippage. A level traded through inside the window and then left fills nothing,
     and the leg keeps working to its cutoff.
   - **Indexing:** windows hold bar *stamps* (open minutes) and walker bar indices are end minutes. A stretch `(cur,
     last)` with cutoff `last + 1` fills on stamps `cur .. nxt.first - 1` only, so no fill falls inside a window. The
     post-window stretch starts at the stamp `last + 1`.
   - **Look-ahead:** the post-window fill reads bars in order and stops at the fill bar. The shift-invariance test,
     whose control a planted peek fails, passes.
   - **One fill for every reading:** the route's table is built once from `_fill`, and the race (redraw), the real
     path, the as-traded reading and the pair rule's fill-bar settlement all read that one table.
   - **Hold elsewhere:** `execute` refuses a hold context, and `rules_for` under hold ends no walk at a window.
   - **Checked:** the FOMC windows come from `fomc_scheduled` only, so no unscheduled release is placed in advance (no
     look-ahead).
   - I ran `tests/test_combined_news.py` (21 passed).
2. **The registered baselines (part 3b).**
   - **The house path:** `registered_parts` with `news_rule=None` is the old tail line for line (the same block-rebuild
     condition, `f_stats` the same content, `rule_meta(None)` empty), and `build_bundle` is untouched.
   - **The rule's removals:** they check the live minute, the fill stamp and a window between them at each baseline's
     registered latency. M3's facts are keyed after the re-keying.
   - The finding is B-1.
3. **The pairing.**
   - **Same coin field, starts and seed indices:** designs (`run_unit`, then `route_simulate`, then
     `survey_replay.simulate`) and baselines (`baseline_arm`, then `survey_replay.simulate`) take the same
     `world.coin()` (the `combined_coins` role, part CS-C), the same `starts_of(world.dates, size_protocol(...))` and
     the same seed indices, both with `history=0` and the same calendar set.
   - **Same keys on every job:** every design job and every baseline job carries the rule's calendar key, M3 and the
     shared cap (`with_keys`). The job-diff test admits exactly section 1's named keys, plus the election for P-14e and
     P-16e.
   - **The pre-gate:** it is the reader's own `baseline_arms("deciding")`, re-read and held byte for byte
     (`readings_equal` on composite bytes and limits).
   - The gaps found are B-1 and m-2 to m-3.
4. **The held-out seal.** Each of these refuses a held-out session, and the refusals are tested
   (`test_refusals_go_row_and_held_out_starts`; part 2's runner test at `2024-01-02`):
   - `survey_reading.starts_of` refuses a block outside 2020-01-02 to 2023-12-29;
   - `check_world` refuses world dates past 2023-12-29;
   - `combined_survey.check_starts` refuses any start from 2024-01-02;
   - `build_rule_bundle` is called with `last_day=SEARCH_BLOCK[1]`;
   - the map wrapper reads the map's own search-year world;
   - variants rows pass `survey.heldout_problems`.

   Only calendar files, never bars or outcomes, are read beyond 2023.
5. **The pair cap.**
   - **Spec:** `make_gate(pair_cap=0.05)` refuses `pair_share > 0.05`.
   - **Per resting component:** `pair_share_key` is the largest resting component's share of its own fills (per
     resting component, as declared); a per-phase table takes the largest over the phases.
   - **The value:** it is transcribed in the spec block and held by `spec_problems`.
6. **Seeds.**
   - **The block:** 20263700 to 09, built arithmetically in `combined_seeds`, with no literal outside the draft and the
     guard. Over every local branch, `git grep` finds the block's literal only in the draft, its guard and the older
     review notes; one other hit is a float's digit run in a vendored CSV, not a seed.
   - **Disjointness:** the module refuses at import any collision with H3's, H4's or F-13's roles, seeds or part ids. F-15
     and F-14 hold no value of this block.
   - **Roles:** a role drawn by nothing is never issued. The index ranges are disjoint (0-15, 16-79, 80-95).
   - **New code:** it adds no RNG and no seed literal.
   - I ran the guard's seed and closure tests (passed).
7. **BEA.** `BEA_DECLARED` is False, and every Topstep count refuses (see m-5 for what the flip needs).
8. **The deciding-files closure.**
   - **Extended modules:** the closure test of every listed module passes.
   - **Scripts:** my scan of the scripts is in m-9.
   - **Data:** the derived BEA calendar is the one data file to add at the flip (m-5).
9. **Other areas checked.**
   - **M3's decision:** it is made at the draw, from contracts, the cap and the clock, after the inner draw. It cannot
     depend on the outcome; the stand-aside is decided on entry time and size alone. Its stood-aside trades are taken
     back out of the statistics.
   - **`dll_election.room_made_zero`:** it ends the day only on a zero made by the room.
   - **The one-lane `as_traded` reading:** its bit-identity test covers elected, per-phase and A17 designs, and its
     control fails when the comparator should.
   - **`survey_fast`:** it refuses the S4 policy (`:s4`).
   - **Tests run (passed):** `tests/test_combined_survey.py` (25).

## What I could not check

- **The real-bar effect of B-1:** how many admitted offers each registered baseline lacks, and whether the vendored A1
  and A3 caches hold the FOMC-day and BLS pre-cut events. This needs the light count named in B-1's fix. I did not
  read the trade tables, because they span the held-out years.
- **Whether the registered tables are complete event lists:** if the registered build dropped later same-day events
  after an earlier trade, removing a row in a window does not bring the next one back, as the designs' route does. This
  needs the vendored builder's selection to be read.
- **The heavy identities:** `scripts/combined_baseline_identity.py`, item 8's map, and item 16's identities are the
  lead's clean runs.
- **The whole suite:** not run, per the brief.
- **`combined_funded`'s S4 walk:** I checked it only by reading `policy_for` and `paid_node` and the test's claim that it
  equals the vendored `RiskPolicy.decide`.
