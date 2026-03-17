from __future__ import annotations

import json
from pathlib import Path


APP_NAME = "wallpaper-manager"

CONFIG_DIR = Path.home() / ".config" / APP_NAME
CONFIG_FILE = CONFIG_DIR / "config.json"

DEFAULT_CONFIG = {
    "wallpaper_dir": str(Path.home() / "Pictures"),
    "selected_wallpaper": None,
}


class ConfigService:
    def __init__(self) -> None:
        self._ensure_config_dir()

    def _ensure_config_dir(self) -> None:
        CONFIG_DIR.mkdir(parents=True, exist_ok=True)

    def load(self) -> dict:
        if not CONFIG_FILE.exists():
            self.save(DEFAULT_CONFIG)
            return DEFAULT_CONFIG.copy()

        try:
            with CONFIG_FILE.open("r", encoding="utf-8") as file:
                data = json.load(file)
        except (json.JSONDecodeError, OSError):
            self.save(DEFAULT_CONFIG)
            return DEFAULT_CONFIG.copy()

        config = DEFAULT_CONFIG.copy()
        config.update(data)
        return config

    def save(self, config: dict) -> None:
        self._ensure_config_dir()
        with CONFIG_FILE.open("w", encoding="utf-8") as file:
            json.dump(config, file, indent=4)

    def get_wallpaper_dir(self) -> Path:
        config = self.load()
        return Path(config["wallpaper_dir"]).expanduser()

    def set_wallpaper_dir(self, folder: str) -> None:
        config = self.load()

        if config["wallpaper_dir"] != folder:
            config["wallpaper_dir"] = folder
            config["selected_wallpaper"] = None

        self.save(config)
    def get_selected_wallpaper(self) -> str | None:
        config = self.load()
        return config.get("selected_wallpaper")

    def set_selected_wallpaper(self, wallpaper_path: str) -> None:
        config = self.load()
        config["selected_wallpaper"] = wallpaper_path
        self.save(config)