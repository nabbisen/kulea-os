#!/bin/sh
# VT-013: fourth exploratory run, not evidence: the calls of the procedure in
# their format (pkcheck, dbus-monitor, process accounting, the window of a
# notification), tried once before the runs that count.
DIR=$1
DEVICE=$2
OUT=$(mktemp -d /tmp/out.XXXXXXXX)
. "$DIR/job-lib.sh"
echo "=== run explore4 begin"
fresh_home tester
mkdir -p /var/log/vt013
ls -l /var/account/ 2>&1
touch /var/account/acct
accton /var/account/acct && echo "accounting on"
dbus-monitor --system >/var/log/vt013/bus.log 2>&1 &
mon=$!
ask login-shown 600
in_session t-explore4.sh 300
pid=$(pgrep -U tester -x xfce4-session | head -1)
echo "--- pkcheck, pid $pid"
for a in org.freedesktop.consolekit.system.stop org.freedesktop.consolekit.system.restart-multiple-users; do
	pkcheck --action-id "$a" --process "$pid"
	echo "exit $?"
	pkcheck --action-id "$a" --process "$pid" -u &
	p=$!
	sleep 8
	kill "$p" 2>/dev/null && echo "pkcheck -u still ran after 8 s"
	wait "$p"
	echo "exit of pkcheck -u: $?"
done
echo "--- ck-list-sessions"
ck-list-sessions
echo "--- agents"
ps -axww -o user,args | grep -i -E "agent|polkit" | grep -v grep
sleep 2
kill $mon
echo "--- bus monitor: $(wc -l </var/log/vt013/bus.log) lines"
grep -E "member=" /var/log/vt013/bus.log | head -20
echo "--- lastcomm"
lastcomm | head -15
grep -i -E "shutdown|reboot|halt" /var/log/authlog | tail -3
echo "=== run explore4 end"
finish 0
