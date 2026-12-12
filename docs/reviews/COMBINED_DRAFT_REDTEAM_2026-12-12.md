# Red team: Q-297's combined-survey draft (`prereg/DRAFT_F-XX_combined_survey.md` and `tests/test_combined_survey_draft.py`, wt/wt-features 9c97075), 2026-12-12

**Verdict: must be re-declared (BLOCK, cycle 1 of 2).** I found four blocking findings. Each one changes a declared
rule, and each has a cheap remedy in the text. There are thirteen minor findings.

**What I read and how.** Every line of the draft and the guard at 9c97075 (line numbers below are the draft's at that
commit). E-410, E-409, E-408, E-385 and E-372 one row at a time. CHARTER sections 2-3. The template's section 5 and
plateau cell. F-13's draft where this text adopts it. `docs/briefs/Q-297_2026-12-12.md`. The code the draft cites:
`extended/survey_seeds.py`, `survey_reading.py` (`news_log`, `real_arms`, `realised_counts`), `survey.py`
(`news_check`), `ts_news.py`, `dll_election.py`, `three_way_redraw.py`, `plateau.py`, and Q-297a's pilot at wt/wt-survey
6c4c7d4. I read no bar, no outcome and no row of `u_xfa_day_budget.csv` (only its header). Nothing dated 2024-01-02 or
later was read.

**The brief's list of interpretations** was taken as claims to test, not as answers. I judged each one at the end of
this note.

**The guard,** run alone from the worktree at 9c97075 (`timeout 600 python -m pytest -q tests/test_combined_survey_draft.py`):
29 passed, exit 0. Its checks hold on what they check. B-2 is about a figure the guard cannot catch.

---

## Blocking

### B-1 (blocking: held-out leakage into a fixed lever; an unstated departure from CHARTER 3.3 (a)). S4's after-opening dollars were picked by a whole-window outcome frequency

**Where:**
- The draft: section 3's S4 row (l.322); section 2's ledger rows (l.264-267); section 16 (l.1052); the deciding-files line (l.142, which lists `vendor/stage2/results/u_xfa_day_budget.csv`).
- The guard: `funded_dollars` and `test_s4s_dollars_are_p16s_state_table` (l.347-376), and the archetype check (l.388-389).

