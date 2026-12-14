#!/bin/sh
# VT-015: test in the session (as the session user, inside it): rows D-3,
# D-4, V-3, V-4, V-6, V-8, V-9 of one session. Runs through in_session of
# job-lib.sh. usage: sh test.sh OUTDIR
# Every wait has its end in its call. The observers are programs: xfconf-query,
# gtk-query-settings (a GTK 3 program of the package gtk+3), xfce4-screensaver-
# command, dbus-send, ps, and the accessibility tree (t-atspi.py).
out=$1
py=$(command -v python3 || command -v python3.14)
R=$out/session.txt

hostcall() {
	touch "$out/signal-$1"
	n=0
	while [ ! -f "$out/ack-$1" ] && [ "$n" -lt 150 ]; do sleep 1; n=$((n + 1)); done
}
say() { echo "$@" >>"$R"; }
q() { # q CHANNEL PROPERTY
	printf '%s %s = ' "$1" "$2" >>"$R"
	xfconf-query -c "$1" -p "$2" 2>&1 | tr '\n' ' ' >>"$R"
	echo >>"$R"
}
gtk() { # what a GTK 3 program sees: gtk-query-settings is a GTK 3 program of the package gtk+3
	for k in gtk-theme-name gtk-font-name gtk-enable-animations gtk-xft-dpi; do
		gtk-query-settings "$k" >>"$R" 2>&1
	done
}

# The end of the wait for the components is 120 s.
n=0
until pgrep -x xfce4-notifyd >/dev/null && pgrep -x xfce4-screensaver >/dev/null && pgrep -x xfce4-panel >/dev/null || [ "$n" -ge 120 ]; do sleep 1; n=$((n + 1)); done
say "components found after $n s"
sleep 10

say "=== V-1: the panel with a window open (the window list shows it) and the plugins of the panel"
xterm -geometry 60x8+300+300 -e sleep 600 &
sleep 4
xfconf-query -c xfce4-panel -l -v 2>&1 | grep -E "plugins/plugin-[0-9]+ " | sort -V >>"$R"
hostcall capture-panel
say "=== D-4: appearance before the change (as a GTK 3 program sees it)"
gtk
say "=== D-3: the settings before the change"
q xfwm4 /general/workspace_count
q xsettings /Net/ThemeName
ls -l "$HOME/.config/xfce4/xfconf/xfce-perchannel-xml/xfwm4.xml" "$HOME/.config/xfce4/xfconf/xfce-perchannel-xml/xsettings.xml" >>"$R" 2>&1
hostcall capture-before-change

say "=== D-3, D-4: the user changes the settings through xfconf (the programs of Xfce write the same channels)"
xfconf-query -c xfwm4 -p /general/workspace_count -s 3 2>>"$R"
xfconf-query -c xsettings -p /Net/ThemeName -n -t string -s Greybird-accessibility 2>>"$R" || xfconf-query -c xsettings -p /Net/ThemeName -s Greybird-accessibility 2>>"$R"
xfconf-query -c xsettings -p /Gtk/FontName -n -t string -s "Sans 20" 2>>"$R" || xfconf-query -c xsettings -p /Gtk/FontName -s "Sans 20" 2>>"$R"
xfconf-query -c xsettings -p /Gtk/EnableAnimations -n -t bool -s false 2>>"$R" || xfconf-query -c xsettings -p /Gtk/EnableAnimations -s false 2>>"$R"
sleep 5
say "=== D-3: effective values after the change"
q xfwm4 /general/workspace_count
q xsettings /Net/ThemeName
q xsettings /Gtk/FontName
q xsettings /Gtk/EnableAnimations
say "=== D-3: the user file holds the change"
grep -n "workspace_count" "$HOME/.config/xfce4/xfconf/xfce-perchannel-xml/xfwm4.xml" >>"$R" 2>&1
grep -n "ThemeName\|FontName\|EnableAnimations" "$HOME/.config/xfce4/xfconf/xfce-perchannel-xml/xsettings.xml" >>"$R" 2>&1
say "=== D-4: appearance after the change (as a GTK 3 program sees it)"
gtk
hostcall capture-after-change

say "=== V-3: a notification on the session bus (org.freedesktop.Notifications.Notify)"
say "owner of the name: $(dbus-send --session --print-reply --dest=org.freedesktop.DBus /org/freedesktop/DBus org.freedesktop.DBus.GetNameOwner string:org.freedesktop.Notifications 2>&1 | tail -1)"
notify-send "VT-015 test notification" "Body of the test notification" >>"$R" 2>&1
say "notify-send status: $?"
sleep 2
hostcall capture-notification
# The popup expires; the log is read 15 s later.
sleep 15
hostcall capture-after-expiry
say "--- the log of notifications in the home directory"
find "$HOME/.cache" "$HOME/.local" "$HOME/.config" -path "*notifyd*" -type f 2>/dev/null | while read f; do say "file: $f"; done
"$py" - "$HOME/.cache/xfce4/notifyd/log.sqlite" >>"$R" 2>&1 <<'PY'
import sqlite3, sys
c = sqlite3.connect(sys.argv[1])
for name, sql in c.execute("select name, sql from sqlite_master where type='table'"):
    print("table", name)
    for row in c.execute(f"select * from {name}"):
        print("  row", [str(v)[:60] for v in row])
