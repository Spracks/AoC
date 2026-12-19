import sys
from pathlib import Path
import operator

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
    ops = {"L":operator.sub,"R":operator.add}
    counter = 0
    pointer = 50
    for i in data:
        dir = i[0]
        num = int(i[1:])
        if num > 100:
            num = num % 100
        pointer = ops[dir](pointer, num)
        
        if pointer < 0:
            pointer += 100
        elif pointer > 99:
            pointer -= 100
        if pointer == 0:
            counter += 1
    return counter


def part2(data):
    ops = {"L":operator.sub, "R":operator.add}
    counter = 0
    pointer = 50
    started_at_0 = False
    for i in data:
        dir = i[0]
        num = int(i[1:])
        
        counter += num // 100
        num = num % 100

        pointer = ops[dir](pointer, num)
        
        if pointer == 0:
            counter += 1
            started_at_0 = True
        elif pointer == 100:
            counter += 1
            started_at_0 = True
            pointer = 0
        elif pointer < 0:
            pointer += 100
            if started_at_0 == False:
                counter += 1
            else:
                started_at_0 = False
        elif pointer > 99:
            pointer -= 100
            if started_at_0 == False:
                counter += 1
            else:
                started_at_0 = False
        else: 
            started_at_0 = False

    return counter

if __name__ == "__main__":
    # Fill in the example answers from the puzzle text, e.g. expected=(514579, None)
    run(parse, part1, part2, expected=(None, None))
