"""Downloads the raw data and reads it. Files are kept in scripts/cache."""

import csv
import io
import json
import tarfile
from pathlib import Path

import requests

FLAG_ICONS_VERSION = "7.10.0"
FLAG_ICONS_URL = ("https://registry.npmjs.org/flag-icons/-/"
                  f"flag-icons-{FLAG_ICONS_VERSION}.tgz")
# World Bank indicator SP.POP.TOTL, packaged by DataHub
POPULATION_URL = "https://raw.githubusercontent.com/datasets/population/main/data/population.csv"
NATURAL_EARTH_VERSION = "v5.1.2"
NATURAL_EARTH_URL = ("https://raw.githubusercontent.com/nvkelso/natural-earth-vector/"
                     f"{NATURAL_EARTH_VERSION}/geojson")


class SourceData:
    """Raw data of all sources; every file is downloaded only once."""

    def __init__(self, cache_dir: Path) -> None:
        self._cache_dir = cache_dir
        cache_dir.mkdir(parents=True, exist_ok=True)

    def capitals(self) -> dict[str, str]:
        """Capital by two-letter country code."""
        entries = json.loads(self._read_from_flag_icons("country.json"))
        return {entry["code"].upper(): entry["capital"]
                for entry in entries if entry.get("capital")}

    def flag_svg(self, iso2: str) -> bytes:
        return self._read_from_flag_icons(f"flags/4x3/{iso2.lower()}.svg")

    def population(self) -> dict[str, tuple[int, int]]:
        """Latest (population, year) by three-letter country code."""
        text = self._download(POPULATION_URL, "population.csv").read_text(encoding="utf-8")
        latest: dict[str, tuple[int, int]] = {}
        for row in csv.DictReader(io.StringIO(text)):
            code, year = row["Country Code"], int(row["Year"])
            if code not in latest or year > latest[code][1]:
                latest[code] = (round(float(row["Value"])), year)
        return latest

    def country_shapes(self) -> bytes:
        return self._natural_earth("ne_10m_admin_0_countries.geojson")

    def disputed_shapes(self) -> bytes:
        return self._natural_earth("ne_10m_admin_0_disputed_areas.geojson")

    def _natural_earth(self, name: str) -> bytes:
        return self._download(f"{NATURAL_EARTH_URL}/{name}", name).read_bytes()

    def _read_from_flag_icons(self, name: str) -> bytes:
        archive = self._download(FLAG_ICONS_URL, f"flag-icons-{FLAG_ICONS_VERSION}.tgz")
        with tarfile.open(archive) as tar:
            return tar.extractfile(f"package/{name}").read()

    def _download(self, url: str, file_name: str) -> Path:
        target = self._cache_dir / file_name
        if target.is_file():
            return target
        print(f"Downloading {file_name} ...")
        response = requests.get(url, timeout=60)
        response.raise_for_status()
        # rename at the end, so an interrupted download is never used
        partial = target.with_name(target.name + ".part")
        partial.write_bytes(response.content)
        partial.replace(target)
        return target
