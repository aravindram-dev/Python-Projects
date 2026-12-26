import unittest

from datetime import date, timedelta

from reading_plan import reading_plan, session_date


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
