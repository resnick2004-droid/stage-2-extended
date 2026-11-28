# Red team, second read: `prereg/DRAFT_F-13_topstep_survey.md` (wt/wt-fs1 385e6be), 2026-11-28

**Verdict: must be re-declared (BLOCK).** I found three blocking findings and thirteen minor ones. Each blocking
finding changes a declared rule, so the corrected text gets a full re-read (`_v3_`).
- **B-1:** the deciding bound's c_u, as written, is too small by each dollar or day dimension's cap range.
- **B-2:** a `RouteRefused` is given two incompatible rules.
- **B-3:** the playbook cannot state the stop the evaluation used.

Every first-round finding is answered or partly answered (section 1 below). The route conditions are answered except
two: `RouteRefused` (B-2) and the playbook half of the route's round-1 m-1 (B-3).

**What I read.**
- The draft at commit 385e6be on wt/wt-fs1. Its LF sha256 is
  `3b9546538475aabfa08ff3e21efd64b183cb4be7aebe7105f6959713917a4410`, which equals the one the brief gives. I
  recomputed it from `git show 385e6be:...` with CR stripped. The worktree was clean.
- `git log master..wt/wt-fs1`, and the diff of `prereg/` and `tests/test_f13_draft.py` against master and against the
  first round's b76e801.
- The two first-round notes, and the three Q-215 route notes (round 1, c2, c3).
- E-221, E-292, E-294, E-296 to E-304. I read them one row at a time, never the whole log.
- On master: `extended/survey.py`, `extended/survey_route.py`, `extended/three_way_stats.py` (2.2 (a)),
  `extended/wave42.py` (`_z`, `composite_per_seed`), `extended/features.py` (`load_calendars`),
  `extended/day_calendar.py`, `extended/s1_range.py` (`load_range`) and `extended/playbook.py`'s component keys.
- `docs/plans/THREE_WAY_TEST_design.md` 2.2 (a), and W42-R1's text 4.1 and 4.2.

**About the brief.** It says the draft "now carries" the route's conditions. That is the draft's claim, not evidence. I
checked each condition against the text and the merged code myself.

**What I did not do.**
- I quote no seed literal; seeds are named by their roles.
- I type no result number.
- I read no result file's outcome columns. I read only file hashes, the S1 and stop-band manifests' metadata keys, the
  stop band's header line, and the release calendars' dates.

Line numbers are the draft's at 385e6be.

---

## 1. The first round, finding by finding

### The red team's first read (`F-13_DRAFT_REDTEAM_2026-11-27.md`)

