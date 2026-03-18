from __future__ import annotations

import gi
gi.require_version("Gtk", "4.0")
gi.require_version("Adw", "1")
gi.require_version("Pango", "1.0")

from gi.repository import Gtk, Pango
from pathlib import Path

from app.services.config_service import ConfigService
from app.services.wallpaper_service import WallpaperService


HERO_RATIO = 16 / 9


class GalleryView(Gtk.Box):
    def __init__(self) -> None:
        super().__init__(orientation=Gtk.Orientation.VERTICAL, spacing=0)

        self.set_vexpand(True)
        self.set_hexpand(True)
        self.set_margin_top(18)
        self.set_margin_bottom(18)
        self.set_margin_start(18)
        self.set_margin_end(18)

        self.config_service = ConfigService()
        self.wallpaper_service = WallpaperService()

        self._selected_path: Path | None = None
        self._wallpapers: list[Path] = []
        self._last_mode: str | None = None
        self._tile_width = 180
        self._tile_height = int(self._tile_width * 9 / 16)

        self.add_tick_callback(self.on_tick)

        self.load_wallpapers()

    def refresh(self) -> None:
        self.load_wallpapers()

    def set_wallpaper_directory(self, folder_path: str) -> None:
        self.config_service.set_wallpaper_dir(folder_path)
        self.load_wallpapers()

    def on_tick(self, _widget, _frame_clock) -> bool:
        width = self.get_allocated_width()
        height = self.get_allocated_height()

        if width <= 0 or height <= 0:
            return True

        mode = self._get_layout_mode(width, height)
        if mode != self._last_mode:
            self._last_mode = mode
            self._rebuild_layout()

        return True

    def _get_layout_mode(self, width: int, height: int) -> str:
        if width > height * 1.2:
            return "horizontal"
        return "vertical"

    def _update_tile_size(self, available_width: int, mode: str) -> None:
        if mode == "horizontal":
            # sidebar on the right in horizontal layout
            usable = max(available_width - 120, 260)

            if usable < 320:
                self._tile_width = 140
            elif usable < 420:
                self._tile_width = 160
            else:
                self._tile_width = 180
        else:
            usable = max(available_width - 80, 260)

            if usable < 500:
                self._tile_width = 120
            elif usable < 700:
                self._tile_width = 140
            elif usable < 950:
                self._tile_width = 160
            elif usable < 1200:
                self._tile_width = 180
            else:
                self._tile_width = 220

        self._tile_height = int(self._tile_width * 9 / 16)

    def load_wallpapers(self) -> None:
        wallpaper_dir = self.config_service.get_wallpaper_dir()
        wallpapers = self.wallpaper_service.list_wallpapers(wallpaper_dir)
        selected_wallpaper = self.config_service.get_selected_wallpaper()

        self._wallpapers = wallpapers

        if not wallpapers:
            self._selected_path = None
            self._rebuild_layout()
            return

        selected_path = None
        if selected_wallpaper:
            selected_path = Path(selected_wallpaper)
            if not selected_path.exists():
                selected_path = None

        if selected_path is None:
            selected_path = wallpapers[0]

        self._selected_path = selected_path
        self._rebuild_layout()

    def _clear_self(self) -> None:
        child = self.get_first_child()
        while child is not None:
            next_child = child.get_next_sibling()
            self.remove(child)
            child = next_child

    def _rebuild_layout(self) -> None:
        self._clear_self()

        width = max(self.get_allocated_width(), 800)
        height = max(self.get_allocated_height(), 500)
        mode = self._get_layout_mode(width, height)
        self._last_mode = mode

        self._update_tile_size(width, mode)

        if self._selected_path is None:
            empty = Gtk.Label(label="No wallpapers found")
            empty.add_css_class("title-2")
            empty.set_halign(Gtk.Align.CENTER)
            empty.set_valign(Gtk.Align.CENTER)
            empty.set_vexpand(True)
            self.append(empty)
            return

        if mode == "horizontal":
            self._build_horizontal_layout()
        else:
            self._build_vertical_layout()

    def _build_vertical_layout(self) -> None:
        hero = self._create_hero_section()

        section_label = Gtk.Label(label="Available Images")
        section_label.set_xalign(0)
        section_label.add_css_class("section-title")
        section_label.set_margin_top(8)

        flow_box = self._create_flow_box()
        self._populate_flow_box(flow_box)

        self.append(hero)
        self.append(section_label)
        self.append(flow_box)

    def _build_horizontal_layout(self) -> None:
        root = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=18)
        root.set_hexpand(True)
        root.set_vexpand(True)

        left_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=12)
        left_box.set_hexpand(True)
        left_box.set_vexpand(True)

        hero = self._create_hero_section()
        hero.set_hexpand(True)
        hero.set_vexpand(False)

        left_box.append(hero)

        right_scroller = Gtk.ScrolledWindow()
        right_scroller.set_policy(Gtk.PolicyType.NEVER, Gtk.PolicyType.AUTOMATIC)
        right_scroller.set_min_content_width(max(self._tile_width + 32, 220))
        right_scroller.set_max_content_width(max(self._tile_width + 40, 240))
        right_scroller.set_vexpand(True)
        right_scroller.add_css_class("thumb-scroller")

        right_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=12)
        right_box.set_margin_top(8)
        right_box.set_margin_bottom(8)
        right_box.set_margin_start(8)
        right_box.set_margin_end(8)

        section_label = Gtk.Label(label="Available Images")
        section_label.set_xalign(0)
        section_label.add_css_class("section-title")

        right_box.append(section_label)

        for wallpaper in self._wallpapers:
            card = self._create_wallpaper_card(
                wallpaper_path=wallpaper,
                is_selected=(wallpaper == self._selected_path),
            )
            right_box.append(card)

        right_scroller.set_child(right_box)

        root.append(left_box)
        root.append(right_scroller)

        self.append(root)

    def _create_hero_section(self) -> Gtk.Widget:
        self.stack = Gtk.Stack()
        self.stack.set_transition_type(Gtk.StackTransitionType.CROSSFADE)
        self.stack.set_transition_duration(250)

        self.image_a = self._build_image_overlay()
        self.image_b = self._build_image_overlay()

        self.stack.add_named(self.image_a, "a")
        self.stack.add_named(self.image_b, "b")

        self._current_stack = "a"

        self._set_stack_image(self.image_a, self._selected_path)

        aspect = Gtk.AspectFrame(
            xalign=0.5,
            yalign=0.5,
            ratio=HERO_RATIO,
            obey_child=False,
        )
        aspect.set_hexpand(True)
        aspect.set_vexpand(False)
        aspect.add_css_class("hero-frame")
        aspect.set_child(self.stack)

        return aspect
    def _build_image_overlay(self) -> Gtk.Overlay:
        overlay = Gtk.Overlay()

        picture = Gtk.Picture()
        picture.set_content_fit(Gtk.ContentFit.COVER)
        picture.set_hexpand(True)
        picture.set_vexpand(True)

        overlay.set_child(picture)

        label = Gtk.Label()
        label.set_halign(Gtk.Align.START)
        label.set_valign(Gtk.Align.END)
        label.set_margin_start(16)
        label.set_margin_bottom(16)
        label.set_ellipsize(Pango.EllipsizeMode.END)
        label.add_css_class("overlay-label")

        overlay.add_overlay(label)

        # store refs
        overlay.picture = picture
        overlay.label = label

        return overlay
    def _set_stack_image(self, overlay: Gtk.Overlay, path: Path) -> None:
        overlay.picture.set_filename(str(path))
        overlay.label.set_text(path.name)

    def _update_selected_preview(self, wallpaper_path: Path) -> None:
        if not hasattr(self, "stack"):
            return

        if self._current_stack == "a":
            next_overlay = self.image_b
            next_name = "b"
        else:
            next_overlay = self.image_a
            next_name = "a"

        self._set_stack_image(next_overlay, wallpaper_path)
        self.stack.set_visible_child_name(next_name)

        self._current_stack = next_name

    def _create_flow_box(self) -> Gtk.FlowBox:
        flow_box = Gtk.FlowBox()
        flow_box.set_selection_mode(Gtk.SelectionMode.NONE)
        flow_box.set_activate_on_single_click(False)
        flow_box.set_homogeneous(False)
        flow_box.set_max_children_per_line(6)
        flow_box.set_min_children_per_line(1)
        flow_box.set_row_spacing(12)
        flow_box.set_column_spacing(12)
        flow_box.set_margin_top(8)
        flow_box.set_margin_bottom(8)
        flow_box.set_margin_start(8)
        flow_box.set_margin_end(8)
        flow_box.set_valign(Gtk.Align.START)
        flow_box.add_css_class("thumb-scroller")
        return flow_box

    def _populate_flow_box(self, flow_box: Gtk.FlowBox) -> None:
        for wallpaper in self._wallpapers:
            card = self._create_wallpaper_card(
                wallpaper_path=wallpaper,
                is_selected=(wallpaper == self._selected_path),
            )
            flow_box.insert(card, -1)

    def _create_thumbnail(self, wallpaper_path: Path) -> Gtk.Widget:
        frame = Gtk.Frame()
        frame.set_size_request(self._tile_width, self._tile_height)
        frame.add_css_class("thumbnail-frame")

        picture = Gtk.Picture.new_for_filename(str(wallpaper_path))
        picture.set_size_request(self._tile_width, self._tile_height)
        picture.set_content_fit(Gtk.ContentFit.COVER)
        picture.set_can_shrink(True)
        picture.set_hexpand(True)
        picture.set_vexpand(True)

        frame.set_child(picture)
        return frame

    def _create_wallpaper_card(self, wallpaper_path: Path, is_selected: bool) -> Gtk.Widget:
        button = Gtk.Button()
        button.set_size_request(self._tile_width, self._tile_height)
        button.set_halign(Gtk.Align.START)
        button.set_valign(Gtk.Align.START)
        button.connect("clicked", self.on_wallpaper_clicked, str(wallpaper_path))
        button.add_css_class("wallpaper-card")
        button.add_css_class("thumb-button")

        if is_selected:
            button.add_css_class("selected-wallpaper")

        thumbnail = self._create_thumbnail(wallpaper_path)
        button.set_child(thumbnail)

        return button
    def on_wallpaper_clicked(self, _button, wallpaper_path: str) -> None:
        success = self.wallpaper_service.apply_wallpaper(wallpaper_path)

        if success:
            self.config_service.set_selected_wallpaper(wallpaper_path)
            self._selected_path = Path(wallpaper_path)

            self._update_selected_preview(self._selected_path)