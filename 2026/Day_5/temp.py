def part1(data):
    combos = [i for r in range(1,4) for i in product(data, repeat=r)]
    nums = set()
    nums.add(0)
    for i in combos:
        num = 0
        for j in range(6):
            prev = num
            if j == 0:
                num = ops["*"](num, int(j.replace("*", "")))
            elif j == 1:
                num = ops["/"](num, int(j.replace("/", "")))
            elif j == 2:
                x, y = j.split("->")
                num = ops[">"](num, int(x), int(y))
            elif j == 3:
                num = ops["oct"](num)
            elif j == 4:
                num = ops["backspace"](num)
            else:
                num = int(str(num) + str(j))
            
            if len(num) > 4:
                num = prev
            num = int(num)
            nums.add(num)
            if num not in seen:
                starters.add(num)
            seen.add(num)
    return sum(nums)