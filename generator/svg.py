"""Shared SVG drawing helpers."""


def text(face, s, size, x, y, fill):
    """`s` outlined in `fill`, baseline at (x, y); empty for empty text."""
    return f'<path fill="{fill}" d="{face.outline(s, size, x, y)}"/>' if s else ""


def right(face, s, size, x, y, fill):
    """`s` ending at x."""
    return text(face, s, size, x - face.width(s, size), y, fill)


def centred(face, s, size, x, y, fill):
    """`s` centred on x."""
    return text(face, s, size, x - face.width(s, size) / 2, y, fill)


def cell(x, y, size, radius, fill):
    """One square. Corners stay nearly sharp, like a pixel."""
    return f'<rect x="{x:g}" y="{y:g}" width="{size:g}" height="{size:g}" rx="{min(radius, 1.5)}" fill="{fill}"/>'


def block(x, y, w, h, step, paint):
    """A box whose corners are cut in two pixel steps instead of curves."""
    s, a, b = step, w - 4 * step, h - 4 * step
    return (f'<path d="M{x + 2 * s:g} {y:g}h{a:g}v{s}h{s}v{s}h{s}v{b:g}h-{s}v{s}h-{s}v{s}h-{a:g}v-{s}h-{s}v-{s}h-{s}v-{b:g}h{s}v-{s}h{s}z" {paint}/>')


def pixels(rows, x, y, size, colours):
    """A little sprite: each letter in `rows` is a pixel of that colour."""
    paths = {}
    for j, row in enumerate(rows):
        for i, ch in enumerate(row):
            if ch in colours:
                paths.setdefault(ch, []).append(f"M{x + i * size:g} {y + j * size:g}h{size}v{size}h-{size}z")
    return "".join(f'<path fill="{colours[c]}" d="{"".join(d)}"/>' for c, d in paths.items())


def dots(cells, pitch, x0, y0):
    """Path data for round dots on a grid, as zero-length strokes: far smaller
    than one shape each."""
    r = (pitch - 1) / 2
    return "".join(f"M{x0 + x * pitch + r:.1f} {y0 + y * pitch + r:.1f}h0" for x, y in cells)
