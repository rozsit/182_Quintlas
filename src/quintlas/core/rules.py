"""The numbers of the game in one place."""

SECONDS_PER_QUESTION = 20.0
# the full bonus is still given here, so moving the mouse costs nothing
FULL_BONUS_SECONDS = 3.0

RIGHT_ANSWER_POINTS = 50
MAX_SPEED_BONUS = 50
PERFECT_COUNTRY_BONUS = 100

MAX_LIVES = 3
PERFECT_COUNTRIES_FOR_LIFE = 5


def speed_bonus(seconds_used: float) -> int:
    """Falls evenly from the maximum to zero until the time runs out."""
    time_left = SECONDS_PER_QUESTION - max(seconds_used, FULL_BONUS_SECONDS)
    share = time_left / (SECONDS_PER_QUESTION - FULL_BONUS_SECONDS)
    return round(MAX_SPEED_BONUS * max(share, 0.0))
