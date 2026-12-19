import numpy as np
import re

def read_AoC_file(name, convert = True, individual=False):
    temp = open(name, 'r')

    data = temp.read().splitlines()

    if convert:
        data = [int(x) for x in data if x != ''] #otherwise each line is a string
    return data

def check_adjacent(arr):
    pass

def one():
    input = read_AoC_file("./1.txt", False)
    first = ''
    last = ''
    temp = ''
    nums = []

    for i in input:
        for j in i:
            if j.isnumeric():
                first = j
                break
        for k in reversed(i):
            if k.isnumeric():
                last = k
                break

        #print(f"{j}{k}")
        temp = j+k
        nums.append(int(temp))

    print(sum(nums))

def one_2():
    input = read_AoC_file("./1.txt", False)
    #digits = ['one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight', 'nine']
    digits= {'one': '1', 'two': '2', 'three': '3', 'four': '4', 'five': '5', 'six': '6', 'seven': '7', 'eight': '8', 'nine': '9'}

    nums = []
    f = ''
    l = ''

    for i in input:
        last_count = len(i)-1
        first = 99
        last = -1
        temp = -1
        for x in i:
            if x.isnumeric():
                first = i.find(x)
                f = x
                break
        for y in reversed(i):
            if y.isnumeric():
                last = last_count
                l = y
                break
            last_count -= 1
        for j in digits:
            temp = i.find(j)
            if temp != -1 and temp < first:
                first = temp
                f = digits[j]
            temp = i.rfind(j)
            if temp > last:
                last = temp
                l = digits[j]

        #print(f"{f}{l}")
        temp = f+l
        nums.append(int(temp))

    print(sum(nums))

def two():
    input = read_AoC_file("./2.txt", False)
    max_red = 12
    max_green = 13
    max_blue = 14
    game_count = 0
    prev = ''

    for i in input:
        game_log = {'red':[], 'blue':[], 'green':[]}
        split = re.split("[,;: ]+", i)
        for j in split:
            if j == "blue":
                game_log['blue'].append(int(prev))
            elif j == "red":
                game_log['red'].append(int(prev))
            elif j == "green":
                game_log['green'].append(int(prev))
            prev = j

        if max(game_log['blue']) <= max_blue and max(game_log['red']) <= max_red and max(game_log['green']) <= max_green:
            game_count += int(split[1])

    print(game_count)

def two_2():
    input = read_AoC_file("./2.txt", False)
    max_red = 12
    max_green = 13
    max_blue = 14
    game_count = 0
    prev = ''

    power_sum = 0

    for i in input:
        game_log = {'red':[], 'blue':[], 'green':[]}
        split = re.split("[,;: ]+", i)
        for j in split:
            if j == "blue":
                game_log['blue'].append(int(prev))
            elif j == "red":
                game_log['red'].append(int(prev))
            elif j == "green":
                game_log['green'].append(int(prev))
            prev = j

        power_sum += max(game_log['blue']) * max(game_log['red']) * max(game_log['green'])

    print(power_sum)

def check_adjacent(matrix, position):
    for dx in range(-1,2):
        for dy in range(-1,2):
            rangeX = range(0,matrix.shape[0])
            rangeY = range(0,matrix.shape[1])

            (newX,newY) = position[0]+dx, position[1]+dy

            if (newX in rangeX) and (newY in rangeY) and (not matrix[dx,dy].isdigit()) and

def three():
    input = read_AoC_file("./3t.txt", False, individual=True)
    input = [list(i) for i in input]
    input= np.pad(np.array(input), pad_width=1, mode="constant", constant_values='~')
    print(input)

    for i in range(1,len(input)-1):
        for j in range(1,len(input)-1):
            if input[i,j].isdigit():
                num = input[i,j]
                while num.isdigit():
                    #check adjacent squares
                    #if one is special char and not '.' and not '~' then break, find full number, and add to solution
                    #Find full number and replace digits with '.'
                #j is a number, check around it for special characters

                #delete whole number and replace with periods after
                #check_adjacent(input)

#one() = 54877
#one_2() = 54100
#two() = 2600
#two_2() = 86036
three()