"""Bake the extra skins: the same poses with the body turned another colour.

    python tools/make_skins.py

Reads every pose under assets/pet and writes assets/skins/<skin>/<pose>.  Only
the body's yellow moves; the dark outline, the brown hands and the blush stay,
and nothing has to be generated again so the poses still line up exactly.
"""
import os
import shutil
import sys

import cv2
import numpy as np
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, 'assets', 'pet')
DST = os.path.join(ROOT, 'assets', 'skins')
DEBUG = os.path.join(ROOT, 'debug_skins.png')

POSES = {'stand': SRC, 'cheer': 'cheer', 'dangle': 'dangle', 'sit': 'sit'}
SKINS = {'pink': (145, 1.0, 1.0), 'red': (-22, 2.0, 0.92)}     # hue shift (OpenCV 0..179), saturation ×, value ×
RECOLOUR = ('base.png',)                   # only the body carries the yellow
HUE, SAT, VAL = (14, 50), 25, 100          # what counts as "the yellow of the body", orange shading
                                          # included; the outline and hands are darker and stay brown


def recolour(src, dst, delta, sat=1.0, val=1.0):
    im = np.array(Image.open(src).convert('RGBA'))
    hsv = cv2.cvtColor(im[:, :, :3], cv2.COLOR_RGB2HSV).astype(np.int32)
    h, s, v = hsv[:, :, 0], hsv[:, :, 1], hsv[:, :, 2]
    body = (v > VAL) & (s >= SAT) & (h >= HUE[0]) & (h <= HUE[1])
    h[body] = (h[body] + delta) % 180
    s[body] = np.clip(s[body] * sat, 0, 255)
    v[body] = np.clip(v[body] * val, 0, 255)
    rgb = cv2.cvtColor(np.stack([h, s, v], axis=-1).astype(np.uint8), cv2.COLOR_HSV2RGB)
    Image.fromarray(np.dstack([rgb, im[:, :, 3]]), 'RGBA').save(dst)


def sheet():
    """The standing pose in every skin, drawn through the rig, for a quick look."""
    sys.path.insert(0, os.path.join(ROOT, 'src'))
    from PySide6.QtGui import QGuiApplication, QImage, QPainter
    import rig
    QGuiApplication(['make_skins'])
    skins = rig.load_skins(os.path.join(ROOT, 'assets'))
    order = ['yellow'] + sorted(name for name in skins if name != 'yellow')
    k = 0.42
    w, h = int(462 * k) + 20, int(600 * k) + 20
    img = QImage(w * len(order), h, QImage.Format_ARGB32_Premultiplied)
    img.fill(0)
    p = QPainter(img)
    p.setRenderHint(QPainter.Antialiasing, True)
    for i, name in enumerate(order):
        p.save()
        p.translate(i * w + w / 2.0, h - 12)
        p.scale(k, k)
        skins[name]['stand'].draw(p, rig.pose('happy'), unit=1.0 / k)
        p.restore()
    p.end()
    img.save(DEBUG)
    return order


def main():
    for skin, (delta, sat, val) in SKINS.items():
        for pose, sub in POSES.items():
            src = os.path.join(SRC, sub) if pose != 'stand' else SRC
            out = os.path.join(DST, skin, pose)
            os.makedirs(out, exist_ok=True)
            for name in sorted(os.listdir(src)):
                if not os.path.isfile(os.path.join(src, name)):
                    continue
                if name in RECOLOUR:
                    recolour(os.path.join(src, name), os.path.join(out, name), delta, sat, val)
                else:
                    shutil.copy(os.path.join(src, name), os.path.join(out, name))
    print('wrote skins', ', '.join(SKINS), '->', os.path.relpath(DST, ROOT))
    print('sheet:', ' '.join(sheet()), '->', os.path.basename(DEBUG))


if __name__ == '__main__':
    main()
