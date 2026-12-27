"""Shared fixtures for the test suite."""

import os

import pytest

# lets the window tests run without showing anything on the screen
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")


@pytest.fixture(scope="session")
def app():
    from quintlas.app import create_app

    return create_app(["quintlas"])


@pytest.fixture
def window(app, countries, tmp_path):
    """The whole game; it saves into a temporary folder, never into the real one."""
    from quintlas.gui.main_window import MainWindow
    from quintlas.gui.theme.theme_manager import ThemeManager

    main_window = MainWindow(countries, ThemeManager(app), tmp_path)
    main_window.show_menu()
    main_window.open()
    # windows of earlier tests may still report that the application lost the focus,
    # which would pause the game in the middle of a test
    app.applicationStateChanged.disconnect(main_window.game._on_application_state)
    yield main_window
    main_window.close()


@pytest.fixture(scope="session")
def countries():
    from quintlas.data.repository import CountryRepository

    return CountryRepository.load()