**Evidence:**
- S4 sets the funded "after the opening" and "paid" dollars to "the dollar figure of P-16's **modal** `funded` leaf of `table_leaves` other than the opening's, and of its modal `paid` leaf, both $250".
- The guard picks each modal leaf by `max(..., key=leaves.get)` over the rows whose measure is `share_of_funded_days`.
- `share_of_funded_days` is an outcome aggregate: how many funded days P-16's accounts spent in each state. Its basis is Stage 2's U2 reading over the whole development window, held-out years included (the draft's own ledger, l.264).
- So the drafter chose a fixed lever value from among the state table's leaves by a statistic that 2024-2026 outcomes help set. The `table` archetype's after-opening w = 1 is fixed the same way (the guard holds it equal to the modal leaf's R, l.389).
- CHARTER 3.6 (a) says "held out" means "unused by any choice in its declaration". CHARTER 3.3 (a) adds that "a range drawn from a whole-window row is **redrawn on the search years**, and its source is entered in the ledger".
- The draft enters the source, but it does not redraw. Its head lists its departures from the CHARTER (l.82-89), and 3.3 (a) is not among them.
- E-410 (3) rules only that "the funded phases' dollars follow P-16's state table, fixed". The rule that collapses the table to its modal leaf is the drafter's (section 16 says "this draft's author applied it").
- The same applies to the risk floor "nothing below $1,000". The handoff's 2.2 rests that floor on outcome readings ("the 12.5-point stop loses to costs", D-527; D-423; D-542; D-598), and the ledger does not name them.
- Ledger row l.267 says "none" for the archetypes 2/3/1, 1.5/1/1 and 1/1/1. But each is a named variation of a whole-window triple, chosen with that triple in view, so "none" is not correct.

**The failure it allows.** Suppose the held-out years spent many funded days at $250 and the search years did not. Then the declared design carries a sizing that is right for 2024-2026 by construction. That gives an edge over the naive coin and P-15 (but not over P-16, which shares it) that no search-year reading justified. The held-out test then credits a choice that the held-out years informed. The `heldout`-unused clause is broken for one lever value. The `deciding files` line also makes a whole-window aggregate a runtime input of the search's code.

**Remedy (any one; each is a text change before the pin):**
- (a) Redraw on the search years: take the modal funded and paid leaf from P-16's search-year run on record (H4-B's P-16 part, 2020-2023). Write the rule ("the modal leaf of P-16's search-year run by share of funded days") and the file it reads, and drop `u_xfa_day_budget.csv` from the deciding files.
- (b) Or fix S4 by a rule that reads no outcome: P-16's registered state table, taken as config at the state a funded account enters after its opening trade. That is contract arithmetic on the registered plan.
- (c) Or the lead rules a stated departure from 3.3 (a) in a row, naming the outcome statistic and its whole-window basis. This weakens a safeguard, so it is not recommended.

In every case:
- the ledger names D-527, D-423, D-542 and D-598 for S3's floor;
- row l.267 says "chosen with the whole-window state table in view";
- the guard's modal-leaf recomputation moves to the search-year source, or is dropped under (b).

### B-2 (blocking: a math error in a declared rule). The cost formula omits the baselines' real path at the deciding size and the re-read, so the declared fallback rule would not fire when it should

**Where:**
- The draft: section 6's cost table (l.626-636), the projection (l.638-645), the placeholder's rule (l.650-657), the staged fallback (l.658-667), and section 10 (b) (l.852-853).
- The guard: `_cost` (l.259-269).

**Evidence:**
- Section 10 (b) says: "**The four baselines' real paths are read at each size** and reported beside every design there". The sizes are the screen, the deciding size and the re-read.
- The cost table charges the baselines' real path only at the screen ("the four once, on the screen's units", `u_s b_s r_s / d_s`). The deciding row (`M u_d (d_d + r_d) + u_d b_d`) and the re-read row (`C u_r (d_d + r_d) + u_r b_d`) charge the baselines' zero-edge arm only.
- At r10's rates by the draft's own bound (the `u_s b_s r_s / d_s` form at each size), the omitted terms are:
  - u_d b_d r_d / d_d = **2.38 hours** serial;
  - u_r b_d r_d / d_d = **9.53 hours** serial;
  - with the measured re-read rates instead, about 8.7.
- (Computed from `results/f13_pilot_cost_r10.csv` by a scratch script, not typed from a result.)
- S therefore rises by about 11.9 hours. T(2) = S/2 + 5W/2 is then about **45.0 hours, above the 40-hour line**. The chain I(2) + T(2) is about **51.7 hours, above E-326's 48**.
- The guard recomputes the draft's own formulas, so it passes the omission.
- The rule fixed for Q-297a's rates recomputes "by the same formulas" (l.656), so the omission survives the placeholder's fill.

**The failure it allows:**
- The declared staged fallback is "chosen by the arithmetic alone" (l.659). On the correct arithmetic, F1 (the real path from the deciding size on) is due now. On the written arithmetic it is not. So the declared design differs from the one the rule selects: the screen's real-path ranking and the promotion's no-harm floor would be read where they should not be.
- The survey could also run past E-326's 48-hour line with no brief to the operator.
- The text's figures T(2) = 39.10 and 45.78 are wrong as statements of the declared plan's cost.

**Remedy:**
- Either add the two terms to the deciding and re-read rows (and to Q-297a's recomputation rule), recompute S, T(1), T(2), I(2), the chain and F1/F2's figures, and let the fallback rule act on them;
- or narrow 10 (b) to "the baselines' real paths at the screen size only" and say what that costs (the real-path order compares finalists with no baseline at the re-read).
- The guard should assert that every arm 10 (b) names at each size has a cost term. A planted extra arm must fail it.

### B-3 (blocking: a baseline under another convention). Under hold-through, M3 binds the designs but not the baselines, and the job-diff test allows only two changed keys

**Where:**
- The draft: section 1 (l.165-170, the job-diff test l.189-190), section 4's news rule "for designs and baselines alike" (l.437), M3 in the conduct row (l.470), and the head's items 6 and 7 (l.53-57).
- The code: `extended/survey.py` `news_check` (l.1693-1703) reads "every path of the **design's** arm" only.

**Evidence:**
- Under F-13's calendar, BLS-day entry cut-offs, whole FOMC days out and the flatten kept every position out of a BLS or FOMC release minute. `news_check`'s docstring says so ("on BLS and FOMC days the void calendar keeps every position out of the release minute").
- This draft removes all three for designs **and baselines** (l.468).
- The handoff's 2.5 records that the registered plans' evaluation size is often "the size limit binding", which is full size.
- So P-14 and P-16 will now hold full-size positions across CPI, NFP, PPI and FOMC minutes. That is the conduct tier-1 act M3 exists to stop.
- M3 (stand aside at full size before a release) is written as a conduct floor of the designs. The text does not say whether it applies to the baselines.
- Both readings break a declared rule:
  - If M3 applies to the baselines, the baselines differ from their registered jobs in a **third** key (the stand-aside), and the job-diff test ("any other difference refusing", l.190) refuses the run.
  - If M3 does not apply to them, the baselines run under a looser convention than the designs. CHARTER 2 requires "same convention" for every comparison. The baselines also take full-size positions into major news, which no user could copy under tier 1.

**The failure it allows:**
- In the second reading, every design pays M3's stand-asides and the baselines do not. The composite gap is biased by the supply M3 removes from designs alone. A design truly better than P-16 under one convention can fail against a P-16 that breaks a rule the design obeys: a wrong fail, under unpaired conventions.
- The first reading stops the run at the job-diff test.

**Remedy:**
- Declare that M3 applies to every baseline arm, as part of "this family's news calendar": the stand-aside is a news-rule key, so the job-diff test names three keys (the cap, the calendar and M3) and refuses any other.
- Run the conduct count (`news_check`) on the baseline arms too, refusing.
- Report each baseline's M3 stand-asides beside (section 11 already reports "M3's stand-asides" per cell and baseline; make the rule match).

### B-4 (blocking: a check that cannot read what it names). The calibration and power gate are delegated to an H3-D bound to F-13, and E-015's "new-calendar" re-check has no declared input

**Where:**
- The draft: section 1 (l.176-180), section 9 (l.732-740, l.780-783), the head's item 15 (l.76-77), and section 14 steps 2-3.
- `prereg/DRAFT_H3_three_way_deciding.md` l.23, 28, 157-158 and 178.

**Evidence:**
- This draft's section 9 says the power gate "simulates the whole selection pipeline at this file's counts" (96 cells, a promotion of 8, the top 2, the 64-seed keep, S3's plateau at k = 2, the latency adoption).
- It also says that, "in the same run ... the baselines [are] read under this family's news calendar and cap" for E-015's condition. Section 1 relies on that check because W42-R2's limits were set on the baselines under their **registered** calendars.
- Item 15 says only that H3-D's declaration is pinned at `prereg/DRAFT_H3_three_way_deciding.md`. That draft:
  - calibrates "for F-13 (Topstep 50K)" (l.28);
  - reads F-13's stage counts, its rounds and its surrogate from `prereg/F-13_topstep_survey.md` "as pinned" (R-8);
  - refuses unless F-13's pinning row exists (R-9);
  - fits its generator to "the best baseline's **registered** trigger count" and "registered trades" (l.178).
- No step of section 14, row of section 6's cost table or role of section 12 reads the four baselines under the new calendar and cap before the go row. The survey is the first such read, and it comes after the go row.

**The failure it allows:**
- Pinned as cited, H3-D either cannot run (R-9 refuses on a shelved F-13), or, if loosened, measures F-13's pipeline and registered-calendar baselines.
- The go row would then cite a power and an E-015 pass that are not this pass line's.
- If the new-calendar best baseline sits outside a W42-R2 limit (supply, `peak_oop_12_months_p90` or `net_month_12_p50` can move when FOMC days are traded and positions are held), a design equal to it fails the limits. That is E-015's failure, and the declared check cannot see it.
- W42-R2 cannot be changed after a gate reads it (l.746-750), so the search would spend itself on a limit clause it could not pass.

**Remedy:**
- (a) Item 15 reads "H3-D re-declared for this family": its R-8 and R-9 point to this file's section 6 counts and pinning row, and its pipeline is the grid's (no surrogate, no rounds).
- (b) A declared step before the power gate reads the four baselines on the search years under this family's calendar, cap and M3 (B-3) at the deciding size. It gets a clean run, a cost row in section 6, and a role in section 12, or SEED-1's deciding indices declared shared with the survey's own baseline reading, keyed identically. The gate's E-015 check and its design pairs take those readings.
- (c) As a backstop, a refusing check in the survey before the promotion: the best baseline's deciding-size point estimates sit inside every limit, else the search closes by exit (B) with its k unspent.
- The guard asserts that H3-D's text names this file's path, not F-13's.

---

## Minor

- **m-1 (seed table; no reading affected). Section 12 l.908 assigns 20263708 to "Q-297a's extended cost pilot".** Q-297a as built (`scripts/q297_pilot.py` at 6c4c7d4, l.584 and l.650-652) draws under F-13's pilot role (`survey_seeds.pilot_coin()`, role `survey_topstep_pilot`, part SV-P). F-15's freeze file and run manifests also carry that role (E-408 (7)). It is cost-only and no measure is read, so no result can be wrong. But the table states a use that does not happen, and the inherited list (l.914-915) omits the one that does.
  - Fix: list `survey_topstep_pilot` (part SV-P, cost rows only, as Q-247 registered it) under inherited seeds and mark 20263708 spare, or rebuild Q-297a on this block.
- **m-2. The resolution map's re-run before the pin** (head item 8, which sets S1) is a search-year read by the people who set this search's rules. It is missing from the "search-year reads before the pin" table (l.270-279). Add it as owed, the way Q-297a is listed.
- **m-3. The closed window 08:30-08:59 CT** (l.453-454) switches from flatten to "positions held". E-410 (7) speaks of news windows, while E-223 M-8 and E-202 (2)(a) are the house's closed-window floor. List it among the head's departures (l.82-89) for the lead's ruling, as the news flatten is listed.
- **m-4. The fill after a window** (l.446-449). For an `rl3` ticket whose level is traded through inside a window, the text does not state the first post-window fill price: a stop leg at the first bar's open when beyond the level; a limit leg at the level, or at the open if better. The redraw's outcome is measured from the fill, so the zero-edge reading barely moves. But the real path, the as-traded floor and the real-path order do. State it in item 6, and keep the pair's mirror on the same bar.
- **m-5. Ownership of n_min = 21 and the gate's quantile 0.05.** Section 7 l.693 says these are "declared here (F-13's)", while H3-D's draft says they are "fixed, H3-D's own (E-314 (3)(d))". The values agree. Name one owner.
- **m-6. The guard leaves several cited hashes unchecked:**
  - F-13's blob `61afea3` and LF sha256;
  - H4's LF sha256;
  - `w42_r2_values.csv`, `search_calendar.csv`, `h4_registered_constants.csv` and `s1_range.csv`.

  I checked all of them by hand, and all match at 9c97075 (`s1_range.csv` is git-ignored and matches on disk). The seed scan also covers only this checkout's HEAD and working tree, not `--all` refs or other worktrees as section 12 claims (I ran `git log --all -G` and `git grep` over every branch: only this draft and its guard hold the block). Add these checks.
- **m-7. The no-harm floor is "decided" on the selection's seeds** (section 4 l.416-419: indices 0-15, the seeds the candidates are ranked on). Selection on the zero-edge composite inflates the coin-side (REFLECTED) reading on those seeds, so the floor is biased against the candidate. That is conservative, and the keep rule re-checks the floor on the re-read. Say which reading decides; the re-read is the unbiased one.
- **m-8. S1 at w_ref = min(3, w_max,s)** (l.319). In a session with w_max < 3, the funded opening at w = 3 (the `table` and `wide_eval` archetypes) is unresolvable at that session's k. The per-phase resolution gate can then fail those cells by construction. State the consequence: counted gate failures, the archetype confounded with resolvability. Print w_max per session from the re-run map before the pin.
- **m-9. The real-path order's power cost is not stated** (l.692). E-372 (3) asks for the real-path reading's "form, its power and its margin". A finalist ordered first for its real-path edge can end the fixed sequence before a zero-edge-stronger second finalist. State this beside the rule.
- **m-10. The stress arms and the flatten stress are read on the selection's seeds** (section 6 l.596-603, indices 0-15). They are beside-only on the search years, and winner's curse inflates them. Read them on the re-read indices or label them so.
- **m-11. Item 14 depends on an archived queue item** (Q-198, E-384 (4)). The lead must re-open it or waive it before the pin. This is correctly flagged as open; keep it in the hand-back.
- **m-12. Typo at l.320:** "the opening the trade at exactly the funded start balance".
- **m-13. The loss barrier is written in two notations in one sentence** (l.488-491): `c - x_stop` for the floor and `room - e - x_stop` for the daily limit. They agree with the template (c read after the entry cost, template l.250) and `dll_election` (c before it). Say so once, so that no reader books the entry cost twice.

---

## The drafter's interpretations, judged

| interpretation | judgement |
|---|---|
| all five sessions, T2 fixed | **Sound.** P-16's window `all`, the coin's, and E-410 (6). |
| the `rl3` cell = `rl3` in NY AM, `p14` elsewhere | **Sound.** F-13's probe 7, E-410 (2). I checked `pd` against `triggers.RL3_KINDS` and `rl3_levels`; the levels come from bars at or before 08:29. |
| S1 per session at 3/6 of the feasible span | **Sound.** F-13's central level. See m-8 on w_ref. |
| one stop band, F-13 round 4's risk bound dropped | **Acceptable.** The realised-risk gate is allowance-capped, so no false pass follows. Cap-bound S3 levels may be inert; the plateau then counts nothing for them (stated). |
| funded dollars $2,000 / $250 from P-16's rows | **Not acceptable as written: B-1.** The $2,000 opening is a registered constant (p10 = p50 = p90). The $250 is a modal leaf by whole-window outcome frequency. |
| 08:30-08:59 no entry, positions held | **Defensible, but a departure to list:** m-3. |
| a ticket working into a window does not fill inside it and is not cancelled or re-armed | **Matches** `pending_orders_fill` false. The fill price after the window is unstated (m-4). |
| conduct mechanism M3 | **Sound for designs** (the timestamp-based `news_log` catches overnight carry). **Its scope over baselines is B-3.** |
| the m-8 experiment listed though Q-198 is archived | **Correctly flagged** (m-11). |
| H3-D cited as a placeholder | **Not enough: B-4.** The cited draft is bound to F-13. |
| costs assume 2 workers | **Conservative,** within E-320 (4). The cost arithmetic itself is B-2. |
| the 596 carried total | **Conservative and correct:** 96 + 4 + 124 + 372, the carried counts equal to F-15's own text. |

## What I tried that found nothing

- **Look-ahead:**
  - `pd` levels come from the prior day's 08:30-14:59 CT bars, published from bars at or before 08:29 and live at 09:00.
  - `p14` is known at the bar's close, with the order L after.
  - `trail20_range_pts` reads bars closed at or before the alert.
  - R-10's sigma uses the last 60 bars closed at or before the alert.
  - `ts_news` windows come from scheduled calendars only, at the record's before/after minutes (five each side, which matches E-372 (6)), with a shift-invariance cut (`Inputs.upto`). Unscheduled FOMC dates are not used. The early-close and void calendars are published in advance.
  - M3's log uses timestamps, so an evening entry held into 07:30 CT is caught.
  - v\*, k\* and S1 are fitted on the search years as lever values, and are fixed at the held-out test.
- **Held-out guards:**
  - No reader purpose and no `Judged-block reads:` line.
  - Every post-2023 date sits in a refusing sentence (the guard plants one).
  - The horizon embargo is at 504 and 252.
  - `heldout_problems` and `_held_out_first` are carried.
  - The reverse reading is not run.
  - The confirmation window is unread.
- **Selection:**
  - The triggers were fixed by E-385 (2) before F-14 and F-15 were read. The news base case was changed after F-15's search-year audit; this is disclosed (section 16) and is on the search years only.
  - The grid is enumerated with no draw. There are no rounds and no surrogate.
  - The finalist and order rules are fixed before the survey.
  - The keep rule reads fresh seeds (16-79), disjoint from the ranking (0-15) and the screen (80-95). These ranges match `survey_seeds.INDEX_RANGES` and its screen rule.
  - The plateau's k = 2 is the most tested neighbours S3 allows. `critical_value(0.05, 2, 16)` is finite (the guard checks it).
- **Seeds:**
  - The block 20263700-09 appears in no ref, branch or tracked file but this draft and its guard (my `git log --all -G` and `git grep` over every branch).
  - It is not a three-way block.
  - The fold finds the arithmetic only in the guard.
  - The keys come from fixed-length builders (`three_way_keys`), so no length collapse.
  - SEED-4 is disjoint from SEED-1 as a seed, not an offset.
- **Zero edge:**
  - L = min(l, c - x_stop), fractional; L_fill with max(x_stop, x_flat).
  - `day_end` under the election; no "not taken" state.
  - With A3 `one`, the day's room at a fill is the whole limit, so the day-bound L_fill ≤ 0 branch cannot arise from earlier trades.
  - Overlap is refused.
  - The realised-risk gate reads the sized risk (`realised_counts`), not the DLL-capped loss.
- **The count:** 2 x 3 x 4 x 2 x 2 = 96, the latency bound 100, and the carried total 596. I checked them by hand and the guard checks them too.
- **The cost table** reproduces r10's formulas as written; B-2 is about a term the formulas leave out.
- **Every cited hash** matches its file at 9c97075.

## What I could not check

- H3-D's re-declared text.
- Q-297a's measured rates, which may move B-2's figures but not its omission.
- The build items 2-13 (the M3 code, the news-rule builder, the per-phase gate), none of which exists yet.
- The contents of `u_xfa_day_budget.csv`'s leaves: these are held-out-including outcome aggregates, deliberately not read. B-1 rests on the rule's form, not on any value.
- Whether new-calendar baselines sit inside W42-R2's limits. That is B-4's experiment: the four baselines at the deciding size on the search years under this family's calendar, cap and M3. The cost is about u_d (b_d + b_d r_d / d_d) ≈ 3.8 hours serial at r10's rates, and it is a heavy run under `run.lock`.
