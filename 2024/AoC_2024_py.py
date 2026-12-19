import copy
import os
import pprint
import numpy as np
import itertools
import pandas as pd
import scipy as sp
import matplotlib as plt
import timeit
import math
import re
import hashlib
import sys

def pretty_print(lists):
    for row in lists:
        print("".join(row))

def read_AoC_file(name, convert = True):
    temp = open(name, 'r')
    data = temp.read().splitlines() #returns a list of strings, where each string is a new line
    if convert:
        data = [int(x) for x in data if x != ''] #otherwise each line is a string
    return data

def read_AoC_file_split(name, convert=False):
    data = []
    with open(name, 'r') as f:
        if convert:
            for line in f:
                data.append([int(x) for x in line.split()])
        else:
            for line in f:
                data.append(line.split())

    return data

def read_AoC_file_individual(name, convert=False):
    with open(name, 'r') as f:
        if convert:
            data = [[int(char) for char in line.strip()] for line in f]
        else:
            data = [list(line.strip()) for line in f]

    return data

def read_digit_string(name):
    with open(name, 'r') as file:
        int_list = [int(char) for char in file.read() if char.isdigit()]

    return int_list

def find_value_in_grid(grid, symbol):
    pos = 0
    for index, i in enumerate(grid):
        if symbol in i:
            pos = (index, i.index(symbol))
            break
    return pos

def day_17_part_2():
    data = read_AoC_file("17.txt", False)
    program = [int(i) for i in data[4].split(':')[1].split(',')]
    orig_program = ','.join(map(str, program))
    output = ''
    regA_holder = 0

    def get_combo(combo):
        match combo:
            case 0:
                return 0
            case 1:
                return 1
            case 2:
                return 2
            case 3:
                return 3
            case 4:
                return regA
            case 5:
                return regB
            case 6:
                return regC

    while orig_program != output:
        regA_holder += 2
        regA = regA_holder
        regB = int(data[1].split(':')[1])
        regC = int(data[2].split(':')[1])
        pointer = 0
        output = ''
        if regA % 1000000 == 0:
            print(regA)
        while pointer < len(program)-1:
            literal = program[pointer+1]
            if program[pointer] == 0:
                regA = math.floor(regA/2**(get_combo(literal)))
            elif program[pointer] == 1:
                regB = regB ^ literal
            elif program[pointer] == 2:
                regB = get_combo(literal) % 8
            elif program[pointer] == 3:
                if regA == 0:
                    pointer += 2
                    continue
                else:
                    pointer = literal
                    continue
            elif program[pointer] == 4:
                regB = regB ^ regC
            elif program[pointer] == 5:
                result = str(get_combo(literal) % 8)
                output += ",".join(result) + ','
            elif program[pointer] == 6:
                regB = math.floor(regA/2**(get_combo(literal)))
            elif program[pointer] == 7:
                regC = math.floor(regA/2**(get_combo(literal)))

            pointer += 2

        output = output[:-1]

    print(regA_holder)

def day_17():
    data = read_AoC_file("17.txt", False)
    regA = int(data[0].split(':')[1])
    regB = int(data[1].split(':')[1])
    regC = int(data[2].split(':')[1])
    program = [int(i) for i in data[4].split(':')[1].split(',')]
    pointer = 0
    output = ''

    def get_combo(combo):
        match combo:
            case 0:
                return 0
            case 1:
                return 1
            case 2:
                return 2
            case 3:
                return 3
            case 4:
                return regA
            case 5:
                return regB
            case 6:
                return regC

    while pointer < len(program)-1:
        literal = program[pointer+1]
        if program[pointer] == 0:
            regA = math.floor(regA/2**(get_combo(literal)))
        elif program[pointer] == 1:
            regB = regB ^ literal
        elif program[pointer] == 2:
            regB = get_combo(literal) % 8
        elif program[pointer] == 3:
            if regA == 0:
                pointer += 2
                continue
            else:
                pointer = literal
                continue
        elif program[pointer] == 4:
            regB = regB ^ regC
        elif program[pointer] == 5:
            result = str(get_combo(literal) % 8)
            output += ",".join(result) + ','
        elif program[pointer] == 6:
            regB = math.floor(regA/2**(get_combo(literal)))
        elif program[pointer] == 7:
            regC = math.floor(regA/2**(get_combo(literal)))

        pointer += 2

    print(output[:-1])

#Doesn't work
def day_16_part_2(costs, end):
    paths = []
    goal_cost = costs[end[0]][end[1]]
    def backtrack(loc, path, visited):
        cur_cost = costs[loc[0]][loc[1]]
        dirs = [(1,0), (-1,0), (0,1), (0,-1)]
        for i in dirs:
            y = loc[0]+i[0]
            x = loc[1]+i[1]
            if (y,x) in visited:
                continue
            else:
                visited.append((y,x))
            if costs[y][x] == 0:
                path.append((y,x))
                paths.append(path)
                return
            if costs[y][x] == cur_cost + 1001 or costs[y][x] < cur_cost or costs[y][x] == cur_cost + 999 and costs[y][x] < goal_cost:
                backtrack((y,x), path + [(y,x)], visited.copy())

    backtrack(end, path=[end], visited=[])
    flat_paths = itertools.chain(*paths)
    nodes = set(flat_paths)
    print(len(nodes))

