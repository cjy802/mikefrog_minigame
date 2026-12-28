"""Bake the game's text into PNG sprites.

The game ships without SDL_ttf/FreeType (about 1.1 MB of DLLs): every label is
pre-rendered here at the exact font size/colour it is drawn with, and numbers
are composed from per-digit sprites at run time.  Re-run this after changing
any wording, size or colour:

    python tools/make_ui.py
"""
import os
import sys

os.environ.setdefault('SDL_VIDEODRIVER', 'dummy')
os.environ.setdefault('SDL_AUDIODRIVER', 'dummy')

import pygame  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, '..', 'assets', 'ui')

COL_TEXT = (248, 238, 214)
COL_MUTED = (162, 145, 116)
COL_ACCENT = (255, 198, 74)
COL_POPUP = (255, 230, 160)
COL_HINT = (120, 104, 82)

FONT_CANDIDATES = [
    r'C:\Windows\Fonts\msyh.ttc',
    r'C:\Windows\Fonts\msyhbd.ttc',
    r'C:\Windows\Fonts\simhei.ttf',
    r'C:\Windows\Fonts\simsun.ttc',
]

# name -> (text, point size, bold, colour)
STATIC = {
    'title': ('合成大奶蛙', 26, True, COL_TEXT),
    'label_score': ('分数', 15, False, COL_MUTED),
    'label_next': ('下一个', 15, False, COL_MUTED),
    'hint': ('鼠标移动瞄准 · 点击/空格投放 · R 重开', 15, False, COL_HINT),
    'over_title': ('奶蛙撑不住了', 38, True, COL_TEXT),
    'hs_prefix': ('最高 ', 15, False, COL_MUTED),
    'score_prefix': ('本局 ', 30, True, COL_ACCENT),
    'record_prefix': ('最高纪录 ', 15, False, COL_MUTED),
    'record_suffix': ('   ·   按 R 或点击重新开始', 15, False, COL_MUTED),
    'plus': ('+', 18, True, COL_POPUP),
}

# group -> (point size, bold, colour)
DIGITS = {
    'score': (30, True, COL_ACCENT),
    'small': (15, False, COL_MUTED),
    'popup': (18, True, COL_POPUP),
}


def font_path(bold):
    if bold and os.path.exists(FONT_CANDIDATES[1]):
        return FONT_CANDIDATES[1]
    for path in FONT_CANDIDATES:
        if os.path.exists(path):
            return path
    raise SystemExit('no Chinese font found')


def main():
    pygame.font.init()
    fonts = {}

    def font(size, bold):
        key = (size, bold)
        if key not in fonts:
            fonts[key] = pygame.font.Font(font_path(bold), size)
        return fonts[key]

    os.makedirs(OUT, exist_ok=True)
    for fn in os.listdir(OUT):
        if fn.endswith('.png'):
            os.remove(os.path.join(OUT, fn))

    total = 0
    for name, (text, size, bold, color) in STATIC.items():
        surf = font(size, bold).render(text, True, color)
        path = os.path.join(OUT, name + '.png')
        pygame.image.save(surf, path)
        total += os.path.getsize(path)
    for group, (size, bold, color) in DIGITS.items():
        for ch in '0123456789':
            surf = font(size, bold).render(ch, True, color)
            path = os.path.join(OUT, f'{group}_{ch}.png')
            pygame.image.save(surf, path)
            total += os.path.getsize(path)
    print(f'wrote {len(STATIC) + 10 * len(DIGITS)} text sprites, {total / 1024:.0f} KB')
    pygame.quit()


if __name__ == '__main__':
    sys.exit(main())
