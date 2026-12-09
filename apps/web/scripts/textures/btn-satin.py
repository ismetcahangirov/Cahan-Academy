"""Cut the satin-and-lace button art out of one generated picture.

Source: scripts/textures/src/btn-satin-lace.png (ChatGPT image, 2026-12-09): a long burgundy satin ("atlas") oval
framed by raised embroidered Venise lace, on white. Output: public/ornaments/btn/<tone>-{cap-l,cap-r,band}.webp with
real colours and alpha, used as background layers of .btn in app/globals.css.

  cap-l   the left end up to the side fleur (CAP_X); cap-r is its mirror, so both ends meet the band the same way
  band    the run from the side fleur to the centre fleur + its mirror: one fleur-to-fleur period that tiles seamlessly

Tones: wine (the picture as is) and white (the same threads and sheen recoloured white, for dark and wine surfaces).
Ratios printed at the end go into globals.css (--cap, --tile).

  py -3 scripts/textures/btn-satin.py
"""
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / 'scripts' / 'textures' / 'src' / 'btn-satin-lace.png'
OUT = ROOT / 'public' / 'ornaments' / 'btn'
OUT_H = 240

CAP_X = 700  # centre of the side fleur on the top/bottom edge
MID_X = 1086  # centre of the middle fleur


def main():
    p = np.asarray(Image.open(SRC).convert('RGB')).astype(np.float32)
    h, w, _ = p.shape

    # alpha from the white background: burgundy keeps G/B low, so the weakest channel tells thread from paper
    mn = p.min(axis=2)
    a = np.clip((255.0 - mn - 10.0) / 120.0, 0, 1)
    # un-mix the white out of the soft edges
    safe = np.maximum(a, 1e-3)[..., None]
    c = np.clip((p - (1 - a[..., None]) * 255.0) / safe, 0, 255)

    # white: keep the light and shade of the threads, drop the hue
    y = c @ np.array([0.299, 0.587, 0.114], np.float32)
    solid = a > 0.9
    lo, hi = np.percentile(y[solid], 2), np.percentile(y[solid], 99.5)
    t = np.clip((y - lo) / (hi - lo), 0, 1) ** 0.5
    dark = np.array([196, 190, 189], np.float32)
    light = np.array([255, 255, 255], np.float32)
    ivory = dark + (light - dark) * t[..., None]

    OUT.mkdir(parents=True, exist_ok=True)

    def save(name, rgb, alpha):
        alpha = np.where(alpha < 0.03, 0, alpha)  # no near-invisible haze: on a dark page it adds up to a visible box
        rgba = np.dstack([rgb * (alpha[..., None] > 0), alpha * 255]).round().clip(0, 255).astype(np.uint8)
        im = Image.fromarray(rgba, 'RGBA')
        nw = max(1, round(im.width * OUT_H / im.height))
        im = im.resize((nw, OUT_H), Image.LANCZOS)
        arr = np.array(im)
        arr[arr[..., 3] < 4] = 0  # Lanczos ringing leaves a few faint pixels too
        im = Image.fromarray(arr, "RGBA")
        # lossy colour, exact alpha: lossy alpha leaves a faint tinted rectangle around the lace
        im.save(OUT / f'{name}.webp', 'WEBP', quality=90, alpha_quality=100, method=6, exact=True)

    for tone, rgb in (('wine', c), ('white', ivory)):
        cap = slice(0, CAP_X)
        save(f'{tone}-cap-l', rgb[:, cap], a[:, cap])
        save(f'{tone}-cap-r', rgb[:, cap][:, ::-1], a[:, cap][:, ::-1])
        run_rgb, run_a = rgb[:, CAP_X:MID_X], a[:, CAP_X:MID_X]
        save(f'{tone}-band', np.concatenate([run_rgb, run_rgb[:, ::-1]], 1), np.concatenate([run_a, run_a[:, ::-1]], 1))

    print(f'source {w}x{h}')
    print(f'--cap: {CAP_X / h:.4f} * --btn-h   --tile: {2 * (MID_X - CAP_X) / h:.4f} * --btn-h')



if __name__ == '__main__':
    main()
