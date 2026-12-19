import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))  # makes the aoc package importable
from aoc import *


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
