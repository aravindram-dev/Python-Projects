"""Divide an inclusive page range into balanced study sessions."""

import argparse
from collections.abc import Iterator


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


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("first", type=int, help="first page to read")
    parser.add_argument("last", type=int, help="last page to read")
    parser.add_argument("sessions", type=int, help="number of study sessions")
    args = parser.parse_args()
    try:
        plan = reading_plan(args.first, args.last, args.sessions)
        for number, span in enumerate(plan, 1):
            if span is None:
                task = "review"
            elif span[0] == span[1]:
                task = f"page {span[0]}"
            else:
                task = f"pages {span[0]}-{span[1]}"
            print(f"Session {number}: {task}")
    except ValueError as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
