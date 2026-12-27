"""Qt stylesheet (QSS) template filled with theme colors."""

from dataclasses import asdict
from string import Template

from quintlas.config.paths import resources_dir
from quintlas.gui.theme.colors import ThemeColors

_TEMPLATE = Template(
    """
QWidget { background-color: $background; color: $text; font-size: 10pt; }
QLabel { background: transparent; }
QLabel#Muted { color: $text_muted; }
QLabel#Score { font-size: 14pt; font-weight: 600; }
QLabel#Question { font-size: 14pt; font-weight: 600; }
QLabel#AppTitle { font-size: 44pt; font-weight: 700; }
QLabel#PanelTitle { font-size: 26pt; font-weight: 600; }
QLabel#PanelText { font-size: 12pt; color: $text_muted; }

QLabel#Feedback { font-size: 11pt; }
QLabel#Feedback[result="right"] { color: $success; }
QLabel#Feedback[result="wrong"] { color: $error; }

QPushButton, QToolButton {
    background-color: $surface_alt;
    border: 1px solid $border;
    border-radius: 8px;
    padding: 6px 14px;
}
QToolButton { padding: 6px; }
QPushButton:hover, QToolButton:hover { border-color: $accent; }
QPushButton:pressed, QToolButton:pressed { background-color: $border; }

QPushButton#PrimaryButton {
    background-color: $accent;
    color: $accent_text;
    border: none;
    font-size: 11pt;
    font-weight: 600;
    padding: 9px 28px;
}
QPushButton#PrimaryButton:hover { background-color: $accent_hover; }

QPushButton#PrimaryButton:disabled { background-color: $border; color: $text_muted; }
QPushButton#SecondaryButton { font-size: 11pt; padding: 8px 24px; }

QPushButton#MenuButton {
    font-size: 13pt;
    font-weight: 600;
    text-align: left;
    padding: 11px 20px;
    border-radius: 10px;
}
QPushButton#MenuButton:checked { background-color: $selection; border-color: $accent; }
QPushButton#MenuButton:disabled { color: $text_muted; background-color: $background; }
QPushButton#RowCard {
    background-color: $surface;
    border: 1px solid $border;
    border-radius: 10px;
}
QPushButton#RowCard:hover { background-color: $surface_alt; border-color: $accent; }
QLabel#RowTitle { font-size: 11pt; font-weight: 600; }
QPushButton#RegionButton {
    font-size: 11pt;
    background-color: $surface;
    border: 2px solid $border;
    border-radius: 10px;
    padding: 10px 16px;
}
QPushButton#RegionButton:hover { border-color: $accent; }
QPushButton#RegionButton:checked { background-color: $selection; border-color: $accent; }

QComboBox {
    background-color: $surface;
    border: 1px solid $border;
    border-radius: 8px;
    padding: 6px 12px;
    font-size: 11pt;
}
QComboBox:focus { border-color: $accent; }
QComboBox::drop-down { border: none; width: 30px; }
QComboBox::down-arrow { image: url("$ui_dir/chevron.svg"); width: 18px; height: 18px; }
QComboBox QLineEdit { background: transparent; border: none; font-size: 11pt; }
QComboBox QAbstractItemView {
    background-color: $surface;
    border: 1px solid $border;
    selection-background-color: $selection;
    selection-color: $text;
    outline: 0;
}
QCheckBox { spacing: 8px; background: transparent; }
QCheckBox::indicator {
    width: 18px;
    height: 18px;
    background-color: $surface;
    border: 1px solid $text_muted;
    border-radius: 5px;
}
QCheckBox::indicator:hover { border-color: $accent; }
QCheckBox::indicator:checked {
    background-color: $accent;
    border-color: $accent;
    image: url("$ui_dir/check.svg");
}

QPushButton#AnswerCard {
    background-color: $surface;
    border: 2px solid $border;
    border-radius: 12px;
    padding: 0;
}
QPushButton#AnswerCard:hover { background-color: $surface_alt; border-color: $accent; }
QPushButton#AnswerCard[result="right"] { border-color: $success; }
QPushButton#AnswerCard[result="wrong"] { border-color: $error; }
QPushButton#AnswerCard[result="other"] { border-color: $border; background-color: $background; }
QPushButton#AnswerCard QLabel#CardText { font-size: 14pt; font-weight: 600; }
QPushButton#AnswerCard[result="right"] QLabel#CardText { color: $success; }
QPushButton#AnswerCard[result="wrong"] QLabel#CardText { color: $error; }
QPushButton#AnswerCard[result="other"] QLabel#CardText { color: $text_muted; }

QToolTip {
    background-color: $surface_alt;
    color: $text;
    border: 1px solid $border;
    padding: 4px;
}
"""
)


def build_stylesheet(colors: ThemeColors) -> str:
    """substitute() raises KeyError if a placeholder has no color."""
    # QSS wants forward slashes on Windows, too
    ui_dir = (resources_dir() / "ui").as_posix()
    return _TEMPLATE.substitute(asdict(colors), ui_dir=ui_dir)
