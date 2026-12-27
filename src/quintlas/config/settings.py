"""User settings, kept in a small JSON file between two starts."""

import json
import logging
from dataclasses import asdict, dataclass, field, fields
from pathlib import Path

from quintlas.config.files import write_text_safely

log = logging.getLogger(__name__)

MAX_RECENT_PLAYERS = 8


@dataclass(slots=True)
class Settings:
    theme: str = "dark"
    full_screen: bool = False
    sound: bool = True
    region: str = "World"  # the last choice
    players: list[str] = field(default_factory=list)  # the last one comes first

    def remember_player(self, name: str) -> None:
        others = [player for player in self.players if player != name]
        self.players = [name, *others][:MAX_RECENT_PLAYERS]


class SettingsStore:
    def __init__(self, path: Path) -> None:
        self._path = path

    def load(self) -> Settings:
        """A missing or damaged file is no reason to stop, the defaults are fine."""
        try:
            data = json.loads(self._path.read_text(encoding="utf-8"))
        except FileNotFoundError:
            return Settings()
        except (OSError, ValueError) as exc:
            log.warning("Settings could not be read: %s", exc)
            return Settings()
        return _from_dict(data) if isinstance(data, dict) else Settings()

    def save(self, settings: Settings) -> None:
        try:
            write_text_safely(self._path, json.dumps(asdict(settings), ensure_ascii=False,
                                                     indent=2))
        except OSError as exc:
            log.warning("Settings could not be saved: %s", exc)


def _from_dict(data: dict) -> Settings:
    """Keep only known values of the right type."""
    settings = Settings()
    for item in fields(Settings):
        value = data.get(item.name)
        if type(value) is type(getattr(settings, item.name)):
            setattr(settings, item.name, value)
    settings.players = [name for name in settings.players if isinstance(name, str)]
    return settings
