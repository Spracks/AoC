"""2D grid helpers.  Convention: positions are (r, c) = (row, col), with row 0 at the top.

Directions are (dr, dc) tuples, so N = (-1, 0) means "up one row".
"""
from __future__ import annotations

from collections import Counter
from typing import Any, Callable, Iterable, Iterator

__all__ = [
    "N", "E", "S", "W", "NE", "NW", "SE", "SW", "DIRS4", "DIRS8", "DIAGS",
    "ARROWS", "LETTER_DIRS",
    "add", "sub", "mul", "turn_right", "turn_left", "turn_around", "manhattan",
    "neighbors4", "neighbors8", "Grid", "print_points",
]

Pos = tuple[int, int]

N, E, S, W = (-1, 0), (0, 1), (1, 0), (0, -1)
NE, NW, SE, SW = (-1, 1), (-1, -1), (1, 1), (1, -1)
DIRS4 = [N, E, S, W]                      # clockwise from up
DIAGS = [NE, SE, SW, NW]
DIRS8 = [N, NE, E, SE, S, SW, W, NW]
ARROWS = {"^": N, ">": E, "v": S, "<": W}
LETTER_DIRS = {"U": N, "R": E, "D": S, "L": W, "N": N, "E": E, "S": S, "W": W}


def add(a: Pos, b: Pos) -> Pos:
    return (a[0] + b[0], a[1] + b[1])


def sub(a: Pos, b: Pos) -> Pos:
    return (a[0] - b[0], a[1] - b[1])


def mul(a: Pos, k: int) -> Pos:
    return (a[0] * k, a[1] * k)


def turn_right(d: Pos) -> Pos:
    """Clockwise 90 degrees.  N -> E -> S -> W"""
    return (d[1], -d[0])


def turn_left(d: Pos) -> Pos:
    """Counter-clockwise 90 degrees.  N -> W -> S -> E"""
    return (-d[1], d[0])


def turn_around(d: Pos) -> Pos:
    return (-d[0], -d[1])


def manhattan(a: Pos, b: Pos = (0, 0)) -> int:
    return abs(a[0] - b[0]) + abs(a[1] - b[1])


def neighbors4(p: Pos) -> list[Pos]:
    """The 4 orthogonal neighbors, without bounds checking."""
    r, c = p
    return [(r + dr, c + dc) for dr, dc in DIRS4]


def neighbors8(p: Pos) -> list[Pos]:
    """All 8 surrounding cells, without bounds checking."""
    r, c = p
    return [(r + dr, c + dc) for dr, dc in DIRS8]


