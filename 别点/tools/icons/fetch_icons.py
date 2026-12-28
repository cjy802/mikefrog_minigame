# 从 GitHub 上整理好的 Windows 7 图标库里按文件夹下载 .ico 文件。
# 用法：python -I fetch_icons.py <目标目录> <文件夹名>...
import json
import os
import subprocess
import sys
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor

API = 'https://api.github.com/repos/visnalize/resources/contents/icons/win7/'
RAW = 'https://cdn.jsdelivr.net/gh/visnalize/resources@main/icons/win7/'
RAW_FALLBACK = 'https://raw.githubusercontent.com/visnalize/resources/main/icons/win7/'


def get(url):
    req = urllib.request.Request(url, headers={'User-Agent': 'curl/8.5'})
    with urllib.request.urlopen(req, timeout=60) as r:
        return r.read()


def fetch(folder, dest):
    out_dir = os.path.join(dest, folder)
    os.makedirs(out_dir, exist_ok=True)
    try:
        items = json.loads(get(API + urllib.parse.quote(folder)))
    except Exception as e:
        print('LIST FAIL %s: %s' % (folder, e), flush=True)
        return
    names = [i['name'] for i in items if i['type'] == 'file']

    def one(name):
        out = os.path.join(out_dir, name)
        if os.path.exists(out) and os.path.getsize(out) > 0:
            return None
        # 文件下载用 curl：这台机器上 Python 直连会被对方重置连接
        rel = '/' + urllib.parse.quote(folder) + '/' + urllib.parse.quote(name)
        for base in (RAW, RAW_FALLBACK):
            try:
                r = subprocess.run(['curl', '-s', '--max-time', '45', '--retry', '2', '-o', out, base[:-1] + rel], capture_output=True)
                if r.returncode == 0 and os.path.exists(out) and os.path.getsize(out) > 0:
                    return None
                if os.path.exists(out):
                    os.remove(out)
            except Exception as e:
                err = e
        return '%s: download failed' % name

    with ThreadPoolExecutor(6) as ex:
        bad = [b for b in ex.map(one, names) if b]
    print('%-40s %d files, %d failed' % (folder, len(names), len(bad)), flush=True)
    for b in bad:
        print('   ', b, flush=True)


if __name__ == '__main__':
    dest = sys.argv[1]
    for name in sys.argv[2:]:
        fetch(name, dest)
