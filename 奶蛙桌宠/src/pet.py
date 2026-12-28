"""The pet's body language — pure logic, no Qt.

Pet.update(dt) advances one frame.  The window feeds it the cursor, the usable
screen and how long the user has been idle, and reads back a RigPose plus the
things to draw around the pet (a fly, hearts, Zzz).  Positions are screen
pixels; speeds and sizes are multiples of the pet's on-screen height.
"""
import datetime
import math
import random
from dataclasses import replace

import focus
import rig
import stats


# --------------------------------------------------------------- config ----
GRAVITY = 6.0               # screen heights per second squared, while falling
IDLE_SLEEP = 240.0          # seconds without input before the pet dozes off
CLICK_WINDOW = 1.2          # pokes closer together than this count as teasing
REACH = 230.0               # how far the tongue goes, in base-image pixels

LINES = {
    'greet': ['呱！', '你来啦，呱。', '呱——（伸懒腰）'],
    'idle': ['呱？', '（发呆）', '有点无聊，呱。', '呱。', '（左右看看）'],
    'morning': ['早上好，呱。', '新的一天，呱！'],
    'afternoon': ['下午也要加油，呱。', '喝口水吧，呱。'],
    'evening': ['晚上好，呱。', '辛苦啦，呱。'],
    'night': ['这么晚还不睡，呱？', '早点睡，呱。'],
    'pat': ['嘿嘿，呱。', '再摸一下，呱。', '舒服，呱……'],
    'tease': ['呱？', '干嘛啦，呱。'],
    'angry': ['呱！！', '气鼓鼓！', '不理你了，呱。'],
    'catch': ['吧唧。', '好吃，呱。', '嘎嘣脆，呱。'],
    'drag': ['放我下来，呱！', '哇啊——', '晕了晕了，呱。'],
    'wake': ['呱？！', '（揉眼睛）', '呱……醒着呢。'],
    'hungry': ['肚子咕咕叫，呱。', '有吃的吗，呱？', '好饿……呱。'],
    'feed': ['吧唧吧唧。', '好吃，呱！', '谢谢，呱。'],
    'levelup': ['我们更亲啦，呱！', '最喜欢你了，呱。'],
    'wand': ['来抓我呀，呱。', '嘿嘿，呱。'],
}


def clamp(v, lo, hi):
    return lo if v < lo else hi if v > hi else v


def lerp(a, b, t):
    return a + (b - a) * t


def ease(rate, dt):
    """A frame-rate independent smoothing factor."""
    return 1.0 - math.exp(-rate * dt)


def hour_pool(hour):
    if 6 <= hour < 11:
        return 'morning'
    if 11 <= hour < 18:
        return 'afternoon'
    if 18 <= hour < 23:
        return 'evening'
    return 'night'


class Fly:
    __slots__ = ('x', 'y', 'age', 'life', 'phase', 'caught')

    def __init__(self, x, y, phase):
        self.x, self.y = x, y
        self.age, self.life = 0.0, 9.0
        self.phase = phase
        self.caught = False


