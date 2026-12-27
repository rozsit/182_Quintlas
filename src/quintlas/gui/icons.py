"""Icon helper on top of qtawesome."""

import qtawesome
from PySide6.QtGui import QIcon

# logical name -> Material Design icon name
ICON_NAMES: dict[str, str] = {
    "zoom_in": "mdi6.plus",
    "zoom_out": "mdi6.minus",
    "reset_view": "mdi6.fit-to-screen-outline",
    "pause": "mdi6.pause",
    "theme": "mdi6.theme-light-dark",
    "life": "mdi6.heart",
    "lost_life": "mdi6.heart-outline",
    "right": "mdi6.check-circle",
    "wrong": "mdi6.close-circle",
}


def icon(name: str, color: str) -> QIcon:
    return qtawesome.icon(ICON_NAMES[name], color=color)
