"""Render the UI screenshots (headless) for review / the README.

    python tools/make_shots.py

Writes shot_title.png, shot_ready.png, shot_play.png, shot_pause.png,
shot_clear.png and shot_over.png in the project root.
"""
import os
import sys
import math
import random

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'src'))

import game as g  # noqa: E402


def headless():
    screen = g._headless_init()
    fonts = g.make_fonts()
    sounds = g.SoundBank()
    return screen, fonts, sounds


def new_game(screen, fonts, sounds):
    return g.Game(screen, sounds, fonts, 3860)


def setup_play(gm):
    gm.begin_game()
    gm.level = 3
    gm.score = 1420
    gm.hearts = 3
    gm.enter_level()
    rng = random.Random(7)
    cd = 0
    for i in range(3200):
        cd = g.autoplay_step(gm, rng, cd)
        gm.update(1 / 60)
        if i > 260 and gm.state == 'playing' and gm.effects and gm.combo_show > 0 and gm.shot is None:
            break
    return gm


def save(screen, name):
    import pygame
    path = os.path.join(ROOT, name)
    pygame.image.save(screen, path)
    print('wrote', os.path.basename(path))


def main():
    screen, fonts, sounds = headless()

    # title
    gm = new_game(screen, fonts, sounds)
    gm.render()
    save(screen, 'shot_title.png')

    # ready (1.2s left on the countdown)
    gm = new_game(screen, fonts, sounds)
    gm.begin_game()
    for _ in range(60):
        gm.update(1 / 60)
    gm.render()
    save(screen, 'shot_ready.png')

    # play
    gm = new_game(screen, fonts, sounds)
    setup_play(gm)
    gm.render()
    save(screen, 'shot_play.png')

    # pause
    gm = new_game(screen, fonts, sounds)
    setup_play(gm)
    gm.state = 'paused'
    gm.render()
    save(screen, 'shot_pause.png')

    # level clear
    gm = new_game(screen, fonts, sounds)
    setup_play(gm)
    gm.level_cleared()
    for _ in range(40):
        gm.update(1 / 60)
    gm.render()
    save(screen, 'shot_clear.png')

    # game over
    gm = new_game(screen, fonts, sounds)
    setup_play(gm)
    gm.hearts = 0
    gm.state = 'life_lost'
    gm.life_t = 0.01
    for _ in range(30):
        gm.update(1 / 60)
    gm.render()
    save(screen, 'shot_over.png')

    import pygame
    pygame.quit()


if __name__ == '__main__':
    main()
