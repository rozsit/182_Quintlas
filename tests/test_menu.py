"""Moving between the screens, the settings and the About window."""

import pytest
from PySide6.QtCore import Qt
from PySide6.QtTest import QTest

from quintlas.config.settings import Settings, SettingsStore
from quintlas.gui.dialogs.about_dialog import AboutDialog
from quintlas.gui.dialogs.settings_dialog import SettingsDialog
from quintlas.gui.theme.colors import DARK


def click(widget) -> None:
    QTest.mouseClick(widget, Qt.MouseButton.LeftButton)


def start_game(window, name="Tamás", region="Oceania") -> None:
    click(window.menu.buttons["new_game"])
    window.new_game.name_box.setEditText(name)
    click(window.new_game.region_buttons[region])
    click(window.new_game.start_button)


def test_new_game_needs_a_name(window):
    click(window.menu.buttons["new_game"])
    window.new_game.name_box.setEditText("   ")
    assert not window.new_game.start_button.isEnabled()
    window.new_game.name_box.setEditText(" Tamás  R ")
    assert window.new_game.start_button.isEnabled()
    assert window.new_game.player == "Tamás R"


def test_game_starts_with_the_chosen_player_and_region(window):
    start_game(window)
    assert window.game.isVisible()
    assert window._session.state.player == "Tamás"
    assert window._session.country_count == 16


def test_player_and_region_are_offered_again(window, settings_store):
    start_game(window, "Anna", "Europe")
    start_game_again = settings_store.load()
    assert start_game_again.players == ["Anna"]
    window.show_new_game()
    assert window.new_game.player == "Anna"
    assert window.new_game.region == "Europe"


def test_open_game_can_be_continued_from_the_menu(window):
    assert window.menu.buttons["continue"].isHidden()
    start_game(window)
    click(window.game.header._buttons["pause"])
    click(window.game.message.buttons["Main menu"])
    assert window.menu.isVisible()
    assert "Tamás, Oceania, 1 / 16" in window.menu.buttons["continue"].text()

    click(window.menu.buttons["continue"])
    assert window.game.is_paused
    click(window.game.message.buttons["Resume"])
    assert window.game._countdown.is_running


def test_closing_the_window_stops_the_clock(window):
    start_game(window)
    window.close()
    assert window.game.is_paused


def test_theme_is_remembered(window, settings_store):
    start_game(window)
    click(window.game.header._buttons["theme"])
    assert settings_store.load().theme == "light"


def test_settings_dialog_reports_changes(app):
    dialog = SettingsDialog(Settings())
    themes, screens = [], []
    dialog.theme_selected.connect(themes.append)
    dialog.full_screen_toggled.connect(screens.append)
    dialog.theme_box.setCurrentIndex(1)
    dialog.full_screen_box.setChecked(True)
    assert themes == ["light"] and screens == [True]


def test_about_names_the_author_and_the_sources(app, countries):
    dialog = AboutDialog(countries, DARK)
    text = dialog.text.text()
    for expected in ("Tamás Rózsahegyi", "Natural Earth", "World Bank", "CC BY 4.0", "2025"):
        assert expected in text


@pytest.mark.parametrize("content", ["", "not json", "[1, 2]", '{"theme": 5, "players": "x"}'])
def test_damaged_settings_fall_back_to_the_defaults(tmp_path, content):
    path = tmp_path / "settings.json"
    path.write_text(content, encoding="utf-8")
    assert SettingsStore(path).load() == Settings()


def test_recent_players_have_no_duplicates():
    settings = Settings()
    for name in ("Anna", "Tamás", "Anna"):
        settings.remember_player(name)
    assert settings.players == ["Anna", "Tamás"]
