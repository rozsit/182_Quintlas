"""The ten best results of every region."""

import json
import logging
from dataclasses import asdict, dataclass
from datetime import datetime
from pathlib import Path

from quintlas.config.files import write_text_safely
from quintlas.core.session import GameSession, GameStatus

log = logging.getLogger(__name__)

PLACES = 10


@dataclass(frozen=True, slots=True)
class HighScore:
    player: str
    region: str
    score: int
    perfect: int
    reached: int
    total: int
    completed: bool
    date: str  # ISO format

    @classmethod
    def from_session(cls, session: GameSession) -> "HighScore":
        state = session.state
        return cls(state.player, state.region, state.score, session.perfect_count,
                   session.country_number, session.country_count,
                   state.status is GameStatus.COMPLETED,
                   datetime.now().isoformat(timespec="minutes"))


class HighScoreStore:
    def __init__(self, path: Path) -> None:
        self._path = path

    def best(self, region: str) -> list[HighScore]:
        return [entry for entry in self._load() if entry.region == region]

    def add(self, entry: HighScore) -> int | None:
        """Save the result; returns its place (1 is the best) or None."""
        if entry.score <= 0:
            return None
        entries = self._load()
        # equal results: the earlier one stays ahead
        ranking = sorted([*self.best(entry.region), entry],
                         key=lambda item: (-item.score, -item.perfect))[:PLACES]
        place = next((number for number, item in enumerate(ranking, start=1)
                      if item is entry), None)
        if place is not None:
            others = [item for item in entries if item.region != entry.region]
            self._save([*others, *ranking])
        return place

    def _load(self) -> list[HighScore]:
        try:
            return [HighScore(**item)
                    for item in json.loads(self._path.read_text(encoding="utf-8"))]
        except FileNotFoundError:
            return []
        except (OSError, ValueError, TypeError) as exc:
            log.warning("High scores could not be read: %s", exc)
            return []

    def _save(self, entries: list[HighScore]) -> None:
        try:
            write_text_safely(self._path, json.dumps([asdict(item) for item in entries],
                                                     ensure_ascii=False, indent=2))
        except OSError as exc:
            log.warning("High scores could not be saved: %s", exc)
