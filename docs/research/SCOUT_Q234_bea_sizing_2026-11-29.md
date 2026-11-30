# SCOUT Q-234: BEA GDP release calendar; TierSizedDraw sizing (read 2026-11-29)

## Part A. BEA "Gross Domestic Product" national releases, 2020-01-02 to 2026-07-16

Sources, all bea.gov, read 2026-11-29:
- Archive, title filter "Gross Domestic Product", pages 0-6: https://www.bea.gov/news/archive?field_related_product_target_id=All&created_1=All&title=Gross%20Domestic%20Product&page=N (each row carries a release-page URL: https://www.bea.gov/news/<year>/<slug>).
- Schedule: https://www.bea.gov/news/schedule/full-2025 (2025), https://www.bea.gov/news/schedule/full (2026).
- Machine-readable: https://apps.bea.gov/API/signup/release_dates.json ("Gross Domestic Product" key; holds only 2025-09-25 onward, none for 2020-2024).

Scope: advance, second, third and combined national GDP releases (the national quarterly series). Excluded: by-state, by-industry, by-county, territories, Puerto Rico releases. Time: the 2025 and 2026 schedule pages state 8:30 AM ET; the archive shows dates only, so 8:30 for 2020-2024 is NOT read from bea.gov (the 2022-2024 `full-YYYY` schedule pages returned no entries).

Counts: 2020 12, 2021 12, 2022 12, 2023 12, 2024 12, 2025 10, 2026 7 (to Jun 25). Total 77. No year is missing.

Confidence: 2020-2025 dates each seen in the archive listing (release-page URL). 2026 rows are from the schedule page and the JSON file, which agree; the archive listing I fetched stopped at 2026-01-23, so the Feb-Jun 2026 releases are scheduled dates, not archive-confirmed. The release-page URL for 2026-02-20 (guessed slug) returned 404, so I give the schedule URL for 2026 rows.

### Reschedule / gap (2025 shutdown)
- The 2025 schedule page lists "GDP, 3rd Quarter 2025 (Advance Estimate)" on 2025-10-30 (8:30), with no "View" link. The archive has no release on that date, and the JSON file has no 2025-10-30 entry. No second-estimate entry for Q3 2025 appears on the schedule or in the archive (Nov 2025).
- What was issued: 2025-12-23 "3rd Quarter 2025 (Initial Estimate) and Corporate Profits (Preliminary)", then 2026-01-22 "3rd Quarter 2025 (Updated Estimate), GDP by Industry, and Corporate Profits (Revised)".
- So Q3 2025 had no advance/second/third trio. The Oct 30 date is a listed-but-not-held release; I give it no CSV row. BEA's pages I read do not state the cause or give the original dates for the Q4 2025 releases (2026-02-20, 2026-03-13), so I cannot say what they were moved from. I add nothing from memory.
- Q4 2025 and Q1 2026 dates differ from the usual late-month pattern (Feb 20, Mar 13, Apr 9, then Apr 30, May 28, Jun 25), consistent with a catch-up.

