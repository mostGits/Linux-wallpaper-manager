from __future__ import annotations

import gi
gi.require_version("Gtk", "4.0")
gi.require_version("Adw", "1")

from gi.repository import Gtk, Adw

from app.services.config_service import ConfigService
from app.services.wallpaper_service import WallpaperService


class GalleryView(Gtk.ScrolledWindow):
    def __init__(self) -> None:
        super().__init__()

        self.set_vexpand(True)
        self.set_hexpand(True)

        self.config_service = ConfigService()
        self.wallpaper_service = WallpaperService()

        self.flow_box = Gtk.FlowBox()
        self.flow_box.set_selection_mode(Gtk.SelectionMode.NONE)
        self.flow_box.set_max_children_per_line(4)
        self.flow_box.set_row_spacing(12)
        self.flow_box.set_column_spacing(12)
        self.flow_box.set_margin_top(16)
        self.flow_box.set_margin_bottom(16)
        self.flow_box.set_margin_start(16)
        self.flow_box.set_margin_end(16)

        self.set_child(self.flow_box)

        self.load_wallpapers()

    def load_wallpapers(self) -> None:
        self._clear_flow_box()

        wallpaper_dir = self.config_service.get_wallpaper_dir()
        wallpapers = self.wallpaper_service.list_wallpapers(wallpaper_dir)
        selected_wallpaper = self.config_service.get_selected_wallpaper()

        if not wallpapers:
            empty_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=12)
            empty_box.set_valign(Gtk.Align.CENTER)
            empty_box.set_halign(Gtk.Align.CENTER)

            title = Gtk.Label(label="No wallpapers found")
            title.add_css_class("title-2")

            subtitle = Gtk.Label(label=f"Add images to: {wallpaper_dir}")
            subtitle.add_css_class("dim-label")

            empty_box.append(title)
            empty_box.append(subtitle)
            self.flow_box.insert(empty_box, -1)
            return

        for wallpaper in wallpapers:
            card = self._create_wallpaper_card(
                wallpaper_path=str(wallpaper),
                is_selected=(str(wallpaper) == selected_wallpaper),
            )
            self.flow_box.insert(card, -1)

    def _clear_flow_box(self) -> None:
        child = self.flow_box.get_first_child()
        while child is not None:
            next_child = child.get_next_sibling()
            self.flow_box.remove(child)
            child = next_child

    def _create_wallpaper_card(self, wallpaper_path: str, is_selected: bool) -> Gtk.Widget:
        file_name = wallpaper_path.split("/")[-1]

        button = Gtk.Button()
        button.set_size_request(220, 140)
        button.connect("clicked", self.on_wallpaper_clicked, wallpaper_path)

        content_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=8)
        content_box.set_margin_top(12)
        content_box.set_margin_bottom(12)
        content_box.set_margin_start(12)
        content_box.set_margin_end(12)
        content_box.set_valign(Gtk.Align.CENTER)

        preview_label = Gtk.Label(label="Wallpaper")
        preview_label.add_css_class("title-4")
        preview_label.set_xalign(0)

        name_label = Gtk.Label(label=file_name)
        name_label.set_wrap(True)
        name_label.set_xalign(0)

        if is_selected:
            selected_label = Gtk.Label(label="Currently selected")
            selected_label.add_css_class("accent")
            selected_label.set_xalign(0)
            content_box.append(selected_label)

        content_box.append(preview_label)
        content_box.append(name_label)

        button.set_child(content_box)

        return button

    def on_wallpaper_clicked(self, _button: Gtk.Button, wallpaper_path: str) -> None:
        success = self.wallpaper_service.apply_wallpaper(wallpaper_path)

        if success:
            self.config_service.set_selected_wallpaper(wallpaper_path)
            self.load_wallpapers()