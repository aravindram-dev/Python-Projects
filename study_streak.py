"""Summarize a local log containing one study date per line."""

import argparse
from datetime import date
from pathlib import Path
from typing import Iterable, NamedTuple


class Summary(NamedTuple):
    days: int
    current: int
    longest: int


def parse_date(value: str) -> date:
    day = date.fromisoformat(value)
    if day.isoformat() != value:
        raise ValueError("Expected YYYY-MM-DD")
    return day


def summarize(lines: Iterable[str], as_of: date) -> Summary:
    """Count a streak as current if it reaches today or yesterday."""
    days = set()
    for number, line in enumerate(lines, 1):
        value = line.strip()
        if not value:
            continue
        try:
            day = parse_date(value)
        except ValueError as exc:
            raise ValueError(f"Line {number}: expected a valid YYYY-MM-DD date") from exc
        if day <= as_of:
            days.add(day)

    previous = None
    run = longest = 0
    for day in sorted(days):
        consecutive = previous is not None and (day - previous).days == 1
        run = run + 1 if consecutive else 1
        longest = max(longest, run)
        previous = day

    current = run if previous and (as_of - previous).days <= 1 else 0
    return Summary(len(days), current, longest)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("log", type=Path, help="UTF-8 text file of YYYY-MM-DD dates")
    parser.add_argument("--as-of", type=parse_date, default=date.today(),
                        help="report through YYYY-MM-DD (default: local today)")
    args = parser.parse_args()
    try:
        with args.log.open(encoding="utf-8-sig") as stream:
            result = summarize(stream, args.as_of)
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
    print(f"Study days: {result.days}")
    print(f"Current streak: {result.current}")
    print(f"Longest streak: {result.longest}")


if __name__ == "__main__":
    main()
