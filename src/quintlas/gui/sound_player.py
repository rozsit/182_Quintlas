"""Plays the short sound effects."""

from enum import StrEnum

from PySide6.QtCore import QObject, QUrl
from PySide6.QtMultimedia import QSoundEffect

from quintlas.config.paths import resources_dir


class Sound(StrEnum):
    """The values are the file names."""

    RIGHT = "right"
    WRONG = "wrong"
    PERFECT = "perfect"
    TICK = "tick"


class SoundPlayer(QObject):
    def __init__(self, enabled: bool, parent: QObject | None = None) -> None:
        super().__init__(parent)
        self.enabled = enabled
        # loaded in advance, so they start without delay
        self._effects = {sound: self._load(sound) for sound in Sound}

    def play(self, sound: Sound) -> None:
        if self.enabled:
            self._effects[sound].play()

    def set_enabled(self, enabled: bool) -> None:
        self.enabled = enabled
        if not enabled:
            for effect in self._effects.values():
                effect.stop()

    def _load(self, sound: Sound) -> QSoundEffect:
        effect = QSoundEffect(self)
        effect.setSource(QUrl.fromLocalFile(str(resources_dir() / "sounds" / f"{sound}.wav")))
        return effect
