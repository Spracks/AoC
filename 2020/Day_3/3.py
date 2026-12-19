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

def calc_trees(G, move, start):
    pos = start
    stop = False
    stop_buffer = move.count("D")
    while not stop:
        for i in move:
            pos = G.wrap(pos, LETTER_DIRS[i])
        if G[pos] == "#":
            G[pos] = "X"
        else:
            G[pos] = "O"    
        if pos[0] >= G.h - stop_buffer:
            stop = True
    
    return G.counts()["X"]


def part1(data):
    G = Grid(data)
    pos = (0,0)
    stop = False
    while not stop:
        for move in "RRRD":
            pos = G.wrap(pos, LETTER_DIRS[move])
        if G[pos] == "#":
            G[pos] = "X"
        else:
            G[pos] = "O"    
        if pos[0] == G.h - 1:
            stop = True
    
    return G.counts()["X"]

def part2(data):
    slopes = ["RD", "RRRD", "RRRRRD", "RRRRRRRD", "RDD"]
    G = Grid(data)
    total = 1
    for slope in slopes:
        current_slope = G.copy()
        total *= calc_trees(current_slope, slope, (0, 0))
    return total    


if __name__ == "__main__":
    # Fill in the example answers from the puzzle text, e.g. expected=(514579, None)
    run(parse, part1, part2, expected=(None, None))
