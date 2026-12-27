"""Main menu."""

from PySide6.QtCore import QSize, Qt, Signal
from PySide6.QtWidgets import QLabel, QPushButton, QVBoxLayout, QWidget

from quintlas import __app_name__
from quintlas.gui.icons import icon
from quintlas.gui.theme.colors import ThemeColors

BUTTON_WIDTH = 420


class MenuScreen(QWidget):
    continue_clicked = Signal()
    new_game_clicked = Signal()
    settings_clicked = Signal()
    about_clicked = Signal()
    quit_clicked = Signal()

    def __init__(self, colors: ThemeColors, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        title = QLabel(__app_name__, self)
        title.setObjectName("AppTitle")
        subtitle = QLabel("The world in five questions", self)
        subtitle.setObjectName("PanelText")

        self.buttons = {
            "continue": self._make_button("Continue", self.continue_clicked),
            "new_game": self._make_button("New game", self.new_game_clicked),
            "settings": self._make_button("Settings", self.settings_clicked),
            "about": self._make_button("About", self.about_clicked),
            "quit": self._make_button("Quit", self.quit_clicked),
        }

        center = Qt.AlignmentFlag.AlignHCenter
        layout = QVBoxLayout(self)
        layout.setSpacing(12)
        layout.addStretch(2)
        layout.addWidget(title, alignment=center)
        layout.addWidget(subtitle, alignment=center)
        layout.addSpacing(24)
        for button in self.buttons.values():
            layout.addWidget(button, alignment=center)
        layout.addStretch(3)
        self.set_colors(colors)
        self.set_continue_text(None)

    def set_continue_text(self, text: str | None) -> None:
        """Describe the game that can be continued; None hides the button."""
        button = self.buttons["continue"]
        button.setVisible(text is not None)
        button.setText(f"Continue:  {text}" if text else "Continue")

    def set_colors(self, colors: ThemeColors) -> None:
        for name, button in self.buttons.items():
            button.setIcon(icon(name, colors.text))

    def _make_button(self, text: str, signal: Signal) -> QPushButton:
        button = QPushButton(text, self)
        button.setObjectName("MenuButton")
        button.setFixedWidth(BUTTON_WIDTH)
        button.setIconSize(QSize(22, 22))
        button.setCursor(Qt.CursorShape.PointingHandCursor)
        button.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        button.clicked.connect(signal)
        return button
