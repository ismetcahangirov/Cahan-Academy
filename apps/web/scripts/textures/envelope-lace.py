"""Lace envelope for the closing letter (components/sections/CTASection.tsx).

src/envelope-lace-1.png: an open burgundy lace envelope on a #00FF00 chroma backdrop (ChatGPT image, 1448x1086).
Writes two aligned layers to public/ornaments/envelope/ (same canvas, transparent background):
  back.webp   the whole envelope (open flap + inner back panel); the letter sheet sits in front of it
  front.webp  only the front pocket (below the V and its scalloped trim); it sits in front of the sheet

The pocket's upper edge is the straight line through the scallop tips of the trim along the V (measured on the
source; the trim and the embroidered satin behind it are too alike to split per pixel), so the whole trim stays in
front of the sheet.

  python scripts/textures/envelope-lace.py [--debug]
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage as ndi

HERE = Path(__file__).resolve().parent
SRC = HERE / "src" / "envelope-lace-1.png"
OUT = HERE.parents[1] / "public" / "ornaments" / "envelope"
DEBUG = "--debug" in sys.argv

# V geometry in source pixels (measured on the source): the scallop tips run along tip_line(x)
CX = 724.0          # centre of the V
TIP_L = (170.0, 432.0)  # tip line at the left edge
SLOPE = 0.5
TIP_PAD = 3.0


def tip_line(x):
    d = np.abs(x - CX)
    return TIP_L[1] + SLOPE * ((CX - TIP_L[0]) - d)


def main():
    rgb = np.asarray(Image.open(SRC).convert("RGB")).astype(np.float32)
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    h, w = g.shape

    # chroma key
    spill = g - np.maximum(r, b)
    alpha = 1.0 - np.clip((spill - 25.0) / 65.0, 0, 1)
    a_img = Image.fromarray((alpha * 255).astype(np.uint8)).filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(0.7))
    alpha = np.asarray(a_img).astype(np.float32) / 255.0
    g2 = np.minimum(g, np.maximum(r, b))  # despill
    rgb = np.stack([r, g2, b], -1)

    # pocket mask: everything on or below the line through the scallop tips (a hair above it, so no tip is cut)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    pocket = yy >= tip_line(xx) - TIP_PAD
    soft = ndi.gaussian_filter(pocket.astype(np.float32), 0.8)

    OUT.mkdir(parents=True, exist_ok=True)
    rgb8 = np.clip(rgb, 0, 255).astype(np.uint8)
    back = np.dstack([rgb8, (alpha * 255).astype(np.uint8)])
    front = np.dstack([rgb8, (alpha * soft * 255).astype(np.uint8)])

    # trim to the envelope's bounding box (same crop for both layers)
    ys, xs = np.where(alpha > 0.05)
    y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
    # the front layer only keeps the rows of the pocket (it is placed flush with the bottom of the back layer)
    f0 = int(np.floor(tip_line(np.float32(TIP_L[0])) - TIP_PAD - 2))
    for name, arr, top in (("back", back, y0), ("front", front, f0)):
        im = Image.fromarray(arr[top:y1, x0:x1], "RGBA")
        im.save(OUT / f"{name}.webp", "WEBP", quality=80, method=6)
        print(name, im.size, (OUT / f"{name}.webp").stat().st_size // 1024, "KB")
    t_edge = lambda x: tip_line(np.float32(x + x0)) - y0  # noqa: E731
    print("canvas", x1 - x0, "x", y1 - y0, "| V apex tip at", CX - x0, t_edge(CX - x0), "| front starts at row", f0 - y0)

    if DEBUG:
        dbg = rgb8.copy()
        dbg[pocket] = (dbg[pocket] * 0.5 + np.array([255, 255, 255]) * 0.5).astype(np.uint8)
        Image.fromarray(dbg).save(HERE / "src" / "envelope-debug.png")


if __name__ == "__main__":
    main()
