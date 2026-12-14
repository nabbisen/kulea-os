"""VT-015, row V-9: a program that shows a status item in the status tray.

A file of the task: a GTK 3 program (python3 and py3-gobject3 of the release)
that makes a status icon, which the tray protocol of the X server (XEmbed)
puts into the status tray of the panel. It writes whether the icon was
embedded, as its own observation, and holds the icon for HOLD seconds.

usage: python3 t-tray.py OUTFILE [HOLD]
"""

import sys
import time

import gi

gi.require_version("Gtk", "3.0")
from gi.repository import GLib, Gtk  # noqa: E402

out = sys.argv[1]
hold = int(sys.argv[2]) if len(sys.argv) > 2 else 25

icon = Gtk.StatusIcon.new_from_icon_name("dialog-information")
icon.set_tooltip_text("VT-015 test status item")
icon.set_visible(True)
started = time.monotonic()


def observe():
    with open(out, "a") as f:
        f.write(f"{time.monotonic() - started:5.1f} s: embedded={icon.is_embedded()} "
                f"visible={icon.get_visible()} size={icon.get_size()}\n")
    return True


GLib.timeout_add(3000, observe)
GLib.timeout_add(hold * 1000, Gtk.main_quit)
Gtk.main()
observe()
