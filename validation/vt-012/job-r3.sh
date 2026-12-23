#!/bin/sh
# VT-012, row R-3: abnormal end of a session: the first process of the session
# is killed; then, in a new session, the X server is killed. The record is read
# every 0.2 s while this happens. Root job (agent).
DIR=$1
DEVICE=$2
OUT=$(mktemp -d /tmp/out.XXXXXXXX)
chmod 755 "$DIR"
. "$DIR/job-lib.sh"
. "$DIR/job-accounts.sh"
. "$DIR/job-common.sh"
. "$DIR/job-session.sh"
echo "=== run r3 begin"
# watch: a line at each change of the record or of the X server, until stopped
watch() {
	rm -f /tmp/stop-watch
	_last=
	while [ ! -f /tmp/stop-watch ]; do
		_now="record: $(cat /var/run/kulea/session 2>/dev/null || echo none); X server: $(pgrep -x Xorg | tr '\n' ' ')"
		[ "$_now" = "$_last" ] || echo "$(date -u +%H:%M:%S) $_now"
		_last=$_now
		sleep 0.2
	done
}
# the first process of the session: the child of the display process of
# xenodm that runs as the session user
first_process() {
	for p in $(pgrep -x xenodm); do
		pgrep -P "$p" -U tester
	done | head -n 1
}
kill_case() { # kill_case NAME TITLE: a session, then the kill, then the window
	echo "=== $2"
	sign_in_of tester "-$1"
	tree
	trace_display /tmp/kt-r3-$1
	watch >/tmp/watch.txt &
	sleep 1
	# the X server is the process of _x11; its monitor of root is not killed
	if [ "$1" = first ]; then target=$(first_process); else target=$(pgrep -U _x11 -x Xorg); fi
	echo "kill -KILL $target: $(ps -ww -o user,args -p "$target" | tail -n 1) ($(date -u +%H:%M:%S))"
	kill -KILL "$target"
	echo "status of kill: $?"
	ask window-after-$1 600
	touch /tmp/stop-watch
	wait
	cat /tmp/watch.txt
	look "at the sign-in window"
	tree
	programs /tmp/kt-r3-$1
}
{
	kill_case first "the first process of the session is killed"
	kill_case xserver "the X server is killed"
} 2>&1 | tee "$OUT/r3.txt"
echo "--- log of the helper and of the display manager"
{ helper_log; cat /var/log/xenodm.log; } | tee "$OUT/r3-log.txt"
finish 0