| finding | status | the draft's answering line |
|---|---|---|
| B-1 W42-R2 throughout | **answered** | head 15-21: "The setting rule is W42-R2 (E-296) ... W42-R1 is never applied"; 713: "The seven are W42-R2's (`wave42_r2.LIMITS`)"; 619: "one for each of W42-R2's seven limits"; spec 663-664; 781-784: "so M-5 (c)'s ... does not reach this search". Its pin citation is stale: minor m-3 |
| B-2 keep rule and the power gate | **answered** | 720: "**kept only if its re-read point estimate beats each baseline on the composite** ... the one-sided check ... printed beside and never deciding"; 805-810: "**The gate simulates the whole selection pipeline** ... **the power reported is that whole pipeline's**"; 592-598: the keep rule's power formula. One gap in the gate's model is minor m-12 |
| B-3 screen indices disjoint | **answered** | 565-573: "**the three ranges disjoint**", the screen at indices of its own above the re-read range; spec 657 and 662; the test asserts disjointness |
| B-4 the early look disclosed and counted | **answered** | 214-220; the search-year ledger at 306-313; 963-965: "**beside the count, the early look's one cell**"; section 16's table; 897-898: W42-R2's disclosure beside the verdict |
| B-5 S1 searched in every run | **answered** | 354: "**searched in every run** ... never falling back to `NotComputed` ... computed with S1 active"; head item 6. Its "read in place" wording is superseded by E-303 (2): minor m-5 |
| B-6 the tier-1 news floor | **answered** | 466: "**the declared reading of "a scheduled major news event"** ... **its check** is a refusing count on the taken-trade log ... built with a planted violation that fails it"; 465: "**no verified news window reaches Topstep's accounts**". The named calendars do not cover the held-out years: minor m-2 |
| m-1 sizes left to the lead | **answered** | 551-561: "**They are sized from compute cost only** ... T = c U / w ... **The sizes never move after the hash**" |
| m-2 the code points for two sizes | **answered** | 602-607 |
| m-3 the promotion's edge cases | **answered** | 576-579: "fewer than 32 passers promote every passer; none closes the search"; 583-585 |
| m-4 "S1's seeds" | **answered** for S1 (907: "the search-year coin role (not the stop-width lever S1)"). The other role letters still collide: minor m-13 |
| m-5 the contradictory survey sentence | **answered** | 610: "**each design is read at the screen size**" |
| m-6 S4 | **answered** | 910 |
| m-7 E-294 (4)'s reporting | **answered** | 891-896; 853-854 |
| m-8 `day_context` | **answered** | 464 |
| m-9 the plateau's power printed | **answered** | 720: "**the build prints** the tolerance, `size_bound` and the plateau's power against a spike of twice delta\*" |
| m-10 H3-D reads H4 only through W42-R2 | **answered** | 35; 766 |
| m-11 the tests | **partly** | the text is tested (`test_b1` to `test_b6`, `test_the_screen_and_the_deciding_size_are_declared`). The behaviours are build items: the S1 refusal (item 6) and the planted tier-1 violation (item 7). That is acceptable for a declaration |

### The gatekeeper's form read (`F-13_DRAFT_FORM_2026-11-27.md`)

| finding | status | the draft's answering line |
|---|---|---|
| B-1 W42-R2 everywhere | **answered** | as the red team's B-1 above; constants cited as "W42-R1's, carried unchanged by W42-R2" (709) |
| B-2 the deciding-files line | **answered** | 147; `test_the_deciding_files_cover_the_import_closure` passes. Two vendored calendars that `load_calendars` reads are absent from the line: minor m-2 |
| B-3 the early look | **answered** | 214-220, section 16 |
| B-4 the held-out ledger | **answered** | 297, 300-304; 970-971 (F-01 and F-03 explained). E-301 (2) is missing: minor m-6 |
| B-5 the sizes in the file | **answered** | 548-561; spec 656-672 |
| B-6 the stress code before the pin | **answered** | 849-854: "**their code is built, reviewed and merged before the pin**" |
| m-1 E-294 (4) | **answered** | 891-896 |
| m-2 the rows cited | **answered** | 345: "E-297 (2)" |
| m-3 the spec parameters explained | **answered** | 622-634 |
| m-4 the single-objective departure stated | **answered** | 628-630 |
| m-5 "screen" with two meanings | **answered** in sections 6, 7 and 10. One residue at 797, "the search-year deciding-size screen": minor m-12 |
| m-6 k_max and the total bound | **answered** | 720, 955-960. The derivation miscounts by one held lever: minor m-1 |
| m-7 c_u defined | **answered in form, wrong in content** | 739-743. Blocking B-1 |
| m-8 A9 | **answered** | 371 |
| m-9 the Topstep news windows | **answered** | 465 |
| m-10 S1's seed's second role | **answered** | 907: "one role, the pairing" |
| m-11 the id and the role name | **answered** | spec 692 `survey_topstep_coins`; 928 |

### The route's conditions on F-13

