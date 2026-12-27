"""Main window: holds the screens and moves between them."""

from PySide6.QtCore import QSize
from PySide6.QtGui import QCloseEvent
from PySide6.QtWidgets import QMainWindow, QStackedWidget, QWidget

from quintlas import __app_name__
from quintlas.config.settings import SettingsStore
from quintlas.core.session import GameSession
from quintlas.data.repository import CountryRepository
from quintlas.gui.dialogs.about_dialog import AboutDialog
from quintlas.gui.dialogs.settings_dialog import SettingsDialog
from quintlas.gui.screens.game_screen import GameScreen
from quintlas.gui.screens.menu_screen import MenuScreen
from quintlas.gui.screens.new_game_screen import NewGameScreen
from quintlas.gui.theme.colors import ThemeColors
from quintlas.gui.theme.theme_manager import ThemeManager

DEFAULT_SIZE = QSize(1280, 720)
# scaled laptop displays often have less than 720 usable pixels in height
MINIMUM_SIZE = QSize(1024, 600)


class MainWindow(QMainWindow):
    def __init__(self, countries: CountryRepository, themes: ThemeManager,
                 settings_store: SettingsStore, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._countries = countries
        self._themes = themes
        self._settings_store = settings_store
        self._settings = settings_store.load()
        self._session: GameSession | None = None
        themes.apply(self._settings.theme)

        self.setWindowTitle(__app_name__)
        self.setMinimumSize(MINIMUM_SIZE)
        # never open larger than the free area of the screen
        self.resize(DEFAULT_SIZE.boundedTo(self.screen().availableSize()))

        self.menu = MenuScreen(themes.colors, self)
        self.new_game = NewGameScreen(countries, self)
        self.game = GameScreen(countries, themes.colors, self)
        self._screens = QStackedWidget(self)
        for screen in (self.menu, self.new_game, self.game):
            self._screens.addWidget(screen)
        self.setCentralWidget(self._screens)
        self._connect_signals()

    def open(self) -> None:
        """Show the window the way it was left."""
        if self._settings.full_screen:
            self.showFullScreen()
        else:
            self.show()

    # --- screens -----------------------------------------------------------

    def show_menu(self) -> None:
        self.menu.set_continue_text(self._describe_open_game())
        self._screens.setCurrentWidget(self.menu)

    def show_new_game(self) -> None:
        self.new_game.prepare(self._settings)
        self._screens.setCurrentWidget(self.new_game)

    def start_game(self, player: str, region: str) -> None:
        self._settings.remember_player(player)
        self._settings.region = region
        self._save_settings()
        self._session = GameSession.start(player, region, self._countries)
        self.game.start(self._session)
        self._screens.setCurrentWidget(self.game)

    def continue_game(self) -> None:
        # the game waits in the paused state, the player starts the clock
        self._screens.setCurrentWidget(self.game)

    # --- dialogs and settings ----------------------------------------------

    def show_settings(self) -> None:
        self.game.pause()
        dialog = SettingsDialog(self._settings, self)
        dialog.theme_selected.connect(self._themes.apply)
        dialog.full_screen_toggled.connect(self._set_full_screen)
        dialog.exec()
        dialog.deleteLater()

    def show_about(self) -> None:
        dialog = AboutDialog(self._countries, self._themes.colors, self)
        dialog.exec()
        dialog.deleteLater()

    def closeEvent(self, event: QCloseEvent) -> None:
        self.game.pause()
        self._save_settings()
        super().closeEvent(event)

    # --- helpers -----------------------------------------------------------

    def _connect_signals(self) -> None:
        self.menu.continue_clicked.connect(self.continue_game)
        self.menu.new_game_clicked.connect(self.show_new_game)
        self.menu.settings_clicked.connect(self.show_settings)
        self.menu.about_clicked.connect(self.show_about)
        self.menu.quit_clicked.connect(self.close)
        self.new_game.start_requested.connect(self.start_game)
        self.new_game.back_clicked.connect(self.show_menu)
        self.game.new_game_requested.connect(self.show_new_game)
        self.game.menu_requested.connect(self.show_menu)
        self.game.quit_requested.connect(self.close)
        self.game.settings_requested.connect(self.show_settings)
        self.game.theme_toggle_requested.connect(self._themes.toggle)
        self._themes.theme_changed.connect(self._on_theme_changed)

    def _describe_open_game(self) -> str | None:
        if self._session is None or self._session.is_finished:
            return None
        state = self._session.state
        return (f"{state.player}, {state.region}, "
                f"{self._session.country_number} / {self._session.country_count}")

    def _on_theme_changed(self, colors: ThemeColors) -> None:
        self.menu.set_colors(colors)
        self.game.set_colors(colors)
        self._settings.theme = self._themes.theme
        self._save_settings()

    def _set_full_screen(self, full_screen: bool) -> None:
        self._settings.full_screen = full_screen
        self._save_settings()
        if full_screen:
            self.showFullScreen()
        else:
            self.showNormal()

    def _save_settings(self) -> None:
        self._settings_store.save(self._settings)
