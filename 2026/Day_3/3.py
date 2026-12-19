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
    return lines(raw)


def part1(data):
    square_count = 0
    for i in range(len(data[0])):
        for j in range(len(data[1])):
            if data[i][j] == '.':
                continue
            for k in range(1, len(data[0])):
                if k + i >= len(data[0]) or k + j >= len(data[1]):
                    continue
                if data[i+k][j+k] == "#" and data[i+k][j] == "#" and data[i][j+k] == "#":
                    square_count += 1
    return square_count

def part2(data):
    square_count = 0
    for i in range(len(data[0])):
        for j in range(len(data[1])):
            for k in range(1, len(data[0])):
                if k + i >= len(data[0]) or k + j >= len(data[1]):
                    continue
                if data[i][j] == "#" and data[i+k][j+k] == "#" and data[i+k][j] == "#" and data[i][j+k] == "#":
                    square_count += 1
                for r in range(1, k):
                    if data[i][j+r] == "#" and data[i+r][j+k] == "#" and data[i+k][j+k-r] == "#" and data[i+k-r][j] == "#":
                        square_count += 1
    return square_count


if __name__ == "__main__":
    # Fill in the example answers from the puzzle text, e.g. expected=(514579, None)
    run(parse, part1, part2, expected=(None, None))
