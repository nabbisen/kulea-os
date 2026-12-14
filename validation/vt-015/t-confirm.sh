#!/bin/sh
# VT-015, addition of the review of 2026-12-14, part B, the repeat of V-3 with
# the setting that gave a row (run "notify", trial 2: /do-not-disturb true, the
# log level at its default), from a fresh snapshot, with the panel plugin as
# the observer. It also calls the methods of the interface org.xfce.Notifyd.Log
# that the introspection of the run "notify" showed (the call that trial 3
# named was not made there: the procedure of that run did not match the format
# of the introspection of gdbus). Test in the session (as the session user).
# Runs through in_session of job-lib.sh. usage: sh test.sh OUTDIR
#
#   step 1  a notification with the defaults: the log, the plugin
#   step 2  /do-not-disturb true (nothing else set): a notification; the log,
#           the methods of Notifyd.Log, the plugin
#   step 3  /do-not-disturb false: a notification; the log
#
# Every wait has its end in its call.
out=$1
py=$(command -v python3 || command -v python3.14)
R=$out/confirm.txt
say() { echo "$@" >>"$R"; }
hostcall() {
	touch "$out/signal-$1"
	n=0
	while [ ! -f "$out/ack-$1" ] && [ "$n" -lt 100 ]; do sleep 1; n=$((n + 1)); done
}
rows() {
	"$py" - "$HOME/.cache/xfce4/notifyd/log.sqlite" <<'PY'
import sqlite3, sys
c = sqlite3.connect(sys.argv[1])
print(c.execute("select count(*) from notifications").fetchone()[0])
for row in c.execute("select * from notifications"):
    print("  row", [str(v)[:50] for v in row])
PY
}
logcalls() {
	for m in "HasUnread" "GetAppIdCounts" "List '' 10 false"; do
		say "org.xfce.Notifyd.Log.$m:"
		eval "gdbus call --session --dest org.freedesktop.Notifications --object-path /org/xfce/Notifyd --method org.xfce.Notifyd.Log.$m" 2>&1 | cut -c1-400 >>"$R"
	done
}

n=0
until pgrep -x xfce4-notifyd >/dev/null && pgrep -x xfce4-panel >/dev/null || [ "$n" -ge 120 ]; do sleep 1; n=$((n + 1)); done
say "components found after $n s"
sleep 10

say "=== step 1: a notification with the defaults"
notify-send "VT-015 confirm 1" "defaults" >>"$R" 2>&1
sleep 6
say "rows in the log: $(rows)"
logcalls
say "the plugin of the panel (a click of the pointer on the bell), what it shows:"
hostcall panel-click-bell-1
hostcall capture-bell-defaults
"$py" "$HOME/.rig/in/t-dialog.py" "$out/bell-defaults.txt" >>"$R" 2>&1
hostcall close-menu-bell-1

say "=== step 2: /do-not-disturb true, nothing else set"
xfconf-query -c xfce4-notifyd -p /do-not-disturb -n -t bool -s true >>"$R" 2>&1
say "create /do-not-disturb bool true: status $?"
sleep 3
xfconf-query -c xfce4-notifyd -l -v >>"$R" 2>&1
notify-send "VT-015 confirm 2" "do-not-disturb true" >>"$R" 2>&1
say "notify-send status: $?"
sleep 6
say "rows in the log: $(rows)"
logcalls
say "the plugin of the panel (a click of the pointer on the bell), what it shows; two attempts, because in the first run of this test the second click was not made: the job answers a signal name once per run, and both clicks had the same name; each click has its own name now:"
hostcall panel-click-bell-2
sleep 2
hostcall capture-bell-dnd-a
"$py" "$HOME/.rig/in/t-dialog.py" "$out/bell-dnd-a.txt" >>"$R" 2>&1
hostcall close-menu-bell-2
sleep 2
hostcall panel-click-bell-3
sleep 2
hostcall capture-bell-dnd-b
"$py" "$HOME/.rig/in/t-dialog.py" "$out/bell-dnd-b.txt" >>"$R" 2>&1
hostcall close-menu-bell-3

say "=== step 3: /do-not-disturb false"
xfconf-query -c xfce4-notifyd -p /do-not-disturb -s false >>"$R" 2>&1
say "do-not-disturb false: status $?"
sleep 3
notify-send "VT-015 confirm 3" "do-not-disturb false" >>"$R" 2>&1
sleep 6
say "rows in the log: $(rows)"
say "--- the end of the test"
