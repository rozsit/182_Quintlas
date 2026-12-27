"""About window: author, version, license and the sources of the data."""

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QDialog, QLabel, QPushButton, QVBoxLayout, QWidget

from quintlas import __app_name__, __author__, __version__
from quintlas.data.repository import CountryRepository
from quintlas.gui.theme.colors import ThemeColors

_TEXT = """
<style>a {{ color: {accent}; }}</style>
<h2>{name} <small>{version}</small></h2>
<p>Created by <b>{author}</b> (<a href="https://github.com/rozsit">rozsit</a>)</p>
<p>A tribute to the geography quizzes of the Commodore 64.</p>
<p>Free software under the
<a href="https://www.gnu.org/licenses/gpl-3.0.html">GNU General Public License v3.0</a>.
It comes without any warranty.</p>
<h3>Data</h3>
<p>
Map: <a href="https://www.naturalearthdata.com">Natural Earth</a> (public domain),
borders adjusted to follow the United Nations<br>
Flags and capitals: <a href="https://github.com/lipis/flag-icons">flag-icons</a> (MIT)<br>
Population: <a href="https://data.worldbank.org/indicator/SP.POP.TOTL">World Bank</a>,
World Development Indicators, {year} (CC BY 4.0)<br>
Currencies: <a href="https://cldr.unicode.org">Unicode CLDR</a>
</p>
<h3>Software</h3>
<p>Python, Qt and PySide6 (LGPL-3.0), QtAwesome (MIT), platformdirs (MIT),
Material Design Icons (Apache 2.0)</p>
"""


class AboutDialog(QDialog):
    def __init__(self, countries: CountryRepository, colors: ThemeColors,
                 parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setWindowTitle(f"About {__app_name__}")
        self.text = QLabel(_TEXT.format(
            accent=colors.accent, name=__app_name__, version=__version__, author=__author__,
            year=max(country.population_year for country in countries)), self)
        self.text.setTextFormat(Qt.TextFormat.RichText)
        self.text.setWordWrap(True)
        self.text.setOpenExternalLinks(True)
        self.text.setFixedWidth(520)

        close = QPushButton("Close", self)
        close.setObjectName("PrimaryButton")
        close.clicked.connect(self.accept)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 12, 24, 20)
        layout.setSpacing(16)
        layout.addWidget(self.text)
        layout.addWidget(close)
