"""Draws every map with the widget of the game, to check them by eye."""

from html import escape
from pathlib import Path

from PySide6.QtWidgets import QApplication

from quintlas.data.map_data import MapData
from quintlas.data.repository import CountryRepository
from quintlas.gui.theme.colors import DARK
from quintlas.gui.widgets.map_view import MapView

_STYLE = """
body { font-family: sans-serif; background: #15161c; color: #e7e8ec; margin: 24px; }
div { display: grid; grid-template-columns: repeat(auto-fill, minmax(420px, 1fr)); gap: 16px; }
figure { margin: 0; } img { width: 100%; border-radius: 8px; }
"""


def write_preview(codes: list[str], preview_dir: Path) -> Path:
    """Save one image per country and a page showing all images made so far."""
    app = QApplication.instance() or QApplication([])
    images = preview_dir / "maps"
    images.mkdir(parents=True, exist_ok=True)
    view = MapView(DARK)
    view.set_controls_visible(False)
    view.resize(960, 540)
    for code in codes:
        view.show_map(MapData.load(code))
        view.grab().save(str(images / f"{code.lower()}.png"))
    view.deleteLater()
    app.processEvents()

    countries = CountryRepository.load()
    sections = []
    for continent in countries.continents():
        figures = "\n".join(
            f'<figure><img loading="lazy" src="maps/{country.code.lower()}.png">'
            f"<figcaption>{escape(country.name)} ({country.code})</figcaption></figure>"
            for country in countries.in_continent(continent))
        sections.append(f"<h2>{continent}</h2>\n<div>{figures}</div>")
    page = preview_dir / "maps.html"
    page.write_text(
        f'<!DOCTYPE html>\n<html lang="en"><head><meta charset="utf-8">'
        f"<title>Quintlas map check</title><style>{_STYLE}</style></head><body>\n"
        + "\n".join(sections) + "\n</body></html>\n", encoding="utf-8")
    return page
