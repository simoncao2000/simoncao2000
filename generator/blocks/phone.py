"""Phone versions of the cards: a 640-wide canvas shown at about half size, so
text stays readable. Rows stack, and squares fade in once and stay."""
import datetime as dt
import math
from xml.sax.saxutils import escape

from .. import content
from ..fonts import BOLD, REGULAR, SERIF, wrap
from ..svg import cell, text
from . import cards, fire, leetcode
from .hero import GLYPHS
from .typing import typed

W, PAD, GAP = 640, 28, 20
INNER = W - 2 * PAD
RIGHT = W - PAD

STYLE = """<style>
.p{animation:p .6s ease-out backwards}
@keyframes p{from{opacity:0}}
.w{opacity:0;animation:w 1s steps(1,end) infinite}
.w0{opacity:1}
@keyframes w{0%{opacity:1}10%,100%{opacity:0}}
@media (prefers-reduced-motion:reduce){.p,.w{animation:none}}
</style>"""
pop = cards.pop


def svg(view, label, box, parts):
    x, y, w, h = view
    return "\n".join([
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{x} {y} {w} {h}" width="{w}" height="{h}" role="img">',
        f"<title>{escape(label)}</title>", STYLE, box, *parts, "</svg>"])


def outline(t, w, h):
    return (f'<rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="20" fill="{t["card"]}" '
            f'stroke="{t["border"]}" stroke-width="2"/>')


def card(t, h, label, parts, last=False):
    return svg((0, 0, W, h + (0 if last else GAP)), label, outline(t, W, h), parts)


def heading(t, s, sample=False):
    out = text(BOLD, s, 28, PAD, 54, t["accent"])
    if sample:
        out += right(REGULAR, "Sample data", 20, RIGHT, 52, t["muted"])
    return out


def right(face, s, size, x, y, fill):
    return text(face, s, size, x - face.width(s, size), y, fill)


def dots(cells, pitch, x0, y0):
    """Round dots as zero-length strokes: far smaller than one shape each."""
    r = (pitch - 1) / 2
    return "".join(f"M{x0 + x * pitch + r:.1f} {y0 + y * pitch + r:.1f}h0" for x, y in cells)


def hero(t):
    first, last = -14, 78            # columns: the sea runs past the whale on both sides
    top, bottom = 4, 62
    pitch = INNER / (last - first)
    x0, y0 = PAD - first * pitch, PAD - top * pitch
    line = f'fill="none" stroke-linecap="round" stroke-width="{pitch - 1:.2f}"'
    blank = dots([(x, y) for y in range(top, bottom) for x in range(first, last)], pitch, x0, y0)
    parts = [f'<path {line} stroke="{t["heat"][0]}" d="{blank}"/>']
    for i, frame in enumerate(cards.SPOUT):
        levels = {}
        for x, y, v in frame:
            if top <= y < bottom:
                levels.setdefault(v, []).append((x, y))
        delay = -((len(cards.SPOUT) - i) % len(cards.SPOUT)) * 0.1
        body = "".join(f'<path stroke="{t["portrait"](v / 6)}" d="{dots(c, pitch, x0, y0)}"/>' for v, c in sorted(levels.items()))
        parts.append(f'<g class="w{" w0" if i == 0 else ""}" {line} style="animation-delay:{delay:.1f}s">{body}</g>')
    y = PAD + (bottom - top) * pitch + 32
    step = INNER / 31                # SIMON is 31 squares wide
    for n, word in enumerate(content.NAME.upper().split()):
        bits = ["..".join(GLYPHS[c][r] for c in word) for r in range(7)]
        for r, row in enumerate(bits):
            for c, ch in enumerate(row):
                fill = t["heat"][3 + (c + r) % 2] if ch == "#" else t["heat"][0]
                parts.append(pop(c * 25 + n * 250, cell(round(PAD + c * step, 1), round(y + r * step, 1), round(step - 4, 1), 3, fill)))
        y += 7 * step + 22 + 10 * n
    parts.append(typed(SERIF, content.TAGLINE, 38, PAD, y + 28, t["muted"], t["accent"]))
    return card(t, round(y + 28 + PAD + 4), content.HERO_ALT, parts)


