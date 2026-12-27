"""Saved games, high scores and the end of the game."""

import json
import random
from datetime import date, datetime

import pytest
from PySide6.QtCore import QPoint, Qt
from PySide6.QtTest import QTest
from PySide6.QtWidgets import QApplication, QGraphicsEllipseItem

from quintlas.config.high_scores import PLACES, HighScore, HighScoreStore
from quintlas.config.save_store import MAX_SAVED_GAMES, SavedGame, SaveStore
from quintlas.core.session import WORLD, GameSession
from quintlas.gui import main_window
from quintlas.gui.screens import menu_screen
from quintlas.gui.texts import short_date


@pytest.fixture
def store(countries, tmp_path) -> SaveStore:
    return SaveStore(tmp_path / "saves", {country.code for country in countries})


def click(widget) -> None:
    QApplication.processEvents()  # new widgets get their place here
    QTest.mouseClick(widget, Qt.MouseButton.LeftButton)


def answer(window, right=True) -> None:
    index = window._session.question.right_index
    click(window.game.question_panel.cards[index if right else (index + 1) % 3])


@pytest.fixture(autouse=True)
def no_mouse(monkeypatch):
    """The real mouse must not open or close the lists during the tests."""
    monkeypatch.setattr(menu_screen, "HOVER_CHECK_MS", 10_000_000)


def lose(window) -> None:
    for _ in range(3):
        answer(window, right=False)
        click(window.game.question_panel.next_button)


def score(points, region="Europe", player="Anna", perfect=0) -> HighScore:
    return HighScore(player, region, points, perfect, 5, 47, False, "2026-12-27T13:40")


# --- files -----------------------------------------------------------------

def test_saved_game_is_loaded_unchanged(store, countries):
    game = SavedGame(GameSession.start("Tamás", "Asia", countries).state, seconds_left=7.5)
    store.save(game)
    assert store.load_all() == [game]


@pytest.mark.parametrize("change", [
    {"version": 99}, {"state": {}}, {"seconds_left": None}, {"saved_at": "never"},
])
def test_damaged_save_is_skipped_but_kept(store, countries, tmp_path, change):
    store.save(SavedGame(GameSession.start("Tamás", "Asia", countries).state))
    path = next((tmp_path / "saves").glob("*.json"))
    path.write_text(json.dumps(json.loads(path.read_text(encoding="utf-8")) | change),
                    encoding="utf-8")
    assert store.load_all() == []
    assert path.exists()


def test_high_scores_are_ranked_per_region(tmp_path):
    scores = HighScoreStore(tmp_path / "scores.json")
    assert scores.add(score(500)) == 1
    assert scores.add(score(900)) == 1
    assert scores.add(score(500, perfect=2)) == 2
    assert scores.add(score(100, region=WORLD)) == 1
    assert scores.add(score(0)) is None
    assert [item.score for item in scores.best("Europe")] == [900, 500, 500]


def test_only_the_ten_best_stay(tmp_path):
    scores = HighScoreStore(tmp_path / "scores.json")
    for points in range(100, 1300, 100):
        scores.add(score(points))
    assert len(scores.best("Europe")) == PLACES
    assert scores.add(score(50)) is None


def test_dates_are_short():
    today = date(2026, 12, 27)
    assert short_date(datetime(2026, 12, 27, 9, 5), today) == "today 9:05"
    assert short_date(datetime(2026, 12, 26, 23, 0), today) == "yesterday 23:00"
    assert short_date(datetime(2026, 3, 1), today) == "1 Mar"
    assert short_date(datetime(2025, 3, 1), today) == "1 Mar 2025"


# --- the whole game --------------------------------------------------------

def test_quit_in_the_middle_and_continue(window, store):
    window.start_game("Tamás", "Europe")
    answer(window)
    click(window.game.question_panel.next_button)
    window.game._countdown._seconds_left = 9.0
    question, points = window._session.question, window._session.state.score
    window.close()

    [saved] = store.load_all()
    assert saved.seconds_left == pytest.approx(9, abs=0.5)
    window.show_menu()
    window.open()
    click(window.menu.buttons["continue"])
    click(window.menu.saved_games.cards[0])
    assert window.game.is_paused
    assert window._session.question == question
    assert window._session.state.score == points
    assert window.game._countdown.seconds_left == pytest.approx(9, abs=0.5)
    click(window.game.message.buttons["Resume"])
    assert window.game._countdown.is_running


