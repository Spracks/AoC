import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))  # makes the aoc package importable
from aoc import *


def parse(raw: str):
    return lines(raw)

def parse_data(data):
    seed, = scan("Seed: {}", data[0])
    start, = scan("Password start: {}", data[1])
    length, = scan("Password length: {}", data[2])
    return seed, int(start), int(length)

def length_finder(goal, extra, start_length):
    length = start_length
    N = 1
    while length < goal+extra:
        length += N
        N += 1
    return N-2, (length+1)-(goal+extra)

def part1(data):
    seed, start, length = parse_data(data)
    index = 0
    while len(seed) < (start + length):
        adder = seed[index:index+index+1]
        adder = adder[::-1]
        seed = seed + adder
        index += 1
    return seed[start-1:start+length-1]

def part2(data):
    seed, start, length = parse_data(data)
    start += 100000000000000
    N, offset = length_finder(start, length, len(seed))
    index = 0
    while len(seed) < N*2+1:
        adder = seed[index:index+index+1]
        adder = adder[::-1]
        seed = seed + adder
        index += 1
    answer = seed[N+offset:N+offset+length]    
    return answer[::-1]


if __name__ == "__main__":
    # Fill in the example answers from the puzzle text, e.g. expected=(514579, None)
    run(parse, part1, part2, expected=(None, None))
