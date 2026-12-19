import sys
from pathlib import Path
from collections import Counter

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))  # makes the aoc package importable
from aoc import *


def parse(raw: str):
    return [int(i) for i in raw.split("\n") if i]

def part1(data):
    counts = Counter(data)
    x,y,z = counts.most_common(3)
    return x[0] * y[0] * z[0]

def part2(data):
    counts = Counter(data)
    x,y,z = counts.most_common()[-3:]
    return x[0] * y[0] * z[0]

if __name__ == "__main__":
    # Fill in the example answers from the puzzle text, e.g. expected=(514579, None)
    run(parse, part1, part2, expected=(None, None))
