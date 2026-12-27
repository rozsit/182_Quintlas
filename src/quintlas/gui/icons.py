"""Icon helper on top of qtawesome."""

import qtawesome
from PySide6.QtGui import QIcon

# logical name -> Material Design icon name
ICON_NAMES: dict[str, str] = {
    "zoom_in": "mdi6.plus",
    "zoom_out": "mdi6.minus",
    "reset_view": "mdi6.fit-to-screen-outline",
}


def icon(name: str, color: str) -> QIcon:
    return qtawesome.icon(ICON_NAMES[name], color=color)
