import unittest
from datetime import date

from study_streak import Summary, summarize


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