PY
say "--- the log with other settings of the service (the number of rows in the log after each notification)"
rows() {
	"$py" - "$HOME/.cache/xfce4/notifyd/log.sqlite" <<'PY'
import sqlite3, sys
print(sqlite3.connect(sys.argv[1]).execute("select count(*) from notifications").fetchone()[0])
PY
}
say "rows now: $(rows)"
xfconf-query -c xfce4-notifyd -p /log-max-size -n -t int -s 100 2>>"$R"
say "log-max-size set to 100: $(xfconf-query -c xfce4-notifyd -p /log-max-size 2>&1)"
notify-send "VT-015 log-max-size 100" "test" >>"$R" 2>&1
sleep 5
say "log-max-size 100: rows $(rows)"
xfconf-query -c xfce4-notifyd -p /log-max-size-enabled -s false 2>>"$R"
notify-send "VT-015 log-max-size-enabled false" "test" >>"$R" 2>&1
sleep 5
say "log-max-size-enabled false: rows $(rows)"
for combo in "1 0" "2 0" "1 1" "0 0"; do
	set -- $combo
	xfconf-query -c xfce4-notifyd -p /log-level -n -t int -s "$1" 2>>"$R" || xfconf-query -c xfce4-notifyd -p /log-level -s "$1" 2>>"$R"
	xfconf-query -c xfce4-notifyd -p /log-level-apps -n -t int -s "$2" 2>>"$R" || xfconf-query -c xfce4-notifyd -p /log-level-apps -s "$2" 2>>"$R"
	notify-send "VT-015 log-level $1 apps $2" "test" >>"$R" 2>&1
	sleep 5
	say "log-level $1, log-level-apps $2: rows $(rows)"
done
xfconf-query -c xfce4-notifyd -p /log-level -r 2>>"$R"; xfconf-query -c xfce4-notifyd -p /log-level-apps -r 2>>"$R"
say "the rows of the log at the end: $(rows)"
say "--- a notification that does not expire, and a notification from another client (gdbus)"
notify-send -u critical -t 0 "VT-015 persistent" "does not expire" >>"$R" 2>&1
gdbus call --session --dest org.freedesktop.Notifications --object-path /org/freedesktop/Notifications \
    --method org.freedesktop.Notifications.Notify vt015-gdbus 0 "" "VT-015 gdbus" "body" "[]" "{}" 0 >>"$R" 2>&1
sleep 6
say "rows after the persistent notification and the gdbus notification: $(rows)"
hostcall capture-persistent
say "--- the popups of the panel buttons (the notification menu, the volume control, the power indicator)"
"$py" "$HOME/.rig/in/t-mixer.py" "$out" 0.5 >>"$R" 2>&1
say "all settings of the notification service:"
xfconf-query -c xfce4-notifyd -l -v >>"$R" 2>&1
ls -l "$HOME/.cache/xfce4/notifyd/" >>"$R" 2>&1
q xfce4-notifyd /notification-log

say "=== V-4: the power manager"
say "process: $(ps -U $(id -un) -o pid,args | grep xfce4-power-manager | grep -v grep)"
say "name on the session bus: $(dbus-send --session --print-reply --dest=org.freedesktop.DBus /org/freedesktop/DBus org.freedesktop.DBus.GetNameOwner string:org.xfce.PowerManager 2>&1 | tail -1)"
say "upower: $(upower -e 2>&1 | head -5 | tr '\n' ' ')"
say "system bus daemon: $(ps -axo user,pid,args | grep 'dbus-daemon --system' | grep -v grep | head -1)"
say "xfce4-power-manager tray property:"
q xfce4-power-manager /xfce4-power-manager/show-tray-icon

say "=== V-8: the start entries of the session ran their programs"
ps -U "$(id -un)" -o pid,ppid,args | grep -E "xidle|xfce4-screensaver|xfce4-notifyd|xfce4-power-manager|xfsettingsd" | grep -v grep >>"$R"

say "=== V-6: lock on request, and the password to unlock"
xfce4-screensaver-command --query >>"$R" 2>&1
xidlepid=$(pgrep -x xidle | head -1)
say "the lock request receiver is process $xidlepid; SIGUSR1 is sent to it"
kill -USR1 "$xidlepid"
sleep 5
xfce4-screensaver-command --query >>"$R" 2>&1
hostcall wake-lock
hostcall capture-locked
hostcall unlock-wrong
sleep 5
say "after a wrong password:"
xfce4-screensaver-command --query >>"$R" 2>&1
hostcall capture-still-locked
hostcall unlock-right
sleep 5
say "after the right password:"
xfce4-screensaver-command --query >>"$R" 2>&1
hostcall capture-unlocked

say "=== V-9: a status item in the status tray"
say "the status notifier watcher of the panel: $(dbus-send --session --print-reply --dest=org.freedesktop.DBus /org/freedesktop/DBus org.freedesktop.DBus.GetNameOwner string:org.kde.StatusNotifierWatcher 2>&1 | tail -1)"
"$py" "$HOME/.rig/in/t-tray.py" "$out/tray-observer.txt" 30 &
tray=$!
sleep 8
hostcall capture-tray
"$py" "$HOME/.rig/in/t-atspi.py" "$out" >>"$R" 2>&1
wait $tray
say "the observation of the program itself (tray-observer.txt):"
cat "$out/tray-observer.txt" >>"$R" 2>&1

say "=== V-7: the session menu and the launcher of the entries of variant A"
"$py" "$HOME/.rig/in/t-atspi.py" "$out" "Test Account" "Suspend" "Hibernate" >>"$R" 2>&1
say "--- the end of the test"
