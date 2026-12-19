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
    pos = {"r": 0, "o": 1, "y": 2, "g": 3, "b": 4, "v": 5}
    cur_pos = 0
    distance = 0
    for i in range(len(data[0])):
        if pos[data[0][i]] > cur_pos:
            distance += pos[data[0][i]] - cur_pos
        elif pos[data[0][i]] == cur_pos:
            distance += 6
        else: 
            distance += (pos[data[0][i]] + (6-cur_pos))
        #print(f"distance: {distance}, cur_pos: {cur_pos}, next_pos: {pos[data[0][i]]}")
        cur_pos = pos[data[0][i]]
    return distance


def part2(data):
    pos = {"r": 0, "o": 1, "y": 2, "g": 3, "b": 4, "v": 5}
    sort_order = sorted(data[0], key=lambda x: -pos[x] % 6)
    cur_pos = 0
    distance = 0
    for i in range(len(sort_order)):
        if pos[sort_order[i]] > cur_pos:
            distance += pos[sort_order[i]] - cur_pos
        elif pos[sort_order[i]] == cur_pos:
            distance += 6
        else: 
            distance += (pos[sort_order[i]] + (6-cur_pos))
        cur_pos = pos[sort_order[i]]
    return distance

if __name__ == "__main__":
    # Fill in the example answers from the puzzle text, e.g. expected=(514579, None)
    run(parse, part1, part2, expected=(None, None))
