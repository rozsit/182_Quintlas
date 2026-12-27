"""The prepared country data is complete and follows the rules of the game."""

import pytest

from quintlas.data.repository import CountryRepository


@pytest.fixture(scope="module")
def countries() -> CountryRepository:
    return CountryRepository.load()


def test_every_place_is_there(countries):
    assert len(countries) == 207
    assert len(countries.continents()) == 6
    assert "PS" not in {country.code for country in countries}


def test_every_place_has_all_five_answers(countries):
    for country in countries:
        assert country.name and country.capital and country.currency
        assert country.population > 0
        assert countries.flag_path(country).is_file(), country.name


def test_currency_does_not_give_the_country_away(countries):
    assert countries["PE"].currency == "Sol"
    assert countries["HU"].currency == "Forint"
    # the Boliviano is the one real name that cannot be shortened
    revealing = {country.code for country in countries if country.name in country.currency}
    assert revealing == {"BO"}


def test_right_answers_are_not_listed_as_alternatives(countries):
    for country in countries:
        assert country.capital not in country.capital_not_wrong
        assert country.currency not in country.currency_not_wrong


def test_similar_flags_point_both_ways(countries):
    for country in countries:
        for code in country.similar_flags:
            assert country.code in countries[code].similar_flags


def test_countries_on_two_continents(countries):
    assert countries["RU"].continent == "Europe"
    assert countries["TR"].continent == "Asia"
