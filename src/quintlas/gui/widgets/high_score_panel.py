"""The ten best results of the chosen region."""

from datetime import datetime

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QComboBox, QGridLayout, QLabel, QVBoxLayout, QWidget

from quintlas.config.high_scores import HighScore, HighScoreStore
from quintlas.gui.texts import short_date

HEADERS = ("", "Player", "Score", "Perfect", "Reached", "Date")


class HighScorePanel(QWidget):
    def __init__(self, store: HighScoreStore, regions: list[str],
                 parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._store = store
        self.region_box = QComboBox(self)
        self.region_box.addItems(regions)
        self.region_box.currentTextChanged.connect(self.refresh)
        self._table: QWidget | None = None
        self._layout = QVBoxLayout(self)
        self._layout.setContentsMargins(0, 0, 0, 0)
        self._layout.setSpacing(12)
        self._layout.addWidget(self.region_box, alignment=Qt.AlignmentFlag.AlignLeft)
        self._layout.addStretch()

    def show_region(self, region: str) -> None:
        self.region_box.setCurrentText(region)
        self.refresh()

    def refresh(self) -> None:
        if self._table is not None:
            self._layout.removeWidget(self._table)
            self._table.hide()
            self._table.deleteLater()
        self._table = self._make_table(self._store.best(self.region_box.currentText()))
        self._layout.insertWidget(1, self._table)

    def _make_table(self, entries: list[HighScore]) -> QWidget:
        table = QWidget(self)
        grid = QGridLayout(table)
        grid.setContentsMargins(4, 0, 4, 0)
        grid.setHorizontalSpacing(18)
        grid.setVerticalSpacing(8)
        grid.setColumnStretch(1, 1)
        if not entries:
            grid.addWidget(self._label("No results yet. Be the first!", "Muted"), 0, 0, 1, 6)
            return table

        for column, header in enumerate(HEADERS):
            self._add(grid, 0, column, header, "Muted")
        for row, entry in enumerate(entries, start=1):
            reached = "completed" if entry.completed else f"{entry.reached} / {entry.total}"
            values = (f"{row}.", entry.player, f"{entry.score:,}", str(entry.perfect), reached,
                      short_date(datetime.fromisoformat(entry.date)))
            for column, value in enumerate(values):
                self._add(grid, row, column, value, "RowTitle" if column in (1, 2) else "")
        return table

    def _add(self, grid: QGridLayout, row: int, column: int, text: str, style: str) -> None:
        # texts to the left, numbers to the right
        side = Qt.AlignmentFlag.AlignLeft if column in (1, 5) else Qt.AlignmentFlag.AlignRight
        grid.addWidget(self._label(text, style), row, column, side)

    def _label(self, text: str, style: str) -> QLabel:
        label = QLabel(text, self)
        label.setObjectName(style)
        return label
