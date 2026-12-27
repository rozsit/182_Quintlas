"""Application bootstrap."""

import sys

from PySide6.QtWidgets import QApplication

from quintlas import __app_name__, __version__
from quintlas.config.paths import user_dir
from quintlas.config.settings import SettingsStore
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
    app = create_app(sys.argv)
    window = MainWindow(CountryRepository.load(), ThemeManager(app),
                        SettingsStore(user_dir() / "settings.json"))
    window.show_menu()
    window.open()
    return app.exec()
