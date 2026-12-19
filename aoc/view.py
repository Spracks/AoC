"""Data viewer: see what the raw input looks like and what parsing it will give you.

    view(raw)       report on the raw text: what open().read() returns, a line preview with
                    visible whitespace, a guess at the format, and suggested parse code
                    (each suggestion is run, and its result is shown)
    show(obj)       the shape of any parsed object, e.g. "list[1000] of list[2] of int",
                    plus a short sample.  It returns obj, so you can wrap it inline:
                    data = show(parse(raw))
"""
from __future__ import annotations

import os
import re
import reprlib
import sys
from collections import Counter
from pathlib import Path
from typing import Any

from . import parse as P
from .grid import Grid

__all__ = ["view", "show", "describe"]


# --- output helpers -----------------------------------------------------------

def _u(fancy: str, plain: str) -> str:
    """Use the unicode symbol only when the terminal can print it."""
    try:
        fancy.encode(sys.stdout.encoding or "ascii")
        return fancy
    except (UnicodeEncodeError, LookupError):
        return plain


def _rule(title: str = "", width: int = 78) -> str:
    bar = _u("─", "-")
    if not title:
        return bar * width
    return f"{bar * 2} {title} " + bar * max(3, width - len(title) - 4)


_R = reprlib.Repr()
_R.maxlevel, _R.maxlist, _R.maxtuple, _R.maxset, _R.maxfrozenset = 4, 4, 6, 6, 6
_R.maxdict, _R.maxdeque, _R.maxstring, _R.maxother, _R.maxlong = 4, 4, 60, 60, 40


def _short(obj: Any) -> str:
    return _R.repr(obj)


# --- describe / show ----------------------------------------------------------

_LEN_RE = re.compile(r"^(\w+)\[(\d+)(?:\.\.(\d+))?\](.*)$", re.S)
_SAMPLE = 300


def _merge(descs: list[str]) -> str:
    """Combine element descriptions: 'str[3]','str[5]' -> 'str[3..5]'; 'int','str[2]' -> '(int | str[2])'."""
    uniq = list(dict.fromkeys(descs))
    if len(uniq) == 1:
        return uniq[0]
    groups: dict[tuple, list[int]] = {}
    for d in uniq:
        m = _LEN_RE.match("str[1]" if d == "char" else d)
        if m:
            groups.setdefault((m[1], m[4]), []).extend([int(m[2]), int(m[3] or m[2])])
        else:
            groups.setdefault((d, None), [])
    parts = []
    for (head, rest), ns in groups.items():
        if rest is None:
            parts.append(head)
        else:
            lo, hi = min(ns), max(ns)
            parts.append(f"{head}[{lo}]{rest}" if lo == hi else f"{head}[{lo}..{hi}]{rest}")
    if len(parts) == 1:
        return parts[0]
    if len(parts) <= 3:
        return "(" + " | ".join(parts) + ")"
    return f"mixed({len(parts)} kinds)"


def describe(obj: Any) -> str:
    """A one-line type/shape summary, e.g. 'list[140] of list[140] of char'."""
    if isinstance(obj, bool):
        return "bool"
    if isinstance(obj, (int, float, complex)):
        return type(obj).__name__
    if isinstance(obj, str):
        return "char" if len(obj) == 1 else f"str[{len(obj)}]"
    if hasattr(obj, "shape") and hasattr(obj, "dtype"):          # numpy array
        return f"{type(obj).__name__}{tuple(obj.shape)} {obj.dtype}"
    if isinstance(obj, Grid):
        inner = _merge([describe(x) for row in obj.rows[:20] for x in row[:20]]) if obj.h else "?"
        return f"Grid[{obj.h}x{obj.w}] of {inner}"
    name = type(obj).__name__
    if isinstance(obj, dict):
        if not obj:
            return f"{name}[0]"
        keys = list(obj)[:_SAMPLE]
        k = _merge([describe(x) for x in keys])
        v = _merge([describe(obj[x]) for x in keys])
        return f"{name}[{len(obj)}] {{{k}: {v}}}"
    if isinstance(obj, tuple) and 0 < len(obj) <= 8:
        return "tuple(" + ", ".join(describe(x) for x in obj) + ")"
    try:
        n = len(obj)
        it = iter(obj)
    except TypeError:
        return name
    if n == 0:
        return f"{name}[0]"
    sample = [x for _, x in zip(range(_SAMPLE), it)]
    return f"{name}[{n}] of {_merge([describe(x) for x in sample])}"


