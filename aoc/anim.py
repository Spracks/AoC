"""Terminal animation for debugging grid simulations (uses the `rich` package).

    anim = Animator()                       # does nothing unless you run with -a
    while ...:
        ...your simulation step...
        anim.frame(G, marks={pos: '@'}, highlight=seen, info=f'step {i}', pause_if=pos == goal)

Run it with:   python 1.py -e -a         (animate the example only; real inputs are usually too big)

grid       a Grid, a list of strings/lists, a {(r, c): ch} dict, or a set of (r, c) points
marks      drawn on top without changing the grid: {pos: ch}, {pos: (ch, style)}, or a set of positions (drawn as '@')
highlight  positions whose background gets shaded (a path, a seen set, a BFS frontier), keeping their character
focus      the position the view follows when the grid is bigger than the terminal (default: the first mark)
pause_if   when True, pause on this frame and wait for a key

Keys (Windows terminal):  space pause/resume · n or → one step while paused · + / - speed · q skip the rest of this run
Your print() calls still work while it runs; they show up above the animation.
"""
from __future__ import annotations

import atexit
import sys
import time
import weakref
from typing import Any, Iterable

from .grid import Grid

try:
    import msvcrt                     # Windows keyboard polling
except ImportError:                   # elsewhere: no keys, and pause_if holds for 1.5 s instead
    msvcrt = None

__all__ = ["Animator"]

ENABLED: bool | None = None           # set by run() from the -a flag; None means "look at sys.argv"
LABEL = ""                            # set by run(), e.g. "example part 1"
_active: "weakref.WeakSet[Animator]" = weakref.WeakSet()

DEFAULT_COLORS = {
    "#": "grey62", ".": "grey27", "O": "bold yellow", "@": "bold red", "S": "bold green", "E": "bold green",
    "^": "bold cyan", "v": "bold cyan", "<": "bold cyan", ">": "bold cyan", "X": "bold magenta",
    "[": "yellow", "]": "yellow", "~": "blue", "|": "blue", "*": "bold yellow",
}


def finish_all() -> None:
    """Close every active animator, leaving its final frame on screen. run() calls this after each part."""
    for a in list(_active):
        a.close()


atexit.register(finish_all)


