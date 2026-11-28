"""Locate Steam libraries using the Steam client's library list."""

import os
import re
import sys
from pathlib import Path


def steam_libraries():
    home = Path.home()
    if sys.platform == "win32":
        import winreg
        roots = []
        try:
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Software\Valve\Steam") as key:
                roots.append(Path(winreg.QueryValueEx(key, "SteamPath")[0]))
        except OSError:
            pass
        if os.environ.get("ProgramFiles(x86)"):
            roots.append(Path(os.environ["ProgramFiles(x86)"]) / "Steam")
    elif sys.platform == "darwin":
        roots = [home / "Library/Application Support/Steam"]
    else:
        roots = [home / ".steam/steam", home / ".local/share/Steam",
                 home / ".var/app/com.valvesoftware.Steam/.local/share/Steam"]

    libraries = []
    for root in roots:
        apps = root / "steamapps"
        libraries.append(apps)
        manifest = apps / "libraryfolders.vdf"
        if manifest.is_file():
            for path in re.findall(r'^\s*"path"\s+"([^"]+)"', manifest.read_text(encoding="utf-8-sig"), re.M):
                libraries.append(Path(path.replace("\\\\", "\\")) / "steamapps")
    return list(dict.fromkeys(library for library in libraries if library.is_dir()))
