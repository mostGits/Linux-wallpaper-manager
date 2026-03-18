from __future__ import annotations

import sys
import gi
gi.require_version("Gtk", "4.0")
gi.require_version("Adw", "1")
gi.require_version("Gdk", "4.0")

from gi.repository import Adw, Gtk, Gdk

from app.window import MainWindow
from app.services.config_service import ConfigService
from app.services.wallpaper_service import WallpaperService


class WallpaperApp(Adw.Application):
    def __init__(self) -> None:
        super().__init__(application_id="com.mustapha.wallpapermanager")

    def do_activate(self) -> None:
        self._load_css()
        self._enable_dark_mode()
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

    def _load_css(self) -> None:
        css_provider = Gtk.CssProvider()
        css_provider.load_from_path("app/style.css")

        display = Gdk.Display.get_default()
        if display is not None:
            Gtk.StyleContext.add_provider_for_display(
                display,
                css_provider,
                Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION,
            )

    def _enable_dark_mode(self) -> None:
        style_manager = Adw.StyleManager.get_default()
        style_manager.set_color_scheme(Adw.ColorScheme.FORCE_DARK)


def restore_wallpaper_only() -> None:
    config_service = ConfigService()
    wallpaper_service = WallpaperService()

    selected_wallpaper = config_service.get_selected_wallpaper()
    if selected_wallpaper:
        wallpaper_service.apply_wallpaper(selected_wallpaper)


def main() -> None:
    if "--restore" in sys.argv:
        restore_wallpaper_only()
        return

    app = WallpaperApp()
    app.run(None)


if __name__ == "__main__":
    main()