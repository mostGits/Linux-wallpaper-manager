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
        self.set_default_size(1180, 760)

        self.toolbar_view = Adw.ToolbarView()

        self.header_bar = Adw.HeaderBar()
        self.toolbar_view.add_top_bar(self.header_bar)

        self.title_widget = Adw.WindowTitle()
        self.title_widget.set_title("Wallpaper Manager")
        self.title_widget.set_subtitle("Choose a wallpaper for Sway")
        self.header_bar.set_title_widget(self.title_widget)

        self.sidebar_toggle_button = Gtk.Button()
        self.sidebar_toggle_button.set_icon_name("sidebar-show-symbolic")
        self.sidebar_toggle_button.set_tooltip_text("Show or hide sidebar")
        self.sidebar_toggle_button.connect("clicked", self.on_toggle_sidebar_clicked)
        self.header_bar.pack_start(self.sidebar_toggle_button)

        self.folder_button = Gtk.Button()
        self.folder_button.set_icon_name("folder-open-symbolic")
        self.folder_button.set_tooltip_text("Choose wallpaper folder")
        self.folder_button.connect("clicked", self.on_choose_folder_clicked)
        self.header_bar.pack_start(self.folder_button)

        self.refresh_button = Gtk.Button()
        self.refresh_button.set_icon_name("view-refresh-symbolic")
        self.refresh_button.set_tooltip_text("Refresh wallpapers")
        self.refresh_button.connect("clicked", self.on_refresh_clicked)
        self.header_bar.pack_end(self.refresh_button)

        self.main_box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=0)

        self.sidebar_revealer = Gtk.Revealer()
        self.sidebar_revealer.set_transition_type(Gtk.RevealerTransitionType.SLIDE_RIGHT)
        self.sidebar_revealer.set_transition_duration(220)
        self.sidebar_revealer.set_reveal_child(False)

        self.sidebar = self._build_sidebar()
        self.sidebar_revealer.set_child(self.sidebar)

        self.gallery_view = GalleryView()

        self.content_scroller = Gtk.ScrolledWindow()
        self.content_scroller.set_hexpand(True)
        self.content_scroller.set_vexpand(True)
        self.content_scroller.set_policy(Gtk.PolicyType.NEVER, Gtk.PolicyType.AUTOMATIC)
        self.content_scroller.set_child(self.gallery_view)

        self.main_box.append(self.sidebar_revealer)
        self.main_box.append(self.content_scroller)

        self.toolbar_view.set_content(self.main_box)
        self.set_content(self.toolbar_view)

    def _build_sidebar(self) -> Gtk.Widget:
        sidebar_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=12)
        sidebar_box.set_size_request(260, -1)
        sidebar_box.set_margin_top(18)
        sidebar_box.set_margin_bottom(18)
        sidebar_box.set_margin_start(18)
        sidebar_box.set_margin_end(12)
        sidebar_box.add_css_class("sidebar")

        title = Gtk.Label(label="Wallpaper Manager")
        title.set_xalign(0)
        title.add_css_class("title-3")

        subtitle = Gtk.Label(label="Library")
        subtitle.set_xalign(0)
        subtitle.add_css_class("dim-label")

        nav_list = Gtk.ListBox()
        nav_list.add_css_class("navigation-sidebar")
        nav_list.set_selection_mode(Gtk.SelectionMode.SINGLE)

        row_all = Gtk.ListBoxRow()
        row_all.set_child(self._make_nav_row("All Wallpapers", "image-x-generic-symbolic"))

        row_favorites = Gtk.ListBoxRow()
        row_favorites.set_child(self._make_nav_row("Favorites", "starred-symbolic"))

        row_history = Gtk.ListBoxRow()
        row_history.set_child(self._make_nav_row("History", "document-open-recent-symbolic"))

        nav_list.append(row_all)
        nav_list.append(row_favorites)
        nav_list.append(row_history)
        nav_list.select_row(row_all)

        sidebar_box.append(title)
        sidebar_box.append(subtitle)
        sidebar_box.append(nav_list)

        return sidebar_box

    def _make_nav_row(self, title: str, icon_name: str) -> Gtk.Widget:
        row_box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=10)
        row_box.set_margin_top(10)
        row_box.set_margin_bottom(10)
        row_box.set_margin_start(10)
        row_box.set_margin_end(10)

        icon = Gtk.Image.new_from_icon_name(icon_name)
        label = Gtk.Label(label=title)
        label.set_xalign(0)

        row_box.append(icon)
        row_box.append(label)

        return row_box

    def on_toggle_sidebar_clicked(self, _button: Gtk.Button) -> None:
        current = self.sidebar_revealer.get_reveal_child()
        self.sidebar_revealer.set_reveal_child(not current)

    def on_refresh_clicked(self, _button: Gtk.Button) -> None:
        self.gallery_view.refresh()

    def on_choose_folder_clicked(self, _button: Gtk.Button) -> None:
        dialog = Gtk.FileChooserNative(
            title="Choose Wallpaper Folder",
            transient_for=self,
            action=Gtk.FileChooserAction.SELECT_FOLDER,
            accept_label="Select",
            cancel_label="Cancel",
        )
        dialog.connect("response", self.on_folder_dialog_response)
        dialog.show()

    def on_folder_dialog_response(self, dialog: Gtk.FileChooserNative, response: int) -> None:
        if response == Gtk.ResponseType.ACCEPT:
            folder = dialog.get_file()
            if folder is not None:
                folder_path = folder.get_path()
                if folder_path:
                    self.gallery_view.set_wallpaper_directory(folder_path)

        dialog.destroy()