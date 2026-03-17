import gi
gi.require_version("Gtk", "4.0")
gi.require_version("Adw", "1")

from gi.repository import Gtk, Adw


class WallpaperApp(Adw.Application):
    def __init__(self):
        super().__init__(application_id="com.mustapha.wallpapermanager")
        self.connect("activate", self.on_activate)

    def on_activate(self, app):
        window = Adw.ApplicationWindow(application=app)
        window.set_title("Wallpaper Manager")
        window.set_default_size(900, 600)

        header = Adw.HeaderBar()
        toolbar_view = Adw.ToolbarView()
        toolbar_view.add_top_bar(header)

        content = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=12)
        content.set_margin_top(24)
        content.set_margin_bottom(24)
        content.set_margin_start(24)
        content.set_margin_end(24)

        label = Gtk.Label(label="Modern Wallpaper Manager")
        content.append(label)

        toolbar_view.set_content(content)
        window.set_content(toolbar_view)
        window.present()


app = WallpaperApp()
app.run(None)