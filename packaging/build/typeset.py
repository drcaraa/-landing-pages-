"""Minimal typesetting: HarfBuzz shaping + fontTools outlines -> SVG path data.

Every string on the labels is converted to outlines so the artwork carries no
font dependency into the print file.
"""
import os
import uharfbuzz as hb
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from pathxform import transform_path

FONT_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'fonts')


class Face:
    def __init__(self, filename):
        path = os.path.join(FONT_DIR, filename)
        with open(path, 'rb') as fh:
            data = fh.read()
        self.hbfont = hb.Font(hb.Face(hb.Blob(data)))
        self.upem = self.hbfont.face.upem
        self.tt = TTFont(path)
        self.glyphset = self.tt.getGlyphSet()
        self.order = self.tt.getGlyphOrder()
        self._paths = {}

    def glyph_d(self, gid):
        if gid not in self._paths:
            pen = SVGPathPen(self.glyphset, ntos=lambda v: f'{v:.1f}')
            self.glyphset[self.order[gid]].draw(pen)
            self._paths[gid] = pen.getCommands()
        return self._paths[gid]

    def shape(self, text):
        buf = hb.Buffer()
        buf.add_str(text)
        buf.guess_segment_properties()
        hb.shape(self.hbfont, buf, {'kern': True, 'liga': True})
        return list(zip(buf.glyph_infos, buf.glyph_positions))


def measure(face, text, size, tracking=0.0):
    """Advance width in points. Tracking is an em fraction, not counted after
    the final glyph so that centred lines stay optically centred."""
    scale = size / face.upem
    runs = face.shape(text)
    w = sum(pos.x_advance for _, pos in runs) * scale
    return w + tracking * size * max(len(runs) - 1, 0)


def outline(face, text, size, x, y, anchor='start', tracking=0.0):
    """SVG path data for `text` set at (x, y) baseline. anchor: start|middle|end."""
    scale = size / face.upem
    width = measure(face, text, size, tracking)
    if anchor == 'middle':
        x -= width / 2
    elif anchor == 'end':
        x -= width
    pen_x = x
    out = []
    for info, pos in face.shape(text):
        d = face.glyph_d(info.codepoint)
        if d:
            gx = pen_x + pos.x_offset * scale
            gy = y - pos.y_offset * scale
            out.append(transform_path(d, scale, 0, 0, -scale, gx, gy))
        pen_x += pos.x_advance * scale + tracking * size
    return ' '.join(out), width
