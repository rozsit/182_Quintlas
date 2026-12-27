# -*- mode: python ; coding: utf-8 -*-
"""PyInstaller spec for Quintlas: a folder with Quintlas.exe.

Do not run this file directly, use:  python packaging/build.py
"""

import sys
from fnmatch import fnmatch
from pathlib import Path

ROOT = Path(SPECPATH).parent  # SPECPATH is set by PyInstaller: the packaging folder
sys.path.insert(0, str(ROOT / "src"))
from quintlas import __app_name__, __version__  # noqa: E402

datas = [
    (str(ROOT / "resources"), "resources"),
    (str(ROOT / "LICENSE"), "."),
]

# only the data scripts and the tests need these
excludes = [
    "tkinter", "PyQt5", "PyQt6", "PySide2", "numpy", "shapely", "babel",
    "requests", "PIL", "pytest",
]

# collected by PyInstaller, but never used by the game
EXCLUDED_FILES = (
    "pyside6/opengl32sw.dll",  # software OpenGL fallback
    "pyside6/translations/*",  # Qt's own UI translations, the game is English
    "pyside6/qt/translations/*",
)


def strip_unused(entries):
    def is_used(entry) -> bool:
        destination = entry[0].replace("\\", "/").lower()
        return not any(fnmatch(destination, pattern) for pattern in EXCLUDED_FILES)

    return [entry for entry in entries if is_used(entry)]


analysis = Analysis(
    [str(ROOT / "main.py")],
    pathex=[str(ROOT / "src")],
    datas=datas,
    excludes=excludes,
)
analysis.binaries = strip_unused(analysis.binaries)
analysis.datas = strip_unused(analysis.datas)
pyz = PYZ(analysis.pure)

version_info = None
if sys.platform == "win32":
    # file properties shown by Explorer (Details tab)
    from PyInstaller.utils.win32.versioninfo import (
        FixedFileInfo, StringFileInfo, StringStruct, StringTable, VarFileInfo, VarStruct,
        VSVersionInfo,
    )

    numbers = (*(int(part) for part in __version__.split(".")), 0)[:4]
    version_info = VSVersionInfo(
        ffi=FixedFileInfo(filevers=numbers, prodvers=numbers),
        kids=[
            StringFileInfo([StringTable("040904B0", [
                StringStruct("ProductName", __app_name__),
                StringStruct("FileDescription", f"{__app_name__} geography quiz"),
                StringStruct("FileVersion", __version__),
                StringStruct("ProductVersion", __version__),
                StringStruct("LegalCopyright", "Tamás Rózsahegyi, GPL-3.0-or-later"),
                StringStruct("OriginalFilename", f"{__app_name__}.exe"),
            ])]),
            VarFileInfo([VarStruct("Translation", [1033, 1200])]),
        ],
    )

exe = EXE(
    pyz,
    analysis.scripts,
    [],
    exclude_binaries=True,
    name=__app_name__,
    console=False,  # no console window behind the game
    upx=False,  # UPX-packed files often trigger antivirus false alarms
    icon=str(ROOT / "resources" / "icons" / "quintlas.ico"),
    version=version_info,
)

COLLECT(exe, analysis.binaries, analysis.datas, upx=False, name=__app_name__)
