import sys
from pathlib import Path
import re

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))  # makes the aoc package importable
from aoc import *

# Run from this folder:  python <this file>       example(s), then your input
#   -e  example only      -r  real input only     -v  view() the input first
#   -a  animate           -s 1 / -s 2  submit that part's answer (after the example check passes)
#
# You don't open files yourself: run() reads input.txt / example.txt and passes the text to parse().
# `python -m aoc view YEAR DAY` (or view(raw)) suggests parse code for this input.


def parse(raw: str):
    lines = blocks(raw)
    passports = []
    for i in lines:
        if len(i) > 1:
            j = " ".join(i)
            passports.append(j.split(" "))
        else:
            passports.append(i[0].split(" "))
    return passports

def part1(data):
    count = 0
    for i in data:
        if len(i) == 8 or (len(i) == 7 and not any("cid:" in j for j in i)):
            count += 1
    return count

def valid_range(lo, hi, num):
    if lo <= num <= hi:
        return True
    else:
        return False

def valid_eye_color(eye_color):
    eye_colors = ["amb", "blu", "brn", "gry", "grn", "hzl", "oth"]
    return eye_color in eye_colors

def valid_hair_color(hair_color):
    return bool(re.match(r"^#[0-9a-f]{6}$", hair_color))

def valid_pid(pid):
    return bool(re.match(r"^\d{9}$", pid))

def part2(data):
    count = 0
    for i in data:
        if len(i) == 8 or (len(i) == 7 and not any("cid:" in j for j in i)):
            valid = True
            for j in i:
                key, value = j.split(":")
                if key == "byr":
                    if not valid_range(1920, 2002, int(value)):
                        valid = False
                        break
                elif key == "iyr":
                    if not valid_range(2010, 2020, int(value)):
                        valid = False
                        break
                elif key == "eyr":
                    if not valid_range(2020, 2030, int(value)):
                        valid = False
                        break
                elif key == "hgt":
                    if value.endswith("cm"):
                        if not valid_range(150, 193, int(value[:-2])):
                            valid = False
                            break
                    elif value.endswith("in"):
                        if not valid_range(59, 76, int(value[:-2])):
                            valid = False
                            break
                    else:
                        valid = False
                        break
                elif key == "hcl":
                    if not valid_hair_color(value):
                        valid = False
                        break
                elif key == "ecl":
                    if not valid_eye_color(value):
                        valid = False
                        break
                elif key == "pid":
                    if not valid_pid(value):
                        valid = False
                        break

            if valid:
                count += 1
    return count


if __name__ == "__main__":
    # Fill in the example answers from the puzzle text, e.g. expected=(514579, None)
    run(parse, part1, part2, expected=(None, None))
