"""The pet's window: a transparent, always-on-top patch of screen that only
takes the mouse while the cursor is actually on the pet."""
import ctypes
import math
import os
import sys
import time

from PySide6.QtCore import QPointF, QRectF, Qt, QTimer
from PySide6.QtGui import (QColor, QCursor, QFont, QGuiApplication, QImage, QPainter, QPainterPath, QPen)
from PySide6.QtWidgets import QWidget

import save

# space around the puppet inside its window, in base-image pixels; the top has
# to be tall enough for hearts and Zzz to float up over the head, and the sides
# wide enough for the tongue, a fly, and the flag it can earn
MARGIN = (190, 400, 190, 44)      # left, top, right, bottom

COL_FLY = (40, 32, 24)
COL_HEART = (255, 110, 130)
COL_Z = (110, 140, 215)
COL_POLE = (120, 84, 50)
COL_FLAG = (226, 82, 76)
DRAG_SLACK = 6                   # pixels the mouse must travel before a press becomes a drag
HOLD_SLACK = 0.28                # ... or seconds it must be held


class LASTINPUTINFO(ctypes.Structure):
    _fields_ = [('cbSize', ctypes.c_uint), ('dwTime', ctypes.c_ulong)]


def user_idle_seconds():
    """Seconds since the user last touched the keyboard or mouse (0 where unknown)."""
    if sys.platform != 'win32':
        return 0.0
    info = LASTINPUTINFO(cbSize=ctypes.sizeof(LASTINPUTINFO), dwTime=0)
    if not ctypes.windll.user32.GetLastInputInfo(ctypes.byref(info)):
        return 0.0
    return max(0.0, (ctypes.windll.kernel32.GetTickCount() - info.dwTime) / 1000.0)


def set_click_through(widget, on):
    """Let the mouse fall through the window, leaving its other flags alone."""
    if sys.platform == 'win32' and QGuiApplication.platformName() != 'offscreen':
        user32 = ctypes.windll.user32
        hwnd = int(widget.winId())
        style = user32.GetWindowLongW(hwnd, -20)                     # GWL_EXSTYLE
        style = (style | 0x80020) if on else (style & ~0x20)         # WS_EX_LAYERED | WS_EX_TRANSPARENT
        user32.SetWindowLongW(hwnd, -20, style)
    else:
        widget.setWindowFlag(Qt.WindowTransparentForInput, on)
        widget.show()


def heart_path(x, y, s):
    path = QPainterPath(QPointF(x, y + s * 0.9))
    path.cubicTo(x - s * 1.3, y, x - s * 0.9, y - s * 0.9, x, y - s * 0.35)
    path.cubicTo(x + s * 0.9, y - s * 0.9, x + s * 1.3, y, x, y + s * 0.9)
    return path


def draw_fx(p, pet):
    """Hearts, Zzz and angry puffs, in screen pixels around the pet's feet."""
    for f in pet.fx:
        k = f['age'] / f['life']
        fade = 1.0 if k < 0.7 else (1.0 - k) / 0.3
        s = f['size'] * min(1.0, f['age'] / 0.15)
        if f['kind'] == 'heart':
            p.setPen(Qt.NoPen)
            p.setBrush(QColor(*COL_HEART, int(235 * fade)))
            p.drawPath(heart_path(f['x'], f['y'], s))
        elif f['kind'] == 'zzz':
            font = QFont('Microsoft YaHei')
            font.setPixelSize(max(6, int(s * 1.5)))
            font.setBold(True)
            text = QPainterPath()
            text.addText(QPointF(f['x'], f['y']), font, 'z' if int(pet.time / 1.7) % 2 else 'Z')
            p.setPen(Qt.NoPen)
            p.setBrush(QColor(*COL_Z, int(215 * fade)))
            p.drawPath(text)
        elif f['kind'] == 'puff':
            p.setPen(Qt.NoPen)
            p.setBrush(QColor(255, 255, 255, int(200 * fade)))
            p.drawEllipse(QPointF(f['x'], f['y']), s, s)


