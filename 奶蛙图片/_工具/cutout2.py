"""v2: colour-key segmentation + fur rescue + optional GrabCut refinement."""
import os
import sys
import cv2
import numpy as np


def imread(path):
    data = np.fromfile(path, dtype=np.uint8)
    img = cv2.imdecode(data, cv2.IMREAD_UNCHANGED)
    if img is None:
        raise IOError(path)
    if img.ndim == 3 and img.shape[2] == 4:
        img = img[:, :, :3]
    return img


def imwrite_png(path, rgba):
    ok, buf = cv2.imencode('.png', rgba)
    if not ok:
        raise IOError(path)
    buf.tofile(path)


def load_any(path):
    if path.lower().endswith('.gif'):
        from PIL import Image
        return np.array(Image.open(path).convert('RGB'))[:, :, ::-1]
    img = imread(path)
    if img.ndim == 3 and img.shape[2] == 4:
        img = img[:, :, :3]
    return img


def border_connected(mask):
    n, lab = cv2.connectedComponents(mask.astype(np.uint8), connectivity=8)
    edge = np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]])
    vals, counts = np.unique(edge, return_counts=True)
    good = [int(v) for v, c in zip(vals, counts) if v != 0 and c >= 4]
    return np.isin(lab, good) if good else np.zeros_like(mask, bool)


def fill_holes(bg):
    n, lab = cv2.connectedComponents(bg.astype(np.uint8), connectivity=4)
    edge = np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]])
    outer = set(np.unique(edge).tolist())
    holes = np.zeros_like(bg, bool)
    for i in range(1, n):
        if i not in outer:
            holes |= lab == i
    return holes


def initial_masks(img):
    h, w = img.shape[:2]
    scale = min(1.0, 1000.0 / max(h, w))
    small = cv2.resize(img, None, fx=scale, fy=scale, interpolation=cv2.INTER_AREA) if scale < 1 else img
    lab = cv2.cvtColor(small, cv2.COLOR_BGR2LAB).astype(np.float32)
    L, A, B = lab[:, :, 0], lab[:, :, 1], lab[:, :, 2]
    chroma = np.sqrt((A - 128.0) ** 2 + (B - 128.0) ** 2)
    bw = max(2, int(min(small.shape[:2]) * 0.02))
    border = np.concatenate([
        lab[:bw].reshape(-1, 3), lab[-bw:].reshape(-1, 3),
        lab[:, :bw].reshape(-1, 3), lab[:, -bw:].reshape(-1, 3)])
    bgm = np.median(border, axis=0)
    bgL = float(bgm[0])
    dist = np.linalg.norm(lab - bgm, axis=2)

    flat = dist < 12.0
    neutral = (chroma < 10.0) & (L > max(100.0, bgL - 55.0))
    bg_seed = ((flat | neutral).astype(np.uint8)) * 255
    bg_seed = cv2.morphologyEx(bg_seed, cv2.MORPH_CLOSE, np.ones((3, 3), np.uint8))
    bg = border_connected(bg_seed > 0)

    # whites with fur-like texture (bumpy highlights) are foreground, not paper
    gray = cv2.cvtColor(small, cv2.COLOR_BGR2GRAY).astype(np.float32)
    mean = cv2.blur(gray, (7, 7))
    sq = cv2.blur(gray * gray, (7, 7))
    std = np.sqrt(np.maximum(sq - mean * mean, 0))
    whiteish = (chroma < 16.0) & (L > 140.0)
    fur = whiteish & (std > 11.0)
    fur = fur & (cv2.dilate((~bg).astype(np.uint8), np.ones((9, 9), np.uint8)) > 0)
    bg &= ~fur

    # soft shadow removal around silhouette
    shadow = (chroma < 14.0) & (L < bgL - 10.0) & (L > bgL - 90.0)
    near_bg = cv2.dilate(bg.astype(np.uint8) * 255, np.ones((9, 9), np.uint8)) > 0
    bg |= shadow & near_bg

    bg |= fill_holes(bg)
    fg = (~bg).astype(np.uint8) * 255
    fg = cv2.morphologyEx(fg, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))

    # keep main silhhouette plus nearby blobs (held props)
    fg_bool = fg > 0
    n, lab_c, stats, cents = cv2.connectedComponentsWithStats(fg_bool.astype(np.uint8), connectivity=8)
    if n > 1:
        areas = sorted(((stats[i, cv2.CC_STAT_AREA], i) for i in range(1, n)), reverse=True)
        main = areas[0][1]
        x0, y0 = stats[main, cv2.CC_STAT_LEFT], stats[main, cv2.CC_STAT_TOP]
        x1, y1 = x0 + stats[main, cv2.CC_STAT_WIDTH], y0 + stats[main, cv2.CC_STAT_HEIGHT]
        pad = int(0.08 * max(x1 - x0, y1 - y0))
        sel = lab_c == main
        for a, i in areas[1:]:
            if a < 30:
                continue
            sx, sy = stats[i, cv2.CC_STAT_LEFT], stats[i, cv2.CC_STAT_TOP]
            ex, ey = sx + stats[i, cv2.CC_STAT_WIDTH], sy + stats[i, cv2.CC_STAT_HEIGHT]
            if not (ex < x0 - pad or sx > x1 + pad or ey < y0 - pad or sy > y1 + pad):
                sel |= lab_c == i
        fg_bool = sel
    fg = fg_bool.astype(np.uint8) * 255

    if scale < 1:
        fg = cv2.resize(fg, (w, h), interpolation=cv2.INTER_NEAREST)
        dist = cv2.resize(dist, (w, h), interpolation=cv2.INTER_LINEAR)
        std = cv2.resize(std, (w, h), interpolation=cv2.INTER_LINEAR)
    return img, fg > 0, dist, std


