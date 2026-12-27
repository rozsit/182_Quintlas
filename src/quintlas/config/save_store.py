"""Saved games: one file for every game that can be continued."""

import json
import logging
from dataclasses import asdict, dataclass, field, fields
from datetime import datetime
from pathlib import Path
from uuid import uuid4

from quintlas.config.files import write_text_safely
from quintlas.core.rules import SECONDS_PER_QUESTION
from quintlas.core.session import GameState, GameStatus

log = logging.getLogger(__name__)

MAX_SAVED_GAMES = 5
# to be raised when the format changes, so older files can be converted
FORMAT_VERSION = 1


@dataclass(slots=True)
class SavedGame:
    state: GameState
    seconds_left: float = SECONDS_PER_QUESTION
    saved_at: datetime = field(default_factory=datetime.now)
    game_id: str = field(default_factory=lambda: uuid4().hex)


class SaveStore:
    def __init__(self, folder: Path, known_codes: set[str]) -> None:
        self._folder = folder
        self._known_codes = known_codes

    def load_all(self) -> list[SavedGame]:
        """Every readable game, the last played one first."""
        games = []
        for path in self._folder.glob("*.json"):
            try:
                games.append(self._parse(path))
            except (OSError, ValueError, KeyError, TypeError) as exc:
                # keep the file, a later version may be able to read it
                log.warning("Saved game %s could not be read: %r", path.name, exc)
        return sorted(games, key=lambda game: game.saved_at, reverse=True)

    def save(self, game: SavedGame) -> None:
        game.saved_at = datetime.now()
        data = {"version": FORMAT_VERSION, "saved_at": game.saved_at.isoformat(),
                "seconds_left": game.seconds_left, "state": asdict(game.state)}
        try:
            write_text_safely(self._path(game.game_id), json.dumps(data, ensure_ascii=False))
        except OSError as exc:
            log.warning("The game could not be saved: %s", exc)

    def delete(self, game_id: str) -> None:
        self._path(game_id).unlink(missing_ok=True)

    def _path(self, game_id: str) -> Path:
        return self._folder / f"{game_id}.json"

    def _parse(self, path: Path) -> SavedGame:
        data = json.loads(path.read_text(encoding="utf-8"))
        if data["version"] != FORMAT_VERSION:
            raise ValueError(f"unknown version {data['version']}")
        raw = data["state"]
        names = {item.name for item in fields(GameState)}
        state = GameState(**{key: value for key, value in raw.items() if key in names})
        state.status = GameStatus(state.status)
        if not state.order or not set(state.order) <= self._known_codes:
            raise ValueError("unknown country")
        if state.status is not GameStatus.IN_PROGRESS:
            raise ValueError("the game is finished")
        return SavedGame(state, float(data["seconds_left"]),
                         datetime.fromisoformat(data["saved_at"]), path.stem)
