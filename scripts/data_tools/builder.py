"""Merges the sources and the manual corrections into one record per place."""

import csv
import tomllib
from pathlib import Path

from babel.numbers import get_currency_name, get_territory_currencies

from data_tools.sources import SourceData


class CountryBuilder:
    def __init__(self, places_file: Path, overrides_file: Path, source: SourceData) -> None:
        with places_file.open(encoding="utf-8", newline="") as file:
            self._places = list(csv.DictReader(file))
        self._overrides = tomllib.loads(overrides_file.read_text(encoding="utf-8"))
        self._capitals = source.capitals()
        self._population = source.population()

    def build(self) -> list[dict]:
        """One dictionary per place, sorted by name. Missing values stay None."""
        records = [self._build_record(place) for place in self._places]
        return sorted(records, key=lambda record: record["name"])

    def _build_record(self, place: dict[str, str]) -> dict:
        iso2 = place["iso2"]
        return {
            "code": iso2,
            "iso3": place["iso3"],
            "name": place["name"],
            "continent": place["continent"],
            **self._capital(iso2),
            **self._currency(iso2),
            **self._population_of(iso2, place["iso3"]),
            "similar_flags": self._similar_flags(iso2),
        }

    def _capital(self, iso2: str) -> dict:
        override = self._overrides["capitals"].get(iso2, {})
        return {
            "capital": override.get("capital", self._capitals.get(iso2)),
            "capital_not_wrong": override.get("not_wrong", []),
        }

    def _currency(self, iso2: str) -> dict:
        codes = self._overrides["currencies"].get(iso2) or get_territory_currencies(iso2)
        if not codes:
            return {"currency": None, "currency_full": None, "currency_not_wrong": []}
        main, *others = codes
        return {
            "currency": self._short_currency_name(main),
            "currency_full": get_currency_name(main, locale="en"),
            "currency_not_wrong": [self._short_currency_name(code) for code in others],
        }

    def _short_currency_name(self, code: str) -> str:
        """'Peruvian Sol' would give the country away, 'Sol' does not."""
        if name := self._overrides["currency_names"].get(code):
            return name
        last_word = get_currency_name(code, locale="en").split()[-1]
        return last_word[0].upper() + last_word[1:]

    def _population_of(self, iso2: str, iso3: str) -> dict:
        if override := self._overrides["population"].get(iso2):
            return {"population": override["value"], "population_year": override["year"]}
        value, year = self._population.get(iso3, (None, None))
        return {"population": value, "population_year": year}

    def _similar_flags(self, iso2: str) -> list[str]:
        similar = {code for group in self._overrides["flags"]["similar"]
                   if iso2 in group for code in group}
        return sorted(similar - {iso2})
