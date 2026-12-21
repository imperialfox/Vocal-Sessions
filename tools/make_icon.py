"""Q73 · Interface: New App Icon: make icon.png, splash/logo.png and the logo on all 50 launch screens.

Usage:  python3 tools/make_icon.py /path/to/icon-1024.png
Needs Pillow and numpy.

The 1024 master is kept in the project files, not in the repo (Q73's Blueprint, decision 2).
It must be iOS-ready: a full square with no see-through corners.

- icon.png: the master at 180 x 180 (the Home Screen icon; iOS rounds the corners itself).
- splash/logo.png: the master at 336 x 336 with the launch logo's rounded corners
  (radius 23.36% of the side, fitted to the old logo within 8 pixels), smoothed edges.
- index.html: the in-app launch screen's icon (#splash), the master at 336 x 336 as an inline WebP (quality 85);
  its rounded corners and glow are in css/app.css (#splash .sp-icon).
- splash/launch-*.png: the logo is 112 pt, centred, at the screen's pixel ratio (read from
  index.html's media queries: 336 px at 3x, 224 px at 2x). The background and the soft glow
  under the logo are kept as they are; only the logo is replaced. The glow under the logo's
  smoothed edge is filled in from just outside it, so running this again gives the same files.
"""
import base64
import io
import pathlib
import re
import sys

import numpy as np
from PIL import Image, ImageDraw

ROOT = pathlib.Path(__file__).resolve().parent.parent
LOGO_PT = 112
RADIUS = 78.5 / 336  # corner radius as a share of the side
SS = 8  # supersampling for the corner mask


def mask(size):
    """The launch logo's rounded square, with smoothed edges, as floats 0..1."""
    big = Image.new('L', (size * SS, size * SS), 0)
    ImageDraw.Draw(big).rounded_rectangle([0, 0, size * SS - 1, size * SS - 1], radius=RADIUS * size * SS, fill=255)
    return np.asarray(big.resize((size, size), Image.BOX), dtype=np.float32) / 255


def logo(master, size):
    """The master at `size` with the rounded mask, as an RGBA image."""
    rgb = master.resize((size, size), Image.LANCZOS)
    a = Image.fromarray((mask(size) * 255 + 0.5).astype(np.uint8), 'L')
    out = rgb.convert('RGBA')
    out.putalpha(a)
    return out


def ratios():
    """Each launch screen's pixel ratio, from index.html."""
    html = (ROOT / 'index.html').read_text()
    found = re.findall(r'href="splash/(launch-[^"]+\.png)" media="[^"]*-webkit-device-pixel-ratio: (\d)', html)
    return {name: int(r) for name, r in found}


def fill_under(crop, region, steps=6):
    """Fill `region` of `crop` (H x W x 3 floats) from its edge inwards with the mean of known neighbours."""
    known = ~region
    img = crop.copy()
    for _ in range(steps):
        acc = np.zeros_like(img)
        cnt = np.zeros(region.shape, np.float32)
        for dy, dx in ((-1, 0), (1, 0), (0, -1), (0, 1), (-1, -1), (-1, 1), (1, -1), (1, 1)):
            k = np.roll(known, (dy, dx), (0, 1))
            v = np.roll(img, (dy, dx), (0, 1))
            acc += v * k[..., None]
            cnt += k
        new = (~known) & (cnt > 0)
        img[new] = acc[new] / cnt[new][:, None]
        known = known | new
    return img


def launch(path, master, ratio):
    im = Image.open(path).convert('RGB')
    W, H = im.size
    S = LOGO_PT * ratio
    x, y = (W - S) // 2, (H - S) // 2
    pad = 4
    box = (x - pad, y - pad, x + S + pad, y + S + pad)
    crop = np.asarray(im.crop(box), dtype=np.float32)
    m = np.zeros(crop.shape[:2], np.float32)
    m[pad:pad + S, pad:pad + S] = mask(S)
    # Everything the old or new logo could cover: its rounded shape grown by one pixel.
    grown = m > 0
    grown = grown | np.roll(grown, 1, 0) | np.roll(grown, -1, 0) | np.roll(grown, 1, 1) | np.roll(grown, -1, 1)
    bg = fill_under(crop, grown)
    rgb = np.zeros_like(crop)
    rgb[pad:pad + S, pad:pad + S] = np.asarray(master.resize((S, S), Image.LANCZOS), dtype=np.float32)
    out = bg * (1 - m[..., None]) + rgb * m[..., None]
    im.paste(Image.fromarray(np.clip(out + 0.5, 0, 255).astype(np.uint8), 'RGB'), box[:2])
    im.save(path, optimize=True)


def splash_img(master):
    """Put the master at 336 px, as an inline WebP, in index.html's launch screen."""
    buf = io.BytesIO()
    master.resize((336, 336), Image.LANCZOS).save(buf, 'WEBP', quality=85, method=6)
    src = 'data:image/webp;base64,' + base64.b64encode(buf.getvalue()).decode()
    page = ROOT / 'index.html'
    html = page.read_text()
    new, n = re.subn(r'(<div id="splash"[^>]*><div class="sp-icon"><img src=")data:image/webp;base64,[^"]*"',
                     lambda m: m.group(1) + src + '"', html)
    if n != 1:
        sys.exit("Couldn't find the launch screen's icon in index.html.")
    page.write_text(new)


def main(src):
    master = Image.open(src).convert('RGB')
    if master.size != (1024, 1024):
        sys.exit('The master must be 1024 x 1024.')
    master.resize((180, 180), Image.LANCZOS).save(ROOT / 'icon.png', optimize=True)
    logo(master, 336).save(ROOT / 'splash' / 'logo.png', optimize=True)
    splash_img(master)
    r = ratios()
    files = sorted((ROOT / 'splash').glob('launch-*.png'))
    missing = [f.name for f in files if f.name not in r]
    if missing or len(files) != len(r):
        sys.exit('index.html and splash/ disagree: ' + ', '.join(missing or sorted(set(r) - {f.name for f in files})))
    for f in files:
        launch(f, master, r[f.name])
    print(f'icon.png, splash/logo.png, the launch screen in index.html and {len(files)} launch images written.')


if __name__ == '__main__':
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(sys.argv[1])
