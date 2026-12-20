# Python Projects

Small command-line tools for everyday tasks. Each project includes examples and automated tests using the Python standard library.

## Project index

- [Study streak calculator](study_streak.py) · [Date range reports](#date-range-reports) · [Example log](example.txt) · [Tests](test_study_streak.py)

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

## Development

Use Python 3.10 or newer. Run the tests from the repository root with `python -m unittest discover -v`.

Code, documentation and tests are created with AI assistance. Example data is fictional and does not represent personal progress.
