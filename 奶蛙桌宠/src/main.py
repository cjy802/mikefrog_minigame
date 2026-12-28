"""奶蛙桌宠 — a desktop pet starring 奶蛙.

Run:                        python main.py
Preview sheet (no window):  python main.py --preview
Staged frames:              python main.py --shots
Self-test (offscreen):      python main.py --selftest 600
Smoke test (real window):   python main.py --seconds 5
"""
import argparse
import datetime
import os
import random
import sys
import time
import traceback

os.environ.setdefault('PYGAME_HIDE_SUPPORT_PROMPT', 'hide')      # before pygame is imported

from PySide6.QtCore import QEventLoop, QPoint, QPointF, QLockFile, Qt, QTimer, QUrl
from PySide6.QtGui import QActionGroup, QDesktopServices, QIcon
from PySide6.QtNetwork import QNetworkAccessManager, QNetworkRequest
from PySide6.QtWidgets import QApplication, QDialog, QMenu, QSystemTrayIcon

import audio
import chat
import focus
import panels
import rig
import save
import stats
from bubble import Bubble
from pet import Pet
from window import PetWindow, user_idle_seconds


# ---------------------------------------------------------------- paths ----
def res_path(*parts):
    base = getattr(sys, '_MEIPASS', None)
    if base is None:
        base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    return os.path.join(base, *parts)


def project_dir():
    """The folder the pet lives in: next to the exe once frozen, the project folder otherwise."""
    if getattr(sys, 'frozen', False):
        return os.path.dirname(sys.executable)
    return os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


