"""Divide an inclusive page range into balanced study sessions."""

import argparse
import csv
import sys
from collections.abc import Iterator
from datetime import date, timedelta


def reading_plan(first: int, last: int, sessions: int) -> Iterator[tuple[int, int] | None]:
    """Yield inclusive page ranges, with None for spare review sessions."""
    if first < 1 or last < first:
        raise ValueError("page numbers must satisfy 1 <= first <= last")
    if sessions < 1:
        raise ValueError("sessions must be positive")

    base, extra = divmod(last - first + 1, sessions)
    start = first
    for index in range(sessions):
        length = base + (1 if index < extra else 0)
        if length == 0:
            yield None
        else:
            yield start, start + length - 1
            start += length


def session_date(start: date, offset: int, weekdays_only: bool = False) -> date:
    """Map a zero-based session number to a calendar date."""
    if offset < 0:
        raise ValueError("session offset must be nonnegative")
    days = offset
    if weekdays_only:
        weekday = start.weekday()
        # Move a weekend start to Monday, then count weekends crossed.
        if weekday >= 5:
            days += 7 - weekday
            weekday = 0
        days += 2 * ((weekday + offset) // 5)
    if days > (date.max - start).days:
        raise ValueError("schedule exceeds the supported calendar range")
    return start + timedelta(days=days)


def session_count(start: date, through: date, weekdays_only: bool = False) -> int:
    """Count eligible dates in a closed interval without walking every day."""
    days = (through - start).days + 1
    if days <= 0:
        raise ValueError("--through must be on or after --start")
    if not weekdays_only:
        return days

    weeks, remainder = divmod(days, 7)
    count = weeks * 5 + sum(
        (start.weekday() + i) % 7 < 5 for i in range(remainder)
    )
    if not count:
        raise ValueError("the selected dates contain no weekdays")
    return count


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("first", type=int, help="first page to read")
    parser.add_argument("last", type=int, help="last page to read")
    duration = parser.add_mutually_exclusive_group(required=True)
    duration.add_argument("sessions", nargs="?", type=int, help="number of study sessions")
    duration.add_argument("--through", type=date.fromisoformat, metavar="YYYY-MM-DD",
                          help="last allowed date, inclusive (requires --start)")
    parser.add_argument("--start", type=date.fromisoformat, metavar="YYYY-MM-DD",
                        help="date of the first session")
    parser.add_argument("--weekdays-only", action="store_true",
                        help="skip Saturdays and Sundays (requires --start)")
    parser.add_argument("--csv", action="store_true",
                        help="print spreadsheet-ready CSV instead of session labels")
    args = parser.parse_args()
    if args.weekdays_only and args.start is None:
        parser.error("--weekdays-only requires --start")
    try:
        if args.through is not None:
            if args.start is None:
                parser.error("--through requires --start")
            args.sessions = session_count(args.start, args.through, args.weekdays_only)
        if args.start and args.sessions > 0:
            # Validate the final date before printing any part of the plan.
            session_date(args.start, args.sessions - 1, args.weekdays_only)
        plan = reading_plan(args.first, args.last, args.sessions)
        writer = csv.writer(sys.stdout, lineterminator="\n") if args.csv else None
        for number, span in enumerate(plan, 1):
            day = session_date(args.start, number - 1, args.weekdays_only) if args.start else None
            if writer is not None:
                # Wait for the first valid session before emitting a header.
                if number == 1:
                    writer.writerow(("session", "date", "task", "first_page", "last_page", "pages"))
                if span is None:
                    writer.writerow((number, day, "review", None, None, 0))
                else:
                    first, last = span
                    writer.writerow((number, day, "read", first, last, last - first + 1))
                continue

            if span is None:
                task = "review"
            elif span[0] == span[1]:
                task = f"page {span[0]}"
            else:
                task = f"pages {span[0]}-{span[1]}"
            label = f"Session {number}"
            if day is not None:
                label += f" ({day})"
            print(f"{label}: {task}")
    except ValueError as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
