"""Summarize a local log containing one study date per line."""

import argparse
from datetime import date
from pathlib import Path
from typing import Iterable, Iterator, NamedTuple


class Summary(NamedTuple):
    days: int
    current: int
    longest: int


def parse_date(value: str) -> date:
    day = date.fromisoformat(value)
    if day.isoformat() != value:
        raise ValueError("Expected YYYY-MM-DD")
    return day


def read_days(lines: Iterable[str], as_of: date, since: date | None) -> list[date]:
    """Return sorted, distinct dates within the requested interval."""
    if since is not None and since > as_of:
        raise ValueError("--since must be on or before --as-of")
    days = set()
    for number, line in enumerate(lines, 1):
        value = line.strip()
        if not value:
            continue
        try:
            day = parse_date(value)
        except ValueError as exc:
            raise ValueError(f"Line {number}: expected a valid YYYY-MM-DD date") from exc
        if day <= as_of and (since is None or day >= since):
            days.add(day)

    return sorted(days)


def missing_ranges(days: list[date], since: date, as_of: date) -> Iterator[str]:
    """Group dates absent from a sorted, filtered log without expanding gaps."""
    # Integer ordinals allow a cursor just beyond date.max.
    cursor = since.toordinal()
    for day in days:
        stop = day.toordinal()
        if cursor < stop:
            yield format_range(cursor, stop - 1)
        cursor = stop + 1
    if cursor <= as_of.toordinal():
        yield format_range(cursor, as_of.toordinal())


def format_range(first: int, last: int) -> str:
    start = date.fromordinal(first).isoformat()
    if first == last:
        return start
    return f"{start} to {date.fromordinal(last).isoformat()}"


def weekly_counts(days: list[date], since: date, as_of: date) -> Iterator[tuple[str, int, int]]:
    """Group sorted, unique dates from read_days into clipped Monday-Sunday weeks."""
    first = since.toordinal()
    end = as_of.toordinal()
    index = 0
    while first <= end:
        last = min(first + 6 - date.fromordinal(first).weekday(), end)
        start_index = index
        while index < len(days) and days[index].toordinal() <= last:
            index += 1
        yield format_range(first, last), index - start_index, last - first + 1
        first = last + 1


def summarize(lines: Iterable[str], as_of: date, *, since: date | None = None) -> Summary:
    """Count streaks within the inclusive reporting period."""
    return count_streaks(read_days(lines, as_of, since), as_of)


def count_streaks(days: list[date], as_of: date) -> Summary:
    """Compute streaks from sorted, distinct study dates."""
    previous = None
    run = longest = 0
    for day in days:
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
    parser.add_argument("--since", type=parse_date,
                        help="count only dates on or after YYYY-MM-DD")
    parser.add_argument("--show-gaps", action="store_true",
                        help="list unlogged dates in the period (requires --since)")
    parser.add_argument("--weekly", action="store_true",
                        help="show logged days per calendar week (requires --since)")
    args = parser.parse_args()
    if args.weekly and args.since is None:
        parser.error("--weekly requires --since")
    if args.show_gaps and args.since is None:
        parser.error("--show-gaps requires --since")
    try:
        with args.log.open(encoding="utf-8-sig") as stream:
            days = read_days(stream, args.as_of, args.since)
            result = count_streaks(days, args.as_of)
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
    print(f"Study days: {result.days}")
    print(f"Current streak: {result.current}")
    print(f"Longest streak: {result.longest}")
    if args.weekly:
        for period, logged, total in weekly_counts(days, args.since, args.as_of):
            print(f"{period}: {logged}/{total} days logged")
    if args.show_gaps:
        gaps = ", ".join(missing_ranges(days, args.since, args.as_of))
        print(f"Unlogged dates: {gaps or 'none'}")


if __name__ == "__main__":
    main()
