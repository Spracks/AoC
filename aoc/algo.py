"""Search and math routines that come up year after year.

The graph searches take a `neighbors` function rather than a graph object, so the
same code works for grids, explicit graphs, and abstract state spaces:

    bfs(start, lambda p: [q for q in G.neighbors4(p) if G[q] != '#'], goal=end)
"""
from __future__ import annotations

import heapq
import itertools
import math
from collections import deque
from typing import Any, Callable, Hashable, Iterable

__all__ = [
    "bfs", "bfs_path", "dijkstra", "flood_fill", "components", "topo_sort",
    "find_cycle", "nth_state", "binary_search", "merge_intervals",
    "crt", "polygon_area", "interior_points", "sign",
]

State = Hashable


def _goal_test(goal) -> Callable[[Any], bool] | None:
    if goal is None:
        return None
    return goal if callable(goal) else (lambda s: s == goal)


def bfs(start: State, neighbors: Callable[[State], Iterable[State]], goal=None):
    """Breadth-first search for unweighted shortest paths.

    goal: a state, or a predicate state -> bool.
    Returns the distance to the goal (or None if it can't be reached).  With no goal,
    returns {state: distance} for every reachable state."""
    is_goal = _goal_test(goal)
    dist = {start: 0}
    q = deque([start])
    while q:
        s = q.popleft()
        if is_goal and is_goal(s):
            return dist[s]
        for t in neighbors(s):
            if t not in dist:
                dist[t] = dist[s] + 1
                q.append(t)
    return None if is_goal else dist


def bfs_path(start: State, neighbors: Callable[[State], Iterable[State]], goal) -> list | None:
    """Like bfs, but returns the actual path [start, ..., goal] (or None)."""
    is_goal = _goal_test(goal)
    parent = {start: None}
    q = deque([start])
    while q:
        s = q.popleft()
        if is_goal(s):
            path = []
            while s is not None:
                path.append(s)
                s = parent[s]
            return path[::-1]
        for t in neighbors(s):
            if t not in parent:
                parent[t] = s
                q.append(t)
    return None


def dijkstra(start: State, neighbors: Callable[[State], Iterable[tuple[State, int]]],
             goal=None, heuristic: Callable[[State], int] | None = None):
    """Weighted shortest path.  neighbors(state) yields (next_state, cost) pairs.

    Pass a heuristic (an admissible lower bound to the goal) to turn it into A*.
    Returns the cost to the goal (or None).  With no goal, returns {state: cost}.
    `start` may also be a list of states for a multi-source search."""
    is_goal = _goal_test(goal)
    h = heuristic or (lambda s: 0)
    starts = start if isinstance(start, list) else [start]
    dist = {s: 0 for s in starts}
    tie = itertools.count()          # tiebreaker, so states never get compared
    pq = [(h(s), next(tie), 0, s) for s in starts]
    heapq.heapify(pq)
    while pq:
        _, _, d, s = heapq.heappop(pq)
        if d > dist.get(s, math.inf):
            continue
        if is_goal and is_goal(s):
            return d
        for t, cost in neighbors(s):
            nd = d + cost
            if nd < dist.get(t, math.inf):
                dist[t] = nd
                heapq.heappush(pq, (nd + h(t), next(tie), nd, t))
    return None if is_goal else dist


def flood_fill(start: State, neighbors: Callable[[State], Iterable[State]]) -> set:
    """Every state reachable from start (start included)."""
    seen = {start}
    stack = [start]
    while stack:
        for t in neighbors(stack.pop()):
            if t not in seen:
                seen.add(t)
                stack.append(t)
    return seen


def components(nodes: Iterable[State], neighbors: Callable[[State], Iterable[State]]) -> list[set]:
    """Split nodes into connected groups (regions of a grid, clusters of a graph)."""
    seen: set = set()
    out = []
    for n in nodes:
        if n not in seen:
            comp = flood_fill(n, neighbors)
            seen |= comp
            out.append(comp)
    return out


