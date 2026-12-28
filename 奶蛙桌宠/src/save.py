"""Settings and saves, kept in %APPDATA%\\NaiwaPet next to NaivaMerge / NaivaZuma."""
import json
import os
import sys

SIZES = (('小', 130), ('中', 190), ('大', 250))      # name, on-screen height in pixels
DEFAULTS = dict(size='中', mute=False, x=None, y=None)


def data_dir():
    base = os.environ.get('APPDATA') or os.path.expanduser('~')
    d = os.path.join(base, 'NaiwaPet')
    os.makedirs(d, exist_ok=True)
    return d


def load(name, fallback):
    """A JSON file from the data dir, or a copy of `fallback` when missing or broken."""
    try:
        with open(os.path.join(data_dir(), name), encoding='utf-8') as f:
            data = json.load(f)
        return dict(fallback, **data) if isinstance(data, dict) else dict(fallback)
    except Exception:
        return dict(fallback)


def save(name, data):
    try:
        with open(os.path.join(data_dir(), name), 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
    except Exception:
        pass


def height_for(size_name):
    for name, h in SIZES:
        if name == size_name:
            return h
    return SIZES[1][1]


def append_log(text, name='error.log', cap=20000):
    """Keep the tail of a log file: a windowed build has no stderr to print errors to."""
    try:
        path = os.path.join(data_dir(), name)
        old = ''
        if os.path.exists(path):
            with open(path, encoding='utf-8', errors='replace') as f:
                old = f.read()
        with open(path, 'w', encoding='utf-8') as f:
            f.write((old + text)[-cap:])
    except Exception:
        pass


# ------------------------------------------------------------ autostart ----
RUN_KEY = r'Software\Microsoft\Windows\CurrentVersion\Run'


def _command():
    """What Windows should launch.  Only a frozen exe has a stable path to register;
    a source checkout has not, and then there is nothing to offer."""
    exe = sys.executable if getattr(sys, 'frozen', False) and sys.platform == 'win32' else ''
    return '"%s"' % exe if exe else ''


def autostart():
    """Whether the pet is registered to start when you log in."""
    if not _command():
        return False
    try:
        import winreg
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, RUN_KEY) as key:
            return winreg.QueryValueEx(key, 'NaiwaPet')[0] == _command()
    except OSError:
        return False


def set_autostart(on):
    """Register or unregister the exe under your own Run key; returns whether it took."""
    if not _command():
        return False
    import winreg
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, RUN_KEY, 0, winreg.KEY_SET_VALUE) as key:
            if on:
                winreg.SetValueEx(key, 'NaiwaPet', 0, winreg.REG_SZ, _command())
            else:
                winreg.DeleteValue(key, 'NaiwaPet')
    except OSError:
        return False
    return True
