"""Square-built cards. Each loops: build, hold, clear. With no CSS or with
reduced motion, the finished card shows."""
import datetime as dt
import json
import math
import re
from pathlib import Path
from xml.sax.saxutils import escape

from .. import content
from ..fonts import BOLD, REGULAR, SERIF, wrap
from ..svg import cell, text
from .hero import GLYPHS
from .typing import typed

GLYPHS = dict(GLYPHS)
PORTRAIT = json.loads((Path(__file__).resolve().parent.parent / "portrait.json").read_text())
SPOUT = json.loads((Path(__file__).resolve().parent.parent / "spout.json").read_text())

STYLE = """<style>
.p{animation:p 12s ease-out infinite backwards}
@keyframes p{0%{opacity:0}5%,93%{opacity:1}97%,100%{opacity:0}}
.w{opacity:0;animation:w 1s steps(1,end) infinite}
.w0{opacity:1}
@keyframes w{0%{opacity:1}10%,100%{opacity:0}}
@media (prefers-reduced-motion:reduce){.p,.w{animation:none}}
</style>"""


def card(t, w, h, label, parts):
    return "\n".join([
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img">',
        f"<title>{escape(label)}</title>", STYLE,
        f'<rect x="1" y="1" width="{w-2}" height="{h-2}" rx="18" fill="{t["card"]}" stroke="{t["border"]}" stroke-width="2"/>',
        *parts, "</svg>"])


GAP = 20  # space between cards, in both directions
PAD = 36  # space inside a card


def place(svg, col=0, cols=1, last=False):
    """Put a card in column `col` of a `cols`-wide row. The gaps are part of
    the image, so rows line up whatever spacing the page adds."""
    w, h = map(int, re.search(r'viewBox="0 0 (\d+) (\d+)"', svg).groups())
    slot = 1280 // cols
    left = col * GAP // cols
    height = h + (0 if last else GAP)
    return re.sub(r'viewBox="[^"]*" width="\d+" height="\d+"',
                  f'viewBox="{-left} 0 {slot} {height}" width="{slot}" height="{height}"', svg, count=1)


def pop(ms, body):
    return f'<g class="p" style="animation-delay:{int(ms)}ms">{body}</g>'


def heading(t, s, sample=False, w=630):
    out = text(BOLD, s, 24, 36, 52, t["accent"])
    if sample:
        note = "Sample data"
        out += text(REGULAR, note, 18, w - 36 - REGULAR.width(note, 18), 50, t["muted"])
    return out


def hero(t, dark):
    parts = []
    pitch = 384 / len(PORTRAIT)
    for y, row in enumerate(PORTRAIT):
        for x, ch in enumerate(row):
            fill = t["heat"][0] if ch == "." else t["portrait"](int(ch) / 6)
            parts.append(pop((x + y) * 14, cell(36 + x * pitch, PAD + y * pitch, pitch - 1, 1.2, fill)))
    # the water spout, one group per animation frame
    for i, frame in enumerate(SPOUT):
        drops = "".join(cell(36 + x * pitch, PAD + y * pitch, pitch - 1, 2.5, t["portrait"](v / 6)) for x, y, v in frame if 0 <= x < 64)
        delay = -((len(SPOUT) - i) % len(SPOUT)) * 0.1
        parts.append(f'<g class="w{" w0" if i == 0 else ""}" style="animation-delay:{delay:.1f}s">{drops}</g>')
    # name in the 5x7 font, two lines
    for line, word in enumerate(content.NAME.upper().split()):
        bits = ["..".join(GLYPHS[c][r] for c in word) for r in range(7)]
        for y, row in enumerate(bits):
            for x, ch in enumerate(row):
                px, py = 505 + x * 24, PAD + line * 177 + y * 22
                fill = t["heat"][3 + (x + y) % 2] if ch == "#" else t["heat"][0]
                parts.append(pop(500 + x * 30 + line * 300, cell(px, py, 19, 4, fill)))
    parts.append(typed(SERIF, content.TAGLINE, 33, 505, 420, t["muted"], t["accent"]))
    return card(t, 1280, 456, content.HERO_ALT, parts)


