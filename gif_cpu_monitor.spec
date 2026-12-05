# -*- mode: python ; coding: utf-8 -*-
import os
import sys
from pathlib import Path

conda_bin = Path(sys.prefix) / 'Library' / 'bin'
conda_dlls = [(str(conda_bin / name), '.') for name in
              ('libmpdec-4.dll', 'libbz2.dll', 'ffi.dll')
              if (conda_bin / name).exists()]


a = Analysis(
    ['main.py'],
    pathex=[],
    binaries=conda_dlls,
    datas=[(os.environ.get('GIF_BUILD_SOURCE', 'animation.gif'), '.')],
    hiddenimports=[],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    noarchive=False,
    optimize=0,
)
pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.datas,
    [],
    name=os.environ.get('GIF_BUILD_NAME', 'gif_cpu_monitor'),
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
)
