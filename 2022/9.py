import numpy as np

def read_AoC_file(name, convert = True):
    temp = open(name, 'r')
    data = temp.read().splitlines()
    if convert:
        data = [int(x) for x in data if x != ''] #otherwise each line is a string
    return data

nine = read_AoC_file('9.txt', False)

########## 9.1
def move_tail(head, tail):
    mod0 = 0
    mod1 = 0
    # Head and tail are on same tile
    if head == tail:
        return tail
    # Same column
    elif head[0] == tail[0] and abs(head[1] - tail[1]) == 2:
        if head[1] - tail[1] > 0:
            return [tail[0], head[1]-1]
        else:
            return [tail[0], head[1]+1]
    # Same row
    elif head[1] == tail[1] and abs(head[0] - tail[0]) == 2:
        if head[0] - tail[0] > 0:
            return [head[0] - 1, tail[1]]
        else:
            return [head[0] + 1, tail[1]]
    # Diagonal move
    elif abs(head[0]-tail[0])+abs(head[1]-tail[1]) >= 3:
        if head[1] - tail[1] > 0:
            mod1 += 1
        else:
            mod1 -= 1
        if head[0] - tail[0] > 0:
            mod0 += 1
        else:
            mod0 -= 1
        return [tail[0] + mod0, tail[1] + mod1]
    else:
        return tail

#vis = np.zeros((12, 12), dtype=int)
#H = [6, 6]
#T = [6, 6]

knots = []
for x in range(10):
    knots.append([500,500])

#vis = np.zeros((20,20), dtype=int)
#H = [0,0]
#T = [0,0]

vis = np.zeros((1000,1000), dtype=int)
H = [500,500]
T = [500,500]

vis[tuple(H)] = 1

for i in nine:
    move = i[0]
    for _ in range(int(i[2:])):
        H = knots[0]
        if move == "U":
            H[0] = H[0] - 1
        if move == "D":
            H[0] = H[0] + 1
        if move == "L":
            H[1] = H[1] - 1
        if move == "R":
            H[1] = H[1] + 1
        for k in range(9):
            H = knots[k]
            T = knots[k+1]
            T = move_tail(H, T)
            knots[k] = H
            knots[k+1] = T
        vis[tuple(knots[9])] = 1

print(vis)
print(np.sum(vis))