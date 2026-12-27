"""English sentences for the questions and the facts shown after an answer."""

from quintlas.core.question import QuestionKind
from quintlas.data.country import Country

# "the capital of the Netherlands", but "the capital of Hungary"
_WITH_ARTICLE = {"AE", "BS", "CD", "CF", "CG", "DO", "FO", "GB", "GM", "KM",
                 "MH", "MV", "NL", "PH", "SB", "US"}


def name_in_sentence(country: Country) -> str:
    return f"the {country.name}" if country.code in _WITH_ARTICLE else country.name


def question_text(kind: QuestionKind, country: Country) -> str:
    name = name_in_sentence(country)
    return {
        QuestionKind.COUNTRY: "Which country is highlighted on the map?",
        QuestionKind.CAPITAL: f"What is the capital of {name}?",
        QuestionKind.FLAG: f"Which is the flag of {name}?",
        QuestionKind.CURRENCY: f"What is the currency of {name}?",
        QuestionKind.POPULATION: f"How many people live in {name}?",
    }[kind]


def fact_text(kind: QuestionKind, country: Country) -> str:
    """The right answer in full, more exact than on the card."""
    return {
        QuestionKind.COUNTRY: f"This is {name_in_sentence(country)}.",
        QuestionKind.CAPITAL: f"The capital is {country.capital}.",
        QuestionKind.FLAG: "",
        QuestionKind.CURRENCY: f"The currency is the {country.currency_full}.",
        QuestionKind.POPULATION:
            f"The population is {country.population:,} ({country.population_year}).",
    }[kind]
