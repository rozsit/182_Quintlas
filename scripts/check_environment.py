"""Check that every package the game needs works on this Python version.

Run inside the activated environment:
    python check_environment.py
"""

import importlib.metadata
import platform
import subprocess
import sys
import tempfile
from collections.abc import Callable
from pathlib import Path

PACKAGES = (
    "PySide6", "qtawesome", "platformdirs",      # used by the game
    "pyshp", "shapely", "babel", "requests",     # used by the data script
    "pillow", "pytest", "pyinstaller",           # icons, tests, packaging
)

SVG = b"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 4 3">
<rect width="4" height="3" fill="#ff0000"/></svg>"""


def check_window() -> str:
    from PySide6.QtCore import QRectF
    from PySide6.QtGui import QPainterPath
    from PySide6.QtWidgets import QGraphicsScene, QGraphicsView

    # draw a shape the same way the map will draw a country
    path = QPainterPath()
    path.addRect(QRectF(0, 0, 50, 50))
    scene = QGraphicsScene()
    scene.addPath(path)
    view = QGraphicsView(scene)
    view.resize(200, 200)
    if view.grab().isNull():
        raise RuntimeError("the map view could not be drawn")
    return "map drawing works"


def check_flags() -> str:
    from PySide6.QtCore import Qt
    from PySide6.QtGui import QImage, QPainter
    from PySide6.QtSvg import QSvgRenderer

    image = QImage(40, 30, QImage.Format.Format_ARGB32)
    image.fill(Qt.GlobalColor.transparent)
    painter = QPainter(image)
    QSvgRenderer(SVG).render(painter)
    painter.end()
    with tempfile.TemporaryDirectory() as folder:
        if not image.save(str(Path(folder) / "flag.png")):
            raise RuntimeError("PNG could not be saved")
    if image.pixelColor(20, 15).name() != "#ff0000":
        raise RuntimeError("the SVG was drawn with a wrong color")
    return "SVG to PNG works"


def check_sound() -> str:
    from PySide6.QtMultimedia import QMediaDevices, QSoundEffect

    QSoundEffect()
    outputs = len(QMediaDevices.audioOutputs())
    return f"sound module works, {outputs} audio output(s) found"


def check_ui_icons() -> str:
    import qtawesome

    if qtawesome.icon("mdi6.theme-light-dark").pixmap(32, 32).isNull():
        raise RuntimeError("the icon is empty")
    return "button icons work"


def check_geometry() -> str:
    import shapefile  # noqa: F401  (the pyshp package)
    from shapely.geometry import Polygon

    if Polygon([(0, 0), (4, 0), (4, 3)]).area != 6:
        raise RuntimeError("wrong polygon area")
    return "country shapes can be processed"


def check_currency() -> str:
    from babel.numbers import get_currency_name, get_territory_currencies

    code = get_territory_currencies("HU")[0]
    return f"Hungary -> {code}, {get_currency_name(code, locale='en')}"


def check_app_icons() -> str:
    from PIL import Image

    image = Image.new("RGBA", (256, 256), "#7C5CFF")
    with tempfile.TemporaryDirectory() as folder:
        for name in ("app.ico", "app.icns"):
            image.save(Path(folder) / name)
    return ".ico and .icns can be written"


def check_pyinstaller() -> str:
    # build a tiny program and start it, so the whole packaging chain is tested
    with tempfile.TemporaryDirectory() as folder:
        root = Path(folder)
        source = root / "tiny.py"
        source.write_text(
            "from PySide6.QtWidgets import QApplication\n"
            "import PySide6.QtSvg, PySide6.QtMultimedia\n"
            "QApplication([])\n"
            "print('started')\n",
            encoding="utf-8",
        )
        subprocess.run(
            [sys.executable, "-m", "PyInstaller", str(source), "--noconfirm",
             "--log-level", "ERROR", "--distpath", str(root / "dist"),
             "--workpath", str(root / "build"), "--specpath", str(root)],
            check=True, capture_output=True, text=True,
        )
        suffix = ".exe" if sys.platform == "win32" else ""
        program = root / "dist" / "tiny" / f"tiny{suffix}"
        result = subprocess.run([str(program)], capture_output=True, text=True, timeout=120)
        if "started" not in result.stdout:
            raise RuntimeError(f"the built program did not start: {result.stderr[-300:]}")
    return "a built program starts"


def run_check(name: str, check: Callable[[], str]) -> bool:
    try:
        message = check()
    except subprocess.CalledProcessError as exc:
        print(f"[FAIL] {name}: {(exc.stderr or str(exc))[-500:]}")
        return False
    except Exception as exc:  # one broken package must not hide the others
        print(f"[FAIL] {name}: {type(exc).__name__}: {exc}")
        return False
    print(f"[ OK ] {name}: {message}")
    return True


def print_versions() -> bool:
    all_found = True
    for package in PACKAGES:
        try:
            print(f"  {package:<14}{importlib.metadata.version(package)}")
        except importlib.metadata.PackageNotFoundError:
            print(f"  {package:<14}NOT INSTALLED")
            all_found = False
    return all_found


def main() -> int:
    print(f"Python {platform.python_version()} on {platform.platform()}\n")
    all_found = print_versions()
    print()

    try:
        from PySide6.QtWidgets import QApplication
    except ImportError as exc:
        print(f"[FAIL] PySide6: {exc}")
        return 1
    app = QApplication([])  # must stay alive while the Qt checks run

    checks = (
        ("Window", check_window),
        ("Flags", check_flags),
        ("Sound", check_sound),
        ("Button icons", check_ui_icons),
        ("Geometry", check_geometry),
        ("Currency", check_currency),
        ("App icons", check_app_icons),
        ("PyInstaller", check_pyinstaller),
    )
    print("The PyInstaller check builds a small program, it can take a few minutes.\n")
    results = [run_check(name, check) for name, check in checks]
    app.quit()

    passed = all_found and all(results)
    print("\nEverything works." if passed else "\nSome checks failed, see above.")
    return 0 if passed else 1


if __name__ == "__main__":
    sys.exit(main())
