"""The rules of the game: points, lives and the end of the game."""

import dataclasses
import json
import random

import pytest

from quintlas.core.countdown import Countdown
from quintlas.core.question_maker import QuestionMaker
from quintlas.core.rules import speed_bonus
from quintlas.core.session import WORLD, GameSession, GameState, GameStatus
from quintlas.data.repository import CountryRepository


@pytest.fixture(scope="module")
def countries() -> CountryRepository:
    return CountryRepository.load()


@pytest.fixture
def session(countries) -> GameSession:
    return GameSession.start("Tamás", "Europe", countries, random.Random(1))


def play(session, right=True, seconds=1.0):
    """Answer the current question and step to the next one."""
    index = session.question.right_index
    result = session.answer(index if right else (index + 1) % 3, seconds)
    if not session.is_finished:
        session.next_question()
    return result


def play_country(session, mistakes=0):
    return [play(session, right=number >= mistakes) for number in range(5)][-1]


def test_speed_bonus():
    assert speed_bonus(0) == speed_bonus(3) == 50
    assert speed_bonus(11.5) == 25
    assert speed_bonus(20) == speed_bonus(25) == 0


def test_perfect_country_is_worth_600_points(session):
    result = play_country(session)
    assert result.perfect_country and result.points == 200
    assert session.state.score == 600
    assert session.perfect_count == 1
    assert session.country_number == 2


def test_wrong_answer_costs_a_life_and_the_bonus(session):
    result = play(session, right=False)
    assert not result.is_right and result.points == 0
    assert session.state.lives == 2
    for _ in range(4):
        result = play(session)
    assert not result.perfect_country
    assert session.state.score == 400
    assert session.perfect_count == 0


def test_running_out_of_time_is_a_wrong_answer(session):
    result = session.answer(None, 20)
    assert not result.is_right
    assert session.state.lives == 2


def test_third_mistake_ends_the_game(session):
    for _ in range(3):
        play(session, right=False)
    assert session.state.status is GameStatus.GAME_OVER
    with pytest.raises(RuntimeError):
        session.answer(0, 1)
    with pytest.raises(RuntimeError):
        session.next_question()


def test_five_perfect_countries_give_a_life_back(session):
    play_country(session, mistakes=1)
    results = [play_country(session) for _ in range(5)]
    assert [result.life_gained for result in results] == [False] * 4 + [True]
    assert session.state.lives == 3


def test_never_more_than_three_lives(session):
    assert not any(play_country(session).life_gained for _ in range(10))
    assert session.state.lives == 3


def test_a_mistake_restarts_the_series(session):
    play_country(session, mistakes=1)
    for _ in range(4):
        play_country(session)
    play_country(session, mistakes=1)
    assert not play_country(session).life_gained
    assert session.state.lives == 1


def test_whole_world_can_be_completed(countries):
    session = GameSession.start("Tamás", WORLD, countries)
    while not session.is_finished:
        play(session)
    assert session.state.status is GameStatus.COMPLETED
    assert session.perfect_count == session.country_count == 207
    assert session.state.score == 207 * 600


def test_every_country_comes_once(countries):
    order = GameSession.start("Tamás", "Asia", countries).state.order
    assert sorted(order) == sorted(c.code for c in countries.in_continent("Asia"))


def test_state_survives_saving_as_json(session, countries):
    play_country(session, mistakes=1)
    play(session)
    saved = json.dumps(dataclasses.asdict(session.state))

    data = json.loads(saved)
    state = GameState(**{**data, "status": GameStatus(data["status"])})
    restored = GameSession(state, countries, QuestionMaker(countries))
    assert restored.question == session.question
    assert restored.state == session.state


def test_countdown_stops_while_paused():
    now = [100.0]
    countdown = Countdown(clock=lambda: now[0])
    countdown.start()
    now[0] += 5
    countdown.pause()
    now[0] += 60
    assert countdown.seconds_left == 15
    countdown.start()
    now[0] += 4
    assert countdown.seconds_used == 9
    now[0] += 30
    assert countdown.is_over and countdown.seconds_left == 0
