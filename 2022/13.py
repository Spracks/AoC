import numpy as np

def read_AoC_file(name, convert = True):
    temp = open(name, 'r')
    data = temp.read().splitlines()
    if convert:
        data = [int(x) for x in data if x != ''] #otherwise each line is a string
    return data

def get_next(lst):
    last = 0
    for i in range(len(lst)):
        if lst[i] == ']':
            for j in range(i):
                if lst[j] == '[':
                    last = j
            break
    return(lst[last+1:i], lst[:last]+lst[i+1:])

def get_list(lst):
    first = 0
    for i in range(len(lst)):
        if lst[i] == ']':
            first = i
            break
    return(lst[1:first+1])

trips = read_AoC_file('13t.txt', False)

index = 1
cur_x = []
for i in range(0,len(trips),3):
    x = trips[i]
    y = trips[i+1]
    while len(x) > 0:
        x = get_list(x)
        print(x)
    index += 1
