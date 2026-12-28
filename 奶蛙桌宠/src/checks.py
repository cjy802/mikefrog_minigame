"""Developer checks: the look-dev sheet, the staged frames and the offscreen self-test.

Nothing here runs in the shipped app; main.py reaches it through --preview,
--shots and --selftest, the way 奶蛙祖玛 keeps its own headless harness.
"""
import http.server
import json
import math
import os
import random
import sys
import threading
import time
import traceback
from dataclasses import fields

from PySide6.QtCore import QPointF, Qt
from PySide6.QtGui import QColor, QFont, QImage, QLinearGradient, QPainter, QPainterPath
from PySide6.QtWidgets import QApplication

import chat
import focus
import rig
import save
import stats
from pet import IDLE_SLEEP, Fly, Pet
from window import MARGIN, draw_focus, draw_frame, draw_wand


# -------------------------------------------------------------- preview ----
COL_SHEET_TOP = (238, 243, 248)
COL_SHEET_BOT = (213, 222, 232)
COL_INK = (74, 55, 38)
COL_NOTE = (120, 100, 80)

CELL_W, CELL_H = 180, 200
ZOOM = 0.6                      # face close-up, base-image pixels per screen pixel


def preview_cells(pup):
    """(label, pose, kind) per cell; a numeric kind is an on-screen height in pixels."""
    P = rig.pose
    return [
        [(rig.EXPR_LABELS[k], P(k), 'card') for k in rig.EXPRESSIONS],
        [
            ('眨眼', P(blink=1.0), 'card'),
            ('眼珠看左', P(look_x=-1.0, look_y=0.15), 'card'),
            ('眼珠看右上', P(look_x=0.8, look_y=-1.0), 'card'),
            ('眼皮半垂', P(lid_l=0.45, lid_r=0.45), 'card'),
            ('压扁', P(sx=1.12, sy=0.88), 'card'),
            ('拉长', P(sx=0.92, sy=1.08), 'card'),
            ('弹舌', P(flick=1.0, flick_x=pup.w + 36.0, flick_y=150.0, look_x=0.8), 'card'),
            ('发呆', P(lid_r=0.25, lid_l=0.0, look_y=-0.6, smile=0.2), 'card'),
            ('鼓起来', P('angry'), 'card'),
        ],
        [
            ('大 · 200px', P('happy'), 200),
            ('中 · 140px', P('happy'), 140),
            ('小 · 96px', P('happy'), 96),
            ('深色桌面', P('laugh'), 'dark'),
            ('脸部特写', P('love'), 'zoom'),
            ('睡觉', P('sleepy', blink=1.0, mouth_o=0.0, lean=1.5), 'card'),
            ('被拎起来', P('surprised', sx=0.92, sy=1.08), 'card'),
            ('困得点头', P('sleepy', lid_l=0.85, lid_r=0.85), 'card'),
            ('俏皮吐舌', P(tongue_out=0.8, smile=0.8, look_x=0.6, blush=0.5), 'card'),
        ],
    ]


