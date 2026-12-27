"""Main window: holds the screens and moves between them."""

from pathlib import Path

from PySide6.QtCore import QSize
from PySide6.QtGui import QCloseEvent, QIcon
from PySide6.QtWidgets import QDialog, QMainWindow, QStackedWidget, QWidget

from quintlas import __app_name__
from quintlas.config.high_scores import HighScore, HighScoreStore
from quintlas.config.paths import resources_dir
from quintlas.config.save_store import MAX_SAVED_GAMES, SavedGame, SaveStore
from quintlas.config.settings import SettingsStore
from quintlas.core.question_maker import QuestionMaker
from quintlas.core.session import WORLD, GameSession
from quintlas.data.map_data import WorldMapData
from quintlas.data.repository import CountryRepository
from quintlas.gui.dialogs.about_dialog import AboutDialog
from quintlas.gui.dialogs.question_dialogs import ConfirmDialog, ReplaceGameDialog
from quintlas.gui.dialogs.settings_dialog import SettingsDialog
from quintlas.gui.screens.game_screen import GameScreen
from quintlas.gui.screens.menu_screen import MenuScreen
from quintlas.gui.screens.new_game_screen import NewGameScreen
from quintlas.gui.screens.result_screen import ResultScreen
from quintlas.gui.sound_player import SoundPlayer
from quintlas.gui.theme.colors import ThemeColors
from quintlas.gui.theme.theme_manager import ThemeManager

DEFAULT_SIZE = QSize(1280, 720)
# scaled laptop displays often have less than 720 usable pixels in height
MINIMUM_SIZE = QSize(1024, 600)


