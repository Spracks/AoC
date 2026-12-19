# Usage guide

How to start, solve and submit an Advent of Code puzzle with the `aoc` helpers.
For the helper functions themselves (`ints`, `Grid`, `bfs`, ...), see
[AOC_USAGE.md](AOC_USAGE.md).

Commands are shown for PowerShell. There are two kinds:

| Command | Run it from |
|---|---|
| `python -m aoc ...` (`new`, `view`, `example`) | the top `Advent_of_Code` folder only |
| `python 1.py ...` (your solution file) | anywhere, usually inside its day folder |

---

## 1. One-time setup

1. Log in at <https://adventofcode.com>. Press **F12** → **Application** → **Cookies** →
   `https://adventofcode.com` and copy the value of `session` (a long hex string).
2. In the `Advent_of_Code` folder:
   ```powershell
   Set-Content .aoc_session "paste-the-value-here"
   ```
   The cookie lasts about a month. When downloads start failing with HTTP 400 or 500,
   copy a fresh one the same way.
3. Optional: AoC asks automated tools to identify themselves. Put a line like
   `personal aoc scripts - contact you@example.com` in a file named `.aoc_user_agent`.

Both files are in `.gitignore`, along with inputs, examples and `answers.json`.
AoC asks that inputs and puzzle text not be published.

---

## 2. Solving a puzzle, step by step

### Step 1: Create the puzzle folder
```powershell
python -m aoc new 2020 1
```
This creates:

```
2020\
  Day_1\
    1.py          your solution, from aoc\solution_template.py
    input.txt     your puzzle input (downloaded once, then read from disk)
    example.txt   the first code block from the puzzle page
```

It then prints the **viewer report** for your input (see section 4) and the commands for the
next step. Running `new` again is safe: it never overwrites `1.py`, and it doesn't download
anything it already has.

Options:
- `python -m aoc new`: leave out the year and day during December to get today's puzzle.
- `python -m aoc new --wait`: count down to the midnight (US Eastern) unlock, then download
  immediately.

### Step 2: Read the puzzle and check the data
Read the puzzle in the browser, then check two things in the viewer report:

- **Is `example.txt` really the example?** It's the first code block on the page, which is right
  almost every time. If not, fetch a later block (`python -m aoc example 2020 1 --which 1`,
  then `--which 2`, ...) or paste the example into `example.txt` yourself.
- **Which parse suggestion fits?** Each suggestion is run, and the report shows what it
  produces, e.g. `→ list[200] of int`.

### Step 3: Write the code
```powershell
cd 2020\Day_1
code 1.py          # or open it in any editor
```
The file already has everything wired up:

```python
def parse(raw: str):           # raw = the text of input.txt / example.txt (already read for you)
    return lines(raw)          # replace with the suggestion you picked, e.g. ints(raw)

def part1(data):
    show(data)                 # prints the type/shape of data; delete once it looks right
    return None                # return your answer

def part2(data):
    return None

run(parse, part1, part2, expected=(None, None))   # put the example answer(s) here, e.g. (514579, None)
```

- `parse` runs again for each part, so part 1 can modify its data without affecting part 2.
- A part that returns `None` shows as `-` and is skipped.

### Step 4: Run it
```powershell
python 1.py
```
```
=== 2020 day 1 ===
  example  part 1: 514579                   0.1 ms   ✓
  example  part 2: -
  input    part 1: 997899                   0.7 ms
  input    part 2: -
```
`✓` means the example answer matches `expected`. `✗ expected 514579` means it doesn't, so fix
that before submitting.

Run options (they can be combined):

| Flag | Effect |
|---|---|
| *(none)* | Example(s) with the `expected` check, then your real input, with timings |
| `-e` | Example only. Fastest loop while you're getting the logic right |
| `-r` | Real input only. **Skips the example check**, so `-r -s 1` submits without it |
| `-v` | Print the viewer report on the real input first (not with `-e`) |
| `-a` | Turn on animation (section 5). Usually with `-e`: `python 1.py -e -a` |
| `-f FILE` | Use FILE as the input, for your own test cases. Never submits |
| `-s 1` / `-s 2` | Submit that part's answer after running (Step 5) |
| `--force` | Submit even if the example check failed |

### Step 5: Submit part 1
```powershell
python 1.py -s 1
```
This runs everything, submits part 1's answer from your real input, and prints AoC's reply.

Before anything is sent, it checks:
- the part 1 example check passed (or you used `--force`),
- the answer isn't one AoC already marked wrong,
- the answer isn't on the wrong side of an earlier "too high" or "too low" reply,
- the part isn't already solved (it just tells you whether your answer matches).

Every reply is recorded in `answers.json` in the day folder. Possible outcomes:

| AoC says | What it means |
|---|---|
| "That's the right answer!" | Done. Part 2 is now visible on the puzzle page |
| "That's not the right answer ... too high/low" | Logged. The next guess must respect the limit |
| "You gave an answer too recently" | AoC makes you wait after a wrong answer (about 1 minute, longer after repeated misses). Wait and resubmit |
| "You don't seem to be solving the right level" | That part is already solved (e.g. you solved it in the browser) |

### Step 6: Part 2
1. Refresh the puzzle page in your browser to see part 2.
2. If part 2 has a **new example**, paste it into `example2.txt` in the day folder. Or, from
   the top folder: `python -m aoc example 2020 1 --part 2`. Part 2 uses `example2.txt` if it
   exists, otherwise `example.txt`.
