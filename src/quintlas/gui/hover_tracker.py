"""Decides which list of the menu is open, based on where the mouse is."""

OPEN_SECONDS = 0.1
# long enough to cross another button on the way to the open list
SWITCH_SECONDS = 0.3
# long enough to forgive a short slip off the list
CLOSE_SECONDS = 0.4


class HoverTracker:
    """A list opens, changes or closes when the mouse stays somewhere for a moment."""

    def __init__(self) -> None:
        self.current = ""  # name of the open list, empty if there is none
        self._wanted = ""
        self._since = 0.0

    def set_current(self, name: str) -> None:
        self.current = self._wanted = name

    def update(self, zone: str, now: float) -> str:
        """zone: the list the mouse belongs to, empty anywhere else."""
        if zone != self._wanted:
            self._wanted = zone
            self._since = now
        if zone != self.current and now - self._since >= self._delay(zone):
            self.current = zone
        return self.current

    def _delay(self, zone: str) -> float:
        if not zone:
            return CLOSE_SECONDS
        return SWITCH_SECONDS if self.current else OPEN_SECONDS