def grabcut_refine(img, fg):
    h, w = img.shape[:2]
    scale = min(1.0, 700.0 / max(h, w))
    small = cv2.resize(img, None, fx=scale, fy=scale, interpolation=cv2.INTER_AREA) if scale < 1 else img
    fgs = cv2.resize(fg.astype(np.uint8), (small.shape[1], small.shape[0]), interpolation=cv2.INTER_NEAREST) > 0
    gc = np.full(small.shape[:2], cv2.GC_PR_BGD, np.uint8)
    gc[fgs] = cv2.GC_PR_FGD
    core = cv2.erode(fgs.astype(np.uint8), np.ones((9, 9), np.uint8)) > 0
    gc[core] = cv2.GC_FGD
    bgd = cv2.dilate((~fgs).astype(np.uint8), np.ones((9, 9), np.uint8)) > 0
    gc[bgd] = cv2.GC_BGD
    bgm = np.zeros((1, 65), np.float64)
    fgm = np.zeros((1, 65), np.float64)
    try:
        cv2.grabCut(small, gc, None, bgm, fgm, 4, cv2.GC_INIT_WITH_MASK)
    except cv2.error:
        return fg
    out = np.isin(gc, [cv2.GC_FGD, cv2.GC_PR_FGD])
    out = cv2.morphologyEx(out.astype(np.uint8) * 255, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
    out = cv2.resize(out, (w, h), interpolation=cv2.INTER_NEAREST) > 0
    return out


def segment(img_bgr, use_grabcut=False):
    h, w = img_bgr.shape[:2]
    img, fg, dist, std = initial_masks(img_bgr)
    if use_grabcut:
        fg = grabcut_refine(img_bgr, fg)

    fg_u8 = fg.astype(np.uint8) * 255
    t0, t1 = 6.0, 16.0
    ramp = np.clip((dist - t0) / (t1 - t0), 0.0, 1.0).astype(np.float32)
    edge_zone = cv2.dilate(fg_u8, np.ones((5, 5), np.uint8)) > 0
    alpha = np.where(edge_zone, ramp, fg.astype(np.float32))
    alpha *= fg
    alpha = cv2.GaussianBlur(alpha, (3, 3), 0.6)
    alpha[~fg] = 0.0

    ys, xs = np.where(alpha > 0.02)
    if len(xs) == 0:
        return img_bgr, np.zeros((h, w), np.float32)
    x0, x1 = xs.min(), xs.max() + 1
    y0, y1 = ys.min(), ys.max() + 1
    pad = max(4, int(0.02 * max(x1 - x0, y1 - y0)))
    x0, y0 = max(0, x0 - pad), max(0, y0 - pad)
    x1, y1 = min(w, x1 + pad), min(h, y1 + pad)
    return img_bgr[y0:y1, x0:x1], alpha[y0:y1, x0:x1]


def main(src_dir, dst_dir, grabcut=False):
    os.makedirs(dst_dir, exist_ok=True)
    names = sorted(f for f in os.listdir(src_dir)
                   if f.lower().endswith(('.png', '.jpg', '.jpeg', '.gif', '.webp', '.bmp')))
    for name in names:
        img = load_any(os.path.join(src_dir, name))
        crop, alpha = segment(img, grabcut)
        rgba = cv2.cvtColor(crop, cv2.COLOR_BGR2BGRA)
        rgba[:, :, 3] = (np.clip(alpha, 0, 1) * 255).astype(np.uint8)
        out = os.path.join(dst_dir, os.path.splitext(name)[0] + '.png')
        imwrite_png(out, rgba)
        print('OK', name, rgba.shape)


if __name__ == '__main__':
    src, dst = sys.argv[1], sys.argv[2]
    gc = len(sys.argv) > 3 and sys.argv[3] == 'gc'
    main(src, dst, gc)
