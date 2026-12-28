"""Build assets/icon.ico from the 奶蛙 shooter cutout.

    python tools/make_icon.py
"""
import os

from PIL import Image, ImageDraw, ImageFilter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, 'assets', 'frog_flag.png')
DST = os.path.join(ROOT, 'assets', 'icon.ico')

S = 512
CREAM = (255, 249, 235)
MINT = (96, 198, 162)
MINT_DARK = (63, 158, 126)


def main():
    base = Image.new('RGBA', (S, S), (0, 0, 0, 0))

    # soft drop shadow
    shadow = Image.new('RGBA', (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(shadow)
    d.ellipse((38, 54, S - 38, S - 26), fill=(120, 90, 60, 90))
    shadow = shadow.filter(ImageFilter.GaussianBlur(18))
    base.alpha_composite(shadow)

    # cream disc with a mint ring
    disc = Image.new('RGBA', (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(disc)
    d.ellipse((28, 28, S - 29, S - 29), fill=CREAM, outline=MINT_DARK, width=14)
    d.ellipse((44, 44, S - 45, S - 45), outline=MINT, width=8)
    base.alpha_composite(disc)

    # frog on top of the disc
    frog = Image.open(SRC).convert('RGBA')
    h = int(S * 0.80)
    w = int(frog.width * h / frog.height)
    frog = frog.resize((w, h), Image.LANCZOS)
    base.alpha_composite(frog, ((S - w) // 2, S - h - 34))

    base.save(DST, sizes=[(256, 256), (128, 128), (64, 64), (48, 48),
                          (32, 32), (16, 16)])
    base.resize((256, 256), Image.LANCZOS).save(os.path.join(ROOT, 'debug_icon.png'))
    print('wrote', DST, base.size)


if __name__ == '__main__':
    main()
