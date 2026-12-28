"""Bake the six coloured 奶蛙-ball sprites from a cutout photo.

    python tools/make_balls.py

Reads  assets/ball_src.png  (the 奶蛙 thinking pose) and writes
assets/ball_0.png ... ball_5.png at 96x96.
"""
import os
import math

import numpy as np
from PIL import Image, ImageOps, ImageDraw, ImageFilter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, 'assets', 'ball_src.png')

# name, base, light, dark  (same order as BALL_COLORS in src/game.py)
PALETTE = [
    ('mint', (92, 199, 160), (184, 245, 218), (42, 128, 95)),
    ('strawberry', (255, 124, 152), (255, 205, 218), (182, 54, 86)),
    ('blueberry', (105, 158, 238), (198, 222, 255), (52, 96, 178)),
    ('lemon', (255, 199, 74), (255, 240, 178), (193, 132, 25)),
    ('grape', (171, 134, 233), (230, 212, 255), (109, 70, 176)),
    ('peach', (255, 158, 98), (255, 218, 186), (196, 95, 43)),
]

SIZE = 384          # supersampled ball canvas
OUT = 96            # baked sprite size
CROP = (118, 0, 828, 710)   # left, top, right, bottom of the face shot


def sphere(size, base, light, dark):
    yy, xx = np.mgrid[0:size, 0:size].astype(np.float32)
    c = size / 2.0 - 0.5
    dx = (xx - c) / (size * 0.5)
    dy = (yy - c) / (size * 0.5)
    r = np.sqrt(dx * dx + dy * dy)
    # directional light from the upper left + rim darkening
    t = np.clip(0.62 - 0.42 * (dx * 0.55 + dy * 0.75) - 0.28 * r ** 2, 0, 1)
    t = t ** 0.9
    arr = np.zeros((size, size, 3), np.float32)
    for i in range(3):
        lo = np.array(dark[i], np.float32)
        hi = np.array(light[i], np.float32)
        mid = np.array(base[i], np.float32)
        # dark -> base -> light
        lower = (t < 0.55)
        k = t / 0.55
        arr[:, :, i] = np.where(lower, lo + (mid - lo) * k,
                                mid + (hi - mid) * np.clip((t - 0.55) / 0.45, 0, 1))
    alpha = np.clip((1.0 - r) * size * 2.2, 0, 255)
    rgba = np.dstack([arr, alpha]).astype(np.uint8)
    return Image.fromarray(rgba, 'RGBA')


def tinted_frog(base, light, size):
    im = Image.open(SRC).convert('RGBA').crop(CROP)
    # cover the ball, a hair inside so the coloured rim shows
    target = int(size * 0.94)
    w, h = im.size
    k = target / max(w, h)
    im = im.resize((max(1, int(w * k)), max(1, int(h * k))), Image.LANCZOS)
    rgb = im.convert('RGB')
    gray = ImageOps.grayscale(rgb)
    colored = ImageOps.colorize(gray, black=(38, 27, 26), mid=base, white=light)
    colored = colored.convert('RGBA')
    colored.putalpha(im.getchannel('A'))
    canvas = Image.new('RGBA', (size, size), (0, 0, 0, 0))
    canvas.alpha_composite(colored, ((size - im.width) // 2, (size - im.height) // 2))
    mask = Image.new('L', (size, size), 0)
    d = ImageDraw.Draw(mask)
    d.ellipse((4, 4, size - 5, size - 5), fill=255)
    canvas.putalpha(Image.composite(canvas.getchannel('A'), Image.new('L', (size, size), 0), mask))
    return canvas


def make_one(name, base, light, dark):
    img = sphere(SIZE, base, light, dark)
    frog = tinted_frog(base, light, SIZE)
    img.alpha_composite(frog)

    # rim / inner shadow
    ring = Image.new('RGBA', (SIZE, SIZE), (0, 0, 0, 0))
    d = ImageDraw.Draw(ring)
    d.ellipse((3, 3, SIZE - 4, SIZE - 4), outline=(*dark, 235), width=9)
    d.ellipse((14, 14, SIZE - 15, SIZE - 15), outline=(*dark, 55), width=10)
    img.alpha_composite(ring)

    # candy gloss
    gloss = Image.new('RGBA', (SIZE, SIZE), (0, 0, 0, 0))
    d = ImageDraw.Draw(gloss)
    d.ellipse((SIZE * 0.16, SIZE * 0.10, SIZE * 0.66, SIZE * 0.34),
              fill=(255, 255, 255, 62))
    d.ellipse((SIZE * 0.24, SIZE * 0.14, SIZE * 0.42, SIZE * 0.21),
              fill=(255, 255, 255, 110))
    img.alpha_composite(gloss)

    # soft outer edge
    img = img.filter(ImageFilter.GaussianBlur(0.6))
    img = img.resize((OUT, OUT), Image.LANCZOS)
    path = os.path.join(ROOT, 'assets', f'ball_{PALETTE.index((name, base, light, dark))}.png')
    img.save(path)
    return img


def main():
    sheet = Image.new('RGB', (6 * 120, 260), (247, 238, 222))
    for i, (name, base, light, dark) in enumerate(PALETTE):
        im = make_one(name, base, light, dark)
        big = im.resize((96, 96), Image.LANCZOS)
        small = im.resize((36, 36), Image.LANCZOS)
        sheet.paste(big, (i * 120 + 12, 20), big)
        sheet.paste(small.convert('RGB'), (i * 120 + 42, 160))
        sheet_d = ImageDraw.Draw(sheet)
        sheet_d.text((i * 120 + 12, 130), name, fill=(70, 55, 40))
        print('wrote', name)
    sheet.save(os.path.join(ROOT, 'debug_balls.png'))
    print('contact sheet: debug_balls.png')


if __name__ == '__main__':
    main()