def day_16_paths():
    import heapq

    dirs = {'north': (-1, 0), 'south': (1, 0), 'east': (0, 1), 'west': (0, -1)}
    data = read_AoC_file_individual("16.txt")
    start = 'S'
    end = 'E'
    #costs = [[[float('inf') for j in i] for i in data] for facing in dirs.keys()]
    costs = {(row, col, facing): float('inf')
             for row in range(len(data))
             for col in range(len(data[0]))
             for facing in dirs.keys()}
    start_pos = find_value_in_grid(data, start)
    end_pos = find_value_in_grid(data, end)
    data[start_pos[0]][start_pos[1]] = '.'
    data[end_pos[0]][end_pos[1]] = '.'
    costs[(start_pos[0],start_pos[1],'east')] = 0
    path = [start_pos]
    queue = [(costs[(start_pos[0],start_pos[1],'east')], start_pos, 'east', path)]
    heapq.heapify(queue)
    paths = []

    while queue:
        step = heapq.heappop(queue)
        cur_cost = step[0]
        current_pos = step[1]
        facing = step[2]
        path = step[3]

        for i in dirs.keys():
            y = step[1][0] + dirs[i][0]
            x = step[1][1] + dirs[i][1]
            if (y,x) in path or data[y][x] != '.':
                continue
            if cur_cost + 1 <= costs[(y, x, facing)] and facing == i:
                costs[(y, x, facing)] = cur_cost + 1
                if (y, x) == end_pos:
                    paths.append((path + [(y,x)], costs[(y, x, facing)]))
                else:
                    heapq.heappush(queue, (costs[(y, x, facing)], (y, x), facing, path + [(y,x)]))
            elif cur_cost + 1001 <= costs[(y, x, i)] and facing != i:
                costs[(y, x, i)] = cur_cost + 1001
                if (y, x) == end_pos:
                    paths.append(step[3])
                else:
                    heapq.heappush(queue, (costs[(y, x, i)], (y, x), i, path + [(y,x)]))

    #print([i[1] for i in paths])
    lowest = min([costs[(end_pos[0], end_pos[1], i)] for i in dirs.keys()])
    flat_paths = itertools.chain(*[i[0] for i in paths if i[1] == lowest])
    nodes = set(flat_paths)
    print(len(nodes))
    #pprint.pprint(costs)

    grid = []
    for i in range(len(data)):
        row = []
        for j in range(len(data[0])):
            if (i,j) in nodes:
                row.append('O')
            else:
                row.append('.')
        grid.append(row)
    #print(np.array(grid))
    for index, i in enumerate([x[0] for x in paths]):
        for j in i:
            grid[j[0]][j[1]] = index

def day_16():
    import heapq

    data = read_AoC_file_individual("16.txt")
    start = 'S'
    end = 'E'
    costs = [[float('inf') for j in i] for i in data]
    start_pos = find_value_in_grid(data, start)
    end_pos = find_value_in_grid(data, end)
    data[start_pos[0]][start_pos[1]] = '.'
    data[end_pos[0]][end_pos[1]] = '.'
    costs[start_pos[0]][start_pos[1]] = 0
    visited = set()
    queue = [(costs[start_pos[0]][start_pos[1]], start_pos, 'east')]
    heapq.heapify(queue)
    dirs = {'north': (-1, 0), 'south': (1, 0), 'east': (0, 1), 'west': (0, -1)}

    while queue:
        step = heapq.heappop(queue)
        cur_cost = step[0]
        current_pos = step[1]
        facing = step[2]
        if current_pos in visited:
            continue
        else:
            visited.add(current_pos)

        for i in dirs.keys():
            y = step[1][0] + dirs[i][0]
            x = step[1][1] + dirs[i][1]
            if (y,x) in visited or data[y][x] != '.':
                continue

            if cur_cost + 1 < costs[y][x] and facing == i:
                costs[y][x] = cur_cost + 1
                heapq.heappush(queue, (costs[y][x], (y, x), facing))
            elif cur_cost + 1001 < costs[y][x] and facing != i:
                costs[y][x] = cur_cost + 1001
                heapq.heappush(queue, (costs[y][x], (y, x), i))

    print(costs[end_pos[0]][end_pos[1]])
    #pprint.pprint(costs)
    return costs, end_pos

