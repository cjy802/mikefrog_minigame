# -*- mode: python ; coding: utf-8 -*-
"""Minimal one-file build for 合成大奶蛙.

Run from the project folder:
    python -m PyInstaller --noconfirm --clean tools/build.spec

The game only needs pygame, so unused standard-library packages and numpy
(pulled in by pygame.sndarray, which the game never imports) are excluded,
and duplicate copies of pygame's DLLs are dropped.
"""
import os

ROOT = os.path.dirname(SPECPATH)

EXCLUDES = [
    # numpy alone is the biggest chunk of the stock build
    'numpy', 'yaml', 'psutil', 'threadpoolctl', 'pyexpat',
    # networking / crypto
    'ssl', '_ssl', '_hashlib', 'hmac',
    'socket', '_socket', 'select', 'selectors', 'ipaddress',
    'asyncio', '_asyncio', '_overlapped',
    'http', 'urllib', 'email', 'ftplib', 'imaplib', 'poplib', 'smtplib',
    'socketserver', 'xml', 'xmlrpc', 'html', 'csv',
    # unused heavyweight stdlib
    'unittest', 'doctest', 'pdb', 'pydoc', 'pydoc_data', 'bdb',
    'statistics', 'decimal', '_decimal', '_pydecimal',
    'lzma', '_lzma', 'bz2', '_bz2', '_zstd',
    'sqlite3', '_sqlite3', 'tkinter', '_tkinter',
    'curses', '_curses', '_curses_panel',
    'multiprocessing', '_multiprocessing', 'concurrent',
    'tarfile', 'unicodedata', 'pickle', 'subprocess',
    '_wmi', '_queue',
    # packaging tools
    'setuptools', 'pkg_resources', 'packaging', 'wheel', 'pip',
    # pygame modules the game never touches (keeps their .pyd files out)
    'typing_extensions',
    'pygame._sdl2', 'pygame._sdl2.audio', 'pygame._sdl2.video', 'pygame._sdl2.sdl2',
    'pygame.freetype', 'pygame._freetype',
    # text is baked into assets/ui, so no SDL_ttf / FreeType at run time
    'pygame.font', 'pygame.sysfont', 'pygame.ftfont',
]

a = Analysis(
    [os.path.join(ROOT, 'src', 'game.py')],
    pathex=[ROOT],
    binaries=[],
    datas=[(os.path.join(ROOT, 'assets'), 'assets')],
    hiddenimports=[],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=EXCLUDES,
    noarchive=False,
    optimize=2,
)

# pygame's hook copies its DLLs to the archive root, and package collection
# adds a second copy under pygame\. Keep one copy per DLL, preferring the
# root-level one (pygame also registers its own folder for DLL lookup).
by_name = {}
for dest, src, kind in a.binaries:
    name = os.path.basename(dest).lower()
    top_level = os.path.dirname(dest) in ('', '.')
    old = by_name.get(name)
    if old is None or (top_level and not old[0]):
        by_name[name] = (top_level, dest, src, kind)
binaries = []
for _top, dest, src, kind in by_name.values():
    name = os.path.basename(dest).lower()
    # Codec DLLs that SDL loads on demand; the game only decodes PNG/WAV.
    if name in {
        'libjpeg-62.dll', 'libtiff-5.dll', 'libwebp-7.dll', 'libwebpdemux-2.dll',
        'libxmp.dll', 'libopus-0.dll', 'libopusfile-0.dll', 'libogg-0.dll',
        'libwavpack-1.dll', 'portmidi.dll',
        # text is pre-rendered, so the font engine is not needed
        'sdl2_ttf.dll', 'freetype.dll',
        # Win10+ ships these in System32; the bundled copies exist for Win7/8.
        'ucrtbase.dll',
    } or name.startswith('api-ms-win-'):
        continue
    binaries.append((dest, src, kind))
a.binaries = binaries
a.datas = [d for d in a.datas if os.path.basename(d[0]).lower() != 'freesansbold.ttf']

pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.datas,
    [],
    name='合成大奶蛙',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,
    console=os.environ.get('NAIWA_CONSOLE') == '1',
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=os.path.join(ROOT, 'assets', 'icon.ico'),
)
