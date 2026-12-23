"""Phone cards: a 640-wide canvas shown at about half size, so text stays
readable. Same parts, type and motion as the desktop cards, but stacked."""
import math

from .. import content
from ..fonts import COMMAND, OUTPUT, STRONG, VOICE, wrap
from ..svg import cell, centred, right, text
from . import cards, fire, leetcode
from .cards import GAP, outline, svg
from .motion import command, show, square, typed, when

W, PAD, TOP = 640, 28, 82
INNER, RIGHT = W - 2 * PAD, W - PAD


def card(t, h, label, parts, gap=GAP):
    return svg((0, 0, W, round(h) + gap), label, outline(t, W, round(h), 20), parts)


def heading(t, s, sample=False):
    note = right(OUTPUT, "sample data", 19, RIGHT, 52, t["muted"]) if sample else ""
    return command(t, s, 27, PAD, 54) + note


def hero(t):
    cols, rows = (-14, 78), (4, 62)  # the sea runs past the whale on both sides
    pitch, step = INNER / 92, INNER / 31  # SIMON is 31 squares wide
    y = TOP + 58 * pitch + 30
    line = 7 * step + 22
    base = y + 2 * line + 34
    parts = [heading(t, "whoami"), cards.whale(t, PAD + 14 * pitch, TOP - 4 * pitch, pitch, cols, rows),
             *cards.name(t, PAD, y, (step, step), round(step - 4, 1), 3, line, W),
             typed(VOICE, content.TAGLINE, 34, PAD, base, t["muted"], t["accent"], start=when(PAD, base), stay=True)]
    return card(t, base + PAD + 6, content.HERO_ALT, parts)


def about(t):
    parts, y, left = [heading(t, "git log --oneline")], 108, PAD + 38
    for i, (sha, date, msg) in enumerate(content.LOG):
        lines = wrap(OUTPUT, msg, 23, RIGHT - left)
        row = text(OUTPUT, sha, 21, left, y, t["medium"]) + right(OUTPUT, date, 21, RIGHT, y, t["muted"])
        if i == 0:
            row += text(STRONG, "(HEAD)", 21, left + OUTPUT.width(sha + " ", 21), y, t["prompt"])
        below = y + 36 + len(lines) * 33 + 22
        if i < len(content.LOG) - 1:
            row += "".join(cell(PAD + 7, v, 6, 1, t["heat"][2]) for v in range(y + 11, below - 28, 12))
        parts += [square(PAD, y, cell(PAD, y - 19, 20, 4, t["heat"][4 if i == 0 else 3]), PAD / W), show(0, y, row)]
        parts += [show(0, y + 36 + k * 33, text(OUTPUT, s, 23, left, y + 36 + k * 33, t["ink"])) for k, s in enumerate(lines)]
        y = below
    return card(t, y - 55 + PAD + 8, "About: " + "; ".join(f"{m} ({d})" for _, d, m in content.LOG), parts)


def stack(t):
    gap, th = 10, 62
    tw = (INNER - gap) / 2
    parts = [heading(t, "ls stack/")]
    for i, tool in enumerate(content.TOOLS):
        x, y = PAD + i % 2 * (tw + gap), TOP + i // 2 * (th + gap)
        parts.append(f'<rect x="{x:g}" y="{y}" width="{tw:g}" height="{th}" rx="12" fill="{t["panel"]}" stroke="{t["border"]}"/>')
        parts += [square(x, y, cell(x + 18 + k * 18, y + 24, 14, 3, t["heat"][1 + (i + k) % 4]), (x + 18 + k * 18) / W) for k in range(3)]
        parts.append(show(x, y, text(OUTPUT, tool, 23, x + 84, y + 39, t["ink"])))
    rows = math.ceil(len(content.TOOLS) / 2)
    return card(t, TOP + rows * (th + gap) - gap + PAD, "Stack: " + ", ".join(content.TOOLS), parts)


def stats(t, d):
    items = cards.stat_items(d)
    parts, col = [heading(t, "git stats", d.get("sample"))], INNER / 5
    for i, (label, v) in enumerate(items):
        x, n = PAD + (i + .5) * col, cards.bar_height(items, v)
        for k in range(n):
            y = 312 - k * 21
            parts.append(square(x, y, f'<rect x="{x - 36:.1f}" y="{y}" width="72" height="17" rx="4" fill="{t["heat"][1 + min(3, k // 2)]}"/>', x / W))
        parts.append(show(x, 316 - n * 21, centred(STRONG, str(v), 28, x, 316 - n * 21, t["ink"])))
        parts.append(show(x, 358, centred(OUTPUT, label, 21, x, 358, t["muted"])))
    return card(t, 388, "GitHub stats: " + ", ".join(f"{v} {k}" for k, v in items), parts)


def languages(t, d):
    names = cards.percentages(d["langs"])
    parts = [heading(t, "cloc .", d.get("sample"))]
    for k, i in enumerate(i for i, (_, c) in enumerate(names) for _ in range(c)):
        x, y = PAD + k % 10 * 27, TOP + k // 10 * 27
        parts.append(square(x, y, cell(x, y, 23, 4, t["series"][i]), x / W))
    for i, (lang, c) in enumerate(names):
        y = TOP + 24 + i * 54
        parts.append(square(326, y, cell(326, y - 18, 20, 4, t["series"][i]), 326 / W))
        parts.append(show(358, y, text(OUTPUT, lang, 23, 358, y, t["ink"]) + right(OUTPUT, f"{c}%", 23, RIGHT, y, t["muted"])))
    return card(t, TOP + 266 + PAD, "Languages: " + ", ".join(f"{n} {c}%" for n, c in names), parts)


