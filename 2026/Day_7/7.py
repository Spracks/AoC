import sys
from pathlib import Path
from z3 import *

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
    points = {}
    while data:
        i = data.pop(0)
        if "SHOVEL" in points:
            x,y = points["SHOVEL"]
            return f"{x},{y}"
        if "is at" in i:
            point, x, y = scan("{} is at {},{}", i)
            points[point] = (int(x),int(y))
        elif "from" in i:
            point, x, y, point2 = scan("{} is {},{} from {}", i)
            if point2 in points:
                points[point] = add((int(x),int(y)), points[point2])
            else:
                data.append(i)
        else:
            point, point2, point3 = scan("{} is between {} and {}", i)
            if point2 in points and point3 in points:
                x1, y1 = points[point2]
                x2, y2 = points[point3]
                points[point] = ((x1+x2)//2,(y1+y2)//2)
            else:
                data.append(i)
    return points["SHOVEL"]

def part2(data):
    points = {}
    s = Solver()
    for i in data:
        if "is at" in i:
            point, x, y = scan("{} is at {},{}", i)
            points[f"{point}_x"] = Real(f"{point}_x")
            points[f"{point}_y"] = Real(f"{point}_y")
            s.add(points[f"{point}_x"] == x)
            s.add(points[f"{point}_y"] == y)
        elif "from" in i:
            point, x, y, point2 = scan("{} is {},{} from {}", i)
            for j in point, point2:
                if f"{j}_x" not in points:
                    points[f"{j}_x"] = Real(f"{j}_x")
                    points[f"{j}_y"] = Real(f"{j}_y")
            s.add(points[f"{point}_x"] == x + points[f"{point2}_x"])
            s.add(points[f"{point}_y"] == y + points[f"{point2}_y"])
        else:
            point, point2, point3 = scan("{} is between {} and {}", i)
            for j in point, point2, point3:
                if f"{j}_x" not in points:
                    points[f"{j}_x"] = Real(f"{j}_x")
                    points[f"{j}_y"] = Real(f"{j}_y")
            s.add(2*points[f"{point}_x"] == points[f"{point2}_x"] + points[f"{point3}_x"])
            s.add(2*points[f"{point}_y"] == points[f"{point2}_y"] + points[f"{point3}_y"])

    if s.check() == sat:
        m = s.model()
        results = {name: m[point] for name, point in points.items()}
        print(results["X_x"], results["X_y"])

    return f"{results['X_x']},{results['X_y']}"


if __name__ == "__main__":
    # Fill in the example answers from the puzzle text, e.g. expected=(514579, None)
    run(parse, part1, part2, expected=(None, None))