### CSV
```
date,release,estimate,source_url,accessed
2020-01-30,GDP Q4 2019,advance,https://www.bea.gov/news/2020/gross-domestic-product-fourth-quarter-and-year-2019-advance-estimate,2026-11-29
2020-02-27,GDP Q4 2019,second,https://www.bea.gov/news/2020/gross-domestic-product-fourth-quarter-and-year-2019-second-estimate,2026-11-29
2020-03-26,GDP Q4 2019,third,https://www.bea.gov/news/2020/gross-domestic-product-fourth-quarter-and-year-2019-third-estimate-corporate-profits,2026-11-29
2020-04-29,GDP Q1 2020,advance,https://www.bea.gov/news/2020/gross-domestic-product-1st-quarter-2020-advance-estimate,2026-11-29
2020-05-28,GDP Q1 2020,second,https://www.bea.gov/news/2020/gross-domestic-product-1st-quarter-2020-second-estimate-corporate-profits-1st-quarter,2026-11-29
2020-06-25,GDP Q1 2020,third,https://www.bea.gov/news/2020/gross-domestic-product-1st-quarter-2020-third-estimate-corporate-profits-1st-quarter-2020,2026-11-29
2020-07-30,GDP Q2 2020,advance (with annual update),https://www.bea.gov/news/2020/gross-domestic-product-2nd-quarter-2020-advance-estimate-and-annual-update,2026-11-29
2020-08-27,GDP Q2 2020,second,https://www.bea.gov/news/2020/gross-domestic-product-2nd-quarter-2020-second-estimate-corporate-profits-2nd-quarter,2026-11-29
2020-09-30,GDP Q2 2020,third,https://www.bea.gov/news/2020/gross-domestic-product-third-estimate-corporate-profits-revised-and-gdp-industry-annual,2026-11-29
2020-10-29,GDP Q3 2020,advance,https://www.bea.gov/news/2020/gross-domestic-product-third-quarter-2020-advance-estimate,2026-11-29
2020-11-25,GDP Q3 2020,second,https://www.bea.gov/news/2020/gross-domestic-product-3rd-quarter-2020-second-estimate-corporate-profits-3rd-quarter,2026-11-29
2020-12-22,GDP Q3 2020,third,https://www.bea.gov/news/2020/gross-domestic-product-third-estimate-corporate-profits-revised-and-gdp-industry-third,2026-11-29
2021-01-28,GDP Q4 2020,advance,https://www.bea.gov/news/2021/gross-domestic-product-4th-quarter-and-year-2020-advance-estimate,2026-11-29
2021-02-25,GDP Q4 2020,second,https://www.bea.gov/news/2021/gross-domestic-product-fourth-quarter-and-year-2020-second-estimate,2026-11-29
2021-03-25,GDP Q4 2020,third,https://www.bea.gov/news/2021/gross-domestic-product-third-estimate-gdp-industry-and-corporate-profits-4th-quarter-and,2026-11-29
2021-04-29,GDP Q1 2021,advance,https://www.bea.gov/news/2021/gross-domestic-product-first-quarter-2021-advance-estimate,2026-11-29
2021-05-27,GDP Q1 2021,second,https://www.bea.gov/news/2021/gross-domestic-product-1st-quarter-2021-second-estimate-corporate-profits-1st-quarter,2026-11-29
2021-06-24,GDP Q1 2021,third,https://www.bea.gov/news/2021/gross-domestic-product-third-estimate-gdp-industry-and-corporate-profits-revised-1st,2026-11-29
2021-07-29,GDP Q2 2021,advance (with annual update),https://www.bea.gov/news/2021/gross-domestic-product-second-quarter-2021-advance-estimate-and-annual-update,2026-11-29
2021-08-26,GDP Q2 2021,second,https://www.bea.gov/news/2021/gross-domestic-product-2nd-quarter-2021-second-estimate-corporate-profits-2nd-quarter,2026-11-29
2021-09-30,GDP Q2 2021,third,https://www.bea.gov/news/2021/gross-domestic-product-third-estimate-gdp-industry-and-corporate-profits-revised-2nd,2026-11-29
2021-10-28,GDP Q3 2021,advance,https://www.bea.gov/news/2021/gross-domestic-product-3rd-quarter-2021-advance-estimate,2026-11-29
2021-11-24,GDP Q3 2021,second,https://www.bea.gov/news/2021/gross-domestic-product-3rd-quarter-2021-second-estimate-corporate-profits-3rd-quarter,2026-11-29
2021-12-22,GDP Q3 2021,third,https://www.bea.gov/news/2021/gross-domestic-product-third-estimate-gdp-industry-and-corporate-profits-revised-3rd,2026-11-29
2022-01-27,GDP Q4 2021,advance,https://www.bea.gov/news/2022/gross-domestic-product-fourth-quarter-and-year-2021-advance-estimate,2026-11-29
2022-02-24,GDP Q4 2021,second,https://www.bea.gov/news/2022/gross-domestic-product-fourth-quarter-and-year-2021-second-estimate,2026-11-29
2022-03-30,GDP Q4 2021,third,https://www.bea.gov/news/2022/gross-domestic-product-third-estimate-corporate-profits-and-gdp-industry-fourth-quarter,2026-11-29
2022-04-28,GDP Q1 2022,advance,https://www.bea.gov/news/2022/gross-domestic-product-first-quarter-2022-advance-estimate,2026-11-29
2022-05-26,GDP Q1 2022,second,https://www.bea.gov/news/2022/gross-domestic-product-second-estimate-and-corporate-profits-preliminary-first-quarter,2026-11-29
2022-06-29,GDP Q1 2022,third,https://www.bea.gov/news/2022/gross-domestic-product-third-estimate-gdp-industry-and-corporate-profits-revised-first,2026-11-29
2022-07-28,GDP Q2 2022,advance,https://www.bea.gov/news/2022/gross-domestic-product-second-quarter-2022-advance-estimate,2026-11-29
2022-08-25,GDP Q2 2022,second,https://www.bea.gov/news/2022/gross-domestic-product-second-estimate-and-corporate-profits-preliminary-second-quarter,2026-11-29
2022-09-29,GDP Q2 2022,third (with annual update),https://www.bea.gov/news/2022/gross-domestic-product-third-estimate-gdp-industry-and-corporate-profits-revised-2nd,2026-11-29
2022-10-27,GDP Q3 2022,advance,https://www.bea.gov/news/2022/gross-domestic-product-third-quarter-2022-advance-estimate,2026-11-29
2022-11-30,GDP Q3 2022,second,https://www.bea.gov/news/2022/gross-domestic-product-second-estimate-and-corporate-profits-preliminary-third-quarter,2026-11-29
2022-12-22,GDP Q3 2022,third,https://www.bea.gov/news/2022/gross-domestic-product-third-estimate-gdp-industry-and-corporate-profits-revised-third,2026-11-29
2023-01-26,GDP Q4 2022,advance,https://www.bea.gov/news/2023/gross-domestic-product-fourth-quarter-and-year-2022-advance-estimate,2026-11-29
2023-02-23,GDP Q4 2022,second,https://www.bea.gov/news/2023/gross-domestic-product-fourth-quarter-and-year-2022-second-estimate,2026-11-29
2023-03-30,GDP Q4 2022,third,https://www.bea.gov/news/2023/gross-domestic-product-fourth-quarter-and-year-2022-third-estimate-gdp-industry-and,2026-11-29
2023-04-27,GDP Q1 2023,advance,https://www.bea.gov/news/2023/gross-domestic-product-first-quarter-2023-advance-estimate,2026-11-29
2023-05-25,GDP Q1 2023,second,https://www.bea.gov/news/2023/gross-domestic-product-second-estimate-corporate-profits-preliminary-estimate-first,2026-11-29
2023-06-29,GDP Q1 2023,third,https://www.bea.gov/news/2023/gross-domestic-product-third-estimate-corporate-profits-revised-estimate-and-gdp-industry,2026-11-29
2023-07-27,GDP Q2 2023,advance,https://www.bea.gov/news/2023/gross-domestic-product-second-quarter-2023-advance-estimate,2026-11-29
2023-08-30,GDP Q2 2023,second,https://www.bea.gov/news/2023/gross-domestic-product-second-quarter-2023-second-estimate-and-corporate-profits,2026-11-29
2023-09-28,GDP Q2 2023,third (with comprehensive update),https://www.bea.gov/news/2023/gross-domestic-product-third-estimate-corporate-profits-revised-estimate-second-quarter,2026-11-29
2023-10-26,GDP Q3 2023,advance,https://www.bea.gov/news/2023/gross-domestic-product-third-quarter-2023-advance-estimate,2026-11-29
2023-11-29,GDP Q3 2023,second,https://www.bea.gov/news/2023/gross-domestic-product-second-estimate-corporate-profits-preliminary-estimate-third,2026-11-29
2023-12-21,GDP Q3 2023,third,https://www.bea.gov/news/2023/gross-domestic-product-third-estimate-corporate-profits-revised-estimate-and-gdp,2026-11-29
2024-01-25,GDP Q4 2023,advance,https://www.bea.gov/news/2024/gross-domestic-product-fourth-quarter-and-year-2023-advance-estimate,2026-11-29
2024-02-28,GDP Q4 2023,second,https://www.bea.gov/news/2024/gross-domestic-product-fourth-quarter-and-year-2023-second-estimate,2026-11-29
2024-03-28,GDP Q4 2023,third,https://www.bea.gov/news/2024/gross-domestic-product-fourth-quarter-and-year-2023-third-estimate-gdp-industry-and,2026-11-29
2024-04-25,GDP Q1 2024,advance,https://www.bea.gov/news/2024/gross-domestic-product-first-quarter-2024-advance-estimate,2026-11-29
2024-05-30,GDP Q1 2024,second,https://www.bea.gov/news/2024/gross-domestic-product-first-quarter-2024-second-estimate-and-corporate-profits,2026-11-29
2024-06-27,GDP Q1 2024,third,https://www.bea.gov/news/2024/gross-domestic-product-third-estimate-corporate-profits-revised-estimate-and-gdp-industry,2026-11-29
2024-07-25,GDP Q2 2024,advance,https://www.bea.gov/news/2024/gross-domestic-product-second-quarter-2024-advance-estimate,2026-11-29
2024-08-29,GDP Q2 2024,second,https://www.bea.gov/news/2024/gross-domestic-product-second-estimate-corporate-profits-preliminary-estimate-second,2026-11-29
2024-09-26,GDP Q2 2024,third (with annual update),https://www.bea.gov/news/2024/gross-domestic-product-third-estimate-corporate-profits-revised-estimate-and-gdp-0,2026-11-29
2024-10-30,GDP Q3 2024,advance,https://www.bea.gov/news/2024/gross-domestic-product-third-quarter-2024-advance-estimate,2026-11-29
2024-11-27,GDP Q3 2024,second,https://www.bea.gov/news/2024/gross-domestic-product-third-quarter-2024-second-estimate-and-corporate-profits,2026-11-29
2024-12-19,GDP Q3 2024,third,https://www.bea.gov/news/2024/gross-domestic-product-third-estimate-corporate-profits-revised-estimate-and-gdp-1,2026-11-29
2025-01-30,GDP Q4 2024,advance,https://www.bea.gov/news/2025/gross-domestic-product-4th-quarter-and-year-2024-advance-estimate,2026-11-29
2025-02-27,GDP Q4 2024,second,https://www.bea.gov/news/2025/gross-domestic-product-4th-quarter-and-year-2024-second-estimate,2026-11-29
2025-03-27,GDP Q4 2024,third,https://www.bea.gov/news/2025/gross-domestic-product-4th-quarter-and-year-2024-third-estimate-gdp-industry-and,2026-11-29
2025-04-30,GDP Q1 2025,advance,https://www.bea.gov/news/2025/gross-domestic-product-1st-quarter-2025-advance-estimate,2026-11-29
2025-05-29,GDP Q1 2025,second,https://www.bea.gov/news/2025/gross-domestic-product-second-estimate-corporate-profits-preliminary-estimate-1st-quarter,2026-11-29
2025-06-26,GDP Q1 2025,third,https://www.bea.gov/news/2025/gross-domestic-product-1st-quarter-2025-third-estimate-gdp-industry-and-corporate-profits,2026-11-29
2025-07-30,GDP Q2 2025,advance,https://www.bea.gov/news/2025/gross-domestic-product-2nd-quarter-2025-advance-estimate,2026-11-29
2025-08-28,GDP Q2 2025,second,https://www.bea.gov/news/2025/gross-domestic-product-2nd-quarter-2025-second-estimate-and-corporate-profits-preliminary,2026-11-29
2025-09-25,GDP Q2 2025,third (with annual update),https://www.bea.gov/news/2025/gross-domestic-product-2nd-quarter-2025-third-estimate-gdp-industry-corporate-profits,2026-11-29
2025-12-23,GDP Q3 2025,initial (replaces advance and second),https://www.bea.gov/news/2025/gross-domestic-product-3rd-quarter-2025-initial-estimate-and-corporate-profits,2026-11-29
2026-01-22,GDP Q3 2025,updated (replaces third),https://www.bea.gov/news/2026/gross-domestic-product-3rd-quarter-2025-updated-estimate-gdp-industry-and-corporate,2026-11-29
2026-02-20,GDP Q4 2025,advance,https://www.bea.gov/news/schedule/full (schedule; JSON agrees; archive not confirmed),2026-11-29
2026-03-13,GDP Q4 2025,second,https://www.bea.gov/news/schedule/full (schedule; JSON agrees; archive not confirmed),2026-11-29
2026-04-09,GDP Q4 2025,third,https://www.bea.gov/news/schedule/full (schedule; JSON agrees; archive not confirmed),2026-11-29
2026-04-30,GDP Q1 2026,advance,https://www.bea.gov/news/schedule/full (schedule; JSON agrees; archive not confirmed),2026-11-29
2026-05-28,GDP Q1 2026,second,https://www.bea.gov/news/schedule/full (schedule; JSON agrees; archive not confirmed),2026-11-29
2026-06-25,GDP Q1 2026,third,https://www.bea.gov/news/schedule/full (schedule; JSON agrees; archive not confirmed),2026-11-29
```
(The CSV's source_url column for 2026 rows holds a note in parentheses; strip it before parsing. Slugs for 2020-2025 are the archive's link targets as returned by the fetch tool, which resolved relative links; a worker should verify each with a plain request before pinning.)

