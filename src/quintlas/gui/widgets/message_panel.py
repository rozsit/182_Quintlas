"""Full-size panel with a title, a text and some buttons (pause, end of game)."""

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import QHBoxLayout, QLabel, QPushButton, QVBoxLayout, QWidget


class MessagePanel(QWidget):
    button_clicked = Signal(str)  # text of the button

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._title = QLabel(self)
        self._title.setObjectName("PanelTitle")
        self._text = QLabel(self)
        self._text.setObjectName("PanelText")
        self._button_row = QHBoxLayout()
        self._button_row.setSpacing(12)
        self.buttons: dict[str, QPushButton] = {}

        center = Qt.AlignmentFlag.AlignHCenter
        layout = QVBoxLayout(self)
        layout.setSpacing(16)
        layout.addStretch()
        for label in (self._title, self._text):
            label.setAlignment(center)
            layout.addWidget(label, alignment=center)
        layout.addSpacing(8)
        layout.addLayout(self._button_row)
        layout.addStretch()
        self._button_row.setAlignment(center)

    def show_message(self, title: str, text: str, buttons: tuple[str, ...]) -> None:
        """The first button is the highlighted one."""
        self._title.setText(title)
        self._text.setText(text)
        for old in self.buttons.values():
            self._button_row.removeWidget(old)
            old.deleteLater()
        self.buttons = {}
        for name in buttons:
            button = QPushButton(name, self)
            button.setObjectName("SecondaryButton" if self.buttons else "PrimaryButton")
            button.setFocusPolicy(Qt.FocusPolicy.NoFocus)
            button.clicked.connect(lambda checked=False, text=name: self.button_clicked.emit(text))
            self._button_row.addWidget(button)
            self.buttons[name] = button