def day_15_recurse_part_2():
    data = read_AoC_file_individual("15.txt")
    grid = []
    moves = []
    dirs = {'>': (0,1), '<': (0,-1), '^': (-1,0), 'v': (1,0)}

    def find_move(dir, pos):
        temp_pos = (pos[0] + dirs[dir][0], pos[1] + dirs[dir][1])
        if grid[temp_pos[0]][temp_pos[1]] == '#':
            return False
        elif grid[temp_pos[0]][temp_pos[1]] == '.':
            return True
        elif grid[temp_pos[0]][temp_pos[1]] == '[':
            if find_move(dir, (temp_pos[0], temp_pos[1]+1)) == True and find_move(dir, temp_pos) == True:
                return True
            else:
                return False
        else:
            if find_move(dir, (temp_pos[0], temp_pos[1] - 1)) == True and find_move(dir, temp_pos) == True:
                return True
            else:
                return False

    def make_move(dir, pos):
        temp_pos = (pos[0] + dirs[dir][0], pos[1] + dirs[dir][1])
        if grid[temp_pos[0]][temp_pos[1]] == '#':
            return pos
        elif dir == '<' or dir =='>':
            if grid[temp_pos[0]][temp_pos[1]] == '[' or grid[temp_pos[0]][temp_pos[1]] == ']':
                make_move(dir, temp_pos)
            if grid[temp_pos[0]][temp_pos[1]] == '.':
                grid[temp_pos[0]][temp_pos[1]] = grid[pos[0]][pos[1]]
                grid[pos[0]][pos[1]] = '.'
                pos = temp_pos
        #Special logic for up/down searches
        else:
            #First determine if move is possible
            if grid[temp_pos[0]][temp_pos[1]] == '[':
                if find_move(dir, (temp_pos[0], temp_pos[1] + 1)) == True and find_move(dir, temp_pos) == True:
                    make_move(dir, temp_pos)
                    make_move(dir, (temp_pos[0], temp_pos[1] + 1))
            elif grid[temp_pos[0]][temp_pos[1]] == ']':
                if find_move(dir, (temp_pos[0], temp_pos[1] - 1)) == True and find_move(dir, temp_pos) == True:
                    make_move(dir, temp_pos)
                    make_move(dir, (temp_pos[0], temp_pos[1] - 1))

            if grid[temp_pos[0]][temp_pos[1]] == '.':
                grid[temp_pos[0]][temp_pos[1]] = grid[pos[0]][pos[1]]
                grid[pos[0]][pos[1]] = '.'
                pos = temp_pos

        return pos

    #Separate grid and moves
    nl = False
    for i in data:
        if len(i) == 0:
            nl = True
            continue
        if not nl:
            grid.append(list(i))
        else:
            moves.extend(i)

    new_grid = []
    for i in grid:
        temp = []
        for index, _ in enumerate(i):
            if i[index] == '#':
                temp.extend('#')
                temp.extend('#')
            elif i[index] == 'O':
                temp.extend('[')
                temp.extend(']')
            elif i[index] == '.':
                temp.extend('.')
                temp.extend('.')
            elif i[index] == '@':
                temp.extend('@')
                temp.extend('.')
        new_grid.append(temp)

    grid = new_grid
    pretty_print(grid)

    #Get starting location
    for index, i in enumerate(grid):
        if '@' in i:
            pos = (index, i.index('@'))
            break

    for i in moves:
        pos = make_move(i, pos)

    gps = 0
    for y, j in enumerate(grid):
        for x, k in enumerate(j):
            if grid[y][x] == '[':
                gps += (y*100)+x

    #pprint.pprint(grid)
    print(gps)

def day_15_recurse():
    data = read_AoC_file_individual("15.txt")
    grid = []
    moves = []
    dirs = {'>': (0,1), '<': (0,-1), '^': (-1,0), 'v': (1,0)}

    def make_move(dir, pos):
        temp_pos = (pos[0] + dirs[dir][0], pos[1] + dirs[dir][1])
        if grid[temp_pos[0]][temp_pos[1]] == '#':
            return pos
        elif grid[temp_pos[0]][temp_pos[1]] == 'O':
            make_move(dir, temp_pos)

        if grid[temp_pos[0]][temp_pos[1]] == '.':
            grid[temp_pos[0]][temp_pos[1]] = grid[pos[0]][pos[1]]
            grid[pos[0]][pos[1]] = '.'
            pos = temp_pos

        return pos

    #Separate grid and moves
    nl = False
    for i in data:
        if len(i) == 0:
            nl = True
            continue
        if not nl:
            grid.append(list(i))
        else:
            moves.extend(i)

    #Get starting location
    for index, i in enumerate(grid):
        if '@' in i:
            pos = (i.index('@'), index)
            break

    for i in moves:
        #print(i)
        pos = make_move(i, pos)
        #pprint.pprint(grid)
        #print(pos)

    gps = 0
    for y, j in enumerate(grid):
        for x, k in enumerate(j):
            if grid[y][x] == 'O':
                gps += (y*100)+x

    pprint.pprint(grid)
    print(gps)