| condition | status | the draft's line |
|---|---|---|
| round 1 B-1: one S2 to R rule | **answered** | 355: "**one rule for S2 onto the engine's R** ... each trade is read only at its own component's w"; S2 is design-wide |
| round 1 m-1: S1's rounding | **answered** | 354: "rounded half up to whole ticks, at least one, by `vol_descriptive.band_ticks`" |
| round 1 m-1: **the playbook states the evaluated stop** ("This must be closed before F-13's pin") | **not answered** | nothing in the text. Blocking B-3 |
| round 1 m-2: RL3's kind and cutoff, the side rules | **answered** | 426; spec 692-693. The key name does not match the route: minor m-7 |
| round 1 m-3: T7 off | **answered** | 352: "**held at `off` in this search**"; spec 683 |
| round 1 m-3: `RouteRefused` never an infeasible cell | **partly; contradicted** | 546 against 59-60. Blocking B-2 |
| c2 m-1: the runner calls the checks; a mutant runner fails | **answered** | 50-62 |
| c2 m-4: several w; flip's R; the same convention | **answered** | 355 ("option (b)"); 176-185. The wording of 182-185 is minor m-9 |
| c3 m-5: flip outside the space | **answered** | 363-364: A1 and A2 "**held at `steady` in this search**"; spec 683 |
| c3 m-7: `PNL_READERS` enforced | **answered** | 56-59: "**it enforces `survey_route.PNL_READERS`**". The list it quotes omits one member: minor m-8 |

**Every `survey_route.<name>` and `survey.<name>` the draft cites exists on master.** I checked each one against
`git show master:extended/<module>.py`.
- From the route: `check_policy_reads`, `check_taken_rr`, `own_rr`, `facts`, `route_simulate`, `PNL_READERS`,
  `T7_MAPPED`, `RouteRefused`.
- From the survey: `BASELINES`, `SPEC_KEYS`, `W42_RULE` (W42-R2), `W42_R2_NAMES`, `_held_out_first`, `_keep`,
  `beats_baselines`, `choose_finalists`, `closure_files`, `finalist_candidates`, `heldout_problems`, `load_spec`,
  `no_harm`, `passes_floors`, `read_design`, `run_rounds`.
- The other modules' names all exist too. `gate.shifted_blocks` and `gate.mean_r` are the vendored
  `propedge.campaign.gate` names, which `extended/gate.py` imports. `triggers.CLOSED_FIRST` is assigned as a tuple.
  `adapter.BinaryDraw`, `resolved_coin.marks` and `rc_dev_test.trades_hash` are in the vendored tree.

---

## 2. Blocking findings

### B-1 (blocking): the deciding bound's c_u, as written, is too small by each dollar or day dimension's cap range

- **Where.** Section 8 (i), lines 739-743: "c_u = the sum over the dimensions d of 1[u in E_{h_d}] times w_d times 2 r_d
  / ((hi_d - lo_d) times J times |E_{h_d}|), w_d the pinned weight, [lo_d, hi_d] **the pinned caps** and r_d **the
  per-unit range (one for the clipped z)**". Line 737 calls this "The statistic, fixed here".
- **Evidence.**
  - In the design note's 2.2 (a) item 4 (`docs/plans/THREE_WAY_TEST_design.md:371-375`), r_d is the a priori range of
    the per-unit value x_d(u), in the same units as the caps. `three_way_stats.mcdiarmid` computes it that way: it
    uses `d.weight * 2 * d.r / ((d.hi - d.lo) * J * n_d)`, with `Dimension.values` clipping x to [a, a + r].
  - W42-R2's composite is W42-R1's `composite_per_seed`. It is the weighted mean of **per-unit** z = clip((x - lo) /
    (hi - lo), 0, 1) (`wave42._z`; W42-R1 4.2). So in the note's terms each dimension is x_d(u) = clip(y, lo_d, hi_d),
    with a_d = lo_d and **r_d = hi_d - lo_d**. Equivalently, z_d(u) lies in [0, 1] with r = 1 **and** hi - lo = 1.
    Either way each dimension's term is 2 w_d / (J |E_{h_d}|).
  - The draft's sentence mixes the two units. It puts r_d = 1 (the z's range) over the **pinned caps** (the raw caps of
    W42-R2's `dimensions`).
  - For the share dimensions (money, steady, ruin; caps [0, 1]) the two readings agree.
  - For bankroll and cost (dollars) and speed (sessions), the literal c_u is smaller than the correct one by the
    factor hi_d - lo_d. That factor is the cap span in dollars or sessions, a large number.
- **The failure it allows.**
  - F-HT copies "the statistic, fixed here". Take a held-out comparison of a finalist with a baseline equal to it in
    expectation, under a composite whose weights fall mostly on bankroll, speed and cost.
  - The literal c_u makes the width sqrt(ln(1/alpha) x sum c_u^2 / 2) nearly vanish on those dimensions. Then LB is
    about Delta-hat, and H0 is rejected whenever Delta-hat > 0: about half the time for each such comparison.
  - The calibration would catch this only if its null is run through the same mis-built c_u. If H3-D or F-HT implement
    the note's form instead, the calibration passes while the declared statistic differs from the one run.
- **A second gap at the same point.**
  - `three_way_stats.composite` clips the **mean**: C = sum w_d clip((Phi_d - lo_d) / (hi_d - lo_d)).
  - W42-R2's composite averages **per-unit** clipped z.
  - These agree only when x is clipped per unit to [lo_d, hi_d] before the mean (a_d = lo_d, r_d = hi_d - lo_d,
    source (ii)), with W42-R1's B-5 rule (an unpassed unit's cost at the upper cap) applied per unit.
  - The draft does not say which composite Delta-hat is, or how W42-R2's six dimensions are mapped into 2.2 (a)'s
    `Dimension`.
