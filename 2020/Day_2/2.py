import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))  # makes the aoc package importable
from aoc import *


def parse(raw: str):
    return raw

def part1(data):
    count = 0
    rows = [scan('{}-{} {}: {}', line) for line in data.splitlines()]
    for i in range(len(rows)):
        rule_lower, rule_upper, letter, text = rows[i]
        if rule_lower <= text.count(letter) <= rule_upper:
            count += 1
    return count


def part2(data):
    count = 0
    rows = [scan('{}-{} {}: {}', line) for line in data.splitlines()]
    for i in range(len(rows)):
        rule_lower, rule_upper, letter, text = rows[i]
        if bool(text[rule_lower - 1] == letter) ^ bool(text[rule_upper - 1] == letter):
            count += 1
    return count


if __name__ == "__main__":
    # Fill in the example answers from the puzzle text, e.g. expected=(514579, None)
    run(parse, part1, part2, expected=(None, None))
