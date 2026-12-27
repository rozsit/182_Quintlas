"""Quintlas - entry point."""

import sys
from pathlib import Path

# make the src folder importable
SRC_DIR = Path(__file__).resolve().parent / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from quintlas.app import run  # noqa: E402

if __name__ == "__main__":
    sys.exit(run())
