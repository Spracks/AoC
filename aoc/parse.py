"""Parsing helpers: turn raw puzzle text into Python data quickly.

Every function takes the raw string (exactly what open(...).read() returns)
or a single line, and handles the trailing newline and Windows \\r\\n for you.
"""
from __future__ import annotations

import itertools
import re
from functools import lru_cache
from typing import Any, Iterable, Sequence

__all__ = [
    "ints", "uints", "floats", "words", "auto", "tokens",
    "lines", "paragraphs", "blocks", "int_lines",
    "char_grid", "digit_grid", "grid_dict",
    "scan", "chunks", "windows", "transpose", "flatten",
]

_INT = re.compile(r"-?\d+")
_UINT = re.compile(r"\d+")
_FLOAT = re.compile(r"-?\d+(?:\.\d+)?")
_WORD = re.compile(r"[A-Za-z]+")


# --- numbers & tokens ---------------------------------------------------------

def ints(s: str) -> list[int]:
    """Every integer in s, negatives included.  'x=-3, y=14' -> [-3, 14]

    Careful: '2-4' -> [2, -4].  For ranges like that use uints()."""
    return [int(x) for x in _INT.findall(s)]


def uints(s: str) -> list[int]:
    """Every unsigned integer in s; '-' is treated as a separator.  '2-4,6-8' -> [2, 4, 6, 8]"""
    return [int(x) for x in _UINT.findall(s)]


def floats(s: str) -> list[float]:
    """Every number in s as a float.  'p=1.5,-2' -> [1.5, -2.0]"""
    return [float(x) for x in _FLOAT.findall(s)]


def words(s: str) -> list[str]:
    """Every run of letters in s.  'Valve AA has flow' -> ['Valve', 'AA', 'has', 'flow']"""
    return _WORD.findall(s)


def auto(x: str) -> Any:
    """'12' -> 12, '-3' -> -3, '1.5' -> 1.5, anything else -> the stripped string."""
    x = x.strip()
    for conv in (int, float):
        try:
            return conv(x)
        except ValueError:
            pass
    return x


def tokens(s: str, seps: str = r"[\s,;]+") -> list[Any]:
    """Split on whitespace/commas/semicolons and auto-convert.  'addx -3' -> ['addx', -3]"""
    return [auto(t) for t in re.split(seps, s.strip()) if t]


# --- lines & sections ---------------------------------------------------------

def _norm(raw: str) -> str:
    return raw.replace("\r\n", "\n").strip("\n")


def lines(raw: str) -> list[str]:
    """The input's lines, without the trailing empty one that raw.split('\\n') gives you."""
    return _norm(raw).split("\n")


def paragraphs(raw: str) -> list[str]:
    """Split on blank lines.  Each section comes back as a single string."""
    return re.split(r"\n[ \t]*\n", _norm(raw))


def blocks(raw: str) -> list[list[str]]:
    """Split on blank lines, with each section as a list of lines."""
    return [p.split("\n") for p in paragraphs(raw)]


def int_lines(raw: str, signed: bool = True) -> list[list[int]]:
    """One list of ints per line.  '3 4\\n-1 7' -> [[3, 4], [-1, 7]]"""
    f = ints if signed else uints
    return [f(line) for line in lines(raw)]


# --- grids --------------------------------------------------------------------

def char_grid(raw: str) -> list[list[str]]:
    """A list of rows, each a list of single characters.  Index it as g[r][c]."""
    return [list(row) for row in lines(raw)]


def digit_grid(raw: str) -> list[list[int]]:
    """A grid of single digits.  '123\\n456' -> [[1, 2, 3], [4, 5, 6]]"""
    return [[int(ch) for ch in row] for row in lines(raw)]


def grid_dict(raw: str, skip: str = "", conv=None) -> dict[tuple[int, int], Any]:
    """{(r, c): ch} for every cell.  `p in g` is your bounds check.

    skip: characters to leave out (e.g. '.' gives a sparse dict of the interesting cells)
    conv: optional function applied to each character (e.g. int)"""
    out = {}
    for r, row in enumerate(lines(raw)):
        for c, ch in enumerate(row):
            if ch not in skip:
                out[r, c] = conv(ch) if conv else ch
    return out


# --- pattern matching ---------------------------------------------------------

@lru_cache(maxsize=None)
def _scan_re(pattern: str) -> re.Pattern:
    pieces = pattern.split("{}")
    return re.compile("^" + "(.*?)".join(re.escape(p) for p in pieces) + "$", re.S)


def scan(pattern: str, s: str) -> tuple:
    """Reverse of str.format: each {} captures text, and numbers are auto-converted.

        scan('{} -> {}', 'AA -> 12')                     -> ('AA', 12)
        scan('move {} from {} to {}', 'move 3 from 1 to 2') -> (3, 1, 2)
    """
    m = _scan_re(pattern).match(s.strip("\r\n"))
    if not m:
        raise ValueError(f"scan: {s!r} does not match pattern {pattern!r}")
    return tuple(auto(g) for g in m.groups())


# --- sequence utilities -------------------------------------------------------

def chunks(seq: Sequence, n: int) -> list:
    """Split into consecutive groups of n.  chunks([1,2,3,4,5], 2) -> [[1,2],[3,4],[5]]"""
    return [seq[i:i + n] for i in range(0, len(seq), n)]


def windows(seq: Iterable, n: int) -> list[tuple]:
    """Sliding windows of n.  windows([1,2,3,4], 3) -> [(1,2,3), (2,3,4)]"""
    its = itertools.tee(seq, n)
    for i, it in enumerate(its):
        for _ in range(i):
            next(it, None)
    return list(zip(*its))


def transpose(rows: Sequence, fill: str = " ") -> list:
    """Rows become columns.  Strings stay strings, and short rows are padded with `fill`.

        transpose(['ab', 'cd'])      -> ['ac', 'bd']
        transpose([[1, 2], [3, 4]])  -> [[1, 3], [2, 4]]"""
    if rows and all(isinstance(r, str) for r in rows):
        return ["".join(col) for col in itertools.zip_longest(*rows, fillvalue=fill)]
    return [list(col) for col in zip(*rows)]


def flatten(nested: Iterable[Iterable]) -> list:
    """One level of flattening.  [[1,2],[3]] -> [1,2,3]"""
    return list(itertools.chain.from_iterable(nested))
