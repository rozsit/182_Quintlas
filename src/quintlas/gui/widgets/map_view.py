"""The map of a question: the highlighted country and its neighbours."""

from PySide6.QtCore import QRectF
from PySide6.QtGui import QColor
from PySide6.QtWidgets import QWidget

from quintlas.data.map_data import MapData
from quintlas.gui.theme.colors import ThemeColors
from quintlas.gui.widgets.zoomable_map import ZoomableMap, screen_pen

DOT_RADIUS = 5


class MapView(ZoomableMap):
    def __init__(self, colors: ThemeColors, parent: QWidget | None = None) -> None:
        super().__init__(colors, parent)
        self._map: MapData | None = None
        self.set_colors(colors)

    def show_map(self, map_data: MapData) -> None:
        self._map = map_data
        self._draw()
        self._set_default_view(QRectF(-800, -450, 1600, 900))

    def _draw(self) -> None:
        self.scene().clear()
        if self._map is None:
            return
        colors = self._colors
        border = screen_pen(colors.map_border, 1.0)
        target_border = screen_pen(colors.map_target_border, 1.2)
        target = QColor(colors.map_target)
        for rings in self._map.land:
            self._add_polygon(rings, border, QColor(colors.map_land))
        for rings in self._map.target:
            self._add_polygon(rings, target_border, target)

        if self._map.circle:
            x, y, radius = self._map.circle
            fill = QColor(target)
            fill.setAlpha(50)
            self.scene().addEllipse(x - radius, y - radius, 2 * radius, 2 * radius,
                                    screen_pen(colors.map_target, 2.5), fill)
        for x, y in self._map.dots:
            self._add_dot(x, y, DOT_RADIUS, screen_pen(colors.map_target_border, 1.5), target)
