"""The game can be played with mouse clicks only."""

import random

import pytest
from PySide6.QtCore import Qt
from PySide6.QtTest import QTest

from quintlas.core.countdown import Countdown
from quintlas.core.question import QuestionKind
from quintlas.core.session import GameSession, GameStatus
from quintlas.gui.screens.game_screen import GameScreen
from quintlas.gui.theme.colors import DARK, LIGHT


@pytest.fixture
def screen(app, countries) -> GameScreen:
    widget = GameScreen(countries, DARK)
    widget.resize(1024, 600)
    widget.show()
    widget.start(GameSession.start("Tamás", "Europe", countries, random.Random(3)))
    return widget


def click(widget) -> None:
    QTest.mouseClick(widget, Qt.MouseButton.LeftButton)


def answer(screen, right=True) -> None:
    index = screen._session.question.right_index
    click(screen.question_panel.cards[index if right else (index + 1) % 3])


def test_one_country_with_the_mouse(screen):
    for kind in QuestionKind:
        assert screen._session.question.kind is kind
        assert screen.question_panel.next_button.isHidden()
        answer(screen)
        click(screen.question_panel.next_button)
    assert screen._session.perfect_count == 1
    assert screen._session.country_number == 2


def test_result_is_shown_on_the_cards(screen):
    right = screen._session.question.right_index
    answer(screen, right=False)
    cards = screen.question_panel.cards
    assert cards[right].property("result") == "right"
    assert cards[(right + 1) % 3].property("result") == "wrong"
    ignores_mouse = Qt.WidgetAttribute.WA_TransparentForMouseEvents
    assert all(card.testAttribute(ignores_mouse) for card in cards)


def test_second_click_does_nothing(screen):
    answer(screen, right=False)
    answer(screen, right=False)
    assert screen._session.state.lives == 2


def test_time_runs_out(screen):
    screen._countdown = Countdown(seconds=0)
    screen._on_clock()
    assert screen._session.state.lives == 2
    assert screen.question_panel.next_button.isVisible()


def test_pause_stops_the_clock_and_hides_the_question(screen):
    click(screen.header._buttons["pause"])
    assert screen.is_paused
    assert not screen._countdown.is_running
    assert not screen.question_panel.isVisible() and not screen.map_view.isVisible()
    click(screen.message.buttons["Resume"])
    assert not screen.is_paused
    assert screen._countdown.is_running


def test_leaving_the_window_pauses_the_game(screen):
    screen._on_application_state(Qt.ApplicationState.ApplicationInactive)
    assert screen.is_paused


def test_game_over_offers_a_new_game(screen):
    requests = []
    screen.new_game_requested.connect(lambda: requests.append(True))
    for _ in range(3):
        answer(screen, right=False)
        click(screen.question_panel.next_button)
    assert screen._session.state.status is GameStatus.GAME_OVER
    assert screen.message.isVisible() and not screen.is_paused
    click(screen.message.buttons["New game"])
    assert requests == [True]


def test_theme_can_change_during_the_game(screen):
    screen.set_colors(LIGHT)
    answer(screen)
    assert screen.question_panel.next_button.isVisible()