# ------------------------------------------------------------------ pet ----
class Pet:
    def __init__(self, bounds, height, size, seed=None):
        """`bounds` is the usable screen (left, top, right, bottom), `size` the puppet's
        base-image size in pixels; the pet is drawn `height` pixels tall."""
        self.rng = random.Random(seed)
        self.height = float(height)
        self.size = size
        self.k = self.height / size[1]          # screen pixels per base-image pixel
        self.bounds = bounds
        self.x = (bounds[0] + bounds[2]) / 2.0
        self.y = float(bounds[3])
        self.vx = self.vy = 0.0
        self.off_x = self.off_y = 0.0           # where the body sits relative to its feet
        self.sx = self.sy = 1.0                 # squash: a spring that relaxes back to 1
        self.svx = self.svy = 0.0
        self.lean = 0.0
        self.state = 'idle'
        self.age = 0.0                          # seconds in the current state
        self.time = 0.0
        self.face = rig.pose('neutral')         # what the face shows now ...
        self.goal = self.face                   # ... and where it is heading
        self.react_until = 0.0                  # a reaction holds its expression until then
        self.blink = 0.0
        self.blink_phase = -1.0
        self.blink_at = self.rng.uniform(1.0, 3.0)
        self.look = [0.0, 0.0]
        self.look_goal = [0.0, 0.0]
        self.glance_at = self.rng.uniform(2.0, 5.0)
        self.glance_until = 0.0
        self.next = self.rng.uniform(1.0, 2.5)  # when idle next decides what to do
        self.croak_at = self.rng.uniform(12.0, 30.0)
        self.greeted = False
        self.fly = None
        self.fly_at = self.rng.uniform(8.0, 20.0)
        self.flies_eaten = 0
        self.target = (0.0, 0.0)                # tongue tip, relative to the feet
        self.flick_t = 0.0
        self.fx = []
        self.clicks = []
        self.hover_t = 0.0
        self.events = []
        self.pose_name, self.pose_prev, self.pose_k = 'stand', 'stand', 1.0
        self.pose_set = ('stand',)         # poses the host has baked, filled in by it
        self.hop = None                         # (x0, y0, x1, y1, duration, apex)
        self.drag = None                        # (dx, dy, trail)
        self.zzz_at = 0.0
        self.stats = None                       # filled in by the host; None means no upkeep
        self.foods = []                         # snacks on the desk, in world pixels
        self.flick_food = None                  # the snack the tongue is reaching for
        self.wand = False                       # the teaser wand is out
        self.pat_at = self.lick_at = 0.0        # when a pat / a lick last paid out
        self.can_trick = self.gift_hearts = False     # unlocks: a run of hops, a shower of hearts
        self.trick_left = 0
        self.focus = False                      # a focus session is running: it keeps still and quiet
        self.tucked = False                     # put to bed for the night: only a click wakes it

    # ------------------------------------------------------------- helpers --
    def emit(self, kind, value=None):
        self.events.append((kind, value))

    def say(self, pool, chance=1.0):
        if self.rng.random() < chance:
            self.emit('say', self.rng.choice(LINES[pool]))

    def speak(self, text):
        """Say one line outright, from wherever it came."""
        self.emit('say', text)

    def squash(self, x, y):
        self.sx *= x
        self.sy *= y

    def set_expr(self, name, seconds=0.0, **over):
        self.goal = rig.pose(name, **over)
        self.react_until = self.time + seconds
        if name != 'neutral':
            self._seen(name)                    # it has shown this mood: the album remembers

    def _seen(self, mood):
        if self.stats is not None:
            self.stats.note(mood)

    def reward(self, **amounts):
        """Hand a reward to the stats; a level-up is worth a little celebration."""
        if self.stats is None:
            return
        level = self.stats.add(**amounts)
        if level is not None:
            self.emit('levelup', level)
            self.set_expr('laugh', 2.0)
            self._hearts(6)
            self.emit('sound', 'happy')
            self.say('levelup', 1.0)

    def set_bounds(self, bounds):
        self.bounds = bounds
        self.x = clamp(self.x, bounds[0] + self.height * 0.25, bounds[2] - self.height * 0.25)
        if self.state not in ('drag', 'fall'):
            self.y = bounds[3]
        else:
            self.y = min(self.y, bounds[3])

    def set_height(self, height):
        """A different on-screen size; keep the feet where they are."""
        self.k = height / self.size[1]
        self.height = float(height)

    def head_top(self):
        """Global point above the head, for a speech bubble to point at."""
        return (self.x + self.off_x, self.y + self.off_y - self.height * 1.02)

    def part_at(self, wx, wy):
        """'head', 'body' or None for a world point; the window adds the alpha test."""
        dx = wx - (self.x + self.off_x)
        dy = wy - (self.y + self.off_y)
        h = self.height
        if abs(dx) > h * 0.45 or dy < -h * 1.02 or dy > 0.0:
            return None
        return 'head' if dy < -h * 0.58 and abs(dx) < h * 0.3 else 'body'

    def on_face(self, wx, wy):
        dx = wx - (self.x + self.off_x)
        dy = wy - (self.y + self.off_y)
        h = self.height
        return -h * 0.8 < dy < -h * 0.58 and abs(dx) < h * 0.13

    # --------------------------------------------------------------- frame --
    def update(self, dt, cursor, idle_for):
        """Advance one frame.  `cursor` is a world point or None, `idle_for` seconds."""
        self.time += dt
        dt = clamp(dt, 1.0 / 240.0, 0.05)
        self.age += dt
        self._relax(dt)
        self._face(dt, cursor)
        self._pose(dt)
        getattr(self, '_' + self.state)(dt, cursor, idle_for)
        self._step_fx(dt)
        if self.stats is not None:
            self.stats.tick(dt, self.state == 'sleep')

    def _pose(self, dt):
        """Which baked pose the body shows: a cross-fade while it changes."""
        want = 'stand'
        if self.state == 'drag':
            want = 'dangle'
        elif self.state == 'sleep':
            want = 'sit'
        elif self.time < self.react_until and self.goal.expr == 'laugh':
            want = 'cheer'
        if want not in self.pose_set:
            want = 'stand'
        if want != self.pose_name:
            self.pose_prev, self.pose_k = (self.pose_name if self.pose_k >= 1.0 else self.pose_prev), 0.0
            self.pose_name = want
        self.pose_k = min(1.0, self.pose_k + dt / 0.14)

    def poses(self):
        """What to draw, as (pose name, opacity)."""
        if self.pose_k >= 1.0:
            return ((self.pose_name, 1.0),)
        return ((self.pose_prev, 1.0 - self.pose_k), (self.pose_name, self.pose_k))

    def pose(self):
        """What to draw this frame: (RigPose, offset x, offset y of the feet)."""
        sleeping = self.state == 'sleep'
        period = 4.8 if sleeping else 3.4
        breathe = 1.0 + (0.024 if sleeping else 0.012) * math.sin(self.time * 2 * math.pi / period)
        airborne = self.off_y < -self.height * 0.02 or self.state in ('drag', 'fall')
        pose = replace(self.face,
                       blink=1.0 if sleeping else clamp(self.face.blink + self.blink, 0.0, 1.0),
                       look_x=clamp(self.face.look_x + self.look[0], -1.0, 1.0),
                       look_y=clamp(self.face.look_y + self.look[1], -1.0, 1.0),
                       lean=self.lean, sx=self.sx, sy=self.sy * breathe,
                       shadow=0.45 if airborne else 1.0)
        if self.state == 'flick' and self.flick_t < 0.26:
            pose = replace(pose, flick=self.flick_k(), mouth_open=max(pose.mouth_open, 0.5),
                           flick_x=self.target[0] / self.k + self.size[0] / 2.0,
                           flick_y=self.target[1] / self.k + self.size[1])
        return pose, self.off_x, self.off_y

    def _relax(self, dt):
        """Let the squash spring back and settle the leftover lean."""
        for s, v in (('sx', 'svx'), ('sy', 'svy')):
            setattr(self, v, getattr(self, v) + ((1.0 - getattr(self, s)) * 260.0 - getattr(self, v) * 16.0) * dt)
            setattr(self, s, clamp(getattr(self, s) + getattr(self, v) * dt, 0.5, 1.6))

    def _face(self, dt, cursor):
        # a blink every so often; sleeping keeps the eyes shut, and being carried scares them wide open
        if self.state not in ('sleep', 'drag'):
            if self.blink_phase >= 0.0:
                self.blink_phase += dt
                if self.blink_phase < 0.07:
                    self.blink = self.blink_phase / 0.07
                else:
                    self.blink = max(0.0, 1.0 - (self.blink_phase - 0.07) / 0.11)
                    if self.blink <= 0.0:
                        self.blink_phase = -1.0
                        self.blink_at = self.time + self.rng.uniform(1.8, 6.0)
            elif self.time >= self.blink_at:
                self.blink_phase = 0.0
        # the eyes follow the cursor while it is near; otherwise they wander a little
        h = self.height
        head = (self.x + self.off_x, self.y + self.off_y - h * 0.84)
        reach = h * 3.0
        near = (cursor is not None and self.state in ('idle', 'drag', 'fall') and
                math.hypot(cursor[0] - head[0], cursor[1] - head[1]) < reach)
        if near:
            self.look_goal = [clamp((cursor[0] - head[0]) / (reach * 0.55), -1.0, 1.0),
                              clamp((cursor[1] - head[1]) / (reach * 0.55), -1.0, 1.0)]
        elif self.state == 'idle':
            if self.time >= self.glance_at:
                self.look_goal = [self.rng.uniform(-0.8, 0.8), self.rng.uniform(-0.5, 0.5)]
                self.glance_until = self.time + 1.2
                self.glance_at = self.time + self.rng.uniform(2.5, 6.5)
            elif self.time >= self.glance_until:
                self.look_goal = [0.0, 0.0]
        f = ease(11.0, dt)
        self.look = [self.look[i] + (self.look_goal[i] - self.look[i]) * f for i in (0, 1)]
        # glide the expression towards its target; an idle pet cools down by itself
        self.face = self.face.blend(self.goal, ease(16.0, dt))
        if self.react_until and self.time > self.react_until and self.state == 'idle':
            self.goal = rig.pose('neutral')
            self.react_until = 0.0

    # --------------------------------------------------------------- idle ----
    def _idle(self, dt, cursor, idle_for):
        self.lean -= self.lean * ease(10.0, dt)
        self.off_x -= self.off_x * ease(10.0, dt)
        self.off_y -= self.off_y * ease(10.0, dt)
        needs = self.stats.needs if self.stats is not None else dict(hunger=100.0, mood=100.0, energy=100.0)
        if idle_for > IDLE_SLEEP * (0.25 + 0.75 * needs['energy'] / 100.0):   # a tired pet drops off sooner
            self.sleep()
            return
        if self.foods and self.time >= self.react_until:
            self._go_eat()
            return
        if self.focus:
            return                               # focus time: no flies, no croaks, no wandering off
        self._flies(dt)
        if self.time >= self.croak_at:
            self.croak_at = self.time + self.rng.uniform(18.0, 45.0)
            self.emit('sound', 'croak')
            self.say('idle', 0.35)
        if self.time < self.react_until:
            return
        if self.trick_left > 0:                            # the unlocked trick: a little run of hops
            self.trick_left -= 1
            self.hop_to((self.x + self.height * 0.35 * self.rng.choice((-1, 1)), self.y))
            return
        self.next -= dt
        if self.next > 0.0:
            return
        self.next = self.rng.uniform(2.5, 6.5)
        if not self.greeted:
            self.greeted = True
            self.say(hour_pool(time_hour()), 1.0)
            return
        if needs['hunger'] < 30.0 and self.rng.random() < 0.4:
            self.say('hungry', 1.0)
            self.emit('sound', 'croak_q')
            return
        r = self.rng.random()
        if r < 0.24:
            if needs['energy'] < 30.0 and self.rng.random() < 0.5:
                self.set_expr('sleepy', 2.0)              # too tired to bother
            else:
                self.hop_to(self._spot())
        elif r < 0.32:
            self.hop_to((self.x, self.y))                    # a little hop on the spot
        elif r < 0.40:
            moods = ('sulky', 'confused', 'sleepy') if needs['mood'] < 35.0 else ('happy', 'confused', 'sulky')
            self.set_expr(self.rng.choice(moods), self.rng.uniform(1.2, 2.0))
        elif r < 0.46:
            self.emit('sound', 'croak_q')
            self.say('idle', 0.3)
        elif r < 0.50:
            self.say('idle', 1.0)

    def _spot(self):
        left = self.bounds[0] + self.height * 0.35
        right = self.bounds[2] - self.height * 0.35
        step = self.rng.uniform(0.4, 1.6) * self.height * self.rng.choice((-1, 1))
        return (clamp(self.x + step, left, right), self.bounds[3])

    # --------------------------------------------------------------- food ----
    def drop_food(self, index, spot):
        """Put a snack down on the desk; it will go over and eat it."""
        name, glyph, effects = stats.FOODS[index]
        food = dict(x=spot[0], y=spot[1], glyph=glyph, effects=effects, name=name, age=0.0)
        self.foods.append(food)
        self.emit('food', food)                            # the host draws it where it landed
        if self.state == 'sleep':
            self.wake(False)                               # it can smell it
        if self.state == 'idle':
            self.next = min(self.next, 0.6)

    def _go_eat(self):
        """Snack time: reach for the nearest food, or hop over towards it."""
        food = min(self.foods, key=lambda f: abs(f['x'] - self.x) + abs(f['y'] - self.y))
        dx, dy = food['x'] - self.x, food['y'] - self.y
        if abs(dx) <= self.height * 0.5 and abs(dy) <= self.height * 0.6:
            self._start_flick((dx, dy - self.height * 0.04), None)
            self.flick_food = food
            self.emit('sound', 'snap')
        else:
            step = clamp(dx, -self.height * 1.6, self.height * 1.6) or self.height * 0.5
            self.hop_to((self.x + step, self.bounds[3]))

    # ---------------------------------------------------------------- hop ----
    def hop_to(self, spot):
        left, right = self.bounds[0] + self.height * 0.25, self.bounds[2] - self.height * 0.25
        spot = (clamp(spot[0], left, right), spot[1])
        dist = math.hypot(spot[0] - self.x, spot[1] - self.y)
        dur = clamp(0.3 + dist / (self.height * 7.0), 0.3, 0.6)
        self.hop = (self.x, self.y, spot[0], spot[1], dur, max(self.height * 0.16, dist * 0.35))
        self.state, self.age = 'hop', 0.0
        self.fly = None
        self.squash(1.1, 0.9)
        self.emit('sound', 'boing')
        self._seen('hop')

    def _hop(self, dt, cursor, idle_for):
        x0, y0, x1, y1, dur, apex = self.hop
        t = self.age / dur
        if t >= 1.0:
            self.x, self.y, self.off_y = x1, y1, 0.0
            self._land(1.0)
            return
        self.x, self.y = lerp(x0, x1, t), lerp(y0, y1, t)
        self.off_y = -4.0 * apex * t * (1.0 - t)
        self.lean = (10.0 if x1 >= x0 else -10.0) * math.sin(math.pi * t)
        self.look_goal = [0.7 if x1 >= x0 else -0.7, 0.2]

    def _land(self, impact):
        self.state, self.age = 'idle', 0.0
        self.lean = 0.0
        self.squash(1.0 + 0.24 * impact, 1.0 - 0.2 * impact)
        self.emit('sound', 'land')
        self.next = self.rng.uniform(1.5, 5.0)

    # -------------------------------------------------------------- drag ----
    def grab(self, cursor):
        if self.state == 'sleep':
            self.wake(False)
        # wherever it is right now, even mid-hop, becomes where it hangs from
        self.x += self.off_x
        self.y += self.off_y
        self.off_x = self.off_y = 0.0
        self.vx = self.vy = 0.0
        self.state, self.age = 'drag', 0.0
        self.drag = (self.x - cursor[0], self.y - cursor[1], [(self.time, self.x, self.y)])
        self.hop = None
        self.fly = None
        self.set_expr('surprised', 0.6)
        self.emit('sound', 'croak_q')
        self.say('drag', 0.5)
        self._seen('drag')

    def _drag(self, dt, cursor, idle_for):
        dx, dy, trail = self.drag
        if cursor is not None:
            f = ease(26.0, dt)
            nx = self.x + (cursor[0] + dx - self.x) * f
            ny = self.y + (cursor[1] + dy - self.y) * f
            self.vx, self.vy = (nx - self.x) / dt, (ny - self.y) / dt
            self.x, self.y = nx, ny
        trail.append((self.time, self.x, self.y))
        while len(trail) > 2 and self.time - trail[0][0] > 0.12:
            trail.pop(0)
        # it swings away from the direction it is being pulled
        lean = clamp(-self.vx / (self.height * 9.0), -1.0, 1.0) * 16.0
        self.lean += (lean - self.lean) * ease(12.0, dt)
        self.off_y = clamp(-self.vy * 0.012, -0.08, 0.08) * self.height
        held = self.age
        if held > 9.0 and self.goal.expr != 'angry':
            self.set_expr('angry', 0.0)
            self.emit('sound', 'croak_angry')
            self.say('drag', 0.8)
        elif held > 4.0 and self.goal.expr not in ('sulky', 'angry'):
            self.set_expr('sulky', 0.0)
            self.say('drag', 0.5)

    def release(self):
        if self.state != 'drag':
            return
        trail = self.drag[2]
        t0, x0, y0 = trail[0]
        span = max(self.time - t0, 1.0 / 120.0)
        limit = self.height * 9.0
        self.vx = clamp((self.x - x0) / span, -limit, limit)
        self.vy = clamp((self.y - y0) / span, -limit, limit)
        self.drag = None
        self.off_y = 0.0
        self.state, self.age = 'fall', 0.0

    def _fall(self, dt, cursor, idle_for):
        g = self.height * GRAVITY
        self.vy += g * dt
        self.x += self.vx * dt
        self.y += self.vy * dt
        left, right, floor = self.bounds[0] + self.height * 0.25, self.bounds[2] - self.height * 0.25, self.bounds[3]
        if self.x < left:
            self.x, self.vx = left, -self.vx * 0.5
        elif self.x > right:
            self.x, self.vx = right, -self.vx * 0.5
        self.lean += (clamp(self.vx / (self.height * 12.0), -1.0, 1.0) * 12.0 - self.lean) * ease(8.0, dt)
        if self.y < floor:
            return
        self.y = floor
        if abs(self.vy) > self.height * 1.2:              # bounce
            self.vy = -self.vy * 0.36
            self.vx *= 0.6
            self.squash(1.18, 0.82)
            self.emit('sound', 'land')
        else:
            self.vx = self.vy = 0.0
            self._land(0.6)

    # ------------------------------------------------------------- sleep ----
    def sleep(self):
        if self.state == 'sleep':
            return
        self.state, self.age = 'sleep', 0.0
        self.hop = self.drag = self.fly = None
        self.goal = rig.pose('sleepy', mouth_o=0.0, smile=0.3)
        self.react_until = 0.0
        self.emit('sound', 'sleep')
        self._seen('sleep')

    def _sleep(self, dt, cursor, idle_for):
        self.lean += (2.5 - self.lean) * ease(3.0, dt)
        if self.tucked and time_hour() >= focus.MORNING_HOUR:
            self.tucked = False                  # morning: it gets up by itself again
        if not self.tucked and idle_for < 1.0 and cursor is not None and \
                math.hypot(cursor[0] - self.x, cursor[1] - (self.y - self.height * 0.6)) < self.height * 0.9:
            self.wake(True)
            return
        if self.time >= self.zzz_at:
            self.zzz_at = self.time + 1.7
            h = self.height
            self.fx.append(dict(kind='zzz', x=h * 0.16, y=-h * 1.0, vx=h * 0.06, vy=-h * 0.09,
                                age=0.0, life=2.2, size=h * 0.11))

    def wake(self, startled=True):
        if self.state != 'sleep':
            return
        self.tucked = False
        self.state, self.age = 'idle', 0.0
        self.lean = 0.0
        self.next = self.rng.uniform(2.0, 5.0)
        if startled:
            self.set_expr('surprised', 0.9)
            self.emit('sound', 'wake')
            self.say('wake', 0.6)
            self.hop_to((self.x, self.y))
        else:
            self.goal = rig.pose('neutral')

    # ------------------------------------------------------- tongue + fly ----
    def flick_k(self):
        """How far the tongue is out: shoots out fast, comes back slower."""
        t = self.flick_t
        if t < 0.08:
            return t / 0.08
        if t < 0.12:
            return 1.0
        return max(0.0, 1.0 - (t - 0.12) / 0.14)

    def _start_flick(self, target, fly):
        self.state, self.age = 'flick', 0.0
        self.flick_t = 0.0
        self.target = target
        self.fly = fly
        self.look_goal = [clamp(target[0] / (self.height * 0.5), -1.0, 1.0),
                          clamp(target[1] / (self.height * 0.5), -1.0, 1.0)]

    def _flick(self, dt, cursor, idle_for):
        self.flick_t += dt
        t = self.flick_t
        if t < 0.12:
            return
        if self.fly is not None:
            k = self.flick_k()
            self.fly.x = lerp(0.0, self.target[0], k)
            self.fly.y = lerp(-self.height * 0.73, self.target[1], k)
        if t < 0.26:
            return
        self.state, self.age = 'idle', 0.0
        if self.fly is not None:
            self.flies_eaten += 1
            self.fly = None
            self.set_expr('happy', 1.4)
            self.emit('sound', 'gulp')
            self.say('catch', 0.5)
            self.reward(hunger=8.0, bond=1.0)                # a fly is a snack
            if self.stats is not None:
                self.stats.counts['flies'] += 1
        elif self.flick_food is not None:
            food, self.flick_food = self.flick_food, None
            if food in self.foods:
                self.foods.remove(food)
            self.emit('eaten', food)                        # the host takes the plate away
            self.set_expr('love', 1.4)
            self.emit('sound', 'gulp')
            self.say('feed', 0.6)
            self.reward(bond=3.0, **food['effects'])
            if self.stats is not None:
                self.stats.counts['fed'] += 1
        self.next = self.rng.uniform(2.0, 6.0)

    def _flies(self, dt):
        if self.fly is None:
            if self.time >= self.fly_at:
                self.fly_at = self.time + self.rng.uniform(14.0, 34.0)
                side = self.rng.choice((-1, 1))
                self.fly = Fly(side * self.height * 1.5, -self.height * 1.3, self.rng.random() * 6.28)
            return
        fly, h = self.fly, self.height
        fly.age += dt
        fly.phase += dt * self.rng.uniform(5.0, 9.0)
        # it spirals in towards the pet until it is within reach of the tongue
        r = h * (1.25 - 0.9 * clamp(fly.age / 5.0, 0.0, 1.0))
        tx = r * math.cos(fly.phase)
        ty = -h * 0.95 + r * 0.55 * math.sin(fly.phase) + h * 0.08 * math.sin(fly.phase * 3.1)
        fly.x += (tx - fly.x) * ease(3.0, dt)
        fly.y += (ty - fly.y) * ease(3.0, dt)
        if fly.age > fly.life:
            self.fly = None
        elif fly.age > 1.2 and math.hypot(fly.x, fly.y + h * 0.73) < h * 0.4 and self.time >= self.react_until:
            self._start_flick((fly.x, fly.y), fly)
            self.emit('sound', 'snap')

    def hover(self, dt, cursor):
        """The cursor resting on its face gets licked.  With the teaser wand out, a wiggle
        anywhere near its mouth gets pounced on, and that cheers it up."""
        if self.state != 'idle' or cursor is None:
            self.hover_t = max(0.0, self.hover_t - dt * 2.0)
            return
        dx, dy = cursor[0] - self.x, cursor[1] - self.y
        if self.wand and math.hypot(dx, dy + self.height * 0.6) < self.height * 0.5 \
                and self.time - self.lick_at > 2.5 and self.time >= self.react_until and self.fly is None:
            self.lick_at = self.time
            self._start_flick((dx, dy), None)
            self.emit('sound', 'snap')
            self.reward(mood=4.0, bond=1.0)
            self.say('wand', 0.25)
        elif self.on_face(cursor[0], cursor[1]):
            self.hover_t += dt
            if self.hover_t > 0.7 and self.time >= self.react_until and self.fly is None:
                self.hover_t = 0.0
                self._start_flick((dx, dy), None)
                self.emit('sound', 'snap')
                self._seen('lick')
        else:
            self.hover_t = max(0.0, self.hover_t - dt * 2.0)

    # -------------------------------------------------------------- pokes ----
    def click(self, part):
        """A tap on the pet: on the head it is a pat, lower down it is a poke."""
        if self.state == 'sleep':
            self.wake(True)
            return
        if self.state != 'idle':
            return
        h = self.height
        if part == 'head':
            self.set_expr('love', 1.8)
            self._hearts(4)
            self.emit('sound', 'pat')
            self.say('pat', 0.4)
            self.clicks = []                              # pats never annoy it
            if self.time - self.pat_at > 2.0:             # ... but they only bring you closer now and then
                self.pat_at = self.time
                self.reward(mood=3.0, bond=2.0)
                if self.stats is not None:
                    self.stats.counts['pats'] += 1
            return
        self.clicks = [t for t in self.clicks if self.time - t < CLICK_WINDOW] + [self.time]
        n = len(self.clicks)
        if n >= 5:
            self.set_expr('angry', 2.6)
            for side in (-1, 1):                          # little steam puffs by the head
                self.fx.append(dict(kind='puff', x=side * h * 0.36, y=-h * 1.0, vx=side * h * 0.22,
                                    vy=-h * 0.12, age=0.0, life=0.7, size=h * 0.07))
            self.emit('sound', 'croak_angry')
            self.say('angry', 0.8)
            self.clicks = []
            self.reward(mood=-4.0)                         # teased, not amused
        elif n == 4:
            self.set_expr('sulky', 2.0)
            self.emit('sound', 'huff')
            self.say('tease', 0.6)
        else:
            r = self.rng.random()
            if r < 0.3:
                self.set_expr('laugh', 1.5)
                self.emit('sound', 'happy')
                self._hearts(2)
                if self.can_trick:
                    self.trick_left = 2                   # and then it cannot help showing off
            elif r < 0.55:
                self.set_expr('love', 1.6, tongue_out=0.8)
                self._hearts(3)
                self.emit('sound', 'croak')
                self.say('pat', 0.3)
            elif r < 0.8:
                self.set_expr('surprised', 0.9)
                self.emit('sound', 'croak_q')
                self.say('tease', 0.5)
            else:
                self.set_expr('happy', 1.4)
                self.emit('sound', 'croak')
                self.say('idle', 0.5)

    def greet(self):
        """Called from the tray: a croak and a happy face."""
        if self.state == 'sleep':
            self.wake(True)
            return
        if self.state != 'idle':
            return
        self.set_expr('laugh', 1.6)
        self.emit('sound', 'happy')
        self.say('greet' if not self.greeted else hour_pool(time_hour()), 1.0)
        self.greeted = True
        self.reward(bond=1.0)
        if self.gift_hearts:
            self._hearts(10)

    # ------------------------------------------------------------- working ----
    def celebrate(self):
        """A little show of joy for something you finished: cheering pose, hearts, a laugh."""
        if self.state == 'sleep':
            self.wake(False)
        if self.state != 'idle':
            return
        self.set_expr('laugh', 2.0)
        self.emit('sound', 'happy')
        self._hearts(6)
        if self.can_trick:
            self.trick_left = 2

    def set_focus(self, on):
        """Focus time: it settles down beside you and keeps quiet till the session ends."""
        if on == self.focus:
            return
        self.focus = on
        self.react_until = 0.0
        self.fly = None
        if on:
            self.goal = rig.pose('neutral', lid_l=0.12, lid_r=0.12)     # a patient, listening look
            self.speak(random.choice(focus.LINES['focus_on']))
        else:
            self.goal = rig.pose('neutral')

    def tuck_in(self):
        """Bedtime: it curls up and stays down until morning, whatever the mouse does."""
        self.focus = False
        self.tucked = True
        self.sleep()

    # -------------------------------------------------------------- extras ----
    def _hearts(self, n):
        h = self.height
        for _ in range(n):
            self.fx.append(dict(kind='heart', x=self.rng.uniform(-0.22, 0.22) * h, y=-h * self.rng.uniform(0.95, 1.15),
                                vx=self.rng.uniform(-0.12, 0.12) * h, vy=-h * self.rng.uniform(0.25, 0.45),
                                age=0.0, life=self.rng.uniform(0.9, 1.4), size=h * self.rng.uniform(0.055, 0.085)))

    def _step_fx(self, dt):
        alive = []
        for f in self.fx:
            f['age'] += dt
            f['x'] += f['vx'] * dt
            f['y'] += f['vy'] * dt
            if f['age'] < f['life']:
                alive.append(f)
        self.fx = alive


def time_hour():
    return datetime.datetime.now().hour