def test_lost_life_cannot_be_undone_by_leaving(window, store):
    window.start_game("Tamás", "Europe")
    answer(window, right=False)
    [saved] = store.load_all()  # as if the program had crashed here
    assert saved.state.lives == 2
    window.continue_game(saved)
    assert window._session.state.kind_index == 1  # the next question


def test_finished_game_moves_to_the_high_scores(window, store):
    window.start_game("Tamás", "Europe")
    answer(window)
    click(window.game.question_panel.next_button)
    lose(window)
    assert window.result.isVisible()
    assert "Number 1 in the high scores" in window.result.score.text()
    assert store.load_all() == []
    assert window._high_scores.best("Europe")[0].player == "Tamás"

    click(window.result.menu_button)
    assert window.menu.isVisible()
    assert not window.menu.buttons["continue"].isEnabled()


def test_menu_list_is_open_only_while_the_mouse_is_there(window, store, monkeypatch):
    menu = window.menu
    window.start_game("Tamás", "Europe")
    click(window.game.header._buttons["pause"])
    click(window.game.message.buttons["Main menu"])
    QApplication.processEvents()
    menu._hover_timer.stop()  # the test moves the mouse and the time

    now = [0.0]
    monkeypatch.setattr(menu_screen.time, "monotonic", lambda: now[0])

    def stay(point, seconds):
        monkeypatch.setattr(menu_screen.QCursor, "pos",
                            staticmethod(lambda: menu.mapToGlobal(point)))
        menu._check_mouse()
        now[0] += seconds
        menu._check_mouse()
        return menu.open_name

    on_continue = menu.buttons["continue"].geometry().center()
    on_scores = menu.buttons["high_scores"].geometry().center()
    on_list = menu._stack.geometry().center()
    outside = QPoint(5, 5)

    assert stay(on_list, 1) == ""  # over the world map nothing opens
    assert stay(on_continue, 0.2) == "continue"
    assert stay(on_scores, 0.2) == "continue"  # only crossing it
    assert stay(on_list, 10) == "continue"
    assert stay(on_scores, 0.5) == "high_scores"
    assert stay(outside, 0.2) == "high_scores"  # a short slip
    assert stay(outside, 0.5) == ""


def test_deleting_asks_first(window, store, monkeypatch):
    window.start_game("Tamás", "Europe")
    window.game.pause()
    window.show_menu()
    window.menu.open_panel("continue")
    answers = iter([False, True])
    monkeypatch.setattr(main_window.MainWindow, "_ask", staticmethod(lambda dialog: next(answers)))
    click(window.menu.saved_games.delete_buttons[0])
    assert len(store.load_all()) == 1
    click(window.menu.saved_games.delete_buttons[0])
    assert store.load_all() == []
    assert window.menu.open_name == ""


def test_sixth_game_replaces_the_chosen_one(window, store, countries, monkeypatch):
    for number in range(MAX_SAVED_GAMES):
        store.save(SavedGame(GameSession.start(f"P{number}", "Asia", countries).state))

    monkeypatch.setattr(main_window.MainWindow, "_ask", staticmethod(lambda dialog: False))
    window.start_game("Tamás", "Europe")
    assert not window.game.isVisible()
    assert len(store.load_all()) == MAX_SAVED_GAMES

    def choose_oldest(dialog):
        click(dialog.list.cards[0])
        return True

    monkeypatch.setattr(main_window.MainWindow, "_ask", staticmethod(choose_oldest))
    window.start_game("Tamás", "Europe")
    players = {game.state.player for game in store.load_all()}
    assert players == {"P1", "P2", "P3", "P4", "Tamás"}


def test_result_map_shows_every_region(window, countries):
    for region in (WORLD, *countries.continents()):
        session = GameSession.start("Tamás", region, countries, random.Random(1))
        session.state.results = {session.state.order[0]: True, session.state.order[1]: False}
        window.result.show_result(session, None)
        assert window.result.map.transform().m11() > 0


def test_only_tiny_countries_with_a_result_get_a_dot(window):
    def count_dots():
        items = window.result.map.scene().items()
        return sum(isinstance(item, QGraphicsEllipseItem) for item in items)

    window.result.map.show_results({}, None)
    assert count_dots() == 0
    window.result.map.show_results({"MT": True, "VA": False, "FR": True}, None)
    assert count_dots() == 2
