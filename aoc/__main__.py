"""Command line:  python -m aoc <command> ...   (run it from the Advent_of_Code folder)

  new [YEAR] [DAY] [--wait]     set up YEAR/Day_DAY/DAY.py, fetch the input and example, show view()
                                --wait sleeps until the puzzle unlocks first (for midnight starts)
  view YEAR DAY [--example]     view() the cached input (or the example)
  view FILE                     view() any text file
  view --clip                   view() whatever is on the clipboard (copy the example from the browser)
  example YEAR DAY [--part 2] [--which N]
                                (re)fetch an example block into example.txt / example2.txt

YEAR and DAY default to today's puzzle during December.
"""
from __future__ import annotations

import argparse
import shutil
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

from . import data
from .view import view


def _today() -> tuple[int, int] | None:
    now = datetime.now(data.EST)
    return (now.year, now.day) if now.month == 12 and now.day <= 25 else None


def _year_day(args) -> tuple[int, int]:
    if args.year and args.day:
        return int(args.year), int(args.day)
    t = _today()
    if not t:
        raise SystemExit("Not December, so give YEAR and DAY explicitly, e.g.  python -m aoc new 2025 3")
    return t


def _clipboard() -> str:
    import tkinter
    r = tkinter.Tk()
    r.withdraw()
    try:
        return r.clipboard_get()
    finally:
        r.destroy()


def cmd_new(args) -> None:
    year, day = _year_day(args)
    d = data.day_dir(year, day)
    d.mkdir(parents=True, exist_ok=True)
    sol = d / data.SOLUTION_FILE.format(year=year, day=day)
    if sol.exists():
        print(f"exists:  {sol}")
    else:
        shutil.copy(Path(__file__).with_name("solution_template.py"), sol)
        print(f"created: {sol}")

    if args.wait:
        while (left := (data.unlock_time(year, day) - datetime.now(timezone.utc)).total_seconds()) > 0:
            print(f"\runlocks in {int(left) // 3600:02d}:{int(left) % 3600 // 60:02d}:{int(left) % 60:02d} ",
                  end="", flush=True)
            time.sleep(min(left, 1))
        print()
        time.sleep(1)          # small buffer so the server has flipped over

    try:
        if not (d / "example.txt").exists():
            ex = data.fetch_example(year, day)
            print("example: " + ("saved example.txt" if ex else "no <pre> block found, so paste it in by hand"))
        raw = data.get_input(year, day)
        print(f"input:   {len(raw):,} chars cached in input.txt\n")
        view(raw)
    except RuntimeError as e:
        print(f"fetch:   {e}")
    print(f'\nnext:    cd "{d}"\n         python {sol.name}')


def cmd_view(args) -> None:
    if args.clip:
        view(_clipboard())
    elif args.year and not args.day:                 # a file path
        view(Path(args.year))
    else:
        year, day = _year_day(args)
        if args.example:
            raw = data.get_example(year, day, args.part)
            if raw is None:
                raise SystemExit("no example file cached")
        else:
            raw = data.get_input(year, day)
        view(raw, n=args.lines)


def cmd_example(args) -> None:
    year, day = _year_day(args)
    ex = data.fetch_example(year, day, part=args.part, which=args.which)
    if ex is None:
        print("No matching <pre><code> block (part 2 only shows up once part 1 is solved).")
    else:
        view(ex)


def main(argv=None) -> None:
    ap = argparse.ArgumentParser(prog="python -m aoc", description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)

    p = sub.add_parser("new", help="scaffold a day and fetch its input")
    p.add_argument("year", nargs="?")
    p.add_argument("day", nargs="?")
    p.add_argument("--wait", action="store_true", help="wait for the unlock, then fetch")
    p.set_defaults(fn=cmd_new)

    p = sub.add_parser("view", help="analyze an input")
    p.add_argument("year", nargs="?", help="year, or a file path")
    p.add_argument("day", nargs="?")
    p.add_argument("--example", action="store_true")
    p.add_argument("--part", type=int, default=1)
    p.add_argument("--clip", action="store_true", help="read from the clipboard")
    p.add_argument("-n", "--lines", type=int, default=8, help="lines to preview")
    p.set_defaults(fn=cmd_view)

    p = sub.add_parser("example", help="fetch an example block from the puzzle page")
    p.add_argument("year", nargs="?")
    p.add_argument("day", nargs="?")
    p.add_argument("--part", type=int, default=1)
    p.add_argument("--which", type=int, default=0, help="index of the <pre> block (default first)")
    p.set_defaults(fn=cmd_example)

    args = ap.parse_args(argv)
    args.fn(args)


if __name__ == "__main__":
    sys.exit(main())
