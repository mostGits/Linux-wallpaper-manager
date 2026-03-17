from __future__ import annotations

import subprocess
from pathlib import Path


SUPPORTED_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp", ".bmp"}


class WallpaperService:
    def list_wallpapers(self, folder: str | Path) -> list[Path]:
        folder_path = Path(folder).expanduser()

        if not folder_path.exists() or not folder_path.is_dir():
            return []

        wallpapers = [
            file_path
            for file_path in folder_path.iterdir()
            if file_path.is_file() and file_path.suffix.lower() in SUPPORTED_EXTENSIONS
        ]

        return sorted(wallpapers, key=lambda path: path.name.lower())

    def apply_wallpaper(self, image_path: str | Path, mode: str = "fill") -> bool:
        file_path = Path(image_path).expanduser().resolve()

        if not file_path.exists():
            return False

        command = [
            "swaymsg",
            "output",
            "*",
            "bg",
            str(file_path),
            mode,
        ]

        try:
            result = subprocess.run(
                command,
                check=True,
                capture_output=True,
                text=True,
            )
            return result.returncode == 0
        except FileNotFoundError:
            return False
        except subprocess.CalledProcessError:
            return False