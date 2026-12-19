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

class TreeNode:
    _registry = {}

    def __init__(self, name, child_value=0):
        self.name = name
        self.children = []
        self.parent = []
        self.child_values = {}
        TreeNode._registry[name] = self

    @classmethod
    def exists(cls, name):
        return name in cls._registry

    @classmethod
    def get_or_create(cls, name):
        if name in cls._registry:
            return cls._registry[name]
        else:
            return cls(name)

    def insert_below(self, new_node, value):
        new_node.parent.append(self)
        self.children.append(new_node)
        self.child_values[new_node.name] = value

def treeWalk(node, bags):
    if node.parent:
        for parent in node.parent:
            bags.add(parent.name)
            bags = treeWalk(parent, bags)
    return bags

def treeWalkCount(node, count):
    if node.children:
        for child in node.children:
            count *= child.child_values[node.name]
            count = treeWalkCount(child, count)
    return count

def parse(raw: str):
    return lines(raw)


def part1(data):
    TreeNode._registry = {}
    for i in data:
        parent, child = i.split(" bags contain ")
        parent_node = TreeNode.get_or_create(parent)

        children = child.split(", ") 
        for j in children:
            value, name, _ = scan("{} {} bag{}", j)
            if value == "no":
                continue
            else:
                child_name = " ".join(j.split(" ")[1:3])
                child_node = TreeNode.get_or_create(child_name)
                parent_node.insert_below(child_node, value)

    bags = set()
    bag = TreeNode.get_or_create("shiny gold")

    bags = treeWalk(bag, bags)

    return len(bags)


def part2(data):
    TreeNode._registry = {}
    for i in data:
        parent, child = i.split(" bags contain ")
        parent_node = TreeNode.get_or_create(parent)

        children = child.split(", ") 
        for j in children:
            value, name, _ = scan("{} {} bag{}", j)
            if value == "no":
                continue
            else:
                child_name = " ".join(j.split(" ")[1:3])
                child_node = TreeNode.get_or_create(child_name)
                parent_node.insert_below(child_node, value)

    count = 1
    bag = TreeNode.get_or_create("shiny gold")
    print(TreeNode.get_or_create("dark red").child_values)
    count = treeWalkCount(bag, count)

    return count


if __name__ == "__main__":
    # Fill in the example answers from the puzzle text, e.g. expected=(514579, None)
    run(parse, part1, part2, expected=(None, None))