class MainWindow(QMainWindow):
    def __init__(self, countries: CountryRepository, themes: ThemeManager,
                 user_dir: Path, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._countries = countries
        self._themes = themes
        self._settings_store = SettingsStore(user_dir / "settings.json")
        self._settings = self._settings_store.load()
        self._saves = SaveStore(user_dir / "saves", {country.code for country in countries})
        self._high_scores = HighScoreStore(user_dir / "high_scores.json")
        self._current: SavedGame | None = None  # the game on the screen
        self._session: GameSession | None = None
        self._place: int | None = None
        self._sounds = SoundPlayer(self._settings.sound, self)
        themes.apply(self._settings.theme)

        self.setWindowTitle(__app_name__)
        self.setWindowIcon(QIcon(str(resources_dir() / "icons" / "quintlas.ico")))
        self.setMinimumSize(MINIMUM_SIZE)
        # never open larger than the free area of the screen
        self.resize(DEFAULT_SIZE.boundedTo(self.screen().availableSize()))

        world = WorldMapData.load()
        self.menu = MenuScreen(themes.colors, world, self._high_scores,
                               [WORLD, *countries.continents()], self)
        self.new_game = NewGameScreen(countries, self)
        self.game = GameScreen(countries, themes.colors, self)
        self.result = ResultScreen(world, themes.colors, self)
        self._screens = QStackedWidget(self)
        for screen in (self.menu, self.new_game, self.game, self.result):
            self._screens.addWidget(screen)
        self.setCentralWidget(self._screens)
        self.game.header.set_sound_on(self._settings.sound)
        self._connect_signals()

    def open(self) -> None:
        """Show the window the way it was left."""
        if self._settings.full_screen:
            self.showFullScreen()
        else:
            self.show()

    # --- screens -----------------------------------------------------------

    def show_menu(self) -> None:
        self.menu.refresh(self._saves.load_all(), self._settings.region)
        self.menu.close_panel()
        self._screens.setCurrentWidget(self.menu)

    def show_new_game(self) -> None:
        self.new_game.prepare(self._settings)
        self._screens.setCurrentWidget(self.new_game)

    def show_result(self) -> None:
        self.result.show_result(self._session, self._place)
        self._screens.setCurrentWidget(self.result)

    # --- playing and saving ------------------------------------------------

    def start_game(self, player: str, region: str) -> None:
        if not self._make_room():
            return
        self._settings.remember_player(player)
        self._settings.region = region
        self._save_settings()
        self._session = GameSession.start(player, region, self._countries)
        self._current = SavedGame(self._session.state)
        self.game.start(self._session)
        self._screens.setCurrentWidget(self.game)

    def continue_game(self, saved: SavedGame) -> None:
        self._current = saved
        self._session = GameSession(saved.state, self._countries, QuestionMaker(self._countries))
        self._settings.region = saved.state.region
        self.game.resume_saved(self._session, saved.seconds_left)
        self._screens.setCurrentWidget(self.game)

    def delete_game(self, saved: SavedGame) -> None:
        state = saved.state
        dialog = ConfirmDialog("Delete saved game",
                               f"Delete the game of {state.player} ({state.region}, "
                               f"{state.score:,} points)?", "Delete", self)
        if self._ask(dialog):
            self._saves.delete(saved.game_id)
            self.menu.refresh(self._saves.load_all(), self._settings.region)

    def _make_room(self) -> bool:
        """With every place taken, one saved game must go; False if the player cancels."""
        games = self._saves.load_all()
        if len(games) < MAX_SAVED_GAMES:
            return True
        dialog = ReplaceGameDialog(games, self._themes.colors, self)
        if not self._ask(dialog):
            return False
        self._saves.delete(dialog.chosen.game_id)
        return True

    def _on_game_changed(self, seconds_left: float) -> None:
        """Called after every step of the game."""
        if self._session.is_finished:
            # recorded right away, not only when the result is opened
            self._place = self._high_scores.add(HighScore.from_session(self._session))
            self._saves.delete(self._current.game_id)
        else:
            self._current.seconds_left = seconds_left
            self._saves.save(self._current)

    # --- dialogs and settings ----------------------------------------------

    def show_settings(self) -> None:
        self.game.pause()
        dialog = SettingsDialog(self._settings, self)
        dialog.theme_selected.connect(self._themes.apply)
        dialog.sound_toggled.connect(self._set_sound)
        dialog.full_screen_toggled.connect(self._set_full_screen)
        self._ask(dialog)

    def show_about(self) -> None:
        self._ask(AboutDialog(self._countries, self._themes.colors, self))

    def closeEvent(self, event: QCloseEvent) -> None:
        self.game.pause()  # saves the open game as well
        self._save_settings()
        super().closeEvent(event)

    # --- helpers -----------------------------------------------------------

    def _connect_signals(self) -> None:
        self.menu.game_chosen.connect(self.continue_game)
        self.menu.delete_requested.connect(self.delete_game)
        self.menu.new_game_clicked.connect(self.show_new_game)
        self.menu.settings_clicked.connect(self.show_settings)
        self.menu.about_clicked.connect(self.show_about)
        self.menu.quit_clicked.connect(self.close)
        self.new_game.start_requested.connect(self.start_game)
        self.new_game.back_clicked.connect(self.show_menu)
        self.game.changed.connect(self._on_game_changed)
        self.game.result_requested.connect(self.show_result)
        self.game.menu_requested.connect(self.show_menu)
        self.game.quit_requested.connect(self.close)
        self.game.settings_requested.connect(self.show_settings)
        self.game.sound_requested.connect(self._sounds.play)
        self.game.sound_toggle_requested.connect(
            lambda: self._set_sound(not self._settings.sound))
        self.game.theme_toggle_requested.connect(self._themes.toggle)
        self.result.new_game_clicked.connect(self.show_new_game)
        self.result.menu_clicked.connect(self.show_menu)
        self._themes.theme_changed.connect(self._on_theme_changed)

    @staticmethod
    def _ask(dialog: QDialog) -> bool:
        accepted = dialog.exec() == QDialog.DialogCode.Accepted
        dialog.deleteLater()
        return accepted

    def _on_theme_changed(self, colors: ThemeColors) -> None:
        for screen in (self.menu, self.game, self.result):
            screen.set_colors(colors)
        self._settings.theme = self._themes.theme
        self._save_settings()

    def _set_sound(self, on: bool) -> None:
        self._settings.sound = on
        self._sounds.set_enabled(on)
        self.game.header.set_sound_on(on)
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
