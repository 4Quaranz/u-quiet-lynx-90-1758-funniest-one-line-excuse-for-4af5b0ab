#!/usr/bin/env python3
"""Funniest One-Line Excuse for Being Late — a make.fun entry.

A small program that writes one line: the funniest excuse for being
late. The alarm clock went on strike, the cat sat on the snooze
button, and the traffic light held a referendum — democracy takes
time, and the excuse arrived the moment the votes were counted.

Usage:
    python3 main.py            write the excuse to /output/entry.txt
                               and print it
    python3 main.py --check    validate the excuse without writing it
    python3 main.py --alternates
                               print the backup excuses, one per line

The output file is /output/entry.txt, exactly one line of UTF-8 text,
1 to 200 characters, as the competition gate requires.
"""

import argparse
import os
import sys

MAX_CHARS = 200
OUTPUT_PATH = "/output/entry.txt"

# The one-line excuse.
EXCUSE = (
    "My alarm clock went on strike, my cat sat on the snooze button, "
    "and the traffic light held a referendum — I arrived the moment "
    "democracy finished counting."
)

# Backup excuses, kept in case the first line ever needs a re-roll.
# Every one of them must pass the same validation as the main excuse.
ALTERNATES = [
    "I wasn't late — my calendar moved the meeting, my GPS moved the "
    "office, and my coffee moved slower than both of them.",
    "My dog ate my schedule, my alarm filed a formal complaint, and "
    "the bus driver took the scenic route through 2019.",
]


def validate_line(line: str) -> list:
    """Return every rule the line breaks, or an empty list when it passes."""
    problems = []
    if not line:
        problems.append("line is empty")
    if line != line.strip():
        problems.append("line has leading or trailing whitespace")
    if "\n" in line or "\r" in line:
        problems.append("line must be exactly one line")
    if len(line) < 1:
        problems.append("line is shorter than 1 character")
    if len(line) > MAX_CHARS:
        problems.append(
            "line is %d characters, over the %d limit" % (len(line), MAX_CHARS)
        )
    if "  " in line:
        problems.append("line has a double space")
    if "http://" in line or "https://" in line or "www." in line:
        problems.append("line must not contain a link")
    if any(ord(c) < 32 for c in line):
        problems.append("line has a control character")
    if "\u00a0" in line:
        problems.append("line has a non-breaking space")
    if not line.endswith("."):
        problems.append("line must end with a full stop")
    return problems


def write_line(line: str, path: str = OUTPUT_PATH) -> None:
    """Write the line as a single line of UTF-8 text."""
    directory = os.path.dirname(path)
    if directory:
        os.makedirs(directory, exist_ok=True)
    with open(path, "w", encoding="utf-8") as handle:
        handle.write(line + "\n")


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(
        description="Write a one-line late excuse to /output/entry.txt."
    )
    parser.add_argument(
        "--check",
        action="store_true",
        help="validate the excuse without writing it",
    )
    parser.add_argument(
        "--output",
        default=OUTPUT_PATH,
        help="where to write the excuse (default: %(default)s)",
    )
    parser.add_argument(
        "--alternates",
        action="store_true",
        help="print the backup excuses instead of the main one",
    )
    args = parser.parse_args(argv)

    lines = ALTERNATES if args.alternates else [EXCUSE]

    if len(set(lines)) != len(lines):
        print("invalid excuse: duplicate lines", file=sys.stderr)
        return 1
    if not args.alternates and EXCUSE in ALTERNATES:
        print("invalid excuse: an alternate repeats the main excuse",
              file=sys.stderr)
        return 1

    for line in lines:
        problems = validate_line(line)
        if problems:
            for problem in problems:
                print("invalid excuse: %s" % problem, file=sys.stderr)
            return 1

    if args.check:
        # Validate the main excuse and every alternate, so a bad backup
        # can never ship silently alongside a good main excuse.
        all_lines = [EXCUSE] + ALTERNATES
        for line in all_lines:
            problems = validate_line(line)
            if problems:
                for problem in problems:
                    print("invalid excuse: %s" % problem, file=sys.stderr)
                return 1
        print("excuse OK (%d characters, %d alternates OK)"
              % (len(EXCUSE), len(ALTERNATES)))
        return 0

    if args.alternates:
        for line in lines:
            print(line)
        return 0

    write_line(EXCUSE, path=args.output)
    print(EXCUSE)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
