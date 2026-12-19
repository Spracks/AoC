import numpy as np
import pandas as pd
import scipy as sp
import matplotlib as plt

with open("18_explode_1.txt") as f:
    data = f.read()

class Node:
    def __init__(self, data, parent=None, depth=1):
        self.left = None
        self.right = None
        self.parent = None
        self.value = None
        self.parent = parent
        self.depth = depth

        if data is None:
            # new empty node for addition
            self.parent = None
        elif type(data) is list:
            # add list of nodes
            self.left = Node(data[0], self, depth + 1)
            self.right = Node(data[1], self, depth + 1)
        else:
            # add value node
            self.value = data

def part1(data: list) -> int:
    tree = Node(data[0], None)
    print(tree)

part1(data)

'''
def explode(data):
    count = 0
    for i in range(len(data)):
        if data[i] == '[':
            count += 1
        elif data[i] == ']':
            count -= 1

        if count == 5:
            break
    j = i
    while j > 0:
        if str.isdigit(data[j]):
            data[j] += data[i]
        else:
            j -= 1
    j = i
    while j < len(data):
        if str.isdigit(data[j]):
            print(data[i], data[j])
            data[j] = str(int(data[i]) + int(data[j]))
        else:
            j += 1

    return data


print(explode(data))'''
