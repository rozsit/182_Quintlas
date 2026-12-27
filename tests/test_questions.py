"""Every question is fair: three different answers and exactly one right one."""

import random

import pytest

from quintlas.core.population import format_population, population_options
from quintlas.core.question import Question, QuestionKind
from quintlas.core.question_maker import CONFUSING_CURRENCIES, QuestionMaker
from quintlas.data.repository import CountryRepository


@pytest.fixture(scope="module")
def countries() -> CountryRepository:
    return CountryRepository.load()


@pytest.fixture(scope="module")
def questions(countries) -> list[Question]:
    """Ten rounds with every country, more than ten thousand questions."""
    maker = QuestionMaker(countries, random.Random(1))
    return [maker.make(kind, country)
            for _ in range(10) for country in countries for kind in QuestionKind]


def of_kind(questions, kind):
    return [question for question in questions if question.kind is kind]


def test_three_different_options(questions):
    for question in questions:
        assert len(set(question.options)) == 3, question


def test_right_answer_is_right(questions, countries):
    for question in questions:
        country = countries[question.country_code]
        expected = {
            QuestionKind.COUNTRY: country.name,
            QuestionKind.CAPITAL: country.capital,
            QuestionKind.FLAG: country.code,
            QuestionKind.CURRENCY: country.currency,
            QuestionKind.POPULATION: format_population(country.population),
        }
        assert question.right_answer == expected[question.kind]


def test_right_answer_can_be_on_any_card(questions):
    for kind in QuestionKind:
        positions = [question.right_index for question in of_kind(questions, kind)]
        for index in range(3):
            assert positions.count(index) > len(positions) * 0.25


def test_debatable_answers_are_never_offered(questions, countries):
    for question in questions:
        country = countries[question.country_code]
        if question.kind is QuestionKind.CAPITAL:
            assert not set(question.options) & set(country.capital_not_wrong)
        if question.kind is QuestionKind.CURRENCY:
            assert not set(question.options) & set(country.currency_not_wrong)


def test_look_alikes_never_meet(questions, countries):
    for question in of_kind(questions, QuestionKind.FLAG):
        for code in question.options:
            assert not set(question.options) & set(countries[code].similar_flags)
    for question in of_kind(questions, QuestionKind.CURRENCY):
        for group in CONFUSING_CURRENCIES:
            assert len(group & set(question.options)) <= 1


def test_wrong_countries_come_from_the_neighbourhood(questions, countries):
    for question in of_kind(questions, QuestionKind.COUNTRY):
        nearby = {other.name for other in countries.nearby(countries[question.country_code])}
        assert set(question.options) - {question.right_answer} <= nearby


@pytest.mark.parametrize(("value", "text"), [
    (882, "880"), (41_024, "41,000"), (999_700, "1 million"),
    (9_514_251, "9.5 million"), (1_463_865_525, "1.5 billion"),
])
def test_population_is_easy_to_read(value, text):
    assert format_population(value) == text


def test_biggest_country_has_no_impossible_options():
    for seed in range(50):
        options = population_options(1_463_865_525, random.Random(seed))
        assert options[-1] == "1.5 billion"
