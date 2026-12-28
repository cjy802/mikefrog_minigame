"""Bake one layered puppet from a GLM-image illustration.

    python tools/build_puppet.py                                 # the standing pose -> assets/pet
    python tools/build_puppet.py assets/src/pose_cheer.jpg assets/pet/cheer

Writes base.png, eye_l.png, eye_r.png and puppet.json into the output folder
(the standing pose gets pup_l.png and pup_r.png as well).  The base is the
character with its eyes and mouth painted out and the eyes are separate discs,
so the pet can blink, follow the mouse and change expression at run time.
Extra poses are scaled to the standing pose's iris so they stay in proportion.
"""
import argparse
import json
import math
import os

import cv2
import numpy as np
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STAND = os.path.join(ROOT, 'assets', 'pet')
SOURCE = os.path.join(ROOT, 'assets', 'src', 'cand_b.jpg')

OUT_H = 560                     # baked height of the standing base sprite, in pixels
WATERMARK = (0.74, 0.90)        # the generator stamps its mark in this corner (x, y as a share)
IRIS_H = (27, 37)               # sage-green iris, OpenCV hue
IRIS_S = (20, 90)               # ... much greyer than the yellow body
DARK = 150                      # the eye ring, on OpenCV's 0..255 value scale
PUPIL_V = 110                   # the pupil, same scale
PAD = 6


def largest_component(mask):
    n, labels, stats, _ = cv2.connectedComponentsWithStats(mask.astype(np.uint8), 8)
    return labels == 1 + int(np.argmax(stats[1:, cv2.CC_STAT_AREA]))


def fill_holes(mask):
    """Close every region the image border cannot reach."""
    flood = (mask == 0).astype(np.uint8)
    cv2.floodFill(flood, None, (0, 0), 2)
    return mask | (flood == 1)


def cut_out(rgb):
    """Alpha mask of a character drawn with a closed outline on a pale background."""
    mn, mx = rgb.min(axis=2), rgb.max(axis=2)
    fg = largest_component(~((mn > 222) & (mx - mn < 26)))
    fg = fill_holes(fg)
    fg = cv2.erode(fg.astype(np.uint8), np.ones((3, 3), np.uint8)) > 0     # drop the pale fringe
    return fg


def _ring_loops(ring):
    """Closed, eye-sized loops in a mask, biggest first."""
    n, labels, stats, _ = cv2.connectedComponentsWithStats(ring, 8)
    loops = []
    for lab in range(1, n):
        comp = labels == lab
        x, y, bw, bh, area = [int(v) for v in stats[lab]]
        enclosed = int((fill_holes(comp) & ~comp).sum())
        if enclosed < 0.35 * bw * bh or bw < 40 or bh < 40 or not 0.5 <= bw / bh <= 2.0:
            continue                                    # not a closed loop the size of an eye
        loops.append((enclosed, comp))
    loops.sort(key=lambda c: -c[0])
    return loops


def _from_ring(comp):
    """An eye from its ring: the outer contour is the ring's edge, the biggest hole is the iris."""
    contours, hier = cv2.findContours(comp.astype(np.uint8), cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE)
    hier = hier[0]
    outer = max(range(len(contours)), key=lambda i: cv2.contourArea(contours[i]))
    holes = [i for i in range(len(contours)) if hier[i][3] == outer]
    if not holes:
        return None
    hole = max(holes, key=lambda i: cv2.contourArea(contours[i]))
    if len(contours[hole]) < 5:
        return None                                     # no iris inside: not an eye ring
    (cx, cy), (w, h), angle = cv2.fitEllipse(contours[outer].reshape(-1, 2).astype(np.float32))
    _, (iw, ih), inner_angle = cv2.fitEllipse(contours[hole].reshape(-1, 2).astype(np.float32))
    if abs(((inner_angle - angle) + 90.0) % 180.0 - 90.0) > 45.0:
        iw, ih = ih, iw                                 # same ellipse, axes named the other way round
    if not 0.5 * w < iw < 0.98 * w or not 0.5 * h < ih < 0.98 * h:
        return None                                     # the iris has to fill most of its ring
    e = dict(cx=cx, cy=cy, angle=angle, t=float((w - iw + h - ih) / 4.0))
    e['a'], e['b'] = w / 2.0 + 1.0, h / 2.0 + 1.0        # out to the ring's outer edge
    e['iw'], e['ih'] = float(iw), float(ih)             # ... and in to the iris
    e['r'] = max(e['a'], e['b'])
    return e