def draw_flag(p, pet, k):
    """The 奶家人 flag it plants beside itself once you have earned it."""
    h = pet.height
    x, top, wide, tall = 0.47 * h, -0.76 * h, 0.27 * h, 0.17 * h
    p.setPen(Qt.NoPen)
    p.setBrush(QColor(*COL_POLE))
    p.drawRect(QRectF(x - 0.012 * h, top, 0.024 * h, -top))
    p.setBrush(QColor(*COL_FLAG))
    p.drawRoundedRect(QRectF(x, top, wide, tall), 0.03 * h, 0.03 * h)
    font = QFont('Microsoft YaHei')
    font.setPixelSize(max(7, int(tall * 0.56)))
    font.setBold(True)
    p.setFont(font)
    p.setPen(QColor(255, 249, 235))
    p.drawText(QRectF(x, top, wide, tall), Qt.AlignCenter, '奶家人')


def draw_bow(p, pup, pet, k, opacity):
    """A mint bow tie under its chin."""
    y = (pup.info['mouth']['y'] + 0.085 * pup.h - pup.h) * k
    w, hgt = 0.085 * pet.height, 0.055 * pet.height
    knot = QPainterPath()
    knot.moveTo(-w, -hgt)
    knot.lineTo(-w * 0.2, 0.0)
    knot.lineTo(-w, hgt)
    knot.closeSubpath()
    knot.moveTo(w, -hgt)
    knot.lineTo(w * 0.2, 0.0)
    knot.lineTo(w, hgt)
    knot.closeSubpath()
    p.save()
    p.setOpacity(opacity)
    p.translate(0, y)
    p.setPen(QPen(QColor(70, 36, 14), max(1.2, 0.02 * pet.height), Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin))
    p.setBrush(QColor(96, 198, 162))
    p.drawPath(knot)
    p.setPen(Qt.NoPen)
    p.setBrush(QColor(63, 158, 126))
    p.drawEllipse(QPointF(0, 0), w * 0.32, hgt * 0.42)
    p.restore()


def draw_wand(p, pet, k, local):
    """The teaser: a little ball dangling from the top of the window on a string."""
    if not pet.wand or local is None:
        return
    r = 0.055 * pet.height
    x, y = local.x(), local.y()
    p.setPen(QPen(QColor(*COL_POLE), 1.4))
    p.setBrush(Qt.NoBrush)
    p.drawLine(QPointF(x, 0.0), QPointF(x, y))
    p.setPen(Qt.NoPen)
    p.setBrush(QColor(*COL_HEART))
    p.drawEllipse(QPointF(x, y), r, r)
    p.setBrush(QColor(255, 255, 255, 200))
    p.drawEllipse(QPointF(x - r * 0.32, y - r * 0.35), r * 0.3, r * 0.3)


def draw_focus(p, pet, k, plan):
    """The session over its head: a ring that empties, and the minutes left."""
    if plan is None or plan.mode == 'off':
        return
    h = pet.height
    cx, cy, r = 0.56 * h, -1.12 * h, 0.11 * h
    p.setRenderHint(QPainter.Antialiasing, True)
    p.setPen(Qt.NoPen)
    p.setBrush(QColor(255, 253, 246, 215))
    p.drawEllipse(QPointF(cx, cy), r, r)
    width = max(2.0, 0.035 * h)
    p.setPen(QPen(QColor(240, 230, 214), width))
    p.drawEllipse(QPointF(cx, cy), r * 0.78, r * 0.78)
    colour = QColor(96, 198, 162) if plan.mode == 'focus' else QColor(240, 166, 50)
    p.setPen(QPen(colour, width, Qt.SolidLine, Qt.RoundCap))
    p.drawArc(QRectF(cx - r * 0.78, cy - r * 0.78, r * 1.56, r * 1.56), 90 * 16,
              int(-plan.progress() * 360 * 16))
    font = QFont('Microsoft YaHei')
    font.setPixelSize(max(8, int(r * 0.8)))
    font.setBold(True)
    p.setFont(font)
    p.setPen(QColor(*COL_POLE))
    p.drawText(QRectF(cx - r, cy - r, 2 * r, 2 * r), Qt.AlignCenter, str(max(1, int(math.ceil(plan.left / 60.0)))))


