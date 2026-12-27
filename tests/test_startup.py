"""The application starts and shows its main window."""

from quintlas import __app_name__, __version__
from quintlas.gui.main_window import MINIMUM_SIZE, MainWindow


def test_app_knows_its_name_and_version(app):
    assert app.applicationName() == __app_name__
    assert app.applicationVersion() == __version__


def test_main_window_opens(app):
    window = MainWindow()
    window.show()

    assert window.isVisible()
    assert __app_name__ in window.windowTitle()
    assert window.minimumSize() == MINIMUM_SIZE
    window.close()
