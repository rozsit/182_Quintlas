"""Choosing the player and the region before a new game."""

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (
    QButtonGroup, QComboBox, QGridLayout, QHBoxLayout, QLabel, QPushButton, QVBoxLayout, QWidget,
)

from quintlas.config.settings import Settings
from quintlas.core.session import WORLD
from quintlas.data.repository import CountryRepository

MAX_NAME_LENGTH = 20
COLUMNS = 3


class NewGameScreen(QWidget):
    start_requested = Signal(str, str)  # player, region
    back_clicked = Signal()

    def __init__(self, countries: CountryRepository, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        title = QLabel("New game", self)
        title.setObjectName("PanelTitle")

        # earlier names can be picked from the list, a new one can be typed
        self.name_box = QComboBox(self)
        self.name_box.setEditable(True)
        self.name_box.setInsertPolicy(QComboBox.InsertPolicy.NoInsert)
        self.name_box.setFixedWidth(320)
        self.name_box.lineEdit().setMaxLength(MAX_NAME_LENGTH)
        self.name_box.lineEdit().setPlaceholderText("Your name")
        self.name_box.editTextChanged.connect(self._update_start_button)

        self.region_buttons = self._create_region_buttons(countries)
        self.start_button = self._make_button("Start", "PrimaryButton")
        self.start_button.clicked.connect(self._on_start)
        self.back_button = self._make_button("Back", "SecondaryButton")
        self.back_button.clicked.connect(self.back_clicked)
        self._create_layout(title)

    def prepare(self, settings: Settings) -> None:
        """Offer the last player and the last region again."""
        self.name_box.clear()
        self.name_box.addItems(settings.players)
        self.name_box.setCurrentText(settings.players[0] if settings.players else "")
        self.region_buttons.get(settings.region, self.region_buttons[WORLD]).setChecked(True)
        self._update_start_button()
        if not settings.players:
            self.name_box.setFocus()

    @property
    def player(self) -> str:
        return " ".join(self.name_box.currentText().split())

    @property
    def region(self) -> str:
        return next(name for name, button in self.region_buttons.items() if button.isChecked())

    def _on_start(self) -> None:
        self.start_requested.emit(self.player, self.region)

    def _update_start_button(self) -> None:
        self.start_button.setEnabled(bool(self.player))
        self.start_button.setToolTip("" if self.player else "Please enter your name first")

    def _create_region_buttons(self, countries: CountryRepository) -> dict[str, QPushButton]:
        counts = {WORLD: len(countries)}
        counts |= {name: len(countries.in_continent(name)) for name in countries.continents()}
        group = QButtonGroup(self)  # only one can be chosen
        buttons = {}
        for name, count in counts.items():
            button = self._make_button(f"{name}\n{count} countries", "RegionButton")
            button.setCheckable(True)
            group.addButton(button)
            buttons[name] = button
        return buttons

    def _make_button(self, text: str, style: str) -> QPushButton:
        button = QPushButton(text, self)
        button.setObjectName(style)
        button.setCursor(Qt.CursorShape.PointingHandCursor)
        button.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        return button

    def _create_layout(self, title: QLabel) -> None:
        center = Qt.AlignmentFlag.AlignHCenter
        world, *continents = self.region_buttons.values()
        grid = QGridLayout()
        grid.setSpacing(12)
        grid.addWidget(world, 0, 0, 1, COLUMNS)
        for index, button in enumerate(continents):
            grid.addWidget(button, 1 + index // COLUMNS, index % COLUMNS)
            button.setMinimumWidth(200)

        actions = QHBoxLayout()
        actions.setSpacing(12)
        actions.addStretch()
        actions.addWidget(self.back_button)
        actions.addWidget(self.start_button)
        actions.addStretch()

        layout = QVBoxLayout(self)
        layout.setSpacing(10)
        layout.addStretch()
        layout.addWidget(title, alignment=center)
        layout.addSpacing(6)
        layout.addWidget(QLabel("Who is playing?", self), alignment=center)
        layout.addWidget(self.name_box, alignment=center)
        layout.addSpacing(10)
        layout.addWidget(QLabel("Which part of the world?", self), alignment=center)
        centered = QHBoxLayout()
        centered.addStretch()
        centered.addLayout(grid)
        centered.addStretch()
        layout.addLayout(centered)
        layout.addSpacing(14)
        layout.addLayout(actions)
        layout.addStretch()