Not in the list, on purpose: 2025-10-30 (listed on the 2025 schedule, never issued). Not read: anything after 2026-07-16 (the schedule page also lists 2026-12-02 and 2026-12-23; not recorded).

Caveat on the extraction: the archive pages were read through a summarising fetch tool, not raw HTML. Dates and titles are as it returned them; the tool's listing is self-consistent (12 a year, monotone dates) but a worker should re-fetch raw HTML or the JSON for a byte-level check.

## Part B. What sizing applies

D rows (vendor/stage2/DECISIONS.md, one-line meanings):
- D-313 (line 332, 2026-10-07; the operator): Combine-side rule; "full port what's left": contracts cut to the whole micros the room above the floor carries, so a stop-out loses only the declared room. Engine: `SizingRule.room_cap` (sizing.py:143-147).
- D-117 (line 132, 2026-09-25): contracts = min(floor(pair risk / (stop x tick value)), headroom cap); the cap is 75 % of the current tier's micro allowance, rounded down.
- D-212 (line 231, 2026-10-01): execution rules for a model card: (1) consistent risk, at least 90 % of trades realise at least 90 % of the state's dollar risk in whole micros; (2) trades resolve (no time stop; at most 2 % reach the flatten).
- D-272 (line 291, 2026-10-04): the stand-aside rule is D-212's consistent risk applied to each trade: a trade is taken in a state only if its whole-micro size under the cap carries enough of the risk (engine form D-301: share and cost-floor ticks).