def _ring_eyes(ring):
    """Eye rings in a mask: the outermost closed loops, biggest iris first."""
    found = [(enclosed, comp, _from_ring(comp)) for enclosed, comp in _ring_loops(ring)]
    eyes = []
    for enclosed, comp, e in found:
        if e is None:
            continue
        inner = any(e2 is not None and enclosed2 > enclosed and fill_holes(comp2)[int(e['cy']), int(e['cx'])]
                    for enclosed2, comp2, e2 in found)
        if not inner:                                   # a loop inside another is the iris edge
            eyes.append(e)
    eyes.sort(key=lambda e: -e['iw'] * e['ih'])
    picked = []
    for e in eyes:                                      # two side by side, never one inside the other
        if all(abs(e['cx'] - p['cx']) > (e['iw'] + p['iw']) / 2.0 for p in picked):
            picked.append(e)
    return picked


def _from_blob(blob, val, near_green, thr):
    """An eye from its green iris, with the ring measured by walking out from the edge."""
    contour = max(cv2.findContours(blob, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)[0], key=cv2.contourArea)
    (cx, cy), (iw, ih), angle = cv2.fitEllipse(contour.reshape(-1, 2).astype(np.float32))
    h, w = val.shape
    thick = []
    for k in range(24):
        phi = k * math.pi / 12
        th = math.radians(angle)
        reach = 1.0 / math.sqrt((math.cos(phi - th) / (iw / 2)) ** 2 + (math.sin(phi - th) / (ih / 2)) ** 2)
        px = lambda r: (min(h - 1, max(0, int(cy + math.sin(phi) * r))),
                        min(w - 1, max(0, int(cx + math.cos(phi) * r))))
        r = reach - 3
        while r < reach + 12 and val[px(r)] >= thr:
            r += 1
        start = r
        while r < reach + 30 and val[px(r)] < thr and near_green[px(r)] <= 16:
            r += 1
        if r > start:
            thick.append(r - start)
    t = float(np.median(thick)) if thick else 4.0
    e = dict(cx=cx, cy=cy, iw=iw, ih=ih, angle=angle, t=t)
    e['a'], e['b'] = iw / 2 + t + 1.5, ih / 2 + t + 1.5
    e['r'] = max(e['a'], e['b'])
    return e


def find_eyes(rgb, alpha):
    """The two eyes.  Each has a dark ring drawn tight around a sage-green iris, but
    neither cue is reliable alone: the shading between the eyes passes the green
    test and can weld them together, while a sleeping pose draws a fainter ring.
    So take closed rings where there are two, and fall back to green blobs.
    """
    hsv = cv2.cvtColor(rgb, cv2.COLOR_RGB2HSV)
    hue, sat, val = hsv[:, :, 0], hsv[:, :, 1], hsv[:, :, 2]
    iris = (hue >= IRIS_H[0]) & (hue <= IRIS_H[1]) & (sat >= IRIS_S[0]) & (sat <= IRIS_S[1]) & (val > 90)
    iris &= alpha
    near_green = cv2.distanceTransform((~iris).astype(np.uint8), cv2.DIST_L2, 5)
    thr = 190.0                                          # a lenient "dark", for the fallback below

    eyes = []
    for level, kernel in ((DARK, 0), (DARK, 5), (190, 0), (190, 5)):
        ring = ((val < level) & (near_green <= 14)).astype(np.uint8)
        if kernel:                                      # then again with hairline gaps bridged
            ring = cv2.morphologyEx(ring, cv2.MORPH_CLOSE, np.ones((kernel, kernel), np.uint8))
        eyes = _ring_eyes(ring)[:2]
        if len(eyes) >= 2:
            break
    if len(eyes) < 2:
        blobs = cv2.morphologyEx(iris.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8)) > 0
        n, labels, stats, _ = cv2.connectedComponentsWithStats(blobs.astype(np.uint8), 8)
        order = np.argsort(stats[1:, cv2.CC_STAT_AREA])[::-1] + 1
        eyes = []
        for lab in order:
            x, y, bw, bh, _ = stats[lab]
            if not 0.6 <= bw / bh <= 1.6:
                continue
            eyes.append(_from_blob((labels == lab).astype(np.uint8), val, near_green, thr))
            if len(eyes) == 2:
                break
    eyes.sort(key=lambda e: e['cx'])
    return eyes


