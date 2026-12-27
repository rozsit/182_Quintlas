"""Renders the SVG flags to PNG files."""

from pathlib import Path

from PySide6.QtCore import QSize, Qt
from PySide6.QtGui import QImage, QPainter
from PySide6.QtSvg import QSvgRenderer

FLAG_SIZE = QSize(640, 480)


def render_flag(svg: bytes, target: Path) -> None:
    renderer = QSvgRenderer(svg)
    if not renderer.isValid():
        raise ValueError(f"Invalid SVG for {target.name}")
    image = QImage(FLAG_SIZE, QImage.Format.Format_ARGB32)
    # Nepal is not a rectangle, its background must stay transparent
    image.fill(Qt.GlobalColor.transparent)
    painter = QPainter(image)
    painter.setRenderHint(QPainter.RenderHint.Antialiasing)
    renderer.render(painter)
    painter.end()
    if not image.save(str(target)):
        raise OSError(f"Could not write {target}")
