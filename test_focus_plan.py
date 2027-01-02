import unittest
from contextlib import redirect_stderr, redirect_stdout
from io import StringIO
from unittest.mock import patch

from focus_plan import Block, clock_label, main, parse_start, plan, required_minutes


class DeadlineTests(unittest.TestCase):
    def test_deadline_leaves_spare_time(self):
        args = ["focus_plan.py", "--start", "00:00", "--until", "00:30"]
        with patch("sys.argv", args), redirect_stdout(StringIO()) as output:
            main()
        self.assertEqual(output.getvalue().splitlines(), [
            "00:00 to 00:25  Study",
            "25 min study, 0 min breaks, 5 min spare",
        ])

    def test_midnight_deadline_with_custom_blocks(self):
        args = ["focus_plan.py", "--start", "23:33", "--until", "00:00",
                "--focus", "15", "--break", "2"]
        with patch("sys.argv", args), redirect_stdout(StringIO()) as output:
            main()
        self.assertEqual(output.getvalue().splitlines(), [
            "23:33 to 23:48  Study",
            "23:48 to 23:50  Break",
            "23:50 to 00:00 (+1d)  Study",
            "25 min study, 2 min breaks, 0 min spare",
        ])

    def test_invalid_windows_print_no_plan(self):
        for extra in ([], ["--start", "09:00"], ["--start", "08:00", "30"],
                      ["--start", "08:00", "--goal", "30"]):
            args = ["focus_plan.py", "--until", "09:00", *extra]
            with self.subTest(args=args), patch("sys.argv", args):
                with redirect_stdout(StringIO()) as out, redirect_stderr(StringIO()):
                    with self.assertRaises(SystemExit) as error:
                        main()
                self.assertEqual(error.exception.code, 2)
                self.assertEqual(out.getvalue(), "")


class StudyGoalTests(unittest.TestCase):
    def test_break_boundaries(self):
        self.assertEqual(required_minutes(25), 25)
        self.assertEqual(required_minutes(26), 31)
        self.assertEqual(required_minutes(50), 55)
        self.assertEqual(required_minutes(51), 61)

    def test_exact_goal_and_minimum_duration(self):
        for goal in range(1, 101):
            for focus in (1, 15, 25):
                for rest in (0, 5, 20):
                    minutes = required_minutes(goal, focus, rest)
                    for budget in (minutes, minutes - 1):
                        if budget == 0:
                            continue
                        study = sum(b.stop - b.start for b in plan(budget, focus, rest)
                                    if b.kind == "Study")
                        self.assertEqual(study, goal if budget == minutes else goal - 1)

    def test_goal_with_clock(self):
        args = ["focus_plan.py", "--goal", "60", "--start", "18:00"]
        with patch("sys.argv", args), redirect_stdout(StringIO()) as output:
            main()
        self.assertEqual(output.getvalue().splitlines(), [
            "Time needed: 70 min",
            "18:00 to 18:25  Study",
            "18:25 to 18:30  Break",
            "18:30 to 18:55  Study",
            "18:55 to 19:00  Break",
            "19:00 to 19:10  Study",
            "60 min study, 10 min breaks, 0 min spare",
        ])

    def test_invalid_goal_cli(self):
        for options in ("", "60 --goal 40", "--goal 0", "--goal -1",
                        "--goal 30 --focus 0", "--goal 30 --break -1"):
            with patch("sys.argv", ["focus_plan.py", *options.split()]), redirect_stderr(StringIO()):
                with redirect_stdout(StringIO()) as output, self.assertRaises(SystemExit) as error:
                    main()
                self.assertEqual(error.exception.code, 2)
                self.assertEqual(output.getvalue(), "")


