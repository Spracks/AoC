class Directory(object):
    def __init__(self, name, parent):
        self.size = 0
        self.name = name
        self.children = []
        self.files = []
        self.parent = parent

    def add_child(self, obj):
        self.children.append(obj)

    def add_file(self, file):
        self.files.append(file)

def read_AoC_file(name, convert = True):
    temp = open(name, 'r')
    data = temp.read().splitlines()
    if convert:
        data = [int(x) for x in data if x != ''] #otherwise each line is a string
    return data

def propogate(dirs, size, parent):
    while parent != 'root-/' and parent != 'root':
        dirs[parent].size += int(size)
        parent = dirs[parent].parent

seven = read_AoC_file('7.txt', False)

dirs = {"root": Directory("root", None)}
currentDir = dirs["root"].name
counter = 0
file_sum = 0

for i in seven:
    j = i.split()
    if j[0] == "$":
        if j[1] == "cd":
            if j[2] == "..":
                currentDir = dirs[currentDir].parent
            else:
                if j[2] in dirs:
                    currentDir = dirs[j[2]].name
                else:
                    dirs[dirs[currentDir].name + "-" + j[2]] = Directory(dirs[currentDir].name + "-" + j[2], currentDir)
                    if dirs[currentDir].name + "-" + j[2] not in dirs[currentDir].children:
                        dirs[currentDir].children.append(dirs[currentDir].name + "-" + j[2])
                    currentDir = dirs[currentDir].name + "-" + j[2]
        elif j[1] == "ls":
            pass
    elif j[0] == "dir":
        dirs[dirs[currentDir].name + "-" + j[1]] = Directory(dirs[currentDir].name + "-" + j[1], currentDir)
        dirs[currentDir].children.append(dirs[currentDir].name + "-" + j[1])
    elif j[0].isnumeric():
        dirs[currentDir].files.append([int(j[0]),j[1]])
        dirs[currentDir].size += int(j[0])
        file_sum += int(j[0])
        if currentDir != "/":
            propogate(dirs, j[0], dirs[currentDir].parent)

totals = []

for k,v in dirs.items():
    totals.append(v.size)
print(totals)
#totals = totals[1:]

total = sum(totals)
print(total)
print(file_sum)

print(sum(filter(lambda x: x < 100000, totals)))

space = 30000000 - (70000000 - file_sum)
print(space)
best = file_sum

for k in totals:
    if k-space < best and k-space > 0:
        best = k

print("Best: " + str(best))

