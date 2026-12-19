"""Advent of Code helpers.  `from aoc import *` gives you all of the following:

parsing   ints uints floats words auto tokens lines paragraphs blocks int_lines
          char_grid digit_grid grid_dict scan chunks windows transpose flatten
viewing   view(raw)  show(obj)  describe(obj)  Animator (run with -a)
grids     Grid  N E S W  DIRS4 DIRS8 DIAGS ARROWS LETTER_DIRS  add sub mul
          turn_right turn_left turn_around manhattan neighbors4 neighbors8 print_points
search    bfs bfs_path dijkstra flood_fill components topo_sort
math      find_cycle nth_state binary_search merge_intervals crt polygon_area interior_points sign
I/O       get_input get_example fetch_example submit run
stdlib    re math heapq itertools(it) functools  Counter defaultdict deque  cache lru_cache reduce
          product permutations combinations pairwise accumulate  dataclass
"""
import functools
import heapq
import itertools
import itertools as it
import math
import re
from collections import Counter, defaultdict, deque
from dataclasses import dataclass
from functools import cache, lru_cache, reduce
from itertools import accumulate, combinations, pairwise, permutations, product

from . import algo, data, grid, parse
from .algo import *
from .anim import Animator
from .data import day_dir, fetch_example, get_example, get_input, submit
from .grid import *
from .parse import *
from .runner import run
from .view import describe, show, view

__all__ = (
    parse.__all__ + grid.__all__ + algo.__all__
    + ["Animator", "view", "show", "describe", "get_input", "get_example", "fetch_example", "submit", "run", "day_dir"]
    + ["re", "math", "heapq", "itertools", "it", "functools", "Counter", "defaultdict", "deque",
       "cache", "lru_cache", "reduce", "product", "permutations", "combinations", "pairwise",
       "accumulate", "dataclass"]
)
