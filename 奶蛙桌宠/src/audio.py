"""Synthesised pet sounds — no audio files, the same trick as 奶蛙祖玛.

pygame.mixer does the playback; every sample is built at start-up by _synth.
"""
import math
import random
from array import array

import pygame

SR = 44100


def clamp(v, lo, hi):
    return lo if v < lo else hi if v > hi else v


# --------------------------------------------------------------- sounds ----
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


RASPY = ((1, 1), (2, 0.6), (3, 0.35), (5, 0.12))       # a throaty 呱 rather than a beep


class SoundBank:
    def __init__(self):
        self.ok = pygame.mixer.get_init() is not None
        self.muted = False
        self.volume = 0.55
        self.sounds = {}
        if not self.ok:
            return
        try:
            self.sounds['croak'] = _sound(_concat([
                _synth(0.16, 240, 150, 0.55, RASPY, 1.4, 0.12, 3),
                _synth(0.2, 220, 140, 0.6, RASPY, 1.7, 0.1, 4)], 0.03))
            self.sounds['croak_q'] = _sound(_synth(0.2, 220, 330, 0.5, RASPY, 1.5, 0.1, 5))
            self.sounds['croak_angry'] = _sound(_concat([
                _synth(0.14, 190, 130, 0.6, RASPY, 1.3, 0.14, 6),
                _synth(0.14, 190, 130, 0.6, RASPY, 1.3, 0.14, 7)], 0.02))
            self.sounds['boing'] = _sound(_synth(0.14, 170, 520, 0.4, ((1, 1), (2, 0.3)), 2.0, 0.02, 8))
            self.sounds['land'] = _sound(_synth(0.09, 150, 70, 0.5, ((1, 1), (2, 0.3)), 1.6, 0.03, 9))
            self.sounds['snap'] = _sound(_synth(0.05, 900, 480, 0.35, ((1, 1), (2, 0.2)), 2.0, 0.04, 10))
            self.sounds['gulp'] = _sound(_synth(0.15, 420, 150, 0.45, ((1, 1), (2, 0.35)), 1.4, 0.02, 11))
            self.sounds['happy'] = _sound(_concat([
                _synth(0.1, 523, None, 0.3, ((1, 1), (2, 0.15))),
                _synth(0.1, 659, None, 0.3, ((1, 1), (2, 0.15))),
                _synth(0.22, 784, 1047, 0.34, ((1, 1), (2, 0.2))),
            ], 0.02))
            self.sounds['huff'] = _sound(_synth(0.22, 180, 110, 0.5, ((1, 1), (2, 0.4)), 1.1, 0.3, 12))
            self.sounds['pat'] = _sound(_concat([
                _synth(0.06, 620, 700, 0.25), _synth(0.08, 880, 940, 0.25)]))
            self.sounds['wake'] = _sound(_synth(0.12, 300, 620, 0.4, ((1, 1), (2, 0.2)), 2.0, 0.0, 13))
            self.sounds['sleep'] = _sound(_synth(0.4, 200, 90, 0.25, ((1, 1), (2, 0.2)), 1.6, 0.02, 14))
        except Exception:
            self.ok = False

    def play(self, key, vol=1.0):
        if not self.ok or self.muted:
            return
        s = self.sounds.get(key)
        if s:
            s.set_volume(clamp(self.volume * vol, 0, 1))
            s.play()


def start():
    """Bring up the mixer only; no SDL window, Qt owns the screen."""
    try:
        pygame.mixer.pre_init(SR, -16, 1, 512)
        pygame.mixer.init()
    except Exception:
        pass
    return SoundBank()
