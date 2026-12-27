"""Settings window; every change is visible at once."""

from PySide6.QtCore import Signal
from PySide6.QtWidgets import (
    QCheckBox, QComboBox, QDialog, QFormLayout, QPushButton, QVBoxLayout, QWidget,
)

from quintlas.config.settings import Settings

THEME_NAMES = {"dark": "Dark", "light": "Light"}


class SettingsDialog(QDialog):
    theme_selected = Signal(str)
    sound_toggled = Signal(bool)
    full_screen_toggled = Signal(bool)

    def __init__(self, settings: Settings, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setWindowTitle("Settings")
        self.setMinimumWidth(360)

        self.theme_box = QComboBox(self)
        for theme, name in THEME_NAMES.items():
            self.theme_box.addItem(name, theme)
        self.theme_box.setCurrentIndex(self.theme_box.findData(settings.theme))
        self.theme_box.currentIndexChanged.connect(
            lambda: self.theme_selected.emit(self.theme_box.currentData()))

        self.sound_box = QCheckBox("Sound effects", self)
        self.sound_box.setChecked(settings.sound)
        self.sound_box.toggled.connect(self.sound_toggled)

        self.full_screen_box = QCheckBox("Full screen", self)
        self.full_screen_box.setChecked(settings.full_screen)
        self.full_screen_box.toggled.connect(self.full_screen_toggled)

        close = QPushButton("Close", self)
        close.setObjectName("PrimaryButton")
        close.clicked.connect(self.accept)

        form = QFormLayout()
        form.setSpacing(14)
        form.addRow("Theme", self.theme_box)
        form.addRow("Sound", self.sound_box)
        form.addRow("Window", self.full_screen_box)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 20, 24, 20)
        layout.setSpacing(20)
        layout.addLayout(form)
        layout.addWidget(close)