def _is_charish(x: Any) -> bool:
    return (isinstance(x, str) and len(x) == 1) or (isinstance(x, int) and 0 <= x <= 9)


def _grid_rows(obj: Any) -> list[str] | None:
    """If obj is a rectangular grid of chars/digits, return its rows as strings."""
    if isinstance(obj, Grid):
        rows = obj.rows
    elif isinstance(obj, list) and len(obj) > 1 and all(isinstance(r, (list, str)) for r in obj[:50]):
        rows = obj
    else:
        return None
    if len({len(r) for r in rows}) != 1 or not rows[0]:
        return None
    if not all(_is_charish(x) for r in rows[:50] for x in r):
        return None
    if not isinstance(rows[0][0], str) and len(rows[0]) < 5:    # [[3, 4], [1, 2]] reads better as a list
        return None
    if any(" " in r for r in rows[:50]):                       # quoted reprs keep spaces visible
        return None
    return ["".join(str(x) for x in r) for r in rows]


def _show_lines(obj: Any, n: int = 5, indent: str = "") -> list[str]:
    out = [f"{indent}{_u('→', '->')} {describe(obj)}"]
    rows = _grid_rows(obj)
    if rows:
        for r in rows[:n]:
            out.append(f"{indent}    {r[:100]}{'…' if len(r) > 100 else ''}")
        if len(rows) > n:
            out.append(f"{indent}    {_u('⋮', '...')}  ({len(rows) - n} more rows)")
    else:
        out.append(f"{indent}    {_short(obj)}")
    return out


def show(obj: Any, n: int = 5, label: str | None = None) -> Any:
    """Print the type/shape of obj and a short sample, then return obj unchanged."""
    if label:
        print(label)
    print("\n".join(_show_lines(obj, n)))
    return obj


# --- input analysis -----------------------------------------------------------

_SEP_CHARS = set(" \t,;:|-/~>=")      # characters that can sit between numbers on a "numbers only" line
_SPLITTERS = [" -> ", " => ", " <-> ", ": ", " | ", " = ", " - ", " "]
_VALUE_TOKEN = {"ints": re.compile(r"(-?\d+|[A-Za-z0-9_]+)"), "uints": re.compile(r"(\d+|[A-Za-z0-9_]+)")}


def _fmt_counts(c: Counter, k: int = 10) -> str:
    parts = [f"{ch!r}×{n:,}" for ch, n in c.most_common(k)]
    if len(c) > k:
        parts.append(f"… {len(c) - k} more")
    return "  ".join(parts)


def _line_template(ls: list[str], nf: str) -> str | None:
    """If every line has the same token structure, return a scan() pattern for it,
    with {} wherever the lines differ."""
    tok = _VALUE_TOKEN[nf]
    split = [tok.split(l) for l in ls]
    if len({len(s) for s in split}) != 1:
        return None
    n = len(split[0])
    if any(tuple(s[i] for i in range(0, n, 2)) != tuple(split[0][i] for i in range(0, n, 2)) for s in split):
        return None                       # separators differ between lines
    out = []
    for i in range(n):
        if i % 2 == 0:
            out.append(split[0][i])
        else:
            vals = {s[i] for s in split}
            out.append(split[0][i] if len(vals) == 1 else "{}")
    t = "".join(out)
    return t if "{}" in t else None


