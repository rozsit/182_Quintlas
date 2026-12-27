"""Top bar of the game: player, progress, score, lives and buttons."""

from PySide6.QtCore import QSize, Qt, Signal
from PySide6.QtWidgets import QHBoxLayout, QLabel, QToolButton, QVBoxLayout, QWidget

from quintlas.core.rules import MAX_LIVES
from quintlas.core.session import GameSession
from quintlas.gui.icons import icon
from quintlas.gui.theme.colors import ThemeColors

HEART_SIZE = 26


class GameHeader(QWidget):
    pause_clicked = Signal()
    sound_clicked = Signal()
    settings_clicked = Signal()
    theme_clicked = Signal()

    def __init__(self, colors: ThemeColors, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._colors = colors
        self._lives = MAX_LIVES
        self._sound_on = True
        self._player = QLabel(self)
        self._player.setObjectName("Score")
        self._progress = QLabel(self)
        self._progress.setObjectName("Muted")
        self._score = QLabel(self)
        self._score.setObjectName("Score")
        self._hearts = [QLabel(self) for _ in range(MAX_LIVES)]
        self._buttons = {
            "pause": self._make_button("Pause", self.pause_clicked),
            "sound": self._make_button("Sound on / off", self.sound_clicked),
            "settings": self._make_button("Settings", self.settings_clicked),
            "theme": self._make_button("Switch light / dark theme", self.theme_clicked),
        }

        names = QVBoxLayout()
        names.setSpacing(0)
        names.addWidget(self._player)
        names.addWidget(self._progress)
        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(8)
        layout.addLayout(names)
        layout.addStretch(1)
        layout.addWidget(self._score)
        layout.addSpacing(20)
        for heart in self._hearts:
            layout.addWidget(heart)
        layout.addSpacing(20)
        for button in self._buttons.values():
            layout.addWidget(button)
        self.set_colors(colors)

    def show_session(self, session: GameSession) -> None:
        state = session.state
        self._player.setText(state.player)
        self._progress.setText(
            f"{state.region}  ·  Country {session.country_number} / {session.country_count}"
            f"  ·  Question {state.kind_index + 1} / 5  ·  Perfect: {session.perfect_count}")
        self._score.setText(f"{state.score:,} points")
        self._lives = state.lives
        self._draw_hearts()

    def set_pause_enabled(self, enabled: bool) -> None:
        self._buttons["pause"].setEnabled(enabled)

    def set_sound_on(self, on: bool) -> None:
        self._sound_on = on
        self._draw_button_icons()

    def set_colors(self, colors: ThemeColors) -> None:
        self._colors = colors
        self._draw_button_icons()
        self._draw_hearts()

    def _draw_button_icons(self) -> None:
        names = {"sound": "sound_on" if self._sound_on else "sound_off"}
        for name, button in self._buttons.items():
            button.setIcon(icon(names.get(name, name), self._colors.text))

    def _draw_hearts(self) -> None:
        for number, heart in enumerate(self._hearts):
            alive = number < self._lives
            name, color = (("life", self._colors.error) if alive
                           else ("lost_life", self._colors.text_muted))
            heart.setPixmap(icon(name, color).pixmap(HEART_SIZE, HEART_SIZE))
        self.setAccessibleDescription(f"{self._lives} lives left")

    def _make_button(self, tooltip: str, signal: Signal) -> QToolButton:
        button = QToolButton(self)
        button.setToolTip(tooltip)
        button.setIconSize(QSize(20, 20))
        button.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        button.clicked.connect(signal)
        return button