def _card(p, x, y, kind):
    frame = QPainterPath()
    frame.addRoundedRect(x, y, CELL_W, CELL_H, 14, 14)
    p.save()
    if kind == 'dark':
        p.setClipPath(frame)
        p.setPen(Qt.NoPen)
        for iy in range(0, CELL_H, 20):
            for ix in range(0, CELL_W, 20):
                dark = (ix // 20 + iy // 20) % 2 == 0
                p.setBrush(QColor(52, 58, 72) if dark else QColor(38, 42, 54))
                p.drawRect(x + ix, y + iy, 20, 20)
    else:
        p.setPen(Qt.NoPen)
        p.setBrush(QColor(255, 255, 255, 170))
        p.drawPath(frame)
    p.restore()


def preview(path, pup):
    rows = preview_cells(pup)
    scale = 175.0 / pup.h
    cols = max(len(r) for r in rows)
    left, gap, top, label_h = 26, 10, 62, 26
    W = left * 2 + cols * CELL_W + (cols - 1) * gap
    H = top + len(rows) * (CELL_H + label_h + gap) + 10
    img = QImage(W, H, QImage.Format_ARGB32_Premultiplied)

    bg = QLinearGradient(0, 0, 0, H)
    bg.setColorAt(0.0, QColor(*COL_SHEET_TOP))
    bg.setColorAt(1.0, QColor(*COL_SHEET_BOT))
    p = QPainter(img)
    p.setRenderHint(QPainter.Antialiasing, True)
    p.setPen(Qt.NoPen)
    p.setBrush(bg)
    p.drawRect(0, 0, W, H)

    title = QFont('Microsoft YaHei')
    title.setPointSize(15)
    title.setBold(True)
    p.setFont(title)
    p.setPen(QColor(*COL_INK))
    p.drawText(left, 12, W - left * 2, 28, Qt.AlignLeft | Qt.AlignVCenter, '奶蛙桌宠 · 定妆图')
    note = QFont('Microsoft YaHei')
    note.setPointSize(9)
    p.setFont(note)
    p.setPen(QColor(*COL_NOTE))
    p.drawText(left, 38, W - left * 2, 20, Qt.AlignLeft | Qt.AlignVCenter,
               '第 1 行：9 种表情    第 2 行：眼睛和身体的动作    第 3 行：屏幕实际大小、深色桌面、特写和组合动作')

    for ri, row in enumerate(rows):
        y = top + ri * (CELL_H + label_h + gap)
        for ci, (label, ps, kind) in enumerate(row):
            x = left + ci * (CELL_W + gap)
            _card(p, x, y, kind)
            if kind == 'zoom':
                s, ground = ZOOM, y + 8 + (pup.h - 30) * ZOOM
            else:
                s = kind / pup.h if isinstance(kind, int) else scale
                ground = y + CELL_H - 14
            p.save()
            p.setClipRect(x, y, CELL_W, CELL_H)
            p.translate(x + CELL_W / 2, ground)
            p.scale(s, s)
            pup.draw(p, ps, unit=1.0 / s)
            p.restore()
            p.setFont(note)
            p.setPen(QColor(*COL_INK))
            p.drawText(x, y + CELL_H + 2, CELL_W, label_h - 2, Qt.AlignCenter, label)
    p.end()

    img.save(path)


# ---------------------------------------------------------------- shots ----
SHOT_HEIGHT = 190


def render_shots(path, skins):
    """Staged moments, drawn exactly as the window draws them, to check without a desktop."""
    pup = skins['yellow']['stand']
    k = SHOT_HEIGHT / pup.h
    w = int(round((pup.w + MARGIN[0] + MARGIN[2]) * k))
    h = int(round((pup.h + MARGIN[1] + MARGIN[3]) * k))
    far = (-5000.0, -5000.0)

    def frames(b, seconds, cursor=far, idle=0.0):
        for _ in range(int(seconds * 60)):
            b.update(1.0 / 60.0, cursor, idle)
            b.events = []

    def dragged(b):
        frames(b, 0.5)
        cur = [b.x, b.y - b.height * 0.5]
        b.grab(tuple(cur))
        for _ in range(24):
            cur[0] += 14.0
            cur[1] -= 5.0
            b.update(1.0 / 60.0, tuple(cur), 0.0)
            b.events = []

    def thrown(b):
        frames(b, 0.5)
        cur = [b.x, b.y - b.height * 0.5]
        b.grab(tuple(cur))
        for _ in range(20):
            cur[0] += 22.0
            b.update(1.0 / 60.0, tuple(cur), 0.0)
            b.events = []
        b.release()
        for _ in range(240):
            b.update(1.0 / 60.0, far, 0.0)
            b.events = []
            if b.state == 'idle' and b.age > 0.02:
                break

    def flick(b):
        frames(b, 0.5)
        b.fly = Fly(-b.height * 0.25, -b.height * 0.95, 0.0)      # just inside the tongue's reach
        b.fly.age = 2.0
        for _ in range(60):
            b.update(1.0 / 60.0, far, 0.0)
            b.events = []
            if b.state == 'flick' and b.flick_t >= 0.1:
                break

    def teased(b):
        for _ in range(5):                       # five pokes, a beat apart
            b.click('body')
            frames(b, 0.15)
        frames(b, 0.25)

    def snack(b):
        b.stats = stats.Stats()
        frames(b, 0.5)
        b.drop_food(1, (b.x + b.height * 0.45, b.y))         # a mint drop just out of reach
        for _ in range(240):
            b.update(1.0 / 60.0, far, 0.0)
            b.events = []
            if b.state == 'flick' and b.flick_t >= 0.1:
                break

    def dressed(b):
        b.stats = stats.Stats(bond=stats.LEVELS[4])          # level 5: flag, bow, and the pink skin
        b.stats.worn = {'flag', 'bow'}
        frames(b, 0.5)

    def pink(b):
        b.stats = stats.Stats(bond=stats.LEVELS[4])
        b.stats.skin = 'pink'
        frames(b, 0.5)

    stages = [
        ('发呆', lambda b: frames(b, 1.2), ''),
        ('蹦到半空', lambda b: (b.hop_to((b.x + 200.0, b.y)), frames(b, 0.2)), ''),
        ('被拎起来', dragged, ''),
        ('弹舌抓苍蝇', flick, ''),
        ('睡觉', lambda b: (b.sleep(), frames(b, 3.6, idle=400.0)), ''),
        ('连点五下', teased, ''),
        ('摸头', lambda b: (frames(b, 0.4), b.click('head'), frames(b, 0.4)), ''),
        ('被甩出去', thrown, ''),
        ('伸舌够零食', snack, ''),
        ('小旗和领结', dressed, ''),
        ('粉色皮肤', pink, ''),
        ('逗蛙棒', lambda b: (setattr(b, 'wand', True), frames(b, 0.5)), 'wand'),
        ('陪读 25 分钟的一段', lambda b: (setattr(b, 'focus', True), setattr(b, 'goal', rig.pose('neutral', lid_l=0.12, lid_r=0.12)), frames(b, 0.5)), 'focus'),
    ]
    cols, rows = 4, (len(stages) + 3) // 4
    sheet = QImage(w * cols + 10 * (cols + 1), (h + 26) * rows + 30, QImage.Format_ARGB32_Premultiplied)
    sheet.fill(QColor(*COL_SHEET_TOP))
    ps = QPainter(sheet)
    ps.setRenderHint(QPainter.Antialiasing, True)
    label = QFont('Microsoft YaHei', 10)
    for i, (name, stage, extra) in enumerate(stages):
        b = Pet((0, 0, 1280, 700), SHOT_HEIGHT, (pup.w, pup.h), seed=3)
        b.pose_set = tuple(skins['yellow'])
        stage(b)
        x, y = 10 + (i % cols) * (w + 10), 10 + (i // cols) * (h + 26)
        ps.save()
        ps.setClipRect(x, y, w, h)
        wall = QLinearGradient(0, y, 0, y + h)
        wall.setColorAt(0.0, QColor(203, 219, 238))
        wall.setColorAt(1.0, QColor(238, 226, 206))
        ps.fillRect(x, y, w, h, wall)
        ps.translate(x + (MARGIN[0] + pup.w / 2.0) * k, y + (MARGIN[1] + pup.h) * k)
        ps.setRenderHint(QPainter.SmoothPixmapTransform, True)
        draw_frame(ps, skins, b, k)
        if extra == 'focus':                # the window draws the timer on top, in the pet's own coordinates
            plan = focus.Planner()
            plan.start(25)
            plan.tick(17 * 60, True, 10)
            draw_focus(ps, b, k, plan)
        elif extra == 'wand':               # ... and the toy in the window's
            ps.translate(-(MARGIN[0] + pup.w / 2.0) * k, -(MARGIN[1] + pup.h) * k)
            draw_wand(ps, b, k, QPointF(w * 0.62, h * 0.45))
        ps.restore()
        ps.setPen(QColor(*COL_INK))
        ps.setFont(label)
        ps.drawText(x, y + h + 3, w, 22, Qt.AlignCenter, name)
    ps.end()
    sheet.save(path)


# ------------------------------------------------------------- self-test ----
STATES = ('idle', 'hop', 'drag', 'fall', 'sleep', 'flick')
LEGAL = {('idle', 'hop'), ('idle', 'sleep'), ('idle', 'flick'), ('idle', 'drag'), ('hop', 'idle'),
         ('drag', 'fall'), ('fall', 'idle'), ('sleep', 'idle'), ('sleep', 'drag'), ('sleep', 'hop'),
         ('flick', 'idle'), ('hop', 'drag'), ('fall', 'drag'), ('flick', 'drag')}


def _check(buddy):
    """One frame's invariants: finite numbers, sane squash, and never through the floor."""
    pose, ox, oy = buddy.pose()
    assert buddy.state in STATES, buddy.state
    assert all(math.isfinite(v) for v in (buddy.x, buddy.y, ox, oy, buddy.sx, buddy.sy, buddy.lean))
    assert 0.5 <= buddy.sx <= 1.6 and 0.5 <= buddy.sy <= 1.6, (buddy.sx, buddy.sy)
    assert 0.0 <= pose.blink <= 1.0 and -1.0 <= pose.look_x <= 1.0 and -1.0 <= pose.look_y <= 1.0
    for f in fields(pose):
        if isinstance(getattr(pose, f.name), float):
            assert math.isfinite(getattr(pose, f.name)), f.name
    left, right, floor = buddy.bounds[0] + buddy.height * 0.25, buddy.bounds[2] - buddy.height * 0.25, buddy.bounds[3]
    if buddy.state in ('idle', 'sleep', 'flick', 'hop'):
        assert left - 0.01 <= buddy.x <= right + 0.01, buddy.x
        assert buddy.y <= floor + 0.01, buddy.y
    elif buddy.state == 'fall':
        assert buddy.y <= floor + 1.0, buddy.y
    if buddy.stats is not None:                         # needs stay in range and the level follows the bond
        assert all(0.0 <= v <= stats.MAX for v in buddy.stats.needs.values()), buddy.stats.needs
        assert buddy.stats.level == stats.Stats.level_for(buddy.stats.bond)


def selftest_stats():
    """Needs sink and bottom out, sleep refills, the bond levels up, a save survives a round trip."""
    st = stats.Stats()
    st.needs = dict(hunger=50.0, mood=50.0, energy=50.0)
    st.tick(3600.0, False)                              # one awake hour
    assert abs(st.needs['hunger'] - 41.0) < 1e-6 and abs(st.needs['energy'] - 43.0) < 1e-6
    st.tick(3600.0, True)                               # one hour asleep: nothing else moves
    assert abs(st.needs['energy'] - 69.0) < 1e-6 and abs(st.needs['hunger'] - 41.0) < 1e-6
    st.away(7.0 * 86400)                                # a week away: peckish, but never starving
    assert st.needs == dict(hunger=stats.FLOOR, mood=stats.FLOOR, energy=stats.MAX)
    assert st.add(hunger=500, mood=-500, bond=stats.LEVELS[2]) == 3
    assert st.needs['hunger'] == stats.MAX and st.needs['mood'] == 0.0 and st.level == 3
    assert st.add(bond=1.0) is None                     # closer, but no new level yet
    assert st.add(bond=stats.LEVELS[3] - st.bond) == 4 and st.level == 4
    st.note('laugh')
    st.note('laugh')
    st.worn.add('flag')
    st.skin = 'pink'
    back = stats.Stats.load(st.dump())
    assert all(abs(back.needs[k] - st.needs[k]) < 1e-3 for k in ('hunger', 'energy'))
    assert back.bond == st.bond and back.level == st.level and back.seen == ['laugh']
    assert back.worn == {'flag'} and back.skin == 'pink'
    fresh = stats.Stats.load('junk')                    # a broken save is a new pet, not a crash
    assert fresh.level == 1 and fresh.needs['hunger'] == 80.0 and fresh.unlocked() == []
    assert stats.Stats(bond=stats.LEVELS[1]).unlocked() == [('flag', '奶家人小旗')]
    print('stats: decay, sleep, away, levels and save round-trip ok, Lv.%d bond %.0f' % (st.level, st.bond))


def selftest_plan():
    """A whole working day in milliseconds: sessions, nudges, night, chores, and a save."""
    plan, day = focus.Planner(), '2026-12-09'
    assert plan.start(25) and not plan.start(25)       # one session at a time
    out = [e for _ in range(25 * 60) for e in plan.tick(1.0, True, 10, day)]
    assert out == [('focus_done', 25)] and plan.mode == 'break' and plan.done == 25.0 and plan.sessions == 1
    out = [e for _ in range(5 * 60) for e in plan.tick(1.0, False, 10, day)]       # away for the break
    assert out == [('break_done', None)] and plan.mode == 'off'
    out = [e for _ in range(45 * 60) for e in plan.tick(1.0, True, 10, day)]       # back at the desk
    assert out == [('remind', 'water')]
    out = [e for _ in range(15 * 60) for e in plan.tick(1.0, True, 10, day)]
    assert out == [('remind', 'sit')]
    assert [e for _ in range(2 * 3600) for e in plan.tick(1.0, False, 10, day)] == []   # idle is not sitting
    out = [e for _ in range(60) for e in plan.tick(1.0, True, 23, day)]
    assert out == [('remind', 'night')]                                           # bedtime, once
    assert ('remind', 'night') not in [e for _ in range(600) for e in plan.tick(1.0, True, 23, day)]
    plan.since['sit'] = focus.SIT_MIN * 60
    assert plan.start(1)                                                          # nothing interrupts
    assert [e for _ in range(30) for e in plan.tick(1.0, True, 23, day)] == []
    assert plan.stop() and not plan.stop() and plan.mode == 'off'
    plan.tick(1.0, True, 9, '2026-12-10')                                         # a new day
    assert plan.done == 0.0 and plan.sessions == 0 and not plan.night_done
    assert plan.add('  写周报 ') and not plan.add('   ')
    assert plan.toggle(0) and plan.ticked() == 1 and not plan.toggle(0) and plan.ticked() == 0
    assert not plan.toggle(9)
    plan.toggle(0)
    back = focus.Planner.load(plan.dump())
    assert back.todos == plan.todos and back.night_done == plan.night_done and back.mode == 'off'
    assert focus.Planner.load('junk').todos == [] and focus.Planner.load({}).mode == 'off'
    plan.add('再写一份')
    plan.remove(0)
    assert [todo['text'] for todo in plan.todos] == ['再写一份'] and plan.open_count() == 1
    print('plan: sessions, nudges, night, chores and save round-trip ok, "%s"' % plan.summary())


def selftest_logic(seconds, assets):
    """Drive the pet for N simulated seconds with a random hand and check it stays sane."""
    pup = rig.Puppet(os.path.join(assets, 'pet'))
    rng = random.Random(7)
    bounds = (0, 0, 1280, 700)
    buddy = Pet(bounds, SHOT_HEIGHT, (pup.w, pup.h), seed=7)
    buddy.stats = stats.Stats()
    seen, moves = set(), set()
    prev = [buddy.state]

    def note():                                   # every state change must be a legal move
        if buddy.state != prev[0]:
            moves.add((prev[0], buddy.state))
            prev[0] = buddy.state

    cursor, held, sounds = [640.0, 600.0], 0.0, 0
    steps = int(seconds * 60)
    for i in range(steps):
        dt = 1.0 / 60.0
        asleep = steps * 0.55 < i < steps * 0.8          # a stretch with nobody at the keyboard
        idle_for = IDLE_SLEEP + 10.0 if asleep else 0.0
        if held > 0.0:
            held -= dt
            cursor[0] += rng.uniform(-16.0, 16.0)
            cursor[1] += rng.uniform(-10.0, 10.0)
            if held <= 0.0:
                buddy.release()
                note()
        else:
            if rng.random() < 0.02:
                near = rng.random() < 0.6
                cursor = ([buddy.x + rng.uniform(-200.0, 200.0), buddy.y - rng.uniform(0.0, buddy.height)]
                          if near else [rng.uniform(0.0, 1280.0), rng.uniform(0.0, 700.0)])
            if rng.random() < 0.003:
                buddy.click(rng.choice(('head', 'body')))
                note()
            elif rng.random() < 0.0025:
                cursor = [buddy.x, buddy.y - buddy.height * 0.5]
                buddy.grab(tuple(cursor))
                held = rng.uniform(0.3, 1.6)
                note()
            elif rng.random() < 0.002:
                buddy.drop_food(rng.randrange(len(stats.FOODS)),
                                (rng.uniform(bounds[0] + 150.0, bounds[2] - 150.0), bounds[3]))
        buddy.update(dt, tuple(cursor), idle_for)
        note()
        for kind, _ in buddy.events:
            sounds += kind == 'sound'
        buddy.events = []
        seen.add(buddy.state)
        _check(buddy)
    assert moves <= LEGAL, moves - LEGAL
    assert buddy.stats.counts['fed'] >= 2 and len(buddy.foods) <= 1, (buddy.stats.counts['fed'], buddy.foods)
    print('logic: %d simulated seconds, states %s, flies eaten %d, snacks %d, sounds %d, bond Lv.%d'
          % (seconds, ','.join(sorted(seen)), buddy.flies_eaten, buddy.stats.counts['fed'], sounds,
             buddy.stats.level))
    print('transitions:', sorted(moves))


def selftest_window(seconds):
    """The real window, tray and frame loop, driven by a synthetic mouse offscreen.

    Qt only prints an exception raised inside a slot, so collect them through
    sys.excepthook; there must be none by the end.
    """
    from PySide6.QtTest import QTest
    import main as app_mod
    errors = []

    def hook(*exc):                                 # record it for the assertion, but never swallow it
        errors.append(''.join(traceback.format_exception(*exc)))
        sys.__excepthook__(*exc)
    sys.excepthook = hook
    app = QApplication.instance()
    pet = app_mod.PetApp(app, cfg=dict(save.DEFAULTS, mute=True), persist=False)
    rng = random.Random(11)
    area = QApplication.primaryScreen().availableGeometry()
    cursor = [pet.buddy.x, pet.buddy.y - pet.buddy.height * 0.5]
    pet.win.cursor_src = lambda: QPointF(*cursor)
    clicks, real_click = [], pet.buddy.click
    pet.buddy.click = lambda part: (clicks.append(part), real_click(part))
    pet.show_card()                                     # the panels take part, so they are covered too
    pet.show_album()
    pet.show_board()
    pet.add_todo('写周报')
    pet.toggle_todo(0)                                  # finishing a chore pays out
    pet.start_focus(True, 1)                            # a one-minute session: it ends inside the run
    pet.set_wand(True)
    pet._level_up(2)                                    # the level-up path: unlocks, card, tray note
    pet.wear('flag', True)
    held, seen, dragged, dropped = False, set(), 0, 0
    last_state = pet.buddy.state
    for i in range(int(seconds * 60)):
        if rng.random() < 0.05:
            if rng.random() < 0.8:              # somewhere on the pet
                h = pet.buddy.height
                cursor = [pet.buddy.x + pet.buddy.off_x + rng.uniform(-0.3, 0.3) * h,
                          pet.buddy.y + pet.buddy.off_y - rng.uniform(0.15, 0.95) * h]
            else:                               # or far away from it
                cursor = [float(area.left() + 10), float(area.top() + 10)]
        if rng.random() < 0.004:
            pet.feed(rng.randrange(len(stats.FOODS)))
        local = pet.win.mapFromGlobal(QPointF(*cursor)).toPoint()
        if not held and rng.random() < 0.02:
            QTest.mousePress(pet.win, Qt.LeftButton, Qt.KeyboardModifier.NoModifier, local)
            held = True
        elif held and rng.random() < 0.03:
            QTest.mouseRelease(pet.win, Qt.LeftButton, Qt.KeyboardModifier.NoModifier, local)
            held = False
        pet.win._watch()
        pet.tick(1.0 / 60.0)
        app.processEvents()
        if pet.buddy.state != last_state:
            dragged += pet.buddy.state == 'drag'
            dropped += (last_state, pet.buddy.state) == ('drag', 'fall')
            last_state = pet.buddy.state
        seen.add(pet.buddy.state)
        _check(pet.buddy)
    if held:
        QTest.mouseRelease(pet.win, Qt.LeftButton, Qt.KeyboardModifier.NoModifier,
                           pet.win.mapFromGlobal(QPointF(*cursor)).toPoint())
    assert not errors, errors[0]
    assert clicks and dragged and dropped, (len(clicks), dragged, dropped)
    assert pet.buddy.stats.counts['fed'] >= 1, 'it never ate a snack'
    assert len(pet.snacks) == len(pet.buddy.foods), 'a snack window without a snack, or the reverse'
    for _ in range(60 * 60):                           # no more food: it clears whatever is still down
        if not pet.buddy.foods:
            break
        pet.win._watch()
        pet.tick(1.0 / 60.0)
        app.processEvents()
    assert not pet.snacks and not pet.buddy.foods, (len(pet.snacks), len(pet.buddy.foods))
    assert not errors, errors[0]
    server, asked = _fake_model()                       # a model of its own, on this machine
    try:
        pet.chat.base = 'http://127.0.0.1:%d/v1' % server.server_port
        pet.chat.model, pet.chat.key = 'fake', 'k'
        pet.show_chat()
        pet.send_chat('你好，我叫测试员')
        for _ in range(3000):                           # the answer comes back on the real event loop
            app.processEvents()
            if asked and not pet.chat_busy:
                break
            time.sleep(0.002)
        assert len(asked) == 1 and not pet.chat_busy, ('the stand-in model never answered', len(asked),
                                                     pet.chat_busy, errors[:1])
        auth, sent = asked[0]
        assert auth == 'Bearer k' and sent['model'] == 'fake'
        assert sent['messages'][-1] == dict(role='user', content='你好，我叫测试员')
        system = sent['messages'][0]['content']
        assert sent['messages'][0]['role'] == 'system' and system.startswith('你是奶蛙')
        assert '亲密度 Lv.' in system and all(word in system for word in chat.MOODS)
        assert pet.chat.memory == ['主人叫测试员'], pet.chat.memory
        assert [role for role, _ in pet.chat.history] == ['user', 'assistant']
        assert pet.bubble.full == '呱！你好呀。' and pet.buddy.goal.expr == 'laugh', 'the reply did not land'
        pet.chat.key = ''                               # with no key it still talks, from a few canned lines
        pet.send_chat('你有名字吗')
        assert pet.bubble.full in chat.LOCAL['name'][0] and not pet.chat_busy
    finally:
        server.shutdown()
        server.server_close()
    assert pet.buddy.can_trick and 'flag' in pet.buddy.stats.worn, 'the level-up did not unlock anything'
    assert pet.plan.sessions == 1 and pet.plan.mode != 'focus' and not pet.buddy.focus, 'the session never ended'
    assert pet.plan.ticked() == 1 and pet.plan.todos[0]['text'] == '写周报'
    assert not errors, errors[0]
    pet.tray.hide()
    pet.win.hide()
    sys.excepthook = sys.__excepthook__
    print('window: %d simulated seconds, states %s, clicks %d, drags %d, drops %d, snacks %d, focus %d'
          % (seconds, ','.join(sorted(seen)), len(clicks), dragged, dropped, pet.buddy.stats.counts['fed'],
             pet.plan.sessions))


def _fake_model():
    """A local stand-in for the chat API: it answers once with a tagged reply and notes the request."""
    seen = []

    class Handler(http.server.BaseHTTPRequestHandler):
        def do_POST(self):
            length = int(self.headers.get('Content-Length') or 0)
            seen.append((self.headers.get('Authorization'), json.loads(self.rfile.read(length) or b'{}')))
            content = '【开心】呱！你好呀。\n[记住: 主人叫测试员]'
            out = json.dumps({'choices': [{'message': {'content': content}}]}, ensure_ascii=False).encode('utf-8')
            self.send_response(200)
            self.send_header('Content-Type', 'application/json')
            self.send_header('Content-Length', str(len(out)))
            self.end_headers()
            self.wfile.write(out)

        def log_message(self, *args):
            pass

    server = http.server.HTTPServer(('127.0.0.1', 0), Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return server, seen


def selftest_chat():
    """Requests carry the persona and the past; replies split into mood, words and memories."""
    brain = chat.Chat(dict(base='https://example.test/v1/', model='m', key='k', memory=['主人叫阿蛙', 7, '']))
    assert brain.memory == ['主人叫阿蛙']
    url, headers, body = brain.request('你好', '奶蛙此刻：心情 80。')
    sent = json.loads(body.decode('utf-8'))
    assert url == 'https://example.test/v1/chat/completions' and headers['Authorization'] == 'Bearer k'
    assert sent['model'] == 'm' and [m['role'] for m in sent['messages']] == ['system', 'user']
    system = sent['messages'][0]['content']
    assert system.startswith('你是奶蛙') and '主人叫阿蛙' in system and '心情 80' in system
    assert all(word in system for word in chat.MOODS) and sent['messages'][-1]['content'] == '你好'

    good = json.dumps({'choices': [{'message': {'content': '【开心】呱！你好呀。\n[记住: 主人叫阿蛙]\n[记住: 喜欢喝奶茶]'}}]},
                      ensure_ascii=False).encode('utf-8')
    text, mood, notes = brain.parse(200, good)
    assert (text, mood) == ('呱！你好呀。', 'laugh') and notes == ['主人叫阿蛙', '喜欢喝奶茶']
    assert [role for role, _ in brain.history] == ['user', 'assistant']
    assert brain.remember(notes) == 2                    # one of them it knew already
    _, _, body = brain.request('还记得我吗')             # the next ask shows what was just said
    assert [m['role'] for m in json.loads(body.decode('utf-8'))['messages']] == [
        'system', 'user', 'assistant', 'user']
    assert chat.Chat.unpack('[疑惑] 呱？') == ('呱？', 'confused', [])
    assert chat.Chat.unpack('  【困】呼……  ') == ('呼……', 'sleepy', [])
    assert chat.Chat.unpack('随便说一句') == ('随便说一句', None, [])      # no tag: it just talks

    for status, word in ((0, '网络'), (401, 'Key'), (404, '模型名'), (429, '频繁'), (500, '脑子')):
        text, mood, notes = brain.parse(status, b'not json')
        assert mood is None and notes == [] and word in text, (status, text)
    assert brain.parse(200, b'{"choices": []}')[1] is None

    dumb = chat.Chat()
    assert not dumb.ready                                 # no model: it answers from canned lines
    assert dumb.local('你有名字吗')[1] == 'confused' and dumb.local('我饿了')[1] == 'laugh'
    assert dumb.local('asdf')[1] == 'neutral' and dumb.local('你好呀')[1] == 'happy'
    full = chat.Chat(dict(memory=['a%d' % i for i in range(40)]))
    assert len(full.memory) == chat.NOTES
    full.forget()
    assert full.memory == []
    brain.remember(['喜欢喝奶茶', 'x' * 5])
    assert len(brain.memory) == 3
    print('chat: request, reply, moods, memory, failures and canned lines ok')


def selftest(seconds, assets):
    selftest_stats()
    selftest_plan()
    selftest_chat()
    selftest_logic(seconds, assets)
    selftest_window(seconds)
