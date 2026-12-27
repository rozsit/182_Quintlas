"""Make the PNG and the Windows icon from the SVG drawings.

Run from the project root, inside the activated 'quintlas' environment:
    python scripts/build_icon.py
"""

import io
from pathlib import Path

from PIL import Image
from PySide6.QtCore import QBuffer, QIODevice, Qt
from PySide6.QtGui import QImage, QPainter
from PySide6.QtSvg import QSvgRenderer

ICONS_DIR = Path(__file__).resolve().parents[1] / "resources" / "icons"
SMALL_SIZES = (16, 20, 24, 32)
LARGE_SIZES = (40, 48, 64, 128, 256)


def render(svg_name: str, size: int) -> Image.Image:
    image = QImage(size, size, QImage.Format.Format_ARGB32)
    image.fill(Qt.GlobalColor.transparent)
    painter = QPainter(image)
    painter.setRenderHint(QPainter.RenderHint.Antialiasing)
    QSvgRenderer(str(ICONS_DIR / svg_name)).render(painter)
    painter.end()
    buffer = QBuffer()
    buffer.open(QIODevice.OpenModeFlag.WriteOnly)
    image.save(buffer, "PNG")
    return Image.open(io.BytesIO(bytes(buffer.data())))


def main() -> None:
    render("quintlas.svg", 512).save(ICONS_DIR / "quintlas.png")
    images = [render("quintlas_small.svg", size) for size in SMALL_SIZES]
    images += [render("quintlas.svg", size) for size in LARGE_SIZES]
    # the biggest image comes first, Pillow refuses to add a bigger one later
    images.reverse()
    images[0].save(ICONS_DIR / "quintlas.ico", sizes=[image.size for image in images],
                   append_images=images[1:])
    print(f"quintlas.png and quintlas.ico are ready in {ICONS_DIR}")


if __name__ == "__main__":
    main()
