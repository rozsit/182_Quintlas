"""Loads the prepared country data."""

import json
from collections.abc import Iterator
from pathlib import Path

from quintlas.config.paths import resources_dir
from quintlas.data.country import Country


class CountryRepository:
    def __init__(self, countries: list[Country], nearby: dict[str, list[str]],
                 flags_dir: Path) -> None:
        self._by_code = {country.code: country for country in countries}
        self._nearby = nearby
        self._flags_dir = flags_dir

    @classmethod
    def load(cls, resources: Path | None = None) -> "CountryRepository":
        root = resources or resources_dir()
        records = json.loads((root / "data" / "countries.json").read_text(encoding="utf-8"))
        nearby = json.loads((root / "data" / "nearby.json").read_text(encoding="utf-8"))
        return cls([cls._parse(record) for record in records], nearby, root / "flags")

    @staticmethod
    def _parse(record: dict) -> Country:
        # JSON has no tuples, but a frozen Country needs them
        return Country(**{key: tuple(value) if isinstance(value, list) else value
                          for key, value in record.items()})

    def __iter__(self) -> Iterator[Country]:
        return iter(self._by_code.values())

    def __len__(self) -> int:
        return len(self._by_code)

    def __getitem__(self, code: str) -> Country:
        return self._by_code[code]

    def continents(self) -> list[str]:
        return sorted({country.continent for country in self})

    def in_continent(self, continent: str) -> list[Country]:
        return [country for country in self if country.continent == continent]

    def nearby(self, country: Country) -> list[Country]:
        """The nearest countries, the closest one first."""
        return [self._by_code[code] for code in self._nearby[country.code]]

    def flag_path(self, country: Country) -> Path:
        return self._flags_dir / f"{country.code.lower()}.png"
