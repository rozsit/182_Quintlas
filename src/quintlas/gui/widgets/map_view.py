"""The map: highlighted country, neighbours, zooming and dragging."""

from PySide6.QtCore import QPointF, QRectF, QSize, Qt
from PySide6.QtGui import QColor, QPainter, QPainterPath, QPen, QPolygonF, QResizeEvent, QWheelEvent
from PySide6.QtWidgets import (
    QFrame, QGraphicsItem, QGraphicsScene, QGraphicsView, QToolButton, QVBoxLayout, QWidget,
)

from quintlas.data.map_data import MapData, Rings
from quintlas.gui.icons import icon
from quintlas.gui.theme.colors import ThemeColors

DEFAULT_VIEW = QRectF(-800, -450, 1600, 900)
WHOLE_MAP = QRectF(-1600, -900, 3200, 1800)
ZOOM_STEP = 1.25
MAX_ZOOM = 8.0
DOT_RADIUS = 5
CONTROLS_MARGIN = 12


class MapView(QGraphicsView):
    def __init__(self, colors: ThemeColors, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setScene(QGraphicsScene(WHOLE_MAP, self))
        self._colors = colors
        self._map: MapData | None = None
        self._zoom = 1.0  # relative to the default view

        self.setFrameShape(QFrame.Shape.NoFrame)
        self.setRenderHint(QPainter.RenderHint.Antialiasing)
        self.setDragMode(QGraphicsView.DragMode.ScrollHandDrag)
        self.setTransformationAnchor(QGraphicsView.ViewportAnchor.AnchorUnderMouse)
        self.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self._create_controls()
        self.set_colors(colors)

    def show_map(self, map_data: MapData) -> None:
        self._map = map_data
        self._draw()
        self.reset_view()

    def set_colors(self, colors: ThemeColors) -> None:
        self._colors = colors
        self.setBackgroundBrush(QColor(colors.map_sea))
        self._controls.setStyleSheet(
            "QWidget { background: transparent; }"
            f"QToolButton {{ background: {colors.surface_alt}; border-radius: 8px;"
            f" border: 1px solid {colors.border}; }}"
            f"QToolButton:hover {{ border-color: {colors.accent}; }}")
        for name, button in self._buttons.items():
            button.setIcon(icon(name, colors.text))
        self._draw()

    def set_controls_visible(self, visible: bool) -> None:
        self._controls.setVisible(visible)

    # --- zooming -----------------------------------------------------------

    def reset_view(self) -> None:
        self._zoom = 1.0
        self.fitInView(DEFAULT_VIEW, Qt.AspectRatioMode.KeepAspectRatio)
        self.centerOn(DEFAULT_VIEW.center())

    def zoom_by(self, factor: float) -> None:
        # zooming out stops at the default view
        zoom = min(max(self._zoom * factor, 1.0), MAX_ZOOM)
        self.scale(zoom / self._zoom, zoom / self._zoom)
        self._zoom = zoom

    def wheelEvent(self, event: QWheelEvent) -> None:
        # touchpads send many small steps, a mouse wheel sends 120 at once
        self.zoom_by(ZOOM_STEP ** (event.angleDelta().y() / 120))
        event.accept()

    def resizeEvent(self, event: QResizeEvent) -> None:
        super().resizeEvent(event)
        self.reset_view()
        self._place_controls()

    # --- drawing -----------------------------------------------------------

    def _draw(self) -> None:
        self.scene().clear()
        if self._map is None:
            return
        colors = self._colors
        border = _screen_pen(colors.map_border, 1.0)
        target_border = _screen_pen(colors.map_target_border, 1.2)
        for rings in self._map.land:
            self.scene().addPath(_to_path(rings), border, QColor(colors.map_land))
        for rings in self._map.target:
            self.scene().addPath(_to_path(rings), target_border, QColor(colors.map_target))
        self._draw_markers()

    def _draw_markers(self) -> None:
        if self._map.circle:
            x, y, radius = self._map.circle
            fill = QColor(self._colors.map_target)
            fill.setAlpha(50)
            self.scene().addEllipse(x - radius, y - radius, 2 * radius, 2 * radius,
                                    _screen_pen(self._colors.map_target, 2.5), fill)
        for x, y in self._map.dots:
            dot = self.scene().addEllipse(-DOT_RADIUS, -DOT_RADIUS, 2 * DOT_RADIUS, 2 * DOT_RADIUS,
                                          _screen_pen(self._colors.map_target_border, 1.5),
                                          QColor(self._colors.map_target))
            dot.setPos(x, y)
            # dots keep their size, so zooming in uncovers the island itself
            dot.setFlag(QGraphicsItem.GraphicsItemFlag.ItemIgnoresTransformations)

    # --- buttons in the corner ---------------------------------------------

    def _create_controls(self) -> None:
        self._controls = QWidget(self)
        layout = QVBoxLayout(self._controls)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(6)
        self._buttons: dict[str, QToolButton] = {}
        for name, tooltip, action in (
            ("zoom_in", "Zoom in", lambda: self._zoom_at_center(ZOOM_STEP)),
            ("zoom_out", "Zoom out", lambda: self._zoom_at_center(1 / ZOOM_STEP)),
            ("reset_view", "Reset the view", self.reset_view),
        ):
            button = QToolButton(self._controls)
            button.setToolTip(tooltip)
            button.setFixedSize(36, 36)
            button.setIconSize(QSize(20, 20))
            button.setCursor(Qt.CursorShape.ArrowCursor)
            button.setFocusPolicy(Qt.FocusPolicy.NoFocus)
            button.clicked.connect(action)
            layout.addWidget(button)
            self._buttons[name] = button

    def _zoom_at_center(self, factor: float) -> None:
        # the mouse is over the button, so its position must not matter here
        self.setTransformationAnchor(QGraphicsView.ViewportAnchor.AnchorViewCenter)
        self.zoom_by(factor)
        self.setTransformationAnchor(QGraphicsView.ViewportAnchor.AnchorUnderMouse)

    def _place_controls(self) -> None:
        size = self._controls.sizeHint()
        self._controls.setGeometry(self.width() - size.width() - CONTROLS_MARGIN,
                                   self.height() - size.height() - CONTROLS_MARGIN,
                                   size.width(), size.height())


def _screen_pen(color: str, width: float) -> QPen:
    """A line that keeps its width while zooming."""
    pen = QPen(QColor(color), width)
    pen.setCosmetic(True)
    pen.setJoinStyle(Qt.PenJoinStyle.RoundJoin)
    return pen


def _to_path(rings: Rings) -> QPainterPath:
    path = QPainterPath()  # odd-even filling leaves the holes empty
    for ring in rings:
        path.addPolygon(QPolygonF([QPointF(x, y) for x, y in zip(ring[::2], ring[1::2])]))
        path.closeSubpath()
    return path
