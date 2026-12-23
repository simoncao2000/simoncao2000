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
    """One square."""
    return f'<rect x="{x:g}" y="{y:g}" width="{size:g}" height="{size:g}" rx="{radius}" fill="{fill}"/>'


def dots(cells, pitch, x0, y0):
    """Path data for round dots on a grid, as zero-length strokes: far smaller
    than one shape each."""
    r = (pitch - 1) / 2
    return "".join(f"M{x0 + x * pitch + r:.1f} {y0 + y * pitch + r:.1f}h0" for x, y in cells)
