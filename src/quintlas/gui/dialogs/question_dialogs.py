"""Small windows that ask before a saved game is lost."""

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QDialog, QHBoxLayout, QLabel, QPushButton, QVBoxLayout, QWidget

from quintlas.config.save_store import SavedGame
from quintlas.gui.theme.colors import ThemeColors
from quintlas.gui.widgets.saved_game_list import SavedGameList


class ConfirmDialog(QDialog):
    def __init__(self, title: str, text: str, action: str, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setWindowTitle(title)
        self.action_button = _button(self, action, "PrimaryButton")
        self.action_button.clicked.connect(self.accept)
        cancel = _button(self, "Cancel", "SecondaryButton")
        cancel.clicked.connect(self.reject)
        buttons = QHBoxLayout()
        buttons.addStretch()
        buttons.addWidget(cancel)
        buttons.addWidget(self.action_button)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 20, 24, 20)
        layout.setSpacing(20)
        layout.addWidget(QLabel(text, self))
        layout.addLayout(buttons)


class ReplaceGameDialog(QDialog):
    """Shown when every place is taken; the player chooses the game to replace."""

    def __init__(self, games: list[SavedGame], colors: ThemeColors,
                 parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.chosen: SavedGame | None = None
        self.setWindowTitle("Too many saved games")
        self.setMinimumWidth(520)
        text = QLabel(f"All {len(games)} places are taken.\n"
                      "Click the game that the new one should replace.", self)
        self.list = SavedGameList(self, can_delete=False)
        # the oldest one first, it is the most likely choice
        self.list.show_games(sorted(games, key=lambda game: game.saved_at), colors)
        self.list.game_clicked.connect(self._choose)
        cancel = _button(self, "Cancel", "SecondaryButton")
        cancel.clicked.connect(self.reject)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 20, 24, 20)
        layout.setSpacing(16)
        layout.addWidget(text)
        layout.addWidget(self.list)
        layout.addWidget(cancel, alignment=Qt.AlignmentFlag.AlignRight)

    def _choose(self, game: SavedGame) -> None:
        self.chosen = game
        self.accept()


def _button(parent: QWidget, text: str, style: str) -> QPushButton:
    button = QPushButton(text, parent)
    button.setObjectName(style)
    button.setAutoDefault(False)
    return button
