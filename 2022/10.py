import math

import numpy as np

def read_AoC_file(name, convert = True):
    temp = open(name, 'r')
    data = temp.read().splitlines()
    if convert:
        data = [int(x) for x in data if x != ''] #otherwise each line is a string
    return data

ten = read_AoC_file('10.txt', False)

cycle = 0
register = 1
cycles = [20, 60, 100, 140, 180, 220]
strength = 0
crt = np.full((6,40),',', dtype='U1')

for i in ten:
    j = i.split(sep=" ")
    cycle += 1
    test = math.floor(cycle / 40)
    modu = (cycle % 40)
    if abs((cycle % 40) - register) <= 1:
        crt[math.floor(cycle / 40), (cycle % 40)] = "#"
    else:
        print(cycle)
        crt[math.floor(cycle / 41), (cycle % 40)] = "."
    if j[0] == "addx":
        register += int(j[1])
        cycle += 1
        if abs((cycle % 40) - register) <= 1:
            crt[math.floor(cycle/40), (cycle % 40)] = "#"
        else:
            crt[math.floor(cycle/40), (cycle % 40)] = "."

np.set_printoptions(linewidth=200)
print(np.matrix(crt))

'''
for i in ten:
    j = i.split(sep=" ")
    cycle += 1
    if cycle in cycles:
        print(cycle, register)
        strength = (cycle * register) + strength
    if j[0] == "addx":
        if cycle + 1 in cycles:
            print(cycle + 1, register)
            strength = ((cycle+1) * register) + strength
        register += int(j[1])
        cycle += 1
'''
print(strength)