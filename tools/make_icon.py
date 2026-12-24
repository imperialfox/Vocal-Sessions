"""Q73 · Interface: New App Icon: make icon.png, splash/logo.png and all 50 launch pictures.

Usage:  python3 tools/make_icon.py /path/to/icon-1024.png
Needs Pillow and numpy.

The 1024 master is kept in the project files, not in the repo (Q73's Blueprint, decision 2).
It must be iOS-ready: a full square with no see-through corners.

- icon.png: the master at 180 x 180 (the Home Screen icon; iOS rounds the corners itself).
- splash/logo.png: the master at 336 x 336 with the launch logo's rounded corners
  (radius 23.36% of the side, fitted to the old logo within 8 pixels), smoothed edges.
- index.html: the in-app launch screen's icon (#splash), the master at 336 x 336 as an inline WebP (quality 85);
  its rounded corners are in css/app.css (#splash .sp-icon).
- splash/launch-*.png: the whole picture (Q80): the logo, 112 pt, in the middle of Today's red (RED below, the same
  as --launch in css/app.css), at the screen's pixel ratio (read from index.html's media queries).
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
RED = {'light': '#dc3620', 'dark': '#b32813'}  # --launch in css/app.css and index.html's first frame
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


def launch(path, master, ratio):
    """One launch picture: the logo in the middle of Today's red, light or dark."""
    W, H = (int(v) for v in re.search(r'launch-(\d+)x(\d+)-', path.name).groups())
    S = LOGO_PT * ratio
    im = Image.new('RGB', (W, H), RED['dark' if path.stem.endswith('dark') else 'light'])
    im.paste(master.resize((S, S), Image.LANCZOS), ((W - S) // 2, (H - S) // 2),
             Image.fromarray((mask(S) * 255 + 0.5).astype(np.uint8), 'L'))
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
