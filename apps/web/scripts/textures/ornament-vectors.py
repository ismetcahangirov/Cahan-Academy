"""Vector ornaments for small spots, traced from generated drawings (no pixels at any size).

  public/ornaments/edelweiss-glyph.svg   <EdelweissGlyph />: the logo's edelweiss with bolder lines.
      Source scripts/textures/src/edelweiss-bold.png (Gemini, 2026-12-09: the logo flower from
      public/ornaments/btn/edelweiss.svg redrawn with ~2x thicker strokes). The lace buttons keep the logo's own
      geometry (btn/edelweiss.svg).
  public/ornaments/divider-scroll.svg    <OrnamentDivider />: the scroll next to the flower (left one; the right is
      its mirror). Source scripts/textures/src/divider-scroll.png (Gemini, 2026-12-09: a clean high-resolution
      redraw of the owner's reference divider, rings and lines left out); the left half up to the symmetry axis,
      traced a touch under half-grey so the strokes stay fine.

Both are black paths used as CSS masks (globals.css: .edel-glyph, .orn-scroll), so the colour is currentColor.
Needs potracer (pure-Python potrace): py -3 -m pip install potracer

  py -3 scripts/textures/ornament-vectors.py
"""
from pathlib import Path

import numpy as np
import potrace
from PIL import Image, ImageFilter

ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / 'scripts' / 'textures' / 'src'
OUT = ROOT / 'public' / 'ornaments'


def trace(gray, scale, threshold, digits):
    """gray: PIL 'L' image, ink dark. Returns (svg text, w, h)."""
    big = gray.resize((gray.width * scale, gray.height * scale), Image.BICUBIC)
    big = big.filter(ImageFilter.GaussianBlur(scale * 0.6))
    ink = np.asarray(big) < threshold
    path = potrace.Bitmap(~ink).trace(turdsize=20, alphamax=1.0, opticurve=True, opttolerance=0.2)  # traces the False side
    f = lambda v: f'{v / scale:.{digits}f}'
    d = []
    for c in path:
        d.append(f'M{f(c.start_point.x)} {f(c.start_point.y)}')
        for s in c.segments:
            if s.is_corner:
                d.append(f'L{f(s.c.x)} {f(s.c.y)}L{f(s.end_point.x)} {f(s.end_point.y)}')
            else:
                d.append(f'C{f(s.c1.x)} {f(s.c1.y)} {f(s.c2.x)} {f(s.c2.y)} {f(s.end_point.x)} {f(s.end_point.y)}')
        d.append('Z')
    w, h = round(gray.width), round(gray.height)
    svg = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}"><path fill-rule="evenodd" d="{"".join(d)}"/></svg>\n'
    return svg, w, h


def edelweiss():
    g = np.asarray(Image.open(SRC / 'edelweiss-bold.png').convert('RGB'))[..., 1]  # burgundy keeps green low
    ys, xs = np.where(g < 128)
    crop = Image.fromarray(g).crop((xs.min() - 8, ys.min() - 8, xs.max() + 9, ys.max() + 9))
    svg, w, h = trace(crop, 2, 128, 1)
    (OUT / 'edelweiss-glyph.svg').write_text(svg)
    print(f'edelweiss-glyph.svg {w}x{h} {len(svg)} B')


def scroll():
    g = Image.open(SRC / 'divider-scroll.png').convert('L')
    ys, xs = np.where(np.asarray(g) < 128)
    axis = (xs.min() + xs.max()) // 2  # the drawing is mirror-symmetric
    crop = g.crop((xs.min() - 16, ys.min() - 16, axis, ys.max() + 17))
    svg, w, h = trace(crop, 3, 100, 2)
    (OUT / 'divider-scroll.svg').write_text(svg)
    print(f'divider-scroll.svg {w}x{h} (aspect {w}/{h}) {len(svg)} B')


if __name__ == '__main__':
    edelweiss()
    scroll()
