"""Square-built cards. Each loops: build, hold, clear. With no CSS or with
reduced motion, the finished card shows."""
import datetime as dt
import json
import math
from pathlib import Path
from xml.sax.saxutils import escape

from .. import content
from ..fonts import BOLD, REGULAR, wrap
from ..svg import cell, text
from .hero import GLYPHS

GLYPHS = dict(GLYPHS)
PORTRAIT = json.loads((Path(__file__).resolve().parent.parent / "portrait.json").read_text())

STYLE = """<style>
.p{animation:p 12s ease-out infinite backwards}
@keyframes p{0%{opacity:0}5%,93%{opacity:1}97%,100%{opacity:0}}
.orbit,.breathe{animation:orbit 3.6s cubic-bezier(.6,0,.3,1) infinite}
.orbit{transform-origin:228px 214px}
.breathe{animation-name:outA}
.b{animation-name:outB}
@keyframes orbit{0%{transform:rotate(0)}10%{transform:rotate(-22deg)}38%{transform:rotate(198deg)}47%,50%{transform:rotate(180deg)}60%{transform:rotate(158deg)}88%{transform:rotate(378deg)}97%,100%{transform:rotate(360deg)}}
@keyframes outA{0%,50%,100%{transform:none}10%,60%{transform:translate(-11px,-7px) rotate(-3deg)}28%,78%{transform:translate(9px,6px)}42%,92%{transform:translate(-3px,-2px)}}
@keyframes outB{0%,50%,100%{transform:none}10%,60%{transform:translate(11px,7px) rotate(3deg)}28%,78%{transform:translate(-9px,-6px)}42%,92%{transform:translate(3px,2px)}}
@media (prefers-reduced-motion:reduce){.p,.orbit,.breathe{animation:none}.echo{display:none}}
</style>"""


