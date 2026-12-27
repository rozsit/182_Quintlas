"""World map colored by the results: green for perfect, red for a mistake."""

from statistics import median

from PySide6.QtCore import QRectF
from PySide6.QtGui import QColor
from PySide6.QtWidgets import QWidget

from quintlas.data.map_data import WorldMapData
from quintlas.gui.theme.colors import ThemeColors
from quintlas.gui.widgets.zoomable_map import ZoomableMap, screen_pen

WORLD_VIEW = QRectF(-810, -400, 1620, 700)  # without the empty Antarctic sea
MARGIN = 30
# the Pacific is cut in two, islands on the other side must not widen the view
TOO_FAR = 500
TOO_WIDE = 500  # Russia would make the rest of Europe tiny
DOT_RADIUS = 3.5


class ResultMap(ZoomableMap):
    def __init__(self, world: WorldMapData, colors: ThemeColors,
                 parent: QWidget | None = None) -> None:
        super().__init__(colors, parent)
        self._world = world
        self._results: dict[str, bool] = {}
        self.set_colors(colors)
        self._set_default_view(WORLD_VIEW)

    def show_results(self, results: dict[str, bool], region_codes: list[str] | None) -> None:
        """results: True for a perfect country; region_codes: None for the whole world."""
        self._results = results
        self._draw()
        self._set_default_view(self._region_view(region_codes) if region_codes else WORLD_VIEW)

    def _draw(self) -> None:
        self.scene().clear()
        border = screen_pen(self._colors.map_border, 0.6)
        for code, polygons in self._world.shapes.items():
            for rings in polygons:
                self._add_polygon(rings, border, self._color_of(code))
        # a dot is only needed where a tiny country has a result to show
        for code, (x, y) in self._world.dots.items():
            if code in self._results:
                self._add_dot(x, y, DOT_RADIUS, border, self._color_of(code))

    def _color_of(self, code: str) -> QColor:
        colors = {True: self._colors.success, False: self._colors.error}
        return QColor(colors.get(self._results.get(code), self._colors.map_land))

    def _region_view(self, codes: list[str]) -> QRectF:
        boxes = [box for code in codes if (box := self._main_box(code)) is not None]
        middle = median(box.center().x() for box in boxes)
        view = QRectF()
        for box in boxes:
            if box.width() < TOO_WIDE and abs(box.center().x() - middle) < TOO_FAR:
                view = view.united(box)
        return view.adjusted(-MARGIN, -MARGIN, MARGIN, MARGIN)

    def _main_box(self, code: str) -> QRectF | None:
        """Box of the largest part, so French Guiana does not count for France."""
        if code in self._world.dots:
            x, y = self._world.dots[code]
            return QRectF(x - 1, y - 1, 2, 2)
        boxes = []
        for rings in self._world.shapes[code]:
            xs, ys = rings[0][::2], rings[0][1::2]
            boxes.append(QRectF(min(xs), min(ys), max(xs) - min(xs), max(ys) - min(ys)))
        return max(boxes, key=lambda box: box.width() * box.height(), default=None)
