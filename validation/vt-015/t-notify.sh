#!/bin/sh
# VT-015, addition of the review of 2026-12-14, part B (row V-3): the log of
# notifications, three trials and no more. Each trial is one notification and
# one reading of the log. Test in the session (as the session user). Runs
# through in_session of job-lib.sh. usage: sh test.sh OUTDIR
#
#   trial 1  /log-level and /log-level-apps created with the type uint (1, 0)
#   trial 2  /do-not-disturb true, with the log level removed (its default)
#   trial 3  a second observer that does not read the file: the interface of
#            the service on the session bus, and the directory of the log
#
# Trial 0 (no setting changed) is read first, for the comparison with the run
# "session". Every wait has its end in its call.
out=$1
py=$(command -v python3 || command -v python3.14)
R=$out/notify.txt
say() { echo "$@" >>"$R"; }
rows() {
	"$py" - "$HOME/.cache/xfce4/notifyd/log.sqlite" <<'PY'
import sqlite3, sys
c = sqlite3.connect(sys.argv[1])
print(c.execute("select count(*) from notifications").fetchone()[0])
PY
}
settings() {
	say "settings of the service now:"
	xfconf-query -c xfce4-notifyd -l -v >>"$R" 2>&1
	say "the type of each property in the user file:"
	grep -n -E "log-level|do-not-disturb|notification-log|log-max" "$HOME/.config/xfce4/xfconf/xfce-perchannel-xml/xfce4-notifyd.xml" >>"$R" 2>&1
}

n=0
until pgrep -x xfce4-notifyd >/dev/null && pgrep -x xfce4-panel >/dev/null || [ "$n" -ge 120 ]; do sleep 1; n=$((n + 1)); done
say "components found after $n s"
sleep 10
say "owner of the name: $(dbus-send --session --print-reply --dest=org.freedesktop.DBus /org/freedesktop/DBus org.freedesktop.DBus.GetNameOwner string:org.freedesktop.Notifications 2>&1 | tail -1)"

say "=== trial 0: no setting changed"
settings
notify-send "VT-015 trial 0" "no setting changed" >>"$R" 2>&1
say "notify-send status: $?"
sleep 6
say "rows in the log: $(rows)"

say "=== trial 1: /log-level and /log-level-apps created with the type uint (values 1 and 0)"
xfconf-query -c xfce4-notifyd -p /log-level -n -t uint -s 1 >>"$R" 2>&1
say "create /log-level uint 1: status $?"
xfconf-query -c xfce4-notifyd -p /log-level-apps -n -t uint -s 0 >>"$R" 2>&1
say "create /log-level-apps uint 0: status $?"
sleep 3
settings
notify-send "VT-015 trial 1" "log-level uint 1, log-level-apps uint 0" >>"$R" 2>&1
say "notify-send status: $?"
sleep 6
say "rows in the log after trial 1: $(rows)"

say "=== trial 2: /do-not-disturb true, the log level removed (its default)"
xfconf-query -c xfce4-notifyd -p /log-level -r >>"$R" 2>&1
say "remove /log-level: status $?"
xfconf-query -c xfce4-notifyd -p /log-level-apps -r >>"$R" 2>&1
say "remove /log-level-apps: status $?"
xfconf-query -c xfce4-notifyd -p /do-not-disturb -n -t bool -s true >>"$R" 2>&1
say "create /do-not-disturb bool true: status $?"
sleep 3
settings
notify-send "VT-015 trial 2" "do-not-disturb true, log level removed" >>"$R" 2>&1
say "notify-send status: $?"
sleep 6
say "rows in the log after trial 2: $(rows)"
xfconf-query -c xfce4-notifyd -p /do-not-disturb -s false >>"$R" 2>&1
say "do-not-disturb false again: status $?"

say "=== trial 3: a second observer, the interface of the service on the session bus"
say "--- gdbus introspect of the name org.freedesktop.Notifications (recursive)"
gdbus introspect --session --dest org.freedesktop.Notifications --object-path / --recurse >"$out/notify-introspect.txt" 2>&1
say "status $?; lines: $(wc -l <"$out/notify-introspect.txt")"
say "--- methods, signals and properties named in it"
grep -E "^ *(method|signal|readonly|readwrite) |interface |^ *(node|\{)" "$out/notify-introspect.txt" >>"$R"
say "--- the methods without arguments that get, list or count (called as they are)"
for m in $(grep -E "^ *method .*\(\) *-> *\(" "$out/notify-introspect.txt" | sed -E 's/^ *method +([A-Za-z0-9_.]+)\(\).*/\1/' | grep -E "^[A-Za-z0-9_.]*\.(Get|List|Count)[A-Za-z]*$"); do
	say "call $m:"
	gdbus call --session --dest org.freedesktop.Notifications --object-path /org/freedesktop/Notifications --method "$m" 2>&1 | cut -c1-300 >>"$R"
done
say "--- the directory of the log, with any -wal file"
ls -l "$HOME/.cache/xfce4/notifyd/" >>"$R" 2>&1
say "rows in the log at the end of trial 3: $(rows)"
say "--- the end of the test"
