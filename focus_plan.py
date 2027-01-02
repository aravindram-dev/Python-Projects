"""Plan study blocks and breaks within a fixed number of minutes."""

import argparse
import re
from collections.abc import Iterator
from typing import NamedTuple


class Block(NamedTuple):
    kind: str
    start: int
    stop: int


def plan(minutes: int, focus: int = 25, rest: int = 5) -> Iterator[Block]:
    """Yield minute offsets, reserving a break only if more study can follow."""
    if minutes <= 0 or focus <= 0 or rest < 0:
        raise ValueError("minutes and focus must be positive and break cannot be negative")

    start = 0
    while start < minutes:
        stop = min(start + focus, minutes)
        yield Block("Study", start, stop)
        if minutes - stop <= rest:
            return
        if rest:
            yield Block("Break", stop, stop + rest)
        start = stop + rest


def required_minutes(goal: int, focus: int = 25, rest: int = 5) -> int:
    """Return elapsed minutes needed to reach a study target with breaks."""
    if goal <= 0 or focus <= 0 or rest < 0:
        raise ValueError("goal and focus must be positive and break cannot be negative")
    # A break is due only if another study minute follows a full block.
    breaks = (goal - 1) // focus
    return goal + breaks * rest


def parse_start(value: str) -> int:
    """Convert a 24-hour HH:MM time to minutes since midnight."""
    if not re.fullmatch(r"(?:[01][0-9]|2[0-3]):[0-5][0-9]", value):
        raise argparse.ArgumentTypeError("use HH:MM from 00:00 to 23:59")
    hour, minute = map(int, value.split(":"))
    return hour * 60 + minute


def clock_label(minutes: int) -> str:
    """Show the clock time and any days elapsed since the starting date."""
    days, remaining = divmod(minutes, 24 * 60)
    hour, minute = divmod(remaining, 60)
    suffix = f" (+{days}d)" if days else ""
    return f"{hour:02d}:{minute:02d}{suffix}"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    duration = parser.add_mutually_exclusive_group(required=True)
    duration.add_argument("minutes", nargs="?", type=int, help="total time including breaks")
    duration.add_argument("--goal", type=int, metavar="MINUTES",
                          help="target study minutes excluding breaks")
    duration.add_argument("--until", type=parse_start, metavar="HH:MM",
                          help="finish by this clock time, requires --start")
    parser.add_argument("--focus", type=int, default=25, help="maximum study block (default 25)")
    parser.add_argument("--break", dest="rest", type=int, default=5, help="break length (default 5)")
    parser.add_argument("--start", type=parse_start, metavar="HH:MM",
                        help="show clock times from this 24-hour start time")
    args = parser.parse_args()
    totals = {"Study": 0, "Break": 0}
    try:
        minutes = args.minutes
        if args.until is not None:
            if args.start is None:
                parser.error("--until requires --start")
            minutes = (args.until - args.start) % (24 * 60)
            if minutes == 0:
                parser.error("--until must differ from --start")
        if args.goal is not None:
            minutes = required_minutes(args.goal, args.focus, args.rest)
            print(f"Time needed: {minutes} min")
        for block in plan(minutes, args.focus, args.rest):
            if args.start is None:
                interval = f"{block.start}-{block.stop} min"
            else:
                start = clock_label(args.start + block.start)
                stop = clock_label(args.start + block.stop)
                interval = f"{start} to {stop}"
            print(f"{interval}  {block.kind}")
            totals[block.kind] += block.stop - block.start
    except ValueError as exc:
        parser.error(str(exc))
    spare = minutes - sum(totals.values())
    print(f"{totals['Study']} min study, {totals['Break']} min breaks, {spare} min spare")


if __name__ == "__main__":
    main()
