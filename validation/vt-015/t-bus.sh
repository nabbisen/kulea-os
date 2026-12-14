#!/bin/sh
# VT-015, addition of the review of 2026-12-14, part A: test in the session of
# the guest with the default service set. It runs the test of the run
# "session" (t-session.sh: the rows D-3, D-4, V-3, V-4, V-6, V-8, V-9 and the
# entries of the session menu of V-7, with the popups of the panel), and then
# reads what only the system bus adds: the power manager with UPower (V-4) and
# the property "items" of the plugin "actions" (V-7). No entry is clicked: the
# actions belong to VT-013. Runs through in_session of job-lib.sh.
# usage: sh test.sh OUTDIR
out=$1
R=$out/bus.txt
say() { echo "$@" >>"$R"; }
q() { # q CHANNEL PROPERTY
	printf '%s %s = ' "$1" "$2" >>"$R"
	xfconf-query -c "$1" -p "$2" 2>&1 | tr '\n' ' ' >>"$R"
	echo >>"$R"
}

# the test of the run "session", as it is
sh "$HOME/.rig/in/t-session.sh" "$out"

say "=== V-4 and R-4 with the system bus, as seen by the session user"
say "processes of the daemons, with the start time and the parent:"
ps -axo pid,ppid,user,lstart,args | grep -E "polkitd|console-kit-daemon|upowerd|dbus-daemon|apmd|xfce4-power-manager|xfce4-session" | grep -v grep | cut -c1-150 >>"$R"
say "names on the system bus:"
dbus-send --system --print-reply --dest=org.freedesktop.DBus /org/freedesktop/DBus org.freedesktop.DBus.ListNames 2>&1 | cut -c1-120 >>"$R"
say "upower -e:"
upower -e >>"$R" 2>&1
say "upower -d (the first 40 lines):"
upower -d 2>&1 | head -40 >>"$R"
say "the settings of the power manager:"
xfconf-query -c xfce4-power-manager -l -v >>"$R" 2>&1
q xfce4-power-manager /xfce4-power-manager/show-tray-icon
say "the name of the power manager on the session bus: $(dbus-send --session --print-reply --dest=org.freedesktop.DBus /org/freedesktop/DBus org.freedesktop.DBus.GetNameOwner string:org.xfce.PowerManager 2>&1 | tail -1)"

say "=== V-7: the property items of the plugin actions (read, not changed)"
xfconf-query -c xfce4-panel -l -v 2>&1 | grep -E "plugins/plugin-13" >>"$R"
xfconf-query -c xfce4-panel -p /plugins/plugin-13/items -v >>"$R" 2>&1
say "status of the read of items: $?"
say "the user file of the panel, the element of the plugin:"
grep -n -A12 'name="plugin-13"' "$HOME/.config/xfce4/xfconf/xfce-perchannel-xml/xfce4-panel.xml" >>"$R" 2>&1
say "--- the end of the test"
