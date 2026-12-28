"""The layered pet puppet: a painted base plus separate eyes, pupils and a drawn face.

tools/build_puppet.py bakes assets/pet/ out of a GLM-image illustration and
writes the anchors next to it in puppet.json.  Everything is in base-image
pixels with the origin on the ground between the feet, and every RigPose field
is just a number, so blinking, eye tracking and expressions are transforms.
"""
import json
import math
import os
from dataclasses import dataclass, fields, replace

from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import (QColor, QPainter, QPainterPath, QPainterPathStroker, QPen, QPixmap,
                           QRadialGradient, QTransform)


# --------------------------------------------------------------- config ----
COL_MOUTH = (122, 44, 30)
COL_TEETH = (255, 248, 232)
COL_TONGUE = (244, 138, 168)
COL_BLUSH = (255, 128, 148)

EXPRESSIONS = {
    'neutral':   dict(),
    'happy':     dict(smile=1.0),
    'laugh':     dict(smile=1.0, mouth_open=1.0, arc=1.0),
    'love':      dict(smile=0.9, blush=1.0, tongue_out=0.7, look_x=-0.4, brow_sad=0.6),
    'angry':     dict(smile=-1.0, brow_angry=1.0, puff=1.0),
    'sulky':     dict(smile=0.0, lid_l=0.5, lid_r=0.5, blush=0.6, brow_sad=0.7),
    'confused':  dict(mouth_o=0.5, lid_l=0.5, lid_r=0.55, brow_sad=0.4, lean=3.0, look_x=0.9),
    'sleepy':    dict(mouth_o=0.7, lid_l=0.7, lid_r=0.7, brow_sad=0.8, lean=2.0),
    'surprised': dict(mouth_o=1.0, pupil=0.6),
}

EXPR_LABELS = {
    'neutral': '平静', 'happy': '开心', 'laugh': '大笑', 'love': '害羞', 'angry': '气鼓鼓',
    'sulky': '微愠', 'confused': '疑惑', 'sleepy': '犯困', 'surprised': '惊讶',
}


# ---------------------------------------------------------------- poses ----
@dataclass
class RigPose:
    expr: str = 'neutral'
    blink: float = 0.0           # 0 eyes open .. 1 shut
    lid_l: float = 0.0           # droopy upper lid, 0 .. 1
    lid_r: float = 0.0
    arc: float = 0.0             # ^^ happy eyes, 0 .. 1
    look_x: float = 0.0          # pupil offset, -1 .. 1
    look_y: float = 0.0
    pupil: float = 1.0           # pupil scale
    brow_angry: float = 0.0
    brow_sad: float = 0.0
    blush: float = 0.0
    smile: float = 0.5           # mouth curve, -1 frown .. 1 grin
    mouth_open: float = 0.0      # 0 line mouth .. 1 laughing
    mouth_o: float = 0.0         # round little mouth, 0 .. 1
    tongue_out: float = 0.0      # tongue lolling out, 0 .. 1
    flick: float = 0.0           # tongue flick towards (flick_x, flick_y), 0 .. 1
    flick_x: float = 0.0         # ... in base-image pixels
    flick_y: float = 0.0
    lean: float = 0.0            # degrees, pivots on the ground
    sx: float = 1.0              # squash & stretch
    sy: float = 1.0
    puff: float = 0.0            # 气鼓鼓
    shadow: float = 1.0          # contact shadow under the feet

    def blend(self, other, t):
        """Linear blend towards another pose; text fields switch at the half-way point."""
        out = replace(self)
        for f in fields(self):
            a, b = getattr(self, f.name), getattr(other, f.name)
            setattr(out, f.name, a + (b - a) * t if isinstance(a, float) else (b if t >= 0.5 else a))
        return out


def pose(expr='neutral', **over):
    return RigPose(expr=expr, **{**EXPRESSIONS[expr], **over})


def clamp(v, lo, hi):
    return lo if v < lo else hi if v > hi else v


def _pen(rgb, width, alpha=255):
    pen = QPen(QColor(int(rgb[0]), int(rgb[1]), int(rgb[2]), alpha))
    pen.setWidthF(width)
    pen.setCapStyle(Qt.RoundCap)
    pen.setJoinStyle(Qt.RoundJoin)
    return pen


# --------------------------------------------------------------- puppet ----
def load_poses(folder):
    """The standing pose plus any extra poses baked into subfolders next to it."""
    stand = Puppet(folder)
    poses = {'stand': stand}
    for name in sorted(os.listdir(folder)):
        sub = os.path.join(folder, name)
        if os.path.isfile(os.path.join(sub, 'puppet.json')):
            poses[name] = Puppet(sub, pupils=stand)
    return poses


