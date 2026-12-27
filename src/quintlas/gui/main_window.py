"""Main window: the frame that holds the screens."""

from PySide6.QtCore import QSize
from PySide6.QtWidgets import QMainWindow, QWidget

from quintlas import __app_name__
from quintlas.core.session import GameSession
from quintlas.data.repository import CountryRepository
from quintlas.gui.screens.game_screen import GameScreen
from quintlas.gui.theme.theme_manager import ThemeManager

DEFAULT_SIZE = QSize(1280, 720)
# scaled laptop displays often have less than 720 usable pixels in height
MINIMUM_SIZE = QSize(1024, 600)


class MainWindow(QMainWindow):
    def __init__(self, countries: CountryRepository, themes: ThemeManager,
                 parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._countries = countries
        self.setWindowTitle(__app_name__)
        self.setMinimumSize(MINIMUM_SIZE)
        # never open larger than the free area of the screen
        self.resize(DEFAULT_SIZE.boundedTo(self.screen().availableSize()))

        self.game = GameScreen(countries, themes.colors, self)
        self.game.new_game_requested.connect(self.start_game)
        self.game.theme_toggle_requested.connect(themes.toggle)
        themes.theme_changed.connect(self.game.set_colors)
        self.setCentralWidget(self.game)

    def start_game(self) -> None:
        # fixed values until the main menu asks for them
        self.game.start(GameSession.start("Player", "Europe", self._countries))
