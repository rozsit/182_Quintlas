"""Every country has a usable map, and the map widget can show it."""

import pytest
from PySide6.QtCore import QPointF, Qt
from PySide6.QtGui import QColor

from quintlas.data.map_data import MapData
from quintlas.data.repository import CountryRepository
from quintlas.gui.theme.colors import DARK, LIGHT
from quintlas.gui.widgets.map_view import MapView


@pytest.fixture
def view(app) -> MapView:
    widget = MapView(DARK)
    widget.resize(800, 450)
    widget.show()
    return widget


def test_every_country_has_a_map_with_its_surroundings():
    for country in CountryRepository.load():
        map_data = MapData.load(country.code)
        assert map_data.target, country.name
        assert map_data.land, country.name


def test_every_country_is_in_the_default_view():
    for country in CountryRepository.load():
        map_data = MapData.load(country.code)
        points = [(x, y) for rings in map_data.target
                  for x, y in zip(rings[0][::2], rings[0][1::2])]
        assert any(abs(x) < 800 and abs(y) < 450 for x, y in points), country.name


def test_only_tiny_countries_are_marked():
    assert MapData.load("VA").circle and MapData.load("MT").circle
    assert MapData.load("HU").circle is None and MapData.load("FR").circle is None


def test_country_is_highlighted_in_both_themes(view):
    view.show_map(MapData.load("HU"))
    for colors in (DARK, LIGHT):
        view.set_colors(colors)
        center = view.grab().toImage().pixelColor(view.rect().center())
        assert center == QColor(colors.map_target)


def test_zoom_has_limits_and_can_be_reset(view):
    view.show_map(MapData.load("HU"))
    default = view.transform().m11()

    view.zoom_by(0.1)
    assert view.transform().m11() == pytest.approx(default)
    view.zoom_by(1000)
    assert view.transform().m11() == pytest.approx(8 * default)

    view.centerOn(QPointF(700, 300))
    view.reset_view()
    assert view.transform().m11() == pytest.approx(default)
    assert view.dragMode() == view.DragMode.ScrollHandDrag
    assert view.horizontalScrollBarPolicy() == Qt.ScrollBarPolicy.ScrollBarAlwaysOff