3. Add the part 2 example answer: `expected=(514579, 241861950)`.
4. Write `part2`, run `python 1.py`, then submit with `python 1.py -s 2`.

### Step 7: Next puzzle
```powershell
cd ..\..
python -m aoc new 2020 2
```

---

## 3. All `python -m aoc` commands

Run these from the top `Advent_of_Code` folder.

| Command | What it does |
|---|---|
| `python -m aoc new YEAR DAY` | Create the day folder and solution file, download input + example, show the viewer report |
| `python -m aoc new YEAR DAY --wait` | Same, but wait for the unlock first |
| `python -m aoc view YEAR DAY` | Viewer report on the input |
| `python -m aoc view YEAR DAY --example` | ...on `example.txt` (add `--part 2` for `example2.txt`) |
| `python -m aoc view YEAR DAY -n 20` | Preview 20 lines instead of 8 |
| `python -m aoc view path\to\file.txt` | ...on any text file |
| `python -m aoc view --clip` | ...on whatever is on the clipboard (copy an example from the browser) |
| `python -m aoc example YEAR DAY` | Re-download the example into `example.txt` |
| `python -m aoc example YEAR DAY --which 1` | Use the 2nd code block on the page instead (0 = first) |
| `python -m aoc example YEAR DAY --part 2` | Take the block from part 2's text into `example2.txt` (only after part 1 is solved) |
| `python -m aoc --help` / `python -m aoc view --help` | Built-in help |

YEAR and DAY can be left out during December.

---

## 4. The viewer report

The report appears after `new`, from `python -m aoc view`, from `python 1.py -v`, or from
`view(raw)` in your code. In order, it shows:

1. **Stats**: characters, lines, blank lines, line lengths, which characters appear and how often,
   and lines that start or end with spaces.
2. **What `open(path).read()` returns**: the exact string with `\n` visible, and warnings for
   classic traps (the trailing newline that gives `raw.split('\n')` an empty last item, Windows `\r\n`).
3. **The lines**, numbered from 0 like `lines(raw)[i]`, with trailing spaces shown as `·`. Grids get
   a column ruler so you can read `(r, c)` coordinates directly.
4. **Format guess and parse suggestions**: grid, columns of numbers, lines that all share one
   shape (`move {} from {} to {}`), sections separated by blank lines, instruction lists, and more.
   Every suggestion is run, and the report shows the resulting type and a sample.

Inside your code:
- `show(x)` prints the type and shape of anything, like `list[1000] of list[2] of int`.
- `data = show(parse(raw))` works too, because `show` returns its argument.

---

## 5. Animation for debugging

Add an animator to your solution file and call `frame()` inside your simulation loop. It does
nothing unless you run with `-a`, so the calls can stay in your code.

```python
anim = Animator()

def part1(G):
    ...
    while ...:
        ...
        anim.frame(G, marks={pos: "@"}, highlight=seen, info=f"step {i}", pause_if=pos == goal)
```
```powershell
python 1.py -e -a
```

| Key | Action |
|---|---|
| space | pause / resume |
| `n` or → | one step while paused |
| `+` / `-` | faster / slower (at top speed it starts skipping frames) |
| `q` | stop animating; the solution keeps running and prints its answer |

All the settings (`marks`, `highlight`, `focus`, `fps`, `every`, colors) are listed in
[AOC_USAGE.md](AOC_USAGE.md#9-animation).

---

## 6. Troubleshooting

| Problem | Fix |
|---|---|
| `No module named aoc` | `python -m aoc` only works from the top `Advent_of_Code` folder: `cd` back up |
| `No session cookie found` | Do the one-time setup (section 1) |
| `HTTP 400` / `HTTP 500` when downloading | The session cookie has expired: copy a fresh one |
| `HTTP 404` | Wrong year/day, or the puzzle isn't unlocked yet |
| `unlocks in 3:12:09` | Too early; `new --wait` waits for the unlock |
| `no <pre> block found` | The puzzle shows its example inline. Paste it into `example.txt` |
| `no example.txt` when running | Same: paste the example into the file named in the message |
| Example check `✗` but you're sure | Check `example.txt` (`python -m aoc view YEAR DAY --example`). If it's right and you still want to submit, use `--force` |
| `Not sent: ... already marked wrong` | Working as intended. To clear the history, delete that part's entry in `answers.json` |
| Want a fresh copy of the input | Delete `input.txt` and run `python 1.py` again (or `python -m aoc new YEAR DAY`) |
| Odd symbols instead of `✓ → ·` | The terminal isn't using UTF-8. Windows Terminal and VS Code are fine |

---

## 7. Layout and settings

```
Advent_of_Code\
  .aoc_session            your cookie (private)
  .aoc_user_agent         optional contact line (private)
  README.md               overview, quick start and a one-table cheat sheet
  USAGE.md                this file: workflow, commands, flags, troubleshooting
  AOC_USAGE.md            reference for every helper function, with examples
  aoc\                    the helper package
    solution_template.py  edit this to change what new solution files start with
  2020\
    Day_1\  1.py  input.txt  example.txt  [example2.txt]  [answers.json]
```

The folder and file names come from two settings at the top of `aoc\data.py`:
`DAY_DIR = "Day_{day}"` and `SOLUTION_FILE = "{day}.py"`.