- **Remedy.**
  - Write c_u for this composite in one unit system: "r_d = hi_d - lo_d, the per-unit clip to the pinned caps (W42-R1
    4.2, source (ii)), so each term is 1[u in E_{h_d}] x w_d x 2 / (J |E_{h_d}|)".
  - State that Delta-hat is the difference of W42-R2's `composite_per_seed`, averaged over the J seeds.
  - Declare the mapping of each dimension into the 2.2 (a) form: a_d = lo_d, r_d = hi_d - lo_d, the direction, and B-5.
  - Add a refusing test, in the build or in F-HT's identity, on a synthetic arm with dollar caps. It must check that
    `three_way_stats.mcdiarmid`'s `estimate` equals the composite_per_seed difference, and that its `sum_c2` equals the
    formula. A planted r = 1 on a dollar dimension must fail it.

### B-2 (blocking): a `RouteRefused` is given two incompatible rules, and one of them allows an undeclared narrowing of the space

- **Where.**
  - Head item 3, lines 59-60: "a refusal stops the run".
  - Section 6, line 546: "A point the route refuses (`survey_route.RouteRefused`: a refused source, a missing side rule
    or RL3 parameter, a T7 other than `off`, a point the space refuses) **is recorded as a refused cell with its reason
    and never scored**".
  - The test `test_q215_red_team_s2_onto_r_and_refused_points` locks in the second rule.
- **Evidence.**
  - Every route refusal is one class, `RouteRefused` (`survey_route.py:173`). That covers the point-level refusals in
    `route` and `_slot` and the engine-boundary refusals in `check_policy_reads`, `check_taken_rr`, `AccountingDraw`
    and `reconcile`.
  - On master, `RouteRefused` is not `survey._Refused`. `read_all` catches only `_Refused`, so a `RouteRefused` stops
    the survey (the c3 read verified this and tested it).
  - The route's round-1 m-3 asked that the runner "never turn a `RouteRefused` into a recorded 'refused cell' ...:
    that would narrow the space without declaring it". The draft does turn it into a recorded refused cell. Only the
    "learns as infeasible" half is answered: such a cell is never scored.
  - The listed classes cannot be reached in the declared space. T1 is narrowed, T7 and A1/A2 are held, the sampler
    rejects the space's refusals, and side rules and RL3 parameters are declared. So one of these refusals means the
    space part or the runner is defective.
