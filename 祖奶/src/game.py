"""奶蛙祖玛 — a Zuma-style marble shooter with 奶蛙 characters.

Run:  python game.py
Self-test (offscreen):  python game.py --selftest 1200
Preview image:          python game.py --preview
"""
import os
import sys
import math
import json
import random
import argparse
from array import array

import pygame

if sys.platform == 'win32':
    try:
        import ctypes
        ctypes.windll.shcore.SetProcessDpiAwareness(1)
    except Exception:
        pass


# ---------------------------------------------------------------- paths ----
def res_path(*parts):
    base = getattr(sys, '_MEIPASS', None)
    if base is None:
        base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    return os.path.join(base, *parts)


# --------------------------------------------------------------- config ----
W, H = 1000, 720
BALL_R = 18
SPACING = 35
SHOT_SPEED = 1650.0
SHOOTER = (812, 404)
FROG_H = 134
MUZZLE = 50
MAX_HEARTS = 5

COL_BG_TOP = (255, 249, 235)
COL_BG_BOT = (255, 236, 209)
COL_INK = (74, 55, 38)
COL_INK_SOFT = (151, 124, 92)
COL_TRACK_EDGE = (211, 177, 127)
COL_TRACK = (248, 229, 194)
COL_TRACK_IN = (243, 220, 180)
COL_TRACK_DASH = (220, 190, 145)
COL_CREAM = (255, 253, 246)
COL_MINT = (96, 198, 162)
COL_MINT_DARK = (63, 158, 126)
COL_PINK = (255, 130, 158)
COL_ACCENT = (255, 172, 66)
COL_DANGER = (231, 82, 76)
COL_WHITE = (255, 255, 255)

BALL_COLORS = [
    ('薄荷', (92, 199, 160), (171, 238, 209), (42, 128, 95)),
    ('草莓', (255, 124, 152), (255, 186, 201), (182, 54, 86)),
    ('蓝莓', (105, 158, 238), (181, 211, 255), (52, 96, 178)),
    ('柠檬', (255, 199, 74), (255, 232, 158), (193, 132, 25)),
    ('葡萄', (171, 134, 233), (220, 197, 255), (109, 70, 176)),
    ('蜜桃', (255, 158, 98), (255, 205, 166), (196, 95, 43)),
]

PATH_PTS = [
    (-90, 120), (110, 130), (320, 165), (510, 235),
    (620, 335), (626, 445), (550, 540), (430, 590),
    (295, 595), (180, 545), (120, 450), (145, 350),
    (240, 290), (360, 282), (465, 310),
]


def clamp(v, lo, hi):
    return lo if v < lo else hi if v > hi else v


def lerp(a, b, t):
    return a + (b - a) * t


def lerp_col(a, b, t):
    return (int(lerp(a[0], b[0], t)), int(lerp(a[1], b[1], t)), int(lerp(a[2], b[2], t)))


# ---------------------------------------------------------------- font ----
def load_font(size, bold=False):
    candidates = [
        r'C:\Windows\Fonts\msyhbd.ttc' if bold else r'C:\Windows\Fonts\msyh.ttc',
        r'C:\Windows\Fonts\msyhbd.ttc',
        r'C:\Windows\Fonts\msyh.ttc',
        r'C:\Windows\Fonts\simhei.ttf',
        r'C:\Windows\Fonts\simsun.ttc',
    ]
    for path in candidates:
        if os.path.exists(path):
            try:
                return pygame.font.Font(path, size)
            except Exception:
                pass
    return pygame.font.Font(None, size)


def make_fonts():
    return {
        'title': load_font(74, True),
        'h1': load_font(32, True),
        'big': load_font(24, True),
        'score': load_font(36, True),
        'mid': load_font(18, True),
        'small': load_font(15),
        'tiny': load_font(13),
        'popup': load_font(17, True),
        'btn': load_font(22, True),
        'count': load_font(96, True),
    }


def draw_text(surf, font, text, pos, color=COL_INK, center=False, shadow=None, alpha=255,
              right=False):
    img = font.render(text, True, color)
    if alpha < 255:
        img.set_alpha(alpha)
    if center:
        rect = img.get_rect(center=pos)
    elif right:
        rect = img.get_rect(topright=pos)
    else:
        rect = img.get_rect(topleft=pos)
    if shadow is not None:
        sh = font.render(text, True, shadow)
        if alpha < 255:
            sh.set_alpha(alpha)
        surf.blit(sh, rect.move(0, 2))
    surf.blit(img, rect)
    return rect


def draw_heart(surf, x, y, s, color):
    r = max(2, int(s * 0.28))
    pygame.draw.circle(surf, color, (x - r, y - r), r)
    pygame.draw.circle(surf, color, (x + r, y - r), r)
    pygame.draw.polygon(surf, color, [(x - r * 2, y - r * 0.4),
                                      (x + r * 2, y - r * 0.4),
                                      (x, y + r * 1.9)])


def rounded(surf, rect, color, radius, width=0):
    pygame.draw.rect(surf, color, rect, width, border_radius=radius)


# ---------------------------------------------------------------- path ----
class Path:
    def __init__(self, pts, seg_samples=32):
        ext = [pts[0]] + list(pts) + [pts[-1]]
        raw = []
        for i in range(len(pts) - 1):
            p0, p1, p2, p3 = ext[i], ext[i + 1], ext[i + 2], ext[i + 3]
            for j in range(seg_samples):
                t = j / seg_samples
                t2, t3 = t * t, t * t * t
                x = 0.5 * ((2 * p1[0]) + (-p0[0] + p2[0]) * t
                           + (2 * p0[0] - 5 * p1[0] + 4 * p2[0] - p3[0]) * t2
                           + (-p0[0] + 3 * p1[0] - 3 * p2[0] + p3[0]) * t3)
                y = 0.5 * ((2 * p1[1]) + (-p0[1] + p2[1]) * t
                           + (2 * p0[1] - 5 * p1[1] + 4 * p2[1] - p3[1]) * t2
                           + (-p0[1] + 3 * p1[1] - 3 * p2[1] + p3[1]) * t3)
                raw.append((x, y))
        raw.append(tuple(pts[-1]))
        self.pts = raw
        self.cum = [0.0]
        acc = 0.0
        for a, b in zip(raw, raw[1:]):
            acc += math.hypot(b[0] - a[0], b[1] - a[1])
            self.cum.append(acc)
        self.length = acc
        self.start_dir = self._dir_at_index(0)
        self.end_dir = self._dir_at_index(len(raw) - 2)

    def _dir_at_index(self, i):
        x0, y0 = self.pts[i]
        x1, y1 = self.pts[i + 1]
        d = math.hypot(x1 - x0, y1 - y0) or 1.0
        return ((x1 - x0) / d, (y1 - y0) / d)

    def at(self, s):
        if s <= 0:
            x0, y0 = self.pts[0]
            return (x0 + self.start_dir[0] * s, y0 + self.start_dir[1] * s)
        if s >= self.length:
            x0, y0 = self.pts[-1]
            extra = s - self.length
            return (x0 + self.end_dir[0] * extra, y0 + self.end_dir[1] * extra)
        lo, hi = 0, len(self.cum) - 1
        while lo + 1 < hi:
            mid = (lo + hi) // 2
            if self.cum[mid] <= s:
                lo = mid
            else:
                hi = mid
        seg = self.cum[hi] - self.cum[lo] or 1.0
        t = (s - self.cum[lo]) / seg
        ax, ay = self.pts[lo]
        bx, by = self.pts[hi]
        return (lerp(ax, bx, t), lerp(ay, by, t))

    def tangent(self, s):
        s = clamp(s, 1.0, self.length - 1.0)
        a = self.at(s - 2.0)
        b = self.at(s + 2.0)
        d = math.hypot(b[0] - a[0], b[1] - a[1]) or 1.0
        return ((b[0] - a[0]) / d, (b[1] - a[1]) / d)


# --------------------------------------------------------------- sounds ----
SR = 44100


