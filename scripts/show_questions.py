"""Print sample questions, to judge how hard they are. The right answer has a star.

Run from the project root, inside the activated 'quintlas' environment:
    python scripts/show_questions.py          # three random countries
    python scripts/show_questions.py HU FR    # the given countries
"""

import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from quintlas.core.question import QuestionKind  # noqa: E402
from quintlas.core.question_maker import QuestionMaker  # noqa: E402
from quintlas.data.repository import CountryRepository  # noqa: E402


def main(codes: list[str]) -> None:
    countries = CountryRepository.load()
    maker = QuestionMaker(countries)
    chosen = ([countries[code.upper()] for code in codes]
              or random.sample(list(countries), 3))
    for country in chosen:
        print(f"\n{country.name}")
        for kind in QuestionKind:
            question = maker.make(kind, country)
            options = question.options
            if kind is QuestionKind.FLAG:
                options = [f"flag of {countries[code].name}" for code in options]
            marked = (f"{'*' if index == question.right_index else ' '} {option}"
                      for index, option in enumerate(options))
            print(f"  {kind:<11}" + "".join(f"{text:<32}" for text in marked).rstrip())


if __name__ == "__main__":
    main(sys.argv[1:])
