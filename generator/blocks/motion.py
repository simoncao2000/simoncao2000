"""The one animation every card shares, so the page moves as a whole:

  1. the command types itself, always in TYPE seconds, however long it is
  2. the output prints, swept from the top left at one fixed speed
  3. everything stays; now and then a soft ripple crosses the squares, left to
     right, at the same moment on every card

Frames and backgrounds never move. Each animation starts *from* hidden, so
without CSS or with reduced motion the finished card shows.
"""
from ..fonts import COMMAND
from ..svg import text

WAIT, TYPE = 0.3, 0.8
PRINT = WAIT + TYPE + 0.15   # when output starts
SPEED = 850                  # px per second, down the card
RIPPLE, CROSS = 4.5, 1.6     # first ripple; seconds to cross the page

STYLE = """<style>
.i{animation:in .4s ease-out backwards}
.s{animation:in .4s ease-out backwards,ripple 8s ease-in-out infinite}
.k{animation:in 1ms backwards}
.c,.b{opacity:0}
.b{animation:blink 1.1s step-end infinite}
.w{opacity:0;animation:frame 1s step-end infinite}
.w0{opacity:1}
@keyframes in{from{opacity:0}}
@keyframes ripple{0%,14%,100%{opacity:1}7%{opacity:.55}}
@keyframes blink{0%{opacity:1}50%,100%{opacity:0}}
@keyframes frame{0%{opacity:1}10%,100%{opacity:0}}
@media (prefers-reduced-motion:reduce){.i,.s,.k,.c,.b,.w{animation:none}}
</style>"""


def when(x, y):
    """Seconds until the print sweep reaches (x, y)."""
    return PRINT + (max(y - 70, 0) + 0.35 * x) / SPEED


def show(x, y, body, at=None):
    """Output printed when the sweep reaches (x, y), or `at` a given second."""
    return f'<g class="i" style="animation-delay:{at or when(x, y):.2f}s">{body}</g>'


def square(x, y, body, across):
    """A square (or bar): printed, then rippling. `across` is its place on the
    page, 0 at the left edge to 1 at the right."""
    return (f'<g class="s" style="animation-delay:{when(x, y):.2f}s,{RIPPLE + CROSS * across:.2f}s">{body}</g>')


def underscore(size, y, fill):
    """The `_` cursor's shape, one letter wide, for text of `size` on baseline y."""
    return f'y="{y + size * .06:.1f}" width="{size * .64:.1f}" height="{size * .19:.1f}" fill="{fill}"'


def typed(face, s, size, x, y, fill, caret, start=WAIT, stay=False):
    """`s` typed from `start` seconds with a `_` cursor leading it. The cursor
    then goes away, or with `stay` rests blinking at the end."""
    letters = face.letters(s, size, x, y)
    key = TYPE / len(s)
    out = [f'<path class="k" style="animation-delay:{start + (i + 1) * key:.2f}s" fill="{fill}" d="{d}"/>'
           for i, (d, _) in enumerate(letters) if d]
    done = start + TYPE + 0.15
    name = f"c{round(start * 100)}"
    stops = [(start - WAIT, x)] + [(start + (i + 1) * key, nx) for i, (_, nx) in enumerate(letters)]
    frames = "0%{opacity:0}" if start > WAIT else ""
    frames += "".join(f"{sec / done * 100:.1f}%{{opacity:1;transform:translateX({at - x:.1f}px)}}" for sec, at in stops)
    bar = underscore(size, y, caret)
    out.append(f"<style>@keyframes {name}{{{frames}}}</style>"
               f'<rect class="c" style="animation:{name} {done:.2f}s step-end" x="{x:.1f}" {bar}/>')
    if stay:
        out.append(f'<rect class="b" style="animation-delay:{done:.2f}s" x="{letters[-1][1]:.1f}" {bar}/>')
    return "".join(out)


def command(t, s, size, x, y):
    """A card's title: a prompt, and the command typed after it."""
    step = COMMAND.width("$ ", size)
    return text(COMMAND, "$", size, x, y, t["muted"]) + typed(COMMAND, s, size, x + step, y, t["accent"], t["accent"])
