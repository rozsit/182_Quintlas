"""Makes the questions of a country, with wrong answers from its neighbourhood."""

import random
from collections.abc import Callable, Iterable

from quintlas.core.population import format_population, population_options
from quintlas.core.question import Question, QuestionKind
from quintlas.data.country import Country
from quintlas.data.repository import CountryRepository

WRONG_ANSWERS = 2
# wrong answers come from this many nearest candidates
CANDIDATES = 7

# names so close to each other that choosing between them would be luck
CONFUSING_CURRENCIES = (
    {"Koruna", "Krona", "Krone", "Króna"},
    {"CFA Franc", "CFP Franc", "Franc"},
    {"Denar", "Dinar"},
    {"Rial", "Riyal"},
    {"Som", "Somoni"},
)


class QuestionMaker:
    def __init__(self, countries: CountryRepository, rng: random.Random | None = None) -> None:
        self._countries = countries
        self._rng = rng or random.Random()

    def make(self, kind: QuestionKind, country: Country) -> Question:
        makers = {
            QuestionKind.COUNTRY: self._country_options,
            QuestionKind.CAPITAL: self._capital_options,
            QuestionKind.FLAG: self._flag_options,
            QuestionKind.CURRENCY: self._currency_options,
            QuestionKind.POPULATION: self._population_options,
        }
        right, options = makers[kind](country)
        return Question(kind, country.code, tuple(options), options.index(right))

    # --- one method per question; each returns the right answer and all options ---

    def _country_options(self, country: Country) -> tuple[str, list[str]]:
        names = (other.name for other in self._others(country))
        return self._mix(country.name, names)

    def _capital_options(self, country: Country) -> tuple[str, list[str]]:
        forbidden = {country.capital, *country.capital_not_wrong}
        capitals = (other.capital for other in self._others(country)
                    if other.capital not in forbidden)
        return self._mix(country.capital, capitals)

    def _flag_options(self, country: Country) -> tuple[str, list[str]]:
        codes = (other.code for other in self._others(country))
        return self._mix(country.code, codes, self._flags_look_alike)

    def _currency_options(self, country: Country) -> tuple[str, list[str]]:
        forbidden = {country.currency, *country.currency_not_wrong}
        currencies = (other.currency for other in self._others(country)
                      if other.currency not in forbidden)
        return self._mix(country.currency, currencies, _currencies_look_alike)

    def _population_options(self, country: Country) -> tuple[str, list[str]]:
        return (format_population(country.population),
                population_options(country.population, self._rng))

    # --- helpers -----------------------------------------------------------

    def _others(self, country: Country) -> Iterable[Country]:
        """Every other country: first the near ones, then the rest in random order."""
        nearby = self._countries.nearby(country)
        known = {country.code, *(other.code for other in nearby)}
        rest = [other for other in self._countries if other.code not in known]
        self._rng.shuffle(rest)
        yield from nearby
        yield from rest

    def _mix(self, right: str, candidates: Iterable[str],
             look_alike: Callable[[str, str], bool] = lambda first, second: False,
             ) -> tuple[str, list[str]]:
        """The right answer and two wrong ones in random order."""
        allowed: list[str] = []
        for candidate in candidates:
            if candidate not in allowed and not look_alike(candidate, right):
                allowed.append(candidate)
            if len(allowed) == CANDIDATES:
                break

        self._rng.shuffle(allowed)
        wrong: list[str] = []
        for candidate in allowed:
            if not any(look_alike(candidate, chosen) for chosen in wrong):
                wrong.append(candidate)
            if len(wrong) == WRONG_ANSWERS:
                break
        options = [right, *wrong]
        self._rng.shuffle(options)
        return right, options

    def _flags_look_alike(self, first: str, second: str) -> bool:
        return second in self._countries[first].similar_flags


def _currencies_look_alike(first: str, second: str) -> bool:
    return any(first in group and second in group for group in CONFUSING_CURRENCIES)