def _analyze(block: str, name: str):
    """Look at one chunk of text and return (kind, notes, suggestions, primary).

    suggestions: list of (code, comment); code is a single 'target = expr' statement
    primary:     an expression template with {x} standing in for the text (used for multi-section inputs)
    """
    ls = block.split("\n")
    nl = len(ls)
    lens = [len(l) for l in ls]
    chars = Counter(block.replace("\n", ""))
    notes: list[str] = []
    sugg: list[tuple[str, str]] = []

    neg_real = bool(re.search(r"(?<![\w)\]])-\d", block))
    ranges = bool(re.search(r"\d-\d", block))
    nf = "uints" if ranges and not neg_real else "ints"
    num_re = re.compile(r"\d+") if nf == "uints" else re.compile(r"-?\d+")
    if ranges:
        notes.append("'-' between digits (like '2-4'): " + (
            "suggestions use uints() so '2-4' -> [2, 4] instead of [2, -4]" if nf == "uints"
            else "there are negative numbers too, so check whether ints() splits these correctly"))
    has_letters = any(ch.isalpha() for ch in chars)
    nums = [num_re.findall(l) for l in ls]
    all_nums = [int(x) for row in nums for x in row]
    leftover = set(num_re.sub("", block)) - {"\n"}

    def num_range() -> str:
        if not all_nums:
            return ""
        neg = "  (has negatives)" if min(all_nums) < 0 else ""
        return f"values {min(all_nums):,} .. {max(all_nums):,}{neg}"

    # single line -------------------------------------------------------------
    if nl == 1:
        s = ls[0]
        if s.isdigit() and len(s) > 1:
            notes.append(f"one line of {len(s):,} digits")
            sugg += [(f"digits = [int(c) for c in {name}.strip()]", "each digit on its own"),
                     (f"n = int({name})", "the whole line as one number")]
            return "digits", notes, sugg, "[int(c) for c in {x}.strip()]"
        if all_nums and not has_letters and leftover <= _SEP_CHARS:
            seps = Counter(ch for ch in num_re.sub(" ", s) if ch != " ") or Counter(" ")
            notes.append(f"one line of {len(all_nums):,} numbers, separated by {seps.most_common(1)[0][0]!r}; {num_range()}")
            sugg.append((f"nums = {nf}({name})", "every number in order"))
            return "nums", notes, sugg, f"{nf}({{x}})"
        if "," in s:
            sep = ", " if ", " in s else ","
            notes.append(f"one line, {s.count(sep) + 1:,} comma-separated items")
            sugg.append((f"items = {name}.strip().split({sep!r})", ""))
            return "csv", notes, sugg, f"{{x}}.strip().split({sep!r})"
        notes.append(f"one line, {len(s):,} characters: {_fmt_counts(chars, 8)}")
        sugg.append((f"s = {name}.strip()", ""))
        return "str", notes, sugg, "{x}.strip()"

    uniform = len(set(lens)) == 1 and lens[0] >= 2

    # digit grid (or a list of same-width numbers) ------------------------------
    if uniform and set(chars) <= set("0123456789"):
        # short lines with no leading zeros are more likely numbers than a grid
        numberish = lens[0] <= 6 and not any(l[0] == "0" for l in ls)
        grid_s = [(f"G = Grid({name}, int)", "G[r, c] -> int; G.neighbors4(p); G.find(0)"),
                  (f"g = digit_grid({name})", "plain list of lists: g[r][c]")]
        nums_s = [(f"nums = ints({name})", "one number per line")]
        if numberish:
            notes.append(f"{nl:,} numbers, one per line, all {lens[0]} digits wide "
                         "(could also be a digit grid; both are shown)")
            sugg += nums_s + grid_s[1:]
            return "num-lines", notes, sugg, "ints({x})"
        notes.append(f"digit grid: {nl} rows x {lens[0]} cols  (G[r, c], r = row from the top)")
        sugg += grid_s
        return "digit-grid", notes, sugg, "digit_grid({x})"

    # numbers-only lines ------------------------------------------------------
    if all_nums and not has_letters and all(nums) and leftover <= _SEP_CHARS:
        per = [len(r) for r in nums]
        sep_desc = ", ".join(repr(c) for c in sorted(leftover)) or "none"
        notes.append(f"{nl:,} lines of numbers only; separators: {sep_desc}; {num_range()}")
        if set(per) == {1}:
            notes.append("one number per line")
            sugg.append((f"nums = {nf}({name})", "list of ints, one per line"))
            return "num-lines", notes, sugg, f"{nf}({{x}})"
        sugg.append((f"rows = [{nf}(line) for line in {name}.splitlines()]", "one list of ints per line"))
        if len(set(per)) == 1:
            k = per[0]
            notes.append(f"exactly {k} numbers on every line")
            if k == 2:
                sugg.append(("left, right = map(list, zip(*rows))", "the two columns"))
            elif k <= 6:
                sugg.append(("cols = [list(c) for c in zip(*rows)]", f"the {k} columns"))
        else:
            notes.append(f"numbers per line varies: {min(per)} .. {max(per)}")
        return "num-rows", notes, sugg, f"[{nf}(l) for l in {{x}}.splitlines()]"

    # character grid ----------------------------------------------------------
    if uniform and (" " not in chars or len(chars) <= 6) and not re.search(r"[A-Za-z]{2,} [A-Za-z]", block):
        notes.append(f"character grid: {nl} rows x {lens[0]} cols  (G[r, c], r = row from the top)")
        notes.append(f"cells: {_fmt_counts(chars)}")
        rare = [ch for ch, k in chars.items() if k <= 3 and len(chars) > 1]
        for ch in rare[:6]:
            where = [(r, l.index(ch)) for r, l in enumerate(ls) if ch in l]
            notes.append(f"{ch!r} appears {chars[ch]}x, first at (r, c) = {where[0]}")
        if set(chars) <= set("<>^v"):
            notes.append("only arrow characters, so this may be a list of moves: \"\".join(lines(raw))")
        sugg += [(f"G = Grid({name})", "G[r, c]; G.find(ch); G.neighbors4(p); print(G)"),
                 (f"g = grid_dict({name})", "{(r, c): ch}; `p in g` is the bounds check")]
        if rare:
            sugg.append((f"start = Grid({name}).find({rare[0]!r})", "position of a special cell"))
        return "grid", notes, sugg, "char_grid({x})"

    # general text lines ------------------------------------------------------
    notes.append(f"{nl:,} lines of text, length {min(lens)} .. {max(lens)}")
    tmpl = _line_template(ls, nf)
    if tmpl:
        notes.append(f"every line has the shape:  {tmpl}")
        varying_numeric = tmpl.count("{}") == len(nums[0]) and all(
            len(r) == len(nums[0]) for r in nums)
        sugg.append((f"rows = [scan({tmpl!r}, line) for line in {name}.splitlines()]",
                     "each {} pulled out, with numbers converted"))
        if all_nums and varying_numeric:
            sugg.append((f"rows = [{nf}(line) for line in {name}.splitlines()]", "just the numbers"))
        return "templated", notes, sugg, f"[scan({tmpl!r}, l) for l in {{x}}.splitlines()]"

    firsts = Counter(l.split()[0] if l.split() else "" for l in ls)
    if nl >= 4 and len(firsts) <= 10:
        notes.append(f"first word of each line: {_fmt_counts(firsts, 10)}")
    shapes = Counter(num_re.sub("{}", l) for l in ls)
    if 1 < len(shapes) <= 6 and all("{}" in s for s in shapes):
        notes.append(f"{len(shapes)} line shapes (numbers shown as {{}}):")
        notes += [f"    {k:>5,}x  {s}" for s, k in shapes.most_common()]
    for sp in _SPLITTERS:
        if all(l.count(sp) == 1 for l in ls):
            notes.append(f"every line contains {sp!r} exactly once")
            sugg.append((f"pairs = [line.split({sp!r}) for line in {name}.splitlines()]", "left and right halves"))
            break
    if all_nums:
        sugg.append((f"rows = [{nf}(line) for line in {name}.splitlines()]", "just the numbers from each line"))
    if nl >= 4 and len(firsts) <= 10 and not uniform:
        sugg.append((f"instrs = [tokens(line) for line in {name}.splitlines()]",
                     "split each line into words and numbers"))
    if uniform or (" " in chars and max(lens) - min(lens) <= 3):
        notes.append("lines are (nearly) equal width with spaces, so the columns may carry meaning")
        sugg.append((f"cols = transpose(lines({name}))", "read the text column by column"))
    sugg.append((f"ls = lines({name})", "list of str"))
    return "text", notes, sugg, "{x}.splitlines()"


