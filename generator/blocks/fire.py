"""A three-layer flame drawn as halftone dots, looping through frames."""
import math
import re

# Drawn in a 200 x 240 box, standing on (100, 236).
OUTER = ("M100 236C52 236 24 208 26 170C27 146 38 132 42 108C48 118 52 130 62 132"
         "C58 96 70 80 88 62C104 46 108 26 98 6C132 22 144 52 138 86C146 88 154 80 154 66"
         "C170 86 178 108 172 132C178 132 184 126 186 118C196 140 190 158 182 170"
         "C182 210 148 236 100 236Z")
MIDDLE = ("M100 234C72 234 52 216 54 188C55 166 70 156 72 134C80 142 82 152 90 154"
          "C84 122 100 104 122 86C116 112 132 126 142 146C146 146 152 142 154 134"
          "C164 152 160 168 154 176C154 212 132 234 100 234Z")
INNER = ("M101 232C82 232 70 220 72 202C74 182 98 174 104 146C118 160 108 178 120 186"
         "C124 188 130 184 130 178C140 192 138 200 134 208C130 223 119 232 101 232Z")
SPARKS = ("M60 74C46 62 46 46 52 34C54 48 72 56 68 72C66 76 62 76 60 74Z",
          "M164 48C160 34 168 24 178 16C174 30 186 40 176 52C172 56 166 54 164 48Z")

FRAMES, LOOP = 12, 1.2
PITCH = 8.5
TAU = 2 * math.pi

STYLE = f"""<style>
  .fr{{opacity:0;animation:fr {LOOP}s steps(1,end) infinite}}
  .fr0{{opacity:1}}
  @keyframes fr{{0%{{opacity:1}}{100 / FRAMES:.3f}%,100%{{opacity:0}}}}
  @media (prefers-reduced-motion:reduce){{.fr{{animation:none}}}}
</style>"""


def polygon(path, steps=10):
    """An M/C/Z path as a list of points."""
    n = [float(v) for v in re.findall(r"-?\d+(?:\.\d+)?", path)]
    points = [(n[0], n[1])]
    for i in range(2, len(n), 6):
        p0, p1, p2, p3 = points[-1], n[i:i + 2], n[i + 2:i + 4], n[i + 4:i + 6]
        for k in range(1, steps + 1):
            t = k / steps
            points.append(tuple((1 - t) ** 3 * p0[j] + 3 * (1 - t) ** 2 * t * p1[j]
                                + 3 * (1 - t) * t ** 2 * p2[j] + t ** 3 * p3[j] for j in (0, 1)))
    return points


def inside(x, y, poly):
    """Even-odd point-in-polygon test."""
    hit = False
    for (x1, y1), (x2, y2) in zip(poly, poly[1:] + poly[:1]):
        if (y1 > y) != (y2 > y) and x < x1 + (y - y1) * (x2 - x1) / (y2 - y1):
            hit = not hit
    return hit


def frame(p, layers, sparks):
    """[[circle, ...] per colour] at loop phase p (0-1)."""
    a = TAU * p
    dots = [[] for _ in range(3)]
    for row in range(int(240 / PITCH)):
        y = 236 - (row + 0.5) * PITCH
        up = (236 - y) / 230  # 0 at the base, 1 at the tip
        for col in range(int(200 / PITCH) + 1):
            x = col * PITCH + (PITCH / 2 if row % 2 else 0)
            # flicker: each layer sways and stretches, more the higher up
            layer = None
            for i, poly in enumerate(layers):
                phase = a - i * 1.9
                sx = x - 9 * up * up * math.sin(6 * up - phase)
                sy = 236 - (236 - y) / (1 + 0.06 * math.sin(phase + x / 40))
                if inside(sx, sy, poly):
                    layer = i
            shimmer = math.sin(11 * up - a + x / 23)
            if layer is not None:
                r = PITCH * (0.56 - 0.24 * up + 0.07 * shimmer)
                dots[layer].append(f'<circle cx="{x:g}" cy="{y:g}" r="{r:.1f}"/>')
                continue
            for k, spark in enumerate(sparks):  # sparks rise once per loop
                rise = (p + k / 2) % 1
                if inside(x, y + 30 * rise - 14, spark):
                    r = PITCH * 0.45 * math.sin(math.pi * (0.1 + 0.85 * rise))
                    dots[0].append(f'<circle cx="{x:g}" cy="{y:g}" r="{r:.1f}"/>')
    return dots


def flame(x, y, scale, dark):
    """The flame with its box's top-left corner at (x, y)."""
    colours = ("#3B82F6", "#60A5FA", "#DBEAFE") if dark else ("#2563EB", "#60A5FA", "#BFDBFE")
    layers = [polygon(d) for d in (OUTER, MIDDLE, INNER)]
    sparks = [polygon(d) for d in SPARKS]
    groups = []
    for f in range(FRAMES):
        body = "".join(f'<g fill="{c}">{"".join(d)}</g>'
                       for c, d in zip(colours, frame(f / FRAMES, layers, sparks)))
        delay = -((FRAMES - f) % FRAMES) * LOOP / FRAMES
        groups.append(f'<g class="fr{" fr0" if f == 0 else ""}" style="animation-delay:{delay:.1f}s">{body}</g>')
    return f'{STYLE}<g transform="translate({x} {y}) scale({scale})">{"".join(groups)}</g>'
