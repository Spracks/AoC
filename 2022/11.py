import numpy as np
import math
import operator

def read_AoC_file(name, convert = True):
    temp = open(name, 'r')
    data = temp.read().splitlines()
    if convert:
        data = [int(x) for x in data if x != ''] #otherwise each line is a string
    return data

class Monkey(object):
    def __init__(self, name):
        self.name = name
        self.items = []
        self.operator = None
        self.op_value = None
        self.testV = None
        self.testT = None
        self.testF = None
        self.counter = 0

    def add_item(self, obj):
        self.items.append(obj)

    def add_operator(self, op):
        self.operator = op

    def add_op_value(self, op):
        self.op_value = op

    def add_test_value(self, op):
        self.testV = op

    def add_testT(self, T):
        self.testT = T

    def add_testF(self, F):
        self.testF = F

opLookup = {
    '+': operator.add,
    '-': operator.sub,
    '*': operator.mul,
}

monkeys = {}

eleven = read_AoC_file('11.txt', False)
cm = 0

#Initiate starting conditions
for i in eleven:
    i = i.strip().split(sep=" ")
    if i[0] == "Monkey":
        cm = int(i[1][0])
        monkeys[int(i[1][0])] = Monkey(int(i[1][0]))
    elif i[0] == "Starting":
        if len(i) > 2:
            for k in range(2, len(i)):
                monkeys[cm].add_item(int(i[k].replace(",", '')))
    elif i[0] == "Operation:":
        monkeys[cm].add_operator(i[4])
        if i[5] == "old":
            monkeys[cm].add_op_value(i[5])
        else:
            monkeys[cm].add_op_value(int(i[5]))
    elif i[0] == "Test:":
        monkeys[cm].add_test_value(int(i[3]))
    elif i[0] == "If" and i[1] == "true:":
        monkeys[cm].add_testT(int(i[5]))
    elif i[0] == "If" and i[1] == "false:":
        monkeys[cm].add_testF(int(i[5]))

temp = 0
monkey_mod = 1
monkey_mod = [(monkey_mod:=monkey_mod*x.testV) for z,x in monkeys.items()][-1]

for _ in range(10000):
    if _ % 100 == 0:
        print(_)
    for j in range(len(monkeys)):
        if monkeys[j].items:
            for w in monkeys[j].items:
                monkeys[j].counter += 1
                if monkeys[j].op_value == "old":
                    temp = w**2
                else:
                    temp = opLookup[monkeys[j].operator](w, monkeys[j].op_value)
                temp = temp % monkey_mod
                if temp % monkeys[j].testV == 0:
                    monkeys[monkeys[j].testT].add_item(temp)
                else:
                    monkeys[monkeys[j].testF].add_item(temp)
            monkeys[j].items = []

############### Part 1 Below
'''
for _ in range(20):
    for j in range(len(monkeys)):
        if monkeys[j].items:
            for w in monkeys[j].items:
                monkeys[j].counter += 1
                if monkeys[j].op_value == "old":
                    temp = math.floor(w**2/3)
                else:
                    temp = math.floor(opLookup[monkeys[j].operator](w, monkeys[j].op_value)/3)
                if temp % monkeys[j].testV == 0:
                    monkeys[monkeys[j].testT].add_item(temp)
                else:
                    monkeys[monkeys[j].testF].add_item(temp)
            monkeys[j].items = []
'''
counts = []
[counts.append(value.counter) for key, value in monkeys.items()]
counts.sort(reverse=True)

print(counts)
print(counts[0]*counts[1])