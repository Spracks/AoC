"""Fetching inputs and examples, caching them, and submitting answers.

Files for each day live in <root>/<year>/Day_<day>/ (names set by DAY_DIR / SOLUTION_FILE below):
    <day>.py       your solution, created from solution_template.py
    input.txt      your puzzle input (fetched once, then read from disk)
    example.txt    the first example block from the puzzle text
    example2.txt   optional separate example for part 2
    answers.json   record of submissions (keeps you from resending a known-wrong answer)

Setup (once): put your adventofcode.com session cookie in <root>/.aoc_session,
or set the AOC_SESSION environment variable.  See README.md.
"""
from __future__ import annotations

import html
import json
import os
import re
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path

__all__ = ["ROOT", "DAY_DIR", "SOLUTION_FILE", "day_dir", "get_input", "get_example", "fetch_example", "submit", "unlock_time"]

ROOT = Path(__file__).resolve().parent.parent
BASE = "https://adventofcode.com"
DAY_DIR = "Day_{day}"            # folder inside the year folder, e.g. 2020/Day_1
SOLUTION_FILE = "{day}.py"       # solution file inside the day folder, e.g. 1.py
EST = timezone(timedelta(hours=-5))          # puzzles unlock at midnight US Eastern (UTC-5 in December)


def day_dir(year: int, day: int) -> Path:
    return ROOT / str(year) / DAY_DIR.format(year=year, day=day)


def unlock_time(year: int, day: int) -> datetime:
    return datetime(year, 12, day, tzinfo=EST)


def _read_setting(env: str, filename: str) -> str | None:
    if os.environ.get(env):
        return os.environ[env].strip()
    f = ROOT / filename
    if f.exists():
        return f.read_text().strip() or None
    return None


def _http(path: str, form: dict | None = None, auth: bool = True) -> str:
    session = _read_setting("AOC_SESSION", ".aoc_session")
    if not session and auth:
        raise RuntimeError(f"No session cookie found. Put it in {ROOT / '.aoc_session'} "
                           "or set AOC_SESSION (see README.md).")
    # AoC asks automated tools to identify themselves; put your contact details in .aoc_user_agent
    ua = _read_setting("AOC_USER_AGENT", ".aoc_user_agent") or "personal aoc-helpers script (python urllib)"
    headers = {"User-Agent": ua}
    if session:
        headers["Cookie"] = f"session={session}"
    data = urllib.parse.urlencode(form).encode() if form else None
    req = urllib.request.Request(BASE + path, data=data, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=15) as r:
            return r.read().decode("utf-8")
    except urllib.error.HTTPError as e:
        hint = {400: "session cookie is probably expired or wrong",
                404: "puzzle not unlocked yet, or wrong year/day",
                500: "session cookie is probably expired or wrong"}.get(e.code, "")
        raise RuntimeError(f"HTTP {e.code} for {path}" + (f" ({hint})" if hint else "")) from None


def _save(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", newline="") as f:       # write the text exactly as received
        f.write(text)


def get_input(year: int, day: int, refresh: bool = False) -> str:
    """Your puzzle input as one string, exactly as read() returns it. Fetched once, then cached."""
    path = day_dir(year, day) / "input.txt"
    if path.exists() and not refresh:
        return path.read_text()
    wait = unlock_time(year, day) - datetime.now(timezone.utc)
    if wait.total_seconds() > 0:
        raise RuntimeError(f"{year} day {day} unlocks in {str(wait).split('.')[0]}")
    text = _http(f"/{year}/day/{day}/input")
    _save(path, text)
    return text


def _code_blocks(page: str, part: int) -> list[str]:
    articles = re.findall(r'<article class="day-desc">(.*?)</article>', page, re.S)
    if len(articles) < part:
        return []
    blocks = re.findall(r"<pre><code>(.*?)</code></pre>", articles[part - 1], re.S)
    return [html.unescape(re.sub(r"<[^>]+>", "", b)) for b in blocks]


def fetch_example(year: int, day: int, part: int = 1, which: int = 0, save: bool = True) -> str | None:
    """Download the puzzle page and pull out the example block for a part.

    part=1 saves to example.txt, part=2 saves to example2.txt.  `which` chooses among
    several <pre> blocks (the first one is usually the example input).  Part 2's text is
    only on the page after you've solved part 1, and it only has a block if part 2
    brings a new example."""
    page = _http(f"/{year}/day/{day}", auth=False)     # puzzle pages are public; the cookie adds part 2
    blocks = _code_blocks(page, part)
    if len(blocks) <= which:
        return None
    text = blocks[which]
    if save:
        _save(day_dir(year, day) / ("example.txt" if part == 1 else f"example{part}.txt"), text)
    return text


def get_example(year: int, day: int, part: int = 1) -> str | None:
    """Cached example text for a part. Part 2 falls back to example.txt. Never touches the network."""
    d = day_dir(year, day)
    for name in ([f"example{part}.txt"] if part > 1 else []) + ["example.txt"]:
        if (d / name).exists():
            return (d / name).read_text()
    return None


# --- submitting ---------------------------------------------------------------

def _load_log(year: int, day: int) -> dict:
    p = day_dir(year, day) / "answers.json"
    return json.loads(p.read_text()) if p.exists() else {}


def _save_log(year: int, day: int, log: dict) -> None:
    (day_dir(year, day) / "answers.json").write_text(json.dumps(log, indent=2))


def submit(answer, part: int, year: int, day: int) -> bool | None:
    """Submit an answer. Returns True if correct, False if wrong, None if nothing was sent.

    Checks against previous submissions first: an answer already marked wrong is never
    sent again, and once AoC has said "too high" or "too low", any answer on the wrong
    side of that bound is rejected before it is sent."""
    ans = str(answer).strip()
    log = _load_log(year, day)
    rec = log.setdefault(str(part), {"correct": None, "wrong": [], "low": None, "high": None})

    if rec["correct"] is not None:
        print(f"Part {part} is already solved with {rec['correct']}. "
              + ("Same answer." if ans == rec["correct"] else f"Your new answer {ans} DIFFERS."))
        return ans == rec["correct"]
    if ans in rec["wrong"]:
        print(f"Not sent: {ans} was already marked wrong.")
        return False
    if re.fullmatch(r"-?\d+", ans):
        v = int(ans)
        if rec["low"] is not None and v <= rec["low"]:
            print(f"Not sent: {ans} <= {rec['low']}, and {rec['low']} was too low.")
            return False
        if rec["high"] is not None and v >= rec["high"]:
            print(f"Not sent: {ans} >= {rec['high']}, and {rec['high']} was too high.")
            return False

    page = _http(f"/{year}/day/{day}/answer", {"level": part, "answer": ans})
    m = re.search(r"<article>(.*?)</article>", page, re.S)
    msg = html.unescape(re.sub(r"<[^>]+>", "", m[1] if m else page)).strip()
    msg = re.sub(r"\s*\[Return to Day \d+\]|\s*\[Continue to Part Two\]", "", msg)

    result = None
    if "That's the right answer" in msg:
        rec["correct"] = ans
        result = True
    elif "not the right answer" in msg:
        rec["wrong"].append(ans)
        if re.fullmatch(r"-?\d+", ans):
            if "too high" in msg:
                rec["high"] = min(int(ans), rec["high"] if rec["high"] is not None else int(ans))
            elif "too low" in msg:
                rec["low"] = max(int(ans), rec["low"] if rec["low"] is not None else int(ans))
        result = False
    _save_log(year, day, log)
    print(msg)
    return result
