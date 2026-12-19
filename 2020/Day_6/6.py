import sys
from pathlib import Path
from collections import Counter

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))  # makes the aoc package importable
from aoc import *


def parse(raw: str):
    return blocks(raw)


def part1(data):
    total = 0
    for i in data:
        answers = "".join(i)
        total += len(set(answers))
    return total


def part2(data):
    total = 0
    for i in data:
        answers = "".join(i)
        counts = Counter(answers)
        total += sum(1 for count in counts.values() if count == len(i))
    return total


if __name__ == "__main__":
    # Fill in the example answers from the puzzle text, e.g. expected=(514579, None)
    run(parse, part1, part2, expected=(None, None))
