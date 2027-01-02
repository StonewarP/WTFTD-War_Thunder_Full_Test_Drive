"""Where WTFTD reads and writes its files.

From the source tree everything lives next to the code (web/, data/, user/, .cache/).
In the packaged app (WTFTD.exe on Windows, WTFTD.app on macOS, the WTFTD file on Linux, PyInstaller) the program
files are read-only, so the writable folders go to %LOCALAPPDATA%\\WTFTD (Windows), ~/Library/Application Support/WTFTD
(macOS) or $XDG_DATA_HOME/WTFTD, ~/.local/share/WTFTD by default (Linux), and the game data shipped in the app is copied
there on first run (and when a newer app brings newer data).
"""
from __future__ import annotations

import json
import os
import shutil
import sys
from pathlib import Path

FROZEN = bool(getattr(sys, "frozen", False))
BUNDLE = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parent.parent))  # read-only app files


def _app_home() -> Path:
    if sys.platform == "darwin":
        return Path.home() / "Library" / "Application Support" / "WTFTD"
    if sys.platform == "win32":
        return Path(os.environ.get("LOCALAPPDATA") or Path.home()) / "WTFTD"
    xdg = os.environ.get("XDG_DATA_HOME", "")
    return (Path(xdg) if os.path.isabs(xdg) else Path.home() / ".local" / "share") / "WTFTD"  # XDG rule: a relative one is ignored


HOME = _app_home() if FROZEN else BUNDLE  # writable

WEB = BUNDLE / "web"
CLASSIC = BUNDLE / "web-classic"  # the interface before the redesign: only the files that differ from web/
DATA = HOME / "data"
USER = HOME / "user"
CACHE = HOME / ".cache"
HOME.mkdir(parents=True, exist_ok=True)


def system_libraries() -> None:
    """Packaged app on Linux, first thing: PyInstaller's LD_LIBRARY_PATH goes back to what it was. It puts the app's own
    libraries first, and every program started from here (xdg-open, the browser, systemd-run, the game) would load those
    instead of its system's, and fail on a more recent one. This process keeps them: it read the variable as it started."""
    if not FROZEN or not sys.platform.startswith("linux"):
        return
    before = os.environ.get("LD_LIBRARY_PATH_ORIG")  # kept by PyInstaller when there was one
    if before is None:
        os.environ.pop("LD_LIBRARY_PATH", None)
    else:
        os.environ["LD_LIBRARY_PATH"] = before


def own_env() -> dict | None:
    """The environment of a child that is this same app, run in the files this one unpacked: PyInstaller doesn't set its
    LD_LIBRARY_PATH again. None where system_libraries changes nothing: inherited as it is."""
    if not FROZEN or not sys.platform.startswith("linux"):
        return None
    before = os.environ.get("LD_LIBRARY_PATH")
    return {**os.environ, "LD_LIBRARY_PATH": f"{BUNDLE}:{before}" if before else str(BUNDLE)}


def _built(data_dir: Path) -> int:
    try:
        return int(json.loads((data_dir / "meta.json").read_text(encoding="utf-8")).get("built", 0))
    except (OSError, ValueError, TypeError):
        return -1


def prepare():
    """Packaged app: installs the bundled game data into the writable folder when it is newer."""
    if not FROZEN:
        return
    HOME.mkdir(parents=True, exist_ok=True)
    src = BUNDLE / "data"
    if src.is_dir() and _built(DATA) < _built(src):
        shutil.copytree(src, DATA, dirs_exist_ok=True)
