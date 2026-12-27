"""File helper shared by the settings and the saved games."""

from pathlib import Path


def write_text_safely(path: Path, text: str) -> None:
    """Write to a temporary file first, so a crash cannot leave a half-written one."""
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(path.name + ".tmp")
    temporary.write_text(text, encoding="utf-8")
    temporary.replace(path)
