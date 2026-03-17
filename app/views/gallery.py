from __future__ import annotations

import gi
gi.require_version("Gtk", "4.0")
gi.require_version("GdkPixbuf", "2.0")

from gi.repository import Gtk, GdkPixbuf

from pathlib import Path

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

    def refresh(self) -> None:
        self.load_wallpapers()

    def set_wallpaper_directory(self, folder_path: str) -> None:
        self.config_service.set_wallpaper_dir(folder_path)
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
                wallpaper_path=wallpaper,
                is_selected=(str(wallpaper) == selected_wallpaper),
            )
            self.flow_box.insert(card, -1)

    def _clear_flow_box(self) -> None:
        child = self.flow_box.get_first_child()
        while child is not None:
            next_child = child.get_next_sibling()
            self.flow_box.remove(child)
            child = next_child

    def _create_thumbnail(self, wallpaper_path: Path) -> Gtk.Widget:
        try:
            pixbuf = GdkPixbuf.Pixbuf.new_from_file_at_scale(
                str(wallpaper_path),
                width=220,
                height=140,
                preserve_aspect_ratio=True,
            )
            image = Gtk.Image.new_from_pixbuf(pixbuf)
            return image
        except Exception:
            fallback = Gtk.Label(label="Preview unavailable")
            fallback.add_css_class("dim-label")
            return fallback

    def _create_wallpaper_card(self, wallpaper_path: Path, is_selected: bool) -> Gtk.Widget:
        button = Gtk.Button()
        button.set_size_request(240, 220)
        button.connect("clicked", self.on_wallpaper_clicked, str(wallpaper_path))

        if is_selected:
            button.add_css_class("suggested-action")

        outer_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=8)
        outer_box.set_margin_top(8)
        outer_box.set_margin_bottom(8)
        outer_box.set_margin_start(8)
        outer_box.set_margin_end(8)

        thumbnail = self._create_thumbnail(wallpaper_path)

        image_frame = Gtk.Frame()
        image_frame.set_child(thumbnail)

        info_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=4)

        if is_selected:
            selected_label = Gtk.Label(label="Currently selected")
            selected_label.add_css_class("accent")
            selected_label.set_xalign(0)
            info_box.append(selected_label)

        name_label = Gtk.Label(label=wallpaper_path.name)
        name_label.set_wrap(True)
        name_label.set_xalign(0)
        info_box.append(name_label)

        outer_box.append(image_frame)
        outer_box.append(info_box)

        button.set_child(outer_box)

        return button

    def on_wallpaper_clicked(self, _button: Gtk.Button, wallpaper_path: str) -> None:
        success = self.wallpaper_service.apply_wallpaper(wallpaper_path)

        if success:
            self.config_service.set_selected_wallpaper(wallpaper_path)
            self.load_wallpapers()