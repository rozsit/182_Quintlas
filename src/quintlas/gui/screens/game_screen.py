"""The game screen: connects the session with the map, the clock and the cards."""

from math import ceil

from PySide6.QtCore import Qt, QTimer, Signal
from PySide6.QtWidgets import QApplication, QStackedWidget, QVBoxLayout, QWidget

from quintlas.core.countdown import Countdown
from quintlas.core.rules import SECONDS_PER_QUESTION
from quintlas.core.session import AnswerResult, GameSession
from quintlas.data.map_data import MapData
from quintlas.data.repository import CountryRepository
from quintlas.gui.sound_player import Sound
from quintlas.gui.theme.colors import ThemeColors
from quintlas.gui.widgets.game_header import GameHeader
from quintlas.gui.widgets.map_view import MapView
from quintlas.gui.widgets.message_panel import MessagePanel
from quintlas.gui.widgets.question_panel import QuestionPanel
from quintlas.gui.widgets.time_bar import HURRY_SECONDS, TimeBar

CLOCK_INTERVAL_MS = 50
RESUME, MAIN_MENU, QUIT = "Resume", "Main menu", "Quit"


class GameScreen(QWidget):
    changed = Signal(float)  # seconds left; time to save the game
    result_requested = Signal()
    menu_requested = Signal()
    quit_requested = Signal()
    settings_requested = Signal()
    sound_requested = Signal(object)  # Sound
    sound_toggle_requested = Signal()
    theme_toggle_requested = Signal()

    def __init__(self, countries: CountryRepository, colors: ThemeColors,
                 parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._countries = countries
        self._colors = colors
        self._session: GameSession | None = None
        self._countdown = Countdown()
        self._map_code: str | None = None
        self._last_tick: int | None = None

        self.header = GameHeader(colors, self)
        self.map_view = MapView(colors, self)
        self.time_bar = TimeBar(colors, self)
        self.question_panel = QuestionPanel(countries, self)
        self.message = MessagePanel(self)
        self._pages = self._create_layout()

        self._clock = QTimer(self)
        self._clock.setInterval(CLOCK_INTERVAL_MS)
        self._clock.timeout.connect(self._on_clock)
        self.header.pause_clicked.connect(self.pause)
        self.header.sound_clicked.connect(self.sound_toggle_requested)
        self.header.settings_clicked.connect(self.settings_requested)
        self.header.theme_clicked.connect(self.theme_toggle_requested)
        self.question_panel.answered.connect(self._answer)
        self.question_panel.next_clicked.connect(self._on_next)
        self.message.button_clicked.connect(self._on_message_button)
        QApplication.instance().applicationStateChanged.connect(self._on_application_state)

    # --- called from outside -----------------------------------------------

    def start(self, session: GameSession) -> None:
        self._session = session
        self._map_code = None
        self._pages.setCurrentWidget(self._play_page)
        self._show_question()

    def resume_saved(self, session: GameSession, seconds_left: float) -> None:
        """Open a saved game in the paused state."""
        if session.state.is_answered:
            session.next_question()
            seconds_left = SECONDS_PER_QUESTION
        self._session = session
        self._map_code = None
        self._pages.setCurrentWidget(self._play_page)
        self._show_question(seconds_left)
        self.pause("Welcome back!", "The clock starts when you click Resume.")

    def set_colors(self, colors: ThemeColors) -> None:
        self._colors = colors
        self.header.set_colors(colors)
        self.map_view.set_colors(colors)
        self.time_bar.set_colors(colors)

    @property
    def is_paused(self) -> bool:
        return self._pages.currentWidget() is self.message and not self._session.is_finished

    def pause(self, title: str = "Paused", text: str = "The clock has stopped.") -> None:
        """Stop the clock and hide the question, so a pause gives no extra time to think."""
        if self._session is None or self._session.is_finished or self.is_paused:
            return
        self._stop_clock()
        self.message.show_message(title, text, (RESUME, MAIN_MENU, QUIT))
        self._pages.setCurrentWidget(self.message)
        self.header.set_pause_enabled(False)
        self.changed.emit(self._countdown.seconds_left)

    def resume(self) -> None:
        self._pages.setCurrentWidget(self._play_page)
        self.header.set_pause_enabled(True)
        if not self._session.state.is_answered:
            self._start_clock()

    # --- one question ------------------------------------------------------

    def _show_question(self, seconds_left: float = SECONDS_PER_QUESTION) -> None:
        question = self._session.question
        # the map stays as it is during the five questions, zoomed or not
        if question.country_code != self._map_code:
            self._map_code = question.country_code
            self.map_view.show_map(MapData.load(question.country_code))
        self.question_panel.show_question(question)
        self.header.show_session(self._session)
        self.header.set_pause_enabled(True)

        self._countdown = Countdown(seconds_left)
        self._last_tick = None
        self.time_bar.set_seconds_left(self._countdown.seconds_left)
        self._start_clock()
        self.changed.emit(seconds_left)

    def _answer(self, chosen_index: int | None) -> None:
        if self._session.state.is_answered:
            return
        self._stop_clock()
        result = self._session.answer(chosen_index, self._countdown.seconds_used)
        self.question_panel.show_result(result, self._colors, self._session.is_finished)
        self.header.show_session(self._session)
        self.sound_requested.emit(self._sound_of(result))
        self.changed.emit(self._countdown.seconds_left)

    def _on_next(self) -> None:
        if self._session.is_finished:
            self.result_requested.emit()
        else:
            self._session.next_question()
            self._show_question()

    @staticmethod
    def _sound_of(result: AnswerResult) -> Sound:
        if result.perfect_country:
            return Sound.PERFECT
        return Sound.RIGHT if result.is_right else Sound.WRONG

    def _on_message_button(self, button: str) -> None:
        actions = {
            RESUME: self.resume,
            MAIN_MENU: self.menu_requested.emit,
            QUIT: self.quit_requested.emit,
        }
        actions[button]()

    # --- clock -------------------------------------------------------------

    def _start_clock(self) -> None:
        self._countdown.start()
        self._clock.start()

    def _stop_clock(self) -> None:
        self._countdown.pause()
        self._clock.stop()

    def _on_clock(self) -> None:
        self.time_bar.set_seconds_left(self._countdown.seconds_left)
        if self._countdown.is_over:
            self._answer(None)
            return
        # one tick in each of the last seconds
        second = ceil(self._countdown.seconds_left)
        if second <= HURRY_SECONDS and second != self._last_tick:
            self._last_tick = second
            self.sound_requested.emit(Sound.TICK)

    def _on_application_state(self, state: Qt.ApplicationState) -> None:
        # switching to another window must not cost a life
        if state != Qt.ApplicationState.ApplicationActive and self._clock.isActive():
            self.pause()

    def _create_layout(self) -> QStackedWidget:
        self._play_page = QWidget(self)
        play = QVBoxLayout(self._play_page)
        play.setContentsMargins(0, 0, 0, 0)
        play.setSpacing(10)
        play.addWidget(self.map_view, stretch=1)
        play.addWidget(self.time_bar)
        play.addWidget(self.question_panel)

        pages = QStackedWidget(self)
        pages.addWidget(self._play_page)
        pages.addWidget(self.message)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 12, 16, 12)
        layout.setSpacing(10)
        layout.addWidget(self.header)
        layout.addWidget(pages, stretch=1)
        return pages
