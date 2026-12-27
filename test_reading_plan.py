import unittest
from contextlib import redirect_stderr, redirect_stdout
from io import StringIO
from unittest.mock import patch

from datetime import date, timedelta

from reading_plan import main, reading_plan, session_count, session_date


class DeadlineTests(unittest.TestCase):
    def test_weekday_count_matches_calendar(self):
        for day in range(23, 30):
            start = date(2024, 2, day)
            count = 0
            for offset in range(35):
                end = start + timedelta(days=offset)
                count += end.weekday() < 5
                if count:
                    self.assertEqual(session_count(start, end, True), count)
                else:
                    with self.assertRaises(ValueError):
                        session_count(start, end, True)

    def test_inclusive_dates(self):
        self.assertEqual(session_count(date.max, date.max), 1)
        self.assertEqual(session_count(date(2024, 2, 28), date(2024, 3, 1)), 3)

    def test_deadline_output(self):
        args = "reading_plan.py 41 49 --start 2027-01-01 --through 2027-01-05 --weekdays-only"
        with patch("sys.argv", args.split()), redirect_stdout(StringIO()) as output:
            main()
        self.assertEqual(output.getvalue().splitlines(), [
            "Session 1 (2027-01-01): pages 41-43",
            "Session 2 (2027-01-04): pages 44-46",
            "Session 3 (2027-01-05): pages 47-49",
        ])

    def test_invalid_options_print_no_plan(self):
        for options in [
            "--through 2027-01-05",
            "3 --start 2027-01-01 --through 2027-01-05",
            "--start 2027-01-05 --through 2027-01-01",
            "--start 2027-01-02 --through 2027-01-03 --weekdays-only",
            "--start 2027-01-01",
        ]:
            with self.subTest(options=options), patch(
                "sys.argv", ["reading_plan.py", "41", "49", *options.split()]
            ), redirect_stdout(StringIO()) as output, redirect_stderr(StringIO()):
                with self.assertRaises(SystemExit) as error:
                    main()
                self.assertEqual(error.exception.code, 2)
                self.assertEqual(output.getvalue(), "")


class SessionDateTests(unittest.TestCase):
    def test_daily_includes_leap_day(self):
        self.assertEqual(session_date(date(2024, 2, 28), 1), date(2024, 2, 29))

    def test_friday_to_monday(self):
        self.assertEqual(session_date(date(2026, 12, 25), 1, True), date(2026, 12, 28))

    def test_weekend_rolls_forward(self):
        for day in (26, 27):
            self.assertEqual(session_date(date(2026, 12, day), 0, True), date(2026, 12, 28))

    def test_against_daily_walk(self):
        for day in range(21, 28):
            start = date(2026, 12, day)
            expected = start
            for offset in range(100):
                while expected.weekday() >= 5:
                    expected += timedelta(days=1)
                self.assertEqual(session_date(start, offset, True), expected)
                expected += timedelta(days=1)

    def test_calendar_limits(self):
        self.assertEqual(session_date(date.max, 0), date.max)
        for offset in (-1, 1, 10**20):
            with self.assertRaises(ValueError):
                session_date(date.max, offset)


class ReadingPlanTests(unittest.TestCase):
    def test_example(self):
        self.assertEqual(list(reading_plan(41, 57, 4)),
                         [(41, 45), (46, 49), (50, 53), (54, 57)])

    def test_spare_sessions(self):
        self.assertEqual(list(reading_plan(7, 8, 4)), [(7, 7), (8, 8), None, None])

    def test_single_page(self):
        self.assertEqual(list(reading_plan(9, 9, 1)), [(9, 9)])

    def test_invalid_input(self):
        for args in [(0, 3, 1), (4, 3, 1), (1, 3, 0), (2, 4, -1)]:
            with self.subTest(args=args), self.assertRaises(ValueError):
                list(reading_plan(*args))

    def test_coverage_and_balance(self):
        for pages in range(1, 51):
            for sessions in range(1, 21):
                plan = list(reading_plan(11, 10 + pages, sessions))
                self.assertEqual(len(plan), sessions)
                covered = []
                sizes = []
                for span in plan:
                    batch = range(span[0], span[1] + 1) if span else range(0)
                    covered.extend(batch)
                    sizes.append(len(batch))
                self.assertEqual(covered, list(range(11, 11 + pages)))
                self.assertLessEqual(max(sizes) - min(sizes), 1)
                self.assertEqual(sizes, sorted(sizes, reverse=True))


if __name__ == "__main__":
    unittest.main()
