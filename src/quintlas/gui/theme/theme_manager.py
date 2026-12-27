"""Applies and switches the dark/light theme for the whole application."""

from PySide6.QtCore import QObject, Qt, Signal
from PySide6.QtGui import QColor, QPalette
from PySide6.QtWidgets import QApplication

from quintlas.gui.theme.colors import THEMES, ThemeColors
from quintlas.gui.theme.stylesheet import build_stylesheet


def build_palette(colors: ThemeColors) -> QPalette:
    """Palette for the parts QSS does not reach, such as native dialogs."""
    role = QPalette.ColorRole
    palette = QPalette()
    for color_role, value in (
        (role.Window, colors.background),
        (role.WindowText, colors.text),
        (role.Base, colors.surface),
        (role.AlternateBase, colors.surface_alt),
        (role.Text, colors.text),
        (role.Button, colors.surface_alt),
        (role.ButtonText, colors.text),
        (role.Highlight, colors.accent),
        (role.HighlightedText, colors.accent_text),
    ):
        palette.setColor(color_role, QColor(value))
    return palette


class ThemeManager(QObject):
    """Single place that knows the current theme."""

    theme_changed = Signal(object)  # ThemeColors

    def __init__(self, app: QApplication, theme: str = "dark") -> None:
        super().__init__(app)
        self._app = app
        self._theme = theme
        self.apply(theme)

    @property
    def theme(self) -> str:
        return self._theme

    @property
    def colors(self) -> ThemeColors:
        return THEMES[self._theme]

    def apply(self, theme: str) -> None:
        if theme not in THEMES:
            theme = "dark"
        self._theme = theme
        # the title bars of the windows follow this one
        scheme = Qt.ColorScheme.Dark if theme == "dark" else Qt.ColorScheme.Light
        self._app.styleHints().setColorScheme(scheme)
        self._app.setPalette(build_palette(self.colors))
        self._app.setStyleSheet(build_stylesheet(self.colors))
        self.theme_changed.emit(self.colors)

    def toggle(self) -> None:
        self.apply("light" if self._theme == "dark" else "dark")