# ------------------------------------------------------------------ app ----
class PetApp:
    """Everything the running pet owns: the pet, its windows, the tray and the frame loop."""

    def __init__(self, app, cfg=None, persist=True):
        self.app = app
        self.persist = persist
        self.cfg = dict(save.DEFAULTS if cfg is None else cfg)
        self.skins = rig.load_skins(res_path('assets'))
        self.pup = self.skins['yellow']['stand']
        screen = QApplication.screenAt(self.saved) if self.saved is not None else None
        area = (screen or QApplication.primaryScreen()).availableGeometry()
        size = save.height_for(self.cfg['size'])
        self.buddy = Pet((area.left(), area.top(), area.right() + 1, area.bottom() + 1), size,
                         (self.pup.w, self.pup.h), seed=random.randrange(1 << 30))
        if self.saved is not None:
            self.buddy.x = min(max(self.saved.x(), area.left() + size * 0.25), area.right() + 1 - size * 0.25)
        self.buddy.pose_set = tuple(self.skins['yellow'])
        record = save.load('save.json', {})
        self.buddy.stats = stats.Stats.load(record)        # settles the time you were away
        self._apply_unlocks()
        self.plan = focus.Planner.load(record.get('plan') if isinstance(record, dict) else None)
        self.chat = chat.Chat(self.cfg.get('chat'))        # its voice, once you give it a model
        known = record.get('memory') if isinstance(record, dict) else None
        self.chat.memory += [m for m in known if isinstance(m, str)][:chat.NOTES] if isinstance(known, list) else []
        if isinstance(record.get('at'), (int, float)) and time.time() - record['at'] > 3600.0:
            self.buddy.say('greet')
        self.sound = audio.start()
        self.sound.muted = bool(self.cfg['mute'])
        self.bubble = Bubble()
        self.win = PetWindow(self.skins, self.buddy, res_path('assets', 'pet', 'base.png'))
        self.win.plan = self.plan              # for the focus ring over its head
        self.snacks = {}                       # a snack on the desk -> the window showing it
        self.card = self.album = self.board = self.chat_panel = None
        self.net = QNetworkAccessManager()     # only ever talks to the model you name
        self.chat_busy = False
        self.menu, self.food_menu = QMenu(), QMenu()
        self._fill_menu()
        self.tray = QSystemTrayIcon(QIcon(res_path('assets', 'icon.ico')), app)
        self.tray.setToolTip('奶蛙桌宠 · 点一下打个招呼')
        self.tray.setContextMenu(self.menu)
        self.tray.activated.connect(self._tray_clicked)
        self.tray.show()
        self.win.on_menu = self.menu.popup
        self.win.on_drop = self.dropped
        self.win.show()
        self.clock = dict(last=time.monotonic(), idle_at=0.0, idle=0.0, state='', save=0.0)

    @property
    def saved(self):
        """Where it stood last time, if the config still holds a usable point."""
        try:
            return None if self.cfg.get('x') is None else QPoint(int(self.cfg['x']), int(self.cfg['y']))
        except (TypeError, ValueError):
            return None

    # --------------------------------------------------------------- menu ----
    def _fill_menu(self):
        buddy, menu = self.buddy, self.menu
        menu.addAction('和奶蛙打个招呼').triggered.connect(lambda: buddy.greet())
        self.nap = menu.addAction('哄它睡觉')
        self.nap.triggered.connect(self.toggle_nap)
        self.food_menu.setTitle('喂食')
        for i, (name, glyph, _) in enumerate(stats.FOODS):
            act = self.food_menu.addAction('%s %s' % (glyph, name))
            act.triggered.connect(lambda _, i=i: self.feed(i))
        menu.addMenu(self.food_menu)
        self.wand_act = menu.addAction('逗蛙棒')
        self.wand_act.setCheckable(True)
        self.wand_act.toggled.connect(self.set_wand)
        self.focus_act = menu.addAction('专注 %d 分钟' % focus.FOCUS_MIN)
        self.focus_act.setCheckable(True)
        self.focus_act.toggled.connect(self.start_focus)
        menu.addAction('状态').triggered.connect(self.show_card)
        menu.addAction('专注与待办').triggered.connect(self.show_board)
        menu.addAction('和奶蛙聊天').triggered.connect(self.show_chat)
        self._playground(menu)
        menu.addSeparator()
        mute = menu.addAction('静音')
        mute.setCheckable(True)
        mute.setChecked(bool(self.cfg['mute']))
        mute.toggled.connect(self.set_mute)
        sizes = menu.addMenu('大小')
        group = QActionGroup(sizes)
        for name, _ in save.SIZES:
            act = sizes.addAction(name)
            act.setCheckable(True)
            act.setChecked(name == self.cfg['size'])
            group.addAction(act)
            act.triggered.connect(lambda _, name=name: self.set_size(name))
        menu.addSeparator()
        self.boot_act = menu.addAction('开机自启' if getattr(sys, 'frozen', False) else '开机自启（打包成 exe 后可用）')
        self.boot_act.setCheckable(True)
        self.boot_act.setChecked(save.autostart())
        self.boot_act.setEnabled(getattr(sys, 'frozen', False))
        self.boot_act.toggled.connect(self.set_autostart)
        menu.addSeparator()
        menu.addAction('退出').triggered.connect(self.quit)

    # -------------------------------------------------------------- bonds ----
    def _apply_unlocks(self):
        """What the bond level has earned: tricks, accessories, skins."""
        buddy, st = self.buddy, self.buddy.stats
        self.kinds = {kind for kind, _ in st.unlocked()}
        buddy.can_trick = 'trick' in self.kinds
        buddy.gift_hearts = 'hearts' in self.kinds
        if st.skin not in self.skins:
            st.skin = 'yellow'
        st.worn &= self.kinds

    def _level_up(self, level):
        self._apply_unlocks()
        earned = [label for lv, (_, label) in stats.UNLOCKS.items() if lv == level]
        if earned:
            self.bubble.say('解锁了%s，呱！' % earned[0], QPointF(*self.buddy.head_top()), 4.0)
            self.tray.showMessage('奶蛙桌宠', '亲密度升到 Lv.%d，解锁了%s' % (level, earned[0]))
        self.store()

    def _dress(self):
        """The accessory and skin toggles, and only for what it has earned."""
        st, out = self.buddy.stats, []
        for kind in ('flag', 'bow'):
            if kind in self.kinds:
                out.append((kind, stats.UNLOCK_LABEL[kind], kind in st.worn, self.wear))
        if 'skin' in self.kinds:
            out.append(('yellow', '黄色', st.skin == 'yellow', self.wear))
            for level, (kind, label) in sorted(stats.UNLOCKS.items()):
                if kind == 'skin' and level <= st.level:
                    name = stats.SKIN_FOR[label]
                    out.append((name, label.replace('皮肤', ''), st.skin == name, self.wear))
        self.card.dress_as(out)

    def wear(self, name, on):
        st = self.buddy.stats
        if name in ('flag', 'bow'):
            st.worn.add(name) if on else st.worn.discard(name)
        elif on:
            st.skin = name
        self._dress()                           # skins are one-at-a-time: redo all the ticks
        self.store()

    # ------------------------------------------------------------ looking ----
    def feed(self, i):
        """Drop a snack on the desk a little way off; it goes over to fetch it."""
        buddy = self.buddy
        step = buddy.height * random.uniform(1.0, 2.2) * random.choice((-1, 1))
        left, right = buddy.bounds[0] + buddy.height * 0.35, buddy.bounds[2] - buddy.height * 0.35
        buddy.drop_food(i, (min(max(buddy.x + step, left), right), buddy.bounds[3]))

    def set_wand(self, on):
        self.buddy.wand = on
        if self.wand_act.isChecked() != on:
            self.wand_act.setChecked(on)

    def show_card(self):
        if self.card is None:
            self.card = panels.StatusCard(dict(feed=self.food_menu.popup, wand=self.set_wand,
                                                nap=self.toggle_nap, album=self.show_album,
                                                board=self.show_board))
        self._dress()
        head = QPointF(*self.buddy.head_top())
        self.card.adjustSize()
        self.card.move(int(head.x() - self.card.width() / 2.0), int(head.y() - self.card.height() - 12))
        self.card.refresh(self.buddy)
        self.card.show()
        self.card.raise_()

    def show_album(self):
        if self.album is None:
            self.album = panels.Album(res_path('assets', 'emotes'))
        self.album.refresh(self.buddy.stats)
        screen = QApplication.screenAt(QPoint(int(self.buddy.x), int(self.buddy.y))) \
            or QApplication.primaryScreen()
        area = screen.availableGeometry()
        self.album.adjustSize()
        self.album.move(area.right() - self.album.width() - 24, area.top() + 24)
        self.album.show()
        self.album.raise_()

    # ------------------------------------------------------------ working ----
    def start_focus(self, on, minutes=None):
        """Begin, or give up on, a focus session."""
        if on and self.plan.mode == 'off':
            self.plan.start(minutes or focus.FOCUS_MIN)
            self.buddy.set_focus(True)
        elif not on and self.plan.mode != 'off':
            self.plan.stop()
            self.buddy.set_focus(False)
        self.focus_act.setChecked(self.plan.mode == 'focus')
        self.store()

    def break_now(self):
        if self.plan.mode == 'off':
            self.plan.start_break()
            self.store()

    def stop_plan(self):
        if self.plan.stop():
            self.buddy.set_focus(False)
        self.focus_act.setChecked(False)
        self.store()

    def add_todo(self, text):
        added = self.plan.add(text)
        if added:
            self.store()
        return added

    def toggle_todo(self, row):
        if self.plan.toggle(row):                   # finishing something brings you closer
            self.buddy.reward(**focus.REWARD['todo'])
            self.buddy.emit('say', random.choice(focus.LINES['todo']))
            self.buddy.set_expr('happy', 1.5)
        self.store()

    def remove_todo(self, row):
        if row >= 0:
            self.plan.remove(row)
            self.store()

    def show_board(self):
        if self.board is None:
            self.board = panels.Board(dict(
                focus=lambda minutes: self.start_focus(True, minutes), break_=self.break_now,
                stop=self.stop_plan, add=self.add_todo, toggle=self.toggle_todo, remove=self.remove_todo))
        area = QApplication.primaryScreen().availableGeometry()
        self.board.adjustSize()
        self.board.move(area.left() + 24, area.top() + 24)
        self.board.refresh(self.plan)
        self.board.show()
        self.board.raise_()

    # -------------------------------------------------------------- talking ----
    def show_chat(self):
        if self.chat_panel is None:
            self.chat_panel = panels.ChatPanel(dict(send=self.send_chat, settings=self.chat_settings))
        self.chat_panel.note('接的是 %s' % self.chat.model if self.chat.ready
                             else '还没接大模型，它只会呱。点「设置」给它接上一个。')
        screen = QApplication.screenAt(QPoint(int(self.buddy.x), int(self.buddy.y))) \
            or QApplication.primaryScreen()
        area = screen.availableGeometry()
        self.chat_panel.adjustSize()
        self.chat_panel.move(area.left() + 24, area.top() + area.height() - self.chat_panel.height() - 60)
        self.chat_panel.show()
        self.chat_panel.raise_()

    def chat_settings(self):
        form = panels.ChatSettings(self.chat.settings())
        if form.exec() == QDialog.DialogCode.Accepted:
            values = form.values()
            if values != self.chat.settings():
                self.chat.base = values['base']
                self.chat.model = values['model']
                self.chat.key = values['key']
                self.chat.history = []                       # another brain: start the talk over
                self.store()
                self.show_chat()

    def send_chat(self, text):
        """What you said to the pet: to the model if there is one, else a canned line."""
        if self.chat_busy:
            return
        if self.chat_panel is not None:
            self.chat_panel.line('user', text)
        if not self.chat.ready:
            self._chat_reply(*self.chat.local(text), [])
            return
        url, headers, body = self.chat.request(text, self._context())
        request = QNetworkRequest(QUrl(url))
        for name, value in headers.items():
            request.setRawHeader(name.encode('utf-8'), value.encode('utf-8'))
        self.chat_busy = True
        self.buddy.set_expr('confused', 8.0)                # its eyes go up: it is thinking
        reply = self.net.post(request, body)
        reply.finished.connect(lambda: self._chat_arrived(reply))     # finished() itself carries nothing

    def _context(self):
        """What the model is told about the moment, so it can be topical."""
        st, plan = self.buddy.stats, self.plan
        lines = ['奶蛙此刻：饱食 %d、心情 %d、精力 %d（满分 100），和主人亲密度 Lv.%d。' % (
            round(st.needs['hunger']), round(st.needs['mood']), round(st.needs['energy']), st.level)]
        if plan.open_count():
            lines.append('主人还有 %d 件没做完的待办：%s。' % (
                plan.open_count(), '、'.join(t['text'] for t in plan.todos if not t['done'])[:80]))
        if plan.done:
            lines.append('主人今天已经专注了 %d 分钟。' % round(plan.done))
        if self.buddy.state == 'sleep':
            lines.append('奶蛙刚才正睡着。')
        return '\n'.join(lines)

    def _chat_arrived(self, reply):
        status = reply.attribute(QNetworkRequest.Attribute.HttpStatusCodeAttribute)
        self._chat_reply(*self.chat.parse(int(status or 0), bytes(reply.readAll())))

    def _chat_reply(self, text, mood, notes):
        self.chat_busy = False
        self.chat.remember(notes)
        if self.chat_panel is not None:
            self.chat_panel.line('pet', text)
        if self.buddy.state == 'sleep':
            self.buddy.wake(False)
        self.bubble.type(text, QPointF(*self.buddy.head_top()), 1.5 + 0.05 * len(text))
        if mood:
            self.buddy.set_expr(mood, 4.0)
            if mood == 'laugh':
                self.buddy.celebrate()
        self.sound.play('croak')
        self.store()

    def _plan_event(self, event):
        """What the pet does when the clock says something: celebrate, or nudge you."""
        kind, value = event
        buddy = self.buddy
        if kind == 'focus_done':
            buddy.set_focus(False)
            self.focus_act.setChecked(False)
            buddy.celebrate()
            buddy.reward(**focus.REWARD['focus'])
            line = random.choice(focus.LINES['focus_done']).replace('%d', str(focus.BREAK_MIN))
            self.tray.showMessage('奶蛙桌宠', '专注 %d 分钟完成，休息一下' % value)
        elif kind == 'break_done':
            line = random.choice(focus.LINES['break_done'])
            if buddy.state == 'idle':
                buddy.hop_to((buddy.x, buddy.y))
        else:
            line = random.choice(focus.LINES[value])
            if value == 'night':
                buddy.tuck_in()
            self.tray.showMessage('奶蛙桌宠', line)
        self.bubble.say(line, QPointF(*buddy.head_top()), 4.0 if kind == 'remind' else 3.0)
        if buddy.state != 'sleep':
            self.sound.play('croak')
        self.store()

    def _playground(self, menu):
        """The other 奶蛙 games in the folder next door, whenever they are there."""
        play = menu.addMenu('游乐场')
        for title, rel in (('合成大奶蛙', ('合成大奶蛙', '合成大奶蛙.exe')), ('奶蛙祖玛', ('祖奶', '祖奶.exe'))):
            path = os.path.join(os.path.dirname(project_dir()), *rel)
            if os.path.isfile(path):
                play.addAction(title).triggered.connect(
                    lambda _, path=path: QDesktopServices.openUrl(QUrl.fromLocalFile(path)))
        if play.isEmpty():
            menu.removeAction(play.menuAction())      # nothing to play: do not offer an empty menu

    # ------------------------------------------------------------ settings ----
    def store(self):
        if self.persist:
            self.cfg['x'], self.cfg['y'] = self.buddy.x, self.buddy.y
            self.cfg['chat'] = self.chat.settings()
            save.save('config.json', self.cfg)
            record = self.buddy.stats.dump()
            record['plan'] = self.plan.dump()
            record['memory'] = list(self.chat.memory)
            save.save('save.json', record)

    def set_size(self, name):
        self.buddy.set_height(save.height_for(name))
        self.cfg['size'] = name
        self.store()
        self.win.sync()

    def set_mute(self, on):
        self.sound.muted = on
        self.cfg['mute'] = on
        self.store()

    def set_autostart(self, on):
        if not save.set_autostart(on):
            self.boot_act.setChecked(False)
            self.tray.showMessage('奶蛙桌宠', '开机自启没有设置成功，呱。')

    def toggle_nap(self):
        buddy = self.buddy
        buddy.wake(True) if buddy.state == 'sleep' else buddy.sleep()

    def dropped(self):
        """It may have been carried to another screen: that screen is home now."""
        buddy = self.buddy
        screen = QApplication.screenAt(QPoint(int(buddy.x), int(buddy.y - buddy.height / 2))) \
            or QApplication.primaryScreen()
        a = screen.availableGeometry()
        buddy.set_bounds((a.left(), a.top(), a.right() + 1, a.bottom() + 1))

    def quit(self):
        self.store()
        for snack in self.snacks.values():
            snack.close()
        self.tray.hide()
        self.app.quit()

    def _tray_clicked(self, reason):
        if reason == QSystemTrayIcon.Trigger:
            self.buddy.greet()

    # ---------------------------------------------------------------- loop ----
    def tick(self, dt=None):
        """One frame of the loop; `dt` is real time unless a test supplies it."""
        now = time.monotonic()
        if dt is None:
            dt = now - self.clock['last']
        self.clock['last'] = now
        if now - self.clock['idle_at'] > 0.5:
            self.clock['idle_at'] = now
            self.clock['idle'] = user_idle_seconds()
        buddy = self.buddy
        buddy.update(dt, self.win.cursor(), self.clock['idle'])
        if now - self.clock.get('hour_at', 0.0) > 30.0:
            self.clock['hour_at'] = now
            self.clock['hour'] = datetime.datetime.now().hour
        for event in self.plan.tick(dt, self.clock['idle'] < 60.0, self.clock['hour']):
            self._plan_event(event)
        for kind, value in buddy.events:
            if kind == 'sound':
                self.sound.play(value)
            elif kind == 'say':
                self.bubble.say(value, QPointF(*buddy.head_top()))
            elif kind == 'food':                       # the same snack dict comes back as 'eaten'
                self.snacks[id(value)] = panels.Snack(value['glyph'], int(buddy.height * 0.5),
                                                      (value['x'], value['y']))
            elif kind == 'eaten':
                gone = self.snacks.pop(id(value), None)
                if gone is not None:
                    gone.close()
            elif kind == 'levelup':
                self._level_up(value)
        buddy.events = []
        if buddy.state != self.clock['state']:
            self.clock['state'] = buddy.state
            self.nap.setText('叫醒它' if buddy.state == 'sleep' else '哄它睡觉')
        if buddy.wand != self.wand_act.isChecked():
            self.wand_act.setChecked(buddy.wand)
        self.clock['save'] += dt
        if self.clock['save'] > 20.0:
            self.clock['save'] = 0.0
            self.store()
        if self.card is not None and self.card.isVisible():
            self.card.refresh(buddy)
        if self.board is not None and self.board.isVisible():
            self.board.refresh(self.plan)
        self.win.sync()
        self.win.update()