def find_mouth(rgb, alpha, eyes):
    """The mouth: the dark stroke (or open mouth) on the face's centre line, as a filled mask."""
    val = cv2.cvtColor(rgb, cv2.COLOR_RGB2HSV)[:, :, 2]
    yy, xx = np.mgrid[0:rgb.shape[0], 0:rgb.shape[1]]
    reach = max(e['r'] for e in eyes)
    centre = (eyes[0]['cx'] + eyes[1]['cx']) / 2.0
    half = (eyes[1]['cx'] - eyes[0]['cx']) * 0.36          # no mouth is wider than this
    top = max(e['cy'] + e['r'] for e in eyes) + reach * 0.08    # clear of the eye rings
    box = ((yy > top) & (yy < top + reach * 1.5) & (np.abs(xx - centre) < half))
    for e in eyes:
        box &= np.hypot(xx - e['cx'], yy - e['cy']) > e['r'] + reach * 0.05
    ink = (val < 180) & alpha & box
    n, labels, stats, cent = cv2.connectedComponentsWithStats(ink.astype(np.uint8), 8)
    # a mouth is a thin stroke on the centre line: fists and chins are solid, arms are off to the side
    cands = [lab for lab in range(1, n)
             if 30 <= stats[lab][4] < 0.6 * max(1, stats[lab][2] * stats[lab][3])
             and abs(cent[lab][0] - centre) < half * 0.35]
    if not cands:                                        # nothing to paint out; still give it a spot
        spot = dict(cx=centre, cy=top + reach * 0.3, w=int(reach * 0.5), t=4,
                    mask=np.zeros(alpha.shape, bool), core=np.zeros(alpha.shape, bool))
        return spot
    highest = min(cent[lab][1] for lab in cands)         # the mouth, not a crease below it
    parts = [lab for lab in cands if cent[lab][1] - highest <= reach * 0.15]
    core = np.isin(labels, parts)
    ys, xs = np.nonzero(core)
    cx = int(round(xs.mean()))
    thickness = max(2, int(core[:, cx].sum()))           # flattest mid-mouth

    # a closed line tapers and fades towards its tips: follow it column by column
    pad = int(reach * 0.2)
    y_lo, y_hi = max(0, ys.min() - pad), min(val.shape[0], ys.max() + pad)
    win = val[y_lo:y_hi].astype(np.int32)
    dip = np.median(win, axis=0) - win.min(axis=0)       # how much darker than its own column
    low = win.argmin(axis=0)
    cols = [cx]
    for step in (-1, 1):
        x, y_prev = cx + step, y_lo + low[cx]
        while 0 < x < val.shape[1] - 1 and dip[x] > 8 and abs(x - cx) < half:
            if abs(y_lo + low[x] - y_prev) > reach * 0.12:
                break                                    # the line does not jump to another stroke
            cols.append(x)
            y_prev = y_lo + low[x]
            x += step
    cols = np.array(sorted(cols))
    curve = np.stack([cols, y_lo + low[cols]], axis=1)
    # the hull of core and curve, grown a little, covers an open mouth's tongue too
    hull = cv2.convexHull(np.vstack([np.column_stack([xs, ys]), curve]).astype(np.int32))
    k = max(5, int((xs.max() - xs.min()) * 0.1)) | 1
    mask = np.zeros(val.shape, np.uint8)
    cv2.fillConvexPoly(mask, hull, 1)
    mask = cv2.dilate(mask, np.ones((k, k), np.uint8)) > 0
    return dict(cx=float(curve[:, 0].mean()), cy=float(curve[:, 1].mean()),
                w=int(cols[-1] - cols[0] + 1), t=thickness, mask=mask, core=core)


