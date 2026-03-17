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

        self.set_content(self.toolbar_view)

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