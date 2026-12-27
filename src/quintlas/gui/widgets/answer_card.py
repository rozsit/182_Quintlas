"""A big clickable card with one possible answer: a text or a flag."""

from pathlib import Path

from PySide6.QtCore import QSize, Qt
from PySide6.QtGui import QColor, QPainter, QPixmap
from PySide6.QtWidgets import QHBoxLayout, QLabel, QPushButton, QVBoxLayout, QWidget

from quintlas.gui.icons import icon
from quintlas.gui.theme.colors import ThemeColors
from quintlas.gui.widgets.styling import set_style_property

CARD_HEIGHT = 116
FLAG_SIZE = QSize(104, 78)
MARK_SIZE = 28


class AnswerCard(QPushButton):
    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setObjectName("AnswerCard")
        self.setFixedHeight(CARD_HEIGHT)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        # the game is played with the mouse, a stray key must not answer
        self.setFocusPolicy(Qt.FocusPolicy.NoFocus)

        self._flag = QLabel(self)
        self._flag.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._text = QLabel(self)
        self._text.setObjectName("CardText")
        self._text.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._text.setWordWrap(True)
        self._mark = QLabel(self)
        self._mark.setFixedSize(MARK_SIZE, MARK_SIZE)

        content = QVBoxLayout()
        content.setSpacing(2)
        content.addStretch()
        content.addWidget(self._flag)
        content.addWidget(self._text)
        content.addStretch()
        layout = QHBoxLayout(self)
        layout.setContentsMargins(12, 6, 12, 6)
        layout.addSpacing(MARK_SIZE)  # keeps the content in the middle
        layout.addLayout(content, stretch=1)
        layout.addWidget(self._mark, alignment=Qt.AlignmentFlag.AlignTop)
        for label in (self._flag, self._text, self._mark):
            label.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)

    def show_text(self, text: str) -> None:
        self._flag.hide()
        self._text.setText(text)
        self._text.show()
        self._reset()

    def show_flag(self, path: Path) -> None:
        self._flag.setPixmap(_load_flag(path, self.devicePixelRatioF()))
        self._flag.show()
        self._text.hide()
        self._reset()

    def show_result(self, result: str, colors: ThemeColors, caption: str = "") -> None:
        """result: 'right', 'wrong' (chosen by the player) or 'other'."""
        if caption:
            self._text.setText(caption)
            self._text.show()
            small = self._flag.pixmap()
            self._flag.setPixmap(small.scaledToHeight(
                round(56 * small.devicePixelRatio()), Qt.TransformationMode.SmoothTransformation))
        # the mark tells the result without colors, too
        if result != "other":
            color = colors.success if result == "right" else colors.error
            self._mark.setPixmap(icon(result, color).pixmap(MARK_SIZE, MARK_SIZE))
        self._set_clickable(False)
        set_style_property(self, "result", result)

    def _reset(self) -> None:
        self._mark.clear()
        self._set_clickable(True)
        set_style_property(self, "result", "")

    def _set_clickable(self, clickable: bool) -> None:
        # a disabled button would turn the flags gray, so only the mouse is ignored
        self.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents, not clickable)


def _load_flag(path: Path, pixel_ratio: float) -> QPixmap:
    flag = QPixmap(str(path)).scaled(
        FLAG_SIZE * pixel_ratio, Qt.AspectRatioMode.KeepAspectRatio,
        Qt.TransformationMode.SmoothTransformation)
    # a thin frame, so white flags are visible on a light card; Nepal has no corner there
    if flag.toImage().pixelColor(flag.width() - 1, 0).alpha() == 255:
        painter = QPainter(flag)
        painter.setPen(QColor(128, 128, 128, 160))
        painter.drawRect(0, 0, flag.width() - 1, flag.height() - 1)
        painter.end()
    flag.setDevicePixelRatio(pixel_ratio)
    return flag