def card(t, w, h, label, parts):
    return "\n".join([
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img">',
        f"<title>{escape(label)}</title>", STYLE,
        f'<rect x="1" y="1" width="{w-2}" height="{h-2}" rx="18" fill="{t["card"]}" stroke="{t["border"]}" stroke-width="2"/>',
        *parts, "</svg>"])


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
    spinning = {"a": [], "b": []}  # the two halves of a turning emblem
    for y, row in enumerate(PORTRAIT):
        for x, ch in enumerate(row):
            if ch.lower() in "abcdefg" and ch != ".":  # turning cells, over an empty one
                v = "abcdefg".index(ch.lower()) / 6
                half = "a" if ch.islower() else "b"
                spinning[half].append(cell(36 + x * pitch, 22 + y * pitch, pitch - 1, 1.2, t["portrait"](v)))
                ch = "."
            if ch == ".":
                fill = t["heat"][0]
            else:
                v = int(ch) / 6
                k = v  # higher is stronger: bright on dark, deep on light
                fill = t["portrait"](k)
            parts.append(pop((x + y) * 14, cell(36 + x * pitch, 22 + y * pitch, pitch - 1, 1.2, fill)))
    if spinning["a"]:
        parts.append("<defs>" + "".join(f'<g id="half-{k}">{"".join(v)}</g>' for k, v in spinning.items()) + "</defs>")
        # faint copies lag behind to make motion trails; the solid pair is drawn last
        for lag, alpha in ((0.21, 0.1), (0.14, 0.18), (0.07, 0.3), (0, 1)):
            halves = "".join(f'<g class="breathe {k}" style="animation-delay:{lag}s"><use href="#half-{k}"/></g>'
                             for k in spinning)
            echo = ' echo' if lag else ''
            parts.append(f'<g class="orbit{echo}" style="animation-delay:{lag}s" opacity="{alpha}">{halves}</g>')
    # name in the 5x7 font, two lines
    for line, word in enumerate(content.NAME.upper().split()):
        bits = ["..".join(GLYPHS[c][r] for c in word) for r in range(7)]
        for y, row in enumerate(bits):
            for x, ch in enumerate(row):
                px, py = 500 + x * 24, 46 + line * 188 // 1 + y * 22
                fill = t["heat"][3 + (x + y) % 2] if ch == "#" else t["heat"][0]
                parts.append(pop(500 + x * 30 + line * 300, cell(px, py, 19, 4, fill)))
    parts.append(text(REGULAR, content.TAGLINE, 24, 500, 412, t["muted"]))
    return card(t, 1280, 430, content.HERO_ALT, parts)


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
    cols, tw, th = 8, 146, 100
    rows = math.ceil(len(content.TOOLS) / cols)
    parts = [heading(t, "$ ls stack/")]
    for i, name in enumerate(content.TOOLS):
        x, y = 36 + (i % cols) * (tw + 6), 76 + (i // cols) * (th + 10)
        box = f'<rect x="{x}" y="{y}" width="{tw}" height="{th}" rx="12" fill="{t["panel"]}" stroke="{t["border"]}"/>'
        box += "".join(cell(x + 49 + k * 17, y + 18, 14, 3, t["heat"][1 + (i + k) % 4]) for k in range(3))
        box += text(REGULAR, name, 18, x + (tw - REGULAR.width(name, 18)) / 2, y + 72, t["ink"])
        parts.append(pop(i * 110, box))
    return card(t, 1280, 90 + rows * (th + 10), "Stack: " + ", ".join(content.TOOLS), parts)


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
    return card(t, 630, 370, "GitHub stats: " + ", ".join(f"{v} {k}" for k, v in items), parts)


def languages(t, d):
    top = sorted(d["langs"].items(), key=lambda kv: -kv[1])[:5]
    total = sum(v for _, v in top) or 1
    pct = [[n, v * 100 / total] for n, v in top]
    counts = [int(p) for _, p in pct]
    for i in sorted(range(len(pct)), key=lambda i: counts[i] - pct[i][1])[:100 - sum(counts) if top else 0]:
        counts[i] += 1
    parts = [heading(t, "$ cloc .", d.get("sample"))]
    colours = t["series"]
    cells = [i for i, c in enumerate(counts) for _ in range(c)]
    for k, i in enumerate(cells):
        parts.append(pop(k * 25, cell(36 + (k % 10) * 27, 78 + (k // 10) * 27, 23, 4, colours[i])))
    for i, ((name, _), c) in enumerate(zip(pct, counts)):
        y = 106 + i * 44
        parts.append(cell(332, y - 16, 18, 4, colours[i]) + text(REGULAR, name, 20, 362, y, t["ink"])
                     + text(REGULAR, f"{c}%", 20, 594 - REGULAR.width(f"{c}%", 20), y, t["muted"]))
    return card(t, 630, 370, "Languages: " + ", ".join(f"{p[0]} {c}%" for p, c in zip(pct, counts)), parts)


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
        sq = cell(36 + col * 17, 84 + row * 17, 13, 3, t["ok"] if lit else t["heat"][level])
        order += lit
        parts.append(pop(1500 + order * 160 if lit else col * 30, sq))
    for i, (label, v) in enumerate((("contributions", d["total"]), ("current streak", cur), ("longest streak", longest))):
        x = 970 + (0 if i == 0 else (i - 1) * 140)
        y = 116 if i == 0 else 186
        parts.append(text(BOLD, str(v), 36, x, y, t["ink"]) + text(REGULAR, label, 16, x, y + 24, t["muted"]))
    return card(t, 1280, 240, f"{d['total']} contributions, current streak {cur}, longest {longest} days", parts)


def banner(t, s, w=1280, h=80):
    return card(t, w, h, s, [text(BOLD, s, 24, 36, h / 2 + 9, t["accent"])])


def project(t, p, i):
    parts = [text(BOLD, p["dir"], 28, 30, 56, t["accent"])]
    for k, line in enumerate(wrap(REGULAR, p["body"], 19, 570)):
        parts.append(text(REGULAR, line, 19, 30, 96 + k * 28, t["ink"]))
    parts.append(cell(30, 176, 16, 4, t["series"][i % 5]) + text(REGULAR, p["stack"], 17, 56, 190, t["muted"]))
    parts += [pop(k * 100, cell(440 + k * 20, 36, 15, 3, t["heat"][1 + k % 4])) for k in range(8)]
    return card(t, 630, 216, f'{p["dir"]}: {p["body"]}', parts)


def link(t, name):
    parts = [pop(k * 160, cell(30 + k * 18, 33, 14, 3, t["heat"][2 + k % 3])) for k in range(3)]
    parts.append(text(BOLD, name, 26, 100, 49, t["ink"]))
    return card(t, 300, 80, name, parts)


def footer(t):
    parts = [text(REGULAR, "$ git push origin main", 22, 36, 48, t["ink"])]
    parts += [pop(600 + k * 70, cell(36 + k * 24.2, 68, 20, 4, t["heat"][1 + k * 4 // 50])) for k in range(50)]
    parts.append(pop(4400, text(REGULAR, "Everything up-to-date", 22, 36, 124, t["ok"])))
    return card(t, 1280, 148, "git push origin main: Everything up-to-date", parts)
