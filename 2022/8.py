import numpy as np

def read_AoC_file(name, convert = True):
    temp = open(name, 'r')
    data = temp.read().splitlines()
    if convert:
        data = [int(x) for x in data if x != ''] #otherwise each line is a string
    return data

eight = read_AoC_file('8.txt', False)

########## 8.2

e = np.array([list(x) for x in eight], dtype=int)
# print(e)
vis = np.zeros(np.shape(e), dtype=int)
vis[1:-1, 1:-1] = 1

for i in range(np.shape(e)[0]):
    for j in range(np.shape(e)[1]):
        counts = 1
        count = 0
        # check up
        if vis[i,j] != 0:
            for k in reversed(range(i)):
                count += 1
                if e[i, j] <= e[k, j]:
                    break
            counts *= count
            count = 0
            # check down
            for k in range(i+1, np.shape(e)[1]):
                count += 1
                if e[i, j] <= e[k, j]:
                    break
            counts *= count
            count = 0
            # check left
            for k in reversed(range(j)):
                count += 1
                if e[i, j] <= e[i, k]:
                    break
            counts *= count
            count = 0
            # check right
            for k in range(j+1, np.shape(e)[0]):
                count += 1
                if e[i, j] <= e[i, k]:
                    break
            counts *= count
            count = 0
            vis[i, j] = counts

print(vis)
print(np.max(vis))