def draw_frame(p, skins, pet, k):
    """The pet and everything around it; the painter already sits on the pet's feet.
    `skins` maps a skin name to that skin's poses (see rig.load_skins)."""
    h = pet.height
    if pet.fly is not None:                       # buzzes in front of the body, behind the tongue
        r = h * 0.018
        wing = r * 0.6 + abs(math.sin(pet.time * 60.0)) * r * 0.8
        p.setPen(Qt.NoPen)
        p.setBrush(QColor(255, 255, 255, 170))
        p.drawEllipse(QPointF(pet.fly.x - r, pet.fly.y - r), r * 0.8, wing)
        p.drawEllipse(QPointF(pet.fly.x + r, pet.fly.y - r), r * 0.8, wing)
        p.setBrush(QColor(*COL_FLY))
        p.drawEllipse(QPointF(pet.fly.x, pet.fly.y), r, r)
    skin = pet.stats.skin if pet.stats is not None else 'yellow'
    worn = pet.stats.worn if pet.stats is not None else ()
    poses = skins.get(skin) or skins['yellow']
    posed = pet.state in ('idle', 'hop', 'flick')      # at home on the ground, not carried or asleep
    if 'flag' in worn and posed:
        p.save()
        p.translate(0, pet.off_y)                  # the flag stays planted while it hops
        draw_flag(p, pet, k)
        p.restore()
    pose, _, _ = pet.pose()
    p.save()
    p.scale(k, k)
    pup = poses.get('stand')
    for name, opacity in pet.poses():              # two poses while it cross-fades between them
        found = poses.get(name) or skins['yellow'].get(name)
        if found is not None:
            p.setOpacity(opacity)
            found.draw(p, pose, unit=1.0 / k)
            if opacity > 0.5:
                pup = found
    p.restore()
    if 'bow' in worn and posed:
        draw_bow(p, pup, pet, k, 1.0)
    draw_fx(p, pet)


class HitMask:
    """The puppet's silhouette: decides what still counts as "on the pet"."""

    def __init__(self, path):
        self.img = QImage(path)

    def hit(self, bx, by):
        w, h = self.img.width(), self.img.height()
        for dx, dy in ((0, 0), (-9, 0), (9, 0), (0, -9), (0, 9)):
            x, y = int(bx + dx), int(by + dy)
            if 0 <= x < w and 0 <= y < h and self.img.pixelColor(x, y).alpha() >= 40:
                return True
        return False


