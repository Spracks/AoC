# Advent of Code helpers

A small package (`aoc/`) that handles the boring parts: downloading and caching input,
showing what the input looks like, suggesting parse code, running the examples, and
submitting. You write `part1` and `part2`. It uses only the standard library, plus `rich`
for the optional animation.

- **Workflow, every command and flag, troubleshooting:** [USAGE.md](USAGE.md)
- **Every helper function, with examples:** [AOC_USAGE.md](AOC_USAGE.md)

The short version:

```powershell
python -m aoc new 2020 1      # from this folder: creates 2020\Day_1\1.py, downloads input + example
cd 2020\Day_1
python 1.py                   # example check + real input  (-e example only, -v view, -a animate)
python 1.py -s 1              # submit part 1; later -s 2
```

## Cheat sheet (`from aoc import *`)

One-glance list; details and examples for each are in [AOC_USAGE.md](AOC_USAGE.md).

| Area | Names |
|---|---|
| numbers | `ints(s)` (negatives too) · `uints(s)` (`'2-4'` → `[2, 4]`) · `floats` · `words` · `tokens` · `auto` |
| structure | `lines` · `paragraphs` (str per section) · `blocks` (lines per section) · `int_lines` · `transpose` · `chunks` · `windows` · `flatten` |
| patterns | `scan('{} -> {}', line)` → `('AA', 12)`, numbers auto-converted |
| grids | `Grid(raw)` / `Grid(raw, int)`: `G[r, c]` (KeyError when out of bounds, never wraps to -1) · `G.get(p, default)` · `p in G` · `G.find('S')` · `G.find_all` · `G.neighbors4/8(p)` · `G.step(p, d)` (next pos or None) · `G.wrap(p, d)` (next pos, wrapping around edges) · `G.show(path)` · `G.rotate_cw()` · `G.transpose()` · `G.key()` |
| | `char_grid` · `digit_grid` · `grid_dict(raw, skip='.')` → `{(r, c): ch}` · `print_points(pts)` |
| directions | `N E S W`, `DIRS4`, `DIRS8`, `ARROWS['^']`, `LETTER_DIRS['U']`, `turn_right/left/around`, `add`, `manhattan` |
| search | `bfs(start, nbrs, goal)` · `bfs_path` · `dijkstra(start, nbrs_with_cost, goal, heuristic=)` (A* when you pass a heuristic) · `flood_fill` · `components` · `topo_sort` |
| math | `find_cycle` / `nth_state` (the "after 1e9 steps" puzzles) · `binary_search` · `merge_intervals` · `crt` · `polygon_area` + `interior_points` (shoelace + Pick) |
| viewing | `view(raw)` (format report + parse suggestions) · `show(obj)` (type/shape, returns obj) · `describe(obj)` |
| animation | `Animator()` · `anim.frame(grid, marks=, highlight=, info=, pause_if=)` (only runs with `-a`) |
| stdlib | `re math heapq it functools Counter defaultdict deque cache product permutations combinations pairwise accumulate dataclass` |

Positions are `(r, c)` = (row, column), with row 0 at the top. `N = (-1, 0)`.
Every function has a docstring: hover over it in VS Code, or run `help(scan)`.
