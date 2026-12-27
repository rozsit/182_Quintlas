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
def settings_store(tmp_path):
    """Settings in a temporary folder, the real ones are never touched."""
    from quintlas.config.settings import SettingsStore

    return SettingsStore(tmp_path / "settings.json")


@pytest.fixture
def window(app, countries, settings_store):
    from quintlas.gui.main_window import MainWindow
    from quintlas.gui.theme.theme_manager import ThemeManager

    main_window = MainWindow(countries, ThemeManager(app), settings_store)
    main_window.show_menu()
    main_window.open()
    yield main_window
    main_window.close()


@pytest.fixture(scope="session")
def countries():
    from quintlas.data.repository import CountryRepository

    return CountryRepository.load()
