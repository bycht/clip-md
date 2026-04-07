# -*- mode: python ; coding: utf-8 -*-
# ClipMD PyInstaller 打包配置

import sys
from pathlib import Path
from PyInstaller.utils.hooks import collect_data_files

block_cipher = None
project_dir = Path(SPECPATH)

# jieba 词典数据文件
jieba_datas = collect_data_files('jieba')

a = Analysis(
    ['main.py'],
    pathex=[str(project_dir)],
    binaries=[],
    datas=[
        (str(project_dir / 'assets' / '*.ico'), 'assets'),
        (str(project_dir / 'translations' / '*.json'), 'translations'),
    ] + jieba_datas,
    hiddenimports=[
        'keyboard',
        'win32clipboard',
        'win32api',
        'win32con',
        'jieba',
    ],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[
        'matplotlib', 'numpy', 'pandas', 'scipy', 'PIL',
        'tkinter', '_tkinter',
        'unittest', 'pytest',
    ],
    noarchive=False,
    cipher=block_cipher,
)

pyz = PYZ(a.pure, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.datas,
    [],
    name='ClipMD',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,                   # --noconsole
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=str(project_dir / 'assets' / 'icon_dark.ico'),
    version=None,
)