- **The failure it allows.** Suppose `make_space` fails to apply its `held` or `sources` parameter, for example T7
  left at `off`/`admit`.
  - Under section 6's rule, every `admit` point is recorded as refused and the survey continues.
  - The survey reads only the `off` half of its declared Sobol sample. Rounds 1 to 8 keep proposing points in the
    refused region, and those slots of each batch are lost.
  - The finalists come from a space that is not the one whose digest the spec binds. Nothing refuses, and the declared
    counts (512 + 8 x 32) are no longer what was read.
  - In the plateau, `plateau_step` treats a `_Refused` neighbour as refusing the candidate. A route-refused neighbour
    would then drop a candidate on a build defect, not on a declared gate.
  - Under head item 3's rule, the same defect stops the run, which is the failure protocol.
  - The two rules give different finalists for the same input.
- **Remedy.** Declare one rule.
  - The safe one: a `RouteRefused` on a point the declared space admits stops the run, as a defect diagnosed by the
    failure protocol, as merged `survey.py` does today.
  - Back it with a build test. Route a large synthetic sample of the declared space through `SR.route` (no bars) and
    show that none refuses.
  - If some route refusal is legitimate and reachable (for example a P-14 window that the trigger library refuses),
    name it as a refusal class of the space part, counted among the space's refused proposals before the pin.
  - Delete or align line 546 and its test.

### B-3 (blocking): the playbook cannot state the stop (or the contracts) the evaluation used; the route's condition on F-13's pin is unanswered

- **Where.**
  - Head item 2, line 47 ("and the playbook writer").
  - Section 4, lines 453-454: each finalist is written as "a one-page set of rules (triggers, side rule, shapes, ...)
    ... hand-executable".
  - The S1 row, line 354.
- **Evidence.**
  - The route's round 1 m-1 (`BUILD_Q215_ROUTE_2026-11-28.md`) said: "The playbook writer takes one fixed `stop_ticks`
    per component (`playbook.py:111`, 857). It cannot state 'k x T(d), half up, stand aside outside the caps' ... This
    must be closed before F-13's pin".
  - On master, `playbook.COMPONENT_KEYS` still holds `stop_ticks` and `contracts` as one fixed integer each per
    component (lines 111, 712, 857). The page prints "Stop N ticks from your fill" (lines 1345, 1625).
  - In the survey, a component's stop is k x `trail20_range_pts` of that day, rounded half up, standing aside outside
    the caps. Its contracts follow from S3 or S4 and S5 at that day's stop (`modes_rules.size`). Both change day by day.
  - E-301 (1)'s list of the route's text items for F-13 left this point out. The draft never mentions it.
- **The failure it allows.**
  - A finalist passes the held-out test on the evaluated rule (a stop that varies by day).
  - It is carried with a playbook that states one fixed stop and one fixed size.
  - The user trades a different design from the one tested. The verdict "this playbook gives this journey" is then not
    true.
  - Neither the confirmation nor the as-traded floor reads the playbook as printed, so nothing catches the difference.
- **Remedy.**
  - Add to the head's build item 2 that the playbook part states S1 as the evaluated rule:
    - the day's T(d) and how the user reads it at the alert, from bars closed before it;
    - k x T(d), rounded half up to whole ticks, at least one;
    - stand aside outside `lever_space.stop_caps()`;
    - the contracts from S3 or S4 and S5 at that stop.
  - Add a refusing test that holds the playbook's stop and contracts equal to the route's, day by day on synthetic bars,
    as the route already holds `_trigger_on` equal to P-14's alerts.

---

## 3. Minor findings

Each is fixed and only its diff is checked. None changes a declared rule or a number, except as noted.

- **m-1 (minor), k_max's derivation counts the held T7.**
  - Where: line 720 ("24 neighbours ... 24 + 4 x 10 + 11 = 75"), lines 958-960, and `test_k_max_is_the_loaded_spaces`.
  - Evidence: I loaded `search_space.from_lever_space` at the draft's slots, a light run with no bars.
    - T7 is a design-wide categorical dimension. The test counts it (one neighbour) and skips only A1 and A2.
    - The spec holds T7 at `off` (683), so the plateau steps no T7. The most neighbours is 74.
    - The build's instruction at 720 ("with S2 design-wide and A1 and A2 held") also leaves T7 out.
  - Effect: 75 used for at most 74 neighbours keeps `critical_value`'s family-wise level valid, and slightly
    conservative. 300 and 1072 remain bounds. So no result is wrong.
  - Fix: keep 75 as a declared bound and state it as such ("at most 74; 75 kept as the bound"), or move to 74. Add T7
    to the build's list of held levers, and skip T7 in the test with its reason.
