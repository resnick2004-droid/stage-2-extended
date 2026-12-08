# Red team, full re-read: DRAFT F-13 text 3 (Q-279), wt/wt-fs1 at 73c82aa -- 2026-12-07 (cycle 2)

Target: `prereg/DRAFT_F-13_topstep_survey.md` and `tests/test_f13_draft.py` at 73c82aa (read with `git show`), against
my cycle-1 note on 4b3cb49 (`Q279_REDTEAM_2026-12-07.md`). I re-read the whole draft (head, sections 0 to 16, the
appendix), and diffed the fix commit against its parent 6cac1e2. To check the draft's claims I read the code it cites
at 73c82aa: `extended/reader.py` (`design_search_problems`), `extended/survey_screen.py` (`unresolved_key`,
`route_table_keys`, `TableReport`), `extended/survey_parts.py` (`make_gate`), `extended/survey.py` (the table gate,
`_row_of`), `extended/survey_parallel.py` (the journal), `extended/h4_coin_source.py` (the baselines' calendar path)
and `extended/triggers.py`. I also checked the held calendars' headers and their 2021 rows, and the trigger screen's
current text (`prereg/DRAFT_F-TS_trigger_screen.md` on wt/wt-features, its section 2).

Scope: the five blocking classes only, as the brief asks. Everything else is labelled minor. The brief lists the
worker's interpretations "to judge in particular". I judged them on the text and the code, not on the brief's framing.

## Verdict: stands with minors (no BLOCK)

Both blocking findings of cycle 1 are answered. No new finding falls in a blocking class.

Ten minor findings follow. Two of them (n-1, n-2) are on the 2022-2023 exposure. I checked whether they should be
blocking and decided not, for three reasons:
- each concerns how an exposure is described or enforced, while the declared rule itself is right;
- the exposure is entered in the trigger screen's ledger before it is produced;
- the trigger screen's current text already treats `p14` as wholly exposed (its section 2: "`p14`, `pdhl` and `gap`
  are wholly exposed and read beside only"), so no confirmation can be lost through them.

If the trigger screen's text changes `p14`'s status, n-1 and n-2 need a fresh look.

---

## The cycle-1 findings: answered or not

| finding | answered? | where |
|---|---|---|
| **B-1** (the 2022-2023 deferral) | **answered** | (a) The rule now says what can be enforced (head 47-59; 10 (b'), 1855-1880). (b) The resolution statistics are pooled for 2022-2023 and ledgered (section 2, 724-731; section 6, 1178-1181; section 11, 1935-1937, 1956-1959). (c) Item 14's refusing tests (i) to (vii) are specified, each with a planted control (head 281-294). (3) "The screen's protocol" is struck from item 14 and from 10 (b). (5) The existing exposures are entered (724-731). Residual points: n-1, n-2, n-3. |
| **B-2** (the news rule on the designs only) | **answered** | One calendar for every grid cell and every baseline's survey arm (section 4, row at 1085; item 14 (vi); item 15 (b)). The registered calendars are kept for B-I1 to B-I3 only. The job-diff test is item 14 (vii). The pairing sentence is corrected. The CHARTER 4 departure is listed in the head (25-28). The calendar's effect on each baseline is reported beside (section 1, 534-537). Residual points: n-5, n-6. |
| m-1 | answered | The key's status is stated truly. The structured fields come through Q-284, and a lead's adoption row is required. The flatten is labelled the house's rule. |
| m-2 | answered | The held calendars are listed. EIA is not read. A missing calendar is a data item. Line 985 is reconciled. Residual: n-8. |
| m-3 | answered | The map is re-run on 2020-2021 under the new calendar. Its sha256 goes in the block, its read in section 2's ledger and in section 16. A fallback is declared: NY AM held off means re-declare. |
| m-4 | answered | The lift is taken at the trade's own fill, room and costs. The per-journey lift uses the real path's E_h. "Win" is defined and R is net. Residual: n-4. |
| m-5 | answered | Section 0 discloses that the order rests on 2020 starts, and 10 (c) prints the E_h counts beside the order. |
| m-6 | answered | Text 3's readings are labelled exploratory inputs, with the full family's (i) to (v). Section 9 now gives the full family a fresh seed block. The levels' source is entered. |
| m-7 | answered | The keys are named, and the job-diff test is item 14 (vii). Residual: n-5. |
| m-8 | answered | There is a kind marker and there are tokens. The code behind the refusal is verified: today's `design_search_problems` refuses an unknown `Declaration kind` line. Residual: n-7. |
| m-9 | answered | Section 14 names what the pin waits for. The heavy checks are costed, and the test recomputes the chain. Residual: n-6. |
| m-10 | answered | The departures are listed in the head. |

## The worker's interpretations, judged

1. **The zero-edge journey breakdown keeps 2022 and 2023 year cells, entered beforehand in Q-280's ledger.**
   **Accepted.** This is the second branch of my cycle-1 remedy (b) (per-year cells, entered by name before they are
   produced). Two conditions (n-3):
   - the ledger entry must name every key of those cells: the journey measures, the realised-risk share and its
     dollar ratio, and trades per account-day;
   - the entry must be made by a mechanism the run waits on.
2. **A gate refusal carries one bit about 2022-2023, with no year named.** **Accepted, conditionally.** It is one bit
   only if the gate key's value never leaves the gate. Today the key is the maximum over the overall share and every
   year's share, and it is journaled (n-2).
3. **The token and kind names are proposals for item 15 (a).** **Accepted.** The pin waits on item 15 (a), so the
   forms are fixed before the hash. The pinned text must carry the built forms, not the word "proposed" (n-7).
4. **Item 10 (the m-8 experiment) is the full family's.** **Accepted on substance.** In text 3, designs and
   baselines read the same R-10 convention at the same causal out-of-room threshold. The experiment sizes a
   convention shared by both sides and chooses nothing. But section 5, lines 1140-1142, still calls it "a condition of
   the pin" (n-6).
5. **The map re-run reads 2020-2021 only; the stop reference stays on 2020-2023.** **Accepted.** The stop reference
   is a trailing daily range: no trade, no side, no outcome. The re-run map reads only route tables of 2020 and 2021.
   One consequence must be accepted knowingly: cells at the 5/6 level, set from a two-year map, are gated on four
   years. Their refusals are the bits of point 2.
6. **The missing calendars are a data item.** **Accepted.** They are added before the pin, under rows, from official
   schedules, before any bar is read, and they apply to designs and baselines alike. The list needs a closing rule
   (n-8).

---

## Blocking findings

None.

## Minor findings

### n-1 (minor). The "pooled" resolution share is an exact 2022-2023 share; the ledger entry should say so

**Where.**
- Head, 54-59.
- 10 (b'), 1870-1880.
- Section 11, 1935-1937.
- Section 2, 724-731.

**Evidence.**
- The text reports the resolution share three ways: pooled over 2020-2023, per year for 2020, and per year for 2021.
- Each year's trade count is known or nearly so: the supply key counts scheduled trades a year, and `p14`'s scheduled
  count follows the session calendar.
- So the two-year 2022-2023 share is (N P - n20 s20 - n21 s21) / (n22 + n23), exactly where the counts are reported
  and to within the counts' uncertainty where they are not.
- The same holds against the real path's 2020-2021 breakdown, which is legitimately readable and reports a resolved
  share per year.
- Pooling therefore removes only the split between 2022 and 2023. It does not dilute anything.

**What it allows.** The trigger screen's ledger would read "pooled 2020-2023 shares" as a diluted exposure, when each
is in effect a two-year 2022-2023 direction trace, one per grid cell at w ≠ 1. The draft also calls these figures
"pooled" in section 0's plain words, so the operator would take them the same way.

**Remedy.** No rule changes.
- Word the section 2 entry (and the head's and 10 (b')'s mention) as "the 2022-2023 two-year resolution share of each
  grid cell and of P-14, recoverable exactly from the pooled share and the 2020 and 2021 cells".
- If the lead wanted real dilution, pooling cannot give it while 2020-2021 is open on the real path. The only honest
  options are this ledger wording, or not reporting the resolution share at all for 2022-2023 (the gate's pass/fail
  only).
- No confirmation is at stake under the trigger screen's current text (`p14` is wholly exposed there).

### n-2 (minor). The gate's `unresolved_share` key is a per-year value, it is journaled, and scan (v) cannot see it

**Where.**
- Section 6, 1178-1181 (the per-year line inside the gate, reported pooled).
- Item 14 (v), 287-291.
- The code at 73c82aa: `extended/survey_screen.py` `unresolved_key` (lines 114-135), `TableReport.keys`, and
  `extended/survey_parallel.py`'s journal ("every call's value is appended to a journal outside the checkout";
  `JOURNALED` includes `table_keys` and `design_run`).

**Evidence.**
1. **The key is a maximum.** `unresolved_key` returns `max(overall, every search year's share)`. Whenever 2022's or
   2023's share is the largest, the key's value *is* that year's share. Comparing it with the reported pooled, 2020
   and 2021 values shows when that is the case.
2. **The value is written to disk.** The key travels in `TableReport.keys` and in every unit's design-arm output, and
   both are journaled in the checkpoint file under the runs folder.
3. **Item 14's grouped keys would go the same way.** Item 14 has the reading call return the trade-level keys grouped
   by year (section 11, 1945-1948). If that call returns 2022 and 2023 resolution groups that the survey drops only at
   report time, those groups are journaled too.
4. **The scan cannot catch either.** Scan (v) refuses resolution keys "of 2022 or 2023", that is keys with a date.
   The raw maximum has no date, and the journal is not among the scanned outputs (the map, the breakdown, the
   variants rows, the result file).

**What it allows.**
- A build that prints the gate's table keys beside each cell (a natural "point estimate" column), or a resume or
  diagnosis that opens the journal, exposes an unledgered per-year 2022 or 2023 value.
- Every scan passes.
- Point 2 of the interpretations ("one bit") is then false.

**Remedy.** The declared rule already forbids this. Make item 14's tests specific:
- the gate keeps its maximum internally;
- what any call returns, journals or reports carries only the pooled share, the 2020 and 2021 shares, and a pass/fail
  bit for the per-year line;
- the reading call drops the 2022 and 2023 resolution groups at source;
- scan (v) also refuses a raw `unresolved_share` in any report and runs over the journal's records;
- a planted control (a report carrying the raw maximum) fails it.

### n-3 (minor). "Entered before they are produced" has no gate, and the ledger entries need their keys named

**Where.** Section 2, 724-731; section 11, 1956-1959; section 14, 2080-2087.

**Evidence.**
- Section 14's list of what the pin waits for does not include the ledger entries.
- The entries live in another declaration (Q-280's section 2). The trigger screen's own pin-order condition asks to be
  pinned before any "per-year ... reading of a 2022-2023 outcome" of `p14` is produced.
- So the two texts agree only if one of two things comes first: the entries are made, or Q-280 is pinned.
- The year cells hold more than journey measures. Section 11's per-cell list also gives the realised-risk share, the
  mean of realised over asked dollars, and trades per account-day, all on the zero-edge journey.
- The ledger names "`p14`", but P-14 as a baseline carries the same trace.

**Remedy.**
- Add to section 14's run prerequisites: "a lead's row recording the trigger screen's ledger entries of section 2
  (or the trigger screen's pin row) exists before the first screen read".
- Name in the entry every key of the 2022 and 2023 year cells, and P-14 as a baseline.

### n-4 (minor). The lift's "law's probability of a win" for a trade that can be flattened needs the walk's terminal law, not the exit-state probabilities alone

**Where.** 10 (b), 1836-1848.

**Evidence.**
- A real win is a trade with net outcome above zero, flattened trades booked above zero included.
- The zero-edge side is "the exit-state probabilities of R-10's law". Those give P(target), P(stop) and P(flatten),
  but not P(net > 0 | flatten).
- That last quantity needs the stopped walk's terminal distribution, net of the flatten's costs, including the
  driftless two-point last sub-step.

**What it allows.** A build that takes P(win) = P(target) shows a positive win-rate lift on a driftless path. The bias
is P(flatten) x P(net > 0 | flatten). At an unresolved share near the gate's 5 % line it can reach about 0.02 in win
rate, which is exactly the operator's 47 % against 45 % example.

**Remedy.**
- Define the law's P(win) as P(net > 0) under R-10's law at the trade's own c, costs, sigma and T: the target branch
  plus P(flatten) x P(net > 0 | flatten) from the lattice walk's terminal law.
- Add a synthetic test: on driftless paths, the mean win-rate lift and the mean R lift are zero, with time-limited
  trades included.

### n-5 (minor). The calendar is not a job key today, and the BLS day kind rides on it

**Where.** Section 1, 520-537; item 14 (vii), 292-294; item 15 (b), 314-317.

**Evidence.**
1. **The calendar is not a key.** In `extended/h4_coin_source.py` the baselines' calendar enters as a function
   argument (`day_context_fn`), not as a job key. A key-for-key job diff cannot see it until the build makes it one,
   for example as a calendar name plus the sha256 of its files.
2. **The BLS flag also sets the day kind.** The same context sets the day kind
   (`dk = day_kinds.get(d, "b" if ctx.bls else "n")`), and the registered plans read their leaves by day kind. If
   replacing P-14's 07:35 window and FOMC refusal also changes how `ctx.bls` is derived, a baseline trades another
   leaf (another R) on some days. No job key differs, so the job-diff test passes. That would be rule drift between
   the survey arm and its registration, beyond the named keys.
3. **The limits rest on the old calendar.** W42-R2's values (the limits, delta\*, sd\*) were set from H4's baselines
   under the registered calendars, and text 3 reads the baselines under the new one. Text 3 decides nothing. But the
   map's "every limit's point estimate" for the baselines is read off another footing than the one the limits were
   set on.

**Remedy.**
- Make the calendar a hashed job key.
- Add to (vii) a per-day check: the survey arm's day kinds equal the registered arm's, or the day kind is a named
  changed key.
- Say in section 1 (or section 11) that W42-R2's values came from the registered calendars. For the full family, note
  that E-015's condition (a design equal to the best baseline passes the limits) is to be re-checked on the
  new-calendar baselines.

### n-6 (minor). Section 5 still makes the m-8 experiment a condition of the pin

**Where.** 1140-1142 against section 14, 2085-2087 ("**Not** ... the head's items 9 and 10").

**Remedy.** Add "(the full-scope family's pin; text 3's pin does not wait on it, section 14)" at 1140-1142, or keep
the experiment as a beside disclosure for text 3's map. It sizes a convention that designs and baselines share
(interpretation 4).

### n-7 (minor). The tokens are "proposed here" in a text to be pinned

**Where.** Item 15 (a), 300-309.

**Remedy.** At the pin the text carries the built forms. Add a test that reads the reader's token constants and
asserts that they equal the forms in the pinned text, so the declaration and the code cannot differ.

### n-8 (minor). "Any scheduled release" needs a closing rule; EIA; item 7's stale reason

**Where.** Section 4, the news-ruling row at 1085; item 15 (c); item 7, 225-227.

**Evidence and remedy.**
1. **The list is open.** The data item is open-ended ("for example ISM's ... the Census Bureau's ..."). Give it a
   closing rule the lead rules on before the pin, naming the publishers and the kinds of release. Otherwise the list
   is whatever the builder fetched, an unlabelled choice. It is made before any bar is read, so it is not selection
   after a result.
2. **EIA falls in a gap.** EIA's weekly petroleum report is scheduled, with a standard time and published exceptions.
   The draft neither reads it nor lists it as a missing calendar. Say which, under the lead's m-2 ruling.
3. **Item 7's reason is stale.** It says "on BLS and FOMC days the void calendar already keeps every entry before the
   release minute". Under text 3 that is no longer the reason. The count is still structurally zero, because every
   held-calendar release now has a window whose start flattens. Re-word it.

### n-9 (minor). The no-harm floor: name both sides as the real path's protocol

**Where.** 10 (b'), 1858-1861 ("the no-harm floor's as-traded side").

**Evidence.**
- The floor is the trigger side against the coin side, paired on the same fills (section 4, 1050-1056).
- The coin side on the real path is a reflected (`as_walked`) reading. The head's rule already bars that reader from
  2022-2023, so the pairing holds.
- But (b') names only the as-traded side. A build could read the coin side on the screen's protocol, and the floor
  would then compare different start sets.

**Remedy.** Write "both sides of the no-harm floor", and let item 14 (ii) and (iv)'s refusals cover the coin side.

### n-10 (minor). A test asserts a margin, not a safeguard

**Where.** `test_q279_the_heavy_checks_are_costed_and_the_chain_holds_the_line`.

**Evidence.** The test asserts `t2 + i2_strict > 48`. Its own print gives a strict chain only about half an hour above
the line, so any re-measured cost row a little lower fails the test although nothing is wrong. It encodes the reason
for the stride, not a protection.

**Remedy.** Print the strict chain, and assert only the declared chain's line.

---

## What I tried that found nothing

- **The tests run and can fail.**
  - `OMP_NUM_THREADS=1 timeout 900 python -m pytest -q -o addopts= -p no:cacheprovider tests/test_f13_draft.py`:
    66 passed, none skipped. The cost file is present, so the chain test ran rather than skipping.
  - **Mutations**, in memory, never written to the worktree. Five mutations of the draft text were each passed to
    `test_q279_the_fix_round_of_the_red_teams_block`, and **it failed on all five**:
    - the pooled rule dropped;
    - "the designs only" put back in section 4;
    - "the screen's protocol" put back in item 14;
    - scan (v) renamed;
    - the kind marker set back to a design search.
  - The chain test recomputes I(2) + T(2) from the r10 `call` rows and the code's constants (`H4_J`, both `SAMPLE`s,
    `MAP_K_POINTS`), so it fails if the chain grows. The calendar checks read the real tracked files: each covers
    2020-2023, and the BLS file holds 10:00 ET rows.
  - Limit of the tests: they check the text, not behaviour. The behavioural refusals are item 14's, owed, with planted
    controls declared.
- **Held-out leakage.**
  - The new calendars are schedules, not outcomes.
  - The re-run map reads 2020-2021, and the stop reference stays inside the search years.
  - B-I3, strided, compares H4's search-year units only.
  - The real path's block ends 2021-12-31, and the screen's protocol ends 2023-12-29.
  - There is no `Judged-block reads:` line and no k is spent.
  - The new kind marker makes the reader refuse a go row, so no membership event can arise from text 3.
    `design_search_problems` does refuse a `Declaration kind` line it does not know (checked in `reader.py`).
- **Look-ahead.**
  - The BLS schedule rows (`bls.gov/schedule/<year>`), the FOMC statement and minutes times, the Tier 1 events and
    BEA's GDP days are all known before the session.
  - R-10's T for a news-window flatten runs to a scheduled window start, known at the fill.
  - The lift's sigma and T are read on bars closed before the fill.
  - The tercile cuts are trailing ranges over search-year starts.
  - The day voids for a research-only reason (`RESEARCH_ONLY`) are unchanged from texts 1 and 2: reported beside and
    applied to designs and baselines alike.
- **The B-2 fairness.**
  - One calendar for every survey arm.
  - The window flatten applies to both sides.
  - Each baseline's offers removed and added are reported.
  - P-15 and P-16 lose their marks inside the 10:00 ET windows, as the operator's rule requires of any trader; this is
    disclosed through the offers-removed report.
- **B-I3 at every 10th start.**
  - It covers exactly the starts the screen reads (offset 0).
  - At those starts it covers every H4 seed index, so every coin key's derivation.
  - It is a deterministic identity, so the stride costs coverage only, as the draft says. The lead's ruling under E-333
    is consistent with this.
- **Seeds.**
  - The full family takes a fresh block.
  - A possible reuse of text 3's coin role by the deferred 2022-2023 real-path reading is declared as that role's use,
    pairing a reading already made. It draws nothing new.
  - The fix commit adds no seed literal.
- **Vendored files.** Neither file of the fix commit is under `vendor/`.
- **Cost.**
  - The test prints T(2) inside the 40 h line, and a declared chain I(2) + T(2) well inside 48 h.
  - The map re-run's 5 K t is a bound, priced on four years and read on two.

## What I could not check

- **Item 14 and item 15's code**, which is not built: the refusing tests (i) to (vii), the structured key (Q-284), the
  day-kind behaviour under the new calendar (n-5), and the journal's contents under the new reading call (n-2).
- **How many grid cells the 2020-2021 map leaves feasible**, and whether NY AM survives. That needs the re-run, which
  is heavy and the lead's. I did not open the existing map or the stop reference, which sit in the worktree's
  `results/` as ignored files, to avoid exposure to their per-year figures.
- **The size of n-4's bias on real NQ brackets.**
  - **What:** a light synthetic run of R-10's walk on driftless paths at the grid's w levels and T values, giving
    P(net > 0 | flatten).
  - **Cost:** minutes.
  - **Bars:** none read.
