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
    return ints(raw)

def part1(data):
    #show(data)        # prints the type/shape of what parse() returned; delete once it looks right
    for i in range(len(data)-1):
        for j in range(len(data)):
            if data[i]+data[j]==2020:
                return data[i]*data[j]

def part2(data):
    for i, j, k in combinations(data, 3):
        if i + j + k == 2020:
            return i * j * k

if __name__ == "__main__":
    # Fill in the example answers from the puzzle text, e.g. expected=(514579, None)
    run(parse, part1, part2, expected=(None, None))