- **m-2 (minor), the major-news reading's named calendars cover the search years only.**
  - Where: line 466 and `test_b6`, which asserts exactly two files.
  - Evidence:
    - `fomc_statements_2020_2024q1.csv` ends at 2024-03-31. Later statements are in
      `vendor/stage2/config/sources/fomc_statements.csv` and `fomc_statements_2026q3.csv`.
    - `release_days_0830_2009_2025.csv` holds no 2026 day. `release_days_0830_2026.csv` does.
    - `features.load_calendars` reads all of these, but the deciding-files line (147) omits `release_days_0830_2026.csv`
      and `fomc_statements_2026q3.csv`. They are vendored, so the vendor integrity check holds their bytes.
    - The BEA build item (70-71) states no years.
  - The section 10 (c) floor (conduct tier 1) is read at the held-out verdict. There the named lists are empty from
    2024-04 for FOMC and in 2026 for BLS, and BEA's coverage is unstated.
  - The void calendar (FOMC days out, no entry before 07:35 CT) makes most BLS and FOMC crossings impossible, but only
    if the held-out door reads the complete calendars. GDP days have no such cover.
  - Fix:
    - Cite the files `load_calendars` reads, for both periods, and add the two missing ones to line 147.
    - Make the BEA calendar cover 2020-01-02 to 2026-07-16 (and nothing later).
    - Make the count refuse any day its calendars do not cover.
- **m-3 (minor), W42-R2 is already merged and pinned.** Head lines 17-18 cite "wt/wt-w42r2 at `db3cc27`", and item 1
  (38-43) lists the merge and pin as still to come. E-299 pins W42-R2 at `5ae351d`. Between db3cc27 and master the
  module is byte-identical (LF sha256 equal to E-299's), but the text and the pin file differ. Fix: cite E-299, its
  pinned commit and its sha256s, and mark item 1 done.
- **m-4 (minor), section 7 asserts the rule was declared before H4 was read.** Rows 1, 2 and 4 (713, 714, 716) say
  "by a rule declared before H4 is read (E-221)". But W42-R2's added limit was ruled after the lead and the operator saw
  P-14's H4-B 12-month figures (E-296; E-299 (2); the draft's own section 16 row at 1113). Fix: qualify the source cell,
  for example "declared before W42-R2's one application to H4's collection result; the floor's form set after P-14's
  early-look figures were seen (section 16)". Whether that breaches E-221 is W42-R2's reviewers' question (they ruled
  it disclosed). F-13 must not say the opposite.
- **m-5 (minor), S1's supply wording.** Lines 66-68 and 354 say "read in place". E-303 (2) replaced E-297 (3)'s wording
  ("Copies, not reads in place"), and Q-230 is merged (09ee2d4) and was used for Q-215's I-2 (E-304 (7)). The one
  piece still to build is `load_range` comparing the file's raw sha256 with **the cited one**; today it compares only
  with its manifest's. Fix: cite `run_clean.py --supply` (E-303), and keep the cited-hash comparison as the build item.
- **m-6 (minor), E-301 (2)'s exposure is not in section 2's ledger.** The lead recorded it "on record for F-13's
  held-out ledger": a reviewer was shown vendored Stage 2 start-day rows, some dated in 2025. Fix: add a row in
  leak-clause form ("written after this reading; no figure cited"), with E-301's own classification beside it.
- **m-7 (minor), RL3's parameter keys.** The spec (693) has `{"kind": "pd", "cutoff_ct": "14:30"}`. The route accepts
  exactly `("kind", "cutoff")`, with `cutoff` an integer slot (`survey_route.RL3_PARAMS`, lines 397-401), and refuses
  anything else. Fix: declare the runner part's mapping (`cutoff = walker.slot(14, 30)`) or use the route's keys. The
  value is the same; only its form changes.