def streak(t, d):
    """The year in two bands of 27 weeks, so each day stays big enough to see."""
    cur, longest, best = cards.streaks(d["days"])
    parts, pitch = [heading(t, "git streak", d.get("sample"))], INNER / 27
    band = 7 * pitch + 16
    for col, row, fill, active in cards.day_cells(t, d["days"], best):
        x, y = round(PAD + col % 27 * pitch, 1), round(TOP + col // 27 * band + row * pitch, 1)
        sq = cell(x, y, 17.6, 4, fill)
        parts.append(cell(x, y, 17.6, 4, t["idle"]) + square(x, y, sq, x / W) if active else sq)
    y, size = TOP + 2 * band + 34, 19
    end = RIGHT - OUTPUT.width("longest streak", size)
    for label, v, x in (("contributions", d["total"], PAD), ("current streak", cur, (PAD + end) / 2), ("longest streak", longest, end)):
        parts.append(show(x, y, text(STRONG, str(v), 36, x, y, t["ink"]) + text(OUTPUT, label, size, x, y + 30, t["muted"])))
    return card(t, y + 30 + PAD + 4, f"{d['total']} contributions, current streak {cur}, longest {longest} days", parts)


def tiles():
    """[(y, height, wrapped body lines)] for each project."""
    out, y = [], TOP
    for p in content.PROJECTS:
        lines = wrap(OUTPUT, p["body"], 23, INNER - 48)
        h = 84 + len(lines) * 33 + 46
        out.append((y, h, lines))
        y += h + 12
    return out


def panel(t, y, h, label, parts):
    """A full-width slice of the projects panel."""
    last_y, last_h, _ = tiles()[-1]
    return svg((0, y, W, h), label, outline(t, W, last_y + last_h + PAD, 20), parts)


def tile_box(t, i):
    y, h, _ = tiles()[i]
    return f'<rect x="{PAD}" y="{y}" width="{INNER}" height="{h}" rx="14" fill="{t["panel"]}" stroke="{t["border"]}"/>'


def projects_head(t):
    return panel(t, 0, TOP + 12, "Projects", [heading(t, "ls projects/"), tile_box(t, 0)])


def project(t, p, i):
    y, h, lines = tiles()[i]
    x, foot = PAD + 24, y + h - 24
    d = y / 3  # start each tile's sweep sooner: phones show a few at a time
    parts = [tile_box(t, i), show(x, d, text(COMMAND, p["dir"], 28, x, y + 46, t["accent"]))]
    parts += [show(x, d + 90 + k * 33, text(OUTPUT, s, 23, x, y + 90 + k * 33, t["ink"])) for k, s in enumerate(lines)]
    parts += [square(x, d + h, cell(x, foot - 16, 18, 4, t["series"][i % 5]), x / W),
              show(x, d + h, text(OUTPUT, p["stack"], 20, x + 30, foot, t["muted"]))]
    for k in range(5):
        cx = RIGHT - 120 + k * 20
        parts.append(square(cx, d, cell(cx, y + 28, 16, 3, t["heat"][1 + k % 4]), cx / W))
    start = y + 12 if i == 0 else y
    end = y + h + (PAD + GAP if i == len(content.PROJECTS) - 1 else 12)
    return panel(t, start, end - start, f'{p["dir"]}: {p["body"]}', parts)


def leet(t, data, today):
    current, longest, solved, total, message, label = leetcode.summary(data, today)
    parts = [heading(t, "leetcode streak"), show(0, 70, fire.flame(PAD + 24, 76, .8, t["dark"])),
             show(270, 190, text(STRONG, str(current), 104, 266, 192, t["accent"]) + text(STRONG, "day streak", 30, 274, 238, t["ink"])),
             *leetcode.week(t, data["cal"], today, PAD + INNER / 14, INNER / 7, 360, 27, 21)]
    w = (INNER - 24) / 3
    for i, (value, name) in enumerate(((solved, "solved"), (longest, "best streak"), (total, "this year"))):
        parts.append(leetcode.tile(t, round(PAD + i * (w + 12), 1), 414, w, 98, value, name, 36, 20))
    parts.append(show(PAD, 556, centred(VOICE, message, 22, W / 2, 558, t["muted"])))
    parts += [leetcode.bar(t, data, key, PAD, 612 + i * 78, INNER, 23, W) for i, key in enumerate(leetcode.LEVELS)]
    return card(t, 612 + 2 * 78 + 36 + PAD, label, parts)


def link(t, label, i):
    """Two per row: a 310-wide button in a 320-wide slot."""
    parts = [square(24 + k * 19, 35, cell(24 + k * 19, 35, 15, 3, t["heat"][2 + k % 3]), (i % 2 * 330 + 24 + k * 19) / W) for k in range(3)]
    parts.append(show(96, 53, text(COMMAND, label, 26, 96, 53, t["ink"])))
    return svg((-(i % 2) * 10, 0, W // 2, 86 + GAP), label, outline(t, 310, 86, 20), parts)


def footer(t):
    parts, step = [heading(t, "git push origin main")], (INNER - 19) / 24
    for k in range(25):
        x = round(PAD + k * step, 1)
        parts.append(square(x, TOP, cell(x, TOP, 19, 4, t["heat"][1 + k * 4 // 25]), x / W))
    parts.append(show(PAD, 142, text(VOICE, "Everything up-to-date", 25, PAD, 142, t["ok"])))
    parts.append(cards.last_prompt(t, 27, PAD, 188))
    return card(t, 188 + PAD, "git push origin main: Everything up-to-date", parts, gap=0)