def log_exception(exc_type, exc, tb):
    """Qt prints an exception raised in a slot and carries on; a windowed build sees nothing,
    so keep a copy next to the save file as well."""
    save.append_log(''.join(traceback.format_exception(exc_type, exc, tb)))
    sys.__excepthook__(exc_type, exc, tb)


def probe(app):
    """One real round trip to the model named in the settings, opening no windows.
    The outcome goes to probe.txt next to the save file: a windowed exe cannot print."""
    brain = chat.Chat(save.load('config.json', save.DEFAULTS).get('chat'))
    if not brain.ready:
        outcome = '还没有配置大模型：右键奶蛙 -> 和奶蛙聊天 -> 设置'
    else:
        url, headers, body = brain.request('你好呀')
        request = QNetworkRequest(QUrl(url))
        for name, value in headers.items():
            request.setRawHeader(name.encode('utf-8'), value.encode('utf-8'))
        loop = QEventLoop()
        net = QNetworkAccessManager()                     # keep it alive: the reply belongs to it
        reply = net.post(request, body)
        reply.finished.connect(loop.quit)
        QTimer.singleShot(20000, loop.quit)                # give up after twenty seconds
        loop.exec()
        status = int(reply.attribute(QNetworkRequest.Attribute.HttpStatusCodeAttribute) or 0)
        text, mood, notes = brain.parse(status, bytes(reply.readAll()))
        outcome = '%s -> HTTP %d | 它说：%s | 表情：%s | 记住：%s' % (brain.base, status, text, mood, notes)
    save.append_log(datetime.datetime.now().strftime('%Y-%m-%d %H:%M ') + outcome + '\n', 'probe.log')
    return 0