def _run_suggestions(sugg, ns: dict, indent: str = "  ") -> list[str]:
    out = []
    arrow = _u("▸", ">")
    for code, comment in sugg:
        out.append(f"{indent}{arrow} {code}" + (f"    # {comment}" if comment else ""))
        target = code.split(" = ", 1)[0]
        try:
            exec(code, ns)
            for t in [t.strip() for t in target.split(",")]:
                lab = f"{t}: " if "," in target else ""
                res = _show_lines(ns[t], n=3, indent=indent + "   ")
                res[0] = res[0].replace(_u("→", "->") + " ", _u("→", "->") + " " + lab, 1)
                out += res
        except Exception as e:                       # the error itself tells you something
            out.append(f"{indent}   (raises {type(e).__name__}: {e})")
    return out


def _visible(line: str, maxw: int = 100) -> str:
    stripped = line.rstrip(" ")
    trail = len(line) - len(stripped)
    s = stripped.replace("\t", _u("→", "\\t")) + _u("·", "~") * trail
    s = s.replace("\r", "\\r")
    if len(s) > maxw:
        s = s[:maxw] + f"{_u('…', '...')} (+{len(s) - maxw} chars)"
    return s


def _load(src) -> tuple[str, str, bool]:
    """Returns (text exactly as open(path).read() gives it, label, file_had_crlf)."""
    if isinstance(src, Path) or (isinstance(src, str) and "\n" not in src and len(src) < 260
                                 and os.path.isfile(src)):
        p = Path(src)
        with open(p, newline="") as f:    # untranslated, just to detect \r\n on disk
            disk_crlf = "\r\n" in f.read()
        with open(p) as f:                # what your code will actually see
            return f.read(), "/".join(p.resolve().parts[-2:]), disk_crlf
    return src, "string", False


