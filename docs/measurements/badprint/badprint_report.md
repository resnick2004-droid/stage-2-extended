# Bad-print scan, NQ 1-minute bars, search years 2020-01-02 to 2023-12-29

Diagnostic only: counts and characterises, removes and proposes nothing (Stage 2 policy: large jumps are kept).

## Rule as declared
The rule is the docstring of `badprint_scan.py`, written before the first run and unchanged. In short: a bar is
"contiguous" if it is in the same trading day and exactly 60 s after the previous bar, so no overnight or roll gap is ever
compared. The median true range (MTR) is the median of the previous 30 contiguous bars' true ranges, floored at one tick.
A spike is a wick beyond the bar's open, close and previous close of more than K x MTR (K = 10, 20) where the next bar's
close is back within 2 x MTR of the pre-spike close. An isolated gap is a close-to-close move over K x MTR that reverts
the same way. Also counted: price <= 0, high < low, open or close outside [low, high], duplicate or non-increasing timestamps.

## Files
- `badprint_counts.csv`: year, rule, K, flagged, share_of_bars, flagged in 08:30-15:10 CT, median and max ticks (also the integrity counts).
- `badprint_flagged.csv`: date_CT, minute_CT, rule, K, ticks. No prices. Kept in the lead folder only, not committed (the licence check refuses a minute beside a tick size).
- `badprint_log.txt`: the run log with peak memory (0.71 GB working set; read from the log).

## Answers (from the CSVs)
1. Rare enough to matter at a handful of trades? Yes: five spike bars at K=10 in four years over 1.41M bars, none at K=20, one reverting
   gap, and none of them inside 08:30-15:10 CT (`flagged_in_0830_1510CT` is 0 on every row). Under this rule none could have touched a session bracket.
2. Cluster on high-volatility days? Barely. `badprint_flagged.csv` has 6 rows. One spike (16 ticks) and none other in 2020; its date,
   2020-03-08 22:50 CT, is the Sunday evening of the March 2020 crash week, and the one gap is 2020-02-12 17:55 CT, a session-open minute.
   Three of the four 2023 spikes are at 07:30 CT on 2023-01-12, 2023-03-14 and 2023-12-12, which are US CPI release mornings (08:30 ET);
   these look like genuine release wicks that reverted, not bad prints, and they sit before the 08:30 CT session start and in the BLS 08:30 days the constraints exclude. The fourth is 2023-01-17 20:44 CT (86 ticks, overnight).
   Nothing clusters in 2021-2022.
Caveat: the rule needs 31 contiguous bars, so a wick in the first 30 minutes of a session or after a missing minute is not tested, and a wick that does not revert next bar is not counted.
