import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))  # makes the aoc package importable
from aoc import *

# Run from this folder:  python <this file>       example(s), then your input
#   -e  example only      -r  real input only     -v  view() the input first
#   -a  animate           -s 1 / -s 2  submit that part's answer (after the example check passes)
#
# You don't open files yourself: run() reads input.txt / example.txt and passes the text to parse().
# `python -m aoc view YEAR DAY` (or view(raw)) suggests parse code for this input.


def parse(raw: str):
    return str(raw).replace("\n","").split(",")


def part1(data):
    invalid = 0
    for i in data:
        lo, hi = i.split("-")
        for j in range(int(lo),int(hi)+1):
            id = str(j)
            mid = int(len(id)/2)
            if id[:mid] == id[mid:]:
                invalid += j
    return invalid


def part2(data):
    invalid = 0
    for i in data:
        lo, hi = i.split("-")
        for j in range(int(lo),int(hi)+1):
            id = str(j)
            mid = int(len(id)/2)
            if id[:mid] == id[mid:]:
                invalid += j
    return invalid


if __name__ == "__main__":
    # Fill in the example answers from the puzzle text, e.g. expected=(514579, None)
    run(parse, part1, part2, expected=(None, None))
