"""Application bootstrap."""

import ctypes
import sys

from PySide6.QtCore import QTimer
from PySide6.QtWidgets import QApplication

from quintlas import __app_name__, __version__
from quintlas.config.paths import user_dir
from quintlas.data.map_data import MapData
from quintlas.data.repository import CountryRepository
from quintlas.gui.main_window import MainWindow
from quintlas.gui.theme.theme_manager import ThemeManager


def create_app(argv: list[str]) -> QApplication:
    app = QApplication(argv)
    app.setApplicationName(__app_name__)
    app.setApplicationVersion(__version__)
    # Fusion looks the same on Windows and macOS
    app.setStyle("Fusion")
    return app


def run() -> int:
    """Open the main window and start the Qt event loop."""
    if sys.platform == "win32":
        # without its own ID the taskbar would show the icon of Python
        ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("rozsit.Quintlas")
    app = create_app(sys.argv)
    window = MainWindow(CountryRepository.load(), ThemeManager(app), user_dir())
    window.show_menu()
    window.open()
    if "--check" in sys.argv:
        # used by packaging/build.py: everything is loaded, that was the test
        window.game.map_view.show_map(MapData.load("HU"))
        QTimer.singleShot(1000, app.quit)
    return app.exec()
