"""Plan study blocks and breaks within a fixed number of minutes."""

import argparse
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


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("minutes", type=int, help="total time available in minutes")
    parser.add_argument("--focus", type=int, default=25, help="maximum study block (default 25)")
    parser.add_argument("--break", dest="rest", type=int, default=5, help="break length (default 5)")
    args = parser.parse_args()
    totals = {"Study": 0, "Break": 0}
    try:
        for block in plan(args.minutes, args.focus, args.rest):
            print(f"{block.start}-{block.stop} min  {block.kind}")
            totals[block.kind] += block.stop - block.start
    except ValueError as exc:
        parser.error(str(exc))
    spare = args.minutes - sum(totals.values())
    print(f"{totals['Study']} min study, {totals['Break']} min breaks, {spare} min spare")


if __name__ == "__main__":
    main()