def about(t):
    parts, y, left = [heading(t, "$ git log --oneline")], 104, PAD + 38
    for i, (sha, date, msg) in enumerate(content.LOG):
        lines = wrap(REGULAR, msg, 24, RIGHT - left)
        row = cell(PAD, y - 19, 20, 4, t["heat"][4 if i == 0 else 3])
        row += text(REGULAR, sha, 22, left, y, t["medium"]) + right(REGULAR, date, 22, RIGHT, y, t["muted"])
        if i == 0:
            row += text(BOLD, "(HEAD)", 22, left + REGULAR.width(sha + " ", 22), y, t["prompt"])
        for k, line in enumerate(lines):
            row += text(REGULAR, line, 24, left, y + 36 + k * 33, t["ink"])
        below = y + 36 + len(lines) * 33 + 22
        if i < len(content.LOG) - 1:
            row += "".join(cell(PAD + 7, v, 6, 1, t["heat"][2]) for v in range(y + 11, below - 28, 12))
        parts.append(pop(i * 120, row))
        y = below
    label = "About: " + "; ".join(f"{m} ({d})" for _, d, m in content.LOG)
    return card(t, y - 55 + PAD + 8, label, parts)


def stack(t):
    gap, th = 10, 62
    tw = (INNER - gap) / 2
    parts = [heading(t, "$ ls stack/")]
    for i, name in enumerate(content.TOOLS):
        x, y = PAD + i % 2 * (tw + gap), 80 + i // 2 * (th + gap)
        box = f'<rect x="{x}" y="{y}" width="{tw}" height="{th}" rx="12" fill="{t["panel"]}" stroke="{t["border"]}"/>'
        box += "".join(cell(x + 18 + k * 18, y + 24, 14, 3, t["heat"][1 + (i + k) % 4]) for k in range(3))
        parts.append(pop(i * 40, box + text(REGULAR, name, 24, x + 84, y + 39, t["ink"])))
    rows = math.ceil(len(content.TOOLS) / 2)
    return card(t, 80 + rows * (th + gap) - gap + PAD, "Stack: " + ", ".join(content.TOOLS), parts)


def stats(t, d):
    items = [("commits", d["commits"]), ("PRs", d["prs"]), ("issues", d["issues"]), ("stars", d["stars"]), ("repos", d["repos"])]
    top = math.log1p(max(v for _, v in items) or 1)
    parts, col = [heading(t, "$ git stats", d.get("sample"))], INNER / 5
    for i, (name, v) in enumerate(items):
        x = PAD + (i + .5) * col
        n = max(1, round(math.log1p(v) / top * 9)) if v else 0
        for k in range(n):
            parts.append(pop(i * 80 + k * 50, f'<rect x="{x - 36:.1f}" y="{310 - k * 21}" width="72" height="17" rx="4" fill="{t["heat"][1 + min(3, k // 2)]}"/>'))
        parts.append(leetcode.centred(BOLD, str(v), 30, x, 314 - n * 21, t["ink"]))
        parts.append(leetcode.centred(REGULAR, name, 22, x, 356, t["muted"]))
    return card(t, 386, "GitHub stats: " + ", ".join(f"{v} {k}" for k, v in items), parts)


