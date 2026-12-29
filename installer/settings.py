# The installer window, for dmgbuild. Defines: app, the path of the app to pack.
import os
app = defines["app"]
files = [app]
symlinks = {"Applications": "/Applications"}
format = "UDZO"
filesystem = "HFS+"
background = "installer/background.tiff"
window_rect = ((300, 300), (600, 400))
default_view = "icon-view"
show_toolbar = show_status_bar = show_pathbar = show_sidebar = show_tab_view = False
icon_size = 112
text_size = 13
icon_locations = {os.path.basename(app): (150, 200), "Applications": (450, 200)}
