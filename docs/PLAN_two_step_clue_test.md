# Plan: clues for speed and for trend or chop, tested in two steps (2026-12-30)

**Status: approved by the operator on 2026-12-30 (E-493). First the calibration run; Step A only if it matches.** Base: the approved
Lucid design D17, brackets and sizes fixed. The two-hour fast design is a reference only. Nothing later than 2023 is read.

## 1. What is tested on the approved design
A clue decides only whose turn it is, or whether the big funded trade waits. It never changes a bracket.

| # | Kind | Rule | Stand |
|---|---|---|---|
| 1 | Speed | **Leave room:** the big trade goes only when the accounts still waiting would keep time for their turn, by the time left and the day's pace | new |
| 2 | Speed | **Slow day, big waits:** the market has moved less than usual at this hour, so the fast accounts go first | round 1's plain form did next to nothing; again only with the time left built in |
| 3 | Speed | **Fast day, big goes now** | round 1: not better than luck |
| 4 | Trend or chop | **Straight or choppy:** straight, the big trade first; choppy, the fast accounts first. The opposite rule runs beside it | round 1: not better than luck; the research expects little |
| 5 | Trend or chop | **Trend day:** a large move since the open, on the side the night pointed to, so the big trade first | new; the clue of round 5 used for the turn, not the side |

Not repeated: the big trade always last, or by a fixed hour (E-485, E-489). Each rule must beat the approved order, a
random order, and the same rule fed another day's clue. Built on 2020 and 2021; at most three frozen finalists get one
check on 2022 and 2023.

**Changed the same evening (E-494):** the older bars were bought on free Databento credit, so Step A runs on this PC, with gold, crude oil and the Russell beside; the part on QuantConnect below is not used.

## 2. Step A on QuantConnect (free plan)
- **Where:** everything runs on their site. No price leaves it, by download, log, chart or copy.
- **What comes out:** only the summary of our own backtests (trades, share won, share done within two hours, for each block
  of years). Their terms allow a backtest's own summary; a table for each day is a grey area and is not taken out.
- **By hand:** the free plan lists no API access, so the operator pastes a file, presses run and sends the summary back.
- **Brackets:** the stop and target as a share of the price, fixed once from the middle of 2020-2023. Quiet years take
  longer to reach them, so a second reading, as a share of a usual day's range, stands beside. It is a ruler for research;
  live brackets stay fixed.
- **Years:** the proof is May 2009 to 2019, which the clues were not chosen on. 2020-2023 stands beside it. ES must point
  the same way; it moves with NQ, so it is no second proof.
- **Safety:** the code stops itself on any date after 2023-12-31. A user reports that the site once ran other dates than set.
- **First job:** one small run that shows the overnight hours are there and that a known clue gives on 2020-2021 what our
  own test gave. If it does not, Step A stops there.
- **What goes in:** the clue behind each rule above, and the one direction lead of round 5. The bar is written before the
  first run. If the pipe works, the 86 strategies of round 5 are the next batch.
- Only what holds goes on to the Lucid test (Step B).

## 3. The paper log
One sheet, one line a day, no orders. At 10:00 New York the operator types a few prices; the sheet says what each lead
says and what happened first, target or stop, and after how many minutes. Leads: "night and day agree" (side) and "leave
room" or "slow day" (turn). Rules frozen before the first line. One year is too short to prove a small edge: the log shows
whether a lead has stopped working, and whether it can be done by hand.
