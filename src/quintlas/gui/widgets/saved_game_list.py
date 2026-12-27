"""List of the saved games; a click chooses one."""

from PySide6.QtCore import QSize, Qt, Signal
from PySide6.QtWidgets import QGridLayout, QHBoxLayout, QLabel, QPushButton, QToolButton, QVBoxLayout, QWidget

from quintlas.config.save_store import SavedGame
from quintlas.gui.icons import icon
from quintlas.gui.texts import short_date
from quintlas.gui.theme.colors import ThemeColors


class SavedGameCard(QPushButton):
    def __init__(self, game: SavedGame, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setObjectName("RowCard")
        self.setMinimumHeight(56)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        state = game.state
        perfect = sum(state.results.values())
        layout = QGridLayout(self)
        layout.setContentsMargins(14, 6, 14, 6)
        layout.setVerticalSpacing(0)
        layout.setColumnStretch(0, 1)
        right = Qt.AlignmentFlag.AlignRight
        layout.addWidget(self._label(state.player, "RowTitle"), 0, 0)
        layout.addWidget(self._label(f"{state.score:,} points", "RowTitle"), 0, 1, right)
        layout.addWidget(self._label(
            f"{state.region}  ·  {state.position + 1} / {len(state.order)}"
            f"  ·  Perfect: {perfect}  ·  Lives: {state.lives}", "Muted"), 1, 0)
        layout.addWidget(self._label(short_date(game.saved_at), "Muted"), 1, 1, right)

    def _label(self, text: str, style: str) -> QLabel:
        label = QLabel(text, self)
        label.setObjectName(style)
        label.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)
        return label


class SavedGameList(QWidget):
    game_clicked = Signal(object)  # SavedGame
    delete_clicked = Signal(object)  # SavedGame

    def __init__(self, parent: QWidget | None = None, *, can_delete: bool = True) -> None:
        super().__init__(parent)
        self._can_delete = can_delete
        self._rows: list[QWidget] = []
        self.cards: list[SavedGameCard] = []
        self.delete_buttons: list[QToolButton] = []
        self._layout = QVBoxLayout(self)
        self._layout.setContentsMargins(0, 0, 0, 0)
        self._layout.setSpacing(8)

    def show_games(self, games: list[SavedGame], colors: ThemeColors) -> None:
        for row in self._rows:
            self._layout.removeWidget(row)
            row.hide()
            row.deleteLater()
        self._rows, self.cards, self.delete_buttons = [], [], []
        for game in games:
            row = self._make_row(game, colors)
            self._layout.addWidget(row)
            self._rows.append(row)

    def _make_row(self, game: SavedGame, colors: ThemeColors) -> QWidget:
        row = QWidget(self)
        layout = QHBoxLayout(row)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(8)
        card = SavedGameCard(game, row)
        card.clicked.connect(lambda: self.game_clicked.emit(game))
        layout.addWidget(card, stretch=1)
        self.cards.append(card)
        if self._can_delete:
            button = QToolButton(row)
            button.setIcon(icon("delete", colors.text_muted))
            button.setIconSize(QSize(20, 20))
            button.setToolTip("Delete this game")
            button.setFocusPolicy(Qt.FocusPolicy.NoFocus)
            button.clicked.connect(lambda: self.delete_clicked.emit(game))
            layout.addWidget(button)
            self.delete_buttons.append(button)
        return row
