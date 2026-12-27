"""One game from the first question to the last, without any user interface."""

import random
from dataclasses import dataclass, field
from enum import StrEnum

from quintlas.core import rules
from quintlas.core.question import Question, QuestionKind
from quintlas.core.question_maker import QuestionMaker
from quintlas.data.repository import CountryRepository

WORLD = "World"
KINDS = tuple(QuestionKind)


class GameStatus(StrEnum):
    IN_PROGRESS = "in progress"
    GAME_OVER = "game over"
    COMPLETED = "completed"


@dataclass(frozen=True, slots=True)
class AnswerResult:
    """Everything the screen has to show after an answer."""

    chosen_index: int | None  # None: the time ran out
    right_index: int
    points: int  # with the bonus of a perfect country
    perfect_country: bool = False
    life_gained: bool = False

    @property
    def is_right(self) -> bool:
        return self.chosen_index == self.right_index


@dataclass(slots=True)
class GameState:
    """The part of a game that is saved."""

    player: str
    region: str
    order: list[str]  # country codes in the order of the game
    position: int = 0  # index of the current country
    kind_index: int = 0  # index of the current question
    question: dict | None = None
    is_answered: bool = False
    score: int = 0
    lives: int = rules.MAX_LIVES
    perfect_streak: int = 0
    mistake_in_country: bool = False
    # finished countries: True for a perfect one
    results: dict[str, bool] = field(default_factory=dict)
    status: GameStatus = GameStatus.IN_PROGRESS


class GameSession:
    def __init__(self, state: GameState, countries: CountryRepository,
                 maker: QuestionMaker) -> None:
        self._state = state
        self._countries = countries
        self._maker = maker
        if state.question is None:
            self._ask()

    @classmethod
    def start(cls, player: str, region: str, countries: CountryRepository,
              rng: random.Random | None = None) -> "GameSession":
        """New game with every country of the region in random order."""
        rng = rng or random.Random()
        chosen = list(countries) if region == WORLD else countries.in_continent(region)
        if not chosen:
            raise ValueError(f"Unknown region: {region}")
        order = [country.code for country in chosen]
        rng.shuffle(order)
        return cls(GameState(player, region, order), countries, QuestionMaker(countries, rng))

    # --- what the screen shows ---------------------------------------------

    @property
    def state(self) -> GameState:
        return self._state

    @property
    def question(self) -> Question:
        return Question.from_dict(self._state.question)

    @property
    def country_number(self) -> int:
        return self._state.position + 1

    @property
    def country_count(self) -> int:
        return len(self._state.order)

    @property
    def perfect_count(self) -> int:
        return sum(self._state.results.values())

    @property
    def is_finished(self) -> bool:
        return self._state.status is not GameStatus.IN_PROGRESS

    # --- playing -----------------------------------------------------------

    def answer(self, chosen_index: int | None, seconds_used: float) -> AnswerResult:
        """Evaluate the chosen card; None means that the time ran out."""
        state = self._state
        if self.is_finished or state.is_answered:
            raise RuntimeError("There is no open question")

        right_index = self.question.right_index
        is_right = chosen_index == right_index
        state.is_answered = True
        points = 0
        if is_right:
            points = rules.RIGHT_ANSWER_POINTS + rules.speed_bonus(seconds_used)
        else:
            state.lives -= 1
            state.mistake_in_country = True

        perfect = life_gained = False
        if self._is_last_question:
            perfect, life_gained = self._finish_country()
            points += rules.PERFECT_COUNTRY_BONUS if perfect else 0
        elif state.lives == 0:
            # the map of the results shows where the game ended
            state.results[self._country_code] = False
        state.score += points
        self._update_status()
        return AnswerResult(chosen_index, right_index, points, perfect, life_gained)

    def next_question(self) -> Question:
        state = self._state
        if self.is_finished or not state.is_answered:
            raise RuntimeError("The current question is still open or the game is over")
        if self._is_last_question:
            state.position += 1
            state.kind_index = 0
            state.mistake_in_country = False
        else:
            state.kind_index += 1
        self._ask()
        return self.question

    # --- helpers -----------------------------------------------------------

    @property
    def _country_code(self) -> str:
        return self._state.order[self._state.position]

    @property
    def _is_last_question(self) -> bool:
        return self._state.kind_index == len(KINDS) - 1

    def _ask(self) -> None:
        question = self._maker.make(KINDS[self._state.kind_index],
                                    self._countries[self._country_code])
        self._state.question = question.to_dict()
        self._state.is_answered = False

    def _finish_country(self) -> tuple[bool, bool]:
        """Record the result; returns whether it was perfect and gave a life."""
        state = self._state
        perfect = not state.mistake_in_country
        state.results[self._country_code] = perfect
        if not perfect:
            state.perfect_streak = 0
            return False, False

        state.perfect_streak += 1
        if state.perfect_streak < rules.PERFECT_COUNTRIES_FOR_LIFE:
            return True, False
        state.perfect_streak = 0
        if state.lives == rules.MAX_LIVES:
            return True, False
        state.lives += 1
        return True, True

    def _update_status(self) -> None:
        state = self._state
        if state.lives == 0:
            state.status = GameStatus.GAME_OVER
        elif self._is_last_question and self.country_number == self.country_count:
            state.status = GameStatus.COMPLETED
