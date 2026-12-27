"""Small helpers for styled widgets."""

from PySide6.QtWidgets import QWidget


def set_style_property(widget: QWidget, name: str, value: str) -> None:
    """Set a property used in the stylesheet and redraw the widget with it."""
    widget.setProperty(name, value)
    for item in (widget, *widget.findChildren(QWidget)):
        item.style().unpolish(item)
        item.style().polish(item)
