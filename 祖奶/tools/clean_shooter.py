"""Clean the rotating shooter cutout (奶蛙 with the 奶家人 flag).

The source cutout keeps a white floor shadow between the feet and under the
flag pole.  When the frog is rotated to aim, those white patches turn into
ugly bright rectangles, so bake a cleaned transparent PNG once:

    python tools/clean_shooter.py
"""
import os

import numpy as np
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, 'assets', 'flag_src.png')
DST = os.path.join(ROOT, 'assets', 'frog_flag.png')


def main():
    im = Image.open(SRC).convert('RGBA')
    bbox = im.getchannel('A').point(lambda v: 255 if v > 12 else 0).getbbox()
    im = im.crop(bbox)
    a = np.array(im)
    h, w = a.shape[:2]
    rgb = a[:, :, :3].astype(int)
    mx = rgb.max(axis=2)
    mn = rgb.min(axis=2)
    sat = mx - mn
    yy, xx = np.mgrid[0:h, 0:w]

    # 1. pale floor shadow along the very bottom
    m = (yy >= int(h * 0.94)) & (sat < 60) & (mx > 140)
    # 2. the gap between the feet: a wedge, wide at the bottom
    t = np.clip((yy - int(h * 0.85)) / max(1, h - int(h * 0.85)), 0, 1)
    half = 3 + 27 * t
    cx = int(w * 0.40)
    m |= (yy >= int(h * 0.85)) & (np.abs(xx - cx) <= half)
    # 3. pale strip between the right foot and the flag pole
    m |= (xx >= int(w * 0.595)) & (xx <= int(w * 0.675)) & (yy >= int(h * 0.60)) & (sat < 70)
    # 4. leftover pale halo around the feet
    m |= (yy >= int(h * 0.93)) & (sat < 45)

    a[:, :, 3][m] = 0
    out = Image.fromarray(a)
    bbox = out.getchannel('A').point(lambda v: 255 if v > 12 else 0).getbbox()
    out = out.crop(bbox)
    out.save(DST)
    print('wrote', DST, out.size)


if __name__ == '__main__':
    main()
