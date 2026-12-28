"""Speech bubbles: a small click-through window that parks above the pet's head."""
import math

from PySide6.QtCore import QPointF, QRectF, Qt, QTimer
from PySide6.QtGui import QColor, QFont, QFontMetricsF, QPainter, QPainterPath, QPen
from PySide6.QtWidgets import QApplication, QWidget

COL_BG = (255, 253, 246)
COL_EDGE = (94, 60, 30)
COL_TEXT = (74, 55, 38)

PAD_X, PAD_Y, TAIL, MARGIN = 14.0, 9.0, 13.0, 6.0


class Bubble(QWidget):
    def __init__(self):
        super().__init__(None, Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint | Qt.Tool |
                         Qt.WindowTransparentForInput)
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.setAttribute(Qt.WA_ShowWithoutActivating)
        self.text = ''
        self.full = ''              # what is being said, a character at a time
        self.font = QFont('Microsoft YaHei', 10)
        self.tail_x = 0.0           # where the tail sits, in window pixels
        self.tail_up = False        # the pet is below the bubble
        self.timer = QTimer(self)   # how long a finished bubble stays up
        self.timer.timeout.connect(self.hide)
        self.chars = QTimer(self)   # the typewriter
        self.chars.timeout.connect(self._next)

    def say(self, text, anchor, seconds=3.0):
        """Show `text` at once, with the tail tip on `anchor` (the top of the pet's head)."""
        self._place(text, anchor)
        self.text = text
        self.update()
        self.timer.start(int(seconds * 1000))

    def type(self, text, anchor, seconds=3.0):
        """Show a line one character at a time, as if it is being said just now."""
        self._place(text, anchor)              # sized for the whole line, so it never re-fits
        self.timer.stop()
        self.full, self.shown = text, 0
        self.chars.stop()
        self.chars.start(max(30, int(seconds * 1000 / max(1, len(text)))))
        self._next()

    def _next(self):
        self.shown += 1
        self.text = self.full[:self.shown]
        self.update()
        if self.shown >= len(self.full):
            self.chars.stop()
            self.timer.start(2500)

    def _place(self, text, anchor):
        """Size the bubble for `text` and put it over `anchor`, keeping it on screen."""
        self.text = text
        metrics = QFontMetricsF(self.font)
        lines = text.split('\n')
        width = max(metrics.horizontalAdvance(line) for line in lines) + PAD_X * 2
        height = len(lines) * metrics.height() + PAD_Y * 2
        self.resize(int(math.ceil(width)) + MARGIN * 2, int(math.ceil(height)) + TAIL + MARGIN * 2)

        screen = QApplication.screenAt(anchor.toPoint()) or QApplication.primaryScreen()
        area = screen.availableGeometry()
        left = min(max(anchor.x() - self.width() / 2, area.left() + 4), area.right() - self.width() - 3)
        self.tail_up = anchor.y() - self.height() < area.top() + 4        # no room above: hang below
        top = (anchor.y() - MARGIN + TAIL) if self.tail_up else (anchor.y() - self.height())
        self.tail_x = min(max(anchor.x() - left, MARGIN + 16), self.width() - MARGIN - 16)
        self.move(int(left), int(top))
        self.show()

    def hideEvent(self, _):
        self.chars.stop()         # put away mid-sentence: stop typing into it

    def paintEvent(self, _):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing, True)
        body = QRectF(MARGIN, MARGIN, self.width() - MARGIN * 2, self.height() - MARGIN * 2 - TAIL)
        shape = QPainterPath()
        shape.addRoundedRect(body, 14, 14)
        base, tip = (body.top(), body.top() - TAIL) if self.tail_up else (body.bottom(), body.bottom() + TAIL)
        tail = QPainterPath()
        tail.moveTo(self.tail_x - 9, base)
        tail.lineTo(self.tail_x + 9, base)
        tail.lineTo(self.tail_x, tip)
        tail.closeSubpath()
        p.setPen(QPen(QColor(*COL_EDGE), 2))
        p.setBrush(QColor(*COL_BG))
        p.drawPath(shape.united(tail))
        p.setFont(self.font)
        p.setPen(QColor(*COL_TEXT))
        p.drawText(body.adjusted(PAD_X, PAD_Y, -PAD_X, -PAD_Y), Qt.AlignCenter, self.text)
