"""GitHub's Monaspace family, outlined as SVG path data.

Three of its faces share one grid, each with one job:
  Krypton  what you type: commands, and the names of things
  Neon     what the terminal prints, numbers included
  Radon    the human voice

Text is drawn as outlines rather than <text>, because SVGs shown through an
<img> can't load web fonts.
"""
import re
from pathlib import Path

import uharfbuzz as hb
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont

FOLDER = Path(__file__).resolve().parent / "typefaces"  # with its licence (OFL)


def compact(d):
    """Round path coordinates to 0.1 and drop spaces before minus signs."""
    d = re.sub(r"-?\d+\.\d+|-?\d+", lambda m: f"{float(m.group()):.1f}".rstrip("0").rstrip("."), d)
    return re.sub(r" (?=-)", "", d)


class Face:
    """One weight of one typeface."""

    def __init__(self, name):
        path = str(FOLDER / f"Monaspace-{name}.ttf")
        self.hbfont = hb.Font(hb.Face(hb.Blob.from_file_path(path)))
        font = TTFont(path)
        self.upem = self.hbfont.face.upem
        self.glyphset = font.getGlyphSet()
        self.order = font.getGlyphOrder()

    def shape(self, text):
        """HarfBuzz glyphs for `text`. `calt` is Monaspace's texture healing:
        narrow letters lend space to wide neighbours. Code ligatures stay off,
        so `->` reads as typed."""
        buf = hb.Buffer()
        buf.add_str(text)
        buf.guess_segment_properties()
        hb.shape(self.hbfont, buf, {"calt": True, "liga": False})
        return buf.glyph_infos, buf.glyph_positions

    def width(self, text, size):
        """Advance width of `text` at `size` px."""
        if not text:
            return 0
        return sum(p.x_advance for p in self.shape(text)[1]) * size / self.upem

    def letters(self, text, size, x, y):
        """[(path data, x where the next letter starts)] with the baseline
        starting at (x, y). Fonts are y-up, so outlines are flipped."""
        s, cx, out = size / self.upem, 0, []
        for info, p in zip(*self.shape(text)):
            pen = SVGPathPen(self.glyphset)
            tp = TransformPen(pen, (s, 0, 0, -s, x + (cx + p.x_offset) * s, y - p.y_offset * s))
            self.glyphset[self.order[info.codepoint]].draw(tp)
            cx += p.x_advance
            out.append((compact(pen.getCommands()), x + cx * s))
        return out

    def outline(self, text, size, x, y):
        """Path data for the whole of `text`."""
        return "".join(d for d, _ in self.letters(text, size, x, y))


def wrap(face, text, size, max_width):
    """Greedy word wrap into lines no wider than `max_width`. A word longer
    than a line gets a line to itself rather than being broken."""
    lines, cur = [], ""
    for word in text.split():
        trial = f"{cur} {word}".strip()
        if face.width(trial, size) <= max_width or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    return lines + [cur]


COMMAND = Face("Krypton-700")
OUTPUT = Face("Neon-400")
STRONG = Face("Neon-700")
VOICE = Face("Radon-500")