def day_15():
    data = read_AoC_file_individual("15.txt")
    grid = []
    moves = []
    dirs = {'>': (0,1), '<': (0,-1), '^': (-1,0), 'v': (1,0)}

    def make_move(grid, dir, pos):
        temp_pos = (pos[0] + dirs[dir][0], pos[1] + dirs[dir][1])
        if grid[temp_pos[0]][temp_pos[1]] == '.':
            return (pos[0]+dirs[dir][0], pos[1]+dirs[dir][1]), grid
        elif grid[temp_pos[0]][temp_pos[1]] == '#':
            return pos, grid
        else:
            crates = 0
            for _ in range(100):
                if grid[temp_pos[0]][temp_pos[1]] == 'O':
                    grid[temp_pos[0]][temp_pos[1]] = '.'
                    temp_pos = (temp_pos[0] + dirs[dir][0], temp_pos[1] + dirs[dir][1])
                    crates += 1
                elif grid[temp_pos[0]][temp_pos[1]] == '#':
                    temp_pos = (temp_pos[0] + dirs[dir][0] * -1, temp_pos[1] + dirs[dir][1] * -1)
                    break
                else:
                    break

            while crates > 0:
                grid[temp_pos[0]][temp_pos[1]] = 'O'
                crates -= 1
                temp_pos = (temp_pos[0]+dirs[dir][0]*-1, temp_pos[1]+dirs[dir][1]*-1)
            return temp_pos, grid

    #Separate grid and moves
    nl = False
    for i in data:
        if len(i) == 0:
            nl = True
            continue
        if not nl:
            grid.append(list(i))
        else:
            moves.extend(i)

    #Get starting location
    for index, i in enumerate(grid):
        if '@' in i:
            pos = (i.index('@'), index)
            grid[pos[0]][pos[1]] = '.'
            break

    for i in moves:
        #print(i)
        pos, grid = make_move(grid, i, pos)
        grid[pos[0]][pos[1]] = '@'
        #pprint.pprint(grid)
        grid[pos[0]][pos[1]] = '.'
        #print(pos)

    gps = 0
    for y, j in enumerate(grid):
        for x, k in enumerate(j):
            if grid[y][x] == 'O':
                gps += (y*100)+x

    pprint.pprint(grid)
    print(gps)

def day_14_part_2():
    import matplotlib.pyplot as plt
    from scipy.ndimage import label
    data = read_AoC_file_split("14.txt")
    robots = []
    width = 101
    height = 103
    num_seconds = 10000

    for i in data:
        pos_x, pos_y = i[0][2:].split(",")
        vel_x, vel_y = i[1][2:].split(',')
        robots.append([int(pos_x), int(pos_y), int(vel_x), int(vel_y)])

    for j in range(1, num_seconds):
        if j % 2000 == 0: print(j)
        grid = [[0] * height for _ in range(width)]
        for pos_x, pos_y, vel_x, vel_y in robots:
            final_x = (vel_x * j + pos_x) % width
            final_y = (vel_y * j + pos_y) % height
            grid[final_x][final_y] += 1

        img = np.array(grid)
        if j == 8050:
            plt.imshow(img, cmap='gray')
            plt.savefig(os.path.join(os.getcwd(), "Day_14_images", f"{j}.png"))
            plt.show()
        img = (img > 0).astype(int)
        labeled_array, num_features = label(img)
        component_sizes = np.bincount(labeled_array.ravel())
        largest_component_size = component_sizes[1:].max()
        if largest_component_size > 15:
            print(f"Connected component size {largest_component_size} at time {j}")

        #plt.savefig(os.path.join(os.getcwd(), "Day_14_images", f"{j}.png"))

    #print(q1, q2, q3, q4)

def day_14():
    data = read_AoC_file_split("14.txt")
    robots = []
    width = 101
    height = 103
    mid_x = math.floor(width/2)
    mid_y = math.floor(height/2)
    num_seconds = 100
    q1 = q2 = q3 = q4 = 0
    for i in data:
        pos_x, pos_y = i[0][2:].split(",")
        vel_x, vel_y = i[1][2:].split(',')
        robots.append([int(pos_x), int(pos_y), int(vel_x), int(vel_y)])

    for pos_x, pos_y, vel_x, vel_y in robots:
        final_x = (vel_x * num_seconds + pos_x) % width
        final_y = (vel_y * num_seconds + pos_y) % height
        if final_x == mid_x or final_y == mid_y:
            continue
        elif final_x < mid_x:
            if final_y < mid_y:
                q1 += 1
            else:
                q2 += 1
        else:
            if final_y < mid_y:
                q3 += 1
            else:
                q4 += 1

    #print(q1, q2, q3, q4)
    print(q1 * q2 * q3 * q4)

def day_13_part_2():
    from sympy import symbols, Eq, linsolve, Integer
    data = read_AoC_file_split("13.txt")
    total = 0

    for index, value in enumerate(data):
        if index % 4 != 0:
            continue
        A_x = int(data[index][2][2:-1])
        A_y = int(data[index][3][2:])
        B_x = int(data[index+1][2][2:-1])
        B_y = int(data[index+1][3][2:])
        prize_x = int(data[index+2][1][2:-1]) + 10000000000000
        prize_y = int(data[index+2][2][2:]) + 10000000000000

        x,y = symbols('x y', integer = True)
        eq1 = Eq(A_x * x + B_x * y, prize_x)
        eq2 = Eq(A_y * x + B_y * y, prize_y)
        solutions = list(linsolve([eq1, eq2], (x,y)))

        for solution in solutions:
            if all(isinstance(item, Integer) for item in solution):
                total += solution[0]*3 + solution[1]

    print(total)

