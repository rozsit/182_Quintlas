"""Icon helper on top of qtawesome."""

import qtawesome
from PySide6.QtGui import QIcon

# logical name -> Material Design icon name
ICON_NAMES: dict[str, str] = {
    "zoom_in": "mdi6.plus",
    "zoom_out": "mdi6.minus",
    "reset_view": "mdi6.fit-to-screen-outline",
    "pause": "mdi6.pause",
    "sound_on": "mdi6.volume-high",
    "sound_off": "mdi6.volume-off",
    "settings": "mdi6.cog-outline",
    "about": "mdi6.information-outline",
    "continue": "mdi6.play-circle-outline",
    "new_game": "mdi6.earth",
    "high_scores": "mdi6.trophy-outline",
    "delete": "mdi6.trash-can-outline",
    "quit": "mdi6.exit-to-app",
    "theme": "mdi6.theme-light-dark",
    "life": "mdi6.heart",
    "lost_life": "mdi6.heart-outline",
    "right": "mdi6.check-circle",
    "wrong": "mdi6.close-circle",
}


def icon(name: str, color: str) -> QIcon:
    return qtawesome.icon(ICON_NAMES[name], color=color)
