"""Where the game finds its own files and keeps the data of the user."""

import sys
from pathlib import Path

from platformdirs import user_data_path

from quintlas import __app_name__


def resources_dir() -> Path:
    # PyInstaller unpacks the resources next to the program and sets _MEIPASS
    if bundle_dir := getattr(sys, "_MEIPASS", None):
        return Path(bundle_dir) / "resources"
    return Path(__file__).resolve().parents[3] / "resources"


def user_dir() -> Path:
    r"""%LOCALAPPDATA%\Quintlas, on a Mac ~/Library/Application Support/Quintlas."""
    return user_data_path(__app_name__, appauthor=False)