- **m-8 (minor), two runner conditions not in the build list.**
  - The S2 row (355) says "until a flip stream is wired the runner refuses a flip leaf by name". Item 3 does not list
    it. Today `check_policy_reads` exempts flip leaves, and only the engine's late `ValueError` stops one.
  - Item 3's quoted reader list (56-58) omits `PNL_READERS`' "TierSizedDraw at rr=None". The route refuses it, and
    "enforces `survey_route.PNL_READERS`" covers it by name.
  - Fix: add the flip-leaf refusal, with its mutant, to item 3, and quote the tuple whole.
- **m-9 (minor), the same-convention paragraph overstates (182-185).** "The R schedule moves no expectation" holds for
  a trade's P&L, not for the journey's composite. The R schedule moves pass, payout and ruin chances through the
  contract, and the composite is exactly what the search compares. The conclusion, that the designs' narrower options
  do not favour them, stands without the claim. Fix: say "moves no trade's expectation".
- **m-10 (minor), three stale or loose phrases in section 4.**
  - "the rotation a lever of the search" (446-447, from E-221 O-4): A15 is held at `longest_waiting` (377). State that
    as a departure from O-4 for this search.
  - "a flip trade never at the full allowance" (466): no flip trade is in the space.
  - "which are Topstep's enforcement here" (465): the BLS and FOMC exclusions are the house's enforcement for Topstep's
    accounts, not a Topstep rule. No ledger key holds them.
- **m-11 (minor), RL3's working stretch runs past its window.** RL3 sits in the NY AM slot, whose window ends at T2b
  (noon New York, 11:00 CT). Its tickets work to the 14:30 CT cutoff, into NY PM. Section 4's "components' windows
  scheduled not to collide (one position at a time across the firm)" (415-417) is not what keeps one position here.
  The router's busy-until-the-last-working-stretch rule does (the route's docstring; D-429). Fix: say so, and require
  the playbook to tell the user to skip NY PM alerts while an RL3 ticket or its position is live.
- **m-12 (minor), the power gate's plateau stage and one "screen".**
  - Section 9 (805-810) does not say whether the planted design's neighbours are planted with it, as a true plateau
    (their value equal to it within the tolerance), or at the baseline, as a spike. Under min_share 1.0 a spike fails
    by design, so the gate's power depends on an undeclared choice.
  - Line 797's "the search-year deciding-size screen" brings back the double meaning the form read's m-5 removed.
  - Fix: declare the planted neighbours equal to the planted design (H3-D's plants' grid may vary the rest), and write
    "deciding-size reading".
- **m-13 (minor), seed-role letters and the gate's seed block.**
  - The roles S0 to S6 still collide with the levers' letters beyond S1. For example "seeded by S2" (618, 624) sits
    beside the design-wide lever S2. Fix: rename the roles (for example `SEED-0` to `SEED-6`) or write them by
    function.
  - Section 9 (772-774) says a successor after a failed gate "uses a fresh seed block; a failed seed block is never
    reused". But the gate's seeds are H3-D's registered roles (911), not this block's. Fix: say how a successor gets a
    fresh gate block (an H3-D part id per declaration, or a new registration), so the rule can be kept.
  - The five-minute twins' read indices are not stated (958). Fix: state them (the re-read indices, paired with their
    candidate).

---

## 4. What I tried that found nothing

- **Hashes.** These match the values the draft cites: the draft (LF), both templates, H4's declaration, W42-R1's text,
  RL3's draft, the lever table's blob `5c7d18b`, and the raw files `results/s1_range.csv`, `results/search_calendar.csv`
  and `results/h4_registered_constants.csv`. `extended/wave42_r2.py` on master equals E-299's pinned sha256.
- **The seed block.**
  - I searched the block's ten values, word-bounded, over every local and remote branch and tag (`git grep`, anchored
    to `extended scripts prereg tests docs identity config`).
  - I also searched every worktree under `%LOCALAPPDATA%\stage2-extended-wt`, excluding `.git`, `results` and `data`.
  - The only hits are this draft, on its branch and in its worktree.
  - There are no arithmetic derivations between roles. The three index ranges of the coin role are disjoint, and the
    test asserts it.
  - S4 is drawn by nothing. H4's role is used only for B-I3.
