#!/bin/sh
# VT-013, row N-2: test in the session. usage: sh test.sh OUTDIR
# The default of the profile sets /log-level to the string always (job-n2.sh).
# One notification with the default period of the popup; the log is read 6 s
# after it and 15 s after the popup has closed; then the plugin of the panel.
out=$1
R=$out/n2.txt
py=$(command -v python3 || command -v python3.14)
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
windows() { xwininfo -root -tree | awk '/0x[0-9a-f]+/{print $1}' | sort; }

n=0
until pgrep -x xfce4-notifyd >/dev/null && pgrep -x xfce4-panel >/dev/null || [ "$n" -ge 120 ]; do sleep 1; n=$((n + 1)); done
sleep 15
say "$(date '+%T') the settings of the service (nothing set by the user):"
xfconf-query -c xfce4-notifyd -l -v >>"$R" 2>&1
say "/log-level: $(xfconf-query -c xfce4-notifyd -p /log-level 2>&1)"
say "the file of the user: $(ls -l "$HOME/.config/xfce4/xfconf/xfce-perchannel-xml/xfce4-notifyd.xml" 2>&1)"
say "rows in the log before the notification: $(rows)"

# the time in seconds with a fraction, and a wait until a time after t0
now() { "$py" -c 'import time; print("%.1f" % time.time())'; }
until_t0() { "$py" -c "import time; time.sleep(max(0, $t0 + $1 - time.time()))"; }
since_t0() { "$py" -c "import time; print('%.1f' % (time.time() - $t0))"; }

windows >"$out/w0"
say "$(date '+%T') notify-send (default period of the popup)"
t0=$(now)
notify-send "VT-013 N-2" "a displayed notification" >>"$R" 2>&1
say "status $?"
sleep 1
windows >"$out/w1"
popup=
for w in $(comm -13 "$out/w0" "$out/w1"); do
	s=$(xwininfo -id "$w" 2>/dev/null)
	case $s in *"IsViewable"*) ;; *) continue ;; esac
	case $s in *"Width: 1
"*) continue ;; esac
	popup="$popup $w"
done
say "windows of the popup:$popup"
until_t0 3
# the capture is asked for and not waited for: the reading keeps its time
touch "$out/signal-capture-n2-popup"
until_t0 6
say "$(date '+%T') rows $(since_t0) s after the notification: $(rows)"
logcalls
n=0
while [ "$n" -lt 240 ]; do
	left=
	for w in $popup; do xwininfo -id "$w" >/dev/null 2>&1 && left="$left $w"; done
	[ -z "$left" ] && break
	sleep 0.5
	n=$((n + 1))
done
say "$(date '+%T') the windows of the popup are gone (after $n further readings of 0.5 s; left:$left)"
say "the popup was gone $(since_t0) s after the notification"
sleep 15
say "$(date '+%T') rows 15 s after the popup closed: $(rows)"
logcalls
say "the plugin of the panel (a click on the bell), what it shows:"
hostcall panel-click-bell
sleep 2
hostcall capture-n2-bell
"$py" "$HOME/.rig/in/t-dialog.py" "$out/bell.txt" >>"$R" 2>&1
cat "$out/bell.txt" >>"$R"
say "$(date '+%T') Clear log (the entry of the plugin that dismisses the list)"
hostcall click-clear
sleep 2
hostcall capture-n2-clear-dialog
say "Clear log asks for a confirmation (dialog Clear notification log); the button Clear is pressed"
say "rows in the log while the dialog is open: $(rows)"
hostcall click-clear-confirm
sleep 2
say "rows in the log after Clear: $(rows)"
logcalls
hostcall panel-click-bell2
sleep 2
hostcall capture-n2-bell-after
"$py" "$HOME/.rig/in/t-dialog.py" "$out/bell-after.txt" >>"$R" 2>&1
say "the plugin of the panel after Clear log, what it shows:"
cat "$out/bell-after.txt" >>"$R"
hostcall close-menu-bell2
rm -f "$out/w0" "$out/w1"
say "$(date '+%T') the end of the test"
