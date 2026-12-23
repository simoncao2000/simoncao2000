"""A looping halftone flame: a fixed dot grid whose dot sizes follow the fire."""
import math

from ..palette import mix

FRAMES, LOOP = 12, 1.2
PITCH, COLS, ROWS = 10, 40, 22
TAU = 2 * math.pi

STYLE = f"""<style>
  .fr{{opacity:0;animation:fr {LOOP}s steps(1,end) infinite}}
  .fr0{{opacity:1}}
  @keyframes fr{{0%{{opacity:1}}{100 / FRAMES:.3f}%,100%{{opacity:0}}}}
  @media (prefers-reduced-motion:reduce){{.fr{{animation:none}}}}
</style>"""


# Flame tongues: (centre, height, half-width, phase).
TONGUES = ((0.0, 1.0, 0.40, 0.0), (-0.34, 0.68, 0.27, 2.1), (0.36, 0.76, 0.27, 4.2),
           (-0.6, 0.40, 0.2, 1.0), (0.62, 0.44, 0.2, 3.3))


def heat(u, v, p):
    """Intensity 0-1 at u (-1..1 across), v (0..1 up), loop phase p. Every
    wave turns a whole number of times per loop, so the loop has no seam."""
    a = TAU * p
    sway = 0.2 * v * math.sin(6 * v - a) + 0.07 * v * math.sin(12 * v - 2 * a + 1.7)
    x = u - sway
    best = 0.0
    for centre, height, half, phase in TONGUES:
        h = height * (0.9 + 0.1 * math.sin(a + phase) + 0.06 * math.sin(2 * a + 2 * phase))
        if v < h:
            width = half * (1 - v / h) ** 0.75
            best = max(best, min(1.0, (1 - abs(x - centre) / width) * 1.3) * (1 - 0.55 * v / h))
    base = (1 - (u / 0.8) ** 2) * (1 - v / 0.3)  # solid bed under the tongues
    best = max(best, min(1.0, base * 1.15) if base > 0 and abs(u) < 0.8 else 0.0)
    # sparks: a few dots that drift upward once per loop
    for k, sx in enumerate((-0.28, 0.14, 0.45)):
        rise = (p + k / 3) % 1
        if abs(u - sx - 0.05 * math.sin(a + k)) < 0.035 and abs(v - 0.6 - 0.38 * rise) < 0.025:
            best = max(best, 0.45 * (1 - rise) + 0.1)
    return max(0.0, best)


def flame(left, bottom, dark):
    """All frames of the flame, its bottom-left corner at (left, bottom)."""
    deep, mid, tip = ("#1E3A8A", "#3B82F6", "#E0F2FE") if dark else ("#93C5FD", "#2563EB", "#172554")
    shades = [mix(deep, mid, k / 3) for k in range(4)] + [mix(mid, tip, k / 3) for k in range(1, 4)]
    groups = []
    for f in range(FRAMES):
        dots = [[] for _ in shades]
        for r in range(ROWS):
            for c in range(COLS):
                cx = left + c * PITCH + (PITCH / 2 if r % 2 else 0)
                u = (cx - left) / (COLS * PITCH / 2) - 1
                i = heat(u, r / ROWS, f / FRAMES)
                if i > 0.04:
                    radius = 0.8 + 4.2 * i ** 0.75
                    dots[min(6, int(i ** 1.5 * 7))].append(f'<circle cx="{cx:g}" cy="{bottom - r * PITCH}" r="{radius:.1f}"/>')
        body = "".join(f'<g fill="{s}">{"".join(d)}</g>' for s, d in zip(shades, dots) if d)
        delay = -(FRAMES - f) % FRAMES * LOOP / FRAMES
        groups.append(f'<g class="fr{" fr0" if f == 0 else ""}" style="animation-delay:{delay:.1f}s">{body}</g>')
    return STYLE + "".join(groups)
