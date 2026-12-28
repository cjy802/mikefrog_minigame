"""Final 奶蛙 cutout pipeline.

For each emote we run two segmenters:
  * MediaPipe selfie segmenter - good silhouettes even on photo backgrounds
    and white fur, but it fades out over pale areas.
  * A colour-key / background-distance segmenter - exact on flat backgrounds,
    but can leave background patches on busy photos.
The two are merged: MediaPipe supplies the silhouette, colour-key components
that agree with it fill in the pale regions.
"""
import os
import sys
import cv2
import numpy as np
from PIL import Image
import mediapipe as mp
from mediapipe.tasks import python as mpp
from mediapipe.tasks.python import vision

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cutout2 import initial_masks  # noqa: E402

MODEL = os.environ.get(
    'NAIWA_MODEL',
    os.path.join(os.environ.get('LOCALAPPDATA', os.path.expanduser('~')),
                 'Temp', 'naiwa_models', 'selfie_segmenter.tflite'))
EXCLUDE = {'奶蛙-红晕托颌.png'}
MP_ONLY = {'奶蛙-微愠.png'}  # busy fabric background: model mask alone is cleanest
MODEL_URL = ('https://storage.googleapis.com/mediapipe-models/image_segmenter/'
             'selfie_segmenter/float16/latest/selfie_segmenter.tflite')


def ensure_model():
    if not os.path.exists(MODEL):
        os.makedirs(os.path.dirname(MODEL), exist_ok=True)
        import urllib.request
        urllib.request.urlretrieve(MODEL_URL, MODEL)


def load_rgb(path):
    img = Image.open(path)
    if getattr(img, 'is_animated', False):
        img.seek(0)
    return np.array(img.convert('RGB'))


def mp_alpha(seg, rgb):
    res = seg.segment(mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb))
    c = res.confidence_masks[0].numpy_view().squeeze()
    return cv2.resize(c, (rgb.shape[1], rgb.shape[0]), interpolation=cv2.INTER_LINEAR)


def colour_alpha(rgb):
    _, fg, dist, _ = initial_masks(rgb[:, :, ::-1])
    fgu = fg.astype(np.uint8)
    ramp = np.clip((dist - 6.0) / 10.0, 0, 1).astype(np.float32)
    a = fgu.astype(np.float32)
    edge = (fgu - cv2.erode(fgu, np.ones((3, 3), np.uint8))) > 0
    a[edge] = np.maximum(ramp[edge], 0.55)
    a = cv2.GaussianBlur(a, (3, 3), 0.6)
    a[~fg] = 0
    return a


def combine(rgb, a_mp):
    m = np.clip((a_mp - 0.30) / 0.40, 0, 1)
    c = colour_alpha(rgb)
    mb = (m > 0.5).astype(np.uint8)
    md = cv2.dilate(mb, np.ones((5, 5), np.uint8)) > 0
    n, lab, st, _ = cv2.connectedComponentsWithStats((c > 0.5).astype(np.uint8))
    keep = np.zeros_like(mb)
    for i in range(1, n):
        area = st[i, cv2.CC_STAT_AREA]
        if area < 20:
            continue
        if ((lab == i) & md).sum() >= 0.15 * area:
            keep |= (lab == i).astype(np.uint8)
    out = np.maximum(m, c * keep)
    return cv2.GaussianBlur(out, (3, 3), 0.7)


def despill(rgb, alpha):
    """Remove green-screen fringe left on semi-transparent edges."""
    out = rgb.astype(np.int16).copy()
    r, g, b = out[:, :, 0], out[:, :, 1], out[:, :, 2]
    lim = np.maximum(r, b)
    bad = (g - lim > 8) & (alpha > 0.02)
    g[bad] = lim[bad]
    return np.clip(out, 0, 255).astype(np.uint8)


def crop_rgba(rgb, alpha):
    ys, xs = np.where(alpha > 0.05)
    if len(xs) == 0:
        return np.dstack([rgb, (alpha * 255).astype(np.uint8)])
    h, w = alpha.shape
    x0, x1 = xs.min(), xs.max() + 1
    y0, y1 = ys.min(), ys.max() + 1
    pad = max(4, int(0.02 * max(x1 - x0, y1 - y0)))
    x0, y0 = max(0, x0 - pad), max(0, y0 - pad)
    x1, y1 = min(w, x1 + pad), min(h, y1 + pad)
    return np.dstack([rgb[y0:y1, x0:x1], (alpha[y0:y1, x0:x1] * 255).astype(np.uint8)])


def main(src, dst):
    os.makedirs(dst, exist_ok=True)
    ensure_model()
    seg = vision.ImageSegmenter.create_from_options(vision.ImageSegmenterOptions(
        base_options=mpp.BaseOptions(model_asset_path=MODEL),
        output_confidence_masks=True))

    for name in sorted(os.listdir(src)):
        if not name.lower().endswith(('.png', '.jpg', '.jpeg', '.gif', '.webp')):
            continue
        rgb = load_rgb(os.path.join(src, name))
        a_mp = mp_alpha(seg, rgb)
        area = float((a_mp > 0.5).mean())
        usable = name not in EXCLUDE and a_mp.max() > 0.8 and 0.02 < area < 0.95

        if name in MP_ONLY:
            alpha = np.clip((a_mp - 0.30) / 0.40, 0, 1)
            m = (alpha > 0.5).astype(np.uint8) * 255
            m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
            alpha = cv2.GaussianBlur(m.astype(np.float32) / 255, (3, 3), 0.7)
            method = 'mp'
        elif usable:
            alpha = combine(rgb, a_mp)
            method = 'mp+colour'
        else:
            alpha = colour_alpha(rgb)
            method = 'colour'

        rgb = despill(rgb, alpha)
        rgba = crop_rgba(rgb, alpha)
        out = os.path.join(dst, os.path.splitext(name)[0] + '.png')
        Image.fromarray(rgba).save(out)
        print(f'{method:10s} {name} -> {rgba.shape[1]}x{rgba.shape[0]}')


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