| # | Rule | `TierSizedDraw.__call__` (vendor/stage2/propedge/campaign/sizing.py) | `modes_rules.size` (extended/modes_rules.py) |
|---|------|------|------|
| 1 | Room to the floor (D-313) | Yes, only where `rule.room_cap` names the account kind: fixed_risk 738-745; tiered 783-791 (floor of room / risk per contract). Room is the engine's `cushion` argument (736). | Yes, always: `room` is a candidate in `n_of` (350), `L` at 345. |
| 2 | Daily loss limit | No. The draw has no DLL term; it sees only `cushion` handed in by the engine (736). Whether the cushion already includes a DLL is the engine's (levers_path / modes_engine `spec.room`, modes_engine.py:134, not read in full). | Yes: `daily_limit` candidate where `st.dll` is set (351-352), and in `L` (345). |
| 3 | Scaling-plan allowance | Yes: `begin_session` reads `allowance_micros(kind, balance)` (533-534; ladder at 214-222); it enters sizing only through the headroom cap (item 4). | Yes: `allowance` candidate, `st.micros`/`st.minis` (349, 358, 361, 365-369). |
| 4 | Headroom (D-117) | Yes: `cap_micros` = floor(headroom_frac 0.75 x allowance) (sizing.py:224-228; default 56), applied in `size_trade` (291-294), called at 766. None under fixed_risk. | No. The allowance is used whole; the 0.75 cap is printed by `headroom_cap` (397-404) and is not applied in `size` (HEADROOM_NOTE 393-395). |
| 5 | D-212 stand-aside | Yes, as the D-272 / D-301 engine form: one test (767-769), only if `rule.stand_aside` is set for the kind (189-196); a miss gives NaN and counts `stood_aside` (772-780). Not a separate D-212 (2) check. | Yes: `share_ok` and `floor_ok` (377-379) against `M.registered_stand_aside()`; reports `stood_aside` (385). Note STAND_ASIDE_NOTE (390-391): the registered share is nil, so only n >= 1 and the cost floor bind. |
| 6 | D-272 stand-aside | Same code as 5 (767-769); it is one rule in the engine. | Same code as 5. |
| 7 | Zero contracts at positive room ends the account (C-1) | No, not in the draw: zero contracts returns NaN, "unsized" (821-823). The draw offers `out_of_room(balance, floor)` (483-488, D-318), true when the room buys no micro at the least stop offered; the caller ends the account (levers_path.py:1033-1036, 1252-1255; test tests/test_design_search_template.py:828). | No. `size` returns n = max(0, ...) (354) and `stood_aside` (385); nothing ends the account. |

Notes:
- `AccountingDraw` (extended/survey_route.py:812-834) wraps the draw and adds no sizing: it classes each call into the tally (`stood_aside`, `unsized`, `no_outcome`) and refuses a non-`TierSizedDraw` (827-828). Lines 90-100 are the module docstring on the pnl channel and `refuse_pnl_reader`; no sizing there.
- I did not find "C-1's end" defined as this exact rule in a document; I took it from the test name at tests/test_design_search_template.py:828 and from D-318's `out_of_room`. survey.py's own "C-1" (29, 142, 1208) is the public-composite scoring path, a different item.
- `size` differs from the draw on item 4 (no 0.75 cap), item 2 (it applies the DLL, the draw does not), and item 1 (it always applies the room; the draw only where `room_cap` is set). A caller that compares the two will see contract counts differ at the same room.
