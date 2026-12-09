"""The lace card frames: satin framed by the buttons' embroidered Venise lace, for CSS border-image.

Art (Gemini, 2026-12-09, from the owner's oval lace reference): scripts/textures/src/card-lace.png, a square cushion
(bowed sides, big rounded corners, one crest mid-side) -> card/frame-*.webp + card/crest-{t,b,l,r}-*.webp (see pieces()).

The art: the top-left quadrant is mirrored to all four (exactly symmetric, edge tiles meet seamlessly); the paper is
keyed out; the satin inside the raised cord becomes one even piece of fabric (its own tone + a fine sharp grain, a
little shade along the cord), found by its smoothness (flood-fill of the low-gradient area), so nothing repeats or
blurs; a shade is baked under the lace (wine hairline + soft shadow for the white lace on light paper, a soft dark
shadow for the wine), so CSS needs no filter. The printed numbers (slices, cord insets) go into globals.css.

  py -3 scripts/textures/card-lace.py
"""
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage

ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / 'scripts' / 'textures' / 'src'
OUT = ROOT / 'public' / 'ornaments' / 'card'


def build(src, prefix, work, out_w, crop=False):
    """work = (w, h) of the working copy (even numbers); out_w = output width (height keeps the aspect);
    crop = trim the paper margin to the lace."""
    W, H = work
    p = np.asarray(Image.open(src).convert('RGB').resize((W, H), Image.LANCZOS)).astype(np.float32)
    q = p[:H // 2, :W // 2]
    top = np.concatenate([q, q[:, ::-1]], axis=1)
    p = np.concatenate([top, top[::-1]], axis=0)

    # alpha from the pale paper (burgundy keeps its weakest channel low; the paper is >= ~235)
    mn = p.min(axis=2)
    a = np.clip((222.0 - mn) / 110.0, 0, 1)
    a[a < 0.03] = 0
    c = np.clip((p - (1 - a[..., None]) * 248.0) / np.maximum(a, 1e-3)[..., None], 0, 255)

    # the satin inside the cord: one even piece of fabric
    gray = p.mean(axis=2)
    grad = np.abs(np.diff(gray, axis=1, append=gray[:, -1:])) + np.abs(np.diff(gray, axis=0, append=gray[-1:, :]))
    rough = np.asarray(Image.fromarray(np.clip(grad * 4, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(3)))
    fill = Image.fromarray(((rough < 85) * 255).astype(np.uint8)).copy()  # copy: floodfill on a numpy-backed image is lost
    ImageDraw.floodfill(fill, (W // 2, H // 2), 128)
    inside = ndimage.binary_fill_holes(np.array(fill) == 128)
    tone = np.median(c[inside], axis=0)
    grain = np.random.default_rng(7).normal(0, 1, (H, W)).astype(np.float32)
    weave = 0.6 * grain + 0.4 * np.roll(grain, 1, axis=1)  # a faint horizontal thread direction
    dist = ndimage.distance_transform_edt(inside)
    shade = 1 - 0.22 * np.exp(-dist / 7.0)  # the raised cord casts a little shade along its own outline
    even = tone[None, None, :] * (1 + 0.035 * weave[..., None]) * shade[..., None]
    edge = np.clip(dist / 3.0, 0, 1)[..., None]  # a 3px hand-over into the cord, nothing wider
    c = c * (1 - edge) + even * edge

    # white tone: the same threads and sheen, hue dropped (same mapping as the buttons)
    y = c @ np.array([0.299, 0.587, 0.114], np.float32)
    lo, hi = np.percentile(y[a > 0.9], 2), np.percentile(y[a > 0.9], 99.5)
    t = np.clip((y - lo) / (hi - lo), 0, 1) ** 0.5
    dark, light = np.array([196, 190, 189], np.float32), np.array([255, 255, 255], np.float32)
    white = dark + (light - dark) * t[..., None]

    def shaded(rgb, line_rgb, line_a, soft_rgb, soft_a):
        al = Image.fromarray((a * 255).astype(np.uint8), 'L')
        line = np.asarray(al.filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.GaussianBlur(1.2))) / 255.0 * line_a
        soft0 = np.asarray(al.filter(ImageFilter.GaussianBlur(7))) / 255.0 * soft_a
        soft = np.zeros_like(soft0)
        soft[4:] = soft0[:-4]  # shift down without wrapping (a wrap carried the bottom shade to the top edge: a line)
        base_a = 1 - (1 - line) * (1 - soft)
        base_rgb = (line[..., None] * line_rgb + soft[..., None] * (1 - line[..., None]) * soft_rgb) / np.maximum(base_a, 1e-3)[..., None]
        out_a = a + base_a * (1 - a)
        out_rgb = (rgb * a[..., None] + base_rgb * base_a[..., None] * (1 - a[..., None])) / np.maximum(out_a, 1e-3)[..., None]
        return out_rgb, out_a

    wine_px = np.array([92, 0, 14], np.float32)
    black = np.zeros(3, np.float32)
    if crop:
        ys, xs = np.where(a > 0.02)
        y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
    else:
        y0, y1, x0, x1 = 0, H, 0, W
    cw, ch = x1 - x0, y1 - y0
    out_h = round(out_w * ch / cw)
    # the wine cards sit on dark/wine surfaces: a deeper wine so the panel reads dark, not red
    for tone_name, (rgb_s, a_s) in (
        ('wine', shaded(c * 0.6, black, 0.0, black, 0.35)),
        ('white', shaded(white, wine_px, 0.45, wine_px, 0.12)),
    ):
        rgba = np.dstack([rgb_s * (a_s[..., None] > 0), a_s * 255]).round().clip(0, 255).astype(np.uint8)[y0:y1, x0:x1]
        arr = np.array(Image.fromarray(rgba, 'RGBA').resize((out_w, out_h), Image.LANCZOS))
        arr[arr[..., 3] < 4] = 0
        pieces(arr, tone_name)  # the site uses only the pieces: frame-*.webp and crest-*-*.webp

    ys, xs = np.where(inside)
    k = out_w / cw
    print(f'{prefix or "square-"}: {out_w}x{out_h}; satin (cord inner edge) left {(xs.min() - x0) * k:.0f} top {(ys.min() - y0) * k:.0f} px of the output')


# Big blocks keep the small card's look: the same corners, the same single bend (crest) in the middle of each side.
# frame-*.webp is the art with each side's middle replaced by a plain straight run of lace (the stretch right after the
# corner, mirrored so it repeats seamlessly), so border-image can repeat it along any length; crest-{t,b,l,r}-*.webp
# are the side crests, put back once in the middle of each side (globals.css), their ends faded into the run.
SLICE = 255          # corner size in the 768px art (border-image-slice)
RUN = (255, 298)     # straight run right after the corner; RUN + its mirror = 86px, x3 = the 258px middle exactly
CREST = (310, 458)   # crest piece across the side (centred on 384), the outer 20px each end fade out
FADE = 20
DEPTH = 176          # crest piece depth: lace + raised cord + a sliver of satin


def pieces(arr, tone):
    n = arr.shape[0]
    frame = arr.copy()
    run = arr[:SLICE, RUN[0]:RUN[1]]
    tile = np.concatenate([run, run[:, ::-1]], axis=1)
    mid = np.concatenate([tile] * ((n - 2 * SLICE) // tile.shape[1]), axis=1)
    frame[:SLICE, SLICE:n - SLICE] = mid                          # top
    frame[n - SLICE:, SLICE:n - SLICE] = mid[::-1]                # bottom
    frame[SLICE:n - SLICE, :SLICE] = np.transpose(mid, (1, 0, 2))  # left (the art is symmetric about the diagonal enough)
    frame[SLICE:n - SLICE, n - SLICE:] = np.transpose(mid, (1, 0, 2))[:, ::-1]
    save = lambda im, name: Image.fromarray(np.ascontiguousarray(im), 'RGBA').save(
        OUT / name, 'WEBP', quality=90, alpha_quality=100, method=6, exact=True)
    save(frame, f'frame-{tone}.webp')
    ramp = np.clip(np.minimum(np.arange(CREST[1] - CREST[0]), np.arange(CREST[1] - CREST[0])[::-1]) / FADE, 0, 1)
    top = arr[:DEPTH, CREST[0]:CREST[1]].astype(np.float32)
    top[..., 3] *= ramp[None, :]
    top = top.round().astype(np.uint8)
    left = arr[CREST[0]:CREST[1], :DEPTH].astype(np.float32)
    left[..., 3] *= ramp[:, None]
    left = left.round().astype(np.uint8)
    save(top, f'crest-t-{tone}.webp')
    save(top[::-1], f'crest-b-{tone}.webp')
    save(left, f'crest-l-{tone}.webp')
    save(left[:, ::-1], f'crest-r-{tone}.webp')


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    build(SRC / 'card-lace.png', '', (1024, 1024), 768)


if __name__ == '__main__':
    main()
