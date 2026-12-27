"""Qt stylesheet (QSS) template filled with theme colors."""

from dataclasses import asdict
from string import Template

from quintlas.gui.theme.colors import ThemeColors

_TEMPLATE = Template(
    """
QWidget { background-color: $background; color: $text; font-size: 10pt; }
QLabel { background: transparent; }
QLabel#Muted { color: $text_muted; }
QLabel#Score { font-size: 14pt; font-weight: 600; }
QLabel#Question { font-size: 14pt; font-weight: 600; }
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
    return _TEMPLATE.substitute(asdict(colors))
