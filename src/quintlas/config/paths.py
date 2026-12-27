"""Where the game finds its own files."""

import sys
from pathlib import Path


def resources_dir() -> Path:
    # PyInstaller unpacks the resources next to the program and sets _MEIPASS
    if bundle_dir := getattr(sys, "_MEIPASS", None):
        return Path(bundle_dir) / "resources"
    return Path(__file__).resolve().parents[3] / "resources"