def outline_mask(rgb, alpha):
    """How far each pixel is from the edge of the silhouette, and which pixels are its outline."""
    edge = cv2.distanceTransform(alpha.astype(np.uint8), cv2.DIST_L2, 5)
    return edge, (edge < 22) & (cv2.cvtColor(rgb, cv2.COLOR_RGB2HSV)[:, :, 2] < 205)


def paint_out(rgb, alpha, mask):
    """Fill the masked regions with a smooth blend of the colours around them.

    cv2.inpaint drags the dark outer outline into holes as big as eyes, so
    diffuse instead, on a quarter-size copy, and never take a colour from the
    outline.  Skin right beside the outline still counts, which matters for an
    eye that sits close to the edge of a narrow head.
    """
    small = 4
    h, w = mask.shape
    ws, hs = w // small, h // small
    img = cv2.resize(rgb, (ws, hs), interpolation=cv2.INTER_AREA).astype(np.float32)
    hole = cv2.resize(mask.astype(np.uint8), (ws, hs), interpolation=cv2.INTER_NEAREST) > 0
    edge, outline = outline_mask(rgb, alpha)
    valid = ~cv2.resize(outline.astype(np.uint8), (ws, hs), interpolation=cv2.INTER_NEAREST).astype(bool)
    k = np.array([[0, 1, 0], [1, 0, 1], [0, 1, 0]], np.float32)
    one = valid.astype(np.float32)
    for _ in range(4000):
        avg = cv2.filter2D(img * one[..., None], -1, k, borderType=cv2.BORDER_REPLICATE) / \
              np.maximum(cv2.filter2D(one, -1, k, borderType=cv2.BORDER_REPLICATE), 1)[..., None]
        img[hole] = avg[hole]
    fill = cv2.resize(np.clip(img, 0, 255).astype(np.uint8), (w, h), interpolation=cv2.INTER_LINEAR)
    soft = cv2.GaussianBlur(mask.astype(np.uint8) * 255, (0, 0), 3).astype(np.float32) / 255.0
    return (rgb * (1 - soft[..., None]) + fill * soft[..., None]).astype(np.uint8)


def save_sprite(rgb, alpha_f, box, s, path):
    """Cut a box out of the full-size layers and save it at the base sprite's scale."""
    x0, y0, x1, y1 = box
    size = (int(round((x1 - x0) * s)), int(round((y1 - y0) * s)))
    spr = cv2.resize(rgb[y0:y1, x0:x1], size, interpolation=cv2.INTER_AREA)
    al = cv2.resize((np.clip(alpha_f[y0:y1, x0:x1], 0, 1) * 255).astype(np.uint8), size,
                    interpolation=cv2.INTER_AREA)
    Image.fromarray(np.dstack([spr, al]), 'RGBA').save(path)
    return size


