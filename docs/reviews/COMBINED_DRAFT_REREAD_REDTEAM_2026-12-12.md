# Red team, full re-read (cycle 2 of 2): Q-297's combined-survey draft, text 2 (wt/wt-features b0853fe), 2026-12-12

**Verdict: must be re-declared (BLOCK, cycle 2 of 2).** One blocking finding remains, and the fix round introduced it.
Section 9's new in-family power gate does not define how its whole-pipeline line is built. As written, the simulated
search stages and the simulated held-out pass line run on one synthetic history, with no declared separation of their
coins. That overstates the power the go row certifies.

All four of the first read's blocking findings are answered. So are all thirteen minor findings, and the challenger's
C1 to C7 are answered acceptably. I note eight new minor findings.

**What I read.**
- All of text 2 at b0853fe (LF sha256 `3f866604...b18fbf`, which I checked) and all of its guard.
- The lead's fix-1 brief (`stage2-extended-lead/brief_Q-297_fix1.md`).
- The challenger brief's C1 to C7.
- The code the new text cites: `extended/h3d_rules.py`, the vendored `lockstep.py` (best-day), `rules.yaml` (0.55), and `three_way_baseline.py` (need-aware exits).
- H3-D's draft, only where it shows the pipeline structure this text dropped.

I read no bar, no outcome and nothing dated 2024-01-02 or later. This note quotes no literal of the family's seed block.

**The guard,** run alone from the worktree at b0853fe (`timeout 600 python -m pytest -q tests/test_combined_survey_draft.py`):
38 passed, exit 0.

---

## Blocking

### R-1 (blocking: a check that can pass when it should fail; seed and history reuse inside the gate). The power gate's whole-pipeline line has no declared world structure, and its search stages and pass line share one history

**Where:** section 9, l.951-958 (the histories), l.975-992 (D3's pipeline line and "the history is the replicate"), and section 12, l.1166 (`SEED-5`'s streams).

**Evidence:**
- Section 9 declares "the histories, two classes, **each of the held-out test's shape**". Its sessions come from `test_starts_source`, its starts from `power`'s `test_starts`, and its year groups from the held-out calendar.
- The pipeline line then runs the planted design among 47 cells "through the screen at 16 indices on every 10th start ... the deciding size, the top-2 cut, the point-estimate keep rule on 64 re-read indices, the plateau, the probes **and the held-out pass line**". Its count is "over worlds, each read on one seed set of J".
- A "world" is never defined. No text separates the history the search stages select on from the history the pass line tests on.
- The coin fields come from one `coins` stream "(D1's and D3's coin fields)". No range is declared disjoint between the pipeline's search-stage coins and the pass line's J seeds.
- The search stages' sizes ("every 10th start", "every 5th start") are defined on the search calendar's 1034 starts. They cannot be run on a held-out-shaped history as declared, so the line is internally inconsistent.
- The text this fix replaced, H3-D's draft (l.333-345), had the structure this one lacks: "two histories a world, from distinct keys", one search-shaped and one held-out-shaped, and "the pass line's J seeds in the stream `pipeline pass line coin`, a seed range disjoint from every search-stage coin". It also stated that even shared source blocks "can carry the selection's history luck into the pass line and overstate the pipeline's power".
- The fix round rightly drops the dependency on H3-D. But it does not carry over the construction.

**The failure it allows:**
- A gate runner built to this text can select the planted design and test it on the same synthetic history and on overlapping coins. Selection luck then enters the simulated pass line, and the pipeline's measured power rises above the true power.
- The go row requires every power line to pass (l.987-989). An overstated pipeline line can admit a search whose real pass line is under target.
- After a fail, exit (B) "states the line's power from this gate". The C4 answer (l.1026) then tells the operator a fail is informative when it is not. That is a wrong statement in a result.

