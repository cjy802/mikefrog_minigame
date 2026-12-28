"""What the pet has got: 饱食 / 心情 / 精力, and how close it feels to you.

Pure data plus the rules, so the self-test can run it without a window.
Nothing here punishes: the numbers sink slowly and bottom out well above zero.
"""
import time

MAX = 100.0
FLOOR = 5.0                  # no need ever drops below this, however long you are away
DECAY = dict(hunger=9.0, mood=6.0, energy=7.0)      # points an hour while it is awake
SLEEP_GAIN = 26.0                                    # energy an hour while it sleeps
LEVELS = (0, 30, 80, 150, 250, 380, 540, 730, 950, 1200)     # bond points for levels 1..10

# name, glyph, what it does
FOODS = [
    ('苍蝇', '\U0001fab0', dict(hunger=22, mood=2)),
    ('薄荷奶糖', '\U0001f36c', dict(mood=12, hunger=4)),
    ('草莓奶昔', '\U0001f95b', dict(hunger=10, mood=8, energy=8)),
    ('蓝莓布丁', '\U0001f36e', dict(hunger=12, mood=8)),
    ('柠檬雪芭', '\U0001f366', dict(hunger=8, mood=10)),
    ('葡萄果冻', '\U0001f347', dict(hunger=9, mood=9)),
    ('蜜桃布丁', '\U0001f351', dict(hunger=11, mood=8)),
]

# bond level -> (kind, label); the host decides what to do with each kind
UNLOCKS = {
    2: ('flag', '奶家人小旗'),
    3: ('trick', '新动作：开心时连蹦两下'),
    4: ('bow', '薄荷绿领结'),
    5: ('skin', '粉色皮肤'),
    8: ('skin', '红色皮肤'),
    10: ('hearts', '打招呼时撒一波爱心'),
}

STAT_LABELS = (('hunger', '饱食'), ('mood', '心情'), ('energy', '精力'))
UNLOCK_LABEL = {'flag': '奶家人小旗', 'bow': '薄荷领结'}       # toggles on the status card
SKIN_FOR = {'粉色皮肤': 'pink', '红色皮肤': 'red'}              # unlock label -> baked skin


def clamp(v, lo, hi):
    return lo if v < lo else hi if v > hi else v


class Stats:
    """The three needs, the bond, and a log of which moods it has shown."""

    def __init__(self, bond=0.0):
        """A fresh pet starts on good numbers and no bond; `bond` is where it starts."""
        self.now = time.time()
        self.needs = dict(hunger=80.0, mood=80.0, energy=90.0)
        self.bond = bond
        self.seen = []                      # mood names, for the emote album
        self.counts = dict(flies=0, pats=0, fed=0)
        self.skin = 'yellow'
        self.worn = set()                   # kinds of accessory switched on
        self.level = self.level_for(self.bond)

    # ------------------------------------------------------------- levels ----
    @staticmethod
    def level_for(bond):
        return 1 + sum(1 for need in LEVELS[1:] if bond >= need)

    def unlocked(self):
        """Every (kind, label) its bond level has earned so far."""
        return [UNLOCKS[lv] for lv in sorted(UNLOCKS) if lv <= self.level]

    # --------------------------------------------------------------- time ----
    def tick(self, dt, sleeping):
        """Needs sink while it is awake; asleep, only energy moves, and it climbs."""
        hours = dt / 3600.0
        if sleeping:
            self.needs['energy'] = clamp(self.needs['energy'] + SLEEP_GAIN * hours, 0.0, MAX)
            return
        for key, rate in DECAY.items():
            self.needs[key] = clamp(self.needs[key] - rate * hours, FLOOR, MAX)

    def away(self, seconds):
        """Settle the time you were gone: it napped, and got a little peckish."""
        hours = min(max(seconds, 0.0) / 3600.0, 48.0)      # beyond two days nothing changes
        self.needs['hunger'] = clamp(self.needs['hunger'] - DECAY['hunger'] * hours, FLOOR, MAX)
        self.needs['mood'] = clamp(self.needs['mood'] - DECAY['mood'] * hours * 0.5, FLOOR, MAX)
        self.needs['energy'] = clamp(self.needs['energy'] + SLEEP_GAIN * hours, 0.0, MAX)

    # -------------------------------------------------------------- gains ----
    def add(self, hunger=0.0, mood=0.0, energy=0.0, bond=0.0):
        """Change needs and bond; returns the new level if it just went up, else None."""
        for key, amount in (('hunger', hunger), ('mood', mood), ('energy', energy)):
            if amount:
                self.needs[key] = clamp(self.needs[key] + amount, 0.0, MAX)
        self.bond = max(0.0, self.bond + bond)
        level = self.level_for(self.bond)
        went_up = level > self.level
        self.level = level
        return level if went_up else None

    def note(self, mood):
        """It has shown this mood at least once: lights up the album."""
        if mood not in self.seen:
            self.seen.append(mood)

    # ----------------------------------------------------------- save/load ----
    def dump(self):
        return dict(needs=dict(self.needs), bond=self.bond, seen=list(self.seen), counts=dict(self.counts),
                    skin=self.skin, worn=sorted(self.worn), at=time.time())

    @classmethod
    def load(cls, data):
        out = cls()
        if isinstance(data, dict):
            for key in out.needs:
                if isinstance(data.get('needs'), dict) and isinstance(data['needs'].get(key), (int, float)):
                    out.needs[key] = clamp(float(data['needs'][key]), 0.0, MAX)
            if isinstance(data.get('bond'), (int, float)):
                out.bond = max(0.0, float(data['bond']))
            out.seen = [m for m in data.get('seen', []) if isinstance(m, str)]
            for key in out.counts:
                if isinstance(data.get('counts'), dict) and isinstance(data['counts'].get(key), int):
                    out.counts[key] = max(0, data['counts'][key])
            if isinstance(data.get('skin'), str):
                out.skin = data['skin']
            out.worn = set(w for w in data.get('worn', []) if isinstance(w, str))
            out.level = out.level_for(out.bond)
            away = time.time() - data['at'] if isinstance(data.get('at'), (int, float)) else 0.0
            out.away(away)
        return out