def layer_sheet(out, path):
    """Zoomed look at the small layers, on a checkerboard."""
    tiles = []
    for name in ('eye_l', 'pup_l', 'eye_r', 'pup_r'):
        src = os.path.join(out, name + '.png')
        if not os.path.exists(src):
            continue
        im = np.array(Image.open(src).convert('RGBA')).astype(np.float32)
        yy, xx = np.mgrid[0:im.shape[0], 0:im.shape[1]]
        k = (((yy // 6 + xx // 6) % 2) * 70 + 120).astype(np.float32)[..., None].repeat(3, axis=2)
        a = im[:, :, 3:4] / 255.0
        tile = (im[:, :, :3] * a + k * (1 - a)).astype(np.uint8)
        tiles.append(cv2.resize(tile, (tile.shape[1] * 3, tile.shape[0] * 3), interpolation=cv2.INTER_NEAREST))
    sheet = np.full((max(t.shape[0] for t in tiles), sum(t.shape[1] for t in tiles) + 20 * (len(tiles) - 1), 3),
                    60, np.uint8)
    x = 0
    for t in tiles:
        sheet[:t.shape[0], x:x + t.shape[1]] = t
        x += t.shape[1] + 20
    Image.fromarray(sheet).save(path)


def main():
    ap = argparse.ArgumentParser(description='Bake one layered puppet from a GLM-image illustration.')
    ap.add_argument('source', nargs='?', default=os.path.relpath(SOURCE, ROOT))
    ap.add_argument('out', nargs='?', default=os.path.relpath(STAND, ROOT))
    ap.add_argument('--iris', type=float, default=None, metavar='PX',
                    help='scale so the iris is this many output pixels wide (default: match assets/pet)')
    args = ap.parse_args()
    src, out = os.path.join(ROOT, args.source), os.path.abspath(os.path.join(ROOT, args.out))
    stand = os.path.normcase(out) == os.path.normcase(STAND)
    tag = '' if stand else '_' + os.path.basename(os.path.normpath(out))
    debug, debug_layers = (os.path.join(ROOT, 'debug_puppet%s.png' % tag),
                           os.path.join(ROOT, 'debug_layers%s.png' % tag))
    ref = None
    if not stand:                                   # extra poses share the standing pose's scale and face style
        with open(os.path.join(STAND, 'puppet.json'), encoding='utf-8') as f:
            ref = json.load(f)

    rgb = np.array(Image.open(src).convert('RGB'))
    h, w = rgb.shape[:2]
    # the generator's stamp lives in one corner; repaint that corner with the background
    bg = np.median(rgb[:int(h * 0.03)].reshape(-1, 3), axis=0)
    wx, wy = int(w * WATERMARK[0]), int(h * WATERMARK[1])
    rgb[wy:, wx:] = bg

    alpha = cut_out(rgb)
    ys, xs = np.nonzero(alpha)
    x0, x1, y0, y1 = xs.min() - PAD, xs.max() + PAD + 1, ys.min() - PAD, ys.max() + PAD + 1
    rgb, alpha = rgb[y0:y1, x0:x1].copy(), alpha[y0:y1, x0:x1]
    hsv = cv2.cvtColor(rgb, cv2.COLOR_RGB2HSV)
    edge_dist, outline = outline_mask(rgb, alpha)

    eyes = find_eyes(rgb, alpha)
    mouth = find_mouth(rgb, alpha, eyes)

    # paint the eyes (and the thickened outline where they bulge out of the head) and the mouth out
    eye_holes = np.zeros(alpha.shape, np.uint8)
    for e in eyes:
        cv2.ellipse(eye_holes, (int(round(e['cx'])), int(round(e['cy']))),
                    (int(round(e['a'] * 1.45)), int(round(e['b'] * 1.45))), e['angle'], 0, 360, 255, -1)
    mask = (eye_holes | mouth['mask'].astype(np.uint8)) & alpha.astype(np.uint8)
    clean = paint_out(rgb, alpha, mask > 0)

    # where an eye touched the silhouette, its ring was part of the outline: stroke it back
    t_line = 2.0 * float(np.median(edge_dist[outline])) if outline.any() else 10.0
    cover = np.clip((t_line - edge_dist) / 2.0 + 0.5, 0, 1) * (eye_holes > 0) * alpha
    ink = np.median(rgb[outline], axis=0) if outline.any() else np.array([70.0, 36.0, 14.0])
    clean = (clean * (1 - cover[..., None]) + ink * cover[..., None]).astype(np.uint8)

    iris = args.iris if args.iris is not None else ((ref['eye_l']['iw'] + ref['eye_r']['iw']) / 2.0 if ref else None)
    s = OUT_H / alpha.shape[0] if iris is None else iris / (sum(e['iw'] for e in eyes) / len(eyes) / 2.0)
    out_w = int(round(alpha.shape[1] * s))
    os.makedirs(out, exist_ok=True)
    save_sprite(clean, alpha.astype(np.float32), (0, 0, alpha.shape[1], alpha.shape[0]), s,
                os.path.join(out, 'base.png'))

    # colour samples for the lines the pet draws on top of the base
    yy, xx = np.mgrid[0:alpha.shape[0], 0:alpha.shape[1]]
    ring_px = []
    for e in eyes:
        d = np.hypot(xx - e['cx'], yy - e['cy'])
        ring_px.append(rgb[(d > min(e['iw'], e['ih']) / 2) & (d < max(e['iw'], e['ih']) / 2) & (hsv[:, :, 2] < PUPIL_V)])
    mid = (eyes[0]['cy'] + eyes[1]['cy']) / 2.0
    # skin from around the eyes: the box spanning them, minus the eyes and the mouth
    span = ((xx > eyes[0]['cx'] - eyes[0]['r'] * 1.1) & (xx < eyes[1]['cx'] + eyes[1]['r'] * 1.1) &
            (yy > mid - eyes[0]['r'] * 1.4) & (yy < mid + eyes[0]['r'] * 1.4))
    for e in eyes:
        span &= np.hypot(xx - e['cx'], yy - e['cy']) > e['r'] * 1.25
    skin = rgb[span & ~mouth['mask'] & alpha] if (span & ~mouth['mask'] & alpha).sum() >= 50 else rgb[alpha]

    if ref:                                         # same brushes for every pose, so the face never shifts style
        line, line_w, ring, ring_w = ref['line'], ref['line_w'], ref['ring'], ref['ring_w']
    else:
        line = [int(v) for v in np.median(rgb[mouth['core']], axis=0)]
        line_w = round(mouth['t'] * s, 2)
        ring = [int(v) for v in np.median(np.concatenate(ring_px), axis=0)]
        ring_w = round(float(np.median([e['t'] for e in eyes])) * s, 2)
    info = dict(source=os.path.relpath(src, ROOT).replace('\\', '/'), w=out_w, h=int(round(alpha.shape[0] * s)),
                line=line, line_w=line_w, ring=ring, ring_w=ring_w,
                skin=[int(v) for v in np.median(skin, axis=0)],
                mouth=dict(x=round(mouth['cx'] * s, 1), y=round(mouth['cy'] * s, 1),
                           w=round(mouth['w'] * s, 1)))

    for name, e in zip(('eye_l', 'eye_r'), eyes):
        half = max(e['a'], e['b']) + 6
        ex0, ey0 = int(round(e['cx'] - half)), int(round(e['cy'] - half))
        side = 2 * int(round(half)) + 1
        box = (ex0, ey0, ex0 + side, ey0 + side)
        centre = (int(round(e['cx'] - ex0)), int(round(e['cy'] - ey0)))     # inside the crop
        crop = rgb[ey0:ey0 + side, ex0:ex0 + side].copy()
        ones = np.ones((side, side), bool)

        # the eye: ring and iris, as one disc-shaped sprite
        disc = np.zeros((side, side), np.uint8)
        cv2.ellipse(disc, centre, (int(round(e['a'])) + 3, int(round(e['b'])) + 3), e['angle'], 0, 360, 1, -1)
        eye_a = np.zeros(alpha.shape, np.float32)
        eye_a[ey0:ey0 + side, ex0:ex0 + side] = disc.astype(np.float32)
        eye_a *= alpha

        # the pupil is painted out of the iris: the standing pose keeps it as a sprite of its own,
        # the other poses borrow that one so their eyes always match
        inner = np.zeros((side, side), np.uint8)
        cv2.ellipse(inner, centre, (int(e['iw'] / 2) - 5, int(e['ih'] / 2) - 5), e['angle'], 0, 360, 1, -1)
        dark = largest_component(((hsv[ey0:ey0 + side, ex0:ex0 + side, 2] < PUPIL_V) & (inner > 0)).astype(np.uint8))
        pys, pxs = np.nonzero(dark)
        pm = cv2.GaussianBlur(cv2.dilate(dark.astype(np.uint8), np.ones((5, 5), np.uint8)).astype(np.float32),
                              (0, 0), 1.2)
        hole = cv2.dilate(pm, np.ones((17, 17), np.uint8)) > 0
        eye_rgb = rgb.copy()
        eye_rgb[ey0:ey0 + side, ex0:ex0 + side] = paint_out(crop, ones, hole)

        save_sprite(eye_rgb, eye_a, box, s, os.path.join(out, name + '.png'))
        info[name] = dict(x=round(e['cx'] * s, 1), y=round(e['cy'] * s, 1), a=round(e['a'] * s, 2),
                          b=round(e['b'] * s, 2), angle=round(e['angle'], 1), iw=round(e['iw'] / 2 * s, 2),
                          ih=round(e['ih'] / 2 * s, 2), sx=round(ex0 * s, 1), sy=round(ey0 * s, 1),
                          size=int(round(side * s)))
        if stand:
            pup_a = np.zeros(alpha.shape, np.float32)
            pup_a[ey0:ey0 + side, ex0:ex0 + side] = pm
            pup_a *= alpha
            pbox = (ex0 + pxs.min() - 3, ey0 + pys.min() - 3, ex0 + pxs.max() + 4, ey0 + pys.max() + 4)
            pw, ph = save_sprite(rgb, pup_a, pbox, s, os.path.join(out, 'pup_' + name[-1] + '.png'))
            info[name].update(px=round((ex0 + (pxs.min() + pxs.max()) / 2.0) * s, 1),
                              py=round((ey0 + (pys.min() + pys.max()) / 2.0) * s, 1),
                              prx=round((pxs.max() - pxs.min() + 1) / 2.0 * s + 1, 2),
                              pry=round((pys.max() - pys.min() + 1) / 2.0 * s + 1, 2), pw=pw, ph=ph)

    with open(os.path.join(out, 'puppet.json'), 'w', encoding='utf-8') as f:
        json.dump(info, f, ensure_ascii=False, indent=2)
    print(os.path.relpath(out, ROOT), json.dumps(info, ensure_ascii=False))

    # contact sheets for eyeballing the bake: cutout, detection, painted-out base
    view_h = 520
    fit = lambda img: cv2.resize(img, (int(round(img.shape[1] * view_h / img.shape[0])), view_h),
                                 interpolation=cv2.INTER_AREA)
    checker = ((yy // 40 + xx // 40) % 2 * 60 + 150).astype(np.uint8)[..., None].repeat(3, axis=2)
    cut = fit((rgb * alpha[..., None] + checker * ~alpha[..., None]).astype(np.uint8))
    det = fit(rgb.copy())
    ds = view_h / alpha.shape[0]
    for e in eyes:
        cv2.ellipse(det, (int(e['cx'] * ds), int(e['cy'] * ds)), (int(e['a'] * ds), int(e['b'] * ds)), e['angle'],
                    0, 360, (255, 0, 0), 2)
    ys, xs = np.nonzero(mouth['core'])
    cv2.rectangle(det, (int(xs.min() * ds), int(ys.min() * ds)), (int(xs.max() * ds), int(ys.max() * ds)),
                  (0, 0, 255), 2)
    Image.fromarray(np.hstack([cut, det, fit(clean)])).save(debug)
    layer_sheet(out, debug_layers)
    print('wrote', os.path.relpath(out, ROOT), os.path.basename(debug), os.path.basename(debug_layers))


if __name__ == '__main__':
    main()
