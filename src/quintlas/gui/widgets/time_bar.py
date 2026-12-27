"""A thin bar that gets shorter as the time runs out."""

from PySide6.QtCore import QRectF, Qt
from PySide6.QtGui import QColor, QPainter, QPaintEvent
from PySide6.QtWidgets import QWidget

from quintlas.core.rules import SECONDS_PER_QUESTION
from quintlas.gui.theme.colors import ThemeColors

HURRY_SECONDS = 5


class TimeBar(QWidget):
    def __init__(self, colors: ThemeColors, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._colors = colors
        self._seconds_left = SECONDS_PER_QUESTION
        self.setFixedHeight(8)

    def set_colors(self, colors: ThemeColors) -> None:
        self._colors = colors
        self.update()

    def set_seconds_left(self, seconds: float) -> None:
        self._seconds_left = seconds
        self.update()

    def paintEvent(self, event: QPaintEvent) -> None:
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setPen(Qt.PenStyle.NoPen)
        radius = self.height() / 2
        whole = QRectF(self.rect())
        painter.setBrush(QColor(self._colors.border))
        painter.drawRoundedRect(whole, radius, radius)

        share = self._seconds_left / SECONDS_PER_QUESTION
        if share <= 0:
            return
        hurry = self._seconds_left <= HURRY_SECONDS
        painter.setBrush(QColor(self._colors.error if hurry else self._colors.accent))
        whole.setWidth(max(whole.width() * share, self.height()))
        painter.drawRoundedRect(whole, radius, radius)
