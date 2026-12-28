"""What the pet nags you about, gently: focus sessions, breaks and a to-do board.

Pure logic with no Qt, so the self-test can run a whole working day in a few
milliseconds.  Feed Planner.tick() seconds and it hands back the events that
came due: a finished session, or a reminder to move, drink or sleep.
"""
import datetime

FOCUS_MIN, BREAK_MIN = 25, 5          # one pomodoro, and the pause after it
SIT_MIN, WATER_MIN = 60, 45           # minutes at the keyboard before a nudge
NIGHT_HOUR, MORNING_HOUR = 23, 6

LINES = {
    'focus_on': ['开始专注啦，这段我陪着你，呱。', '嘘——专注时间，呱。'],
    'focus_done': ['这一段专注结束啦，起来歇一歇，呱！', '干得漂亮，休息 %d 分钟再继续，呱。'],
    'break_done': ['歇好啦，回到书桌吧，呱！', '呱，该继续啦。'],
    'focus_off': ['不专注啦？那再玩一会儿，呱。'],
    'sit': ['坐了好久了，起来伸个懒腰，呱。', '该站起来动一动啦，呱。'],
    'water': ['喝口水吧，呱。', '咕嘟咕嘟……你也喝一口嘛，呱。'],
    'night': ['这么晚啦，早点睡，呱。', '再熬夜要变成奶蛙了，呱。'],
    'todo': ['又做完一件，呱！', '划掉一项，舒服，呱。'],
}

REWARD = dict(focus=dict(bond=8.0, mood=6.0), todo=dict(bond=4.0, mood=3.0))


def _today():
    return datetime.date.today().isoformat()


class Planner:
    def __init__(self):
        self.mode = 'off'                 # 'off' | 'focus' | 'break'
        self.left = 0.0                   # seconds left in the session
        self.length = FOCUS_MIN * 60
        self.done = 0.0                   # focus minutes today
        self.sessions = 0                 # focus sessions finished today
        self.todos = []                   # each: text, done (a day as text, or None)
        self.since = dict(sit=0.0, water=0.0)   # seconds at the keyboard since each nudge
        self.night_done = False
        self.day = _today()
        self.version = 0                   # bumped whenever the to-do list changes, so a view can redraw

    # --------------------------------------------------------------- clock ----
    def _roll(self, day):
        """A new day: the counters start over, yesterday's finished chores stop counting."""
        if day == self.day:
            return
        self.day = day
        self.done, self.sessions, self.night_done = 0.0, 0, False

    def tick(self, dt, active, hour, day=None):
        """Advance by `dt` seconds.  `active` says you are at the keyboard, `hour` is the
        time of day.  Returns the events that came due."""
        self._roll(day or _today())
        out = []
        if self.mode != 'off':
            self.left -= dt
            if self.left <= 0.0:
                self.left = 0.0
                if self.mode == 'focus':
                    minutes = int(round(self.length / 60.0))
                    self.done += minutes
                    self.sessions += 1
                    self.since['sit'] = 0.0           # it made you get up, as far as we know
                    self.start_break()
                    out.append(('focus_done', minutes))
                else:
                    self.mode = 'off'
                    out.append(('break_done', None))
                return out                             # nothing else piles onto that moment
            return out                                 # a session in progress is left alone
        if not active:
            return out
        self.since['sit'] += dt
        self.since['water'] += dt
        if self.since['sit'] >= SIT_MIN * 60:
            self.since['sit'] = 0.0
            out.append(('remind', 'sit'))
        if self.since['water'] >= WATER_MIN * 60:
            self.since['water'] = 0.0
            out.append(('remind', 'water'))
        if hour >= NIGHT_HOUR and not self.night_done:
            self.night_done = True
            out.append(('remind', 'night'))
        return out

    # ------------------------------------------------------------- sessions ----
    def start(self, minutes=FOCUS_MIN):
        """Begin a focus session; returns False if one already runs."""
        if self.mode != 'off':
            return False
        self.mode, self.length, self.left = 'focus', float(minutes * 60), float(minutes * 60)
        return True

    def start_break(self, minutes=BREAK_MIN):
        self.mode, self.length, self.left = 'break', float(minutes * 60), float(minutes * 60)

    def stop(self):
        """Give up on the session that is running, if any."""
        was = self.mode != 'off'
        self.mode, self.left = 'off', 0.0
        return was

    def progress(self):
        """How far through the current session, 0..1."""
        return 0.0 if self.mode == 'off' or not self.length else 1.0 - self.left / self.length

    # ---------------------------------------------------------------- todos ----
    def add(self, text):
        text = text.strip()
        if text:
            self.todos.append(dict(text=text[:80], done=None))
            self.version += 1
        return bool(text)

    def toggle(self, i):
        """Tick or untick a chore; returns True only when it just got finished."""
        if not 0 <= i < len(self.todos):
            return False
        todo = self.todos[i]
        todo['done'] = None if todo['done'] else self.day
        self.version += 1
        return todo['done'] is not None

    def remove(self, i):
        if 0 <= i < len(self.todos):
            self.todos.pop(i)
            self.version += 1

    def ticked(self):
        """Chores finished today."""
        return sum(1 for todo in self.todos if todo['done'] == self.day)

    def open_count(self):
        return sum(1 for todo in self.todos if not todo['done'])

    def summary(self):
        if self.done < 1.0 and not self.ticked():
            return '今天还没开始，呱。开一段专注或者记一件小事吧。'
        return '今天专注了 %d 分钟（%d 段），做完 %d 件待办。' % (
            round(self.done), self.sessions, self.ticked())

    # ----------------------------------------------------------- save/load ----
    def dump(self):
        return dict(length=self.length, done=self.done, sessions=self.sessions, todos=self.todos,
                    since=self.since, night_done=self.night_done, day=self.day)

    @classmethod
    def load(cls, data):
        out = cls()
        if isinstance(data, dict):
            out.length = float(data.get('length') or FOCUS_MIN * 60)
            out.done = float(data.get('done') or 0.0)
            out.sessions = int(data.get('sessions') or 0)
            out.night_done = bool(data.get('night_done'))
            out.day = data.get('day') if isinstance(data.get('day'), str) else out.day
            out.since = {k: float(v) for k, v in data.get('since', {}).items() if k in out.since} \
                if isinstance(data.get('since'), dict) else out.since
            todos = data.get('todos')
            if isinstance(todos, list):
                out.todos = [dict(text=str(t['text'])[:80], done=t['done'] if isinstance(t['done'], str) else None)
                             for t in todos if isinstance(t, dict) and isinstance(t.get('text'), str)]
        out._roll(_today())                 # the day changed while it was closed
        return out