def _synth(dur, f0, f1=None, vol=0.5, harmonics=((1, 1.0),), env_pow=2.0,
           noise=0.0, seed=1):
    n = int(SR * dur)
    rng = random.Random(seed)
    out = []
    phase = 0.0
    for i in range(n):
        t = i / SR
        k = t / dur
        f = f0 if f1 is None else f0 + (f1 - f0) * k
        phase += 2 * math.pi * f / SR
        v = 0.0
        for h, a in harmonics:
            v += a * math.sin(phase * h)
        if noise:
            v += noise * (rng.random() * 2 - 1)
        env = (1.0 - k) ** env_pow * min(1.0, t / 0.008)
        out.append(int(clamp(v * vol * env, -1, 1) * 32767))
    return out


def _concat(parts, gap=0.015):
    out = []
    silence = [0] * int(SR * gap)
    for p in parts:
        out.extend(p)
        out.extend(silence)
    return out


def _sound(samples):
    return pygame.mixer.Sound(buffer=array('h', samples).tobytes())


class SoundBank:
    def __init__(self):
        self.ok = pygame.mixer.get_init() is not None
        self.muted = False
        self.volume = 0.55
        self.sounds = {}
        if not self.ok:
            return
        try:
            self.sounds['shoot'] = _sound(_synth(0.11, 620, 300, 0.42,
                                                 ((1, 1), (2, 0.2)), 2.2, 0.05, 3))
            self.sounds['insert'] = _sound(_synth(0.05, 980, 760, 0.22,
                                                  ((1, 1),), 2.0))
            self.sounds['swap'] = _sound(_concat([
                _synth(0.06, 620, 700, 0.25), _synth(0.07, 880, 940, 0.25)]))
            self.sounds['click'] = _sound(_synth(0.05, 760, 820, 0.3,
                                                 ((1, 1),), 2.0))
            self.sounds['hurt'] = _sound(_synth(0.5, 360, 90, 0.5,
                                                ((1, 1), (2, 0.35), (3, 0.2)), 1.4, 0.22, 9))
            self.sounds['level'] = _sound(_concat([
                _synth(0.11, 523, None, 0.32, ((1, 1), (2, 0.15))),
                _synth(0.11, 659, None, 0.32, ((1, 1), (2, 0.15))),
                _synth(0.11, 784, None, 0.32, ((1, 1), (2, 0.15))),
                _synth(0.22, 1047, None, 0.36, ((1, 1), (2, 0.2))),
            ], 0.02))
            self.sounds['over'] = _sound(_concat([
                _synth(0.2, 392, None, 0.33), _synth(0.2, 330, None, 0.33),
                _synth(0.2, 262, None, 0.33), _synth(0.36, 196, 170, 0.35),
            ], 0.03))
            for i, f in enumerate((480, 540, 605, 680)):
                self.sounds[f'pop{i}'] = _sound(_synth(0.18, f, f * 2.05, 0.42,
                                                       ((1, 1), (2, 0.35), (3, 0.13)), 2.4, 0.02, 5 + i))
        except Exception:
            self.ok = False

    def play(self, key, vol=1.0):
        if not self.ok or self.muted:
            return
        s = self.sounds.get(key)
        if s:
            s.set_volume(clamp(self.volume * vol, 0, 1))
            s.play()


# ----------------------------------------------------------- ball art ----
def make_ball(base, light, dark, r=BALL_R, ss=4):
    size = r * 2 * ss
    s = pygame.Surface((size, size), pygame.SRCALPHA)
    c = size // 2
    R = r * ss
    pygame.draw.circle(s, dark, (c, c), R)
    pygame.draw.circle(s, base, (c, c), int(R * 0.94))
    for i in range(7):
        rr = int(R * 0.88 * (1 - i * 0.115))
        ox = int(-R * 0.09 - i * R * 0.022)
        oy = int(-R * 0.13 - i * R * 0.022)
        pygame.draw.circle(s, lerp_col(base, light, 0.16 + i * 0.075), (c + ox, c + oy), max(1, rr))
    gloss = pygame.Surface((size, size), pygame.SRCALPHA)
    pygame.draw.ellipse(gloss, (255, 255, 255, 118),
                        (c - R * 0.62, c - R * 0.78, R * 0.72, R * 0.42))
    s.blit(gloss, (0, 0))
    # frog face
    eye_y = c - int(R * 0.24)
    for sx in (-1, 1):
        ex = c + int(sx * R * 0.35)
        pygame.draw.circle(s, COL_WHITE, (ex, eye_y), int(R * 0.235))
        pygame.draw.circle(s, (58, 44, 34), (ex, eye_y - int(R * 0.015)), int(R * 0.13))
        pygame.draw.circle(s, COL_WHITE, (ex - int(R * 0.05), eye_y - int(R * 0.07)),
                           max(2, int(R * 0.048)))
    blush = pygame.Surface((size, size), pygame.SRCALPHA)
    for sx in (-1, 1):
        pygame.draw.ellipse(blush, (255, 118, 140, 85),
                            (c + sx * R * 0.6 - R * 0.19, c + R * 0.08,
                             R * 0.38, R * 0.22))
    s.blit(blush, (0, 0))
    mouth = pygame.Rect(c - int(R * 0.21), c + int(R * 0.06), int(R * 0.42), int(R * 0.34))
    pygame.draw.arc(s, (95, 65, 46), mouth, math.radians(200), math.radians(340),
                    max(2, int(R * 0.085)))
    for sx in (-1, 1):
        pygame.draw.circle(s, dark, (c + int(sx * R * 0.1), c + int(R * 0.02)),
                           max(1, int(R * 0.028)))
    return pygame.transform.smoothscale(s, (r * 2, r * 2))


# --------------------------------------------------------------- entities ----
class ChainBall:
    __slots__ = ('color', 's')

    def __init__(self, color, s):
        self.color = color
        self.s = float(s)


class Shot:
    __slots__ = ('color', 'x', 'y', 'vx', 'vy', 'spin', 't')

    def __init__(self, color, x, y, vx, vy):
        self.color = color
        self.x = float(x)
        self.y = float(y)
        self.vx = vx
        self.vy = vy
        self.spin = 0.0
        self.t = 0.0


class Particle:
    __slots__ = ('x', 'y', 'vx', 'vy', 'life', 't', 'r', 'color', 'kind', 'grav')

    def __init__(self, x, y, vx, vy, life, r, color, kind='dot', grav=900):
        self.x = x
        self.y = y
        self.vx = vx
        self.vy = vy
        self.life = life
        self.t = 0.0
        self.r = r
        self.color = color
        self.kind = kind
        self.grav = grav