class Grid:
    """A mutable 2D grid with bounds-checked (r, c) access.

        G = Grid(raw)              # from the puzzle text
        G = Grid(raw, int)         # digit grid
        G[r, c]                    # raises KeyError when out of bounds (no silent wrap for -1)
        G.get((r, c), '#')         # returns the default when out of bounds
        (r, c) in G                # bounds check
        G.find('S'), G.find_all('#')
        G.neighbors4(p)            # neighbors inside the grid only
        print(G); G.show({p1, p2}, 'O')
    """

    def __init__(self, data: str | Iterable[Iterable[Any]], conv: Callable | None = None):
        if isinstance(data, str):
            data = data.replace("\r\n", "\n").strip("\n").split("\n")
        self.rows: list[list[Any]] = [[conv(x) if conv else x for x in row] for row in data]
        self.h = len(self.rows)
        self.w = len(self.rows[0]) if self.rows else 0

    # access
    def __getitem__(self, p: Pos) -> Any:
        r, c = p
        if 0 <= r < self.h and 0 <= c < self.w:
            return self.rows[r][c]
        raise KeyError(f"{p} is outside the {self.h}x{self.w} grid")

    def __setitem__(self, p: Pos, v: Any) -> None:
        r, c = p
        if not (0 <= r < self.h and 0 <= c < self.w):
            raise KeyError(f"{p} is outside the {self.h}x{self.w} grid")
        self.rows[r][c] = v

    def get(self, p: Pos, default: Any = None) -> Any:
        r, c = p
        return self.rows[r][c] if 0 <= r < self.h and 0 <= c < self.w else default

    def __contains__(self, p: Pos) -> bool:
        return 0 <= p[0] < self.h and 0 <= p[1] < self.w

    in_bounds = __contains__

    def step(self, p: Pos, d: Pos, n: int = 1) -> Pos | None:
        """The position n moves from p in direction d, or None if that is off the grid.

            nxt = G.step(pos, d)        # e.g. G.step((0, 0), E) -> (0, 1); G.step((0, 0), N) -> None
            if nxt is not None: ...
        """
        q = (p[0] + d[0] * n, p[1] + d[1] * n)
        return q if q in self else None

    def wrap(self, p: Pos, d: Pos, n: int = 1) -> Pos:
        """The position n moves from p in direction d, wrapping around the edges (a torus).

        Moving off one side comes back on the opposite side; inside the grid it's a normal move.
            G.wrap((0, w-1), E) -> (0, 0)      G.wrap((0, 0), N) -> (h-1, 0)
            G.wrap((0, 0), NW)  -> (h-1, w-1)  G.wrap(p, (1, 3)) works for any offset
        """
        return ((p[0] + d[0] * n) % self.h, (p[1] + d[1] * n) % self.w)

    # iteration
    def positions(self) -> Iterator[Pos]:
        for r in range(self.h):
            for c in range(self.w):
                yield (r, c)

    def items(self) -> Iterator[tuple[Pos, Any]]:
        for r, row in enumerate(self.rows):
            for c, v in enumerate(row):
                yield (r, c), v

    def neighbors4(self, p: Pos) -> list[Pos]:
        return [q for q in neighbors4(p) if q in self]

    def neighbors8(self, p: Pos) -> list[Pos]:
        return [q for q in neighbors8(p) if q in self]

    # search
    def find(self, v: Any) -> Pos | None:
        """Position of the first cell equal to v, or None."""
        return next((p for p, x in self.items() if x == v), None)

    def find_all(self, v: Any) -> list[Pos]:
        return [p for p, x in self.items() if x == v]

    def counts(self) -> Counter:
        return Counter(x for row in self.rows for x in row)

    # transforms (each returns a new Grid)
    def copy(self) -> "Grid":
        return Grid([row[:] for row in self.rows])

    def transpose(self) -> "Grid":
        return Grid([list(col) for col in zip(*self.rows)])

    def rotate_cw(self) -> "Grid":
        return Grid([list(col) for col in zip(*self.rows[::-1])])

    def rotate_ccw(self) -> "Grid":
        return Grid([list(col) for col in zip(*self.rows)][::-1])

    def flip_h(self) -> "Grid":
        return Grid([row[::-1] for row in self.rows])

    def col(self, c: int) -> list:
        return [row[c] for row in self.rows]

    def key(self) -> tuple:
        """Hashable snapshot of the grid, for seen-sets and cycle detection."""
        return tuple(tuple(row) for row in self.rows)

    # display
    def __str__(self) -> str:
        return "\n".join("".join(str(x) for x in row) for row in self.rows)

    def __repr__(self) -> str:
        return f"Grid({self.h}x{self.w})"

    def __eq__(self, other: object) -> bool:
        return isinstance(other, Grid) and self.rows == other.rows

    def show(self, marks: Iterable[Pos] = (), ch: str = "O") -> None:
        """Print the grid with the given positions overwritten by ch (to see a path, for example)."""
        marks = set(marks)
        for r, row in enumerate(self.rows):
            print("".join(ch if (r, c) in marks else str(x) for c, x in enumerate(row)))


def print_points(points: Iterable[Pos], on: str = "#", off: str = ".", xy: bool = False) -> None:
    """Draw a set of points, for puzzles whose answer is letters spelled out in dots.

    Points are (r, c) by default; pass xy=True if yours are (x, y)."""
    pts = {(y, x) for x, y in points} if xy else set(points)
    if not pts:
        print("(no points)")
        return
    rs = [p[0] for p in pts]
    cs = [p[1] for p in pts]
    for r in range(min(rs), max(rs) + 1):
        print("".join(on if (r, c) in pts else off for c in range(min(cs), max(cs) + 1)))
