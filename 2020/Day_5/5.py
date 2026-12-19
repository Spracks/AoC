import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))  # makes the aoc package importable
from aoc import *


def parse(raw: str):
    return lines(raw)

def binary_search_recurse(data, sequence):
    if sequence:
        char = sequence.pop(0)
        if char == "F" or char == "B":
            if char == "F":
                return(binary_search_recurse(data[:len(data)//2], sequence))
            else:
                return(binary_search_recurse(data[len(data)//2:], sequence))
        else:
            if char == "L":
                return(binary_search_recurse(data[:len(data)//2], sequence))
            else:
                return(binary_search_recurse(data[len(data)//2:], sequence))
    return data[0]

def part1(data):
    rows = list(range(0,128))
    seats = list(range(0,8))
    max = 0
    for i in data:
        row = binary_search_recurse(rows, list(i[:7]))
        seat = binary_search_recurse(seats, list(i[7:]))
        seat_id = row * 8 + seat
        if seat_id > max:
            max = seat_id
    return max

def part2(data):
    unclaimed_seats = list(range(0,1000))
    rows = list(range(0,128))
    seats = list(range(0,8))
    max = 0
    for i in data:
        row = binary_search_recurse(rows, list(i[:7]))
        seat = binary_search_recurse(seats, list(i[7:]))
        seat_id = row * 8 + seat
        unclaimed_seats.remove(seat_id)
    print(unclaimed_seats)


if __name__ == "__main__":
    # Fill in the example answers from the puzzle text, e.g. expected=(514579, None)
    run(parse, part1, part2, expected=(None, None))
