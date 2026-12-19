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
    i_count = 0
    for i in data:
        found_len = 1
        for j in range(1, len(i)+1):
            if found_len > 1:
                break
            chunks = [i[k:k+j] for k in range(0, len(i), j)]
            matching = True
            for x in range(len(chunks[0])):
                test = [s[x] for s in chunks if x < len(s)]
                if len(set(test) - {"?"}) > 1:
                    matching = False
                    break
            if matching:
                found_len = len(chunks[0])
                break
        i_count += found_len
    return i_count


def part2(data):
    barcode = []
    for i in data:
        barcode.append(i)
    barcode = "".join(barcode)

    for j in range(1, len(barcode)+1):
        chunks = [barcode[k:k+j] for k in range(0, len(barcode), j)]
        matching = True
        for x in range(len(chunks[0])):
            test = [s[x] for s in chunks if x < len(s)]
            if len(set(test) - {"?"}) > 1:
                matching = False
                break
        if matching:
            return len(chunks[0])

if __name__ == "__main__":
    # Fill in the example answers from the puzzle text, e.g. expected=(514579, None)
    run(parse, part1, part2, expected=(None, None))
