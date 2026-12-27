"""Sound effects: the right one at the right moment, and the switch."""

import wave

import pytest
from PySide6.QtCore import Qt
from PySide6.QtTest import QTest

from quintlas.config.paths import resources_dir
from quintlas.config.settings import Settings, SettingsStore
from quintlas.core.countdown import Countdown
from quintlas.gui.dialogs.settings_dialog import SettingsDialog
from quintlas.gui.sound_player import Sound


@pytest.fixture
def played(window) -> list[Sound]:
    """Sounds the game asked for, in order."""
    sounds = []
    window.game.sound_requested.connect(sounds.append)
    window.start_game("Tamás", "Europe")
    return sounds


def answer(window, right=True) -> None:
    index = window._session.question.right_index
    window.game._answer(index if right else (index + 1) % 3)


def test_every_sound_is_a_short_wav_file():
    for sound in Sound:
        with wave.open(str(resources_dir() / "sounds" / f"{sound}.wav")) as file:
            assert 0.03 < file.getnframes() / file.getframerate() < 1.5


def test_right_wrong_and_perfect(window, played):
    for _ in range(5):
        answer(window)
        window.game._on_next()
    answer(window, right=False)
    assert played == [Sound.RIGHT] * 4 + [Sound.PERFECT, Sound.WRONG]


def test_one_tick_in_each_of_the_last_five_seconds(window, played):
    window.game._clock.stop()
    for tenths in range(80, 0, -1):
        window.game._countdown = Countdown(tenths / 10)
        window.game._on_clock()
    assert played == [Sound.TICK] * 5


def test_sound_can_be_switched_off_in_the_header(window, tmp_path):
    assert window._sounds.enabled
    window.start_game("Tamás", "Europe")
    QTest.mouseClick(window.game.header._buttons["sound"], Qt.MouseButton.LeftButton)
    assert not window._sounds.enabled
    assert SettingsStore(tmp_path / "settings.json").load().sound is False


def test_sound_can_be_switched_in_the_settings(app):
    dialog = SettingsDialog(Settings(sound=False))
    changes = []
    dialog.sound_toggled.connect(changes.append)
    dialog.sound_box.setChecked(True)
    assert changes == [True]


def test_window_has_an_icon(window):
    assert not window.windowIcon().isNull()