def screens(app):
    """The first thing to look at when the pet lands in the wrong place: how Qt sees
    the screens, and a shot of the pet taken by Qt itself.  Writes screens.txt and
    screens.png into the program's folder."""
    out = ['dpi-awareness: Qt sees the primary screen at %d%%' % round(app.primaryScreen().devicePixelRatio() * 100)]
    for s in app.screens():
        g, a = s.geometry(), s.availableGeometry()
        out.append('%s geometry (%d,%d %dx%d) available (%d,%d %dx%d) scale %.2f' % (
            s.name(), g.x(), g.y(), g.width(), g.height(), a.x(), a.y(), a.width(), g.height(),
            s.devicePixelRatio()))

    def finish(pet):
        fg = pet.win.frameGeometry()
        out.append('pet feet (%.0f,%.0f) window (%d,%d %dx%d) pet %.0f px tall' % (
            pet.buddy.x, pet.buddy.y, fg.x(), fg.y(), fg.width(), fg.height(), pet.buddy.height))
        screen = app.screenAt(fg.topLeft()) or app.primaryScreen()
        pad = 40
        shot = screen.grabWindow(0, fg.x() - pad, max(fg.y() - pad, 0), fg.width() + 2 * pad,
                                 fg.height() + 2 * pad)
        shot.save(os.path.join(project_dir(), 'screens.png'))
        save.append_log('\n'.join(out) + '\n', 'screens.txt')
        pet.quit()
    return finish


