"""Readable population numbers and believable wrong ones."""

import random

# no country is bigger than this, so a wrong answer must not be either
LARGEST_BELIEVABLE = 1_600_000_000


def format_population(value: float) -> str:
    """Two leading digits are enough: 9,514,251 -> '9.5 million'."""
    digits = len(str(round(value)))
    rounded = round(value, 2 - digits)
    for size, name in ((1_000_000_000, "billion"), (1_000_000, "million")):
        if rounded >= size:
            return f"{rounded / size:.10g} {name}"
    return f"{round(rounded):,}"


def population_options(value: int, rng: random.Random) -> list[str]:
    """Three clearly different numbers in rising order, one of them is the real one."""
    lower_step, upper_step = rng.uniform(1.9, 2.6), rng.uniform(1.9, 2.6)
    choices = [
        (value / lower_step / upper_step, value / upper_step, value),
        (value / lower_step, value, value * upper_step),
        (value, value * lower_step, value * lower_step * upper_step),
    ]
    believable = [choice for choice in choices if choice[-1] <= LARGEST_BELIEVABLE]
    return [format_population(number) for number in rng.choice(believable or choices[:1])]
