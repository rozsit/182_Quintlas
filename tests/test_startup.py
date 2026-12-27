"""The application starts and shows its main window."""

from quintlas import __app_name__, __version__
from quintlas.gui.main_window import MINIMUM_SIZE


def test_app_knows_its_name_and_version(app):
    assert app.applicationName() == __app_name__
    assert app.applicationVersion() == __version__


def test_main_window_opens_with_the_menu(window):
    assert window.isVisible() and window.menu.isVisible()
    assert window.windowTitle() == __app_name__


def test_every_screen_fits_into_the_smallest_window(window):
    for screen in (window.menu, window.new_game, window.game, window.result):
        assert screen.minimumSizeHint().height() <= MINIMUM_SIZE.height()
        assert screen.minimumSizeHint().width() <= MINIMUM_SIZE.width()