class Animator:
    def __init__(self, colors: dict | None = None, fps: float = 20, every: int = 1, enabled: bool | None = None,
                 bounds: tuple[int, int, int, int] | None = None, empty: str = ".", point: str = "#",
                 highlight_style: str = "on grey23", mark_style: str = "bold red", console=None):
        """colors: {char: rich style}, merged over DEFAULT_COLORS.  Integer cells (digit grids, distance
                   maps) get a grey ramp automatically and show their last digit.
        fps / every: playback speed; every=10 draws only every 10th frame (the + and - keys adjust both)
        bounds: (r_min, r_max, c_min, c_max) to fix the view for point sets that grow or move
        empty / point: characters used to draw a set of points"""
        self.colors = {**DEFAULT_COLORS, **(colors or {})}
        self.delay = 1 / fps if fps else 0.0
        self.every = max(1, int(every))
        self.bounds = bounds
        self.empty, self.point = empty, point
        self.highlight_style, self.mark_style = highlight_style, mark_style
        self._enabled = enabled
        self._console = console
        self._live = None
        self._reset()
        _active.add(self)

    def _reset(self) -> None:
        self.n = 0
        self._last = None
        self._rendered_last = True
        self._paused = False
        self._stopped = False
        self._cam = None

    @property
    def enabled(self) -> bool:
        if self._stopped:
            return False
        if self._enabled is not None:
            return self._enabled
        if ENABLED is not None:
            return ENABLED
        return "-a" in sys.argv or "--animate" in sys.argv

    # --- public ----------------------------------------------------------------

    def frame(self, grid: Any, marks: Any = None, highlight: Iterable = (), info: str = "",
              focus: tuple[int, int] | None = None, pause_if: bool = False) -> None:
        """Show one frame (or skip it, depending on `every`). Does nothing when animation is off."""
        if not self.enabled:
            return
        self.n += 1
        self._last = (grid, marks, highlight, info, focus)
        if self.n % self.every and self.n != 1 and not pause_if:
            self._rendered_last = False
            return
        if pause_if:
            self._paused = True
        self._render()
        self._wait()

    def close(self) -> None:
        """Draw the final state (if a skipped frame was last) and release the terminal."""
        if self._live is not None:
            if not self._rendered_last and self._last is not None:
                self._render()
            self._live.stop()
            self._live = None
            if not self._console.is_terminal:      # piped output: rich doesn't end the last frame's line
                self._console.line()
        self._reset()

    def __enter__(self) -> "Animator":
        return self

    def __exit__(self, *exc) -> None:
        self.close()

    # --- input normalization ---------------------------------------------------

    @staticmethod
    def _char(v: Any) -> str:
        if isinstance(v, bool):
            return "#" if v else "."
        if v is None:
            return " "
        s = str(v)
        return s[-1] if s else " "

    def _style(self, v: Any) -> str:
        if isinstance(v, int) and not isinstance(v, bool):
            g = 70 + (v % 10) * 18
            return f"#{g:02x}{g:02x}{g:02x}"
        return self.colors.get(self._char(v), "")

    def _cells(self, grid: Any, marks: dict):
        """Return (cell(p) -> value, (r0, r1, c0, c1))."""
        if isinstance(grid, Grid):
            grid = grid.rows
        elif isinstance(grid, str):
            grid = grid.strip("\n").split("\n")
        if isinstance(grid, dict):
            keys = list(grid) or [(0, 0)]
            cell = lambda p: grid.get(p, " ")
        elif (isinstance(grid, (list, tuple)) and grid and isinstance(grid[0], (str, list))):
            rows = grid
            w = max(len(r) for r in rows)
            cell = lambda p: rows[p[0]][p[1]] if p[1] < len(rows[p[0]]) else " "
            b = self.bounds or (0, len(rows) - 1, 0, w - 1)
            return cell, b
        else:                                            # a collection of (r, c) points
            pts = set(grid)
            keys = list(pts) + list(marks) or [(0, 0)]
            cell = lambda p: self.point if p in pts else self.empty
        if self.bounds:
            return cell, self.bounds
        rs = [k[0] for k in keys]
        cs = [k[1] for k in keys]
        return cell, (min(rs), max(rs), min(cs), max(cs))

    def _norm_marks(self, marks: Any) -> dict:
        if not marks:
            return {}
        if isinstance(marks, dict):
            out = {}
            for p, v in marks.items():
                if isinstance(v, tuple):
                    out[p] = v
                else:
                    ch = self._char(v)
                    out[p] = (ch, self.colors.get(ch, self.mark_style))
            return out
        return {p: ("@", self.colors.get("@", self.mark_style)) for p in marks}

    # --- drawing ---------------------------------------------------------------

    def _camera(self, focus, r0, r1, c0, c1, vh, vw) -> tuple[int, int]:
        """Top-left corner of the visible window. It only moves when the focus nears an edge, so it doesn't jitter."""
        cr, cc = self._cam or (r0, c0)

        def axis(f, lo, hi, cam, size):
            if hi - lo + 1 <= size:
                return lo
            if f is not None:
                m = size // 4
                if not (cam + m <= f <= cam + size - 1 - m):
                    cam = f - size // 2
            return max(lo, min(cam, hi - size + 1))

        fr, fc = focus if focus is not None else (None, None)
        self._cam = (axis(fr, r0, r1, cr, vh), axis(fc, c0, c1, cc, vw))
        return self._cam

    def _render(self) -> None:
        from rich.console import Console, Group
        from rich.live import Live
        from rich.text import Text

        if self._console is None:
            self._console = Console()
        grid, marks, highlight, info, focus = self._last
        marks = self._norm_marks(marks)
        hl = set(highlight) if highlight else set()
        cell, (r0, r1, c0, c1) = self._cells(grid, marks)

        width, height = self._console.size
        vh, vw = max(3, height - 3), max(10, width - 1)
        if focus is None and marks:
            focus = next(iter(marks))
        vr, vc = self._camera(focus, r0, r1, c0, c1, vh, vw)
        r_end, c_end = min(r1, vr + vh - 1), min(c1, vc + vw - 1)

        body = Text(no_wrap=True, overflow="crop")
        for r in range(vr, r_end + 1):
            run_style, buf = None, []
            for c in range(vc, c_end + 1):
                p = (r, c)
                if p in marks:
                    ch, style = marks[p]
                else:
                    v = cell(p)
                    ch, style = self._char(v), self._style(v)
                if p in hl:
                    style = f"{style} {self.highlight_style}".strip()
                if style != run_style and buf:
                    body.append("".join(buf), style=run_style)
                    buf = []
                run_style = style
                buf.append(ch)
            if buf:
                body.append("".join(buf), style=run_style)
            if r != r_end:
                body.append("\n")

        H, W = r1 - r0 + 1, c1 - c0 + 1
        view = "" if (H <= vh and W <= vw) else f"   view r{vr}-{r_end} c{vc}-{c_end} of {H}x{W}"
        status = Text(f"{LABEL + '  ' if LABEL else ''}frame {self.n}   {info}{view}", style="bold",
                      no_wrap=True, overflow="ellipsis")
        speed = "max" if not self.delay else f"{1 / self.delay:.0f} fps"
        keys = Text(no_wrap=True, overflow="ellipsis")
        if self._paused:
            keys.append(" PAUSED ", style="reverse yellow")
            keys.append(" ")
        keys.append(f"{speed}{f', every {self.every}th frame' if self.every > 1 else ''}   "
                    "space pause · n step · +/- speed · q skip", style="dim")

        if self._live is None:
            self._live = Live(console=self._console, auto_refresh=False, transient=False,
                              vertical_overflow="crop")
            self._live.start()
        self._live.update(Group(body, status, keys), refresh=True)
        self._rendered_last = True

    # --- timing & keys ---------------------------------------------------------

    @property
    def _interactive(self) -> bool:
        return msvcrt is not None and sys.stdin.isatty() and bool(self._console and self._console.is_terminal)

    def _key(self) -> str | None:
        if not self._interactive or not msvcrt.kbhit():
            return None
        ch = msvcrt.getwch()
        if ch in ("\x00", "\xe0"):                    # arrow/function keys come as two characters
            return {"M": "right", "K": "left", "H": "up", "P": "down"}.get(msvcrt.getwch())
        return ch

    def _wait(self) -> None:
        deadline = time.perf_counter() + self.delay
        while True:
            key = self._key()
            if key == " ":
                self._paused = not self._paused
                self._render()
                deadline = time.perf_counter() + self.delay
            elif key in ("n", "right") and self._paused:
                return
            elif key in ("+", "="):
                if self.delay > 1 / 500:
                    self.delay /= 2
                else:
                    self.delay, self.every = 0.0, self.every * 2
                self._render()
            elif key in ("-", "_"):
                if self.every > 1:
                    self.every //= 2
                else:
                    self.delay = min(2.0, (self.delay or 1 / 500) * 2)
                self._render()
            elif key in ("q", "Q", "\x1b"):
                self._render()
                if self._live is not None:
                    self._live.stop()
                    self._live = None
                self._stopped = True
                return

            if self._paused:
                if not self._interactive:             # no keyboard: hold briefly, then carry on
                    time.sleep(1.5)
                    self._paused = False
                    return
                time.sleep(0.02)
                continue
            if time.perf_counter() >= deadline:
                return
            time.sleep(min(0.01, max(0.0, deadline - time.perf_counter())))