def view(src: str | Path, n: int = 8, suggest: bool = True) -> str:
    """Print a report on raw puzzle input (a string, or a path to a file). Returns the raw string."""
    raw, label, disk_crlf = _load(src)
    out = [_rule(f"INPUT VIEW ({label})")]
    if not raw.strip():
        out.append("(empty input)")
        print("\n".join(out))
        return raw

    crlf = "\r\n" in raw
    text = raw.replace("\r\n", "\n")
    body = text.strip("\n")
    ls = body.split("\n")
    lens = [len(l) for l in ls]
    blank = sum(1 for l in ls if not l.strip())
    chars = Counter(body.replace("\n", ""))

    out.append(f"chars: {len(raw):,}   lines: {len(ls):,}   blank lines: {blank}   "
               f"ends with newline: {'yes' if text.endswith(chr(10)) else 'no'}"
               + ("   Windows CRLF: yes" if crlf else "")
               + ("   tabs: yes" if "\t" in raw else ""))
    out.append(f"line length: " + (f"{lens[0]} (all lines equal)" if len(set(lens)) == 1
                                   else f"min {min(lens)}, max {max(lens)}"))
    trailing = sum(1 for l in ls if l != l.rstrip(" \t"))
    leading = sum(1 for l in ls if l.strip() and l != l.lstrip(" \t"))
    if trailing or leading:
        out.append(f"whitespace: {leading} lines start with spaces, {trailing} end with spaces. "
                   "Don't .strip() lines if column positions matter.")
    if len(chars) <= 16:
        out.append(f"characters: {_fmt_counts(chars, 16)}")
    else:
        cats = []
        for nm, pred in (("lowercase", str.islower), ("uppercase", str.isupper), ("digits", str.isdigit)):
            if any(pred(c) for c in chars):
                cats.append(nm)
        other = "".join(sorted(c for c in chars if not c.isalnum()))
        out.append(f"characters: {len(chars)} distinct: {', '.join(cats)}"
                   + (f", plus {other!r}" if other else ""))

    # what read() hands you
    out.append("")
    out.append(_rule("open(path).read() returns"))
    head = repr(raw[:160])
    out.append(f"  {head}" + (f"  {_u('…', '...')}" if len(raw) > 160 else ""))
    if len(raw) > 160:
        out.append(f"  {_u('…', '...')} {raw[-50:]!r}")
    if text.endswith("\n"):
        out.append("  NOTE: it ends with '\\n', so raw.split('\\n') leaves an empty '' at the end. "
                   "Use raw.splitlines() or lines(raw).")
    if crlf:
        out.append("  NOTE: \\r\\n line endings. raw.splitlines() handles them; raw.split('\\n') leaves a '\\r' on each line.")
    if disk_crlf:
        out.append("  (The file on disk has Windows \\r\\n line endings. open() in text mode turns them into '\\n',"
                   " and the above is what you actually get.)")

    # line preview
    out.append("")
    grid_like = len(set(lens)) == 1 and 2 <= lens[0] <= 100 and len(ls) > 1
    out.append(_rule(f"lines (0-indexed, as in lines(raw)[i]; {_u('·', '~')}=trailing space)"))
    w = len(str(len(ls) - 1))
    bar = _u("│", "|")
    if grid_like:
        tens = "".join(str(c // 10 % 10) if c % 10 == 0 else " " for c in range(lens[0]))
        ones = "".join(str(c % 10) for c in range(lens[0]))
        out.append(f"  {' ' * w}   {tens}")
        out.append(f"  {' ' * w}   {ones}")
    show_idx = list(range(min(n, len(ls))))
    tail = [i for i in range(max(n, len(ls) - 2), len(ls))]
    for i in show_idx:
        out.append(f"  {i:>{w}} {bar} {_visible(ls[i])}")
    if tail and tail[0] > show_idx[-1] + 1:
        out.append(f"  {' ' * w} {_u('⋮', ':')}   ({tail[0] - show_idx[-1] - 1:,} lines not shown)")
    for i in tail:
        if i not in show_idx:
            out.append(f"  {i:>{w}} {bar} {_visible(ls[i])}")

    # format guess + suggestions
    if suggest:
        out.append("")
        out.append(_rule("format guess and parse suggestions (each one is run below)"))
        base_ns = {k: getattr(P, k) for k in P.__all__} | {"Grid": Grid}
        paras = P.paragraphs(raw)
        if len(paras) == 1:
            kind, notes, sugg, _ = _analyze(body, "raw")
            out += [f"  {_u('•', '*')} {x}" for x in notes]
            out.append("")
            out += _run_suggestions(sugg, dict(base_ns, raw=raw))
        else:
            sizes = [p.count("\n") + 1 for p in paras]
            size_txt = ", ".join(map(str, sizes[:12])) + (", …" if len(sizes) > 12 else "")
            out.append(f"  {_u('•', '*')} {len(paras)} sections separated by blank lines "
                       f"(lines per section: {size_txt})")
            if len(paras) == 2:
                out += _run_suggestions([("top, bottom = paragraphs(raw)", "the two sections as strings")],
                                        dict(base_ns, raw=raw))
                for nm, p in zip(("top", "bottom"), paras):
                    kind, notes, sugg, _ = _analyze(p, nm)
                    out.append("")
                    out.append(f"  [{nm}]  ({kind})")
                    out += [f"    {_u('•', '*')} {x}" for x in notes]
                    out += _run_suggestions(sugg, dict(base_ns, **{nm: p}), indent="    ")
            else:
                results = [_analyze(p, "sec") for p in paras]
                kinds = Counter(r[0] for r in results)
                prims = {r[3] for r in results}
                out.append(f"  {_u('•', '*')} section kinds: {_fmt_counts(kinds)}")
                sugg = [("secs = paragraphs(raw)", "list of section strings"),
                        ("secs = blocks(raw)", "list of sections, each a list of lines")]
                if len(prims) == 1:
                    expr = prims.pop().format(x="s")
                    sugg.append((f"data = [{expr} for s in paragraphs(raw)]", "every section parsed the same way"))
                out += _run_suggestions(sugg, dict(base_ns, raw=raw))
                kind, notes, sugg1, _ = results[0]
                out.append("")
                out.append(f"  [first section, as `sec`]  ({kind})")
                out += [f"    {_u('•', '*')} {x}" for x in notes]
                out += _run_suggestions(sugg1, dict(base_ns, sec=paras[0]), indent="    ")
    out.append(_rule())
    print("\n".join(out))
    return raw
