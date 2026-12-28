# 把挑好的 .ico / .png 图标导出成网页用的几种尺寸的 PNG。
# 用法：python -E -P export_icons.py <mapping.json> <图标根目录> <输出目录>
import json
import os
import sys
import warnings

from PIL import Image

warnings.filterwarnings('ignore')

mapping_path, base, out_dir = sys.argv[1], sys.argv[2], sys.argv[3]
SIZES = (16, 32, 48, 256)
os.makedirs(out_dir, exist_ok=True)

for name, src in json.load(open(mapping_path, encoding='utf-8')).items():
    path = os.path.normpath(os.path.join(base, src))
    frames = {}
    if src.lower().endswith('.ico'):
        ico = Image.open(path)
        # 挑每个尺寸中色深最高的帧（避免 Pillow 默认取到 4-bit 16 色 Win95 兼容帧）
        for entry in sorted(ico.ico.entry, key=lambda e: (e.width, e.bpp)):
            w, h = entry.width or 256, entry.height or 256
            if w != h:
                continue
            try:
                frames[w] = ico.ico.getimage((w, h), bpp=entry.bpp).convert('RGBA')
            except Exception:
                try:
                    frames[w] = ico.ico.getimage((w, h)).convert('RGBA')
                except Exception as e:
                    print('  skip frame', (w, h), name, e)
    else:
        im = Image.open(path).convert('RGBA')
        frames[im.width] = im
    largest = max(frames)
    made = []
    for size in SIZES:
        if size in frames:
            img = frames[size]
        elif size < largest:
            img = frames[min(s for s in frames if s > size)].resize((size, size), Image.LANCZOS)
        else:
            continue  # 源图本身比目标小，不放大
        img.save(os.path.join(out_dir, '%s-%d.png' % (name, size)), optimize=True)
        made.append(size)
    print('%-18s frames=%s -> %s' % (name, sorted(frames), made))