class ClockTests(unittest.TestCase):
    def test_all_minutes_round_trip(self):
        for minute in range(24 * 60):
            self.assertEqual(parse_start(clock_label(minute)), minute)

    def test_multiple_days(self):
        self.assertEqual(clock_label(2 * 1440 + 65), "01:05 (+2d)")

    def test_midnight_start_is_not_an_omitted_start(self):
        args = ["focus_plan.py", "5", "--start", "00:00"]
        with patch("sys.argv", args), redirect_stdout(StringIO()) as output:
            main()
        self.assertEqual(output.getvalue().splitlines()[0], "00:00 to 00:05  Study")

    def test_break_across_midnight(self):
        args = ["focus_plan.py", "40", "--start", "23:33"]
        with patch("sys.argv", args), redirect_stdout(StringIO()) as output:
            main()
        self.assertEqual(output.getvalue().splitlines(), [
            "23:33 to 23:58  Study",
            "23:58 to 00:03 (+1d)  Break",
            "00:03 (+1d) to 00:13 (+1d)  Study",
            "35 min study, 5 min breaks, 0 min spare",
        ])

    def test_invalid_clock_values(self):
        for value in ("24:00", "12:60", "8:30", "09:5", "12:00:00", "noon"):
            args = ["focus_plan.py", "45", "--start", value]
            with patch("sys.argv", args), redirect_stderr(StringIO()) as error:
                with redirect_stdout(StringIO()) as output, self.assertRaises(SystemExit) as exc:
                    main()
                self.assertEqual(exc.exception.code, 2)
                self.assertEqual(output.getvalue(), "")
                self.assertIn("use HH:MM", error.getvalue())


class FocusPlanTests(unittest.TestCase):
    def test_short_session(self):
        self.assertEqual(list(plan(8)), [Block("Study", 0, 8)])

    def test_break_requires_time_for_more_study(self):
        for minutes in (25, 26, 30):
            self.assertEqual(list(plan(minutes)), [Block("Study", 0, 25)])
        self.assertEqual(list(plan(31)), [
            Block("Study", 0, 25), Block("Break", 25, 30), Block("Study", 30, 31)
        ])

    def test_zero_break(self):
        self.assertEqual(list(plan(10, 6, 0)), [
            Block("Study", 0, 6), Block("Study", 6, 10)
        ])

    def test_time_accounting(self):
        for minutes in range(1, 101):
            for focus in (1, 7, 25):
                for rest in (0, 5, 12):
                    blocks = list(plan(minutes, focus, rest))
                    self.assertEqual(blocks[0].start, 0)
                    self.assertEqual(blocks[-1].kind, "Study")
                    self.assertLessEqual(blocks[-1].stop, minutes)
                    self.assertLessEqual(minutes - blocks[-1].stop, rest)
                    for left, right in zip(blocks, blocks[1:]):
                        self.assertEqual(left.stop, right.start)
                        if rest:
                            self.assertNotEqual(left.kind, right.kind)
                    for block in blocks:
                        duration = block.stop - block.start
                        self.assertGreater(duration, 0)
                        if block.kind == "Break":
                            self.assertEqual(duration, rest)
                        else:
                            self.assertLessEqual(duration, focus)

    def test_custom_cli(self):
        args = ["focus_plan.py", "45", "--focus", "20", "--break", "3"]
        with patch("sys.argv", args), redirect_stdout(StringIO()) as output:
            main()
        self.assertEqual(output.getvalue().splitlines(), [
            "0-20 min  Study", "20-23 min  Break", "23-43 min  Study",
            "40 min study, 3 min breaks, 2 min spare",
        ])

    def test_invalid_cli_prints_no_plan(self):
        for args in (["0"], ["10", "--focus", "0"], ["10", "--break", "-1"]):
            with patch("sys.argv", ["focus_plan.py", *args]), redirect_stderr(StringIO()):
                with redirect_stdout(StringIO()) as output, self.assertRaises(SystemExit) as err:
                    main()
                self.assertEqual(err.exception.code, 2)
                self.assertEqual(output.getvalue(), "")


if __name__ == "__main__":
    unittest.main()
