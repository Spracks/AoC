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

def create_graph(points):
    graph = {}
    for i in points:
        light, connections = i.split("-")
        if light not in graph:
            graph[light] = []
        for j in connections.split(","):
            graph[light].append(j)
            if j not in graph:
                graph[j] = []
            graph[j].append(light)
    return graph

def get_corners(graph):
    corners = []
    for i in graph:
        if len(graph[i]) == 2:
            corners.append(i)
    return corners

def find_distances_bfs(graph, start):
    distances = {start: 0}
    queue = [start]
    while queue:
        current = queue.pop(0)
        for neighbor in graph[current]:
            if neighbor not in distances:
                distances[neighbor] = distances[current] + 1
                queue.append(neighbor)
    return distances

def find_distances_to_point(graph, start, end):
    distances = {start: 0}
    queue = [start]
    while queue:
        current = queue.pop(0)
        for neighbor in graph[current]:
            if neighbor == end:
                return distances[current] + 1
            if neighbor not in distances:
                distances[neighbor] = distances[current] + 1
                queue.append(neighbor)

def find_adjacent_corner(graph, corners, s_length):
    distances = find_distances_bfs(graph, corners[0])
    for i in corners[1:]:
        if distances[i] == s_length - 1:
            return i

def get_local_coords(graph, corners, s_length):
    distances_A = find_distances_bfs(graph, corners[0])
    distances_B = find_distances_bfs(graph, find_adjacent_corner(graph, corners, s_length))
    coords = {}
    for i in graph:
        x = (distances_A[i] - distances_B[i] + s_length - 1) // 2
        y = (distances_A[i] + distances_B[i] - (s_length - 1)) // 2
        coords[i] = (x,y)
    return coords

def check_rotations(graph, goal, targets):
    rotated = {z: (-y, x) for z, (x, y) in graph.items()}
    for _ in range(4):
        shifts = {sub(target, rotated[light]) for light, target in targets.items()}
        if len(shifts) == 1:
            shift = shifts.pop()
            return str(add(rotated[goal], shift)).replace("(","").replace(")","").replace(" ", "")
        rotated = {z: (-y, x) for z, (x, y) in rotated.items()}
    return False

def part1(data):
    graph = create_graph(data)
    corners = get_corners(graph)
    side_length = math.isqrt(len(graph))
    distances = {}
    
    for x, i in enumerate(corners):
        distances[f"c{x}"] = find_distances_bfs(graph, i)
        distances[f"c{x}"] = {k: v for k, v in distances[f"c{x}"].items() if v == side_length - 1}

    answer = distances["c0"].keys() & distances['c1'].keys() & distances['c2'].keys() & distances ['c3'].keys()
    return answer.pop()

def part2(data):
    graph = create_graph(data)
    corners = get_corners(graph)
    side_length = math.isqrt(len(graph))
    coords = get_local_coords(graph, corners, side_length)

    #Find shift parameters
    #targets = {'1': (11, 20), '2': (10, 22), '3': (12, 20)}
    #goal = '7'
    targets = {'1': (47, 30), '2': (29, 59), '3': (56, 35)}
    goal = '2026'

    #Try current orientation
    shifts = {sub(target, coords[light]) for light, target in targets.items()}
    if len(shifts) == 1:
        shift = shifts.pop()
        return add(coords[goal], shift)
   
    #Check rotations
    if check_rotations(coords, goal, targets):
        return check_rotations(coords, goal, targets)
    #Flip and check rotations again
    flipped = {z: (-x, y) for z, (x, y) in coords.items()}
    return check_rotations(flipped, goal, targets)


if __name__ == "__main__":
    # Fill in the example answers from the puzzle text, e.g. expected=(514579, None)
    run(parse, part1, part2, expected=(None, None))
