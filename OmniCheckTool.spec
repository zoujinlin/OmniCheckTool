# -*- mode: python ; coding: utf-8 -*-
"""PyInstaller spec for OmniCheckTool.

Build commands:
    pyinstaller OmniCheckTool.spec          # default (onedir)
    pyinstaller OmniCheckTool.spec --clean   # rebuild from scratch
"""

import os
import sys
import importlib.util

block_cipher = None

# ── Locate package data that PyInstaller cannot auto-detect ──────────

def _pkg_data_dir(package_name: str) -> str:
    """Return the install directory of *package_name*."""
    spec = importlib.util.find_spec(package_name)
    if spec is None or spec.origin is None:
        raise ImportError(f"Cannot find package: {package_name}")
    return os.path.dirname(spec.origin)


# customtkinter ships JSON themes and assets that must be bundled.
ctk_dir = _pkg_data_dir("customtkinter")

# tkinterdnd2 ships a platform-specific Tcl extension.
try:
    tkdnd_dir = _pkg_data_dir("tkinterdnd2")
    tkdnd_datas = [(tkdnd_dir, "tkinterdnd2")]
except ImportError:
    tkdnd_datas = []

# ── Analysis ─────────────────────────────────────────────────────────

a = Analysis(
    ["main.py"],
    pathex=[],
    binaries=[],
    datas=[
        (ctk_dir, "customtkinter"),
        *tkdnd_datas,
    ],
    hiddenimports=[
        "customtkinter",
        "tkinterdnd2",
        "algorithms",
        "algorithms.base",
        "algorithms.md5",
        "algorithms.sha1",
        "algorithms.sha256",
        "algorithms.sha512",
        "algorithms.sha3_256",
        "algorithms.crc32",
        "algorithms.registry",
        "core",
        "core.engine",
        "core.task_manager",
        "gui",
        "gui.app",
        "gui.theme",
        "gui.components",
        "gui.components.controls",
        "gui.components.drop_zone",
        "gui.components.history_panel",
        "gui.components.result_panel",
        "gui.components.settings_dialog",
        "gui.components.help_dialog",
        "i18n",
        "i18n.locale_manager",
        "i18n.locales",
        "i18n.help_content",
        "utils",
        "utils.clipboard",
        "utils.config",
        "utils.file_utils",
        "utils.validators",
        "version",
    ],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

# ── Single-file executable ───────────────────────────────────────────

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.zipfiles,
    a.datas,
    [],
    name="OmniCheckTool",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,            # GUI app — no console window
    disable_windowed_traceback=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
)
