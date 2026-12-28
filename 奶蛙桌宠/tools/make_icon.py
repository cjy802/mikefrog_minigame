"""Build assets/icon.ico from the baked pet.

    python tools/make_icon.py

The base sprite carries no face (the pet draws it at run time), so the icon is
rendered through the rig rather than cropped from a sprite sheet.
"""
import os
import sys
import tempfile

from PIL import Image, ImageDraw, ImageFilter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'src'))

DST = os.path.join(ROOT, 'assets', 'icon.ico')

S = 512
CREAM = (255, 249, 235)
MINT = (96, 198, 162)
MINT_DARK = (63, 158, 126)


def render_pet(size):
    """Head and shoulders of a laughing pet, on a transparent square."""
    from PySide6.QtGui import QGuiApplication, QImage, QPainter
    import rig
    QGuiApplication(['make_icon'])
    pup = rig.Puppet(os.path.join(ROOT, 'assets', 'pet'))
    k = size / (pup.h * 0.74)
    img = QImage(size, size, QImage.Format_ARGB32_Premultiplied)
    img.fill(0)
    p = QPainter(img)
    p.setRenderHint(QPainter.Antialiasing, True)
    p.translate(size / 2.0, size * 0.04 + pup.h * k)
    p.scale(k, k)
    pup.draw(p, rig.pose('happy'), unit=1.0 / k)
    p.end()
    tmp = os.path.join(tempfile.gettempdir(), 'naiwa_icon.png')
    img.save(tmp)
    return Image.open(tmp).convert('RGBA')


def main():
    pet = render_pet(S)
    mask = Image.new('L', (S, S), 0)
    ImageDraw.Draw(mask).ellipse((36, 36, S - 37, S - 37), fill=255)
    pet.putalpha(Image.composite(pet.getchannel('A'), Image.new('L', (S, S), 0), mask))

    base = Image.new('RGBA', (S, S), (0, 0, 0, 0))

    # soft drop shadow
    shadow = Image.new('RGBA', (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(shadow)
    d.ellipse((38, 54, S - 38, S - 26), fill=(120, 90, 60, 90))
    base.alpha_composite(shadow.filter(ImageFilter.GaussianBlur(18)))

    # cream disc with a mint ring
    disc = Image.new('RGBA', (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(disc)
    d.ellipse((28, 28, S - 29, S - 29), fill=CREAM, outline=MINT_DARK, width=14)
    d.ellipse((44, 44, S - 45, S - 45), outline=MINT, width=8)
    base.alpha_composite(disc)

    base.alpha_composite(pet)
    base.save(DST, sizes=[(256, 256), (128, 128), (64, 64), (48, 48),
                          (32, 32), (16, 16)])
    base.resize((256, 256), Image.LANCZOS).save(os.path.join(ROOT, 'debug_icon.png'))
    print('wrote', DST, base.size)


if __name__ == '__main__':
    main()