def about(t):
    h = 90 + 44 * len(content.LOG)
    parts = [heading(t, "$ git log --graph --oneline")]
    for i, (sha, date, msg) in enumerate(content.LOG):
        y = 104 + i * 44
        row = cell(42, y - 16, 18, 4, t["heat"][4 if i == 0 else 3])
        if i < len(content.LOG) - 1:
            row += "".join(cell(48, y + 8 + k * 8, 6, 1, t["heat"][2]) for k in range(3))
        row += text(REGULAR, sha, 22, 82, y, t["medium"])
        x = 196
        if i == 0:
            row += text(BOLD, "(HEAD -> main)", 22, x, y, t["prompt"])
            x += BOLD.width("(HEAD -> main) ", 22)
        row += text(REGULAR, msg, 22, x, y, t["ink"])
        row += text(REGULAR, date, 20, 1244 - REGULAR.width(date, 20), y, t["muted"])
        parts.append(pop(i * 350, row))
    return card(t, 1280, h, "About: " + "; ".join(f"{m} ({d})" for _, d, m in content.LOG), parts)


def stack(t):
    cols, tw, th, gap = 8, 144, 100, 8
    rows = math.ceil(len(content.TOOLS) / cols)
    parts = [heading(t, "$ ls stack/")]
    for i, name in enumerate(content.TOOLS):
        x, y = 36 + (i % cols) * (tw + gap), 76 + (i // cols) * (th + gap)
        box = f'<rect x="{x}" y="{y}" width="{tw}" height="{th}" rx="12" fill="{t["panel"]}" stroke="{t["border"]}"/>'
        box += "".join(cell(x + 48 + k * 17, y + 18, 14, 3, t["heat"][1 + (i + k) % 4]) for k in range(3))
        box += text(REGULAR, name, 17, x + (tw - REGULAR.width(name, 17)) / 2, y + 72, t["ink"])
        parts.append(pop(i * 110, box))
    return card(t, 1280, 76 + rows * (th + gap) - gap + PAD, "Stack: " + ", ".join(content.TOOLS), parts)


def stats(t, d):
    items = [("commits", d["commits"]), ("PRs", d["prs"]), ("issues", d["issues"]),
             ("stars", d["stars"]), ("repos", d["repos"])]
    top = math.log1p(max(v for _, v in items) or 1)
    parts = [heading(t, "$ git stats", d.get("sample"))]
    for i, (name, v) in enumerate(items):
        x = 52 + i * 112
        n = max(1, round(math.log1p(v) / top * 9)) if v else 0
        for k in range(n):
            parts.append(pop(i * 150 + k * 110, f'<rect x="{x+14}" y="{306 - k*20}" width="52" height="16" rx="4" fill="{t["heat"][1 + min(3, k // 2)]}"/>'))
        s = str(v)
        parts.append(text(BOLD, s, 24, x + 40 - BOLD.width(s, 24) / 2, 294 - n * 20, t["ink"]))
        parts.append(text(REGULAR, name, 18, x + 40 - REGULAR.width(name, 18) / 2, 344, t["muted"]))
    return card(t, 630, 380, "GitHub stats: " + ", ".join(f"{v} {k}" for k, v in items), parts)


def percentages(langs):
    """[(name, whole percent)] for the top five, summing to 100."""
    top = sorted(langs.items(), key=lambda kv: -kv[1])[:5]
    total = sum(v for _, v in top) or 1
    pct = [[n, v * 100 / total] for n, v in top]
    counts = [int(p) for _, p in pct]
    for i in sorted(range(len(pct)), key=lambda i: counts[i] - pct[i][1])[:100 - sum(counts) if top else 0]:
        counts[i] += 1
    return [(name, c) for (name, _), c in zip(pct, counts)]


def languages(t, d):
    names = percentages(d["langs"])
    counts = [c for _, c in names]
    parts = [heading(t, "$ cloc .", d.get("sample"))]
    colours = t["series"]
    cells = [i for i, c in enumerate(counts) for _ in range(c)]
    for k, i in enumerate(cells):
        parts.append(pop(k * 25, cell(36 + (k % 10) * 27, 78 + (k // 10) * 27, 23, 4, colours[i])))
    for i, (name, c) in enumerate(names):
        y = 106 + i * 44
        parts.append(cell(332, y - 16, 18, 4, colours[i]) + text(REGULAR, name, 20, 362, y, t["ink"])
                     + text(REGULAR, f"{c}%", 20, 594 - REGULAR.width(f"{c}%", 20), y, t["muted"]))
    return card(t, 630, 380, "Languages: " + ", ".join(f"{n} {c}%" for n, c in names), parts)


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


def streak(t, d):
    cur, longest, best = streaks(d["days"])
    parts = [heading(t, "$ git streak", d.get("sample"), 1280)]
    first = dt.date.fromisoformat(d["days"][0][0])
    offset = (first.weekday() + 1) % 7
    order = 0
    for i, (date, n) in enumerate(d["days"]):
        col, row = divmod(i + offset, 7)
        level = 0 if not n else min(4, 1 + n // 3)
        lit = date in best
        sq = cell(36 + col * 17, 84 + row * 17, 13, 3, t["ok"] if lit else t["heat"][level] if level else t["idle"])
        order += lit
        parts.append(pop(1500 + order * 160 if lit else col * 30, sq))
    for i, (label, v) in enumerate((("contributions", d["total"]), ("current streak", cur), ("longest streak", longest))):
        x = 962 + (0 if i == 0 else (i - 1) * 156)
        y = 116 if i == 0 else 186
        parts.append(text(BOLD, str(v), 36, x, y, t["ink"]) + text(REGULAR, label, 15, x, y + 24, t["muted"]))
    return card(t, 1280, 240, f"{d['total']} contributions, current streak {cur}, longest {longest} days", parts)


def banner(t, s, w=1280, h=80):
    return card(t, w, h, s, [text(BOLD, s, 24, 36, h / 2 + 9, t["accent"])])


def slab(t, x, y, w, h, label, parts):
    """One slice of the projects panel. Each project needs its own link, so the
    panel is cut into images that meet edge to edge; its outline runs past the cuts."""
    return "\n".join([
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{x} {y} {w} {h}" width="{w}" height="{h}" role="img">',
        f"<title>{escape(label)}</title>", STYLE,
        f'<rect x="1" y="1" width="1278" height="{PANEL_H - 2}" rx="18" fill="{t["card"]}" stroke="{t["border"]}" stroke-width="2"/>',
        *parts, "</svg>"])


TILE_W, TILE_H, TILE_GAP, TILE_TOP = 598, 178, 12, 76
PANEL_H = TILE_TOP + 2 * TILE_H + TILE_GAP + PAD


LIP = 16  # strip of the first tiles drawn by the heading slice


def tile_box(t, i):
    x, y = PAD + i % 2 * (TILE_W + TILE_GAP), TILE_TOP + i // 2 * (TILE_H + TILE_GAP)
    return x, y, (f'<rect x="{x}" y="{y}" width="{TILE_W}" height="{TILE_H}" rx="12" '
                  f'fill="{t["panel"]}" stroke="{t["border"]}"/>')


def projects_head(t):
    """Heading slice. It carries the gap above the panel and the lip of the
    first tiles: on phones GitHub pads images shorter than a text line, which
    would split the panel."""
    return slab(t, 0, -GAP, 1280, GAP + TILE_TOP + LIP, "Projects",
                [heading(t, "$ ls projects/"), tile_box(t, 0)[2], tile_box(t, 1)[2]])


def project(t, p, i):
    col, row = i % 2, i // 2
    x, y, box = tile_box(t, i)
    left = x + 24
    parts = [box,
             text(BOLD, p["dir"], 26, left, y + 42, t["accent"])]
    for k, line in enumerate(wrap(REGULAR, p["body"], 19, TILE_W - 48)):
        parts.append(text(REGULAR, line, 19, left, y + 78 + k * 27, t["ink"]))
    parts.append(cell(left, y + 138, 16, 4, t["series"][i % 5]) + text(REGULAR, p["stack"], 17, left + 26, y + 152, t["muted"]))
    parts += [pop(k * 100, cell(x + TILE_W - 24 - 155 + k * 20, y + 26, 15, 3, t["heat"][1 + k % 4])) for k in range(8)]
    h = TILE_H + (TILE_GAP if row == 0 else PAD + GAP)
    top = LIP if row == 0 else 0
    return slab(t, 640 * col, y + top, 640, h - top, f'{p["dir"]}: {p["body"]}', parts)


def link(t, name):
    parts = [pop(k * 160, cell(PAD + k * 18, 33, 14, 3, t["heat"][2 + k % 3])) for k in range(3)]
    parts.append(text(BOLD, name, 26, PAD + 68, 49, t["ink"]))
    return card(t, 305, 80, name, parts)


def footer(t):
    parts = [text(REGULAR, "$ git push origin main", 22, 36, 52, t["ink"])]
    parts += [pop(600 + k * 70, cell(36 + k * 1188 / 49, 72, 20, 4, t["heat"][1 + k * 4 // 50])) for k in range(50)]
    parts.append(pop(4400, text(REGULAR, "Everything up-to-date", 22, 36, 124, t["ok"])))
    return card(t, 1280, 160, "git push origin main: Everything up-to-date", parts)
