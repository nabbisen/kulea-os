#!/bin/sh
# VT-012, row D-1: the processes with one open connection, their identities,
# root directories, promises, and descriptors; the parser ends with the
# connection; a fifth connection is closed. Root job (agent).
DIR=$1
DEVICE=$2
OUT=$(mktemp -d /tmp/out.XXXXXXXX)
chmod 755 "$DIR"
. "$DIR/job-lib.sh"
. "$DIR/job-accounts.sh"
. "$DIR/job-common.sh"
echo "=== run d1 begin"
sign_in_of tester
install -d -m 755 /tmp/t
install -m 644 "$DIR/t-hold.py" /tmp/t/
processes() {
	ps -axww -o pid,ppid,user,ruser,group,pledge,args | grep -E '^ *PID|[v]t012-helperd'
}
look() {
	processes
	for p in $(pgrep -f '^/usr/local/sbin/vt012-helperd'); do
		echo "--- fstat of process $p"
		fstat -p "$p"
	done
}
{
	echo "=== no connection"
	look
	echo "=== one open connection"
	su -l tester -c "$PY -I -B /tmp/t/t-hold.py 1 15" >/tmp/hold1.txt 2>&1 &
	sleep 6
	cat /tmp/hold1.txt
	look
	wait
	sleep 3
	echo "=== after the client of the connection has ended"
	cat /tmp/hold1.txt
	processes
	echo "=== four open connections and a fifth"
	su -l tester -c "$PY -I -B /tmp/t/t-hold.py 4 15" >/tmp/hold4.txt 2>&1 &
	sleep 8
	cat /tmp/hold4.txt
	processes
	wait
	sleep 3
	echo "=== after the client has ended"
	cat /tmp/hold4.txt
	processes
} 2>&1 | tee "$OUT/d1-processes.txt"
echo "--- log of the helper"
helper_log | tee "$OUT/d1-log.txt"
finish 0
