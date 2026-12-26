import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))  # makes the aoc package importable
from aoc import *


def parse(raw: str):
    return lines(raw)

TRACES = {
    frozenset({N, S}): "|",
    frozenset({E, W}): "-",
    frozenset({N, E}): "L",
    frozenset({N, W}): "J",
    frozenset({S, W}): "7",
    frozenset({S, E}): "F",
}

def find_open_moves(grid):
    pass

def compute_total_time(grid):
    times = {"|":2, "-":3, "F":5, "7":7, "L":11, "J":13}
    cost = 0
    for p, v in grid.items():
        if v != "." and v != "#":
            cost += (times[v]*(1+p[0]+(p[1]*1000)))
    return cost

def first_pass(grid):
    prev_G = None
    compatible_traces = {N:["F","7","|"], S:["L","J","|"], E:["-","7","J"], W: ["-","F","L"]}
    while prev_G != grid:
        prev_G = grid.copy()
        for i in grid.find_all("."):
            damaged = 0
            compatible = 0
            compatible_dirs = []
            damaged_dirs = []
            for j in grid.neighbors4(i):
                if grid[j] == ".":
                    damaged += 1
                    damaged_dirs.append(sub(j, i))
                else:
                    if grid[j] in compatible_traces[sub(j, i)]:
                        compatible += 1
                        compatible_dirs.append(sub(j, i))
            if damaged == 2 and compatible == 0:
                grid[i] = TRACES[frozenset(damaged_dirs)]
            elif compatible == 2:
                grid[i] = TRACES[frozenset(compatible_dirs)]
            elif damaged == 1 and compatible == 1:
                grid[i] = TRACES[frozenset(damaged_dirs + compatible_dirs)]
    return grid

ARMS = {trace: tuple(dirs) for dirs, trace in TRACES.items()}

def count_connected(grid, start, compatible_traces):
    for d in DIRS4:
        neighbor = grid.step(start, d)
        points_back = neighbor is not None and grid[neighbor] in compatible_traces[d]
        if d in ARMS[grid[start]]:
            if neighbor is None or not (grid[neighbor] == "." or points_back):
                return 0
        elif points_back:
            return 0

    visited = {start}
    queue = [start]
    while queue:
        current = queue.pop()
        dirs = DIRS4 if grid[current] == "." else ARMS[grid[current]]
        for d in dirs:
            i = grid.step(current, d)
            if i is None or i in visited:
                continue
            if grid[i] == "." or grid[i] in compatible_traces[d]:
                visited.add(i)
                queue.append(i)
    return len(visited)
            
def part1(data):
    G = Grid(data)
    prev_G = None
    compatible_traces = {N:["F","7","|"], S:["L","J","|"], E:["-","7","J"], W: ["-","F","L"]}
    while prev_G != G:
        prev_G = G.copy()
        for i in G.find_all("."):
            damaged = 0
            compatible = 0
            compatible_dirs = []
            damaged_dirs = []
            for j in G.neighbors4(i):
                if G[j] == ".":
                    damaged += 1
                    damaged_dirs.append(sub(j, i))
                else:
                    if G[j] in compatible_traces[sub(j, i)]:
                        compatible += 1
                        compatible_dirs.append(sub(j, i))
            if damaged == 2 and compatible == 0:
                G[i] = TRACES[frozenset(damaged_dirs)]
            elif compatible == 2:
                G[i] = TRACES[frozenset(compatible_dirs)]
            elif damaged == 1 and compatible == 1:
                G[i] = TRACES[frozenset(damaged_dirs + compatible_dirs)]
    return compute_total_time(G)


def part2(data):
    G = first_pass(Grid(data))

    components = (G.h * G.w) - len(G.find_all("#"))
    compatible_traces = {N:["F","7","|"], S:["L","J","|"], E:["-","7","J"], W: ["-","F","L"]}

    traces = ["|", "-", "F", "7", "L", "J"]
    while len(G.find_all(".")) > 0:
        for i in G.find_all("."):
            options = []
            for j in traces:
                temp = G.copy()
                temp[i] = j
                first_pass(temp)
                if count_connected(temp, i, compatible_traces) == components:
                    options.append(j)
            if len(options) == 1:
                G[i] = options.pop()
                G = first_pass(G)

    return compute_total_time(G)


if __name__ == "__main__":
    # Fill in the example answers from the puzzle text, e.g. expected=(514579, None)
    run(parse, part1, part2, expected=(None, None))
