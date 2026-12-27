"""The application starts and shows its main window."""

from quintlas import __app_name__, __version__
from quintlas.gui.main_window import MINIMUM_SIZE, MainWindow
from quintlas.gui.theme.theme_manager import ThemeManager


def test_app_knows_its_name_and_version(app):
    assert app.applicationName() == __app_name__
    assert app.applicationVersion() == __version__


def test_main_window_opens(app, countries):
    window = MainWindow(countries, ThemeManager(app))
    window.show()

    assert window.isVisible()
    assert window.windowTitle() == __app_name__
    assert window.minimumSize() == MINIMUM_SIZE
    # everything must fit into the smallest window
    assert window.game.minimumSizeHint().height() <= MINIMUM_SIZE.height()
    assert window.game.minimumSizeHint().width() <= MINIMUM_SIZE.width()
    window.close()
