import unittest

from reading_plan import reading_plan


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