def day_13():
    from functools import lru_cache

    @lru_cache(None)
    def one_round(p_x, p_y, A_x, A_y, B_x, B_y, butt_A, butt_B):
        if p_x == 0 and p_y == 0:
            return (butt_A*3) + butt_B
        elif butt_A > 99 and butt_B > 99:
            return 1000
        elif butt_A > 99:
            return one_round(p_x - B_x, p_y - B_y, A_x, A_y, B_x, B_y, butt_A, butt_B+1)
        elif butt_B > 99:
            return one_round(p_x - A_x, p_y - A_y, A_x, A_y, B_x, B_y, butt_A + 1, butt_B)
        else:
            return min(one_round(p_x - A_x, p_y - A_y, A_x, A_y, B_x, B_y, butt_A + 1, butt_B), one_round(p_x - B_x, p_y - B_y, A_x, A_y, B_x, B_y, butt_A, butt_B+1))

    data = read_AoC_file_split("13.txt")
    total = 0
    for index, value in enumerate(data):
        if index % 4 != 0:
            continue
        A_x = int(data[index][2][2:-1])
        A_y = int(data[index][3][2:])
        B_x = int(data[index+1][2][2:-1])
        B_y = int(data[index+1][3][2:])
        prize_x = int(data[index+2][1][2:-1])
        prize_y = int(data[index+2][2][2:])

        best_solution = one_round(prize_x, prize_y, A_x, A_y, B_x, B_y, 0, 0 )
        if best_solution == 1000:
            continue
        else:
            total += best_solution

    print(total)

def day_12_part2():
    from copy import deepcopy
    data = read_AoC_file_individual("12.txt")

    def run_BFS(grid, y, x, search, seen):
        y_lim = len(grid)
        x_lim = len(grid[0])
        dirs = [[0,1],[0,-1],[1,0],[-1,0]]
        sides = 0
        area = 0
        queue = [(y,x)]

        while queue:
            loc = queue.pop(0)
            if loc in seen:
                continue
            seen.add(loc)

            sides += check_corners(grid, loc[0], loc[1], search)

            if grid[loc[0]][loc[1]] == search:
                area += 1

            for i in dirs:
                neighbor = (i[0]+loc[0], i[1]+loc[1])
                if 0 <= neighbor[0] < y_lim and 0 <= neighbor[1] < x_lim and neighbor not in seen and grid[neighbor[0]][neighbor[1]] == search:
                    queue.append(neighbor)

        return area, sides

    def check_corners(grid, y, x, search):
        y_lim = len(grid)
        x_lim = len(grid[0])
        no_move = set()
        num_corners = 0
        dirs = [(0,1), (0,-1), (1,0), (-1,0), (1,1), (1,-1), (-1,1), (-1,-1)]
        kernel = [['T','T','T'],
                  ['T','T','T'],
                  ['T','T','T']]
        if y == 0:
            kernel[0][0] = 'F'
            kernel[0][1] = 'F'
            kernel[0][2] = 'F'
            no_move.update([(-1,0),(-1,1),(-1,-1)])
        if x == 0:
            kernel[0][0] = 'F'
            kernel[1][0] = 'F'
            kernel[2][0] = 'F'
            no_move.update([(0, -1), (1, -1), (-1, -1)])
        if y == y_lim-1:
            kernel[2][0] = 'F'
            kernel[2][1] = 'F'
            kernel[2][2] = 'F'
            no_move.update([(1, 0), (1, 1), (1, -1)])
        if x == x_lim-1:
            kernel[0][2] = 'F'
            kernel[1][2] = 'F'
            kernel[2][2] = 'F'
            no_move.update([(0, 1), (1, 1), (-1, 1)])

        for i in dirs:
            if i in no_move:
                continue
            if grid[i[0] + y][i[1] + x] != search and grid[i[0] + y][i[1] + x] != '.':
                kernel[1+i[0]][1+i[1]] = 'F'

        if kernel[0][0] == 'F' and kernel[1][0] == 'F' and kernel[0][1] == 'F':
            num_corners += 1
        if kernel[0][1] == 'F' and kernel[0][2] == 'F' and kernel[1][2] == 'F':
            num_corners += 1
        if kernel[1][2] == 'F' and kernel[2][2] == 'F' and kernel[2][1] == 'F':
            num_corners += 1
        if kernel[2][0] == 'F' and kernel[1][0] == 'F' and kernel[2][1] == 'F':
            num_corners += 1

        #Inner corners
        if kernel[0][0] == 'F' and kernel[1][0] == 'T' and kernel[0][1] == 'T':
            num_corners += 1
        if kernel[0][1] == 'T' and kernel[0][2] == 'F' and kernel[1][2] == 'T':
            num_corners += 1
        if kernel[1][2] == 'T' and kernel[2][2] == 'F' and kernel[2][1] == 'T':
            num_corners += 1
        if kernel[2][0] == 'F' and kernel[1][0] == 'T' and kernel[2][1] == 'T':
            num_corners += 1

        #Cross corners
        if kernel[0][0] == 'T' and kernel[1][0] == 'F' and kernel[0][1] == 'F':
            num_corners += 1
        if kernel[0][1] == 'F' and kernel[0][2] == 'T' and kernel[1][2] == 'F':
            num_corners += 1
        if kernel[1][2] == 'F' and kernel[2][2] == 'T' and kernel[2][1] == 'F':
            num_corners += 1
        if kernel[2][0] == 'T' and kernel[1][0] == 'F' and kernel[2][1] == 'F':
            num_corners += 1

        return num_corners

    tot_price = 0
    seen = set()
    for y, i in enumerate(data):
        for x, j in enumerate(i):
            if j != '.' and (y,x) not in seen:
                a, b = run_BFS(data,y,x,j,seen)
                tot_price += a * b

    #893802
    print(tot_price)

