"""A line of text that types itself, holds, backspaces and starts again.
With no CSS or with reduced motion, the finished line shows."""
from ..svg import text

START, KEY, HOLD, BACK, REST = 0.7, 0.11, 5.0, 0.045, 0.5  # seconds


def typed(face, s, size, x, y, fill, caret):
    """`s` with its baseline starting at (x, y), one key at a time."""
    n = len(s)
    full = START + n * KEY                       # last letter lands
    erase = full + HOLD                          # first backspace
    loop = erase + n * BACK + REST
    pct = lambda sec: f"{sec / loop * 100:.2f}%"
    at = [face.width(s[:i], size) for i in range(n + 1)]
    css, letters = [], []
    for i, ch in enumerate(s):
        if ch == " ":
            continue
        on, off = START + (i + 1) * KEY, erase + (n - i) * BACK
        css.append(f"@keyframes k{i}{{0%{{opacity:0}}{pct(on)}{{opacity:1}}{pct(off)},100%{{opacity:0}}}}")
        letters.append(f'<g class="k" style="animation-name:k{i}">{text(face, ch, size, round(x + at[i], 1), y, fill)}</g>')
    # the caret follows the text and blinks whenever nothing is being typed
    stops = [(0, 0, 1), (START * .5, 0, 0), (START, 0, 1)]
    stops += [(START + i * KEY, i, 1) for i in range(1, n + 1)]
    stops += [(full + k * .5, n, (k + 1) % 2) for k in range(1, int(HOLD / .5))]
    stops += [(erase + i * BACK, n - i, 1) for i in range(n + 1)]
    css.append("@keyframes caret{" + "".join(
        f"{pct(sec)}{{transform:translateX({at[i] - at[n]:.1f}px);opacity:{o}}}" for sec, i, o in stops) + "}")
    style = (f"<style>.k,.caret{{animation:{loop:.2f}s step-end infinite}}.caret{{animation-name:caret}}" + "".join(css) +
             "@media (prefers-reduced-motion:reduce){.k,.caret{animation:none}.caret{display:none}}</style>")
    bar = (f'<rect class="caret" x="{x + at[n] + size * .12:.1f}" y="{y - size * .78:.1f}" width="{size * .09:.1f}" '
           f'height="{size:.1f}" rx="1" fill="{caret}"/>')
    return style + "".join(letters) + bar
