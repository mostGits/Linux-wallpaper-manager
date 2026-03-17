from __future__ import annotations

import gi
gi.require_version("Gtk", "4.0")
gi.require_version("Adw", "1")

from gi.repository import Adw

from app.window import MainWindow
from app.services.config_service import ConfigService
from app.services.wallpaper_service import WallpaperService


class WallpaperApp(Adw.Application):
    def __init__(self) -> None:
        super().__init__(application_id="com.mustapha.wallpapermanager")

    def do_activate(self) -> None:
        self._restore_last_wallpaper()

        window = self.props.active_window
        if window is None:
            window = MainWindow(self)

        window.present()

    def _restore_last_wallpaper(self) -> None:
        config_service = ConfigService()
        wallpaper_service = WallpaperService()

        selected_wallpaper = config_service.get_selected_wallpaper()
        if selected_wallpaper:
            wallpaper_service.apply_wallpaper(selected_wallpaper)


def main() -> None:
    app = WallpaperApp()
    app.run(None)


if __name__ == "__main__":
    main()