def day_12():
    data = read_AoC_file_individual("12.txt")

    def run_BFS(grid, y, x, search):
        y_lim = len(grid)
        x_lim = len(grid[0])
        dirs = [[0,1],[0,-1],[1,0],[-1,0]]
        seen = set()
        perimeter = 0
        area = 0
        queue = [(y,x)]

        while queue:
            loc = queue.pop(0)
            seen.add(loc)
            if grid[loc[0]][loc[1]] == search:
                grid[loc[0]][loc[1]] = '.'
                area += 1
            for i in dirs:
                neighbor = (i[0]+loc[0], i[1]+loc[1])
                if neighbor in seen or neighbor in queue:
                    continue
                if i[0]+loc[0] >= 0 and i[0]+loc[0] < y_lim and i[1]+loc[1] >= 0 and i[1]+loc[1] < x_lim:
                    if grid[neighbor[0]][neighbor[1]] == search:
                        queue.append(neighbor)
                    else:
                        perimeter += 1
                else:
                    perimeter += 1

        return area, perimeter

    tot_price = 0
    for y, i in enumerate(data):
        for x, j in enumerate(i):
            if j != '.':
                 a,b = run_BFS(data,y,x,j)
                 tot_price += a * b

    print(tot_price)

def day_11_part2():
    from functools import lru_cache
    data = read_AoC_file_split("11.txt", convert=True)
    data = data[0]

    @lru_cache(None)
    def blink(blink_num, stone):
        new_data = []
        if stone == 0:
            new_data.append(1)
        elif len(str(stone)) % 2 == 0:
            temp_string = str(stone)
            new_data.append(int(temp_string[:len(temp_string)//2]))
            new_data.append(int(temp_string[len(temp_string)//2:]))
        else:
            new_data.append(stone*2024)

        if blink_num == 75:
            return len(new_data)
        else:
            return sum(blink(blink_num+1, j) for j in new_data)

    tot_len = 0
    for k in data:
        tot_len += blink(1, k)

    print(tot_len)

def day_11():
    data = read_AoC_file_split("11.txt", convert=True)
    data = data[0]

    for j in range(25):
        new_data = []
        for i in data:
            if i == 0:
                new_data.append(1)
            elif len(str(i)) % 2 == 0:
                temp_string = str(i)
                new_data.append(int(temp_string[:len(temp_string)//2]))
                new_data.append(int(temp_string[len(temp_string)//2:]))
            else:
                new_data.append(i*2024)
        data = new_data

    print(len(data))

def day_10_part2():
    data = read_AoC_file_individual("10.txt", True)
    def get_initial_queue(grid, y, x):
        y_lim = len(grid)
        x_lim = len(grid[0])
        coords = []
        if y + 1 < y_lim:
            if grid[y+1][x] == 1:
                coords.append((y+1, x))
        if y - 1 >= 0:
            if grid[y-1][x] == 1:
                coords.append((y-1, x))
        if x + 1 < x_lim:
            if grid[y][x+1] == 1:
                coords.append((y, x+1))
        if x - 1 >= 0:
            if grid[y][x-1] == 1:
                coords.append((y, x-1))
        return coords

    def run_BFS(grid, y, x):
        y_lim = len(grid)
        x_lim = len(grid[0])
        dirs = [[0,1],[0,-1],[1,0],[-1,0]]
        #seen = set()
        trails = 0
        queue = get_initial_queue(grid, y, x)

        while queue:
            loc = queue.pop(0)
            #seen.add(loc)
            if grid[loc[0]][loc[1]] == 9:
                trails += 1
                continue
            for i in dirs:
                neighbor = (i[0]+loc[0], i[1]+loc[1])
                #if neighbor in seen or neighbor in queue:
                #    continue
                if i[0]+loc[0] >= 0 and i[0]+loc[0] < y_lim and i[1]+loc[1] >= 0 and i[1]+loc[1] < x_lim:
                    if grid[neighbor[0]][neighbor[1]] == grid[loc[0]][loc[1]]+1:
                        queue.append(neighbor)

        return trails

    tot_trails = 0
    for y, i in enumerate(data):
        for x, j in enumerate(i):
            if j == 0:
                tot_trails += run_BFS(data,y,x)

    print(tot_trails)

def day_10():
    data = read_AoC_file_individual("10_1.txt", True)
    def get_initial_queue(grid, y, x):
        y_lim = len(grid)
        x_lim = len(grid[0])
        coords = []
        if y + 1 < y_lim:
            if grid[y+1][x] == 1:
                coords.append((y+1, x))
        if y - 1 >= 0:
            if grid[y-1][x] == 1:
                coords.append((y-1, x))
        if x + 1 < x_lim:
            if grid[y][x+1] == 1:
                coords.append((y, x+1))
        if x - 1 >= 0:
            if grid[y][x-1] == 1:
                coords.append((y, x-1))
        return coords

    def run_BFS(grid, y, x):
        y_lim = len(grid)
        x_lim = len(grid[0])
        dirs = [[0,1],[0,-1],[1,0],[-1,0]]
        seen = set()
        trails = 0
        queue = get_initial_queue(grid, y, x)

        while queue:
            loc = queue.pop(0)
            seen.add(loc)
            if grid[loc[0]][loc[1]] == 9:
                trails += 1
                continue
            for i in dirs:
                neighbor = (i[0]+loc[0], i[1]+loc[1])
                if neighbor in seen or neighbor in queue:
                    continue
                if i[0]+loc[0] >= 0 and i[0]+loc[0] < y_lim and i[1]+loc[1] >= 0 and i[1]+loc[1] < x_lim:
                    if grid[neighbor[0]][neighbor[1]] == grid[loc[0]][loc[1]]+1:
                        queue.append(neighbor)

        return trails

    tot_trails = 0
    for y, i in enumerate(data):
        for x, j in enumerate(i):
            if j == 0:
                tot_trails += run_BFS(data,y,x)

    print(tot_trails)

def day_9_part2():
    from itertools import repeat
    data = read_digit_string("9.txt")
    print(sum(data))
    disk = [0] * sum(data)
    files = data[::2]
    free_space = data[1::2]

    space_blocks = []
    checksum = 0
    last_position = 0
    file_index = 0
    for i, j in zip(files, free_space):
        disk[last_position:last_position+i] = repeat(file_index, i)
        file_index += 1
        last_position += i
        space_blocks.append([last_position, j])
        last_position += j

    disk[last_position:last_position + files[-1]] = repeat(file_index, files[-1])

    end_index = len(files)
    for k in reversed(files):
        end_index -= 1
        if end_index % 200 == 0: print(end_index)
        alloc = -1
        space_blocks = [q for q in space_blocks if q[1] != 0]
        break_point = disk.index(end_index)
        for index, q in enumerate(space_blocks):
            if break_point < q[0]:
                break
            if q[1] >= k:
                alloc = q[0]
                space_blocks[index][0] = q[0]+k
                space_blocks[index][1] = q[1]-k
                break

        if alloc == -1:
            continue
        else:
            end_loc = disk.index(end_index)
            if end_loc < alloc:
                break
            disk[alloc:alloc+k] = repeat(end_index, k)
            disk[end_loc:end_loc+k] = repeat(0, k)

    for index, s in enumerate(disk):
        checksum += s*index

    print(disk)
    print(checksum)
    #6420913943576

def day_9():
    data = read_digit_string("9.txt")
    files = data[::2]
    free_space = data[1::2]

    checksum = 0
    front_index = 0
    end_index = len(files)
    position = 0
    back_file_left = 0
    test_string = []
    while files:
        temp_file = files.pop(0)
        for i in range(temp_file):
            checksum += position*front_index
            position += 1
        front_index += 1
        temp_free = free_space.pop(0)
        for j in range(temp_free):
            if back_file_left == 0 and not files:
                break
            elif back_file_left == 0 and files:
                back_file_left = files.pop()
                end_index -= 1
            checksum += position*end_index
            back_file_left -= 1
            position += 1

    if back_file_left > 0:
        for k in range(back_file_left):
            checksum += position*end_index

    print(checksum)

def day_8_part_2():
    import itertools
    def get_coords(p1,p2,lim):
        new_nodes = []
        new_nodes.append(p1)
        stop = False
        slope_y = p1[0]-p2[0]
        slope_x = p1[1]-p2[1]
        y = p1[0]
        x = p1[1]
        while not stop:
            y += slope_y
            x += slope_x
            if 0 <= y < lim and 0 <= x < lim:
                new_nodes.append((y,x))
            else:
                stop = True

        return new_nodes

    data = np.array(read_AoC_file_individual("8.txt"))
    nodes = np.zeros(shape=[len(data), len(data)])

    symbols = list(np.unique(data))
    symbols.remove('.')

    for i in symbols:
        coords = []
        locs = zip(*np.where(data == i))
        for y, x in locs:
            coords.append((y, x))

        for j, k in itertools.combinations(coords, 2):
            new_nodes = get_coords(j, k, len(data))
            for z in new_nodes:
                    nodes[z] = 1
            new_nodes = get_coords(k, j, len(data))
            for z in new_nodes:
                    nodes[z] = 1

    print(nodes)
    print(np.sum(nodes))

def day_8():
    import itertools
    def get_coords(p1,p2,lim):
        y = p1[0]+(p1[0]-p2[0])
        x = p1[1]+(p1[1]-p2[1])
        if 0 <= y < lim and 0 <= x < lim:
            return (y,x)
        else:
            return [-1,-1]

    data = np.array(read_AoC_file_individual("8.txt"))
    nodes = np.zeros(shape=[len(data), len(data)])

    symbols = list(np.unique(data))
    symbols.remove('.')

    for i in symbols:
        coords = []
        locs = zip(*np.where(data == i))
        for y, x in locs:
            coords.append((y,x))

        for j, k in itertools.combinations(coords, 2):
            y, x = get_coords(j, k, len(data))
            if y != -1:
                nodes[y,x] = 1
            y, x = get_coords(k, j, len(data))
            if y != -1:
                nodes[y,x] = 1

    print(nodes)
    print(np.sum(nodes))

def day_7_part2():
    from itertools import product

    data = read_AoC_file_split("7.txt")
    operators = ['+', '*', "|"]
    answers = []

    for i in data:
        answer = int(i[0][:-1])
        nums = [x for x in i[1:]]
        combinations = list(product(operators, repeat=len(nums)-1))
        stop = False

        for combo in combinations:
            if stop:
                break

            if combo[0] == "|":
                total = nums[0]+nums[1]
            else:
                total = eval(f"{nums[0]}{combo[0]}{nums[1]}")

            for j, k in zip(nums[2:], combo[1:]):
                if k == "|":
                    total = str(total)+j
                else:
                    total = eval(f"{total}{k}{j}")

            if int(total) == answer:
                answers.append(answer)
                stop = True
    print(answers)
    print(sum(answers))

def day_7():
    from itertools import product, zip_longest

    data = read_AoC_file_split("7.txt")
    operators = ['+', '*']
    answers = []

    for i in data:
        answer = int(i[0][:-1])
        nums = [x for x in i[1:]]
        combinations = list(product(operators, repeat=len(nums)-1))
        stop = False

        for combo in combinations:
            if stop:
                break

            total = eval(f"{nums[0]}{combo[0]}{nums[1]}")
            for j, k in zip(nums[2:], combo[1:]):
                total = eval(f"{total}{k}{str(j)}")
            if total == answer:
                answers.append(answer)
                stop = True
    print(sum(answers))

def day_6_part_2():
    data = read_AoC_file_individual("6.txt")
    startpos = (0, 0)
    for iy, row in enumerate(data):
        for ix, val in enumerate(row):
            if val not in '#.':
                startpos = (iy, ix)
                break

    ROTATE = {
        (0, 1): (1, 0), (-1, 0): (0, 1), (1, 0): (0, -1), (0, -1): (-1, 0),
    }

    def walk(xpos: tuple[int, int]) -> set[tuple[int, int]]:
        pos = startpos
        dirn = (-1, 0)
        been, stops = set(), set()

        while True:
            npos = pos[0] + dirn[0], pos[1] + dirn[1]
            if npos[0] < 0 or npos[0] >= len(data) or npos[1] < 0 \
                    or npos[1] >= len(data[0]):
                break

            if npos == xpos or data[npos[0]][npos[1]] == '#':
                if (stopkey := (pos, dirn)) in stops:
                    return set()
                stops.add(stopkey)
                dirn = ROTATE[dirn]
            else:
                been.add(pos := npos)

        return been

    p1been = walk((-1, -1))
    print('P1 = ', len(p1been))
    print('P2 = ', sum(not walk(pos) for pos in p1been))

def day_6():
    import sys

    np.set_printoptions(threshold=sys.maxsize)
    data = read_AoC_file_individual("6.txt")
    grid = np.array(data)

    transitions = {'up': 'right', 'right': 'down', 'down': 'left', 'left': 'up'}
    y, x = np.where(grid == "^")
    stop = False
    direction = "up"
    grid[y, x] = "!"

    while not stop:
        if direction == "up":
            pounds = np.where(grid[:, x] == "#")[0]
            try:
                new_y = (max(pounds[pounds < y])) + 1
            except ValueError as e:
                grid[0:int(y),x] = "!"
                stop = True
                break

            grid[int(new_y):int(y), x] = "!"
            y = new_y
            direction = transitions[direction]

        elif direction == "down":
            pounds = np.where(grid[:, x] == "#")[0]
            try:
                new_y = (min(pounds[pounds > y]))-1
            except ValueError as e:
                grid[int(y):, x] = "!"
                stop = True
                break

            grid[int(y):int(new_y)+1, x] = "!"
            y = new_y
            direction = transitions[direction]


        elif direction == "left":
            pounds = np.where(grid[y, :] == "#")[0]
            try:
                new_x = (max(pounds[pounds < x])) + 1
            except ValueError as e:
                grid[y, 0:int(x)] = "!"
                stop = True
                break

            grid[y, int(new_x):int(x)] = "!"
            x = new_x
            direction = transitions[direction]

        elif direction == "right":
            pounds = np.where(grid[y, :] == "#")[0]
            try:
                new_x = (min(pounds[pounds > x])) - 1
            except ValueError as e:
                grid[y, int(x):] = "!"
                stop = True
                break

            grid[y, int(x):int(new_x)+1] = "!"
            x = new_x
            direction = transitions[direction]

    print(grid)
    print(np.count_nonzero(grid == "!"))

if __name__ == "__main__":
    np.set_printoptions(
        precision=2,  # Number of decimal places
        threshold=None,  # Total number of elements to display (None shows all)
        linewidth=1000,  # Width of the output before wrapping
        suppress=True  # Suppress scientific notation for small numbers
    )

    #day_16_paths()
    day_17_part_2()
