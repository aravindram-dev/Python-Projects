# Python Projects

Small command-line tools for everyday tasks. Each project includes examples and automated tests using the Python standard library.

## Project index

- [Study streak calculator](study_streak.py) · [Date range reports](#date-range-reports) · [Find gaps](#find-gaps) · [Weekly reports](#weekly-reports) · [Example log](example.txt) · [Tests](test_study_streak.py)
- [Reading planner](reading_plan.py) · [Example](#reading-planner) · [Dated sessions](#dated-sessions) · [Plan by deadline](#plan-by-deadline) · [CSV export](#csv-export) · [Tests](test_reading_plan.py)
- [Focus planner](focus_plan.py) · [Example](#focus-planner) · [Clock times](#clock-times) · [Finish by a deadline](#finish-by-a-deadline) · [Study goals](#study-goals) · [Tests](test_focus_plan.py)

## Focus planner

Have 45 minutes before class? Print a study plan with up to 20 minutes of focus per block and three minutes between blocks.

```sh
python focus_plan.py 45 --focus 20 --break 3
```

```text
0-20 min  Study
20-23 min  Break
23-43 min  Study
40 min study, 3 min breaks, 2 min spare
```

The numbers are minutes from the start. The planner leaves two minutes spare because a full break and another minute of study would take four minutes. It prints a schedule without starting a timer.

Try `python focus_plan.py 70` for the defaults of 25 minutes of study and five minutes of rest. The last study block shrinks to ten minutes. Use positive whole minutes for available time and focus. Set `--break 0` for back-to-back blocks.

### Clock times

Use `--start HH:MM` to see when to take each break. Enter a 24-hour time with two digits for both the hour and minute.

```sh
python focus_plan.py 40 --start 23:33
```

```text
23:33 to 23:58  Study
23:58 to 00:03 (+1d)  Break
00:03 (+1d) to 00:13 (+1d)  Study
35 min study, 5 min breaks, 0 min spare
```

Here the break crosses midnight. The marker `(+1d)` means the next day relative to the start. The planner assumes 24-hour days and leaves the study and break durations unchanged. Omit `--start` for elapsed minutes.

### Finish by a deadline

If class starts at 09:00, give the planner the start and end times directly.

```sh
python focus_plan.py --start 08:15 --until 09:00
```

This gives you 25 minutes of study, a five-minute break and another 15 minutes of study. If only a break would fit at the end, those minutes stay spare.

Use `--until` with `--start` in place of a duration or `--goal`. An earlier end time means the next day, so 23:45 to 00:15 gives 30 minutes. Equal times are rejected because the intended duration is ambiguous.

### Study goals

To get a full hour of study starting at 18:00, use `--goal 60` in place of the total time budget.

```sh
python focus_plan.py --goal 60 --start 18:00
```

```text
Time needed: 70 min
18:00 to 18:25  Study
18:25 to 18:30  Break
18:30 to 18:55  Study
18:55 to 19:00  Break
19:00 to 19:10  Study
60 min study, 10 min breaks, 0 min spare
```

Use a positive whole number for the goal. You can still customize `--focus` and `--break`. Only breaks between study blocks count. For example, a 50-minute goal with the defaults takes 55 minutes because the second block ends exactly at the goal.

## Reading planner

Split an inclusive page range across a fixed number of study sessions. For example, to cover pages 41 through 57 in four sessions, run this from the repository root.

```sh
python reading_plan.py 41 57 4
```

```text
Session 1: pages 41-45
Session 2: pages 46-49
Session 3: pages 50-53
Session 4: pages 54-57
```

There are 17 pages because both endpoints count. Dividing 17 by 4 gives four pages per session and one extra page for the first session. The planner spreads any extra pages across the earliest sessions, so workloads differ by at most one page.

Use positive integers and put the lower page first. If there are more sessions than pages, the remaining sessions are reserved for review.

### Dated sessions

Add `--start YYYY-MM-DD` for one session per calendar day. Add `--weekdays-only` to skip Saturdays and Sundays. A weekend start moves to Monday. Public holidays count as ordinary weekdays when they fall on Monday through Friday.

```sh
python reading_plan.py 41 57 4 --start 2026-12-31 --weekdays-only
```

```text
Session 1 (2026-12-31): pages 41-45
Session 2 (2027-01-01): pages 46-49
Session 3 (2027-01-04): pages 50-53
Session 4 (2027-01-05): pages 54-57
```

The dates apply to review sessions too. The command prints a plan locally and leaves your calendar unchanged.

### Plan by deadline

If you know the deadline, replace the session count with `--through` and supply `--start`. For example, nine pages from Friday through Tuesday fit into three weekday sessions.

```sh
python reading_plan.py 41 49 --start 2027-01-01 --through 2027-01-05 --weekdays-only
```

```text
Session 1 (2027-01-01): pages 41-43
Session 2 (2027-01-04): pages 44-46
Session 3 (2027-01-05): pages 47-49
```

Both endpoints count. With `--weekdays-only`, a weekend deadline ends the plan on the preceding Friday. A weekend-only range gives an error. Omit the flag to use every calendar day.

### CSV export

Add `--csv` to print one row per session. To open a plan in a spreadsheet, redirect the output to a new filename. The shell replaces an existing file at that path.

```sh
python reading_plan.py 41 45 --start 2027-01-01 --through 2027-01-05 --weekdays-only --csv > plan.csv
```

```csv
session,date,task,first_page,last_page,pages
1,2027-01-01,read,41,42,2
2,2027-01-04,read,43,44,2
3,2027-01-05,read,45,45,1
```

Sum the `pages` column to check the workload. Here the total is five pages. Review sessions have blank page bounds and contribute zero pages. Without `--start`, the date column stays blank.

## Study streak calculator

Run this example from the repository root.

```sh
python study_streak.py example.txt --as-of 2026-12-19
```

```text
Study days: 5
Current streak: 2
Longest streak: 3
```

The example skips December 17. The second entry for December 18 counts only once.

For your own report, put one date per line in a local UTF-8 file using YYYY-MM-DD. Run `python study_streak.py my-log.txt` to use today's local date. Keep personal logs outside the repository.

Blank lines and dates after the reporting date are ignored. Dates may appear in any order. A streak ending yesterday stays active while you still have today to study. Missing a full day resets the current streak and preserves the longest one.

The calculator uses a set to remove duplicates and sorts the unique dates before counting adjacent days. For n lines and k unique eligible dates, it takes O(n + k log k) time and O(k) extra space.

### Date range reports

To track a challenge without editing your log, set its first day with `--since`.

```sh
python study_streak.py example.txt --since 2026-12-16 --as-of 2026-12-19
```

This counts December 16, 18 and 19. Both the current and longest streak are two days. The earlier entries on December 14 and 15 no longer extend the first streak.

Both endpoints count. Omit `--since` to include all previous dates, or omit `--as-of` to end today. The start must be on or before the end. Every nonblank line still needs a valid date.

### Find gaps

To see which dates are missing from a study challenge, set its start date and add `--show-gaps`.

```sh
python study_streak.py example.txt --since 2026-12-14 --as-of 2026-12-21 --show-gaps
```

The last line reads `Unlogged dates: 2026-12-17, 2026-12-20 to 2026-12-21`.

The report includes both endpoints and groups consecutive gaps. It prints `none` for a complete log. The start date is required so an empty log still has a defined reporting period. An unlogged date simply means the file has no entry for that day. Today can appear here while yesterday's streak is still active.

### Weekly reports

Use `--weekly` with `--since` to compare logged days across calendar weeks. Run this example to see a report that starts on Wednesday and ends the following Monday.

```sh
python study_streak.py example.txt --since 2026-12-16 --as-of 2026-12-21 --weekly
```

The final two lines show how many days have entries within each part of the report.

```text
2026-12-16 to 2026-12-20: 3/5 days logged
2026-12-21: 0/1 days logged
```

Weeks run from Monday to Sunday. The first and last rows count only dates inside the requested range. Duplicate entries count once, and weeks with no entries still appear. Add `--show-gaps` to list the unlogged dates too.

## Development

Use Python 3.10 or newer. Run the tests from the repository root with `python -m unittest discover -v`.

Code, documentation and tests are created with AI assistance. Example data is fictional and does not represent personal progress.
