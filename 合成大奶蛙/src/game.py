"""合成大奶蛙 — a Suika-style merge game with 奶蛙 characters.

Run:  python game.py
Self-test (offscreen, no window):  python game.py --selftest 900
"""
import os
import sys
import math
import json
import random
import argparse

import pygame

# ---------------------------------------------------------------- paths ----
def res_path(*parts):
    base = getattr(sys, '_MEIPASS', None)
    if base is None:
        base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    return os.path.join(base, *parts)


# --------------------------------------------------------------- config ----
W, H = 500, 780
PLAY_W = 420
LEFT = (W - PLAY_W) // 2
RIGHT = LEFT + PLAY_W
FLOOR = H - 26
TOP = 158                      # danger line
HUD_H = 100

GRAVITY = 1750.0
RESTITUTION = 0.10
WALL_RESTITUTION = 0.06
SUBSTEPS = 5
MERGE_SLOP = 1.5

RADII = [15, 21, 28, 36, 45, 56, 70, 84, 100]
MAX_TIER = len(RADII) - 1
SPAWN_TIERS = [0, 0, 0, 1, 1, 2, 3]
DROP_COOLDOWN = 0.42

COL_BG_TOP = (32, 26, 20)
COL_BG_BOT = (18, 15, 12)
COL_BOARD = (42, 35, 26)
COL_BOARD_EDGE = (92, 74, 48)
COL_TEXT = (248, 238, 214)
COL_MUTED = (162, 145, 116)
COL_ACCENT = (255, 198, 74)
COL_DANGER = (235, 92, 70)


def clamp(v, lo, hi):
    return lo if v < lo else hi if v > hi else v


class Ui:
    """Pre-rendered text sprites (see tools/make_ui.py).

    The game does not use SDL_ttf at run time; labels are baked PNGs and
    numbers are composed from per-digit sprites, which keeps the exe small.
    """

    def __init__(self):
        folder = res_path('assets', 'ui')
        self.img = {}
        for fn in os.listdir(folder):
            if fn.endswith('.png'):
                self.img[fn[:-4]] = pygame.image.load(
                    os.path.join(folder, fn)).convert_alpha()

    @staticmethod
    def row(*parts):
        """Lay sprites out left to right on a transparent surface."""
        parts = [p for p in parts if p is not None]
        w = sum(p.get_width() for p in parts)
        h = max((p.get_height() for p in parts), default=1)
        out = pygame.Surface((max(1, w), h), pygame.SRCALPHA)
        x = 0
        for p in parts:
            out.blit(p, (x, 0))
            x += p.get_width()
        return out

    def digits(self, group, value):
        return self.row(*(self.img[f'{group}_{ch}'] for ch in str(value)))

    def popup(self, text):
        # popup texts are always "+<score>"
        return self.row(self.img['plus'], self.digits('popup', text[1:]))


class Ball:
    def __init__(self, tier, x, y, img):
        self.tier = tier
        self.r = RADII[tier]
        self.x = float(x)
        self.y = float(y)
        self.vx = 0.0
        self.vy = 0.0
        self.angle = 0.0
        self.angvel = 0.0
        self.img = img
        self.alive = True
        self.spawn_t = 0.0


class Effect:
    __slots__ = ('x', 'y', 't', 'life', 'r0', 'r1', 'color')

    def __init__(self, x, y, life, r0, r1, color):
        self.x, self.y = x, y
        self.t = 0.0
        self.life = life
        self.r0, self.r1 = r0, r1
        self.color = color


