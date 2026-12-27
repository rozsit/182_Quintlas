"""One place of the quiz with the answers to its five questions."""

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class Country:
    code: str
    iso3: str
    name: str
    continent: str
    capital: str
    currency: str
    currency_full: str
    population: int
    population_year: int
    # true or debatable answers, never to be offered as a wrong one
    capital_not_wrong: tuple[str, ...] = ()
    currency_not_wrong: tuple[str, ...] = ()
    # codes of countries with an almost identical flag
    similar_flags: tuple[str, ...] = ()
