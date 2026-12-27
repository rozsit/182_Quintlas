"""Main menu: fixed buttons on the left, saved games or high scores on the right."""

from PySide6.QtCore import QEvent, QObject, QSize, Qt, Signal
from PySide6.QtWidgets import (
    QHBoxLayout, QLabel, QPushButton, QStackedWidget, QVBoxLayout, QWidget,
)

from quintlas import __app_name__
from quintlas.config.high_scores import HighScoreStore
from quintlas.config.save_store import SavedGame
from quintlas.data.map_data import WorldMapData
from quintlas.gui.icons import icon
from quintlas.gui.theme.colors import ThemeColors
from quintlas.gui.widgets.high_score_panel import HighScorePanel
from quintlas.gui.widgets.result_map import ResultMap
from quintlas.gui.widgets.saved_game_list import SavedGameList

BUTTON_WIDTH = 250
PANELS = {"continue": "Continue", "high_scores": "High scores"}


class MenuScreen(QWidget):
    game_chosen = Signal(object)  # SavedGame
    delete_requested = Signal(object)  # SavedGame
    new_game_clicked = Signal()
    settings_clicked = Signal()
    about_clicked = Signal()
    quit_clicked = Signal()

    def __init__(self, colors: ThemeColors, world: WorldMapData, high_scores: HighScoreStore,
                 regions: list[str], parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._colors = colors
        self._games: list[SavedGame] = []
        self._region = regions[0]

        self.buttons = {
            "new_game": self._make_button("New game", self.new_game_clicked.emit),
            "continue": self._make_button("Continue", lambda: self.open_panel("continue")),
            "high_scores": self._make_button("High scores",
                                             lambda: self.open_panel("high_scores")),
            "settings": self._make_button("Settings", self.settings_clicked.emit),
            "about": self._make_button("About", self.about_clicked.emit),
            "quit": self._make_button("Quit", self.quit_clicked.emit),
        }
        for name in PANELS:
            self.buttons[name].setCheckable(True)  # shows which list is open
            self.buttons[name].installEventFilter(self)

        self.saved_games = SavedGameList(self)
        self.saved_games.game_clicked.connect(self.game_chosen)
        self.saved_games.delete_clicked.connect(self.delete_requested)
        self.scores = HighScorePanel(high_scores, regions, self)
        self._decoration = ResultMap(world, colors, self)
        self._decoration.set_controls_visible(False)
        self._decoration.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)
        self._pages = {
            "": self._decoration,
            "continue": self._make_page("Continue", self.saved_games),
            "high_scores": self._make_page("High scores", self.scores),
        }
        self._create_layout()
        self.set_colors(colors)

    # --- called from outside -----------------------------------------------

    def refresh(self, games: list[SavedGame], region: str) -> None:
        self._games = games
        self._region = region
        self.buttons["continue"].setEnabled(bool(games))
        self.buttons["continue"].setToolTip("" if games else "There is no saved game yet")
        self.saved_games.show_games(games, self._colors)
        if self.open_name == "continue" and not games:
            self.close_panel()

    def open_panel(self, name: str) -> None:
        if name == "high_scores":
            self.scores.show_region(self._region)
        self._show_page(name)

    def close_panel(self) -> None:
        self._show_page("")

    @property
    def open_name(self) -> str:
        """Name of the open list, empty if there is none."""
        current = self._stack.currentWidget()
        return next(name for name, page in self._pages.items() if page is current)

    def set_colors(self, colors: ThemeColors) -> None:
        self._colors = colors
        for name, button in self.buttons.items():
            button.setIcon(icon(name, colors.text))
        self._decoration.set_colors(colors)
        self.saved_games.show_games(self._games, colors)

    # --- helpers -----------------------------------------------------------

    def eventFilter(self, watched: QObject, event: QEvent) -> bool:
        # pointing at the button is enough to open its list, but an open list
        # only changes with a click, so the way to it is safe
        if event.type() == QEvent.Type.Enter and not self.open_name:
            name = next(name for name in PANELS if self.buttons[name] is watched)
            if watched.isEnabled():
                self.open_panel(name)
        return super().eventFilter(watched, event)

    def _show_page(self, name: str) -> None:
        self._stack.setCurrentWidget(self._pages[name])
        for panel in PANELS:
            self.buttons[panel].setChecked(panel == name)

    def _make_button(self, text: str, action) -> QPushButton:
        button = QPushButton(text, self)
        button.setObjectName("MenuButton")
        button.setFixedWidth(BUTTON_WIDTH)
        button.setIconSize(QSize(22, 22))
        button.setCursor(Qt.CursorShape.PointingHandCursor)
        button.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        button.clicked.connect(lambda: action())
        return button

    def _make_page(self, title: str, content: QWidget) -> QWidget:
        page = QWidget(self)
        heading = QLabel(title, page)
        heading.setObjectName("Question")
        layout = QVBoxLayout(page)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(12)
        layout.addWidget(heading)
        layout.addWidget(content)
        layout.addStretch()
        return page

    def _create_layout(self) -> None:
        title = QLabel(__app_name__, self)
        title.setObjectName("AppTitle")
        subtitle = QLabel("The world in five questions", self)
        subtitle.setObjectName("PanelText")

        menu = QVBoxLayout()
        menu.setSpacing(10)
        for button in self.buttons.values():
            menu.addWidget(button)
        menu.addStretch()
        self._stack = QStackedWidget(self)
        for page in self._pages.values():
            self._stack.addWidget(page)

        columns = QHBoxLayout()
        columns.setSpacing(32)
        columns.addLayout(menu)
        columns.addWidget(self._stack, stretch=1)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(40, 24, 40, 24)
        layout.setSpacing(0)
        layout.addWidget(title)
        layout.addWidget(subtitle)
        layout.addSpacing(24)
        layout.addLayout(columns, stretch=1)