class Game:
    def __init__(self, screen, sounds, ui, highscore=0):
        self.screen = screen
        self.sounds = sounds
        self.ui = ui
        self.highscore = highscore
        self.images = [
            pygame.image.load(res_path('assets', f't{i}.png')).convert_alpha()
            for i in range(len(RADII))
        ]
        self.scaled = []
        for i, im in enumerate(self.images):
            d = int(RADII[i] * 2)
            ratio = d / max(im.get_width(), im.get_height())
            size = (max(1, int(im.get_width() * ratio)), max(1, int(im.get_height() * ratio)))
            spr = pygame.transform.smoothscale(im, size)
            # soften the cut-out edges a touch so the sprites read as round
            spr = pygame.transform.gaussian_blur(spr, 1)
            self.scaled.append(spr)

        self.bg = self._make_bg()
        self.reset()

    # ------------------------------------------------------------ setup ----
    def _make_bg(self):
        surf = pygame.Surface((W, H)).convert()
        for y in range(H):
            k = y / (H - 1)
            c = tuple(int(COL_BG_TOP[i] + (COL_BG_BOT[i] - COL_BG_TOP[i]) * k) for i in range(3))
            pygame.draw.line(surf, c, (0, y), (W, y))
        # soft glow behind the board
        glow = pygame.Surface((PLAY_W + 120, H), pygame.SRCALPHA)
        for i in range(24):
            a = int(26 * (1 - i / 24))
            r = pygame.Rect(i * 3, i * 2, glow.get_width() - i * 6, glow.get_height() - i * 4)
            pygame.draw.rect(glow, (255, 186, 60, a), r, border_radius=26)
        surf.blit(glow, (LEFT - 60, -20))
        # faint 奶蛙 watermark behind the play area
        mark = self.images[MAX_TIER].copy()
        h = 430
        w = int(mark.get_width() * h / mark.get_height())
        mark = pygame.transform.smoothscale(mark, (w, h))
        mark.set_alpha(16)
        surf.blit(mark, ((W - w) // 2, (H - h) // 2 + 30))
        return surf

    def reset(self):
        self.balls = []
        self.effects = []
        self.popups = []
        self.score = 0
        self.merges = 0
        self.cooldown = 0.0
        self.game_over = False
        self.next_tier = random.choice(SPAWN_TIERS)
        self.hold_tier = random.choice(SPAWN_TIERS)
        self.aim_x = W / 2
        self.shake = 0.0
        self.time = 0.0
        self.merge_chan = None

    # ------------------------------------------------------------ input ----
    def drop(self):
        if self.game_over or self.cooldown > 0:
            return
        tier = self.hold_tier
        r = RADII[tier]
        x = clamp(self.aim_x, LEFT + r + 1, RIGHT - r - 1)
        b = Ball(tier, x, HUD_H + 30, self.scaled[tier])
        b.vy = 60
        self.balls.append(b)
        self.hold_tier = self.next_tier
        self.next_tier = random.choice(SPAWN_TIERS)
        self.cooldown = DROP_COOLDOWN

    def _play(self, key, vol=1.0):
        s = self.sounds.get(key)
        if s:
            s.set_volume(vol)
            s.play()

    def _play_merge(self, vol=1.0):
        # merges share one channel: a newer merge takes over, so the clip
        # restarts instead of stacking on top of itself during cascades
        s = self.sounds.get('merge')
        if not s:
            return
        if self.merge_chan is None:
            self.merge_chan = pygame.mixer.Channel(0)
        s.set_volume(vol)
        self.merge_chan.play(s)

    # ---------------------------------------------------------- physics ----
    def update(self, dt):
        if self.game_over:
            for e in self.effects:
                e.t += dt
            self.effects = [e for e in self.effects if e.t < e.life]
            self.shake = max(0.0, self.shake - dt * 3)
            return

        self.time += dt
        self.cooldown = max(0.0, self.cooldown - dt)
        self.shake = max(0.0, self.shake - dt * 3)
        for b in self.balls:
            b.spawn_t += dt

        sub = dt / SUBSTEPS
        for _ in range(SUBSTEPS):
            self._step(sub)

        self.balls = [b for b in self.balls if b.alive]

        # effects / popups
        for e in self.effects:
            e.t += dt
        self.effects = [e for e in self.effects if e.t < e.life]
        for p in self.popups:
            p[2] += dt
        self.popups = [p for p in self.popups if p[2] < 0.8]

        # any ball that has finished its drop and pokes above the line ends the run
        for b in self.balls:
            if b.spawn_t >= 0.5 and b.y - b.r < TOP:
                self._game_over()
                break

    def _step(self, dt):
        for b in self.balls:
            b.vy += GRAVITY * dt
            b.x += b.vx * dt
            b.y += b.vy * dt
            b.angle = clamp(b.angle + b.angvel * dt, -18, 18)
            b.angvel *= 0.985

            if b.x - b.r < LEFT:
                b.x = LEFT + b.r
                if b.vx < 0:
                    b.vx = -b.vx * WALL_RESTITUTION
                b.angvel += b.vy * 0.0015
            elif b.x + b.r > RIGHT:
                b.x = RIGHT - b.r
                if b.vx > 0:
                    b.vx = -b.vx * WALL_RESTITUTION
                b.angvel -= b.vy * 0.0015

            if b.y + b.r > FLOOR:
                b.y = FLOOR - b.r
                if b.vy > 0:
                    impact = b.vy
                    b.vy = -b.vy * RESTITUTION
                    if impact > 260:
                        b.angvel += random.uniform(-0.8, 0.8)
                b.vx *= 0.985

        # pairwise collisions + merges
        n = len(self.balls)
        i = 0
        while i < n:
            a = self.balls[i]
            if not a.alive:
                i += 1
                continue
            j = i + 1
            while j < n:
                b = self.balls[j]
                if not b.alive:
                    j += 1
                    continue
                dx = b.x - a.x
                dy = b.y - a.y
                d2 = dx * dx + dy * dy
                min_d = a.r + b.r
                if d2 >= min_d * min_d:
                    j += 1
                    continue
                d = math.sqrt(d2) if d2 > 1e-9 else 0.01
                nx, ny = dx / d, dy / d

                if a.tier == b.tier and a.tier < MAX_TIER and d <= min_d + MERGE_SLOP:
                    self._merge(a, b)
                    j += 1
                    continue

                overlap = min_d - d
                ma = a.r * a.r
                mb = b.r * b.r
                total = ma + mb
                corr = overlap * 0.8
                a.x -= nx * corr * (mb / total)
                a.y -= ny * corr * (mb / total)
                b.x += nx * corr * (ma / total)
                b.y += ny * corr * (ma / total)

                rvx = b.vx - a.vx
                rvy = b.vy - a.vy
                vn = rvx * nx + rvy * ny
                if vn < 0:
                    jimp = -(1 + RESTITUTION) * vn / (1 / ma + 1 / mb)
                    a.vx -= jimp * nx / ma
                    a.vy -= jimp * ny / ma
                    b.vx += jimp * nx / mb
                    b.vy += jimp * ny / mb
                    # a little spin from the tangent
                    tx, ty = -ny, nx
                    vt = rvx * tx + rvy * ty
                    a.angvel -= vt * 0.004
                    b.angvel += vt * 0.004
                j += 1
            i += 1

    def _merge(self, a, b):
        a.alive = False
        b.alive = False
        tier = a.tier + 1
        x = (a.x * a.r * a.r + b.x * b.r * b.r) / (a.r * a.r + b.r * b.r)
        y = (a.y * a.r * a.r + b.y * b.r * b.r) / (a.r * a.r + b.r * b.r)
        nb = Ball(tier, x, y, self.scaled[tier])
        nb.vx = (a.vx + b.vx) * 0.45
        nb.vy = (a.vy + b.vy) * 0.45 - 40
        nb.angvel = random.uniform(-3.0, 3.0)
        self.balls.append(nb)

        self.merges += 1
        gained = (a.tier + 1) * 10
        self.score += gained
        self.highscore = max(self.highscore, self.score)
        self.popups.append([x, y, 0.0, f'+{gained}'])
        for _ in range(10):
            ang = random.uniform(0, math.tau)
            spd = random.uniform(40, 190)
            self.effects.append(Effect(x + math.cos(ang) * 10, y + math.sin(ang) * 10,
                                       0.40, 3, 0, COL_ACCENT if tier % 2 else (255, 232, 150)))
        self.effects.append(Effect(x, y, 0.38, RADII[a.tier] * 0.8, RADII[tier] * 1.25,
                                   (255, 214, 120)))
        self.shake = min(1.0, self.shake + 0.18 + 0.05 * tier)
        self._play_merge(min(1.0, 0.62 + 0.05 * tier))

        # golden flash for the final tier
        if tier == MAX_TIER:
            self.score += 200
            self.popups.append([x, y, 0.0, '+200'])

    def _game_over(self):
        if self.game_over:
            return
        self.game_over = True
        self._play('over', 0.9)
        save_highscore(self.highscore)

    # ----------------------------------------------------------- render ----
    def render(self, surface=None):
        surf = surface or self.screen
        surf.blit(self.bg, (0, 0))

        ox = oy = 0
        if self.shake > 0:
            ox = int(random.uniform(-1, 1) * 4 * self.shake)
            oy = int(random.uniform(-1, 1) * 4 * self.shake)

        # board
        board = pygame.Rect(LEFT, HUD_H + 4, PLAY_W, FLOOR - HUD_H - 4)
        pygame.draw.rect(surf, COL_BOARD, board.move(ox, oy), border_radius=22)
        pygame.draw.rect(surf, COL_BOARD_EDGE, board.move(ox, oy), 2, border_radius=22)

        # danger line: crossing it is an instant loss
        col = COL_DANGER
        x = LEFT + 12
        while x < RIGHT - 12:
            pygame.draw.line(surf, col, (x + ox, TOP + oy), (x + 9 + ox, TOP + oy), 2)
            x += 17

        # drop guide
        if not self.game_over:
            gx = int(clamp(self.aim_x, LEFT + 10, RIGHT - 10)) + ox
            guide = pygame.Surface((2, FLOOR - HUD_H), pygame.SRCALPHA)
            for y in range(0, guide.get_height(), 14):
                pygame.draw.line(guide, (255, 220, 150, 55), (0, y), (0, y + 6), 2)
            surf.blit(guide, (gx, HUD_H + oy))
            preview = self.scaled[self.hold_tier]
            ghost = preview.copy()
            ghost.set_alpha(120)
            surf.blit(ghost, (gx - preview.get_width() // 2, HUD_H + 8 + oy))

        # balls
        for b in self.balls:
            im = b.img
            if abs(b.angle) > 0.4:
                im = pygame.transform.rotozoom(im, -b.angle, 1.0)
            # squash on fast impact gives a little life
            surf.blit(im, (int(b.x - im.get_width() / 2) + ox,
                           int(b.y - im.get_height() / 2) + oy))

        # effects
        for e in self.effects:
            k = e.t / e.life
            r = max(1, int(e.r0 + (e.r1 - e.r0) * k))
            alpha = int(200 * (1 - k))
            ring = pygame.Surface((r * 2 + 2, r * 2 + 2), pygame.SRCALPHA)
            pygame.draw.circle(ring, (*e.color, alpha), (r + 1, r + 1), r, 2)
            surf.blit(ring, (e.x - r, e.y - r))

        # score popups
        for px, py, t, text in self.popups:
            k = t / 0.8
            img = self.ui.popup(text)
            img.set_alpha(int(255 * (1 - k)))
            surf.blit(img, (px - img.get_width() / 2, py - 20 - 46 * k))

        self._render_hud(surf)
        if self.game_over:
            self._render_over(surf)

    def _render_hud(self, surf):
        ui = self.ui
        surf.blit(ui.img['title'], (LEFT + 2, 10))

        score_txt = ui.digits('score', self.score)
        surf.blit(ui.img['label_score'], (LEFT + 2, 50))
        surf.blit(score_txt, (LEFT + 38, 42))

        hs = ui.row(ui.img['hs_prefix'], ui.digits('small', self.highscore))
        surf.blit(hs, (LEFT + 2, 74))

        # next preview
        nx = RIGHT - 64
        surf.blit(ui.img['label_next'], (nx - 4, 10))
        pygame.draw.circle(surf, (30, 25, 19), (nx + 26, 62), 34)
        pygame.draw.circle(surf, COL_BOARD_EDGE, (nx + 26, 62), 34, 2)
        preview = self.scaled[self.next_tier]
        preview = pygame.transform.smoothscale(
            preview, (min(preview.get_width(), 58), min(preview.get_height(), 58)))
        surf.blit(preview, (nx + 26 - preview.get_width() // 2, 62 - preview.get_height() // 2))

        surf.blit(ui.img['hint'], (LEFT + 2, FLOOR + 2))

    def _render_over(self, surf):
        veil = pygame.Surface((W, H), pygame.SRCALPHA)
        veil.fill((10, 8, 6, 170))
        surf.blit(veil, (0, 0))
        ui = self.ui
        t1 = ui.img['over_title']
        t2 = ui.row(ui.img['score_prefix'], ui.digits('score', self.score))
        t3 = ui.row(ui.img['record_prefix'], ui.digits('small', self.highscore),
                    ui.img['record_suffix'])
        surf.blit(t1, (W // 2 - t1.get_width() // 2, H // 2 - 92))
        surf.blit(t2, (W // 2 - t2.get_width() // 2, H // 2 - 34))
        surf.blit(t3, (W // 2 - t3.get_width() // 2, H // 2 + 14))


# --------------------------------------------------------------- shell ----
def load_highscore():
    path = os.path.join(os.environ.get('APPDATA', os.path.expanduser('~')),
                        'NaivaMerge', 'highscore.json')
    try:
        with open(path, encoding='utf-8') as f:
            return int(json.load(f).get('high', 0))
    except Exception:
        return 0


def save_highscore(value):
    path = os.path.join(os.environ.get('APPDATA', os.path.expanduser('~')),
                        'NaivaMerge', 'highscore.json')
    try:
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, 'w', encoding='utf-8') as f:
            json.dump({'high': int(value)}, f, ensure_ascii=False)
    except Exception:
        pass


def load_sounds():
    names = {'merge': 'merge.wav', 'over': 'over.wav'}
    out = {}
    for key, fn in names.items():
        try:
            out[key] = pygame.mixer.Sound(res_path('assets', fn))
        except Exception:
            out[key] = None
    return out


def selftest(frames):
    os.environ.setdefault('SDL_VIDEODRIVER', 'dummy')
    os.environ.setdefault('SDL_AUDIODRIVER', 'dummy')
    pygame.init()
    screen = pygame.display.set_mode((W, H))
    game = Game(screen, load_sounds(), Ui())
    rng = random.Random(1234)
    for i in range(frames):
        if i % 24 == 0 and not game.game_over:
            game.aim_x = rng.uniform(LEFT + 30, RIGHT - 30)
            game.drop()
        game.update(1 / 60)
    game.render()
    pygame.image.save(screen, res_path('preview.png'))
    print(f'selftest: frames={frames} balls={len(game.balls)} merges={game.merges} '
          f'score={game.score} over={game.game_over}')
    pygame.quit()
    return 0


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--selftest', type=int, default=0)
    args = parser.parse_args()
    if args.selftest:
        sys.exit(selftest(args.selftest))

    pygame.mixer.pre_init(22050, -16, 1, 512)
    pygame.init()
    pygame.display.set_caption('合成大奶蛙')
    try:
        pygame.display.set_icon(pygame.image.load(res_path('assets', 'icon.ico')))
    except Exception:
        pass
    screen = pygame.display.set_mode((W, H))
    clock = pygame.time.Clock()

    sounds = load_sounds()
    ui = Ui()
    hs = load_highscore()
    game = Game(screen, sounds, ui, hs)

    running = True
    while running:
        dt = min(clock.tick(60) / 1000.0, 1 / 30)
        for ev in pygame.event.get():
            if ev.type == pygame.QUIT:
                running = False
            elif ev.type == pygame.MOUSEMOTION:
                game.aim_x = ev.pos[0]
            elif ev.type == pygame.MOUSEBUTTONDOWN and ev.button == 1:
                if game.game_over:
                    game.reset()
                else:
                    game.aim_x = ev.pos[0]
                    game.drop()
            elif ev.type == pygame.KEYDOWN:
                if ev.key == pygame.K_ESCAPE:
                    running = False
                elif ev.key == pygame.K_r:
                    game.reset()
                elif ev.key == pygame.K_SPACE and not game.game_over:
                    game.drop()

        game.update(dt)
        game.render()
        pygame.display.flip()

    save_highscore(game.highscore)
    pygame.quit()


if __name__ == '__main__':
    main()
