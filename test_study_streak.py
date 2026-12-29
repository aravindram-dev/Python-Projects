import unittest
from contextlib import redirect_stderr, redirect_stdout
from datetime import date
from io import StringIO
from pathlib import Path
from unittest.mock import patch

from study_streak import Summary, main, missing_ranges, read_days, summarize, weekly_counts


class WeeklyTests(unittest.TestCase):
    def test_partial_weeks_and_empty_middle_week(self):
        start, end = date(2026, 12, 26), date(2027, 1, 5)
        days = read_days(["2027-01-05", "2026-12-26", "2026-12-26", "2027-01-06"],
                         end, start)
        self.assertEqual(list(weekly_counts(days, start, end)), [
            ("2026-12-26 to 2026-12-27", 1, 2),
            ("2026-12-28 to 2027-01-03", 0, 7),
            ("2027-01-04 to 2027-01-05", 1, 2),
        ])

    def test_calendar_boundaries(self):
        for day in (date.min, date(2024, 2, 29), date.max):
            self.assertEqual(list(weekly_counts([day], day, day)), [(str(day), 1, 1)])

    def test_empty_log_on_sunday_and_monday(self):
        self.assertEqual(list(weekly_counts([], date(2026, 12, 20), date(2026, 12, 21))),
                         [("2026-12-20", 0, 1), ("2026-12-21", 0, 1)])

    def test_weekly_and_gaps_together(self):
        log = Path(__file__).with_name("example.txt")
        args = ["study_streak.py", str(log), "--since", "2026-12-16",
                "--as-of", "2026-12-21", "--weekly", "--show-gaps"]
        with patch("sys.argv", args), redirect_stdout(StringIO()) as output:
            main()
        self.assertEqual(output.getvalue().splitlines()[-3:], [
            "2026-12-16 to 2026-12-20: 3/5 days logged",
            "2026-12-21: 0/1 days logged",
            "Unlogged dates: 2026-12-17, 2026-12-20 to 2026-12-21",
        ])

    def test_weekly_requires_start(self):
        with patch("sys.argv", ["study_streak.py", "example.txt", "--weekly"]), \
                redirect_stderr(StringIO()) as error:
            with self.assertRaises(SystemExit):
                main()
        self.assertIn("--weekly requires --since", error.getvalue())


class GapTests(unittest.TestCase):
    def test_edges_and_interior(self):
        start, end = date(2026, 1, 1), date(2026, 1, 7)
        log = ["2026-01-05", "2026-01-02", "2026-01-02", "2026-01-08"]
        days = read_days(log, end, start)
        self.assertEqual(list(missing_ranges(days, start, end)), [
            "2026-01-01", "2026-01-03 to 2026-01-04", "2026-01-06 to 2026-01-07"
        ])

    def test_empty_log_one_range(self):
        self.assertEqual(list(missing_ranges([], date.min, date.max)),
                         ["0001-01-01 to 9999-12-31"])

    def test_complete_at_max_date(self):
        self.assertEqual(list(missing_ranges([date.max], date.max, date.max)), [])

    def test_leap_day(self):
        days = [date(2024, 2, 28), date(2024, 3, 1)]
        self.assertEqual(list(missing_ranges(days, *days)), ["2024-02-29"])


class StreakTests(unittest.TestCase):
    def test_empty(self):
        self.assertEqual(summarize(["", "  "], date.today()), Summary(0, 0, 0))

    def test_unsorted_duplicates_and_future(self):
        log = ["2026-01-02", "2026-01-01", " 2026-01-01 ", "2026-01-03"]
        self.assertEqual(summarize(log, date(2026, 1, 2)), Summary(2, 2, 2))

    def test_yesterday_still_counts(self):
        self.assertEqual(summarize(["2025-12-31"], date(2026, 1, 1)), Summary(1, 1, 1))

    def test_missed_day_breaks_streak(self):
        self.assertEqual(summarize(["2025-12-31"], date(2026, 1, 2)), Summary(1, 0, 1))

    def test_leap_day_and_restart(self):
        log = ["2024-02-28", "2024-02-29", "2024-03-01", "2024-03-04"]
        self.assertEqual(summarize(log, date(2024, 3, 4)), Summary(4, 1, 3))

    def test_period_clips_streak_at_both_ends(self):
        log = ["2026-01-03", "2025-12-31", "2026-01-01", "2026-01-02"]
        result = summarize(log, date(2026, 1, 2), since=date(2026, 1, 1))
        self.assertEqual(result, Summary(2, 2, 2))

    def test_single_day_with_duplicates(self):
        day = date(2024, 2, 29)
        result = summarize(["2024-02-29"] * 2, day, since=day)
        self.assertEqual(result, Summary(1, 1, 1))

    def test_yesterday_outside_period(self):
        day = date(2026, 1, 1)
        self.assertEqual(summarize(["2025-12-31"], day, since=day), Summary(0, 0, 0))

    def test_reversed_period(self):
        with self.assertRaisesRegex(ValueError, "--since"):
            summarize([], date(2026, 1, 1), since=date(2026, 1, 2))

    def test_invalid_input_reports_line(self):
        for value in ["2025-02-29", "20260101", "hello"]:
            with self.subTest(value=value), self.assertRaisesRegex(ValueError, "Line 2"):
                summarize(["", value], date(2026, 1, 1))


if __name__ == "__main__":
    unittest.main()
