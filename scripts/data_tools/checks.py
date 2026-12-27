"""Finds missing or suspicious values in the finished records."""

from collections import Counter

EXPECTED_PLACES = 207
REQUIRED = ("name", "continent", "capital", "currency", "population")
CONTINENTS = {"Africa", "Asia", "Europe", "North America", "Oceania", "South America"}


def find_problems(records: list[dict]) -> list[str]:
    problems = []
    if len(records) != EXPECTED_PLACES:
        problems.append(f"{EXPECTED_PLACES} places expected, {len(records)} found")

    for field in ("code", "iso3", "name"):
        counts = Counter(record[field] for record in records)
        problems += [f"{field} is used twice: {value}"
                     for value, count in counts.items() if count > 1]

    for record in records:
        problems += [f"{record['name']}: {field} is missing"
                     for field in REQUIRED if not record[field]]
        if record["continent"] not in CONTINENTS:
            problems.append(f"{record['name']}: unknown continent {record['continent']}")
        if "," in (record["capital"] or "") and record["code"] != "US":
            problems.append(f"{record['name']}: more than one capital: {record['capital']}")
    return problems
