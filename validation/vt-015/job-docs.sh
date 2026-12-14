#!/bin/sh
# VT-015, WP-2: what the installed packages hold about their defaults and
# their services. The job of root; it changes nothing. Output goes to the
# serial port; the host keeps extracts of it.

DIR=$1
DEVICE=$2
OUT=$(mktemp -d /tmp/out.XXXXXXXX)
. "$DIR/job-lib.sh"

echo "=== guest-docs begin"
echo "--- the files below /etc/xdg"
find /etc/xdg -type f | sort
echo "--- the readme files of the packages"
ls /usr/local/share/doc/pkg-readmes
for r in xfce polkit consolekit2 upower dbus firefox-esr; do
	echo "--- readme: $r"
	cat /usr/local/share/doc/pkg-readmes/$r 2>&1
done
echo "--- the panel default of the package"
cat /etc/xdg/xfce4/panel/default.xml 2>&1
for f in /etc/xdg/xfce4/xfconf/xfce-perchannel-xml/*.xml; do
	echo "--- $f"
	cat "$f"
done
echo "--- the panel plugins that are installed"
for f in /usr/local/share/xfce4/panel/plugins/*.desktop; do
	echo "$(basename "$f"): $(grep -E '^(Name|X-XFCE-Internal|X-XFCE-Module)=' "$f" | tr '\n' ' ')"
done
echo "--- the settings paths that the programs name (strings of the binaries)"
for b in /usr/local/bin/xfce4-screensaver /usr/local/bin/xfce4-power-manager /usr/local/bin/xfwm4 \
    /usr/local/bin/xfsettingsd /usr/local/bin/xfce4-session /usr/local/lib/xfce4/notifyd/xfce4-notifyd \
    /usr/local/bin/xfdesktop; do
	echo "- $b"
	strings "$b" 2>&1 | grep -E '^/[A-Za-z0-9_/-]+$' | sort -u | head -80 | tr '\n' ' '
	echo
done
echo "--- the notification plugin and the mixer plugin libraries"
ls /usr/local/lib/xfce4/panel/plugins/ 2>&1
echo "--- themes and icon themes"
ls /usr/local/share/themes /usr/local/share/icons 2>&1
echo "--- programs of the desktop packages"
ls /usr/local/bin | grep -E 'xfce|xflock|xfconf|xfwm|thunar|dbus|ck-|upower|polkit|pkexec|firefox|mpv|vlc|parole|sndio|xdotool|xinput' | tr '\n' ' '
echo
echo "--- python and its modules for the tests"
command -v python3 python3.14 2>&1
python3 -c 'import gi; print("gi", gi.__version__); gi.require_version("Gtk","3.0"); from gi.repository import Gtk; print("Gtk", Gtk.get_major_version(), Gtk.get_minor_version())' 2>&1
python3 -c 'import pyatspi; print("pyatspi ok")' 2>&1
echo "--- accessibility setting of the session: strings"
strings /usr/local/bin/xfce4-session | grep -i "assistive\|at-spi\|a11y" | head
echo "--- the actions plugin: names it knows"
strings /usr/local/lib/xfce4/panel/plugins/libactions.so | grep -E '^(lock|logout|suspend|hibernate|shutdown|restart|switch|\+|-)' | head -40 | tr '\n' ' '
echo
echo "--- the files of the packages that name the defaults directory"
ls -l /usr/local/share/applications 2>&1 | grep -i "kulea" || echo "none"
echo "=== guest-docs end 0"
finish 0
