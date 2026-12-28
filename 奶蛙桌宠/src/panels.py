"""The little windows around the pet: a snack on the desk, and three cards —
its status, the emote album, and the board for focus sessions and to-dos."""
import math
import os

from PySide6.QtCore import QPointF, Qt, QTimer
from PySide6.QtGui import QBitmap, QColor, QFont, QFontMetricsF, QImage, QPainter, QPixmap
from PySide6.QtWidgets import (QComboBox, QDialog, QFrame, QGridLayout, QHBoxLayout, QLabel, QLineEdit,
                               QListWidget, QListWidgetItem, QProgressBar, QPushButton, QToolButton,
                               QVBoxLayout, QWidget)

import chat
import focus
import stats

COL_BG = (255, 253, 246)
COL_EDGE = (94, 60, 30)
COL_EDGE2 = (132, 84, 40)
COL_TEXT = (74, 55, 38)
COL_MUTED = (151, 124, 92)
BAR_COLORS = {'hunger': (240, 166, 50), 'mood': (255, 130, 158), 'energy': (96, 198, 162)}

# file stem under assets/emotes -> the mood that lights it up, or the bond level that does
ALBUM = [
    ('奶蛙-露齿大笑', 'laugh'), ('奶蛙-双V吐舌', 'happy'), ('奶蛙-吐舌比心', 'love'),
    ('奶蛙-气鼓鼓', 'angry'), ('奶蛙-微愠', 'sulky'), ('奶蛙-疑惑', 'confused'),
    ('奶蛙-红晕托颌', 'sleepy'), ('奶蛙-蹲坐托腮', 'sleep'), ('奶蛙-点鼻', 'lick'),
    ('奶蛙-侧立', 'hop'), ('奶蛙-托腮', 'drag'),
] + [('奶蛙-表情-%02d' % (i + 1), 2 + i // 2) for i in range(21)]

STYLE = """
QFrame#card {{ background: {bg}; border: 2px solid {edge}; border-radius: 16px; }}
QLabel {{ color: {text}; font-family: 'Microsoft YaHei'; }}
QProgressBar {{ background: {track}; border: none; border-radius: 6px; height: 12px; }}
QProgressBar::chunk {{ background: {bar}; border-radius: 6px; }}
QPushButton, QToolButton {{ background: {edge}; color: {bg}; border: none; border-radius: 10px;
                           padding: 5px 12px; font-family: 'Microsoft YaHei'; }}
QPushButton:hover, QToolButton:hover {{ background: {edge2}; }}
QToolButton:checked {{ background: {mint}; color: {text}; }}
QToolButton:disabled {{ background: {track}; color: {muted}; }}
QLineEdit, QListWidget {{ background: #fff8ec; border: 2px solid {track}; border-radius: 8px;
                         color: {text}; font-family: 'Microsoft YaHei'; }}
QLineEdit {{ padding: 5px 8px; }}
QListWidget::item {{ padding: 3px 2px; }}
"""


def _rgb(c):
    return '#%02x%02x%02x' % c


def card_style(bar=(200, 200, 200)):
    return STYLE.format(bg=_rgb(COL_BG), edge=_rgb(COL_EDGE), edge2=_rgb(COL_EDGE2), text=_rgb(COL_TEXT),
                        muted=_rgb(COL_MUTED), track='#f0e6d6', bar=_rgb(bar), mint='#60c6a2')


def _dimmed(source):
    """A grey, faint copy of a pixmap that keeps its transparency: an emote still waiting."""
    img = source.toImage().convertToFormat(QImage.Format_ARGB32)
    grey = QPixmap.fromImage(img.convertToFormat(QImage.Format_Grayscale8).convertToFormat(QImage.Format_ARGB32))
    grey.setMask(QBitmap.fromImage(img.createAlphaMask()))
    out = QPixmap(grey.size())
    out.fill(Qt.transparent)
    p = QPainter(out)
    p.setOpacity(0.4)
    p.drawPixmap(0, 0, grey)
    p.end()
    return out


def _muted(text=''):
    label = QLabel(text)
    label.setStyleSheet('color: %s; font-size: 12px;' % _rgb(COL_MUTED))
    return label


class Snack(QWidget):
    """A piece of food sitting on the desk, bobbing a little so you notice it."""

    def __init__(self, glyph, size, at):
        super().__init__(None, Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint | Qt.Tool |
                         Qt.WindowTransparentForInput)
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.setAttribute(Qt.WA_ShowWithoutActivating)
        self.glyph, self.size, self.born = glyph, size, 0.0
        self.font = QFont('Segoe UI Emoji')
        self.font.setPixelSize(int(size * 0.72))
        self.setFixedSize(size, size)
        self.move(at[0] - size // 2, at[1] - size)
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.tick)
        self.timer.start(40)
        self.show()

    def tick(self):
        self.born += 0.04
        self.update()

    def paintEvent(self, _):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing, True)
        p.setPen(Qt.NoPen)
        p.setBrush(QColor(60, 40, 20, 50))
        p.drawEllipse(QPointF(self.size / 2.0, self.size * 0.93), self.size * 0.26, self.size * 0.05)
        box = QFontMetricsF(self.font).boundingRect(self.glyph)      # measured from the baseline
        lift = abs(math.sin(self.born * 3.2)) * self.size * 0.05
        p.setFont(self.font)                   # a colour glyph: drawText keeps its colours, drawPath would not
        p.setPen(QColor(0, 0, 0))               # ... but NoPen, left over from the shadow, would draw nothing
        p.drawText(QPointF((self.size - box.width()) / 2.0 - box.left(), self.size * 0.86 - box.bottom() - lift),
                   self.glyph)


class Card(QWidget):
    """A frameless, always-on-top card that you can drag by its background."""

    def __init__(self, title):
        super().__init__(None, Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint | Qt.Tool)
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.setWindowTitle(title)
        self.drag_at = None
        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        self.card = QFrame(objectName='card')
        self.card.setStyleSheet(card_style())
        outer.addWidget(self.card)
        self.box = QVBoxLayout(self.card)
        self.box.setContentsMargins(16, 12, 16, 14)
        self.box.setSpacing(6)

    def heading(self, text, note=''):
        """A bold title with an optional note on the right; returns both labels."""
        title = QLabel(text)
        font = QFont('Microsoft YaHei', 12)
        font.setBold(True)
        title.setFont(font)
        side = _muted(note)
        side.setFont(title.font())
        side.setStyleSheet('')
        row = QHBoxLayout()
        row.addWidget(title)
        row.addStretch(1)
        row.addWidget(side)
        self.box.addLayout(row)
        return title, side

    # -------------------------------------------------------------- moving ----
    def _grabbable(self, widget):
        return widget is self.card or isinstance(widget, QLabel)

    def mousePressEvent(self, e):
        if e.button() == Qt.LeftButton and self._grabbable(self.childAt(e.position().toPoint())):
            self.drag_at = e.globalPosition().toPoint() - self.frameGeometry().topLeft()

    def mouseMoveEvent(self, e):
        if self.drag_at is not None:
            self.move(e.globalPosition().toPoint() - self.drag_at)

    def mouseReleaseEvent(self, _):
        self.drag_at = None


class StatusCard(Card):
    """Needs, bond level and the buttons you reach for most."""

    def __init__(self, actions):
        """`actions` maps a name to what it calls: feed(where to open the menu), wand(on), nap()."""
        super().__init__('奶蛙')
        self.actions = actions
        self.title, self.level = self.heading('奶蛙')

        self.bond = QProgressBar()
        self.bond.setTextVisible(True)
        self.bond.setStyleSheet(card_style(COL_EDGE))
        self.box.addWidget(self.bond)

        self.bars = {}
        for key, label in stats.STAT_LABELS:
            bar = QProgressBar()
            bar.setRange(0, 100)
            bar.setStyleSheet(card_style(BAR_COLORS[key]))
            self.bars[key] = bar
            name = QLabel(label)
            name.setFixedWidth(34)
            line = QHBoxLayout()
            line.addWidget(name)
            line.addWidget(bar)
            self.box.addLayout(line)

        self.counts = _muted()
        self.box.addWidget(self.counts)

        buttons = QHBoxLayout()
        buttons.setSpacing(6)
        self.feed_btn = QPushButton('喂食')
        self.feed_btn.clicked.connect(
            lambda: actions['feed'](self.feed_btn.mapToGlobal(self.feed_btn.rect().bottomLeft())))
        self.wand_btn = QPushButton('逗蛙棒')
        self.wand_btn.setCheckable(True)
        self.wand_btn.toggled.connect(actions['wand'])
        self.nap_btn = QPushButton('哄它睡觉')
        self.nap_btn.clicked.connect(lambda: actions['nap']())
        self.album_btn = QPushButton('表情图鉴')
        self.album_btn.clicked.connect(lambda: actions['album']())
        self.board_btn = QPushButton('专注与待办')
        self.board_btn.clicked.connect(lambda: actions['board']())
        for btn in (self.feed_btn, self.wand_btn, self.nap_btn, self.album_btn, self.board_btn):
            buttons.addWidget(btn)
        self.box.addLayout(buttons)

        self.dress = QHBoxLayout()
        self.dress.setSpacing(6)
        self.box.addLayout(self.dress)
        self.box.addStretch(1)

    def _grabbable(self, widget):
        return super()._grabbable(widget) or isinstance(widget, QProgressBar)

    # ------------------------------------------------------------- content ----
    def dress_as(self, buttons):
        """(name, label, checked, callback) per toggle: the accessories and skins it has earned."""
        while self.dress.count():
            old = self.dress.takeAt(0).widget()          # the last item is a spacer, not a button
            if old is not None:
                old.deleteLater()
        for name, label, checked, callback in buttons:
            btn = QToolButton(text=label, checkable=True)
            btn.setChecked(checked)
            btn.toggled.connect(lambda on, name=name, callback=callback: callback(name, on))
            self.dress.addWidget(btn)
        self.dress.addStretch(1)
        self.adjustSize()

    def refresh(self, buddy):
        st = buddy.stats
        if st is None:
            return
        for key, bar in self.bars.items():
            bar.setValue(int(round(st.needs[key])))
        top = stats.LEVELS[st.level] if st.level < len(stats.LEVELS) else stats.LEVELS[-1] + 1
        lo = stats.LEVELS[st.level - 1]
        self.level.setText('Lv.%d' % st.level)
        self.bond.setRange(int(lo), int(top))
        self.bond.setValue(int(min(st.bond, top)))
        self.bond.setFormat('亲密度 Lv.%d  %%p%%' % st.level)      # %p% is the bar's own placeholder
        self.counts.setText('吃过 %d 只苍蝇 · 喂了 %d 回 · 摸了 %d 下' % (
            st.counts['flies'], st.counts['fed'], st.counts['pats']))
        self.nap_btn.setText('叫醒它' if buddy.state == 'sleep' else '哄它睡觉')
        if self.wand_btn.isChecked() != buddy.wand:
            self.wand_btn.setChecked(buddy.wand)


class Album(Card):
    """The emotes it has shown; the rest wait for a mood or a bond level."""

    def __init__(self, folder):
        super().__init__('奶蛙的表情图鉴')
        self.heading('表情图鉴')
        self.progress = _muted()
        self.box.addWidget(self.progress, 0, Qt.AlignRight)

        self.pictures, self.bright, self.faint = [], [], []
        grid = QGridLayout()
        grid.setSpacing(8)
        for i, (stem, _) in enumerate(ALBUM):
            picture = QLabel()
            picture.setFixedSize(78, 78)
            picture.setAlignment(Qt.AlignCenter)
            path = os.path.join(folder, stem + '.png')
            if os.path.exists(path):
                source = QPixmap(path).scaled(72, 72, Qt.KeepAspectRatio, Qt.SmoothTransformation)
                self.bright.append(source)
                self.faint.append(_dimmed(source))
            else:
                picture.setText('?')
                self.bright.append(None)
                self.faint.append(None)
            self.pictures.append(picture)
            grid.addWidget(picture, i // 8, i % 8)
        self.box.addLayout(grid)
        self.box.addWidget(QLabel('见过它的每种心情、和它更亲，就会一张张点亮。'))
        close_btn = QPushButton('收起')
        close_btn.clicked.connect(self.hide)
        tail = QHBoxLayout()
        tail.addStretch(1)
        tail.addWidget(close_btn)
        self.box.addLayout(tail)

    def refresh(self, st):
        """Light what it has earned; the rest is shown greyed out."""
        lit = 0
        for picture, bright, faint, (stem, key) in zip(self.pictures, self.bright, self.faint, ALBUM):
            on = (key in st.seen) if isinstance(key, str) else (st.level >= key)
            lit += on
            if bright is not None:
                picture.setPixmap(bright if on else faint)
            if isinstance(key, str):
                picture.setToolTip(stem.replace('奶蛙-', '') if on else '等它出现这个表情')
            else:
                picture.setToolTip(stem.replace('奶蛙-', '表情 ') if on else '亲密度到 Lv.%d 点亮' % key)
        self.progress.setText('%d / %d' % (lit, len(ALBUM)))


class Board(Card):
    """The focus timer and the to-do board."""

    def __init__(self, actions):
        """`actions` maps a name to what it calls: focus(minutes), break_(), stop(), add(text),
        toggle(row), remove(row)."""
        super().__init__('奶蛙 · 专注与待办')
        self.actions, self.shown = actions, None
        self.heading('专注与待办')
        self.clock = QLabel('')
        self.clock.setAlignment(Qt.AlignCenter)
        self.clock.setStyleSheet('font-size: 22px; font-weight: bold; padding: 4px;')
        self.box.addWidget(self.clock)

        run = QHBoxLayout()
        run.setSpacing(6)
        self.focus_btn = QPushButton('开始专注 %d 分钟' % focus.FOCUS_MIN)
        self.focus_btn.clicked.connect(lambda: actions['focus'](focus.FOCUS_MIN))
        self.break_btn = QPushButton('休息 %d 分钟' % focus.BREAK_MIN)
        self.break_btn.clicked.connect(lambda: actions['break_']())
        self.stop_btn = QPushButton('停止')
        self.stop_btn.clicked.connect(lambda: actions['stop']())
        for btn in (self.focus_btn, self.break_btn, self.stop_btn):
            run.addWidget(btn)
        self.box.addLayout(run)

        entry = QHBoxLayout()
        self.text = QLineEdit()
        self.text.setPlaceholderText('记一件要做的事，回车添加')
        self.text.returnPressed.connect(self._add)
        add_btn = QPushButton('添加')
        add_btn.clicked.connect(self._add)
        entry.addWidget(self.text, 1)
        entry.addWidget(add_btn)
        self.box.addLayout(entry)

        self.list = QListWidget()
        self.list.setFixedHeight(150)
        self.list.itemChanged.connect(self._changed)
        self.box.addWidget(self.list)

        foot = QHBoxLayout()
        self.summary = _muted()
        self.summary.setWordWrap(True)
        self.clear_btn = QPushButton('删除选中')
        self.clear_btn.clicked.connect(self._remove)
        foot.addWidget(self.summary, 1)
        foot.addWidget(self.clear_btn)
        self.box.addLayout(foot)

    # -------------------------------------------------------------- the list ----
    def _add(self):
        if self.actions['add'](self.text.text()):
            self.text.clear()

    def _changed(self, item):
        self.actions['toggle'](self.list.row(item))

    def _remove(self):
        self.actions['remove'](self.list.currentRow())

    def refresh(self, plan):
        if plan.mode == 'off':
            self.clock.setText('还没开始')
        else:
            self.clock.setText('%s · 还剩 %d 分钟' % (
                '专注中' if plan.mode == 'focus' else '休息中', int(math.ceil(plan.left / 60.0))))
        self.focus_btn.setEnabled(plan.mode == 'off')
        self.break_btn.setEnabled(plan.mode == 'off')
        self.stop_btn.setEnabled(plan.mode != 'off')
        self.summary.setText(plan.summary())
        if self.shown != plan.version:
            self.shown = plan.version
            self.list.blockSignals(True)              # redrawing must not count as ticking things
            self.list.clear()
            for todo in plan.todos:
                item = QListWidgetItem(todo['text'])
                item.setFlags(Qt.ItemIsEnabled | Qt.ItemIsUserCheckable)
                item.setCheckState(Qt.Checked if todo['done'] else Qt.Unchecked)
                self.list.addItem(item)
            self.list.blockSignals(False)


class ChatPanel(Card):
    """Talking to the pet: what you said, what it said back, and the way into its settings."""

    def __init__(self, actions):
        """`actions` maps a name to what it calls: send(text), settings()."""
        super().__init__('奶蛙 · 聊天')
        self.actions = actions
        self.heading('和奶蛙聊天')
        self.state = _muted()
        self.box.addWidget(self.state, 0, Qt.AlignRight)
        self.log = QListWidget()
        self.log.setFixedHeight(240)
        self.box.addWidget(self.log)
        row = QHBoxLayout()
        self.text = QLineEdit()
        self.text.setPlaceholderText('跟奶蛙说点什么，回车发送')
        self.text.returnPressed.connect(self._send)
        send_btn = QPushButton('发送')
        send_btn.clicked.connect(self._send)
        gear = QPushButton('设置')
        gear.clicked.connect(lambda: actions['settings']())
        row.addWidget(self.text, 1)
        row.addWidget(send_btn)
        row.addWidget(gear)
        self.box.addLayout(row)

    def note(self, text):
        self.state.setText(text)

    def line(self, who, text):
        self.log.addItem(('我：' if who == 'user' else '奶蛙：') + text)
        self.log.scrollToBottom()

    def _send(self):
        text = self.text.text().strip()
        if text:
            self.actions['send'](text)
            self.text.clear()


class ChatSettings(QDialog):
    """Where its brain lives: an OpenAI-compatible address, a model and a key."""

    def __init__(self, current):
        super().__init__(None)
        self.setWindowTitle('奶蛙 · 聊天设置')
        self.setMinimumWidth(480)
        # the labels, fields and buttons borrow the card's look; the dialog itself is the card
        self.setStyleSheet(card_style() + '\nQDialog { background: %s; } QLineEdit { padding: 5px 8px; }'
                           % _rgb(COL_BG))
        box = QVBoxLayout(self)
        row = QHBoxLayout()
        name = QLabel('服务商')
        name.setFixedWidth(64)
        self.preset = QComboBox()
        self.preset.addItem('自定义', '')
        for title, url in chat.PRESETS:
            self.preset.addItem(title, url)
        self.preset.currentIndexChanged.connect(lambda i: self.base.setText(self.preset.itemData(i)))
        row.addWidget(name)
        row.addWidget(self.preset, 1)
        box.addLayout(row)
        self.base = QLineEdit(current.get('base', ''))
        self.base.setPlaceholderText('https://…/v1')
        self.model = QLineEdit(current.get('model', ''))
        self.model.setPlaceholderText('服务商给的模型名')
        self.key = QLineEdit(current.get('key', ''))
        self.key.setPlaceholderText('API Key')
        self.key.setEchoMode(QLineEdit.EchoMode.Password)
        for title, field in (('接口地址', self.base), ('模型', self.model), ('API Key', self.key)):
            line = QHBoxLayout()
            name = QLabel(title)
            name.setFixedWidth(64)
            line.addWidget(name)
            line.addWidget(field, 1)
            box.addLayout(line)
        hint = QLabel('Key 只存在你自己电脑的 config.json 里。没填的话，奶蛙只会呱。\n'
                      '支持任何「OpenAI 兼容」的接口：智谱、DeepSeek、本机的 Ollama 都可以。')
        hint.setWordWrap(True)
        hint.setStyleSheet('color: %s; font-size: 12px;' % _rgb(COL_MUTED))
        box.addWidget(hint)
        buttons = QHBoxLayout()
        buttons.addStretch(1)
        cancel = QPushButton('取消')
        cancel.clicked.connect(self.reject)
        ok = QPushButton('保存')
        ok.clicked.connect(self.accept)
        buttons.addWidget(cancel)
        buttons.addWidget(ok)
        box.addLayout(buttons)

    def values(self):
        return dict(base=self.base.text().strip(), model=self.model.text().strip(), key=self.key.text().strip())