def load_skins(root):
    """{'yellow': poses, 'pink': poses, ...}: every skin baked under <root>/skins."""
    skins = {'yellow': load_poses(os.path.join(root, 'pet'))}
    folder = os.path.join(root, 'skins')
    for name in (sorted(os.listdir(folder)) if os.path.isdir(folder) else []):
        poses = {}
        for pose in skins['yellow']:
            sub = os.path.join(folder, name, pose)
            if os.path.isfile(os.path.join(sub, 'puppet.json')):
                poses[pose] = Puppet(sub, pupils=poses.get('stand'))
        if poses:
            skins[name] = poses
    return skins


class Puppet:
    """One baked pose: its layers plus the anchors from puppet.json."""

    def __init__(self, folder, pupils=None):
        """`pupils` is the standing pose, whose pupil sprites this pose borrows."""
        with open(os.path.join(folder, 'puppet.json'), encoding='utf-8') as f:
            self.info = json.load(f)
        self.w, self.h = self.info['w'], self.info['h']
        self.unit = 1.0             # base-image pixels per screen pixel, set by the caller
        self.base = QPixmap(os.path.join(folder, 'base.png'))
        self.eyes = []
        for i, side in enumerate(('l', 'r')):
            e = dict(self.info['eye_' + side])
            e['eye'] = QPixmap(os.path.join(folder, 'eye_%s.png' % side))
            if pupils is None:
                e['pup'] = QPixmap(os.path.join(folder, 'pup_%s.png' % side))
            else:                   # a pose drawn squinting or wide-eyed still gets the standard eyes
                std = pupils.eyes[i]
                e['pup'] = std['pup']
                e['px'], e['py'] = e['x'], e['y']            # ... centred on the eye
                for key, axis in (('pw', 'iw'), ('prx', 'iw'), ('ph', 'ih'), ('pry', 'ih')):
                    e[key] = std[key] * e[axis] / std[axis]
            th = math.radians(e['angle'])
            # how far the iris and the pupil reach along the image axes
            e['ex'] = math.hypot(e['iw'] * math.cos(th), e['ih'] * math.sin(th))
            e['ey'] = math.hypot(e['iw'] * math.sin(th), e['ih'] * math.cos(th))
            e['pex'] = math.hypot(e['prx'] * math.cos(th), e['pry'] * math.sin(th))
            e['pey'] = math.hypot(e['prx'] * math.sin(th), e['pry'] * math.cos(th))
            self.eyes.append(e)

    @staticmethod
    def _ellipse(cx, cy, rx, ry, angle):
        """A rotated ellipse as a path."""
        path = QPainterPath()
        path.addEllipse(QPointF(0, 0), rx, ry)
        return QTransform().translate(cx, cy).rotate(angle).map(path)

    def _line_w(self, w):
        """A line width in base pixels that never drops below one screen pixel."""
        return max(w, 1.1 * self.unit)

    def draw(self, p, ps, unit=None):
        """Feet at the painter's origin; one unit is one base-image pixel."""
        if unit:
            self.unit = unit
        p.save()
        p.setRenderHint(QPainter.Antialiasing, True)
        p.setRenderHint(QPainter.SmoothPixmapTransform, True)
        if ps.shadow > 0.01:
            p.setPen(Qt.NoPen)
            p.setBrush(QColor(60, 40, 20, int(42 * clamp(ps.shadow, 0, 1))))
            p.drawEllipse(QPointF(0, self.h * 0.004), self.w * 0.4, self.h * 0.016)
        p.rotate(ps.lean)
        puff = clamp(ps.puff, 0, 1)
        p.scale(ps.sx * (1 + 0.09 * puff), ps.sy * (1 + 0.04 * puff))
        ox, oy = -self.w / 2.0, -self.h          # top-left of the base image
        p.drawPixmap(QPointF(ox, oy), self.base)
        for e, lid in zip(self.eyes, (ps.lid_l, ps.lid_r)):
            self._draw_eye(p, e, lid, ps, ox, oy)
        self._draw_face(p, ps, ox, oy)
        p.restore()

    def _draw_eye(self, p, e, lid, ps, ox, oy):
        cx, cy = ox + e['x'], oy + e['y']
        a, b = e['a'] + 2.0, e['b'] + 2.0          # the sprite's ellipse
        arc = clamp(ps.arc, 0, 1)
        shut = clamp(max(ps.blink, arc), 0, 1)               # a blink or a happy squint
        # shares of the eye hidden by the lids: from above, and a little from below
        top = min(1.0, max(shut * 0.8, clamp(lid, 0, 1)))
        bot = min(1.0 - top, shut * 0.2 + clamp(lid, 0, 1) * 0.12)
        y0, y1 = cy - b * (1.0 - 2.0 * top), cy + b * (1.0 - 2.0 * bot)
        disc = self._ellipse(cx, cy, a, b, e['angle'])
        ring = QColor(*self.info['ring'])
        rw = self._line_w(max(1.2, self.info['ring_w']))

        if y1 - y0 >= 0.8:
            p.save()
            p.setClipRect(QRectF(cx - a - 1, y0, 2 * a + 2, y1 - y0))
            p.drawPixmap(QPointF(ox + e['sx'], oy + e['sy']), e['eye'])
            # the pupil slides inside the iris and never over the ring
            p.setClipPath(self._ellipse(cx, cy, e['iw'] - 0.8, e['ih'] - 0.8, e['angle']), Qt.IntersectClip)
            room_x = max(0.0, e['ex'] - e['pex'] * ps.pupil - 1.0)
            room_y = max(0.0, e['ey'] - e['pey'] * ps.pupil - 1.0) * (1.0 - top - bot)
            k = ps.pupil
            px = ox + e['px'] + ps.look_x * room_x * 0.9
            py = oy + e['py'] + ps.look_y * room_y * 0.9
            pw, ph = e['pw'] * k, e['ph'] * k
            p.drawPixmap(QRectF(px - pw / 2, py - ph / 2, pw, ph), e['pup'],
                         QRectF(0, 0, e['pup'].width(), e['pup'].height()))
            p.restore()
            p.save()
            p.setClipPath(disc)
            p.setBrush(Qt.NoBrush)
            p.setPen(_pen(self.info['ring'], rw * 1.5))
            for y, lift in ((y0, 1.2), (y1, -1.2)):
                if (y == y0 and top > 0.02) or (y == y1 and bot > 0.05):     # a lid edge where it cuts
                    half = (a + 2) * math.sqrt(max(0.0, 1 - ((y - cy) / (b + 2)) ** 2))
                    edge = QPainterPath(QPointF(cx - half, y + lift))
                    edge.quadTo(cx, y - lift, cx + half, y + lift)
                    p.drawPath(edge)
            p.restore()
        if shut > 0.995 and arc < 0.5:
            # shut: a content little curve along the eye
            p.save()
            p.translate(cx, cy)
            p.rotate(e['angle'])
            p.setBrush(Qt.NoBrush)
            p.setPen(_pen(self.info['ring'], rw * 1.8))
            shut_line = QPainterPath(QPointF(-a * 0.9, b * 0.05))
            shut_line.quadTo(0, b * 0.7, a * 0.9, b * 0.05)
            p.drawPath(shut_line)
            p.restore()
        if arc > 0.5:
            # ^^ happy eyes take over once the eye is nearly shut
            p.save()
            p.translate(cx, cy)
            p.rotate(e['angle'])
            p.setBrush(Qt.NoBrush)
            p.setPen(_pen(self.info['ring'], rw * 2.0, int(255 * (arc - 0.5) * 2)))
            arch = QPainterPath(QPointF(-a * 0.9, b * 0.25))
            arch.quadTo(0, -b * 1.05, a * 0.9, b * 0.25)
            p.drawPath(arch)
            p.restore()

    def _draw_face(self, p, ps, ox, oy):
        line = QColor(*self.info['line'])
        lw = self._line_w(max(1.1, self.info['line_w']))
        for e, side in zip(self.eyes, (-1, 1)):
            # brows, just above the eyes
            if max(ps.brow_angry, ps.brow_sad) >= 0.02:
                drop_in = 0.10 * e['b'] * ps.brow_angry - 0.06 * e['b'] * ps.brow_sad      # + = inner end lower
                drop_out = 0.06 * e['b'] * ps.brow_sad
                bx, by = ox + e['x'], oy + e['y'] - e['b'] * 1.24
                p.setBrush(Qt.NoBrush)
                p.setPen(_pen(self.info['ring'], self._line_w(max(1.4, self.info['ring_w'] * 2.2))))
                p.drawLine(QPointF(bx - side * e['a'] * 0.4, by + drop_in),
                           QPointF(bx + side * e['a'] * 0.6, by + drop_out))
            # extra blush on top of what is painted
            if ps.blush > 0.01:
                cx, cy = ox + e['x'] + side * e['a'] * 1.0, oy + e['y'] + e['b'] * 1.2
                glow = QRadialGradient(QPointF(cx, cy), e['a'] * 0.62)
                glow.setColorAt(0.0, QColor(*COL_BLUSH, int(110 * clamp(ps.blush, 0, 1))))
                glow.setColorAt(1.0, QColor(*COL_BLUSH, 0))
                p.setPen(Qt.NoPen)
                p.setBrush(glow)
                p.drawEllipse(QPointF(cx, cy), e['a'] * 0.62, e['a'] * 0.62)

        # the mouth: the painted one is gone from the base, so every mouth is drawn here
        m = self.info['mouth']
        mx, my = ox + m['x'], oy + m['y']
        half = m['w'] / 2.0
        smile = clamp(ps.smile, -1, 1)
        opened = clamp(ps.mouth_open, 0, 1)
        oval = clamp(ps.mouth_o, 0, 1)
        if oval > 0.02:
            rx, ry = 2.2 + 4.8 * oval, 2.6 + 8.0 * oval
            p.setPen(_pen(self.info['line'], lw * 1.2))
            p.setBrush(QColor(*COL_MOUTH))
            p.drawEllipse(QPointF(mx, my + ry * 0.6 - 1.0), rx, ry)
        elif opened > 0.02:
            w, top = half * 0.98, my - 4.0
            depth = 30.0 * (1 - (1 - opened) ** 2)
            mouth = QPainterPath(QPointF(mx - w, top))
            mouth.cubicTo(mx - w * 0.96, top + depth * 1.03, mx + w * 0.96, top + depth * 1.03, mx + w, top)
            mouth.cubicTo(mx + w * 0.5, top + 6.0, mx - w * 0.5, top + 6.0, mx - w, top)
            mouth.closeSubpath()
            p.setPen(_pen(self.info['line'], lw * 1.3))
            p.setBrush(QColor(*COL_MOUTH))
            p.drawPath(mouth)
            p.save()
            p.setClipPath(mouth)
            p.setPen(Qt.NoPen)
            teeth = QPainterPath(QPointF(mx - w, top))
            teeth.cubicTo(mx - w * 0.5, top + 6.0, mx + w * 0.5, top + 6.0, mx + w, top)
            teeth.lineTo(mx + w, top + 9.0)
            teeth.cubicTo(mx + w * 0.5, top + 14.0, mx - w * 0.5, top + 14.0, mx - w, top + 9.0)
            teeth.closeSubpath()
            p.setBrush(QColor(*COL_TEETH))
            p.drawPath(teeth)
            p.setBrush(QColor(*COL_TONGUE))
            p.drawEllipse(QPointF(mx, top + depth * 0.95), w * 0.72, depth * 0.45)
            p.restore()
        else:
            hw = half * (0.74 + 0.28 * max(smile, 0.0))
            curve = 10.0 * smile if abs(smile) > 0.05 else 1.5
            p.setPen(_pen(self.info['line'], lw * 1.15))
            p.setBrush(Qt.NoBrush)
            smile_line = QPainterPath(QPointF(mx - hw, my - 4.0 * smile))
            smile_line.quadTo(mx, my + curve, mx + hw, my - 4.0 * smile)
            p.drawPath(smile_line)
        if ps.tongue_out > 0.02:
            k = clamp(ps.tongue_out, 0, 1)
            loll = QPainterPath(QPointF(mx - 5.5, my - 1.0))
            loll.lineTo(mx + 5.5, my - 1.0)
            loll.cubicTo(mx + 5.5, my + 6.0 + 14.0 * k, mx - 5.5, my + 6.0 + 14.0 * k, mx - 5.5, my - 1.0)
            p.setPen(_pen(self.info['line'], lw))
            p.setBrush(QColor(*COL_TONGUE))
            p.drawPath(loll)
        self._draw_flick(p, ps, mx, my + 8.0)

    def _draw_flick(self, p, ps, rx, ry):
        k = clamp(ps.flick, 0, 1)
        if k < 0.02:
            return
        k = 1 - (1 - k) ** 3            # shoots out fast, comes back slower
        ox, oy = -self.w / 2.0, -self.h
        tx = rx + (ox + ps.flick_x - rx) * k
        ty = ry + (oy + ps.flick_y - ry) * k
        dx, dy = tx - rx, ty - ry
        d = math.hypot(dx, dy) or 1.0
        line = QPainterPath(QPointF(rx, ry))
        line.quadTo((rx + tx) / 2 - dy * 0.12, (ry + ty) / 2 + dx * 0.12, tx, ty)
        stroker = QPainterPathStroker()
        stroker.setCapStyle(Qt.RoundCap)
        tip = QPainterPath()
        tip.addEllipse(QPointF(tx, ty), 12.0, 12.0)
        stroker.setWidth(17.0)
        outer = stroker.createStroke(line).united(tip)
        tip = QPainterPath()
        tip.addEllipse(QPointF(tx, ty), 8.5, 8.5)
        stroker.setWidth(13.0)
        inner = stroker.createStroke(line).united(tip)
        p.setPen(Qt.NoPen)
        p.setBrush(QColor(*self.info['line']))
        p.drawPath(outer)
        p.setBrush(QColor(*COL_TONGUE))
        p.drawPath(inner)
