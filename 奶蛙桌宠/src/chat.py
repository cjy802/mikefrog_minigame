"""Talking to a large language model through an OpenAI-compatible chat API.

Only the request and the parsing live here; the HTTP call belongs to Qt, so
the self-test can drive a whole conversation against a fake server and never
touch the network.  Without a key, Chat.local() answers from a few canned lines.
"""
import datetime
import json
import re
import random

MOODS = {                      # the tag the model picks -> the expression the pet pulls
    '开心': 'laugh', '难过': 'sulky', '生气': 'angry', '害羞': 'love', '疑惑': 'confused',
    '困': 'sleepy', '惊讶': 'surprised', '平静': 'neutral',
}
PRESETS = [                    # name, base URL (OpenAI-compatible)
    ('智谱 GLM（bigmodel.cn）', 'https://open.bigmodel.cn/api/paas/v4'),
    ('DeepSeek', 'https://api.deepseek.com/v1'),
    ('Ollama（本机）', 'http://127.0.0.1:11434/v1'),
]
HISTORY = 12                   # earlier turns the model gets to see
NOTES = 20                     # things about you it may keep in mind

FAIL = {                       # what it says when the call went wrong
    0: '呱……连不上脑子，看看网络，呱。',
    401: '呱……它说钥匙（API Key）不对，去设置里看看，呱。',
    404: '呱……地址或模型名不对，去设置里看看，呱。',
    429: '呱……它说太频繁了，等一会儿再说，呱。',
}

PERSONA = """你是奶蛙，一只住在主人 Windows 桌面上的小宠物：奶黄色、圆滚滚、灰绿色大眼睛，贪吃、爱犯困、情绪都写在脸上，把主人当成最亲的人。
说话的规则：
1. 每次回复都用一个情绪标签开头，只能从【开心】【难过】【生气】【害羞】【疑惑】【困】【惊讶】【平静】里选一个。
2. 一两句话就说完，一共不超过 40 个字，口语、可爱，可以带一两个「呱」。
3. 不用列表、标题、代码块，不放表情符号。
4. 主人告诉了你该记住的事（名字、喜好、习惯、重要日子）时，在最后另起一行写：[记住: 一句话]
例如：
【开心】呱！今天也要一起加油，呱。
[记住: 主人养了一只叫豆豆的猫]"""

LOCAL = {                      # with no model behind it
    'greet': (['呱！你好呀，呱。', '呱呱！你来啦。'], 'happy'),
    'name': (['我叫奶蛙，呱。你叫什么名字呀？', '奶蛙，呱。记住我了吗？'], 'confused'),
    'love': (['我也最喜欢你了，呱……', '（脸红）呱。'], 'love'),
    'food': (['有吃的吗？苍蝇就很好，呱。', '呱……说得我自己都饿了。'], 'laugh'),
    'sleep': (['呼……呱。', '困了就眯一会儿嘛，呱。'], 'sleepy'),
    'else': (['呱？', '呱呱。', '（歪头）呱？', '呱——我没太听懂，但你跟我说话我就开心，呱。'], 'neutral'),
}
KEYWORDS = [
    ('greet', ('你好', '嗨', '哈喽', '在吗')), ('name', ('名字', '叫什么', '你是谁')),
    ('love', ('喜欢', '爱你', '想我')), ('food', ('吃', '饿', '苍蝇', '零食')), ('sleep', ('睡', '累', '困')),
]


class Chat:
    def __init__(self, settings=None):
        settings = settings if isinstance(settings, dict) else {}
        self.base = str(settings.get('base') or '').rstrip('/')
        self.model = str(settings.get('model') or '')
        self.key = str(settings.get('key') or '')
        self.memory = [m.strip() for m in settings.get('memory', []) if isinstance(m, str) and m.strip()][-NOTES:] \
            if isinstance(settings.get('memory'), list) else []
        self.history = []                     # (role, text) from this session only
        self.pending = ''                     # what you just said, until the answer comes

    @property
    def ready(self):
        return bool(self.base and self.model and self.key)

    def settings(self):
        return dict(base=self.base, model=self.model, key=self.key)

    # ------------------------------------------------------------- asking ----
    def request(self, text, context=''):
        """The POST to make, as (url, headers, body in bytes)."""
        self.pending = text
        system = PERSONA
        if self.memory:
            system += '\n\n你已经知道的、关于主人的事：\n' + '\n'.join('- ' + m for m in self.memory)
        system += '\n现在是 %s。' % datetime.datetime.now().strftime('%H:%M')
        if context:
            system += '\n' + context
        messages = ([dict(role='system', content=system)] + [dict(role=role, content=old) for role, old in self.history]
                    + [dict(role='user', content=text)])
        body = dict(model=self.model, messages=messages, temperature=0.8, max_tokens=160)
        return (self.base + '/chat/completions',
                {'Content-Type': 'application/json', 'Authorization': 'Bearer ' + self.key},
                json.dumps(body, ensure_ascii=False).encode('utf-8'))

    def parse(self, status, body):
        """Turn the server's answer into (what to show, expression or None, notes to keep).
        Whatever went wrong comes back as a friendly line, never an exception."""
        try:
            data = json.loads(bytes(body).decode('utf-8', 'replace'))
        except ValueError:
            data = None
        choices = data.get('choices') if isinstance(data, dict) else None
        first = choices[0] if isinstance(choices, list) and choices and isinstance(choices[0], dict) else {}
        content = first.get('message', {}).get('content') if isinstance(first.get('message'), dict) else None
        if status != 200 or not isinstance(content, str):
            return (FAIL.get(status, FAIL[0]), None, [])
        text, mood, notes = self.unpack(content)
        self.history += [('user', self.pending), ('assistant', content)]
        self.history = self.history[-HISTORY:]
        return (text, mood, notes)

    @staticmethod
    def unpack(content):
        """Split a reply into its mood tag, what to show, and what to remember."""
        notes = [n.strip() for n in re.findall(r'\[记住[:：]\s*([^\]\n]{1,60})\]', content)]
        text = re.sub(r'\[记住[:：][^\]]*\]', '', content).strip()
        mood = None
        tag = re.match(r'^\s*[【\[]\s*(开心|难过|生气|害羞|疑惑|困|惊讶|平静)\s*[】\]]', text)
        if tag:
            mood = MOODS[tag.group(1)]
            text = text[tag.end():].strip()
        return text, mood, notes

    def local(self, text):
        """With no model behind it: a canned line picked by what you said."""
        for mood, words in KEYWORDS:
            if any(word in text for word in words):
                return random.choice(LOCAL[mood][0]), LOCAL[mood][1]
        return random.choice(LOCAL['else'][0]), LOCAL['else'][1]

    # ------------------------------------------------------------- memory ----
    def remember(self, notes):
        """Keep what it learned about you, newest last, never more than NOTES lines."""
        for note in notes:
            if note and note not in self.memory:
                self.memory.append(note)
        self.memory = self.memory[-NOTES:]
        return len(self.memory)

    def forget(self):
        self.memory = []
