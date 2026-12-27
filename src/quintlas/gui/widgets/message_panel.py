"""Full-size panel with a title, a text and one button (pause, end of game)."""

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import QLabel, QPushButton, QVBoxLayout, QWidget


class MessagePanel(QWidget):
    button_clicked = Signal()

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._title = QLabel(self)
        self._title.setObjectName("PanelTitle")
        self._text = QLabel(self)
        self._text.setObjectName("PanelText")
        self._button = QPushButton(self)
        self._button.setObjectName("PrimaryButton")
        self._button.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self._button.clicked.connect(self.button_clicked)

        center = Qt.AlignmentFlag.AlignHCenter
        layout = QVBoxLayout(self)
        layout.setSpacing(16)
        layout.addStretch()
        for widget in (self._title, self._text, self._button):
            layout.addWidget(widget, alignment=center)
        layout.addStretch()
        for label in (self._title, self._text):
            label.setAlignment(center)

    def show_message(self, title: str, text: str, button: str) -> None:
        self._title.setText(title)
        self._text.setText(text)
        self._button.setText(button)
