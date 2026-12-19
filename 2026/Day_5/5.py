import sys
from pathlib import Path
from itertools import permutations, product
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
    data = [i for i in raw.split(" ") if i]
    return [i.replace("[", "").replace("]", "").strip() for i in data]

def multiply(a, b):
    return a * b

def divide(a, b):
    return a // b

def replace_op(c, a, b):
    return int(str(c).replace(str(a), str(b)))

def octal(a):
    return oct(a)[2:]

def backspace(a):
    if len(str(a)) == 1:
        return 0
    else:
        return int(str(a)[:-1])

ops = {"*": multiply, "/": divide, ">": replace_op, "oct": octal, "backspace": backspace}
#ops_2 = {0: multiply, 1: divide, 2: replace_op, 3: octal, 4: backspace, 5: caboose}

def part1(data):
    combos = [i for r in range(1,4) for i in product(data, repeat=r)]
    nums = set()
    nums.add(0)
    for i in combos:
        num = 0
        for j in i:
            if "*" in j:
                num = ops["*"](num, int(j.replace("*", "")))
            elif "/" in j:
                num = ops["/"](num, int(j.replace("/", "")))
            elif ">" in j:
                x, y = j.split("->")
                num = ops[">"](num, int(x), int(y))
            elif "oct" in j:
                num = ops["oct"](num)
            elif "bksp" in j:
                num = ops["backspace"](num)
            else:
                num = int(str(num) + str(j))
            num = int(num)
            nums.add(num)
    print(nums)
    return sum(nums)

def part2(data):
    starters = [0]
    seen = set(starters)
    nums = set(starters)
    while starters:
        cur = starters.pop()
        for j in data:
            num = cur
            if "*" in j:
                num = ops["*"](num, int(j.replace("*", "")))
            elif "/" in j:
                num = ops["/"](num, int(j.replace("/", "")))
            elif ">" in j:
                x, y = j.split("->")
                num = ops[">"](num, int(x), int(y))
            elif "oct" in j:
                num = ops["oct"](num)
            elif "bksp" in j:
                num = ops["backspace"](num)
            else:
                num = int(str(num) + str(j))

            if len(str(num)) > 4:
                continue

            num = int(num)
            nums.add(num)
            if num not in seen:
                starters.append(num)
            seen.add(num)
    return sum(nums)

if __name__ == "__main__":
    # Fill in the example answers from the puzzle text, e.g. expected=(514579, None)
    run(parse, part1, part2, expected=(None, None))
