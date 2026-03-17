from __future__ import annotations

import gi
gi.require_version("Gtk", "4.0")
gi.require_version("Adw", "1")

from gi.repository import Gtk, Adw

from app.views.gallery import GalleryView


class MainWindow(Adw.ApplicationWindow):
    def __init__(self, app: Adw.Application) -> None:
        super().__init__(application=app)

        self.set_title("Wallpaper Manager")
        self.set_default_size(960, 640)

        self.toolbar_view = Adw.ToolbarView()

        self.header_bar = Adw.HeaderBar()
        self.toolbar_view.add_top_bar(self.header_bar)

        self.title_widget = Adw.WindowTitle()
        self.title_widget.set_title("Wallpaper Manager")
        self.title_widget.set_subtitle("Choose a wallpaper for Sway")
        self.header_bar.set_title_widget(self.title_widget)

        self.gallery_view = GalleryView()
        self.toolbar_view.set_content(self.gallery_view)

        self.set_content(self.toolbar_view)