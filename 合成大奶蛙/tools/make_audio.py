"""Build the game's sound effects from one source audio clip.

Usage:
    python tools/make_audio.py "D:\\path\\to\\clip.mp3"

Writes merge.wav (the 1.0-3.0 s part of the clip, natural speed, mono 22.05 kHz)
and over.wav into ../assets. pygame (SDL_mixer) is used to decode the source, so
mp3, wav and ogg all work.
"""
import os
import sys
import wave

os.environ.setdefault('SDL_AUDIODRIVER', 'dummy')
os.environ.setdefault('SDL_VIDEODRIVER', 'dummy')

import numpy as np  # noqa: E402
import pygame  # noqa: E402

SR = 22050                     # mono, small enough for sound effects
ASSETS = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets')

MERGE_CLIP = (1.00, 2.00)     # (start second, length second): the 1-3 s part, played as-is
OVER_CLIP = (8.05, 1.10)      # slowed down a little for the game-over sound


def load_mono(path):
    pygame.mixer.init(SR, -16, 1, 512)
    snd = pygame.mixer.Sound(path)
    a = pygame.sndarray.samples(snd).astype(np.float32) / 32768.0
    if a.ndim == 2:
        a = a.mean(axis=1)
    return a


def take(a, start, length, target_rms=0.11, fade=0.01):
    i0 = int(start * SR)
    i1 = min(len(a), i0 + int(length * SR))
    seg = a[i0:i1].copy()
    peak = float(np.abs(seg).max())
    rms = float(np.sqrt((seg ** 2).mean()))
    if peak > 1e-5 and rms > 1e-5:
        seg *= min(0.93 / peak, target_rms / rms)
    seg = np.clip(seg, -0.98, 0.98)
    n = max(1, int(fade * SR))
    ramp = np.linspace(0.0, 1.0, n, dtype=np.float32)
    seg[:n] *= ramp
    seg[-n:] *= ramp[::-1]
    return seg


def resample(seg, factor):
    """factor > 1 makes the clip longer and lower, < 1 shorter and higher."""
    idx = np.arange(0.0, len(seg) - 1.0, 1.0 / factor)
    return np.interp(idx, np.arange(len(seg)), seg).astype(np.float32)


def save(path, seg):
    x = (np.clip(seg, -1.0, 1.0) * 32767).astype('<i2')
    with wave.open(path, 'wb') as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(x.tobytes())
    print(f'{os.path.basename(path):12s} {len(x) / SR:.2f}s')


def main(src):
    a = load_mono(src)
    os.makedirs(ASSETS, exist_ok=True)
    for fn in os.listdir(ASSETS):
        if fn.startswith('merge') or fn == 'drop.wav':
            os.remove(os.path.join(ASSETS, fn))
    save(os.path.join(ASSETS, 'merge.wav'), take(a, *MERGE_CLIP, target_rms=0.11, fade=0.02))
    over = resample(take(a, *OVER_CLIP, target_rms=0.13, fade=0.05), 1.18)
    save(os.path.join(ASSETS, 'over.wav'), over)
    pygame.quit()


if __name__ == '__main__':
    if len(sys.argv) < 2:
        raise SystemExit('usage: python tools/make_audio.py <audio file>')
    main(sys.argv[1])
