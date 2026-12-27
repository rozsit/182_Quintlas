"""One question with its three possible answers."""

from dataclasses import dataclass
from enum import StrEnum


class QuestionKind(StrEnum):
    """The five questions, in the order they are asked."""

    COUNTRY = "country"
    CAPITAL = "capital"
    FLAG = "flag"
    CURRENCY = "currency"
    POPULATION = "population"


@dataclass(frozen=True, slots=True)
class Question:
    kind: QuestionKind
    country_code: str
    # texts for the cards; for flags the country codes
    options: tuple[str, ...]
    right_index: int

    @property
    def right_answer(self) -> str:
        return self.options[self.right_index]

    def to_dict(self) -> dict:
        return {"kind": self.kind.value, "country_code": self.country_code,
                "options": list(self.options), "right_index": self.right_index}

    @classmethod
    def from_dict(cls, data: dict) -> "Question":
        return cls(QuestionKind(data["kind"]), data["country_code"],
                   tuple(data["options"]), data["right_index"])
