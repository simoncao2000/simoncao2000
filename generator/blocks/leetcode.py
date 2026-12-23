"""LeetCode as a streak card: flame and day count, this week's check circles,
and a chunky progress bar per difficulty."""
import datetime as dt

from . import cards, fire
from ..fonts import OUTPUT, STRONG, VOICE
from ..svg import centred, right, text
from .motion import show, square

WEEKS = 53
LEVELS = ("Easy", "Medium", "Hard")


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


def track(t):
    """Empty-slot colour, visible on the card in both themes."""
    return "#313244" if t["dark"] else t["border"]


def chunk(t, x, y, w, h, fill, edge, r=16):
    """A raised block: a darker slab peeking out under the face."""
    return (f'<rect x="{x}" y="{y + 5}" width="{w}" height="{h}" rx="{r}" fill="{edge}"/>'
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill}"/>')


def week(t, cal, today, x0, step, y, r, size):
    """Sunday to Saturday: a tick for each day with a submission."""
    sunday = today - dt.timedelta(days=(today.weekday() + 1) % 7)
    parts, k = [], r / 23
    for i, name in enumerate(("Su", "Mo", "Tu", "We", "Th", "Fr", "Sa")):
        day, x = sunday + dt.timedelta(i), round(x0 + i * step, 1)
        done = bool(cal.get(day))
        circle = (f'<circle cx="{x}" cy="{y + 4}" r="{r}" fill="{track(t)}"/>'
                  f'<circle cx="{x}" cy="{y}" r="{r}" fill="{t["accent"] if done else t["panel"]}" '
                  f'stroke="{t["accent"] if done or day == today else track(t)}" stroke-width="3"/>')
        if done:
            circle += (f'<path transform="translate({x} {y}) scale({k:.2f})" d="M-10 0l7 7 13-14" fill="none" stroke="{t["card"]}" '
                       f'stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/>')
        label = centred(STRONG, name, size, x, y - r - size * .82, t["accent"] if day == today else t["muted"])
        parts.append(show(x, y, label + circle))
    return parts


def tile(t, x, y, w, h, value, label, big, small):
    return (chunk(t, x, y, w, h, t["panel"], track(t))
            + show(x, y, centred(STRONG, str(value), big, x + w / 2, y + h * .47, t["ink"])
                   + centred(OUTPUT, label, small, x + w / 2, y + h * .82, t["muted"])))


def bar(t, data, key, x, y, w, size, page):
    """A difficulty: name, count, and how far along."""
    solved, total = data["solved"][key], data["total"][key]
    out = (f'<rect x="{x}" y="{y + 12}" width="{w}" height="24" rx="12" fill="{track(t)}"/>'
           + show(x, y, text(STRONG, key, size, x, y, t["ink"]) + right(OUTPUT, f"{solved}/{total}", size * .9, x + w, y, t["muted"])))
    if solved:
        out += square(x, y + 12, f'<rect x="{x}" y="{y + 12}" width="{max(24, w * solved / total):.0f}" height="24" rx="12" '
                                 f'fill="{t["ring"][key][0]}"/>', x / page)
    return out


def summary(data, today):
    """(current streak, best, solved, submissions this year, message, label)."""
    cal, solved = data["cal"], data["solved"]["All"]
    start, end = week_range(today)
    total = sum(v for d, v in cal.items() if start <= d <= end)
    current, longest = streaks(cal, today)
    message = "Solved today. See you tomorrow!" if cal.get(today) else \
        "Solve one today to keep it going!" if current else "Solve one today to start a streak!"
    label = (f"LeetCode: {current} day streak, best {longest}. {solved} problems solved "
             f'({data["solved"]["Easy"]} easy, {data["solved"]["Medium"]} medium, {data["solved"]["Hard"]} hard). '
             f"{total} submissions this year.")
    return current, longest, solved, total, message, label


def build(t, data, today):
    """The desktop card for `data` (from leetcode_api.fetch)."""
    current, longest, solved, total, message, label = summary(data, today)
    parts = [cards.heading(t, "leetcode streak"),
             show(0, 70, fire.flame(84, 66, .68, t["dark"])),
             show(84, 278, centred(STRONG, str(current), 60, 152, 284, t["accent"]) + centred(STRONG, "day streak", 21, 152, 318, t["ink"])),
             *week(t, data["cal"], today, 362, 62, 149, 23, 17)]
    for i, (value, name) in enumerate(((solved, "solved"), (longest, "best streak"), (total, "this year"))):
        parts.append(tile(t, 332 + i * 150, 218, 138, 84, value, name, 30, 15))
    parts.append(show(332, 340, centred(VOICE, message, 18, 551, 340, t["muted"])))
    parts += [bar(t, data, key, 826, 96 + i * 82, 418, 20, cards.PAGE) for i, key in enumerate(LEVELS)]
    return cards.card(t, cards.PAGE, 374, label, parts)
