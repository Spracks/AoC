import numpy as np

def read_AoC_file(name, convert = True):
    temp = open(name, 'r')
    data = temp.read().splitlines()
    if convert:
        data = [int(x) for x in data if x != ''] #otherwise each line is a string
    return data

hill = read_AoC_file('12.txt', False)
hill = [list(i) for i in hill]
hill = np.pad(np.array(hill), pad_width=1, mode="constant", constant_values='~')
end = np.concatenate(np.where(hill == 'E'))
hill[np.where(hill == 'E')] = "z"

visited = np.ones(shape=(np.shape(hill)))
visited[1:-1,1:-1] = 0

cur = np.concatenate(np.where(hill =='S'))

visited[cur[0],cur[1]] = 1
hill[cur[0],cur[1]] = 'a'

goal = False
queue = []
steps = 0

## key=lambda x: int(x[3])
## sorted(unsorted_list, key = lambda x: int(x[3]))

while goal == False:

    #Explore adjacent squares and add unseen squares to the queue
    if ord(hill[cur[0]+1,cur[1]]) - ord(hill[cur[0],cur[1]]) <= 1 and visited[cur[0]+1,cur[1]] == 0:
        if hill[cur[0]+1,cur[1]] == 'a':
            queue.append([cur[0]+1, cur[1], 0])
        else:
            queue.append([cur[0]+1,cur[1],steps+1])
        visited[cur[0]+1, cur[1]] = 1
    if ord(hill[cur[0]-1,cur[1]]) - ord(hill[cur[0],cur[1]]) <= 1 and visited[cur[0]-1,cur[1]] == 0:
        if hill[cur[0]-1,cur[1]] == 'a':
            queue.append([cur[0]-1, cur[1], 0])
        else:
            queue.append([cur[0]-1, cur[1], steps + 1])
        visited[cur[0]-1, cur[1]] = 1
    if ord(hill[cur[0],cur[1]+1]) - ord(hill[cur[0],cur[1]]) <= 1 and visited[cur[0],cur[1]+1] == 0:
        if hill[cur[0], cur[1]+1] == 'a':
            queue.append([cur[0], cur[1]+1, 0])
        else:
            queue.append([cur[0], cur[1]+1, steps + 1])
        visited[cur[0], cur[1]+1] = 1
    if ord(hill[cur[0],cur[1]-1]) - ord(hill[cur[0],cur[1]]) <= 1 and visited[cur[0],cur[1]-1] == 0:
        if hill[cur[0], cur[1]-1] == 'a':
            queue.append([cur[0], cur[1]-1, 0])
        else:
            queue.append([cur[0], cur[1]-1, steps + 1])
        visited[cur[0], cur[1]-1] = 1

    queue = sorted(queue, key=lambda x: int(x[2]))
    cur = queue.pop(0)
    steps = cur[2]

    if cur[0] == end[0] and cur[1] == end[1]:
        goal = True
        print(steps)

#################### Part 1 ####################
'''
hill = read_AoC_file('12.txt', False)
hill = [list(i) for i in hill]
hill = np.pad(np.array(hill), pad_width=1, mode="constant", constant_values=0)
end = np.concatenate(np.where(hill == 'E'))
hill[np.where(hill == 'E')] = "z"

visited = np.ones(shape=(np.shape(hill)))
visited[1:-1,1:-1] = 0

cur = np.concatenate(np.where(hill =='S'))

visited[cur[0],cur[1]] = 1
hill[cur[0],cur[1]] = 'a'

goal = False
queue = []
steps = 0

while goal == False:

    #Explore adjacent squares and add unseen squares to the queue
    if ord(hill[cur[0]+1,cur[1]]) - ord(hill[cur[0],cur[1]]) <= 1 and visited[cur[0]+1,cur[1]] == 0:
        queue.append([cur[0]+1,cur[1],steps+1])
        visited[cur[0]+1, cur[1]] = 1
    if ord(hill[cur[0]-1,cur[1]]) - ord(hill[cur[0],cur[1]]) <= 1 and visited[cur[0]-1,cur[1]] == 0:
        queue.append([cur[0]-1,cur[1],steps+1])
        visited[cur[0]-1, cur[1]] = 1
    if ord(hill[cur[0],cur[1]+1]) - ord(hill[cur[0],cur[1]]) <= 1 and visited[cur[0],cur[1]+1] == 0:
        queue.append([cur[0],cur[1]+1,steps+1])
        visited[cur[0], cur[1]+1] = 1
    if ord(hill[cur[0],cur[1]-1]) - ord(hill[cur[0],cur[1]]) <= 1 and visited[cur[0],cur[1]-1] == 0:
        queue.append([cur[0],cur[1]-1,steps+1])
        visited[cur[0], cur[1]-1] = 1

    #print(queue)
    cur = queue.pop(0)
    steps = cur[2]

    if cur[0] == end[0] and cur[1] == end[1]:
        goal = True
        print(steps)
'''