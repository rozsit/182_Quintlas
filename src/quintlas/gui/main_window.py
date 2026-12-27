"""Main window: the frame that will hold the menu, game and result screens."""

from PySide6.QtCore import QSize, Qt
from PySide6.QtWidgets import QLabel, QMainWindow, QWidget

from quintlas import __app_name__, __version__

DEFAULT_SIZE = QSize(1280, 720)
# scaled laptop displays often have less than 720 usable pixels in height
MINIMUM_SIZE = QSize(1024, 600)


class MainWindow(QMainWindow):
    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setWindowTitle(f"{__app_name__} {__version__}")
        self.setMinimumSize(MINIMUM_SIZE)
        # never open larger than the free area of the screen
        self.resize(DEFAULT_SIZE.boundedTo(self.screen().availableSize()))

        # placeholder until the main menu is ready
        title = QLabel(__app_name__, self)
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        font = title.font()
        font.setPointSize(36)
        title.setFont(font)
        self.setCentralWidget(title)