def run(app, seconds=None, cfg=None, persist=True, after=None):
    """Start the pet and run until it quits; `after` is told the pet once a moment has passed."""
    lock = QLockFile(os.path.join(save.data_dir(), 'lock'))
    lock.setStaleLockTime(0)
    if not lock.tryLock(100):
        return 1                  # already running; a second pet would only fight the first
    sys.excepthook = log_exception
    try:
        pet = PetApp(app, cfg, persist)
        timer = QTimer()
        timer.timeout.connect(pet.tick)
        timer.start(16)
        if seconds:
            QTimer.singleShot(int(seconds * 1000), pet.quit)
        if after is not None:
            QTimer.singleShot(1500, lambda: after(pet))
        app.exec()                # until the tray's 退出, or the smoke test's timer
    finally:
        lock.unlock()
    return 0


def main():
    ap = argparse.ArgumentParser(description='奶蛙桌宠')
    ap.add_argument('--preview', nargs='?', const=os.path.join(project_dir(), 'preview.png'), metavar='PNG',
                    help='render the look-dev sheet and exit')
    ap.add_argument('--selftest', type=float, nargs='?', const=600.0, metavar='SECONDS',
                    help='drive the pet offscreen for N simulated seconds and check it')
    ap.add_argument('--shots', action='store_true', help='draw the staged frames and exit')
    ap.add_argument('--seconds', type=float, metavar='N', help='quit by itself after N seconds')
    ap.add_argument('--probe', action='store_true',
                    help='try the configured chat endpoint once and record the result in probe.txt')
    ap.add_argument('--screens', action='store_true',
                    help='report how the screens look to the pet and save a shot of it, then quit')
    args = ap.parse_args()
    if args.selftest is not None:
        os.environ.setdefault('QT_QPA_PLATFORM', 'offscreen')
    app = QApplication(sys.argv)
    app.setQuitOnLastWindowClosed(False)
    app.setWindowIcon(QIcon(res_path('assets', 'icon.ico')))
    if args.probe:
        return probe(app)
    assets = res_path('assets')
    if args.selftest is not None:
        import checks
        checks.selftest(args.selftest, assets)
        return 0
    if args.preview or args.shots:
        import checks
        skins = rig.load_skins(assets)
        if args.preview:
            checks.preview(args.preview, skins['yellow']['stand'])
            print('wrote', args.preview)
        else:                      # next to the exe when frozen: the bundle's own folder is wiped on exit
            path = os.path.join(project_dir(), 'debug_shots.png')
            checks.render_shots(path, skins)
            print('wrote', path)
        return 0
    if args.screens:             # a diagnostic run: nothing it does is saved
        return run(app, seconds=4, cfg=dict(save.DEFAULTS, mute=True), persist=False, after=screens(app))
    return run(app, args.seconds)


if __name__ == '__main__':
    sys.exit(main())