def languages(t, d):
    names = cards.percentages(d["langs"])
    parts = [heading(t, "$ cloc .", d.get("sample"))]
    squares = [i for i, (_, c) in enumerate(names) for _ in range(c)]
    for k, i in enumerate(squares):
        parts.append(pop(k * 8, cell(PAD + k % 10 * 27, 82 + k // 10 * 27, 23, 4, t["series"][i])))
    for i, (name, c) in enumerate(names):
        y = 106 + i * 54
        parts.append(cell(326, y - 18, 20, 4, t["series"][i]) + text(REGULAR, name, 24, 358, y, t["ink"])
                     + right(REGULAR, f"{c}%", 24, RIGHT, y, t["muted"]))
    return card(t, 82 + 266 + PAD, "Languages: " + ", ".join(f"{n} {c}%" for n, c in names), parts)


def streak(t, d):
    """The year in two bands of 27 weeks, so each day stays big enough to see."""
    cur, longest, best = cards.streaks(d["days"])
    parts = [heading(t, "$ git streak", d.get("sample"))]
    offset = (dt.date.fromisoformat(d["days"][0][0]).weekday() + 1) % 7
    pitch, weeks = INNER / 27, 27
    band = 7 * pitch + 16
    for i, (date, n) in enumerate(d["days"]):
        col, row = divmod(i + offset, 7)
        level = 0 if not n else min(4, 1 + n // 3)
        fill = t["ok"] if date in best else t["heat"][level] if level else t["idle"]
        sq = cell(round(PAD + col % weeks * pitch, 1), round(82 + col // weeks * band + row * pitch, 1), 17.6, 4, fill)
        parts.append(pop(400 + col * 20, sq) if n else sq)
    y = 82 + 2 * band + 34
    for i, (label, v) in enumerate((("contributions", d["total"]), ("current streak", cur), ("longest streak", longest))):
        x = (PAD, 234, RIGHT - REGULAR.width("longest streak", 20))[i]
        parts.append(text(BOLD, str(v), 38, x, y, t["ink"]) + text(REGULAR, label, 20, x, y + 30, t["muted"]))
    return card(t, round(y + 30 + PAD + 4), f"{d['total']} contributions, current streak {cur}, longest {longest} days", parts)


# Projects: one panel cut into full-width slices, so each tile keeps its link.
TOP, TILE_GAP = 80, 12


def tiles():
    """[(y, height, wrapped body lines)] for each project."""
    out, y = [], TOP
    for p in content.PROJECTS:
        lines = wrap(REGULAR, p["body"], 24, INNER - 48)
        h = 84 + len(lines) * 33 + 46
        out.append((y, h, lines))
        y += h + TILE_GAP
    return out


def panel(t, y, h, label, parts):
    last_y, last_h, _ = tiles()[-1]
    return svg((0, y, W, h), label, outline(t, W, last_y + last_h + PAD), parts)


def tile_box(t, i):
    y, h, _ = tiles()[i]
    return f'<rect x="{PAD}" y="{y}" width="{INNER}" height="{h}" rx="14" fill="{t["panel"]}" stroke="{t["border"]}"/>'


def projects_head(t):
    return panel(t, 0, TOP + 12, "Projects", [heading(t, "$ ls projects/"), tile_box(t, 0)])


def project(t, p, i):
    y, h, lines = tiles()[i]
    x = PAD + 24
    parts = [tile_box(t, i), text(BOLD, p["dir"], 30, x, y + 47, t["accent"])]
    parts += [text(REGULAR, line, 24, x, y + 90 + k * 33, t["ink"]) for k, line in enumerate(lines)]
    foot = y + h - 24
    parts.append(cell(x, foot - 16, 18, 4, t["series"][i % 5]) + text(REGULAR, p["stack"], 21, x + 30, foot, t["muted"]))
    parts += [pop(k * 60, cell(RIGHT - 24 - 97 + k * 20, y + 28, 16, 3, t["heat"][1 + k % 4])) for k in range(5)]
    start = y + 12 if i == 0 else y
    end = y + h + (PAD + GAP if i == len(content.PROJECTS) - 1 else TILE_GAP)
    return panel(t, start, end - start, f'{p["dir"]}: {p["body"]}', parts)


def leet(t, data, today):
    cal, solved = data["cal"], data["solved"]["All"]
    start, end = leetcode.week_range(today)
    total = sum(v for d, v in cal.items() if start <= d <= end)
    current, longest = leetcode.streaks(cal, today)
    track, centred = leetcode.track(t), leetcode.centred
    message = "Solved today. See you tomorrow!" if cal.get(today) else \
        "Solve one today to keep it going!" if current else "Solve one today to start a streak!"
    parts = [heading(t, "$ leetcode streak"), fire.flame(PAD + 24, 70, .8, t["dark"]),
             text(BOLD, str(current), 110, 270, 186, t["accent"]),
             text(BOLD, "day streak", 32, 274, 232, t["ink"])]
    sunday = today - dt.timedelta(days=(today.weekday() + 1) % 7)
    for i, name in enumerate(("Su", "Mo", "Tu", "We", "Th", "Fr", "Sa")):
        day, x = sunday + dt.timedelta(i), PAD + INNER / 7 * (i + .5)
        done = bool(cal.get(day))
        parts.append(centred(BOLD, name, 22, x, 312, t["accent"] if day == today else t["muted"]))
        c = (f'<circle cx="{x:.1f}" cy="357" r="27" fill="{track}"/><circle cx="{x:.1f}" cy="353" r="27" '
             f'fill="{t["accent"] if done else t["panel"]}" stroke="{t["accent"] if done or day == today else track}" stroke-width="3"/>')
        if done:
            c += (f'<path d="M{x - 12:.1f} 353l8 8 16-16" fill="none" stroke="{t["card"]}" stroke-width="6" '
                  f'stroke-linecap="round" stroke-linejoin="round"/>')
        parts.append(c)
    w = (INNER - 24) / 3
    for i, (value, name) in enumerate(((solved, "solved"), (longest, "best streak"), (total, "this year"))):
        x = PAD + i * (w + 12)
        parts += [leetcode.chunk(t, x, 408, w, 98, t["panel"], track), centred(BOLD, str(value), 38, x + w / 2, 454, t["ink"]),
                  centred(REGULAR, name, 21, x + w / 2, 488, t["muted"])]
    parts.append(centred(REGULAR, message, 22, W / 2, 552, t["muted"]))
    for i, (key, name, _) in enumerate(leetcode.BARS):
        n, of = data["solved"][key], data["total"][key]
        y = 606 + i * 78
        parts += [text(BOLD, name, 24, PAD, y, t["ink"]), right(REGULAR, f"{n}/{of}", 22, RIGHT, y, t["muted"]),
                  f'<rect x="{PAD}" y="{y + 14}" width="{INNER}" height="24" rx="12" fill="{track}"/>']
        if n:
            parts.append(f'<rect x="{PAD}" y="{y + 14}" width="{max(24, INNER * n / of):.0f}" height="24" rx="12" fill="{t["ring"][key][0]}"/>')
    label = f"LeetCode: {current} day streak, best {longest}. {solved} problems solved. {total} submissions this year."
    return card(t, 606 + 2 * 78 + 38 + PAD, label, parts)


def link(t, name, i):
    """Two per row: a 310-wide button in a 320-wide slot."""
    parts = [cell(24 + k * 19, 35, 15, 3, t["heat"][2 + k % 3]) for k in range(3)]
    parts.append(text(BOLD, name, 28, 96, 53, t["ink"]))
    return svg((-(i % 2) * 10, 0, 320, 86 + GAP), name, outline(t, 310, 86), parts)


def footer(t):
    step = (INNER - 19) / 24
    parts = [text(REGULAR, "$ git push origin main", 24, PAD, 52, t["ink"])]
    parts += [pop(k * 40, cell(round(PAD + k * step, 1), 74, 19, 4, t["heat"][1 + k * 4 // 25])) for k in range(25)]
    parts.append(text(REGULAR, "Everything up-to-date", 24, PAD, 130, t["ok"]))
    return card(t, 158, "git push origin main: Everything up-to-date", parts, last=True)
