# -*- mode: python ; coding: utf-8 -*-
"""One-file build for 奶蛙桌宠.

Run from the project folder:

    python -m PyInstaller --noconfirm --clean tools/build.spec

The pet needs PySide6-Essentials (Core, Gui, Widgets, Network) and pygame's
mixer, and nothing else from the environment: numpy and OpenCV are bake tools
only, so they stay out along with the unused pygame modules and a pile of
stdlib.  The OpenSSL DLLs are added by hand: Qt's TLS backend loads them at
run time and they live in conda's Library/bin, where a dependency scan of the
plugins can miss them.  ICU is left out on purpose; see the filter below.
"""
import os
import sys

ROOT = os.path.dirname(SPECPATH)
ASSETS = ('pet', 'skins', 'emotes', 'icon.ico')    # not assets/src: the raw paintings are only for re-baking

EXCLUDES = [
    # bake tools only
    'numpy', 'cv2', 'numpy.core._multiarray_umath',
    'yaml', 'psutil', 'threadpoolctl', 'pyexpat',
    # unused heavyweight stdlib
    'unittest', 'doctest', 'pdb', 'pydoc', 'pydoc_data', 'bdb',
    'statistics', 'decimal', '_decimal', '_pydecimal',
    'lzma', '_lzma', 'bz2', '_bz2', '_zstd',
    'sqlite3', '_sqlite3', 'tkinter', '_tkinter',
    'curses', '_curses', '_curses_panel',
    'multiprocessing', '_multiprocessing', 'concurrent',
    'tarfile', 'pickle', 'subprocess', '_wmi', '_queue',
    # packaging tools
    'setuptools', 'pkg_resources', 'packaging', 'wheel', 'pip',
    # pygame modules the pet never touches (it only builds Sounds from raw samples).
    # image and transform stay: pygame's own start-up reaches for them.
    'typing_extensions',
    'pygame._sdl2', 'pygame._sdl2.audio', 'pygame._sdl2.video', 'pygame._sdl2.sdl2',
    'pygame.freetype', 'pygame._freetype',
    'pygame.font', 'pygame.sysfont', 'pygame.ftfont',
]

# SDL loads these on demand to decode files the pet never opens; text goes through Qt
DROP = {
    'libjpeg-62.dll', 'libtiff-5.dll', 'libwebp-7.dll', 'libwebpdemux-2.dll',
    'libxmp.dll', 'libopus-0.dll', 'libopusfile-0.dll', 'libogg-0.dll',
    'libwavpack-1.dll', 'libmpg123-0.dll', 'libflac-8.dll', 'libmodplug-1.dll',
    'portmidi.dll',
    'sdl2_ttf.dll', 'freetype.dll',
    # Win10+ ships this in System32
    'ucrtbase.dll',
}

openssl = [os.path.join(sys.prefix, 'Library', 'bin', name) for name in ('libssl-3-x64.dll', 'libcrypto-3-x64.dll')]
openssl = [(path, '.') for path in openssl if os.path.exists(path)]

a = Analysis(
    [os.path.join(ROOT, 'src', 'main.py')],
    pathex=[os.path.join(ROOT, 'src')],
    binaries=openssl,
    datas=[(os.path.join(ROOT, 'assets', name), os.path.join('assets', name)) for name in ASSETS],
    hiddenimports=[],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=EXCLUDES,
    noarchive=False,
    optimize=2,
)

# The hooks copy DLLs to the archive root and package collection adds a second
# copy under PySide6\ or pygame\.  Keep one copy per DLL, preferring the
# top-level one.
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
    # Qt calls into the ICU that Windows itself keeps in System32, and PySide6 ships none.
    # Any icu*.dll the scan digs up elsewhere on this machine is some other version whose
    # exports carry a suffix; bundled, it would shadow the right one and Qt would not load.
    if name in DROP or name.startswith('api-ms-win-') or name.startswith('icu'):
        continue
    binaries.append((dest, src, kind))
a.binaries = binaries

pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.datas,
    [],
    name='奶蛙桌宠',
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