**Remedy (a text change; the construction exists on record):** declare the world.
- World w is one search-shaped history (the pinned search calendar's shape, for the screen, the pre-promotion check, the promotion, the deciding size, the re-read, the plateau and the probes) and one held-out-shaped history (for the pass line). Both are drawn from distinct keys of `SEED-5`'s `histories` stream.
- For S2, both histories' blocks are drawn independently, with the shared-source-block approximation stated beside and its share printed.
- Every search-stage coin comes from a named sub-stream. The pass line's J seeds come from a separate named stream, disjoint from every search-stage coin.
- D1's, D2's and D3's histories and coins come from disjoint keys, so the size check and the power check are not one draw.
- Copying H3-D's l.323-356 construction into this file, re-pointed at this file's counts, would satisfy this. It reuses a declared construction, not a dependency.
- The guard should assert that the world's two histories and the pass line's coin stream are named, and that the pass-line stream differs from every search-stage stream.

---

## The first read's findings, re-read

| id | answered? | what the corrected text does (and what I checked) |
|---|---|---|
| B-1 | **yes** (one residue, n-2) | S4 is now set by a rule on P-16's registered policy (`state_policy_v12_noclose_policies.json`, its LF sha256 checked by the guard against `a3_brk30_cb20.NOCLOSE_POLICIES_SHA256`), walked at a fresh funded state and at every state a won opening enters. No outcome statistic is used. `u_xfa_day_budget.csv` is off the deciding files (the guard refuses it). The ledger names D-527, D-423, D-542 and D-598, and l.346 says "chosen with the whole-window state table in view". Section 16 (l.1317) discloses that the values were first seen through the outcome file. |
| B-2 | **yes** | One cost row per arm read. I recomputed S = 87.70, T(2) = 44.29 and the pre-gate row of 2.07 from r10. F1 is correctly in force (T(2) after F1 is 37.64, the chain 45.80) and F2 is not. The guard holds every arm 10 (b) names to a row, and a planted dropped or extra arm is caught. Q-297a's rule uses the same complete formula. |
| B-3 | **yes** | M3 is the third named key of every baseline's job diff (the fourth is the election for P-14e and P-16e). `news_check` runs on every baseline arm, refusing. A planted violation on a baseline arm is a build test (item 7). |
| B-4 | **yes as to its two charges.** The gate built in their place carries R-1. | No H3-D text is drawn on. The pre-gate baseline reading under this family's calendar, cap and M3 is declared, costed, seeded and ledgered, and the survey must equal it. A refusing check that the best baseline sits inside every limit runs before the gate and again before the promotion. E-015 is read on the pre-gate baselines. |
| m-1 | yes | F-13's pilot role (SV-P) is listed as inherited, and the ninth seed is reserved. |
| m-2 | yes | The map re-run is in the search-year reads table. |
| m-3 | yes | The closed window is in the head's departures. |
| m-4 | yes, but the stated rule is unrealistic: n-3 | |
| m-5 | yes | Section 7 owns n_min and the gate's quantile. |
| m-6 | yes | The guard checks every cited hash, plus a `git log --all -G` scan with a planted control. |
| m-7 | yes | The re-read's floor decides the keep. |
| m-8 | yes | The consequence is stated, and w_max is printed per session before the pin. |
| m-9 | yes | 10 (c) states the order's power cost. |
| m-10 | yes | Labelled. |
| m-11 | yes | Waived as a named departure (E-411 (8)). |
| m-12 | yes | |
| m-13 | yes | One barrier in two notations, with the entry cost booked once. |

**The challenger's findings.**
- **C1:** P-14e and P-16e are matched, paired and on the same keys. An elected finalist must beat the six. The named control is decided by a job diff, which reads no outcome.
- **C2:** the best-day mechanism is cited correctly. `rules.yaml` gives 0.55, and the vendored `lockstep.py` l.410-430 computes `max(target, best_day / frac)`. The need-aware as-placed target matches `three_way_baseline.py` l.31-33. The S3 x w_eval products and the $1,650 line are correct arithmetic, and the prints are declared.
- **C3:** T1 is a counted paired probe. 48 + 6 = 54, and 550 in all.
- **C4 and C6:** stated or printed.
- **C5:** the pairing is beside only, which is the lead's ruling.
- **C7:** noted on record.

All seven are acceptable answers.

---

## Minor (new or residual)

- **n-1 (compute, E-333). The gate cannot fit the line.** `h3d_rules.least_histories()` is **2336** histories a class at margin 0.03 and **816** at the 0.05 fallback (computed here from the code), and "the pipeline's worlds the same count". Each world runs the whole 48-cell pipeline. After F1 the chain leaves about 2.2 hours under 48 for the gate.
  - The declared price rule (l.1002-1008) will therefore send the search to a redesign and to the operator after the pin, and a redesign then means a new declaration.
  - E-333 asks for this arithmetic before the draft. Fix: declare the reduced-form pipeline as H3-D's n-9 did (its form chosen by projected hours, never its size), with an order-of-magnitude price, before the pin. R-1's world structure applies to either form.
- **n-2 (residue of B-1).** S4 applies the after-opening figure to "every funded trade after the opening, **a paid account's included** (a declared simplification: the table's paid leaves are not read)" (l.404).
  - E-411 (2) asks for "the registered state table's rule values". The handoff's 2.5 records paid leaves at other values than the after-opening one.
  - The simplification reproduces exactly the paid figure that text 1 took as the modal leaf of a whole-window outcome file, and section 16 discloses that the values were first seen there.
  - Fix: walk the registered table at the first paid state too (as config, by the same `_decide`), or state the simplification as the lead's ruling under E-411 with this disclosure beside it.
- **n-3 (fill realism, introduced by m-4's answer).** l.557-562: a leg "whose level the market traded through inside the window **fills on the first bar after the window's end**", the limit leg "at its level" when the open is not better.
  - Suppose price crossed the level inside the window and returned. A re-placed limit (or stop) at the level would not fill unless a later bar trades it. The declared rule books a fill at a price the post-window market may not trade.
  - Under the redraw this changes supply and timing, not the expectation. On the real path (the finalists' order, the `rl3` probe's floors) it books stale-price fills.
  - Fix: after the window the leg is live at its level and fills only on a bar that trades it, or at the first bar's open when that open is already beyond the level (better for a limit, worse for a stop). It keeps working to the cutoff otherwise.
- **n-4.** The gate's code is not all on the deciding-files line. D1 reads `three_way_h3a.LEVELS`, and `extended/three_way_h3a.py` is absent from the line, as is the gate runner (item 15). Add both, so that the go row's byte-identity check covers the code the calibration ran.
- **n-5.** The guard's `_decide` re-implements the vendored `RiskPolicy._leaf_at` walk without importing it. Item 3's build test should check S4's two states against the vendored `RiskPolicy` itself, so that a walk divergence cannot hold the wrong dollars.
- **n-6.** E-015's refusing check covers only the best of the registered four (l.695-699, l.947). An elected cell's comparison set adds P-14e and P-16e. If one of them is the best of six and sits outside a limit, an elected design equal to it cannot pass: a loss of power for the elected half, never a false pass. State this beside the check.
- **n-7.** `SEED-5`'s streams are named, but their key layout is not (`coins` carries D1's and D3's fields, and `histories` carries every class's). Declare disjoint keys per sub-run. This is folded into R-1's remedy; listed here so it is not dropped if R-1 is fixed narrowly.
- **n-8.** l.7 runs the status paragraph onto one long line. This is wording only.

## What I tried that found nothing

- **Look-ahead:**
  - The new S4 rule reads config at declared states.
  - The best-day mechanism uses the engine's lock-time state.
  - The pre-gate reading is on the search years only.
  - S2's block resamples read look-backs within the resampled sessions.
  - The `rl3` probe's ticket timing is unchanged.
- **Held-out leakage:**
  - The gate reads only the held-out calendar's dates (`held_out_read_ledger`, `test_starts_source`), never an outcome.
  - The guard refuses the whole-window budget file on the deciding line.
  - The ledger adds the policy table, the four D-rows and text 1's withdrawn read.
  - `variants.jsonl` and the reverse reading are unchanged.
- **Selection:**
  - The grid is enumerated and the named control is excluded by a job diff.
  - Probe adoption needs more than delta\* plus a one-sided check, and is counted.
  - The probes never reorder the finalists.
  - The pre-gate reading's best baseline is used only in the gate and in the limit check, never to rank designs.
  - Limits are never moved after a gate or reading.
- **Seeds:**
  - SEED-1's ranges are disjoint, and the pre-gate reading shares the deciding-size keys by declaration, with equality refused otherwise.
  - The gate role was a spare drawn by nothing in text 1, so no draw is reassigned.
  - The guard's history scan (all refs) and working-tree scan pass. Its quoted-uses allowance names only the first-read note.
  - The new note quotes no literal.
- **Pairing:** P-14e and P-16e are on the same keys and convention. The job diff admits exactly the named keys.
- **Counts:** 48, 54 and 550; the cost table recomputed (above).
- **The gate's other lines:**
  - D1's laxity stop is Bonferroni over 12 counts.
  - D2 runs at full J.
  - Each D3 line passes on its Clopper-Pearson lower bound against pi\* = 0.8.
  - The size control and E-015 use `h3d_rules`' functions.
  - Each can fail, and each is checked against what it is meant to check, except R-1's pipeline line.

## What I could not check

- The gate runner (item 15), the `rl3` probe arm (item 17), the matched baselines' identities (item 14) and the M3 code (item 7): none of them is built yet.
- Q-297a's rates, and the per-phase cost re-check.
- Whether $1,500 and $2,000 collapse to one realised risk. This is C2's count, and E-411 (7) rules out any count before the pin.
- The gate's real price: its probe is a heavy run after the pin. The settling experiment is the gate's cost probe on one world of each class, in journey and reduced form, cost rows only, under `SEED-5`'s `probe` stream. It is light-to-moderate and should run before the pin if n-1 is to be answered with figures.
