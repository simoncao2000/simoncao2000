"""Desktop cards, on a 1280-wide page. Each is a command and its output."""
import datetime as dt
import json
import math
import re
from pathlib import Path
from xml.sax.saxutils import escape

from .. import content
from ..fonts import COMMAND, OUTPUT, STRONG, wrap
from ..svg import block, cell, centred, dots, pixels, right, text
from .glyphs import GLYPHS
from .motion import CROSS, PRINT, RIPPLE, STYLE, TYPE, WAIT, command, show, square, typed, underscore, when

SPOUT = json.loads((Path(__file__).resolve().parent.parent / "spout.json").read_text())  # whale and sea, per frame

PAGE = 1280
GAP = 20   # space between cards, in both directions
PAD = 36   # space inside a card
TOP = 76   # where output starts, under the command
RIGHT = PAGE - PAD


def svg(view, label, box, parts):
    x, y, w, h = view
    return "\n".join([
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{x:g} {y:g} {w:g} {h:g}" width="{w:g}" height="{h:g}" role="img">',
        f"<title>{escape(label)}</title>", STYLE, box, *parts, "</svg>"])


def outline(t, w, h):
    return block(1, 1, w - 2, h - 2, 5, f'fill="{t["card"]}" stroke="{t["border"]}" stroke-width="2"')


