"""LeetCode as a streak card: flame and day count, this week's check circles,
and a chunky progress bar per difficulty."""
import datetime as dt

from . import cards, fire
from ..fonts import BOLD, REGULAR
from ..svg import text

WEEKS = 53
BARS = (("Easy", "Easy", "green"), ("Medium", "Medium", "yellow"), ("Hard", "Hard", "red"))


def week_range(today):
    """(first Sunday, last Saturday) of the 53 weeks ending this week."""
    start = today - dt.timedelta(days=(today.weekday() + 1) % 7 + (WEEKS - 1) * 7)
    return start, start + dt.timedelta(days=WEEKS * 7 - 1)


def streaks(cal, today):
    """(current, longest) runs of days with a submission. A quiet today
    doesn't break the current run until the day is over."""
    longest = run = 0
    previous = None
    for day in sorted(d for d, n in cal.items() if n):
        run = run + 1 if previous and (day - previous).days == 1 else 1
        longest, previous = max(longest, run), day
    current = run if previous and (today - previous).days <= 1 else 0
    return current, longest


def centred(face, s, size, x, y, fill):
    return text(face, s, size, x - face.width(s, size) / 2, y, fill)


def track(t):
    """Empty-slot colour, visible on the card in both themes."""
    return "#313244" if t["dark"] else t["border"]


def chunk(t, x, y, w, h, fill, edge, r=16):
    """A raised block: a darker slab peeking out under the face."""
    return (f'<rect x="{x}" y="{y + 5}" width="{w}" height="{h}" rx="{r}" fill="{edge}"/>'
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill}"/>')


def week(t, cal, today):
    """Sunday to Saturday: a blue tick for each day with a submission."""
    sunday = today - dt.timedelta(days=(today.weekday() + 1) % 7)
    parts = []
    for i, name in enumerate(("Su", "Mo", "Tu", "We", "Th", "Fr", "Sa")):
        day, x = sunday + dt.timedelta(i), 362 + i * 62
        done = bool(cal.get(day))
        parts.append(centred(BOLD, name, 17, x, 112, t["accent"] if day == today else t["muted"]))
        circle = (f'<circle cx="{x}" cy="153" r="23" fill="{track(t)}"/>'
                  f'<circle cx="{x}" cy="149" r="23" fill="{t["accent"] if done else t["panel"]}" '
                  f'stroke="{t["accent"] if done or day == today else track(t)}" stroke-width="3"/>')
        if done:
            circle += (f'<path d="M{x-10} 149l7 7 13-14" fill="none" stroke="{t["card"]}" stroke-width="5" '
                       f'stroke-linecap="round" stroke-linejoin="round"/>')
        parts.append(cards.pop(i * 140, circle))
    return parts


def tile(t, x, value, label):
    return [chunk(t, x, 218, 138, 84, t["panel"], track(t)),
            centred(BOLD, str(value), 32, x + 69, 258, t["ink"]),
            centred(REGULAR, label, 15, x + 69, 287, t["muted"])]


def bars(t, data):
    parts = []
    for i, (key, name, colour) in enumerate(BARS):
        solved, total = data["solved"][key], data["total"][key]
        y = 76 + i * 80
        count = f"{solved}/{total}"
        parts += [text(BOLD, name, 20, 826, y + 20, t["ink"]),
                  text(REGULAR, count, 18, 1244 - REGULAR.width(count, 18), y + 20, t["muted"]),
                  f'<rect x="826" y="{y + 32}" width="418" height="24" rx="12" fill="{track(t)}"/>']
        if solved:
            w = max(24, 418 * solved / total)
            fill = t["ring"][key][0]
            parts.append(cards.pop(300 + i * 200,
                         f'<rect x="826" y="{y + 32}" width="{w:.0f}" height="24" rx="12" fill="{fill}"/>'
                         f'<rect x="836" y="{y + 37}" width="{max(4, w - 20):.0f}" height="6" rx="3" fill="#FFFFFF" opacity=".35"/>'))
    return parts


def build(t, data, today):
    """The complete LeetCode SVG for `data` (from leetcode_api.fetch)."""
    cal, solved = data["cal"], data["solved"]["All"]
    start, end = week_range(today)
    total = sum(v for d, v in cal.items() if start <= d <= end)
    current, longest = streaks(cal, today)
    message = "Solved today. See you tomorrow!" if cal.get(today) else \
        "Solve one today to keep it going!" if current else "Solve one today to start a streak!"
    parts = [cards.heading(t, "$ leetcode streak"),
             # the flame is drawn 400 x 220 around (200, 220), then scaled
             f'<g transform="translate(34 62) scale(.6)">{fire.flame(0, 222, t["dark"])}</g>',
             centred(BOLD, str(current), 64, 154, 262, t["accent"]),
             centred(BOLD, "day streak", 22, 154, 298, t["ink"]),
             *week(t, cal, today),
             *tile(t, 332, solved, "solved"),
             *tile(t, 482, longest, "best streak"),
             *tile(t, 632, total, "this year"),
             centred(REGULAR, message, 18, 548, 338, t["muted"]),
             *bars(t, data)]
    label = (f"LeetCode: {current} day streak, best {longest}. {solved} problems solved "
             f'({data["solved"]["Easy"]} easy, {data["solved"]["Medium"]} medium, {data["solved"]["Hard"]} hard). '
             f"{total} submissions this year.")
    return cards.card(t, 1280, 360, label, parts)
