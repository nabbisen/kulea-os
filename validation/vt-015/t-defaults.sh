#!/bin/sh
# VT-015: test in the session (as the session user, inside the session): what
# the components of the session read. Runs through in_session of job-lib.sh.
# usage: sh test.sh OUTDIR
out=$1

hostcall() {
	touch "$out/signal-$1"
	n=0
	while [ ! -f "$out/ack-$1" ] && [ "$n" -lt 150 ]; do sleep 1; n=$((n + 1)); done
}
show() {
	echo "\$ $*"
	"$@" 2>&1 | head -${LINES_MAX:-40}
}

# The end of the wait for the components is 120 s.
n=0
until pgrep -x xfdesktop >/dev/null && pgrep -x xfce4-panel >/dev/null && pgrep -x xfce4-notifyd >/dev/null || [ "$n" -ge 120 ]; do
	sleep 1
	n=$((n + 1))
done
echo "components of the session found after $n s"
sleep 10

echo "--- environment of the test"
echo "XDG_CONFIG_DIRS=$XDG_CONFIG_DIRS"
echo "XDG_DATA_DIRS=${XDG_DATA_DIRS:-unset}"
echo "DBUS_SESSION_BUS_ADDRESS=$DBUS_SESSION_BUS_ADDRESS"
echo "--- values from xfconf (the user has changed nothing)"
for p in "xfwm4 /general/workspace_count" "xfwm4 /general/zoom_desktop" \
    "xfce4-notifyd /notification-log" \
    "xfce4-screensaver /saver/enabled" "xfce4-screensaver /saver/idle-activation/enabled" \
    "xfce4-screensaver /saver/idle-activation/delay" "xfce4-screensaver /lock/enabled" \
    "xfce4-screensaver /lock/saver-activation/enabled" "xfce4-screensaver /lock/saver-activation/delay" \
    "xsettings /Net/ThemeName" "xsettings /Gtk/FontName" "xsettings /Xft/DPI" \
    "xfce4-session /general/StartAssistiveTechnologies" "xfce4-panel /panels"; do
	set -- $p
	printf '%s %s = ' "$1" "$2"
	xfconf-query -c "$1" -p "$2" 2>&1 | tr '\n' ' '
	echo
done
echo "--- panel plugins as xfconf sees them"
xfconf-query -c xfce4-panel -l -v 2>&1 | grep -E "plugins/plugin-[0-9]+ " | sort -V
echo "--- desktop (background) properties as xfconf sees them"
xfconf-query -c xfce4-desktop -l -v 2>&1 | head -30
echo "--- the display"
xrandr 2>&1 | head -3
echo "--- start entries of the session read through the search path"
ls -l /etc/xdg/autostart /usr/local/share/kulea/xdg/autostart
ps -x -o pid,args | grep -E "xidle|xfce4-screensaver|xfce4-notifyd|xfce4-power-manager|xfsettingsd|xfwm4|xfce4-panel|xfdesktop" | grep -v grep | cut -c1-120
echo "--- files in the home directory that the session wrote (names only)"
(cd "$HOME" && find .config/xfce4 -type f | sort)
hostcall capture-desktop
echo "--- end"