def card(t, w, h, label, parts, col=0, cols=1, gap=GAP):
    """A card in column `col` of a `cols`-wide row. The gaps are part of the
    image, so rows line up whatever spacing the page adds."""
    return svg((-(col * GAP // cols), 0, PAGE // cols, h + gap), label, outline(t, w, h), parts)


def heading(t, s, sample=False, w=PAGE):
    note = right(OUTPUT, "sample data", 17, w - PAD, 50, t["muted"]) if sample else ""
    return command(t, s, 24, PAD, 52) + note


def whale(t, x0, y0, pitch, cols, rows):
    """The whale at sea: a still grid with ten looping frames over it."""
    line = f'fill="none" stroke-linecap="round" stroke-width="{pitch - 1:.2f}"'
    grid = dots([(x, y) for y in range(*rows) for x in range(*cols)], pitch, x0, y0)
    frames = []
    for i, frame in enumerate(SPOUT):
        levels = {}
        for x, y, v in frame:
            if cols[0] <= x < cols[1] and rows[0] <= y < rows[1]:
                levels.setdefault(v, []).append((x, y))
        delay = -((len(SPOUT) - i) % len(SPOUT)) * 0.1
        body = "".join(f'<path stroke="{t["portrait"](v / 6)}" d="{dots(c, pitch, x0, y0)}"/>' for v, c in sorted(levels.items()))
        frames.append(f'<g class="w{" w0" if i == 0 else ""}" {line} style="animation-delay:{delay:.1f}s">{body}</g>')
    return f'<path {line} stroke="{t["heat"][0]}" d="{grid}"/>' + show(0, 70, "".join(frames))


def name(t, x0, y0, step, size, r, line, page):
    """The name in 5x7 squares, one word per line."""
    parts = []
    for n, word in enumerate(content.NAME.upper().split()):
        bits = ["..".join(GLYPHS[c][k] for c in word) for k in range(7)]
        for row, s in enumerate(bits):
            for col, ch in enumerate(s):
                x, y = x0 + col * step[0], y0 + n * line + row * step[1]
                at = round(x, 1), round(y, 1), size, r
                parts.append(cell(*at, t["heat"][0]))
                if ch == "#":
                    parts.append(square(x, y, cell(*at, t["heat"][3 + (col + row) % 2]), x / page))
    return parts


def hero(t):
    x, base = 505, TOP + 384
    parts = [heading(t, "whoami"), whale(t, PAD, TOP, 6, (0, 64), (0, 64)),
             *name(t, x, TOP, (24, 22), 19, 4, 177, PAGE),
             typed(COMMAND, content.TAGLINE, 30, x, base, t["muted"], t["accent"], start=when(x, base), stay=True)]
    return card(t, PAGE, base + PAD, content.HERO_ALT, parts)


def about(t):
    parts = [heading(t, "git log --graph --oneline")]
    for i, (sha, date, msg) in enumerate(content.LOG):
        y, x = 104 + i * 44, 196
        parts.append(square(42, y, cell(42, y - 16, 18, 4, t["heat"][4 if i == 0 else 3]), 42 / PAGE))
        row = "".join(cell(48, y + 8 + k * 8, 6, 1, t["heat"][2]) for k in range(3)) if i < len(content.LOG) - 1 else ""
        row += text(OUTPUT, sha, 22, 82, y, t["medium"])
        if i == 0:
            row += text(STRONG, "(HEAD -> main)", 22, x, y, t["prompt"])
            x += STRONG.width("(HEAD -> main) ", 22)
        row += text(OUTPUT, msg, 22, x, y, t["ink"]) + right(OUTPUT, date, 20, RIGHT, y, t["muted"])
        parts.append(show(0, y, row))
    return card(t, PAGE, 90 + 44 * len(content.LOG), "About: " + "; ".join(f"{m} ({d})" for _, d, m in content.LOG), parts)


def stack(t):
    cols, tw, th, gap = 8, 144, 100, 8
    parts = [heading(t, "ls stack/")]
    for i, tool in enumerate(content.TOOLS):
        x, y = PAD + (i % cols) * (tw + gap), TOP + (i // cols) * (th + gap)
        parts.append(block(x, y, tw, th, 4, f'fill="{t["panel"]}" stroke="{t["border"]}"'))
        parts += [square(x, y, cell(x + 48 + k * 17, y + 18, 14, 3, t["heat"][1 + (i + k) % 4]), (x + 48 + k * 17) / PAGE) for k in range(3)]
        parts.append(show(x, y, centred(OUTPUT, tool, 17, x + tw / 2, y + 72, t["ink"])))
    rows = math.ceil(len(content.TOOLS) / cols)
    return card(t, PAGE, TOP + rows * (th + gap) - gap + PAD, "Stack: " + ", ".join(content.TOOLS), parts)


def stat_items(d):
    return [("commits", d["commits"]), ("PRs", d["prs"]), ("issues", d["issues"]), ("stars", d["stars"]), ("repos", d["repos"])]


def bar_height(items, v):
    """1-9 blocks on a log scale; none for zero."""
    top = math.log1p(max(n for _, n in items) or 1)
    return max(1, round(math.log1p(v) / top * 9)) if v else 0


def stats(t, d):
    items = stat_items(d)
    parts = [heading(t, "git stats", d.get("sample"), 630)]
    for i, (label, v) in enumerate(items):
        x, n = 92 + i * 112, bar_height(items, v)
        for k in range(n):
            y = 306 - k * 20
            parts.append(square(x, y, f'<rect x="{x - 26}" y="{y}" width="52" height="16" rx="1.5" fill="{t["heat"][1 + min(3, k // 2)]}"/>', x / PAGE))
        parts.append(show(x, 294 - n * 20, centred(STRONG, str(v), 24, x, 294 - n * 20, t["ink"])))
        parts.append(show(x, 344, centred(OUTPUT, label, 18, x, 344, t["muted"])))
    return card(t, 630, 380, "GitHub stats: " + ", ".join(f"{v} {k}" for k, v in items), parts, 0, 2)


def percentages(langs):
    """[(name, whole percent)] for the top five, summing to 100."""
    top = sorted(langs.items(), key=lambda kv: -kv[1])[:5]
    total = sum(v for _, v in top) or 1
    pct = [v * 100 / total for _, v in top]
    counts = [int(p) for p in pct]
    for i in sorted(range(len(pct)), key=lambda i: counts[i] - pct[i])[:100 - sum(counts) if top else 0]:
        counts[i] += 1
    return [(n, c) for (n, _), c in zip(top, counts)]


def languages(t, d):
    names = percentages(d["langs"])
    parts = [heading(t, "cloc .", d.get("sample"), 630)]
    for k, i in enumerate(i for i, (_, c) in enumerate(names) for _ in range(c)):
        x, y = PAD + k % 10 * 27, 78 + k // 10 * 27
        parts.append(square(x, y, cell(x, y, 23, 4, t["series"][i]), (650 + x) / PAGE))
    for i, (lang, c) in enumerate(names):
        y = 106 + i * 44
        parts.append(square(332, y, cell(332, y - 16, 18, 4, t["series"][i]), 982 / PAGE))
        parts.append(show(362, y, text(OUTPUT, lang, 20, 362, y, t["ink"]) + right(OUTPUT, f"{c}%", 20, 594, y, t["muted"])))
    return card(t, 630, 380, "Languages: " + ", ".join(f"{n} {c}%" for n, c in names), parts, 1, 2)


def streaks(days):
    """(current run, longest run, set of longest-run dates)."""
    run, best, cur = [], [], 0
    for date, n in days:
        run = run + [date] if n else []
        if len(run) > len(best):
            best = run
    tail = days[:-1] if days and not days[-1][1] else days  # today may still be empty
    for _, n in reversed(tail):
        if not n:
            break
        cur += 1
    return cur, len(best), set(best)


def day_cells(t, days, best):
    """(week, weekday, fill, active?) for each day."""
    offset = (dt.date.fromisoformat(days[0][0]).weekday() + 1) % 7
    for i, (date, n) in enumerate(days):
        fill = t["ok"] if date in best else t["heat"][min(4, 1 + n // 3)] if n else t["idle"]
        yield *divmod(i + offset, 7), fill, bool(n)


def streak(t, d):
    cur, longest, best = streaks(d["days"])
    parts = [heading(t, "git streak", d.get("sample"))]
    for col, row, fill, active in day_cells(t, d["days"], best):
        x, y = PAD + col * 17, 84 + row * 17
        sq = cell(x, y, 13, 3, fill)
        parts.append(cell(x, y, 13, 3, t["idle"]) + square(x, y, sq, x / PAGE) if active else sq)
    w = OUTPUT.width("longest streak", 14)
    for label, v, x, y in (("contributions", d["total"], RIGHT - 2 * w - 24, 116),
                           ("current streak", cur, RIGHT - 2 * w - 24, 186), ("longest streak", longest, RIGHT - w, 186)):
        parts.append(show(x, y, text(STRONG, str(v), 34, x, y, t["ink"]) + text(OUTPUT, label, 14, x, y + 23, t["muted"])))
    # the projects panel below brings its own gap
    return card(t, PAGE, 240, f"{d['total']} contributions, current streak {cur}, longest {longest} days", parts, gap=0)


# Projects are one panel. Each needs its own link, so the panel is cut into
# images that meet edge to edge; its outline runs past the cuts.
TILE_W, TILE_H, TILE_GAP = 598, 178, 12
PANEL_H = TOP + 2 * TILE_H + TILE_GAP + PAD
LIP = 16  # strip of the first tiles drawn by the heading slice


def tile_box(t, i):
    x, y = PAD + i % 2 * (TILE_W + TILE_GAP), TOP + i // 2 * (TILE_H + TILE_GAP)
    return x, y, block(x, y, TILE_W, TILE_H, 4, f'fill="{t["panel"]}" stroke="{t["border"]}"')


def projects_head(t):
    """Heading slice. It carries the gap above the panel and the lip of the
    first tiles: GitHub pads images shorter than a text line, which would
    split the panel."""
    return svg((0, -GAP, PAGE, GAP + TOP + LIP), "Projects", outline(t, PAGE, PANEL_H),
               [heading(t, "ls projects/"), tile_box(t, 0)[2], tile_box(t, 1)[2]])


def project(t, p, i):
    x, y, box = tile_box(t, i)
    left, foot = x + 24, y + 152
    parts = [box, show(x, y, text(COMMAND, p["dir"], 25, left, y + 42, t["accent"]))]
    for k, line in enumerate(wrap(OUTPUT, p["body"], 19, TILE_W - 48)):
        parts.append(show(x, y + 78 + k * 27, text(OUTPUT, line, 19, left, y + 78 + k * 27, t["ink"])))
    parts.append(square(left, foot, cell(left, foot - 14, 16, 4, t["series"][i % 5]), left / PAGE))
    parts.append(show(x, foot, text(OUTPUT, p["stack"], 17, left + 26, foot, t["muted"])))
    for k in range(8):
        cx = x + TILE_W - 179 + k * 20
        parts.append(square(cx, y, cell(cx, y + 26, 15, 3, t["heat"][1 + k % 4]), cx / PAGE))
    top = LIP if i < 2 else 0
    h = TILE_H + (TILE_GAP if i < 2 else PAD + GAP)
    return svg((i % 2 * PAGE // 2, y + top, PAGE // 2, h - top), f'{p["dir"]}: {p["body"]}', outline(t, PAGE, PANEL_H), parts)


def link(t, label, i):
    n = len(content.LINKS)
    parts = [square(PAD + k * 18, 33, cell(PAD + k * 18, 33, 14, 3, t["heat"][2 + k % 3]), (i * 325 + PAD + k * 18) / PAGE) for k in range(3)]
    parts.append(show(PAD, 49, text(COMMAND, label, 24, PAD + 68, 49, t["ink"])))
    return card(t, 305, 80, label, parts, i, n)


WHALE = ("TT...TT...............", "TTT.TTT...BBBBBBB.....", ".TTTTT..BBBBBBBBBBB...", "..TTT.BBBBBBBBBBBBBB..",
         "..BBBBBBBBBBBBBBBBBBB.", "..BBBBBBBBBBBBBBB.BBBB", "..BBBBBBBBBBBBBBBBBBBB", "...BBBBBBBBBBBBBLLLLLL",
         "....BBBBBBBBBLLLLLLLL.", "......BBBFFLLLLLLLLL..", "........FFF.LLLLLL....", ".........FF...........")
SWIM = 2.6  # seconds for the whale to push its bar across


def push_bar(t, x0, x1, y, n, size, page):
    """`git push` as a loading bar: a small whale swims it full, then rests
    at the end, bobbing."""
    whale_w = 22 * 2
    step = (x1 - whale_w - 10 - x0) / n
    parts = []
    for k in range(n):
        x = round(x0 + k * step, 1)
        delay = PRINT + SWIM * (k + 1) / n
        parts.append(f'<g class="s" style="animation-delay:{delay:.2f}s,{RIPPLE + CROSS * x / page:.2f}s">'
                     + cell(x, y, size, 4, t["heat"][1 + k * 4 // n]) + "</g>")
    w = t["portrait"]
    body = pixels(WHALE, x1 - whale_w, y + size / 2 - 12, 2, {"T": w(.55), "B": w(.75), "L": w(1), "F": w(.45)})
    css = (f"<style>.swim{{animation:swim {SWIM}s steps({n},end) {PRINT}s backwards}}.bob{{animation:bob 1.6s step-end {PRINT + SWIM}s infinite}}"
           f"@keyframes swim{{from{{transform:translateX(-{n * step:.0f}px)}}}}@keyframes bob{{0%{{transform:none}}50%{{transform:translateY(2px)}}}}"
           "@media (prefers-reduced-motion:reduce){.swim,.bob{animation:none}}</style>")
    return [*parts, css, f'<g class="i" style="animation-delay:{WAIT + TYPE:.2f}s"><g class="swim"><g class="bob">{body}</g></g></g>']


def footer(t):
    done = PRINT + SWIM + .1
    parts = [heading(t, "git push origin main"), *push_bar(t, PAD, RIGHT, 76, 48, 20, PAGE),
             show(PAD, 132, text(OUTPUT, "Everything up-to-date", 22, PAD, 132, t["ok"]), done),
             last_prompt(t, 24, PAD, 172, done + .2)]
    return card(t, PAGE, 200, "git push origin main: Everything up-to-date", parts, gap=0)


def last_prompt(t, size, x, y, start):
    """An empty prompt, cursor resting: the terminal is ready for the next command."""
    bar = (f'<rect class="b" style="animation-delay:{start:.2f}s" x="{x + COMMAND.width("$ ", size):.1f}" '
           f'{underscore(size, y, t["accent"])}/>')
    return show(x, y, text(COMMAND, "$", size, x, y, t["muted"]), start) + bar