# ---------------------------------------------------------------- game ----
class Game:
    def __init__(self, screen, sounds, fonts, highscore=0):
        self.screen = screen
        self.sounds = sounds
        self.fonts = fonts
        self.highscore = highscore
        self.path = Path(PATH_PTS)
        self.hole = self.path.at(self.path.length)
        self.ball_big = self._load_ball_sets()
        self.ball_sprites = [pygame.transform.smoothscale(s, (BALL_R * 2, BALL_R * 2))
                             for s in self.ball_big]
        self.small_sprites = [pygame.transform.smoothscale(s, (24, 24)) for s in self.ball_big]
        self.frog_base = self._load_img('frog_flag.png', height=FROG_H + 14)
        self.frog_title = self._load_img('frog_title.png', height=344)
        self.frog_clear = self._load_img('frog_clear.png', height=210)
        self.frog_over = self._load_img('frog_over.png', height=206)
        self.frog_worry = self._load_img('frog_worry.png', height=104)
        self.frog_flag = self._load_img('frog_flag.png', height=170)
        self.rot_cache = {}
        self.bg = self._make_bg()
        self.rng = random.Random()
        self.mouse = (W // 2, H // 2)
        self.t = 0.0
        self.bubbles = [[self.rng.uniform(20, W - 20), self.rng.uniform(100, H - 40),
                         self.rng.uniform(4, 12), self.rng.uniform(0.3, 1.1),
                         self.rng.uniform(0, math.tau)] for _ in range(14)]
        self.reset_to_title()

    # ------------------------------------------------------------ setup ----
    def _load_ball_sets(self):
        out = []
        for i, (_, base, light, dark) in enumerate(BALL_COLORS):
            try:
                img = pygame.image.load(res_path('assets', f'ball_{i}.png')).convert_alpha()
            except Exception:
                img = make_ball(base, light, dark, r=BALL_R, ss=4)
            out.append(img)
        return out

    def _load_img(self, name, height=None):
        try:
            img = pygame.image.load(res_path('assets', name)).convert_alpha()
        except Exception:
            img = pygame.Surface((height or 120, height or 120), pygame.SRCALPHA)
            pygame.draw.circle(img, (255, 210, 80), (img.get_width() // 2, img.get_height() // 2),
                               img.get_width() // 2)
        if height:
            w = max(1, int(img.get_width() * height / img.get_height()))
            img = pygame.transform.smoothscale(img, (w, height))
        return img

    def _make_bg(self):
        surf = pygame.Surface((W, H)).convert()
        for y in range(H):
            k = y / (H - 1)
            c = lerp_col(COL_BG_TOP, COL_BG_BOT, k)
            pygame.draw.line(surf, c, (0, y), (W, y))
        deco = pygame.Surface((W, H), pygame.SRCALPHA)
        pygame.draw.circle(deco, (120, 205, 172, 26), (150, 600), 190)
        pygame.draw.circle(deco, (255, 142, 166, 22), (890, 130), 155)
        pygame.draw.circle(deco, (255, 199, 84, 20), (560, 640), 130)
        pygame.draw.circle(deco, (150, 180, 240, 18), (760, 560), 95)
        surf.blit(deco, (0, 0))
        # faint mascot watermark
        mark = pygame.transform.smoothscale(self.frog_title, (200, 250))
        mark = mark.copy()
        mark.set_alpha(14)
        surf.blit(mark, (W - 210, H - 252))
        self._draw_track(surf)
        return surf

    def _stroke(self, surf, color, width, dy=0):
        pts = self.path.pts
        for a, b in zip(pts, pts[1:]):
            pygame.draw.line(surf, color, (a[0], a[1] + dy), (b[0], b[1] + dy), width)
        r = width // 2
        for p in pts:
            pygame.draw.circle(surf, color, (int(p[0]), int(p[1] + dy)), r)

    def _draw_track(self, surf):
        layer = pygame.Surface((W, H), pygame.SRCALPHA)
        self._stroke(layer, (181, 148, 103), 52, 5)
        self._stroke(layer, COL_TRACK_EDGE, 50)
        self._stroke(layer, COL_TRACK, 40)
        self._stroke(layer, COL_TRACK_IN, 22, 1)
        surf.blit(layer, (0, 0))
        # dashed centre line
        s = 14.0
        while s < self.path.length - 10:
            p = self.path.at(s)
            q = self.path.at(min(self.path.length, s + 12))
            pygame.draw.line(surf, COL_TRACK_DASH, p, q, 3)
            s += 26.0
        # little pebbles beside the tail
        rng = random.Random(77)
        for _ in range(40):
            s = rng.uniform(40, self.path.length - 40)
            p = self.path.at(s)
            tx, ty = self.path.tangent(s)
            side = rng.choice((-1, 1))
            off = rng.uniform(31, 44)
            x, y = p[0] - ty * side * off, p[1] + tx * side * off
            c = rng.choice(((228, 196, 150), (238, 209, 168), (214, 181, 135)))
            pygame.draw.circle(surf, c, (int(x), int(y)), rng.choice((2, 3, 4)))

    def reset_to_title(self):
        self.state = 'title'
        self.t = 0.0
        self.score = 0
        self.level = 1
        self.hearts = 3
        self.chain = []
        self.chain_speed = 0.0
        self.shot = None
        self.effects = []
        self.popups = []
        self.combo = 1
        self.combo_t = 0.0
        self.combo_show = 0.0
        self.current = 0
        self.next = 1
        self.aim = math.pi
        self.frog_angle = math.pi
        self.shoot_cd = 0.0
        self.load_t = 0.0
        self.recoil = 0.0
        self.shake = 0.0
        self.flash = 0.0
        self.ready_t = 0.0
        self.clear_t = 0.0
        self.life_t = 0.0
        self.bonus = 0
        self.heart_gain = 0
        self.high_at_start = self.highscore
        self.stats = {'shots': 0, 'pops': 0, 'balls': 0}
        self.warned = False

    # ------------------------------------------------------------ flow ----
    def begin_game(self):
        self.score = 0
        self.level = 1
        self.hearts = 3
        self.combo = 1
        self.combo_t = 0.0
        self.combo_show = 0.0
        self.high_at_start = self.highscore
        self.stats = {'shots': 0, 'pops': 0, 'balls': 0}
        self.enter_level()

    def level_params(self, level):
        n = min(90, 46 + (level - 1) * 6)
        speed = min(52.0, 15.0 + (level - 1) * 3.0)
        colors = min(6, 4 + (level - 1) // 2)
        return n, speed, colors

    def enter_level(self):
        n, speed, colors = self.level_params(self.level)
        seq = []
        for i in range(n):
            pool = list(range(colors))
            if i >= 2 and seq[-1] == seq[-2] and seq[-1] in pool:
                pool.remove(seq[-1])
            seq.append(self.rng.choice(pool))
        # keep a decent mix: make sure every colour appears
        for c in range(colors):
            if c not in seq:
                seq[self.rng.randrange(n)] = c
        self.chain = [ChainBall(seq[i], (i - (n - 1)) * SPACING) for i in range(n)]
        # start the snake already part-way down the track so the board is alive
        lead = self.path.length * 0.55
        for b in self.chain:
            b.s += lead
        self.chain_speed = speed
        self.shot = None
        self.effects = []
        self.popups = []
        self.combo = 1
        self.combo_t = 0.0
        self.combo_show = 0.0
        self.shoot_cd = 0.0
        self.recoil = 0.0
        self.current = self.pick_color()
        self.next = self.pick_color()
        self.aim = math.pi
        self.frog_angle = math.pi
        self.state = 'ready'
        self.ready_t = 2.2
        self.warned = False
        self.stats['balls'] += n

    def pick_color(self):
        if not self.chain:
            return self.rng.randrange(len(BALL_COLORS))
        counts = {}
        for b in self.chain:
            counts[b.color] = counts.get(b.color, 0) + 1
        pool = []
        for c, k in counts.items():
            pool.extend([c] * min(k, 8))
        return self.rng.choice(pool) if pool else self.rng.randrange(len(BALL_COLORS))

    def lose_life(self):
        if self.state != 'playing':
            return
        self.hearts = max(0, self.hearts - 1)
        self.state = 'life_lost'
        self.life_t = 1.6
        self.shake = 1.0
        self.flash = 0.55
        self.combo = 1
        self.combo_t = 0.0
        self.shot = None
        self.sounds.play('hurt', 1.0)
        for i in range(16):
            ang = self.rng.uniform(0, math.tau)
            spd = self.rng.uniform(60, 260)
            self.effects.append(Particle(self.hole[0], self.hole[1],
                                         math.cos(ang) * spd, math.sin(ang) * spd,
                                         self.rng.uniform(0.4, 0.9),
                                         self.rng.uniform(3, 7), COL_DANGER, 'dot', 500))

    def level_cleared(self):
        self.state = 'level_clear'
        self.bonus = 400 + 120 * self.level + self.hearts * 60
        self.score += self.bonus
        self.highscore = max(self.highscore, self.score)
        self.heart_gain = 1 if self.hearts < MAX_HEARTS else 0
        self.hearts = min(MAX_HEARTS, self.hearts + self.heart_gain)
        self.shot = None
        self.clear_t = 0.0
        self.sounds.play('level', 0.9)
        save_highscore(self.highscore)
        for _ in range(26):
            self.effects.append(Particle(self.rng.uniform(300, 700),
                                         self.rng.uniform(200, 380),
                                         self.rng.uniform(-60, 60), self.rng.uniform(-260, -120),
                                         self.rng.uniform(0.8, 1.6), self.rng.uniform(3, 7),
                                         self.rng.choice((COL_PINK, COL_ACCENT, COL_MINT)),
                                         'heart', 320))

    def next_level(self):
        self.level += 1
        self.enter_level()

    # ----------------------------------------------------------- input ----
    def set_mouse(self, pos):
        self.mouse = pos
        dx = pos[0] - SHOOTER[0]
        dy = pos[1] - SHOOTER[1]
        if dx * dx + dy * dy > 36:
            self.aim = math.atan2(dy, dx)

    def muzzle_pos(self):
        dx, dy = math.cos(self.aim), math.sin(self.aim)
        back = 8.0 * self.recoil
        return (SHOOTER[0] + dx * (MUZZLE - back), SHOOTER[1] + dy * (MUZZLE - back))

    def fire(self, angle=None):
        if self.state != 'playing' or self.shot is not None or self.shoot_cd > 0:
            return False
        if not self.chain:
            return False
        if angle is not None:
            self.aim = angle
        dx, dy = math.cos(self.aim), math.sin(self.aim)
        mx, my = self.muzzle_pos()
        self.shot = Shot(self.current, mx, my, dx * SHOT_SPEED, dy * SHOT_SPEED)
        self.stats['shots'] += 1
        self.current = self.next
        self.next = self.pick_color()
        self.load_t = 0.2
        self.recoil = 1.0
        self.shoot_cd = 0.13
        self.sounds.play('shoot', 0.8)
        return True

    def swap(self):
        if self.state != 'playing':
            return
        self.current, self.next = self.next, self.current
        self.load_t = 0.25
        self.sounds.play('swap', 0.8)

    def toggle_pause(self):
        if self.state == 'playing':
            self.state = 'paused'
            self.sounds.play('click', 0.7)
        elif self.state == 'paused':
            self.state = 'playing'
            self.sounds.play('click', 0.7)

    def handle_click(self):
        if self.state == 'title':
            self.begin_game()
            self.sounds.play('click', 0.8)
        elif self.state == 'playing':
            self.fire()
        elif self.state == 'level_clear':
            self.next_level()
            self.sounds.play('click', 0.8)
        elif self.state == 'game_over':
            self.reset_to_title()
            self.sounds.play('click', 0.8)
        elif self.state == 'paused':
            self.state = 'playing'
        elif self.state == 'ready':
            pass

    # --------------------------------------------------------- mechanics ----
    def update(self, dt):
        self.t += dt
        self.shake = max(0.0, self.shake - dt * 2.6)
        self.flash = max(0.0, self.flash - dt * 1.8)
        self.recoil = max(0.0, self.recoil - dt * 6.5)
        self.load_t = max(0.0, self.load_t - dt)
        self.shoot_cd = max(0.0, self.shoot_cd - dt)
        for e in self.effects:
            e.t += dt
        self.effects = [e for e in self.effects if e.t < e.life]
        for p in self.popups:
            p[2] += dt
        self.popups = [p for p in self.popups if p[2] < 1.0]
        if self.combo_t > 0:
            self.combo_t = max(0.0, self.combo_t - dt)
            if self.combo_t == 0:
                self.combo = 1
        self.combo_show = max(0.0, self.combo_show - dt)

        if self.state == 'ready':
            self.ready_t -= dt
            if self.ready_t <= 0:
                self.state = 'playing'
            return
        if self.state == 'life_lost':
            self.life_t -= dt
            if self.life_t <= 0:
                if self.hearts <= 0:
                    self.state = 'game_over'
                    self.highscore = max(self.highscore, self.score)
                    save_highscore(self.highscore)
                    self.sounds.play('over', 0.9)
                else:
                    self.enter_level()
            return
        if self.state == 'level_clear':
            self.clear_t += dt
            return
        if self.state != 'playing':
            return

        # chain drift
        vis_front = self.chain[-1] if self.chain else None
        for b in self.chain:
            b.s += self.chain_speed * dt
        for _ in range(2):
            for i in range(len(self.chain) - 1):
                gap = self.chain[i + 1].s - self.chain[i].s
                if gap < SPACING - 0.6:
                    push = (SPACING - gap) * 0.5
                    self.chain[i].s -= push
                    self.chain[i + 1].s += push
                elif gap > SPACING + 0.6:
                    self.chain[i].s += min(gap - SPACING, (gap - SPACING) * min(1.0, 9.0 * dt))

        if vis_front is not None and vis_front.s >= self.path.length - 4:
            self.lose_life()
            return

        # shot flight
        if self.shot is not None:
            sh = self.shot
            sh.t += dt
            sh.x += sh.vx * dt
            sh.y += sh.vy * dt
            sh.spin += dt * 7
            hit = self._shot_hit(sh)
            if hit is not None:
                self._insert_shot(sh, hit)
                self.shot = None
                self._resolve_matches()
            elif (sh.x < -80 or sh.x > W + 80 or sh.y < -80 or sh.y > H + 80 or sh.t > 1.4):
                self.shot = None

        if self.state == 'playing' and not self.chain:
            self.level_cleared()

        if self.state == 'playing':
            front = self.chain[-1] if self.chain else None
            if front is not None:
                prog = front.s / self.path.length
                if prog > 0.9 and not self.warned:
                    self.warned = True
                    self.sounds.play('click', 0.5)

    def _shot_hit(self, sh):
        best = None
        best_d2 = (BALL_R * 2 - 2) ** 2
        for i, b in enumerate(self.chain):
            if b.s < 0 or b.s > self.path.length:
                continue
            bx, by = self.path.at(b.s)
            d2 = (sh.x - bx) ** 2 + (sh.y - by) ** 2
            if d2 < best_d2:
                best_d2 = d2
                best = (i, bx, by)
        return best

    def _insert_shot(self, sh, hit):
        j, bx, by = hit
        tx, ty = self.path.tangent(self.chain[j].s)
        ahead = (sh.x - bx) * tx + (sh.y - by) * ty >= 0
        k = j + 1 if ahead else j
        if k >= len(self.chain):
            # landed in front of the head: the new ball becomes the head
            nb = ChainBall(sh.color, self.chain[-1].s + SPACING)
            self.chain.append(nb)
        else:
            # open the gap behind the hit ball instead of shoving the head
            # toward the hole on every shot
            base = self.chain[k].s - SPACING
            for i in range(k):
                self.chain[i].s -= SPACING
            self.chain.insert(k, ChainBall(sh.color, base))
        self.sounds.play('insert', 0.6)
        for _ in range(3):
            self.effects.append(Particle(bx, by, self.rng.uniform(-50, 50),
                                         self.rng.uniform(-60, -10), 0.28,
                                         self.rng.uniform(2, 4), COL_WHITE, 'dot', 300))
        self.stats['shots'] += 0

    def _find_run(self):
        n = len(self.chain)
        i = 0
        while i < n:
            j = i
            while (j + 1 < n and self.chain[j + 1].color == self.chain[i].color
                   and self.chain[j + 1].s - self.chain[j].s <= SPACING * 1.25):
                j += 1
            if j - i + 1 >= 3:
                return i, j
            i = j + 1
        return None

    def _resolve_matches(self):
        guard = 0
        while guard < 12:
            guard += 1
            run = self._find_run()
            if run is None:
                break
            self._pop(run[0], run[1])
            if not self.chain:
                break
        if self.chain:
            present = {b.color for b in self.chain}
            if self.current not in present and self.next not in present:
                self.current = self.pick_color()

    def _pop(self, i, j):
        group = self.chain[i:j + 1]
        n = len(group)
        color = group[0].color
        _, base, light, dark = BALL_COLORS[color]
        xs, ys = [], []
        for b in group:
            x, y = self.path.at(clamp(b.s, 0, self.path.length))
            xs.append(x)
            ys.append(y)
        cx = sum(xs) / n
        cy = sum(ys) / n
        mult = min(self.combo, 8)
        pts = n * 10 * mult
        self.score += pts
        self.highscore = max(self.highscore, self.score)
        self.popups.append([cx, cy - 8, 0.0, f'+{pts}', light])
        if self.combo >= 2:
            self.popups.append([cx, cy - 34, 0.0, f'连击 ×{self.combo}', COL_ACCENT])
        self.combo = min(9, self.combo + 1)
        self.combo_t = 1.5
        self.combo_show = 0.9
        self.stats['pops'] += 1
        self.sounds.play(f'pop{min(self.combo - 2, 3)}', min(1.0, 0.7 + 0.05 * n))
        for x, y in zip(xs, ys):
            for _ in range(5):
                ang = self.rng.uniform(0, math.tau)
                spd = self.rng.uniform(40, 210)
                self.effects.append(Particle(x, y, math.cos(ang) * spd,
                                             math.sin(ang) * spd - 40,
                                             self.rng.uniform(0.35, 0.7),
                                             self.rng.uniform(2.5, 5.5), light, 'dot', 800))
            self.effects.append(Particle(x, y, 0, 0, 0.36, BALL_R * 0.7, light, 'ring', 0))
        self.shake = min(1.0, self.shake + 0.06 + 0.02 * n)
        del self.chain[i:j + 1]
        back = min(9 + 3.0 * n, 36)
        for b in self.chain:
            b.s -= back

    # ----------------------------------------------------------- render ----
    def _frog_rot(self, aim):
        deg = (-math.degrees(aim) - 90) % 360
        key = int(deg // 4) * 4 % 360
        surf = self.rot_cache.get(key)
        if surf is None:
            surf = pygame.transform.rotozoom(self.frog_base, key, 1.0)
            self.rot_cache[key] = surf
        return surf

    def render(self, surface=None):
        surf = surface or self.screen
        surf.blit(self.bg, (0, 0))
        # drifting bubbles
        for bx, by, r, spd, ph in self.bubbles:
            yy = (by - self.t * spd * 8) % H
            pygame.draw.circle(surf, (255, 255, 255), (int(bx), int(yy)), int(r), 1)
        ox = oy = 0
        if self.shake > 0:
            ox = int(self.rng.uniform(-1, 1) * 6 * self.shake)
            oy = int(self.rng.uniform(-1, 1) * 6 * self.shake)

        if self.state in ('title',):
            self._render_title(surf)
            self._render_cursor(surf)
            return

        self._render_hole(surf)
        if self.state in ('playing', 'ready', 'paused'):
            self._render_aim(surf, ox, oy)
        self._render_chain(surf, ox, oy)
        self._render_hole_front(surf)
        self._render_danger(surf)
        self._render_frog(surf, ox, oy)
        self._render_shot(surf, ox, oy)
        self._render_effects(surf)
        self._render_hud(surf)
        self._render_overlays(surf)
        if self.flash > 0:
            veil = pygame.Surface((W, H), pygame.SRCALPHA)
            veil.fill((255, 96, 80, int(80 * self.flash)))
            surf.blit(veil, (0, 0))
        self._render_cursor(surf)

    def _render_hole(self, surf):
        hx, hy = self.hole
        if self.state in ('playing', 'ready'):
            front = self.chain[-1] if self.chain else None
            prog = front.s / self.path.length if front else 0
            if prog > 0.82:
                pulse = 0.5 + 0.5 * math.sin(self.t * 9)
                for r, a in ((54, 40), (44, 60)):
                    ring = pygame.Surface((r * 2, r * 2), pygame.SRCALPHA)
                    pygame.draw.circle(ring, (*COL_DANGER, int(a * (0.5 + 0.5 * pulse))),
                                       (r, r), r, 3)
                    surf.blit(ring, (hx - r, hy - r))
        pygame.draw.circle(surf, (170, 136, 96), (int(hx), int(hy)), 38)
        pygame.draw.circle(surf, (110, 78, 52), (int(hx), int(hy)), 33)
        pygame.draw.circle(surf, (55, 38, 28), (int(hx), int(hy)), 27)
        # spiral
        for k in range(3):
            rad = 22 - k * 7
            pygame.draw.arc(surf, (128, 96, 66),
                            pygame.Rect(hx - rad, hy - rad, rad * 2, rad * 2),
                            math.radians(20 + k * 35), math.radians(250 + k * 35), 2)
        draw_text(surf, self.fonts['tiny'], '咕噜洞', (hx, hy + 48), (150, 116, 80), center=True)

    def _render_hole_front(self, surf):
        hx, hy = self.hole
        # lip highlight so balls look like they slide under the rim
        pygame.draw.arc(surf, (255, 236, 202),
                        pygame.Rect(hx - 38, hy - 38, 76, 76),
                        math.radians(200), math.radians(340), 3)

    def _render_danger(self, surf):
        if self.state not in ('playing', 'ready') or not self.chain:
            return
        prog = self.chain[-1].s / self.path.length
        if prog < 0.84:
            return
        hx, hy = self.hole
        bob = math.sin(self.t * 8) * 4
        wob = math.sin(self.t * 9) * 0.06
        img = pygame.transform.rotozoom(self.frog_worry, math.degrees(wob), 0.78)
        surf.blit(img, (hx + 58, hy - 74 + bob))
        draw_text(surf, self.fonts['mid'], '危险！', (hx + 10, hy - 66), COL_DANGER, center=True)

    def _render_aim(self, surf, ox, oy):
        mx, my = self.muzzle_pos()
        dx, dy = math.cos(self.aim), math.sin(self.aim)
        max_d = 900.0
        hit_t = self._ray_len(mx, my, dx, dy, max_d)
        line = pygame.Surface((W, H), pygame.SRCALPHA)
        # stop at screen edge
        t_edge = max_d
        if dx > 1e-6:
            t_edge = min(t_edge, (W - mx) / dx)
        elif dx < -1e-6:
            t_edge = min(t_edge, (0 - mx) / dx)
        if dy > 1e-6:
            t_edge = min(t_edge, (H - my) / dy)
        elif dy < -1e-6:
            t_edge = min(t_edge, (0 - my) / dy)
        end = max(20.0, min(hit_t, t_edge))
        n = int(end // 15)
        for i in range(n):
            t0 = i * 15.0
            a = 70 if (i % 2 == 0) else 22
            pygame.draw.circle(line, (90, 66, 45, a),
                               (int(mx + dx * t0), int(my + dy * t0)), 3)
        surf.blit(line, (ox, oy))
        if hit_t < t_edge:
            hx = mx + dx * hit_t
            hy = my + dy * hit_t
            pulse = 0.5 + 0.5 * math.sin(self.t * 8)
            r = int(13 + 4 * pulse)
            ring = pygame.Surface((r * 2 + 4, r * 2 + 4), pygame.SRCALPHA)
            pygame.draw.circle(ring, (255, 255, 255, 190), (r + 2, r + 2), r, 2)
            pygame.draw.circle(ring, (*BALL_COLORS[self.current][1], 150),
                               (r + 2, r + 2), r - 3, 3)
            surf.blit(ring, (hx - r - 2 + ox, hy - r - 2 + oy))

    def _ray_len(self, mx, my, dx, dy, max_d):
        rad = (BALL_R * 2 - 2) ** 2
        best = max_d
        for b in self.chain:
            if b.s < 0 or b.s > self.path.length:
                continue
            bx, by = self.path.at(b.s)
            ox, oy = mx - bx, my - by
            bq = ox * dx + oy * dy
            cq = ox * ox + oy * oy - rad
            disc = bq * bq - cq
            if disc >= 0:
                t = -bq - math.sqrt(disc)
                if 0 < t < best:
                    best = t
        return best

    def _render_chain(self, surf, ox, oy):
        for b in self.chain:
            if b.s < -BALL_R or b.s > self.path.length + BALL_R:
                continue
            x, y = self.path.at(b.s)
            if x < -60 or x > W + 60 or y < -60 or y > H + 60:
                continue
            edge = min(b.s, self.path.length - b.s)
            alpha = 255
            if edge < 40:
                alpha = int(255 * clamp(edge / 40.0, 0, 1))
            spr = self.ball_sprites[b.color]
            if alpha < 255:
                spr = spr.copy()
                spr.set_alpha(alpha)
            sh = pygame.Surface((BALL_R * 2, BALL_R), pygame.SRCALPHA)
            pygame.draw.ellipse(sh, (120, 92, 60, 40), (0, 0, BALL_R * 2, BALL_R))
            surf.blit(sh, (x - BALL_R + ox, y + BALL_R * 0.5 + oy))
            surf.blit(spr, (x - BALL_R + ox, y - BALL_R + oy))

    def _render_shot(self, surf, ox, oy):
        sh = self.shot
        if sh is None:
            return
        # trail
        for i in range(1, 4):
            k = i / 4.0
            tr = pygame.Surface((BALL_R * 2, BALL_R * 2), pygame.SRCALPHA)
            pygame.draw.circle(tr, (*BALL_COLORS[sh.color][1], int(90 * (1 - k))),
                               (BALL_R, BALL_R), int(BALL_R * (1 - 0.3 * k)))
            surf.blit(tr, (sh.x - sh.vx * 0.012 * k - BALL_R + ox,
                           sh.y - sh.vy * 0.012 * k - BALL_R + oy))
        spr = pygame.transform.rotozoom(self.ball_sprites[sh.color], sh.spin, 1.0)
        surf.blit(spr, (sh.x - spr.get_width() / 2 + ox, sh.y - spr.get_height() / 2 + oy))

    def _render_frog(self, surf, ox, oy):
        fx, fy = SHOOTER
        # pedestal
        ped = pygame.Surface((150, 60), pygame.SRCALPHA)
        pygame.draw.ellipse(ped, (120, 92, 60, 34), (10, 18, 130, 34))
        pygame.draw.ellipse(ped, (255, 255, 255, 120), (22, 10, 106, 34), 2)
        surf.blit(ped, (fx - 75 + ox, fy + 44 + oy))
        ring_r = 58
        for i in range(10):
            a = self.t * 0.5 + i * math.tau / 10
            px = fx + math.cos(a) * ring_r
            py = fy + math.sin(a) * ring_r * 0.42 + 56
            pygame.draw.circle(surf, lerp_col(COL_MINT, COL_PINK, (i % 3) / 2),
                               (int(px + ox), int(py + oy)), 3)
        img = self._frog_rot(self.aim)
        surf.blit(img, (fx - img.get_width() / 2 + ox, fy - img.get_height() / 2 + oy))
        # loaded ball at the muzzle
        if self.state in ('playing', 'ready', 'paused'):
            mx, my = self.muzzle_pos()
            bob = math.sin(self.t * 5) * 1.5
            scale = 1.0
            if self.load_t > 0:
                scale = 0.5 + 0.5 * (1 - self.load_t / 0.25)
            spr = self.ball_sprites[self.current]
            if scale < 0.98:
                sz = max(6, int(BALL_R * 2 * scale))
                spr = pygame.transform.smoothscale(spr, (sz, sz))
            sh = pygame.Surface((BALL_R * 2, BALL_R // 2), pygame.SRCALPHA)
            pygame.draw.ellipse(sh, (120, 92, 60, 45), (0, 0, BALL_R * 2, BALL_R // 2))
            surf.blit(sh, (mx - BALL_R + ox, my + BALL_R * 0.7 + oy))
            surf.blit(spr, (mx - spr.get_width() / 2 + ox, my - spr.get_height() / 2 + bob + oy))
        # next slot
        nx, ny = 928, 610
        pygame.draw.circle(surf, (255, 253, 246), (nx, ny), 30)
        pygame.draw.circle(surf, (219, 191, 153), (nx, ny), 30, 2)
        ns = pygame.transform.smoothscale(self.ball_big[self.next], (54, 54))
        surf.blit(ns, (nx - 27, ny - 27))
        draw_text(surf, self.fonts['tiny'], '下一颗', (nx, ny - 46), COL_INK_SOFT, center=True)
        draw_text(surf, self.fonts['tiny'], '右键 / Q 换', (nx, ny + 36), COL_INK_SOFT, center=True)

    def _render_effects(self, surf):
        for e in self.effects:
            k = e.t / e.life
            if e.kind == 'ring':
                r = max(2, int(e.r + (BALL_R * 1.9 - e.r) * k))
                ring = pygame.Surface((r * 2 + 2, r * 2 + 2), pygame.SRCALPHA)
                pygame.draw.circle(ring, (*e.color, int(200 * (1 - k))), (r + 1, r + 1), r, 2)
                surf.blit(ring, (e.x - r, e.y - r))
            elif e.kind == 'heart':
                a = int(255 * (1 - k))
                hs = pygame.Surface((24, 24), pygame.SRCALPHA)
                draw_heart(hs, 12, 10, 9, (*e.color, a))
                surf.blit(hs, (e.x - 12, e.y - 12))
            else:
                r = max(1, int(e.r * (1 - 0.55 * k)))
                alpha = int(230 * (1 - k))
                dot = pygame.Surface((r * 2 + 2, r * 2 + 2), pygame.SRCALPHA)
                pygame.draw.circle(dot, (*e.color, alpha), (r + 1, r + 1), r)
                surf.blit(dot, (e.x - r, e.y - r))
        for px, py, t, text, color in self.popups:
            k = t / 1.0
            img = self.fonts['popup'].render(text, True, color)
            img.set_alpha(int(255 * (1 - k * k)))
            surf.blit(img, (px - img.get_width() / 2, py - 16 - 52 * k))

    def _render_hud(self, surf):
        f = self.fonts
        draw_text(surf, f['big'], '奶蛙祖玛', (24, 12), COL_INK)
        draw_text(surf, f['tiny'], '分数', (26, 52), COL_INK_SOFT)
        draw_text(surf, f['score'], f'{self.score}', (64, 38), COL_ACCENT)
        draw_text(surf, f['tiny'], f'最高 {self.highscore}', (26, 78), COL_INK_SOFT)
        draw_text(surf, f['mid'], f'第 {self.level} 关', (W // 2, 20), COL_INK, center=True)
        remaining = len(self.chain)
        draw_text(surf, f['tiny'], f'剩余 {remaining} 颗', (W // 2, 48),
                  COL_INK_SOFT, center=True)
        # hearts
        for i in range(MAX_HEARTS):
            x = W - 26 - (MAX_HEARTS - 1 - i) * 30
            col = COL_PINK if i < self.hearts else (226, 208, 190)
            draw_heart(surf, x, 30, 12, col)
        draw_text(surf, f['tiny'], 'M 静音 · P 暂停', (W - 26, 56), COL_INK_SOFT,
                  right=True)
        # combo
        if self.combo >= 2 and self.combo_show > 0:
            k = self.combo_show / 0.9
            scale = 1.0 + 0.2 * k
            img = f['mid'].render(f'连击 ×{self.combo}', True, COL_ACCENT)
            img = pygame.transform.rotozoom(img, -6 * k, scale)
            img.set_alpha(int(255 * clamp(k * 2, 0, 1)))
            surf.blit(img, (W // 2 - img.get_width() / 2, 64))
        draw_text(surf, f['tiny'],
                  '鼠标瞄准 · 左键 / 空格发射 · 右键 / Q 换珠 · P 暂停',
                  (24, H - 26), COL_INK_SOFT)
        # mute marker
        if getattr(self.sounds, 'muted', False):
            draw_text(surf, f['tiny'], '已静音', (W - 26, 78), COL_DANGER,
                      right=True)

    def _render_overlays(self, surf):
        f = self.fonts
        if self.state == 'ready':
            panel = pygame.Surface((540, 250), pygame.SRCALPHA)
            pygame.draw.rect(panel, (255, 251, 240, 246), panel.get_rect(), border_radius=28)
            pygame.draw.rect(panel, (226, 198, 160, 255), panel.get_rect(), 2, border_radius=28)
            surf.blit(panel, (W // 2 - 270, 232))
            draw_text(surf, f['h1'], f'第 {self.level} 关', (W // 2, 282), COL_INK, center=True)
            draw_text(surf, f['small'],
                      '同色奶珠连成 3 颗以上就能消掉', (W // 2, 322), COL_INK_SOFT, center=True)
            n = max(1, int(math.ceil(self.ready_t)))
            pulse = 1.0 + 0.08 * math.sin(self.t * 10)
            pygame.draw.circle(surf, (232, 246, 238), (W // 2, 404), 56)
            pygame.draw.circle(surf, (198, 229, 213), (W // 2, 404), 56, 2)
            img = f['count'].render(str(n), True, COL_MINT)
            img = pygame.transform.rotozoom(img, 0, pulse)
            surf.blit(img, img.get_rect(center=(W // 2, 404)))
        elif self.state == 'paused':
            veil = pygame.Surface((W, H), pygame.SRCALPHA)
            veil.fill((52, 38, 26, 130))
            surf.blit(veil, (0, 0))
            panel = pygame.Rect(W // 2 - 230, H // 2 - 108, 460, 216)
            pygame.draw.rect(surf, COL_CREAM, panel, border_radius=26)
            pygame.draw.rect(surf, (226, 198, 160), panel, 2, border_radius=26)
            draw_text(surf, f['h1'], '暂停中', (W // 2, panel.y + 50), COL_INK, center=True)
            draw_text(surf, f['small'], 'P / Esc 继续 · R 重新开始', (W // 2, panel.y + 112),
                      COL_INK_SOFT, center=True)
            draw_text(surf, f['small'], '点击任意处继续', (W // 2, panel.y + 152),
                      COL_INK_SOFT, center=True)
        elif self.state == 'life_lost':
            veil = pygame.Surface((W, H), pygame.SRCALPHA)
            veil.fill((70, 20, 16, int(90 * min(1, self.life_t))))
            surf.blit(veil, (0, 0))
            draw_text(surf, f['h1'], '咕噜——奶珠进洞了！', (W // 2, H // 2 - 30),
                      COL_DANGER, center=True)
            if self.hearts > 0:
                msg = f'还剩 {self.hearts} 颗心，这一关照原样再来'
            else:
                msg = '一颗心都不剩了……'
            draw_text(surf, f['mid'], msg, (W // 2, H // 2 + 30), COL_CREAM, center=True)
        elif self.state == 'level_clear':
            veil = pygame.Surface((W, H), pygame.SRCALPHA)
            veil.fill((42, 32, 20, 120))
            surf.blit(veil, (0, 0))
            panel = pygame.Rect(W // 2 - 330, 190, 660, 360)
            shadow = pygame.Surface((panel.w + 24, panel.h + 24), pygame.SRCALPHA)
            pygame.draw.rect(shadow, (90, 66, 40, 45), (12, 16, panel.w, panel.h), border_radius=30)
            surf.blit(shadow, (panel.x - 12, panel.y - 10))
            pygame.draw.rect(surf, COL_CREAM, panel, border_radius=30)
            pygame.draw.rect(surf, (226, 198, 160), panel, 2, border_radius=30)
            img = self.frog_clear
            surf.blit(img, (panel.x + 42, panel.y + panel.h - img.get_height() - 32))
            tx = panel.x + 292
            draw_text(surf, f['h1'], f'第 {self.level} 关 通关！', (tx, panel.y + 46), COL_INK)
            draw_text(surf, f['small'], '本关奖励', (tx, panel.y + 108), COL_INK_SOFT)
            draw_text(surf, f['score'], f'+{self.bonus}', (tx, panel.y + 130), COL_ACCENT)
            heart_msg = ('心心 +1（最多 5 颗）' if self.heart_gain
                         else '心心已满（最多 5 颗）')
            draw_text(surf, f['small'], heart_msg, (tx, panel.y + 188), COL_INK_SOFT)
            draw_text(surf, f['mid'], '点击进入下一关', (tx, panel.y + 244), COL_MINT_DARK)
            draw_text(surf, f['tiny'], f'总分 {self.score}', (tx, panel.y + 292), COL_INK_SOFT)
        elif self.state == 'game_over':
            veil = pygame.Surface((W, H), pygame.SRCALPHA)
            veil.fill((38, 28, 18, 165))
            surf.blit(veil, (0, 0))
            panel = pygame.Rect(W // 2 - 310, 196, 620, 350)
            pygame.draw.rect(surf, COL_CREAM, panel, border_radius=30)
            pygame.draw.rect(surf, (226, 198, 160), panel, 2, border_radius=30)
            img = self.frog_over
            fx = panel.x + 44
            fy = panel.y + panel.h - img.get_height() - 34
            shadow = pygame.Surface((img.get_width() + 34, 46), pygame.SRCALPHA)
            pygame.draw.ellipse(shadow, (198, 170, 134, 56),
                                (0, 8, shadow.get_width(), 30))
            surf.blit(shadow, (fx - 17, fy + img.get_height() - 30))
            surf.blit(img, (fx, fy))
            tx = panel.x + 300
            draw_text(surf, f['h1'], '奶蛙气鼓鼓！', (tx, panel.y + 48), COL_INK)
            draw_text(surf, f['small'], '本局得分', (tx, panel.y + 110), COL_INK_SOFT)
            draw_text(surf, f['score'], f'{self.score}', (tx, panel.y + 134), COL_ACCENT)
            if self.score > self.high_at_start:
                draw_text(surf, f['small'], '新纪录！', (tx, panel.y + 194), COL_ACCENT)
            else:
                draw_text(surf, f['small'], f'最高纪录 {self.highscore}',
                          (tx, panel.y + 194), COL_INK_SOFT)
            draw_text(surf, f['mid'], '点击回到标题', (tx, panel.y + 246), COL_MINT_DARK)
            draw_text(surf, f['tiny'], f'到达第 {self.level} 关', (tx, panel.y + 288), COL_INK_SOFT)

    def _render_cursor(self, surf):
        if not pygame.mouse.get_focused():
            return
        x, y = self.mouse
        pygame.draw.circle(surf, (255, 255, 255), (x, y), 9, 2)
        pygame.draw.circle(surf, (90, 66, 45), (x, y), 9, 1)
        pygame.draw.circle(surf, (255, 255, 255), (x, y), 2)

    def _render_title(self, surf):
        f = self.fonts
        veil = pygame.Surface((W, H), pygame.SRCALPHA)
        veil.fill((255, 249, 237, 110))
        surf.blit(veil, (0, 0))
        # mascot
        img = self.frog_title
        bob = math.sin(self.t * 1.4) * 6
        glow = pygame.Surface((img.get_width() + 90, img.get_height() + 90), pygame.SRCALPHA)
        pygame.draw.ellipse(glow, (255, 255, 255, 130),
                            (10, 40, glow.get_width() - 20, glow.get_height() - 60))
        surf.blit(glow, (72, 208 + bob))
        surf.blit(img, (74, 248 + bob))
        draw_text(surf, f['tiny'], '奶蛙 · 民间二创形象', (90, 622), COL_INK_SOFT)
        # wordmark
        draw_text(surf, f['title'], '奶蛙祖玛', (652, 150), COL_INK, center=True,
                  shadow=(255, 255, 255))
        draw_text(surf, f['mid'], '凑够同色奶珠，别让它们滚进咕噜洞', (652, 222),
                  COL_INK_SOFT, center=True)
        draw_text(surf, f['small'], f'最高纪录 {self.highscore}', (652, 260),
                  COL_ACCENT, center=True)
        # instructions
        rows = [
            '鼠标移动瞄准，左键 / 空格发射奶珠',
            '同色奶珠连成 3 颗以上就会消掉',
            '右键 / Q 换一颗 · P 暂停 · M 静音',
            '奶珠滚进咕噜洞会掉一颗心',
        ]
        y = 318
        for i, text in enumerate(rows):
            spr = self.small_sprites[i % len(self.small_sprites)]
            surf.blit(spr, (430, y - 3))
            draw_text(surf, f['small'], text, (462, y), COL_INK)
            y += 34
        # start button
        pulse = 1.0 + 0.025 * math.sin(self.t * 4)
        bw, bh = int(258 * pulse), int(64 * pulse)
        rect = pygame.Rect(652 - bw // 2, 520 - bh // 2, bw, bh)
        sh = pygame.Surface((bw + 14, bh + 16), pygame.SRCALPHA)
        pygame.draw.rect(sh, (120, 160, 130, 60), (5, 8, bw, bh), border_radius=bh // 2)
        surf.blit(sh, (rect.x - 5, rect.y - 3))
        pygame.draw.rect(surf, COL_MINT, rect, border_radius=bh // 2)
        pygame.draw.rect(surf, COL_MINT_DARK, rect, 2, border_radius=bh // 2)
        draw_text(surf, f['btn'], '点击开始', rect.center, COL_WHITE, center=True)
        draw_text(surf, f['tiny'], '空格也可以开始 · Esc 退出', (652, 576),
                  COL_INK_SOFT, center=True)
        # ball parade
        for i in range(len(BALL_COLORS)):
            x = 424 + i * 92
            y = 626 + math.sin(self.t * 2 + i * 0.9) * 6
            spr = self.small_sprites[i]
            surf.blit(spr, (x - 12, y - 12))
        draw_text(surf, f['tiny'], '粉丝二创，非官方 IP · 素材源自奶蛙表情包', (500, H - 18),
                  (190, 164, 132), center=True)


# --------------------------------------------------------------- save ----
def _save_path():
    return os.path.join(os.environ.get('APPDATA', os.path.expanduser('~')),
                        'NaivaZuma', 'highscore.json')


def load_highscore():
    try:
        with open(_save_path(), encoding='utf-8') as f:
            return int(json.load(f).get('high', 0))
    except Exception:
        return 0


def save_highscore(value):
    try:
        path = _save_path()
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, 'w', encoding='utf-8') as f:
            json.dump({'high': int(value)}, f, ensure_ascii=False)
    except Exception:
        pass


# --------------------------------------------------------------- modes ----
def _headless_init():
    os.environ.setdefault('SDL_VIDEODRIVER', 'dummy')
    os.environ.setdefault('SDL_AUDIODRIVER', 'dummy')
    pygame.mixer.pre_init(SR, -16, 1, 512)
    pygame.init()
    screen = pygame.display.set_mode((W, H))
    return screen


def autoplay_step(game, rng, cooldown):
    if game.state == 'title':
        game.begin_game()
        return 0
    if game.state == 'level_clear':
        if game.clear_t > 0.8:
            game.next_level()
        return 0
    if game.state == 'game_over':
        game.begin_game()
        return 0
    if game.state != 'playing':
        return 0
    cooldown -= 1
    if cooldown > 0:
        return cooldown
    visible = [b for b in game.chain if 2 <= b.s <= game.path.length - 2]
    if not visible:
        return 12

    def first_hit(tx, ty):
        """Index of the first chain ball a shot toward (tx, ty) would touch."""
        mx, my = game.muzzle_pos()
        vx, vy = tx - mx, ty - my
        ln = math.hypot(vx, vy)
        if ln < 1e-3:
            return None
        vx, vy = vx / ln, vy / ln
        best, best_t = None, 1e9
        for k, b in enumerate(game.chain):
            if b.s < 0 or b.s > game.path.length:
                continue
            bx, by = game.path.at(b.s)
            ex, ey = bx - mx, by - my
            t = ex * vx + ey * vy
            if t <= 0 or t >= best_t:
                continue
            if abs(ex * vy - ey * vx) <= BALL_R * 2 - 2:
                best_t, best = t, k
        return best

    target = None
    fallback = None
    # prefer joining a pair of the current colour, avoiding occluders;
    # work from the front of the chain so the head is kept off the hole
    for i in range(len(game.chain) - 2, -1, -1):
        a, b = game.chain[i], game.chain[i + 1]
        if a.color != game.current or b.color != game.current:
            continue
        if not (2 <= a.s <= game.path.length - 2):
            continue
        if b.s - a.s > SPACING * 1.25:
            continue
        pa, pb = game.path.at(a.s), game.path.at(b.s)
        mid = ((pa[0] + pb[0]) / 2, (pa[1] + pb[1]) / 2)
        h = first_hit(*mid)
        if h in (i, i + 1):
            target = mid
            break
        if fallback is None and h is not None and game.chain[h].color == game.current:
            fallback = mid
    if target is None:
        target = fallback
    if target is None:
        # otherwise aim at an unobstructed ball of the current colour
        for i in range(len(game.chain) - 1, -1, -1):
            b = game.chain[i]
            if b.color != game.current or not (2 <= b.s <= game.path.length - 2):
                continue
            pos = game.path.at(b.s)
            if first_hit(*pos) == i:
                target = pos
                break
    if target is not None:
        dx, dy = target[0] - SHOOTER[0], target[1] - SHOOTER[1]
        game.aim = math.atan2(dy, dx)
        if game.shot is None and game.shoot_cd <= 0:
            game.fire()
    elif game.shot is None:
        game.swap()
    return 12 + int(rng.random() * 12)


def selftest(frames):
    screen = _headless_init()
    fonts = make_fonts()
    sounds = SoundBank()
    game = Game(screen, sounds, fonts, 0)
    rng = random.Random(2024)
    cd = 0
    for i in range(frames):
        cd = autoplay_step(game, rng, cd)
        game.update(1 / 60)
    game.render()
    pygame.image.save(screen, res_path('selftest.png'))
    print(f'selftest: frames={frames} state={game.state} level={game.level} '
          f'score={game.score} balls={len(game.chain)} pops={game.stats["pops"]} '
          f'shots={game.stats["shots"]} hearts={game.hearts} '
          f'path={game.path.length:.0f}px')
    pygame.quit()
    return 0


def preview():
    screen = _headless_init()
    fonts = make_fonts()
    sounds = SoundBank()
    game = Game(screen, sounds, fonts, 3860)
    game.begin_game()
    game.level = 3
    game.score = 1420
    game.hearts = 3
    game.enter_level()
    rng = random.Random(7)
    cd = 0
    shot = False
    for i in range(3200):
        cd = autoplay_step(game, rng, cd)
        game.update(1 / 60)
        if i > 260 and game.state == 'playing' and game.effects and game.combo_show > 0 and not shot:
            game.render()
            pygame.image.save(screen, res_path('preview.png'))
            shot = True
            break
    if not shot:
        game.render()
        pygame.image.save(screen, res_path('preview.png'))
    print(f'preview: state={game.state} level={game.level} score={game.score} '
          f'balls={len(game.chain)} effects={len(game.effects)}')
    pygame.quit()
    return 0


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--selftest', type=int, default=0)
    parser.add_argument('--preview', action='store_true')
    args = parser.parse_args()
    if args.selftest:
        sys.exit(selftest(args.selftest))
    if args.preview:
        sys.exit(preview())

    pygame.mixer.pre_init(SR, -16, 1, 512)
    pygame.init()
    pygame.display.set_caption('奶蛙祖玛')
    try:
        pygame.display.set_icon(pygame.image.load(res_path('assets', 'icon.ico')))
    except Exception:
        pass
    screen = pygame.display.set_mode((W, H))
    pygame.mouse.set_visible(False)
    clock = pygame.time.Clock()

    sounds = SoundBank()
    fonts = make_fonts()
    game = Game(screen, sounds, fonts, load_highscore())
    running = True
    fullscreen = False

    while running:
        dt = min(clock.tick(60) / 1000.0, 1 / 30)
        for ev in pygame.event.get():
            if ev.type == pygame.QUIT:
                running = False
            elif ev.type == pygame.WINDOWFOCUSLOST:
                # don't let the chain creep into the hole while alt-tabbed
                if game.state == 'playing':
                    game.state = 'paused'
            elif ev.type == pygame.MOUSEMOTION:
                game.set_mouse(ev.pos)
            elif ev.type == pygame.MOUSEBUTTONDOWN:
                if ev.button == 1:
                    game.set_mouse(ev.pos)
                    game.handle_click()
                elif ev.button == 3:
                    game.swap()
            elif ev.type == pygame.KEYDOWN:
                if ev.key == pygame.K_ESCAPE:
                    if game.state == 'playing' or game.state == 'paused':
                        game.toggle_pause()
                    elif game.state == 'title':
                        running = False
                elif ev.key == pygame.K_p:
                    game.toggle_pause()
                elif ev.key == pygame.K_SPACE:
                    if game.state in ('title', 'level_clear', 'game_over'):
                        game.handle_click()
                    elif game.state == 'playing':
                        game.fire()
                elif ev.key == pygame.K_q:
                    game.swap()
                elif ev.key == pygame.K_r:
                    game.begin_game()
                elif ev.key == pygame.K_m:
                    sounds.muted = not sounds.muted
                    if not sounds.muted:
                        sounds.play('click', 0.8)
                elif ev.key == pygame.K_F11:
                    fullscreen = not fullscreen
                    flags = pygame.SCALED | (pygame.FULLSCREEN if fullscreen else 0)
                    screen = pygame.display.set_mode((W, H), flags)
                    game.screen = screen

        game.update(dt)
        game.render()
        pygame.display.flip()

    save_highscore(game.highscore)
    pygame.quit()


if __name__ == '__main__':
    main()
