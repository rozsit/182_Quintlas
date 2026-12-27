"""Look through the maps the way the game shows them.

Run from the project root, inside the activated 'quintlas' environment:
    python scripts/map_browser.py
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from PySide6.QtWidgets import (  # noqa: E402
    QApplication, QCheckBox, QHBoxLayout, QListWidget, QVBoxLayout, QWidget,
)

from quintlas.app import create_app  # noqa: E402
from quintlas.data.map_data import MapData  # noqa: E402
from quintlas.data.repository import CountryRepository  # noqa: E402
from quintlas.gui.theme.colors import DARK, LIGHT  # noqa: E402
from quintlas.gui.widgets.map_view import MapView  # noqa: E402


class MapBrowser(QWidget):
    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle("Quintlas map browser")
        self.resize(1280, 640)
        self._countries = sorted(CountryRepository.load(),
                                 key=lambda country: (country.continent, country.name))
        self._map = MapView(DARK, self)

        light = QCheckBox("Light theme", self)
        light.toggled.connect(lambda on: self._map.set_colors(LIGHT if on else DARK))
        names = QListWidget(self)
        names.setFixedWidth(260)
        names.addItems([f"{country.name}  ({country.continent})" for country in self._countries])
        names.currentRowChanged.connect(self._show)

        side = QVBoxLayout()
        side.addWidget(light)
        side.addWidget(names)
        layout = QHBoxLayout(self)
        layout.addLayout(side)
        layout.addWidget(self._map, stretch=1)
        names.setCurrentRow(0)

    def _show(self, row: int) -> None:
        self._map.show_map(MapData.load(self._countries[row].code))


def main() -> int:
    app: QApplication = create_app(sys.argv)
    browser = MapBrowser()
    browser.show()
    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
