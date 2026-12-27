"""The clock of a question; it can be paused and continued."""

import time
from collections.abc import Callable

from quintlas.core.rules import SECONDS_PER_QUESTION


class Countdown:
    def __init__(self, seconds: float = SECONDS_PER_QUESTION,
                 clock: Callable[[], float] = time.monotonic) -> None:
        self._clock = clock
        self._seconds_left = seconds  # as of the last pause
        self._running_since: float | None = None

    @property
    def is_running(self) -> bool:
        return self._running_since is not None

    @property
    def seconds_left(self) -> float:
        running = self._clock() - self._running_since if self.is_running else 0.0
        return max(self._seconds_left - running, 0.0)

    @property
    def seconds_used(self) -> float:
        return SECONDS_PER_QUESTION - self.seconds_left

    @property
    def is_over(self) -> bool:
        return self.seconds_left <= 0

    def start(self) -> None:
        if not self.is_running:
            self._running_since = self._clock()

    def pause(self) -> None:
        self._seconds_left = self.seconds_left
        self._running_since = None