class PetWindow(QWidget):
    def __init__(self, skins, pet, base_path):
        """`skins` maps skin names to poses (rig.load_skins); the yellow standing pose
        sizes the window and does the hit-testing."""
        super().__init__(None, Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint | Qt.Tool |
                         Qt.WindowDoesNotAcceptFocus)
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.setAttribute(Qt.WA_ShowWithoutActivating)
        self.setMouseTracking(True)
        self.setWindowTitle('奶蛙桌宠')
        self.skins, self.pet = skins, pet
        self.pup = skins['yellow']['stand']
        self.hit = HitMask(base_path)
        self.plan = None                 # the focus timer, once the host hands it over
        self.canvas = (self.pup.w + MARGIN[0] + MARGIN[2], self.pup.h + MARGIN[1] + MARGIN[3])
        self.pass_through = None
        self.pressed = None                # (moment, position, part) of the current press
        self.grabbed = False
        self.cursor_src = QCursor.pos      # where the mouse is; tests swap in their own
        self.on_menu = None                # called with a global point on right-click
        self.on_drop = None                # called after a drag ends
        self.sync()
        self.watch = QTimer(self)
        self.watch.timeout.connect(self._watch)
        self.watch.start(30)

    def cursor(self):
        """The mouse as a world point."""
        p = self.cursor_src()
        return (p.x(), p.y())

    def sync(self):
        """Size to the pet's scale and move so its feet land on its world position."""
        k = self.pet.k
        self.resize(int(round(self.canvas[0] * k)), int(round(self.canvas[1] * k)))
        left = self.pet.x + self.pet.off_x - (MARGIN[0] + self.pup.w / 2.0) * k
        top = self.pet.y + self.pet.off_y - (MARGIN[1] + self.pup.h) * k
        pos = (int(round(left)), int(round(top)))
        if pos != (self.x(), self.y()):
            self.move(*pos)

    def part(self, pt):
        """'head', 'body' or None for a global point."""
        local = self.mapFromGlobal(QPointF(pt[0], pt[1]))
        if not self.hit.hit(local.x() / self.pet.k - MARGIN[0], local.y() / self.pet.k - MARGIN[1]):
            return None
        return self.pet.part_at(pt[0], pt[1]) or 'body'

    def _watch(self):
        """30 times a second: hand the mouse back unless it is on the pet."""
        pt = self.cursor()
        if self.pressed is not None:
            t0, p0, _ = self.pressed
            moved = math.hypot(pt[0] - p0[0], pt[1] - p0[1]) > DRAG_SLACK
            if not self.grabbed and (moved or time.monotonic() - t0 > HOLD_SLACK):
                self.grabbed = True
                self.pet.grab(pt)
        elif self.pet.state == 'drag':      # the button went missing (alt-tab, another screen)
            self.pet.release()
            self._dropped()
        else:
            self.pet.hover(0.03, pt)
            want = self.part(pt) is None
            if want != self.pass_through:
                self.pass_through = want
                set_click_through(self, want)
                if os.environ.get('NAIWA_DEBUG_WATCH'):          # set it to see why it decides what it does
                    local = self.mapFromGlobal(QPointF(pt[0], pt[1]))
                    save.append_log('state=%-5s off=(%.0f,%.0f) win=(%d,%d) cursor=(%.0f,%.0f) local=(%.0f,%.0f) '
                                    'base=(%.0f,%.0f) click-through=%s\n'
                                    % (self.pet.state, self.pet.off_x, self.pet.off_y, self.x(), self.y(),
                                       pt[0], pt[1], local.x(), local.y(),
                                       local.x() / self.pet.k - MARGIN[0], local.y() / self.pet.k - MARGIN[1], want),
                                    'watch.log')

    def _dropped(self):
        if self.on_drop:
            self.on_drop()

    # -------------------------------------------------------------- mouse ----
    def mousePressEvent(self, e):
        if e.button() == Qt.RightButton:
            if self.on_menu:
                self.on_menu(e.globalPosition().toPoint())
            return
        if e.button() != Qt.LeftButton:
            return
        pt = (e.globalPosition().x(), e.globalPosition().y())
        part = self.part(pt)
        if part is not None:
            self.pressed = (time.monotonic(), pt, part)
            self.grabbed = False

    def mouseReleaseEvent(self, e):
        if e.button() != Qt.LeftButton or self.pressed is None:
            return
        _, _, part = self.pressed
        self.pressed = None
        if self.grabbed:
            self.grabbed = False
            self.pet.release()
            self._dropped()
        else:
            self.pet.click(part)

    # -------------------------------------------------------------- paint ----
    def paintEvent(self, _):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing, True)
        p.setRenderHint(QPainter.SmoothPixmapTransform, True)
        k = self.pet.k
        p.translate((MARGIN[0] + self.pup.w / 2.0) * k, (MARGIN[1] + self.pup.h) * k)
        draw_frame(p, self.skins, self.pet, k)
        draw_focus(p, self.pet, k, self.plan)
        local = self.mapFromGlobal(QPointF(*self.cursor()))
        if self.rect().contains(local.toPoint()):
            p.save()
            p.translate(-(MARGIN[0] + self.pup.w / 2.0) * k, -(MARGIN[1] + self.pup.h) * k)
            draw_wand(p, self.pet, k, local)
            p.restore()
