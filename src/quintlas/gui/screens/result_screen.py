"""End of the game: score, place in the high scores and the colored map."""

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import QHBoxLayout, QLabel, QPushButton, QVBoxLayout, QWidget

from quintlas.core.session import WORLD, GameSession, GameStatus
from quintlas.data.map_data import WorldMapData
from quintlas.gui.theme.colors import ThemeColors
from quintlas.gui.widgets.result_map import ResultMap


class ResultScreen(QWidget):
    new_game_clicked = Signal()
    menu_clicked = Signal()

    def __init__(self, world: WorldMapData, colors: ThemeColors,
                 parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.title = self._label("PanelTitle")
        self.score = self._label("Question")
        self.details = self._label("PanelText")
        self.map = ResultMap(world, colors, self)
        self.new_game_button = self._button("New game", "PrimaryButton", self.new_game_clicked)
        self.menu_button = self._button("Main menu", "SecondaryButton", self.menu_clicked)

        buttons = QHBoxLayout()
        buttons.setSpacing(12)
        buttons.addStretch()
        buttons.addWidget(self.new_game_button)
        buttons.addWidget(self.menu_button)
        buttons.addStretch()
        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 12, 16, 16)
        layout.setSpacing(6)
        for label in (self.title, self.score, self.details):
            layout.addWidget(label, alignment=Qt.AlignmentFlag.AlignHCenter)
        layout.addSpacing(6)
        layout.addWidget(self.map, stretch=1)
        layout.addSpacing(6)
        layout.addLayout(buttons)

    def show_result(self, session: GameSession, place: int | None) -> None:
        """place: position in the high scores, None if it is not among the best."""
        state = session.state
        completed = state.status is GameStatus.COMPLETED
        self.title.setText("Congratulations, you did it!" if completed else "Game over")
        score = f"{state.score:,} points"
        if place is not None:
            score += f"  ·  Number {place} in the high scores ({state.region})"
        self.score.setText(score)
        self.details.setText(
            f"{state.player}  ·  Perfect countries: {session.perfect_count}"
            f"  ·  Reached: {session.country_number} / {session.country_count}")
        self.map.show_results(state.results, None if state.region == WORLD else state.order)

    def set_colors(self, colors: ThemeColors) -> None:
        self.map.set_colors(colors)

    def _label(self, style: str) -> QLabel:
        label = QLabel(self)
        label.setObjectName(style)
        return label

    def _button(self, text: str, style: str, signal: Signal) -> QPushButton:
        button = QPushButton(text, self)
        button.setObjectName(style)
        button.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        button.clicked.connect(signal)
        return button