def topo_sort(graph: dict[State, Iterable[State]]) -> list:
    """Order nodes so every edge a -> b has a before b.  graph = {a: [b, ...]}"""
    nodes = set(graph) | {b for bs in graph.values() for b in bs}
    indeg = {n: 0 for n in nodes}
    for bs in graph.values():
        for b in bs:
            indeg[b] += 1
    q = deque(sorted((n for n in nodes if indeg[n] == 0), key=str))
    out = []
    while q:
        n = q.popleft()
        out.append(n)
        for b in graph.get(n, ()):
            indeg[b] -= 1
            if indeg[b] == 0:
                q.append(b)
    if len(out) != len(nodes):
        raise ValueError("graph has a cycle")
    return out


def find_cycle(start, step: Callable, key: Callable = lambda s: s) -> tuple[int, int]:
    """Repeatedly apply step(state) until a state repeats.

    Returns (mu, lam): the cycle starts at step mu and has length lam.
    key(state) must be hashable (for a Grid, use key=Grid.key)."""
    seen = {}
    s, i = start, 0
    while (k := key(s)) not in seen:
        seen[k] = i
        s, i = step(s), i + 1
    return seen[k], i - seen[k]


def nth_state(start, step: Callable, n: int, key: Callable = lambda s: s):
    """The state after n steps, for 'what happens after 1,000,000,000 steps?' puzzles.
    It finds the cycle and jumps ahead instead of simulating every step."""
    history = []
    seen = {}
    s = start
    for i in range(n + 1):
        k = key(s)
        if k in seen:
            mu = seen[k]
            lam = i - mu
            return history[mu + (n - mu) % lam]
        if i == n:
            return s
        seen[k] = i
        history.append(s)
        s = step(s)
    return s


def binary_search(lo: int, hi: int, pred: Callable[[int], bool]) -> int | None:
    """Smallest x in [lo, hi] with pred(x) True, assuming pred goes False...False True...True.
    Returns None if pred(hi) is False."""
    if not pred(hi):
        return None
    while lo < hi:
        mid = (lo + hi) // 2
        if pred(mid):
            hi = mid
        else:
            lo = mid + 1
    return lo


def merge_intervals(intervals: Iterable[tuple[int, int]], touching: bool = True) -> list[tuple[int, int]]:
    """Merge inclusive ranges.  [(1,3),(2,5),(7,8)] -> [(1,5),(7,8)]
    With touching=True, (1,3) and (4,6) also merge, since together they cover 1..6."""
    out: list[list[int]] = []
    gap = 1 if touching else 0
    for a, b in sorted(intervals):
        if out and a <= out[-1][1] + gap:
            out[-1][1] = max(out[-1][1], b)
        else:
            out.append([a, b])
    return [tuple(x) for x in out]


def crt(remainders: Iterable[int], moduli: Iterable[int]) -> tuple[int, int]:
    """Chinese Remainder Theorem: the x with x = r_i (mod m_i) for every i.
    Moduli don't have to be coprime.  Returns (x, lcm) and raises if there's no solution."""
    x, m = 0, 1
    for r, mi in zip(remainders, moduli):
        g = math.gcd(m, mi)
        if (r - x) % g:
            raise ValueError("no solution")
        lcm = m // g * mi
        x = (x + m * ((r - x) // g) * pow(m // g, -1, mi // g)) % lcm
        m = lcm
    return x, m


def polygon_area(vertices: list[tuple[int, int]]) -> float:
    """Shoelace formula, for vertices listed in order around the polygon (either direction)."""
    s = 0
    for (x1, y1), (x2, y2) in zip(vertices, vertices[1:] + vertices[:1]):
        s += x1 * y2 - x2 * y1
    return abs(s) / 2


def interior_points(area: float, boundary_points: int) -> int:
    """Pick's theorem: lattice points strictly inside a polygon.
    Total cells covered by a dug-out loop = interior_points(...) + boundary_points."""
    return int(area - boundary_points / 2 + 1)


def sign(x: int) -> int:
    return (x > 0) - (x < 0)
