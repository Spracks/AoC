"""run(): the main block of every solution file.

    python 1.py              run both parts on the example, then on your input
    python 1.py -e           example only
    python 1.py -r           real input only
    python 1.py -v           print view(raw) of the input first
    python 1.py -s 1         ...and submit part 1 (refused if the example check failed, unless --force)
    python 1.py -f x.txt     use some other input file
    python 1.py -e -a        turn on Animator frames (see aoc/anim.py); -e keeps it to the example
"""
from __future__ import annotations

import argparse
import re
import sys
import time
from pathlib import Path
from typing import Callable

from . import anim, data
from .view import _u, view

__all__ = ["run"]


def _infer(file: str | None) -> tuple[int, int]:
    p = Path(file or sys.modules["__main__"].__file__).resolve()
    try:
        return int(p.parent.parent.name), int(re.search(r"(\d+)$", p.parent.name)[1])
    except (ValueError, TypeError):
        raise SystemExit(f"Can't work out year/day from {p}; expected .../<year>/Day_<day>/<file>.py. "
                         "Pass year= and day= to run().") from None


def _fmt_time(s: float) -> str:
    return f"{s * 1000:.1f} ms" if s < 1 else f"{s:.2f} s"


def run(parse: Callable[[str], object], part1: Callable | None, part2: Callable | None = None,
        expected: tuple = (None, None), year: int | None = None, day: int | None = None,
        file: str | None = None) -> None:
    """Run both parts on the example(s) and the real input, and check the example answers.

    expected: example answers from the puzzle text, e.g. (142, 281).  Leave None to skip the check.
    Part 1 uses example.txt.  Part 2 uses example2.txt if it exists, otherwise example.txt.
    parse(raw) runs fresh for each part, so part 1 can mutate its data without affecting part 2."""
    ap = argparse.ArgumentParser()
    ap.add_argument("-e", "--example", action="store_true", help="example only")
    ap.add_argument("-r", "--real", action="store_true", help="real input only")
    ap.add_argument("-v", "--view", action="store_true", help="show view() of the input first")
    ap.add_argument("-s", "--submit", type=int, choices=(1, 2), help="submit this part's answer")
    ap.add_argument("-f", "--file", help="use this input file instead")
    ap.add_argument("--force", action="store_true", help="submit even if the example check failed")
    ap.add_argument("-a", "--animate", action="store_true", help="turn on Animator.frame() calls")
    args = ap.parse_args()
    anim.ENABLED = args.animate

    if year is None or day is None:
        year, day = _infer(file)
    print(f"=== {year} day {day} ===")
    ok, bad = _u("✓", "OK"), _u("✗", "XX")
    parts = [(1, part1), (2, part2)]
    example_failed = {1: False, 2: False}
    answers = {}

    if not args.real and not args.file:
        for n, fn in parts:
            if fn is None:
                continue
            raw = data.get_example(year, day, n)
            if raw is None:
                print(f"  example  part {n}: (no example.txt; paste the example into "
                      f"{data.day_dir(year, day) / 'example.txt'})")
                continue
            ans, dt = _timed(fn, parse, raw, f"example part {n}")
            if ans is None:
                print(f"  example  part {n}: -")
                continue
            want = expected[n - 1] if len(expected) >= n else None
            check = ""
            if want is not None:
                good = str(ans) == str(want)
                example_failed[n] = not good
                check = f"   {ok}" if good else f"   {bad} expected {want}"
            print(f"  example  part {n}: {ans!s:<20} {_fmt_time(dt):>10}{check}")

    if args.example:
        if args.submit:
            print("Not submitting: -e runs only the example. Drop -e to submit.")
        return
    try:
        raw = Path(args.file).read_text() if args.file else data.get_input(year, day)
    except RuntimeError as e:
        print(f"  input: {e}")
        return
    if args.view:
        view(raw)
    for n, fn in parts:
        if fn is None:
            continue
        ans, dt = _timed(fn, parse, raw, f"input part {n}")
        answers[n] = ans
        print(f"  input    part {n}: {'-' if ans is None else ans!s:<20} {_fmt_time(dt):>10}")

    if args.submit:
        n = args.submit
        if answers.get(n) is None:
            print(f"Nothing to submit: part {n} returned None.")
        elif example_failed[n] and not args.force:
            print(f"Not submitting: the part {n} example check failed (use --force to override).")
        elif args.file:
            print("Not submitting an answer computed from a custom --file.")
        else:
            print(f"Submitting part {n}: {answers[n]}")
            data.submit(answers[n], n, year, day)


def _timed(fn: Callable, parse: Callable, raw: str, label: str = ""):
    anim.LABEL = label
    t0 = time.perf_counter()
    try:
        ans = fn(parse(raw))
    finally:
        anim.finish_all()          # leave the last animation frame on screen before printing the answer
    return ans, time.perf_counter() - t0