- **Look-ahead.**
  - Sigma is read from bars closed at or before the alert, and T(d) from earlier days only (the route's shift tests).
  - v(t) is read before the start's first decision. RL3's `pd` levels are known at 08:30 CT. P-14's alert is at the
    reference bar's close. RL3 goes live at 09:00 CT, L or more after its 08:30 alert.
  - The FOMC calendar file holds unscheduled statements, but `features.load_calendars` and `day_calendar` keep only
    scheduled, held meetings (`_NOT_SCHEDULED`). So no unscheduled event voids a day in advance.
  - The `RESEARCH_ONLY` voids are applied to designs and baselines alike and reported (464).
- **Held-out and confirmation window.**
  - The protocol's block ends 2023-12-29 and its horizon is 0. The embargo strips are 504 and 252.
  - There is no `Judged-block reads:` line. The search takes no k (7-8, 943-950), and k = 13 is assigned only at
    F-HT's held-out row.
  - The reverse reading is barred (645). The `heldout_*` and `registered_design` order is held (1062-1067).
  - The route and `day_calendar` refuse 2024 days, and nothing names a date from 2026-07-17 except the confirmation
    window's own rows.
  - The stop band (`vendor/stage2/results/stop_band.csv`) is contract arithmetic (its manifest's parameters and its
    header), not a bar reading.
- **Pairing.**
  - `read_design` reads every baseline inside each design's run, on the same protocol, seeds and starts. The keep rule,
    the plateau and the floors are all paired.
  - The baselines' breakeven move and state R are declared and favour the baselines.
- **Limits and weights.** All are placeholders filled only from W42-R2's one application. The no-harm margin, the pair
  cap, n_min, the gate's quantile and the plateau's rule are declared now.
- **Peak-picking.**
  - The rounds are fixed, with no stopping rule. A short pool refuses its round.
  - Candidates are ranked only among deciding-size readings. The keep rule reads 64 fresh indices, and the plateau is
    pinned with its metric and radius.
  - The five-minute cell is reported beside every finalist.
  - The finalists keep their selection order, pinned before any held-out read. That order carries selection bias, but
    it only orders a fixed sequence that is valid for any order set beforehand.
- **Pass line.**
  - The intersection-union is at the full level, at 0.05 / (k (k + 1)).
  - The long-run gate is over coin seeds on the held-out years, with the history-block reading beside, the
    complete-start minimum and D-145's tier-3 denial.
  - The verdict is read at 0 % denial, with the placement off and the Focused Trader Program off.
  - The history null's false-pass rate is printed beside.
- **Code names and tests.** Every cited module name exists on master (section 1). `tests/test_f13_draft.py` passes at
  385e6be: I ran 37 tests, synthetic and text only, in the worktree without caches, and the tree stayed clean.

## 5. What I could not check

- **The build items.** `survey_parts`, the screen protocol, the rebuilt keep rule, the stress arms in the runner, the
  BEA calendar and the major-news count are not built.
- **H3-D.** It is not written, so the gate's plants and replicate counts cannot be read.
- **The deciding code under the stated c_u.** Whether F-HT's runner will build 2.2 (a)'s `Dimension`s as B-1's remedy
  states, or as the text now reads, is not on any branch.
- **The held-out door.** Early-2024 T(d) reads back into 2023, and the held-out void calendar is not built. Both are
  F-HT's, and must be held equal to the search's.
- **Reachability of the route's refusals.** Whether any route refusal is reachable from a point the declared space
  admits (B-2's remedy specifies the light check: a synthetic sample through `SR.route`, no bars, minutes).
- **The power gate's cost.** I did not size the whole-pipeline gate's compute (768 cells per synthetic world). If it is
  infeasible, the gate's design is changed before the pin, never shrunk after.

**Verdict: BLOCK -- 3 blocking, 13 minor.**
