"""Build Quintlas: the program with PyInstaller, then the Windows installer.

Result: dist/Quintlas/Quintlas.exe  and  dist/installer/Quintlas-<version>-setup.exe

Run from the project root, inside the activated 'quintlas' environment:
    python packaging/build.py                 # program and installer
    python packaging/build.py --app-only      # skip the installer
"""

import argparse
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

import PyInstaller.__main__

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from quintlas import __app_name__, __version__  # noqa: E402

DIST = ROOT / "dist"
SPEC = ROOT / "packaging" / "quintlas.spec"
ISS = ROOT / "packaging" / "quintlas.iss"
ISCC_CANDIDATES = (
    r"%ProgramFiles(x86)%\Inno Setup 6\ISCC.exe",
    r"%ProgramFiles%\Inno Setup 6\ISCC.exe",
    r"%LOCALAPPDATA%\Programs\Inno Setup 6\ISCC.exe",
)


def step(title: str) -> None:
    print(f"\n=== {title} ===", flush=True)


def build_app() -> Path:
    step(f"PyInstaller: {__app_name__} {__version__}")
    PyInstaller.__main__.run([
        str(SPEC), "--noconfirm", "--clean", "--log-level", "WARN",
        "--distpath", str(DIST), "--workpath", str(ROOT / "build"),
    ])
    suffix = ".exe" if sys.platform == "win32" else ""
    return DIST / __app_name__ / f"{__app_name__}{suffix}"


def check_app(program: Path) -> None:
    """Start the finished program once; it loads everything and closes itself."""
    step("Checking the built program")
    result = subprocess.run([str(program), "--check"], timeout=120)
    if result.returncode != 0:
        sys.exit("The built program does not start, see the messages above")
    size = sum(file.stat().st_size for file in program.parent.rglob("*") if file.is_file())
    print(f"It starts. Size: {size / 1024**2:.0f} MB")


def find_iscc() -> Path | None:
    if found := shutil.which("iscc"):
        return Path(found)
    candidates = (Path(os.path.expandvars(path)) for path in ISCC_CANDIDATES)
    return next((path for path in candidates if path.is_file()), None)


def build_installer() -> None:
    step("Inno Setup installer")
    iscc = find_iscc()
    if iscc is None:
        sys.exit("Inno Setup 6 not found - install it from https://jrsoftware.org/isdl.php")
    subprocess.run([str(iscc), "/Qp", f"/DAppVersion={__version__}", str(ISS)], check=True)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--app-only", action="store_true", help="skip the installer")
    args = parser.parse_args()

    started = time.perf_counter()
    check_app(build_app())
    if args.app_only or sys.platform != "win32":
        print("The installer was skipped")
    else:
        build_installer()
    print(f"\nDone in {time.perf_counter() - started:.0f} s - results in {DIST}")


if __name__ == "__main__":
    main()
