import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))  # makes the aoc package importable
from aoc import *


def parse(raw: str):
    return lines(raw)


def part1(data):
    show(data)        # prints the type/shape of what parse() returned; delete once it looks right
    return None


def part2(data):
    return None


if __name__ == "__main__":
    # Fill in the example answers from the puzzle text, e.g. expected=(514579, None)
    run(parse, part1, part2, expected=(None, None))
