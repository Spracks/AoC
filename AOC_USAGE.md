# `aoc` package reference

Everything you can use inside a solution file. The line `from aoc import *` at the top of
every `<day>.py` imports all of it, so no other imports are needed.

For the workflow (creating puzzles, running, submitting) see [USAGE.md](USAGE.md).

**Conventions**
- Grid positions are `(r, c)` = (row, column). Row 0 is the top line of the input, column 0 the
  first character.
- Directions are `(dr, dc)` steps: `N = (-1, 0)` means one row up.
- Every function has a docstring: hover over it in VS Code, or run `help(scan)` in Python.

**Contents**
1. [Parsing text](#1-parsing-text)
2. [Inspecting data](#2-inspecting-data)
3. [Grids](#3-grids)
4. [Directions and movement](#4-directions-and-movement)
5. [Grid recipes](#5-grid-recipes)
6. [Search and graphs](#6-search-and-graphs)
7. [Math and sequence helpers](#7-math-and-sequence-helpers)
8. [Input, examples and submitting from code](#8-input-examples-and-submitting-from-code)
9. [Animation](#9-animation)
10. [Standard library names included](#10-standard-library-names-included)

---

## 1. Parsing text

`raw` is the whole input as one string, exactly as `open(...).read()` returns it. Every
function below handles the trailing newline and Windows `\r\n` for you.

### Pulling out numbers and words

| Function | Example | Result |
|---|---|---|
| `ints(s)` | `ints("x=-3, y=14")` | `[-3, 14]` |
| `uints(s)` | `uints("2-4,6-8")` | `[2, 4, 6, 8]` |
| `floats(s)` | `floats("p=1.5,-2")` | `[1.5, -2.0]` |
| `words(s)` | `words("Valve AA has flow")` | `['Valve', 'AA', 'has', 'flow']` |
| `tokens(s)` | `tokens("addx -3")` | `['addx', -3]` |
| `auto(x)` | `auto("12")`, `auto("abc")` | `12`, `'abc'` |

- `ints` finds every integer anywhere in the text, including negatives. It works on one line
  or on the whole input: `ints(raw)` gives one flat list.
- **Gotcha:** `ints("2-4")` gives `[2, -4]`, reading the `-` as a minus sign. For ranges like
  `2-4`, use `uints`, which treats `-` as a separator. The viewer warns you when this applies.
- `tokens` splits on spaces, commas and semicolons, and turns numbers into ints.
- `auto` turns one piece of text into an int or float if it can, and otherwise returns the
  stripped string.

### Splitting into lines and sections

| Function | Example | Result |
|---|---|---|
| `lines(raw)` | `lines("a\nb\n")` | `['a', 'b']` |
| `paragraphs(raw)` | `paragraphs("1\n2\n\n3\n")` | `['1\n2', '3']` |
| `blocks(raw)` | `blocks("1\n2\n\n3\n")` | `[['1', '2'], ['3']]` |
| `int_lines(raw)` | `int_lines("1 2\n-3 4\n")` | `[[1, 2], [-3, 4]]` |
| `int_lines(raw, signed=False)` | `int_lines("2-4\n")` with `signed=False` | `[[2, 4]]` |

- `lines` is like `raw.splitlines()`, but never has an empty last item.
- `paragraphs` splits on blank lines, giving each section as one string. Two-section inputs
  unpack nicely: `rules, updates = paragraphs(raw)`.
- `blocks` is the same split, with each section as a list of lines.

### Grids from text

| Function | Example | Result |
|---|---|---|
| `char_grid(raw)` | `char_grid("ab\ncd\n")` | `[['a', 'b'], ['c', 'd']]` |
| `digit_grid(raw)` | `digit_grid("12\n34\n")` | `[[1, 2], [3, 4]]` |
| `grid_dict(raw)` | `grid_dict("#.\n.#\n")` | `{(0, 0): '#', (0, 1): '.', (1, 0): '.', (1, 1): '#'}` |
| `grid_dict(raw, skip=".")` | `grid_dict("#.\n.#\n", skip=".")` | `{(0, 0): '#', (1, 1): '#'}` |
| `grid_dict(raw, conv=int)` | `grid_dict("12\n", conv=int)` | `{(0, 0): 1, (0, 1): 2}` |

For most grid puzzles the `Grid` class (section 3) is more convenient than these.

### Lines with a fixed shape: `scan`

`scan(pattern, line)` is the reverse of an f-string. Write the line with `{}` wherever a value
goes, and you get the values back, with numbers already converted:

```python
scan("{} -> {}", "AA -> 12")                         # ('AA', 12)
scan("move {} from {} to {}", "move 3 from 1 to 2")  # (3, 1, 2)
n, a, b = scan("move {} from {} to {}", line)        # unpack straight into names
```

- The pattern must match the whole line, or it raises `ValueError` showing both the line and the pattern.
- The viewer report finds the shape for you when every line matches one pattern.

### Reshaping lists

| Function | Example | Result |
|---|---|---|
| `chunks(seq, n)` | `chunks([1, 2, 3, 4, 5], 2)` | `[[1, 2], [3, 4], [5]]` |
| `windows(seq, n)` | `windows([1, 2, 3, 4], 3)` | `[(1, 2, 3), (2, 3, 4)]` |
| `transpose(rows)` | `transpose(["ab", "cd"])` | `['ac', 'bd']` |
| `transpose(rows)` | `transpose([[1, 2], [3, 4]])` | `[[1, 3], [2, 4]]` |
| `flatten(nested)` | `flatten([[1, 2], [3]])` | `[1, 2, 3]` |

- `transpose` turns rows into columns. Lists of strings stay strings, and short rows are padded
  with spaces, which suits column-aligned inputs like crate stacks.
- For pairs of neighbors, `pairwise([1, 2, 3])` from the standard library gives `(1, 2), (2, 3)`.

---

## 2. Inspecting data

| Function | What it does |
|---|---|
| `view(raw)` | Prints the full viewer report: stats, the exact string `read()` returns, a line preview, a format guess, and parse suggestions with their results. Also accepts a file path. `view(raw, n=20)` previews 20 lines |
| `show(obj)` | Prints the type/shape and a short sample of anything, then **returns it unchanged** |
| `describe(obj)` | Returns the type/shape as a string, without printing |

```python
show(data)                          # → list[200] of int
                                    #     [1721, 979, 366, 299, ...]
data = show(parse(raw))             # show it and keep using it
describe([[1, 2], [3, 4, 5]])       # 'list[2] of list[2..3] of int'
```

Shape notation: `list[2..3]` means lengths vary from 2 to 3, `char` is a one-character string,
`tuple(int, str)` lists the type of each position, and `(int | str)` means a mix.

---

## 3. Grids

`Grid` wraps a 2D grid of characters (or numbers) and does all the bounds checking for you.

### Creating

```python
G = Grid(raw)              # from the puzzle text: each character is a cell
G = Grid(raw, int)         # digit grid: each cell becomes an int
G = Grid(["ab", "cd"])     # from a list of strings or a list of lists
```

### Size and cells

```python
G = Grid("#.S\n...\n.#E\n")

G.h, G.w                   # (3, 3): height (rows) and width (columns)
G[0, 2]                    # 'S'
G[1, 1] = "#"              # change a cell
G[-1, 0]                   # KeyError. Never silently wraps to the last row like a list would
G.get((-1, 0), "#")        # '#': returns the default when out of bounds
(5, 5) in G                # False: the bounds check. G.in_bounds(p) does the same
G.rows                     # the underlying list of lists: G.rows[r][c]
G.col(2)                   # ['S', '.', 'E']: one column as a list
```

### Neighbors

```python
G.neighbors4((0, 0))       # [(0, 1), (1, 0)]: up/right/down/left, only those inside the grid
G.neighbors8((1, 1))       # all 8 surrounding cells that are inside the grid
```

At an edge you simply get fewer neighbors, so there's never an IndexError.
For neighbors without a bounds check, see `neighbors4(p)` / `neighbors8(p)` in section 4.

### One move in a direction

```python
G.step((0, 0), E)          # (0, 1): the cell one move east
G.step((0, 0), N)          # None: that move would leave the grid
G.step((0, 0), SE, 2)      # (2, 2): n moves at once
G.step(pos, (1, 3))        # any offset works as a direction, e.g. 1 down + 3 right

nxt = G.step(pos, d)       # typical use: you only know pos and d
if nxt is None:
    ...                    # walked off the edge
elif G[nxt] == "#":
    ...                    # blocked
else:
    pos = nxt
```

`G.step(pos, d)` is the same as `add(pos, d) if add(pos, d) in G else None`.

### One move with wrap-around

For grids where leaving one edge brings you back on the opposite edge (the grid repeats, or
is "wrapped" around like a torus). Using the 3×3 grid above:

```python
G.wrap((0, 2), E)          # (0, 0): off the right edge, back on the left
G.wrap((0, 0), N)          # (2, 0): off the top, back on the bottom
G.wrap((0, 0), NW)         # (2, 2): diagonals wrap both ways
G.wrap((1, 1), E)          # (1, 2): inside the grid it's an ordinary move
G.wrap((0, 2), E, 4)       # (0, 0): n moves at once; wraps as many times as needed
G.wrap(pos, (1, 3))        # any offset works, e.g. 1 down + 3 right
```

It never returns `None` and never goes off the grid, so `G[G.wrap(pos, d)]` is always safe.
It's `((r + dr*n) % G.h, (c + dc*n) % G.w)`.

### Looping

```python
for p, ch in G.items():    # every cell: p = (r, c), ch = its value
    ...
for p in G.positions():    # every (r, c), row by row
    ...
```

### Searching and counting

```python
G.find("S")                # (0, 2): first position holding 'S', or None
G.find_all("#")            # [(0, 0), (2, 1)]: every position holding '#'
G.counts()                 # Counter({'.': 5, '#': 2, 'S': 1, 'E': 1})
```

### Copies, comparison, transforms

| Method | Returns |
|---|---|
| `G.copy()` | an independent copy, so changing it doesn't change `G` |
| `G == H` | True if every cell matches |
| `G.key()` | a hashable snapshot (tuple of tuples), for `seen` sets and cycle detection |
| `G.rotate_cw()` / `G.rotate_ccw()` | a new grid rotated 90° |
| `G.transpose()` | a new grid with rows and columns swapped |
| `G.flip_h()` | a new grid mirrored left-right |

### Printing

```python
print(G)                   # the grid as text
G.show({(1, 2), (2, 2)})   # prints the grid with those positions drawn as 'O'
G.show(path, "*")          # ...or any other character
```

### Without a Grid: `print_points`

Some puzzles leave you with a set of points that spell out letters:

```python
print_points({(0, 0), (0, 2), (1, 1)})
# #.#
# .#.
print_points(points, xy=True)      # if your points are (x, y) rather than (r, c)
```

---

## 4. Directions and movement

| Name | Value |
|---|---|
| `N`, `E`, `S`, `W` | `(-1, 0)`, `(0, 1)`, `(1, 0)`, `(0, -1)` |
| `NE`, `NW`, `SE`, `SW` | `(-1, 1)`, `(-1, -1)`, `(1, 1)`, `(1, -1)` |
| `DIRS4` | `[N, E, S, W]` (clockwise from up) |
| `DIRS8` | `[N, NE, E, SE, S, SW, W, NW]` |
| `DIAGS` | `[NE, SE, SW, NW]` |
| `ARROWS` | `{'^': N, '>': E, 'v': S, '<': W}` |
| `LETTER_DIRS` | `{'U': N, 'R': E, 'D': S, 'L': W, 'N': N, 'E': E, 'S': S, 'W': W}` |

| Function | Example | Result |
|---|---|---|
| `add(p, d)` | `add((2, 3), E)` | `(2, 4)` |
| `sub(a, b)` | `sub((5, 5), (2, 3))` | `(3, 2)` |
| `mul(d, k)` | `mul(E, 3)` | `(0, 3)` |
| `turn_right(d)` | `turn_right(N)` | `E` |
| `turn_left(d)` | `turn_left(N)` | `W` |
| `turn_around(d)` | `turn_around(N)` | `S` |
| `manhattan(a, b)` | `manhattan((0, 0), (3, -4))` | `7` |
| `neighbors4(p)` | `neighbors4((0, 0))` | `[(-1, 0), (0, 1), (1, 0), (0, -1)]` |
| `neighbors8(p)` | `neighbors8((0, 0))` | all 8 positions around it |

The free functions `neighbors4` / `neighbors8` don't check bounds, which is what you want for
"infinite" grids stored as a set or dict of points. On a `Grid`, use `G.neighbors4(p)` instead.

---

## 5. Grid recipes

Common patterns built from the pieces above.

**Count matching neighbors**
```python
n = sum(G[q] == "#" for q in G.neighbors8(p))
```

**Update every cell at once** (each new value depends on the old grid)
```python
new = G.copy()
for p, ch in G.items():
    n = sum(G[q] == "#" for q in G.neighbors8(p))
    new[p] = ...                     # decide from ch and n
changed = new != G
G = new
```

**Walk in a direction until you leave the grid**
```python
for d in DIRS8:
    q = add(p, d)
    while q in G:
        ...
        q = add(q, d)
```

**Follow arrows or instructions**
```python
pos, d = G.find("^"), N
for move in "RRDL":
    pos = add(pos, LETTER_DIRS[move])
```

**Sparse or infinite grid stored as a set**
```python
alive = {p for p, ch in Grid(raw).items() if ch == "#"}
n = sum(q in alive for q in neighbors8(p))
```

**Shortest path through open cells**
```python
open_nbrs = lambda p: [q for q in G.neighbors4(p) if G[q] != "#"]
steps = bfs(G.find("S"), open_nbrs, G.find("E"))
```

---

## 6. Search and graphs

All searches take a **neighbors function** instead of a graph object: you give it a state,
and it returns the states you can reach in one step. So the same functions work for grids,
explicit graphs (`lambda n: graph[n]`) and abstract states like `(position, direction)`.
States must be hashable: tuples, strings, ints or frozensets, not lists.

`goal` can be a state (`goal=end`) or a test (`goal=lambda s: s[0] == end`).

Examples use:
```python
G = Grid("S.#\n..#\n#.E\n")
open_nbrs = lambda p: [q for q in G.neighbors4(p) if G[q] != "#"]
```

| Function | Example | Result |
|---|---|---|
| `bfs(start, nbrs, goal)` | `bfs((0, 0), open_nbrs, (2, 2))` | `4`: fewest steps (`None` if unreachable) |
| `bfs(start, nbrs)` | `bfs((0, 0), open_nbrs)` | `{(0, 0): 0, (0, 1): 1, ...}`: distance to every reachable state |
| `bfs_path(start, nbrs, goal)` | `bfs_path((0, 0), open_nbrs, (2, 2))` | `[(0, 0), (0, 1), (1, 1), (2, 1), (2, 2)]` |
| `flood_fill(start, nbrs)` | `flood_fill((0, 0), open_nbrs)` | set of every reachable state |
| `components(nodes, nbrs)` | see below | list of sets, one per connected group |
| `topo_sort(graph)` | `topo_sort({"a": ["b"], "b": ["c"]})` | `['a', 'b', 'c']` |

When several shortest paths exist, `bfs_path` returns one of them.

### Weighted paths: `dijkstra`

Here the neighbors function returns `(next_state, cost)` pairs:

```python
G = Grid("131\n111\n", int)
cost_nbrs = lambda p: [(q, G[q]) for q in G.neighbors4(p)]   # cost = value of the cell you enter

dijkstra((0, 0), cost_nbrs, (1, 2))     # 3: cheapest total cost (None if unreachable)
dijkstra((0, 0), cost_nbrs)             # {state: cheapest cost} for everything reachable
```

- **A\***: add `heuristic=lambda s: manhattan(s, end)`, which must never overestimate the remaining cost.
- **Several start points**: pass a list, `dijkstra([a, b], ...)`.
- **State with direction** (turning costs extra, can't reverse, ...): make the state `(pos, d)`
  and finish with `goal=lambda s: s[0] == end`.

### Connected regions: `components`

```python
G = Grid("AAB\nABB\n")
same = lambda p: [q for q in G.neighbors4(p) if G[q] == G[p]]
components(G.positions(), same)
# [{(0, 0), (0, 1), (1, 0)}, {(0, 2), (1, 1), (1, 2)}]
```

### Ordering with dependencies: `topo_sort`

`topo_sort({a: [b, c]})` means a must come before b and c. It returns an order that respects
every rule, and raises `ValueError` if the rules form a loop.

---

## 7. Math and sequence helpers

### Repeating states: `find_cycle`, `nth_state`

For puzzles like "what does it look like after 1,000,000,000 steps?". The state eventually
repeats, so these find the loop and jump ahead instead of simulating every step.

```python
step = lambda x: (x * 3 + 1) % 17          # any function: state -> next state
find_cycle(2, step)                        # (mu, lam): the loop starts at step mu and repeats every lam steps
nth_state(2, step, 1_000_000_000)          # the state after a billion steps, computed instantly
nth_state(G, step_grid, 10**9, key=Grid.key)   # for a Grid, pass key=Grid.key
```

- `step` must **return a new state** rather than modifying the old one in place.
  For a `Grid`, start the step with `new = G.copy()`.
- `key` turns a state into something hashable. It's only needed for Grids, lists and similar.

### Other helpers

| Function | Example | Result |
|---|---|---|
| `binary_search(lo, hi, test)` | `binary_search(0, 100, lambda x: x * x >= 50)` | `8`: the smallest x where the test becomes True (`None` if never) |
| `merge_intervals(ranges)` | `merge_intervals([(1, 3), (2, 5), (7, 8), (9, 10)])` | `[(1, 5), (7, 10)]` |
| `merge_intervals(ranges, touching=False)` | same input | `[(1, 5), (7, 8), (9, 10)]` |
| `crt(remainders, moduli)` | `crt([2, 3, 2], [3, 5, 7])` | `(23, 105)`: x ≡ 2 mod 3, x ≡ 3 mod 5, x ≡ 2 mod 7 |
| `polygon_area(corners)` | `polygon_area([(0, 0), (0, 4), (4, 4), (4, 0)])` | `16.0` |
| `interior_points(area, boundary)` | `interior_points(16, 16)` | `9` |
| `sign(x)` | `sign(-5)`, `sign(0)`, `sign(3)` | `-1`, `0`, `1` |

- `binary_search` works for any test that is False up to some point and True after it, such as
  "does the path get blocked after x bytes fall?".
- `merge_intervals` takes inclusive ranges. By default, ranges that touch, like (7, 8) and
  (9, 10), merge too, since together they cover 7..10 with no gap.
- `polygon_area` + `interior_points` handle "dig a loop, count the cells inside" puzzles. Pass the
  corners in order, and the boundary count is the length of the loop. Total cells covered =
  `interior_points(area, boundary) + boundary`. A 5×5 square of cells: corners (0,0)…(4,4),
  area 16, boundary 16, interior 9, total 25.
- `math.lcm(*nums)` (standard library) is the other common one: "when do all these cycles line up?".

---

## 8. Input, examples and submitting from code

`run()` handles all of this for you, so most of the time you won't call these directly. They're
useful in a Python prompt or notebook: start `python` in the `Advent_of_Code` folder, then
`from aoc import *`.

| Function | What it does |
|---|---|
| `run(parse, part1, part2, expected=(a, b))` | The last line of every solution file. Runs the example(s) and your input, checks `expected`, and handles the command-line flags (USAGE.md) |
| `get_input(year, day)` | Your input as a string. Downloads it once, then reads `input.txt` |
| `get_example(year, day, part=1)` | Text of `example.txt` (part 2: `example2.txt` if it exists), or `None`. Never downloads |
| `fetch_example(year, day, part=1, which=0)` | Downloads the puzzle page and saves its code block `which` to `example.txt` (or `example2.txt`) |
| `submit(answer, part, year, day)` | Submits with all the safety checks. Returns True (right), False (wrong or blocked) or None (nothing decided, e.g. too soon) |
| `day_dir(year, day)` | The day folder as a `Path` |

```python
raw = get_input(2020, 1)
view(raw)
data = ints(raw)
```

`run()` also accepts `year=` and `day=`, if you ever keep a solution file outside the
`<year>/Day_<day>/` layout.

---

## 9. Animation

Draws a grid in the terminal each step of a simulation, for debugging. It only runs when you
start the solution with `-a` (e.g. `python 1.py -e -a`). Otherwise `frame()` does nothing, so
the calls can stay in your code.

```python
anim = Animator()                      # create once, at the top of the file or in the function

def part1(G):
    pos, seen = G.find("^"), set()
    while ...:
        ...
        anim.frame(G, marks={pos: "@"}, highlight=seen, info=f"seen={len(seen)}")
```

### `Animator(...)` settings

| Setting | Default | Meaning |
|---|---|---|
| `colors` | built-in set | `{char: style}`, e.g. `{"#": "grey50", "O": "bold yellow"}`. Styles are `rich` styles: color names, `bold`, `on blue` (background), `#ff8800` |
| `fps` | `20` | frames per second |
| `every` | `1` | draw only every Nth frame (`every=10` for long runs). The final state is always drawn |
| `bounds` | auto | `(r_min, r_max, c_min, c_max)`: a fixed view for point sets that grow or move |
| `empty`, `point` | `"."`, `"#"` | characters used when drawing a set of points |
| `highlight_style` | `"on grey23"` | background used for `highlight` |
| `enabled` | from `-a` | `True` / `False` to force it on or off |

### `anim.frame(...)` arguments

| Argument | Meaning |
|---|---|
| `grid` | a `Grid`, a list of strings/lists, a `{(r, c): ch}` dict, or a set of `(r, c)` points. Integer grids get grey shading and show their last digit |
| `marks` | drawn on top without changing the grid: `{pos: "@"}`, `{pos: ("@", "bold red")}`, or a set of positions (drawn as `@`) |
| `highlight` | positions whose background is shaded: a path, a seen set, a BFS frontier |
| `info` | text for the status line |
| `focus` | the position the view follows when the grid is bigger than the terminal (default: the first mark) |
| `pause_if` | pause on this frame when True, e.g. `pause_if=pos == goal` |

**Keys:** space pause/resume · `n` or → one step while paused · `+`/`-` speed · `q` stop
animating (the solution keeps running and prints its answer).

`print()` still works while it runs, and the output appears above the animation.

---

## 10. Standard library names included

Also imported by `from aoc import *`, so they're ready to use:

| Name | Typical use |
|---|---|
| `re` | `re.findall(r"mul\((\d+),(\d+)\)", raw)` |
| `math` | `math.lcm`, `math.gcd`, `math.prod`, `math.inf`, `math.isqrt` |
| `Counter` | `Counter("hello")` → counts of each item; `.most_common(1)` |
| `defaultdict` | `defaultdict(list)`, `defaultdict(int)`: dicts with an automatic starting value |
| `deque` | fast queue: `.append`, `.popleft`, `.rotate` |
| `heapq` | priority queue: `heapq.heappush(h, (cost, item))`, `heapq.heappop(h)` |
| `cache`, `lru_cache` | put `@cache` on a recursive function to remember results (memoization) |
| `reduce` | `reduce(lambda a, b: a * b, nums)` |
| `combinations`, `permutations`, `product` | `combinations(data, 2)` = every pair once; `product("ab", repeat=2)` = every combination with repeats |
| `pairwise`, `accumulate` | `pairwise([1, 2, 3])` → `(1, 2), (2, 3)`; `accumulate([1, 2, 3])` → running totals `1, 3, 6` |
| `it`, `itertools`, `functools` | the full modules, e.g. `it.count()`, `it.cycle()`, `it.groupby()` |
| `dataclass` | `@dataclass` for quick record classes |
